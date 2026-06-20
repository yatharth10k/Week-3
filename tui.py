from agent import Agent



from textual.app import App, ComposeResult
from textual.binding import Binding
from textual.widgets import Header, Footer, Input, RichLog


class TUIAgent(Agent):
    def __init__(self, app):
        super().__init__()
        self.app = app
    def _emit(self, event: str, **data) -> None:
        if event == "tool_call":
            log = self.app.query_one("#log", RichLog)
            self.app.call_from_thread(
                log.write,
                f"[bold magenta][tool][/bold magenta] {data.get('name')}\n"
            )



class ChatApp(App):
    """A full-screen terminal chatbot."""

    TITLE = "Research desk Assistant"
    CSS = """
    Screen {
        layout: vertical;
    }

    RichLog {
        height: 1fr;
        border: solid $primary;
        padding: 0 1;
    }

    Input {
        dock: bottom;
        height: 3;
    }
    """

    BINDINGS = [
        Binding("ctrl+l", "clear_display", "Clear display"),
        Binding("ctrl+r", "clear_history", "Clear history"),
        Binding("ctrl+q", "quit", "Quit"),
    ]

    def __init__(self):
        super().__init__()
        self.agent = TUIAgent(self)

    def compose(self) -> ComposeResult:
        yield Header(show_clock=True)
        yield RichLog(id="log", wrap=True, markup=True, highlight=True)
        yield Input(placeholder="Type a message and press Enter...")
        yield Footer()

    def on_mount(self) -> None:
        log = self.query_one("#log", RichLog)
        log.write("[bold green]Chat started.[/bold green] Ctrl+Q to quit, Ctrl+L to clear.\n")
        self.query_one(Input).focus()

    # -----------------------------------------------------------------------
    # Event handlers
    # -----------------------------------------------------------------------

    def on_input_submitted(self, event: Input.Submitted) -> None:
        user_text = event.value.strip()
        if not user_text:
            return

        event.input.clear()

        log = self.query_one("#log", RichLog)
        log.write(f"[bold cyan][You][/bold cyan] {user_text}\n")
        self.run_worker(self._get_response(user_text), thread=True)

    async def _get_response(self, user_text:str) -> None:

        log = self.query_one("#log", RichLog)
        try:
            ai_reply = self.agent.chat(user_text)
            self.call_from_thread(
                log.write,
                f"[bold yellow][Agent][/bold yellow] {ai_reply}\n"
            )
        except Exception as e:
            self.call_from_thread(
                log.write,
                f"[red]Error:[/red] {e}\n"
            )

    def action_clear_display(self) -> None:
        log = self.query_one("#log", RichLog)
        log.clear()



    def action_clear_history(self) -> None:
        """Reset conversation history and clear the display."""
        # TODO: reset self.messages to just the system message
        # TODO: clear the display
        # TODO: write a "History cleared." notice to the log
        self.agent = TUIAgent(self)
        log=self.query_one("#log", RichLog)
        log.clear()
        log.write("History cleared.\n")




if __name__ == "__main__":
    ChatApp().run()