from textual.app import App, ComposeResult
from textual.widgets import Header, Footer, ListView, ListItem, Static, Label, Button, Input, LoadingIndicator
from textual.containers import Container, Horizontal, Vertical, ScrollableContainer
from textual.screen import ModalScreen
from textual.binding import Binding
from jules_cli.client import JulesClient, Colors
from jules_cli.config import load_config
from jules_cli.utils import detect_github_repo
import asyncio
import os

class NewSessionModal(ModalScreen):
    """Modal screen for creating a new Jules session."""
    def compose(self) -> ComposeResult:
        detected = detect_github_repo()
        source_placeholder = f"Source (Default: {detected})" if detected else "Source Override (optional)"
        
        yield Vertical(
            Label("Create New Jules Session", id="title"),
            Input(placeholder="Task Prompt (e.g. Fix login bug)", id="prompt"),
            Input(placeholder="Starting Branch (e.g. main)", id="branch"),
            Input(placeholder=source_placeholder, id="source"),
            Horizontal(
                Button("Create", variant="primary", id="create"),
                Button("Cancel", variant="error", id="cancel"),
                classes="buttons"
            ),
            id="dialog"
        )

    def on_button_pressed(self, event: Button.Pressed) -> None:
        if event.button.id == "cancel":
            self.app.pop_screen()
        elif event.button.id == "create":
            prompt = self.query_one("#prompt").value
            branch = self.query_one("#branch").value
            source = self.query_one("#source").value
            if prompt and branch:
                self.dismiss({"prompt": prompt, "branch": branch, "source": source})

class SessionDetail(Static):
    """Widget to display session details and activities."""
    def update_session(self, session_data, activities):
        state = session_data.get("state", "UNKNOWN")
        title = session_data.get("title", "No Title")
        
        content = f"[bold magenta]Session:[/] {title}\n"
        content += f"[bold blue]ID:[/][cyan] {session_data.get('id')}[/]\n"
        content += f"[bold yellow]State:[/] {state}\n"
        content += f"[bold green]URL:[/][underline] {session_data.get('url')}[/]\n\n"
        content += "[bold]Recent Activities:[/]\n"
        
        for act in activities[:10]:
            atime = act.get('createTime', '').split('T')[1][:8]
            origin = act.get('originator', 'N/A')
            summary = "Activity Update"
            if "planGenerated" in act: summary = "[yellow]Plan Generated (Awaiting Approval)[/]"
            elif "planApproved" in act: summary = "[green]Plan Approved[/]"
            elif "progressUpdated" in act: summary = f"Progress: {act['progressUpdated'].get('title')}"
            
            content += f"  [{atime}] [bold]{origin:<10}[/] | {summary}\n"
        
        self.update(content)

class JulesTUI(App):
    """A sleek TUI for Google Jules."""
    CSS = """
    Screen {
        background: #121212;
    }
    #sidebar {
        width: 30;
        height: 100%;
        border-right: tall $primary;
        background: #1a1a1a;
    }
    #main_content {
        padding: 1 2;
    }
    ListItem {
        padding: 1;
    }
    ListItem:hover {
        background: $accent;
    }
    #dialog {
        padding: 1 2;
        background: #1e1e1e;
        border: thick $primary;
        width: 50;
        height: auto;
    }
    #title {
        text-align: center;
        width: 100%;
        margin-bottom: 1;
        text-style: bold;
    }
    .buttons {
        margin-top: 1;
        align: center middle;
    }
    Button {
        margin: 0 1;
    }
    Input {
        margin-bottom: 1;
    }
    """

    BINDINGS = [
        Binding("q", "quit", "Quit"),
        Binding("n", "new_session", "New Session"),
        Binding("r", "refresh", "Refresh List"),
        Binding("a", "approve", "Approve Plan"),
    ]

    def __init__(self):
        super().__init__()
        config = load_config() or {}
        api_key = config.get("api_key")
        
        # Explicit token from environment or config
        access_token = os.environ.get("JULES_ACCESS_TOKEN") or config.get("access_token")
        
        # Proactive fallback to gcloud if no explicit token is found
        if not access_token:
            from jules_cli.utils import get_gcloud_access_token
            access_token = get_gcloud_access_token()
            if access_token:
                logging.debug("Proactively fetched access token from gcloud.")

        if not api_key and not access_token:
            raise RuntimeError("Jules CLI not initialized or gcloud not logged in.")
            
        self.client = JulesClient(api_key=api_key, access_token=access_token)
        self.sessions = []
        self.selected_session_id = None

    def compose(self) -> ComposeResult:
        yield Header()
        with Horizontal():
            yield ListView(id="session_list")
            with Vertical(id="main_content"):
                yield SessionDetail(id="detail")
        yield Footer()

    async def on_mount(self) -> None:
        await self.refresh_sessions()

    async def refresh_sessions(self):
        try:
            data = self.client.list_sessions()
            self.sessions = data.get("sessions", [])
            list_view = self.query_one("#session_list")
            list_view.clear()
            for s in self.sessions:
                list_view.append(ListItem(Label(f"{s.get('state', '???'):<10} | {s.get('title', 'No Title')}"), id=s.get('id')))
        except Exception as e:
            self.notify(f"Error fetching sessions: {str(e)}", severity="error")

    async def on_list_view_selected(self, event: ListView.Selected) -> None:
        self.selected_session_id = event.item.id
        await self.update_detail()

    async def update_detail(self):
        if not self.selected_session_id:
            return
        try:
            session = self.client.get_session(self.selected_session_id)
            activities = self.client.list_activities(self.selected_session_id).get("activities", [])
            self.query_one("#detail").update_session(session, activities)
        except Exception as e:
            self.notify(f"Error updating details: {str(e)}", severity="error")

    def action_new_session(self) -> None:
        def check_result(result):
            if result:
                asyncio.create_task(self.create_session(result))
        
        self.push_screen(NewSessionModal(), check_result)

    async def create_session(self, data):
        try:
            self.client.create_session(data["prompt"], data["source"] or None, data["branch"])
            self.notify("Session created!")
            await self.refresh_sessions()
        except Exception as e:
            self.notify(f"Failed to create session: {str(e)}", severity="error")

    async def action_refresh(self) -> None:
        await self.refresh_sessions()
        self.notify("Refreshed list.")

    async def action_approve(self) -> None:
        if not self.selected_session_id:
            self.notify("No session selected.")
            return
        try:
            self.client.approve_plan(self.selected_session_id)
            self.notify("Plan approved.")
            await self.update_detail()
        except Exception as e:
            self.notify(f"Approval failed: {str(e)}", severity="error")

def main():
    app = JulesTUI()
    app.run()

if __name__ == "__main__":
    main()
