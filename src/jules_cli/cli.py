import argparse
import sys
import os
from jules_cli.client import JulesClient, Colors, JulesCLIError
from jules_cli.config import setup_logging, load_config, save_config, LOG_FILE
from jules_cli.utils import detect_github_repo, run_git_command, get_gcloud_access_token, get_auth_credentials

def get_client_or_die():
    api_key = get_auth_credentials()

    if not api_key:
        print(f"{Colors.FAIL}Error: No API Key found.{Colors.ENDC}", file=sys.stderr)
        print(f"Please run {Colors.BOLD}'jules-cli init'{Colors.ENDC}.", file=sys.stderr)
        sys.exit(1)

    return JulesClient(api_key=api_key), load_config() or {}


# --- Command Handlers ---
def handle_init(args):
    print(f"{Colors.HEADER}{Colors.BOLD}--- Jules CLI Initialization ---{Colors.ENDC}")
    
    # 1. API Key
    api_key = input(f"{Colors.BLUE}Enter your Google Jules API Key: {Colors.ENDC}").strip()
    
    # 2. Source
    detected_repo = detect_github_repo()
    default_prompt = f" ({detected_repo})" if detected_repo else ""
    repo_input = input(f"{Colors.BLUE}Enter default repository source{default_prompt}: {Colors.ENDC}").strip()
    
    default_source = repo_input or detected_repo
    
    if not api_key:
        print(f"{Colors.FAIL}Error: API Key is required.{Colors.ENDC}", file=sys.stderr)
        sys.exit(1)
    
    save_config(api_key, default_source)
    print(f"{Colors.GREEN}Configuration saved successfully.{Colors.ENDC}")

def handle_sources(args):
    client, _ = get_client_or_die()
    data = client.get_sources()
    sources = data.get("sources", [])
    
    if not sources:
        print(f"{Colors.WARNING}No sources found.{Colors.ENDC}")
        return

    print(f"{Colors.BOLD}{'NAME':<60}{Colors.ENDC}")
    print("-" * 60)
    for s in sources:
        name = s.get('name', 'N/A')
        print(f"{Colors.CYAN}{name:<60}{Colors.ENDC}")

def handle_session_create(args):
    client, config = get_client_or_die()
    
    source = None
    branch = None
    
    if not args.repoless:
        # Auto-detection for create
        source = args.source or detect_github_repo() or config.get("default_source")
        branch = args.branch
        
        if not source:
            print(f"{Colors.FAIL}Error: No source provided and auto-detection failed.{Colors.ENDC}", file=sys.stderr)
            print(f"Use {Colors.BOLD}--repoless{Colors.ENDC} to start a session from scratch.", file=sys.stderr)
            sys.exit(1)
            
        if not branch:
            print(f"{Colors.FAIL}Error: --branch is required for repo-based sessions.{Colors.ENDC}", file=sys.stderr)
            sys.exit(1)

    if args.repoless:
        print(f"{Colors.BLUE}Creating {Colors.BOLD}repoless{Colors.ENDC} session for task: {Colors.BOLD}'{args.prompt}'{Colors.ENDC}...")
    else:
        print(f"{Colors.BLUE}Creating session for task: {Colors.BOLD}'{args.prompt}'{Colors.ENDC}...")
        print(f"{Colors.BLUE}Using source: {Colors.BOLD}{source}{Colors.ENDC}")
        print(f"{Colors.BLUE}Starting branch: {Colors.BOLD}{branch}{Colors.ENDC}")
    
    resp = client.create_session(args.prompt, source, branch, args.title)
    
    print(f"\n{Colors.GREEN}{Colors.BOLD}Session Created Successfully!{Colors.ENDC}")
    print(f"{Colors.BOLD}ID:    {Colors.ENDC}{Colors.CYAN}{resp.get('id')}{Colors.ENDC}")
    print(f"{Colors.BOLD}State: {Colors.ENDC}{Colors.BLUE}{resp.get('state')}{Colors.ENDC}")
    print(f"{Colors.BOLD}URL:   {Colors.ENDC}{Colors.UNDERLINE}{resp.get('url')}{Colors.ENDC}")

def handle_session_list(args):
    client, _ = get_client_or_die()
    data = client.list_sessions()
    sessions = data.get("sessions", [])

    if not sessions:
        print(f"{Colors.WARNING}No sessions found.{Colors.ENDC}")
        return

    print(f"{Colors.BOLD}{'ID':<25} | {'STATE':<12} | {'TITLE'}{Colors.ENDC}")
    print("-" * 75)
    for s in sessions:
        sid = s.get('id', 'N/A')
        state = s.get('state', 'N/A')
        title = s.get('title', 'N/A')
        
        state_color = Colors.GREEN if state == "COMPLETED" else Colors.BLUE
        if state in ["FAILED", "CANCELLED"]: state_color = Colors.FAIL
        
        print(f"{Colors.CYAN}{sid:<25}{Colors.ENDC} | {state_color}{state:<12}{Colors.ENDC} | {title}")

def handle_session_approve(args):
    client, _ = get_client_or_die()
    print(f"{Colors.BLUE}Approving plan for session {Colors.BOLD}{args.session_id}{Colors.ENDC}...")
    client.approve_plan(args.session_id)
    print(f"{Colors.GREEN}Plan approved successfully.{Colors.ENDC}")

def handle_session_status(args):
    client, _ = get_client_or_die()
    session = client.get_session(args.session_id)
    state = session.get('state', 'UNKNOWN')
    data = client.list_activities(args.session_id)
    activities = data.get("activities", [])

    print(f"\n{Colors.HEADER}{Colors.BOLD}Status for Session {args.session_id}:{Colors.ENDC}")
    state_color = Colors.GREEN if state == "COMPLETED" else Colors.BLUE
    print(f"{Colors.BOLD}Current State: {Colors.ENDC}{state_color}{state}{Colors.ENDC}")
    
    if not activities:
        print(f"{Colors.WARNING}No detailed activities found yet.{Colors.ENDC}")
        return

    print(f"\n{Colors.BOLD}Recent Activities:{Colors.ENDC}")
    for act in activities[:3]:
        atime = act.get('createTime', 'N/A')
        origin = act.get('originator', 'N/A')
        summary = "Generic Activity"
        if "planGenerated" in act:
            summary = f"{Colors.WARNING}Plan Generated (Awaiting Approval){Colors.ENDC}"
        elif "planApproved" in act:
            summary = f"{Colors.GREEN}Plan Approved{Colors.ENDC}"
        elif "progressUpdated" in act:
            summary = f"Progress: {act['progressUpdated'].get('title')}"
        elif "sessionCompleted" in act:
            summary = f"{Colors.GREEN}Session Completed!{Colors.ENDC}"
        
        print(f"  [{atime}] {Colors.BOLD}{origin:<10}{Colors.ENDC} | {summary}")

def handle_pull(args):
    # This logic assumes branches are named jules-session-{id}
    target_branch = f"jules-session-{args.session_id}"
    print(f"{Colors.BLUE}Targeting remote branch: {Colors.BOLD}{target_branch}{Colors.ENDC}")
    
    try:
        run_git_command(["fetch", "origin"])
        run_git_command(["checkout", target_branch])
        print(f"{Colors.GREEN}{Colors.BOLD}Local workspace synchronized.{Colors.ENDC}")
    except Exception as e:
        print(f"{Colors.FAIL}Error: Git operation failed.{Colors.ENDC}", file=sys.stderr)
        sys.exit(1)

def handle_tui(args):
    from jules_cli.tui import JulesTUI
    app = JulesTUI()
    app.run()

def main():
    setup_logging()
    parser = argparse.ArgumentParser(
        prog="jules-cli",
        description="Lightweight CLI for Google Jules API (Termux Optimized)"
    )
    subparsers = parser.add_subparsers(dest="command", help="Available commands")

    subparsers.add_parser("init", help="Initialize configuration and API key")
    subparsers.add_parser("sources", help="List available repository sources")

    session_parser = subparsers.add_parser("session", help="Manage coding sessions")
    session_sub = session_parser.add_subparsers(dest="subcommand", help="Session subcommands")

    create_p = session_sub.add_parser("create", help="Create a new session")
    create_p.add_argument("--prompt", required=True, help="The task for Jules to execute")
    create_p.add_argument("--branch", help="Starting branch (required for repo sessions)")
    create_p.add_argument("--source", help="Source repository (overrides default)")
    create_p.add_argument("--title", default="CLI Initiated Task", help="Session title")
    create_p.add_argument("--repoless", action="store_true", help="Start a session from scratch without a repository")

    session_sub.add_parser("list", help="List recent sessions")

    approve_p = session_sub.add_parser("approve", help="Approve a generated plan")
    approve_p.add_argument("session_id", help="ID of the session to approve")

    status_p = session_sub.add_parser("status", help="Get current status of a session")
    status_p.add_argument("session_id", help="ID of the session to track")

    pull_p = subparsers.add_parser("pull", help="Pull Jules' branch to local environment")
    pull_p.add_argument("session_id", help="ID of the session whose branch to pull")

    subparsers.add_parser("tui", help="Launch the sleek TUI dashboard")

    args = parser.parse_args()

    if not args.command:
        parser.print_help()
        sys.exit(0)

    handlers = {
        "init": handle_init,
        "sources": handle_sources,
        "session": {
            "create": handle_session_create,
            "list": handle_session_list,
            "approve": handle_session_approve,
            "status": handle_session_status
        },
        "pull": handle_pull,
        "tui": handle_tui
    }

    try:
        if args.command == "session":
            if not args.subcommand:
                session_parser.print_help()
                sys.exit(0)
            handlers["session"][args.subcommand](args)
        else:
            handlers[args.command](args)
    except JulesCLIError as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)
    except KeyboardInterrupt:
        print(f"\n{Colors.WARNING}Aborted by user.{Colors.ENDC}", file=sys.stderr)
        sys.exit(0)
    except Exception as e:
        logging.exception("An unexpected error occurred:")
        print(f"{Colors.FAIL}Critical Error: {str(e)}{Colors.ENDC}", file=sys.stderr)
        print(f"Check {LOG_FILE} for full traceback.", file=sys.stderr)
        sys.exit(1)

if __name__ == "__main__":
    main()
