from fastmcp import FastMCP
from jules_cli.client import JulesClient
from jules_cli.config import load_config
import os

# Initialize FastMCP server
mcp = FastMCP("Jules")

def get_client():
    config = load_config() or {}
    api_key = config.get("api_key")
    access_token = os.environ.get("JULES_ACCESS_TOKEN") or config.get("access_token")
    
    if not access_token:
        from jules_cli.utils import get_gcloud_access_token
        access_token = get_gcloud_access_token()

    if not api_key and not access_token:
        raise RuntimeError("Jules CLI not initialized. Please run 'jules-cli init' locally or login via gcloud.")
        
    return JulesClient(api_key=api_key, access_token=access_token)

@mcp.tool()
def list_sources() -> str:
    """Lists all available repository sources connected to Jules."""
    client = get_client()
    data = client.get_sources()
    sources = data.get("sources", [])
    if not sources:
        return "No sources found."
    return "\n".join([s.get("name") for s in sources])

@mcp.tool()
def create_session(prompt: str, branch: str = None, source: str = None, title: str = "AI Initiated Task") -> str:
    """
    Creates a new Jules coding session.
    
    Args:
        prompt: The specific task for Jules to execute.
        branch: Optional starting branch name (required for repo sessions).
        source: Optional source override (e.g. sources/github/user/repo). Omit for repoless.
        title: Optional title for the session.
    """
    client = get_client()
    config = load_config() or {}
    
    # If explicitly passed None/empty for source, it's repoless
    # If not passed, we might fallback to config if we want, but usually AI will specify.
    # Let's assume if source is provided as empty string or None, it's repoless.
    
    target_source = source
    target_branch = branch
    
    if not source and source != "": # Only fallback if not explicitly empty
         target_source = config.get("default_source")

    resp = client.create_session(prompt, target_source, target_branch, title)
    return (f"Session Created Successfully!\n"
            f"ID: {resp.get('id')}\n"
            f"State: {resp.get('state')}\n"
            f"URL: {resp.get('url')}")

@mcp.tool()
def list_sessions(page_size: int = 10) -> str:
    """Lists recent Jules coding sessions and their states."""
    client = get_client()
    data = client.list_sessions(page_size=page_size)
    sessions = data.get("sessions", [])
    if not sessions:
        return "No sessions found."
    
    lines = [f"{s.get('id'):<25} | {s.get('state'):<12} | {s.get('title')}" for s in sessions]
    return "ID                        | STATE        | TITLE\n" + "-"*60 + "\n" + "\n".join(lines)

@mcp.tool()
def approve_plan(session_id: str) -> str:
    """Approves the implementation plan for a paused Jules session."""
    client = get_client()
    client.approve_plan(session_id)
    return f"Plan for session {session_id} has been approved."

@mcp.tool()
def get_session_status(session_id: str) -> str:
    """Gets the detailed status and recent activity for a session."""
    client = get_client()
    session = client.get_session(session_id)
    state = session.get("state", "UNKNOWN")
    
    activities_data = client.list_activities(session_id, page_size=5)
    activities = activities_data.get("activities", [])
    
    output = f"Session ID: {session_id}\nCurrent State: {state}\n\nRecent Activities:\n"
    for act in activities:
        atime = act.get("createTime")
        origin = act.get("originator")
        summary = "Activity Update"
        if "planGenerated" in act: summary = "Plan Generated (Awaiting Approval)"
        elif "planApproved" in act: summary = "Plan Approved"
        elif "progressUpdated" in act: summary = f"Progress: {act['progressUpdated'].get('title')}"
        
        output += f"  [{atime}] {origin}: {summary}\n"
    
    return output

@mcp.resource("jules://skill")
def get_skill_instructions() -> str:
    """Returns the SKILL.md instructions for priming an AI agent."""
    skill_path = os.path.join(os.path.dirname(__file__), "..", "..", "skill", "SKILL.md")
    if os.path.exists(skill_path):
        with open(skill_path, "r") as f:
            return f.read()
    return "Jules CLI Skill instructions not found."

@mcp.prompt()
def prime_jules_agent() -> str:
    """Provides instructions to prime an AI agent for using Jules CLI."""
    return (
        "You are an expert developer with access to the Jules CLI tools. "
        "Your goal is to use Google Jules to offload complex coding tasks. "
        "Use 'create_session' for new tasks, 'approve_plan' when Jules is stuck, "
        "and 'get_session_status' to monitor progress. "
        "Here are your specific instructions:\n\n"
        f"{get_skill_instructions()}"
    )

def main():
    mcp.run()

if __name__ == "__main__":
    main()
