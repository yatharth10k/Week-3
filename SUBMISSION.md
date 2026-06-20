#Week 3: Research desk assistant


#CONTENT(in project):
1) .gitignore
2) .env.example
3) agent.py -> for core agent loops and logic
4) sessions.py -> logic for saving and loading sessions
5) tui.py -> the tui only
6) AGENTS.md
7) requirements.txt
8) SUBMISSION.md
9) .agent/
10) tools/ #files #web #papers -> contains the tools
11) .agent/ #sessions


#features:
    1) 8 tools given, names: read_file, write_file, edit_file, list_files, web_search, web_fetch, paper_search, read_paper.
    2) the research assistant can search the web for recent, small information and can also fetch information about a given url.
    3) the research assistant effectively search for papers using serper search, and reads them.
    4) the research model can also create .txt files with  and can store the obtained information in it.
    5) it can read, write, edit:- delete lines, append lines, replace lines., and can list files.
    6) the model saves sessions. The sessions can be "remembered" and worked on again by passing the session_id in agent=REPLAgent(session_id) in main().
    7) A procedure is given to the model in system_prompt to first search for the papers to obtain enough information and then read them.
    8) The tui is built with the help of week 2's work.
    9) AGENTS.md supported



#difficulties and suprises:
    1) Organizing the project into separate components. though it makes it really clean
    2) Integrating textual ui with agent loop
    3) session persistance was quite challenging, because sessions needed unique id, save/load functionality and correct path directory(which was the hardest to find and execute)



#ideas
    1) could've added commands like /session_id ="**" to select that sessions and continue the chat in it
    2) The tui can have a lot of improvements, in design and overall appearance.
    3) improve paper search ranking, giving the highest ranked papers first
    4) add a thinking... message while loading toolcalls 



MODEL used = "openai/gpt-4o-mini"