# NAME
jules-cli - Lightweight CLI for Google Jules API

# SYNOPSIS
**jules-cli** [COMMAND] [ARGS]

# DESCRIPTION
**jules-cli** is a command-line tool for interacting with the Google Jules v1alpha API. It allows developers to manage AI-assisted coding sessions directly from the terminal, with specific optimizations for the Termux environment on Android.

# COMMANDS

## init
Initializes the CLI configuration. Prompts for the Google Jules API Key and a default GitHub repository source.
Saves configuration to `~/.config/jules-cli/config.json`.

## sources
Lists all GitHub repositories connected to the authenticated Jules account.

## session create --prompt PROMPT --branch BRANCH [--source SOURCE] [--title TITLE]
Creates a new coding session.
- **--prompt**: The task description for the AI.
- **--branch**: The base branch to start the work from.
- **--source**: Optional override for the target repository.
- **--title**: Optional title for the session.

## session list
Lists the 10 most recent sessions and their status.

## session approve SESSION_ID
Approves the generated plan for the specified session, allowing execution to begin.

## session status SESSION_ID
Displays the current state and recent activity log for the specified session.

## pull SESSION_ID
Synchronizes the local workspace with the branch created by Jules for the specified session. Executes `git fetch` and `git checkout`.

# FILES
**~/.config/jules-cli/config.json**
  The configuration file containing the API key and default source.

**~/.config/jules-cli/debug.log**
  The internal log file where all API traffic and error traces are recorded.

# ENVIRONMENT
The CLI uses the absolute Termux path for Python and Git binaries:
- Python: `/data/data/com.termux/files/usr/bin/env python3`
- Git: `/data/data/com.termux/files/usr/bin/git`

# AUTHOR
Written by ray0404.
