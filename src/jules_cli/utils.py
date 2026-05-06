import subprocess
import logging
import re

GIT_BINARY = "/data/data/com.termux/files/usr/bin/git"

def detect_github_repo():
    """
    Attempts to detect the GitHub repository in the current directory.
    Returns format: sources/github/owner/repo or None.
    """
    try:
        # Check if inside a git work tree
        subprocess.run([GIT_BINARY, "rev-parse", "--is-inside-work-tree"], 
                       check=True, capture_output=True)
        
        # Get remotes
        result = subprocess.run([GIT_BINARY, "remote", "-v"], 
                                check=True, capture_output=True, text=True)
        
        remotes = result.stdout
        logging.debug(f"Detected git remotes:\n{remotes}")

        # Patterns for GitHub URLs:
        # https://github.com/owner/repo.git
        # git@github.com:owner/repo.git
        patterns = [
            r"github\.com[:/](?P<owner>[^/]+)/(?P<repo>[^.]+)(?:\.git)?",
        ]

        # Prefer 'origin' if available
        origin_match = None
        other_match = None

        for line in remotes.splitlines():
            for pattern in patterns:
                match = re.search(pattern, line)
                if match:
                    owner = match.group("owner")
                    repo = match.group("repo")
                    source = f"sources/github/{owner}/{repo}"
                    if line.startswith("origin"):
                        origin_match = source
                    else:
                        other_match = source
        
        return origin_match or other_match
    except Exception as e:
        logging.debug(f"Auto-repo detection failed: {str(e)}")
        return None

def get_gcloud_access_token():
    """Attempts to get an access token using gcloud auth print-access-token."""
    try:
        result = subprocess.run(["gcloud", "auth", "print-access-token"], 
                                check=True, capture_output=True, text=True)
        return result.stdout.strip()
    except Exception as e:
        logging.debug(f"Failed to get gcloud access token: {str(e)}")
        return None

def get_auth_credentials():
    """
    Centralized authentication logic.
    Returns api_key or None.
    """
    from jules_cli.config import load_config
    import os
    config = load_config() or {}
    
    return os.environ.get("JULES_API_KEY") or config.get("api_key")

def run_git_command(args):
    """Executes a git command using the Termux git binary."""
    try:
        subprocess.run([GIT_BINARY] + args, check=True)
    except subprocess.CalledProcessError as e:
        logging.error(f"Git command failed: {e}")
        raise


def format_activity_summary(activity, format_type='plain'):
    """
    Converts a Jules activity object into a human-readable string.
    Supports 'plain', 'ansi' (for CLI), and 'rich' (for TUI).
    """
    if format_type == 'ansi':
        from jules_cli.client import Colors

        if "planGenerated" in activity:
            return f"{Colors.WARNING}Plan Generated (Awaiting Approval){Colors.ENDC}"
        elif "planApproved" in activity:
            return f"{Colors.GREEN}Plan Approved{Colors.ENDC}"
        elif "progressUpdated" in activity:
            return f"Progress: {activity['progressUpdated'].get('title')}"
        elif "sessionCompleted" in activity:
            return f"{Colors.GREEN}Session Completed!{Colors.ENDC}"
        else:
            return "Generic Activity"

    elif format_type == 'rich':
        if "planGenerated" in activity:
            return "[yellow]Plan Generated (Awaiting Approval)[/]"
        elif "planApproved" in activity:
            return "[green]Plan Approved[/]"
        elif "progressUpdated" in activity:
            return f"Progress: {activity['progressUpdated'].get('title')}"
        elif "sessionCompleted" in activity:
            return "[green]Session Completed![/]"
        else:
            return "Activity Update"

    else: # plain
        if "planGenerated" in activity:
            return "Plan Generated (Awaiting Approval)"
        elif "planApproved" in activity:
            return "Plan Approved"
        elif "progressUpdated" in activity:
            return f"Progress: {activity['progressUpdated'].get('title')}"
        elif "sessionCompleted" in activity:
            return "Session Completed!"
        else:
            return "Activity Update"
