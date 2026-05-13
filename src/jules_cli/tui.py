from textual.app import App, ComposeResult
from textual.widgets import Header, Footer, ListView, ListItem, Static, Label, Button, Input, LoadingIndicator
from textual.containers import Container, Horizontal, Vertical, ScrollableContainer
from textual.screen import ModalScreen
from textual.binding import Binding
from jules_cli.client import JulesClient, Colors
from jules_cli.config import load_config, setup_logging
from jules_cli.utils import detect_github_repo
import asyncio
import os
import logging

class NewSessionModal(ModalScreen):
    """Modal screen for creating a new Jules session."""
    def compose(self) -> ComposeResult:
        yield Vertical(
            Label("Create New Jules Session", id="title"),
            Input(placeholder="Task Prompt (e.g. Fix login bug)", id="prompt"),
            Input(placeholder="Starting Branch (e.g. main) - Optional for repoless", id="branch"),
            Input(placeholder="Detecting repository...", id="source"),
            Horizontal(
                Button("Create", variant="primary", id="create"),
                Button("Cancel", variant="error", id="cancel"),
                classes="buttons"
            ),
            id="dialog"
        )

    async def on_mount(self) -> None:
        detected = await asyncio.to_thread(detect_github_repo)
        source_input = self.query_one("#source", Input)
        if detected:
            source_input.placeholder = f"Source (Default: {detected})"
            source_input.value = detected
        else:
            source_input.placeholder = "Source Override (optional for repoless)"

    def on_button_pressed(self, event: Button.Pressed) -> None:
        if event.button.id == "cancel":
            self.app.pop_screen()
        elif event.button.id == "create":
            prompt = self.query_one("#prompt").value
            branch = self.query_one("#branch").value
            source = self.query_one("#source").value
            if prompt:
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
        Binding("c", "copy_id", "Copy ID"),
        Binding("u", "copy_url", "Copy URL"),
        Binding("o", "open_url", "Open URL"),
        Binding("s", "sort", "Sort"),
    ]

    def __init__(self):
        super().__init__()
        from jules_cli.utils import get_auth_credentials
        api_key = get_auth_credentials()

        if not api_key:
            logging.error("TUI: No API Key found.")
            raise RuntimeError("Jules CLI not initialized.")
            
        logging.debug(f"TUI Auth: API Key present: {bool(api_key)}")
        self.client = JulesClient(api_key=api_key)
        self.sessions = []
        self.selected_session_id = None
        self.sort_mode = "recent" # recent, repo, state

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
            # Offload blocking I/O to a background thread
            data = await asyncio.to_thread(self.client.list_sessions)
            sessions = data.get("sessions", [])
            
            # Apply sorting
            if self.sort_mode == "repo":
                sessions.sort(key=lambda x: x.get("sourceContext", {}).get("source", "zzz"))
            elif self.sort_mode == "state":
                sessions.sort(key=lambda x: x.get("state", "zzz"))
            # 'recent' is default from API usually
            
            self.sessions = sessions
            list_view = self.query_one("#session_list")
            list_view.clear()
            
            for i, s in enumerate(self.sessions):
                source_label = s.get("sourceContext", {}).get("source", "repoless")
                if "sources/github/" in source_label:
                    source_label = source_label.replace("sources/github/", "")
                
                # Use a mathematically safe index for the Textual DOM ID
                list_view.append(
                    ListItem(
                        Label(f"{s.get('state', '???'):<10} | {source_label:<20} | {s.get('title', 'No Title')}"), 
                        id=f"session_idx_{i}"
                    )
                )
        except Exception as e:
            self.notify(f"Error fetching sessions: {str(e)}", severity="error", timeout=10)

    async def on_list_view_selected(self, event: ListView.Selected) -> None:
        if not event.item.id or not event.item.id.startswith("session_idx_"):
            return
            
        # Extract the index we stored in the DOM ID
        idx = int(event.item.id.split("_")[-1])
        selected_session = self.sessions[idx]
        
        # Safely fallback between 'name' and 'id'
        self.selected_session_id = selected_session.get("name", selected_session.get("id"))
        await self.update_detail()

    async def update_detail(self):
        if not self.selected_session_id:
            return
        try:
            # Use to_thread for these blocking calls
            session = await asyncio.to_thread(self.client.get_session, self.selected_session_id)
            data = await asyncio.to_thread(self.client.list_activities, self.selected_session_id)
            activities = data.get("activities", [])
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
            await asyncio.to_thread(
                self.client.create_session, 
                data["prompt"], 
                data["source"] or None, 
                data["branch"] or None
            )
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
            await asyncio.to_thread(self.client.approve_plan, self.selected_session_id)
            self.notify("Plan approved.")
            await self.update_detail()
        except Exception as e:
            self.notify(f"Approval failed: {str(e)}", severity="error")

    def action_copy_id(self) -> None:
        if not self.selected_session_id:
            self.notify("No session selected")
            return
        sid = self.selected_session_id.split("/")[-1]
        self._copy_to_clipboard(sid)
        self.notify(f"Copied ID: {sid}")

    def action_copy_url(self) -> None:
        # Find session object to get URL
        session = next((s for s in self.sessions if s.get("id") == self.selected_session_id.split("/")[-1]), None)
        if session and session.get("url"):
            self._copy_to_clipboard(session["url"])
            self.notify("Copied Session URL")
        else:
            self.notify("URL not found")

    def action_open_url(self) -> None:
        session = next((s for s in self.sessions if s.get("id") == self.selected_session_id.split("/")[-1]), None)
        if session and session.get("url"):
            import webbrowser
            webbrowser.open(session["url"])
            self.notify("Opening in browser...")
        else:
            self.notify("URL not found")

    async def action_sort(self) -> None:
        modes = ["recent", "repo", "state"]
        curr_idx = modes.index(self.sort_mode)
        self.sort_mode = modes[(curr_idx + 1) % len(modes)]
        await self.refresh_sessions()
        self.notify(f"Sorted by: {self.sort_mode}")

    def _copy_to_clipboard(self, text: str):
        try:
            import subprocess
            # Use termux-clipboard-set if available
            subprocess.run(["termux-clipboard-set"], input=text.encode(), check=True)
        except Exception:
            # Fallback to internal app clipboard if we had one, but Textual doesn't have a cross-platform one yet
            # and standard pyperclip might not work in Termux without X11
            pass

def main():
    setup_logging()
    app = JulesTUI()
    app.run()

if __name__ == "__main__":
    main()
