from tools.files import *
from tools.papers import *
from tools.web import *
from sessions import *



import os
import sys
import json
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()

WORKSPACE_ROOT = os.path.abspath(os.environ.get("WORKSPACE_ROOT", "."))
MAX_ITERATIONS = 10
MAX_READ_CHARS = 12_000

client = OpenAI(
    base_url="https://openrouter.ai/api/v1",
    api_key=os.environ["OPENROUTER_API_KEY"],
)
MODEL = "openai/gpt-4o-mini"
SERPER_API_KEY = os.environ["SERPER_API_KEY"]


TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "read_file",
            "description": "Read lines from a file.",
            "parameters": {
                "type": "object",
                "properties": {
                    "path": {"type": "string"},
                    "start_line": {"type": "integer"},
                    "read_lines": {"type": "integer"}
                },
                "required": ["path"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "write_file",
            "description": "Write content to a file.",
            "parameters": {
                "type": "object",
                "properties": {
                    "path": {"type": "string"},
                    "content": {"type": "string"}
                },
                "required": ["path", "content"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "list_files",
            "description": "List files in a directory.",
            "parameters": {
                "type": "object",
                "properties": {
                    "path": {"type": "string"},
                    "pattern": {"type": "string"}
                }
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "edit_file",
            "description": "Edit a file by replacing, deleting, or appending content.",
            "parameters": {
                "type": "object",
                "properties": {
                    "path": {"type": "string"},
                    "operation": {
                        "type": "string",
                        "enum": ["replace", "delete", "append"]
                    },
                    "start_line": {"type": "integer"},
                    "end_line": {"type": "integer"},
                    "content": {"type": "string"}
                },
                "required": ["path", "operation", "start_line"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "web_search",
            "description": "Search the web using Serper.",
            "parameters": {
                "type": "object",
                "properties": {
                    "query": {
                        "type": "string"
                    }
                },
                "required": ["query"]
            }
        }
    },

    {
        "type": "function",
        "function": {
            "name": "web_fetch",
            "description": "Fetch webpage content from a URL.",
            "parameters": {
                "type": "object",
                "properties": {
                    "url": {
                        "type": "string"
                    }
                },
                "required": ["url"]
            }
        }
    },
    {
        "type":"function",
        "function":{
            "name":"paper_search",
            "description":"Search academic papers using the Hugging Face Papers API.",
            "parameters":{
                "type":"object",
                "properties":{
                    "query":{
                        "type":"string"
                    },
                    "limit":{
                        "type":"integer",
                    }
                },
                "required":["query"]
            }
        }
    },
    {
        "type":"function",
        "function":{
            "name":"read_paper",
            "description":"Read details of a paper by its arXiv ID.",
            "parameters":{
                "type":"object",
                "properties":{
                    "arxiv_id":{
                        "type":"string",
                    },
                },
                "required":["arxiv_id"]
            }
        }
    }
]


class Agent:
    """Core agent: loop, tools, sessions. No UI."""

    def __init__(self, workspace: str = ".", session_id: str | None = None):
        self.workspace = os.path.abspath(workspace)
        # TODO: session_id, load messages
        if session_id:
            session = load_session(session_id)
            self.session_id = session_id
            self.messages = session["messages"]
        else:
            self.session_id = create_session()
            self.messages = [
                {
                    "role": "system",
                    "content": build_system_prompt(),
                }
            ]

    def chat(self, user_message: str) -> str:
        # TODO: append user msg, _run_loop(), save session, return answer
        self.messages.append(
            {"role":"user",
            "content":user_message}
        )
        answer = self._run_loop()
        save_session(
            self.session_id,
            self.messages,
            title="Research Session"
        )
        return answer

    def run_once(self, prompt: str) -> str:
        return self.chat(prompt)


    def _run_loop(self) -> str:
        # TODO: agent loop — call self.dispatch(), self._emit() on tool calls
        for _ in range(MAX_ITERATIONS):
            response=client.chat.completions.create(
                model=MODEL,
                messages=self.messages,
                tools=TOOLS
            )
            message=response.choices[0].message
            if not message.tool_calls:
                answer= message.content
                self.messages.append(
                    {"role":"assistant",
                        "content":answer,}
                )
                return answer
            self.messages.append(message.model_dump())
            for tool_call in message.tool_calls:
                self._emit("tool_call", name=tool_call.function.name)
                result=self.dispatch(tool_call)
                self.messages.append(
                    {
                        "role":"tool",
                        "tool_call_id":tool_call.id,
                        "content":result
                    }
                )
        return "Hit iteration limit!"


    def dispatch(self, tool_call) -> str:
        # TODO: route to file tools, return JSON string
        tool_name=tool_call.function.name
        args=json.loads(tool_call.function.arguments)
        if tool_name == "read_file":
            result = read_file(**args)
        elif tool_name == "write_file":
            result = write_file(**args)
        elif tool_name == "list_files":
            result = list_files(**args)
        elif tool_name == "edit_file":
            result = edit_file(**args)
        elif tool_name=="web_search":
            result=web_search(**args)
        elif tool_name=="web_fetch":
            result=web_fetch(**args)
        elif tool_name=="paper_search":
            result=paper_search(**args)
        elif tool_name=="read_paper":
            result=read_paper(**args)
        else:
            result = {"error": f"Unknown tool: {tool_name}"}
        return json.dumps(result)

    def _emit(self, event: str, **data) -> None:
        """Override in REPLAgent/TUIAgent for tool logging."""
        pass


class REPLAgent(Agent):
    """Terminal REPL + one-shot CLI."""

    def run(self) -> None:
        print(f"Research Desk [{self.session_id}] — /quit to exit")
        while True:
            try:
                user_input = input("> ").strip()
            except (EOFError, KeyboardInterrupt):
                print()
                break
            if not user_input or user_input in ("/quit", "/exit"):
                break
            print(self.chat(user_input))
            print()

    def _emit(self, event: str, **data) -> None:
        if event == "tool_call":
            print(f"  [tool] {data.get('name')}", file=sys.stderr)


def build_system_prompt() -> str:
    prompt = """You are a research desk, a research assistant.
    
    Available Tools:

    File tools:
    - read_file
    - write_file
    - edit_file
    - list_files

    Web tools:
    - web_search
    - web_fetch

    Paper tools:
    - paper_search
    - read_paper

    Rules:
    1. For academic, scientific, research, or technical questions:
    - First use paper_search.
    - Then use read_paper on the most relevant paper.
    - Prefer papers over web search whenever possible.

    2. For current events, news, websites, or general internet information:
    - Use web_search.
    - Use web_fetch to read relevant pages before answering.

    3. For notes and memory:
    - Use file tools.
    - Save important findings to notes/ when appropriate.

    4. Do not make up information.
    - Use tools when information is not already available.
    - Cite the source of information when possible.

    5. Think step-by-step and use multiple tools if needed before answering.
    """
    agents_path=AGENTS_PATH
    if os.path.exists(agents_path):
        with open(agents_path, 'r', encoding="utf-8") as f:
            prompt+= '\n' + f.read()
    return prompt




def main():
    agent = REPLAgent()
    if len(sys.argv) > 1:
        print(agent.run_once(" ".join(sys.argv[1:])))
        return
    agent.run()


if __name__ == "__main__":
    main()