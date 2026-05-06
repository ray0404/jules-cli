# Jules CLI User Guide

This guide provides a comprehensive walkthrough of the `jules-cli` tool, covering initialization, session management, and advanced features like auto-repo detection and local synchronization.

## Table of Contents
1. [Introduction](#introduction)
2. [Getting Started](#getting-started)
3. [Source Management](#source-management)
4. [Session Lifecycle](#session-management)
    - [Creating Sessions](#creating-a-session)
    - [Listing Sessions](#listing-sessions)
    - [Approving Plans](#approving-a-plan)
    - [Tracking Status](#tracking-status)
5. [Local Synchronization (Pull)](#local-synchronization)
6. [Auto-Repo Detection](#auto-repo-detection)
7. [Debugging & Logs](#debugging--logs)

---

## Introduction
`jules-cli` is a developer-centric tool designed to bridge your local development environment with Google Jules, an AI-powered coding agent. It is specifically optimized for Termux, allowing you to orchestrate cloud-based coding tasks from your Android device.

## Getting Started
Before using the tool, you must initialize it with your API key.

```bash
jules-cli init
```
**Prompts:**
- **API Key**: Obtain this from your Google Cloud Console for the Jules API.
- **Default Source**: The GitHub repository you work with most often (e.g., `sources/github/username/repo`).

## Source Management
To see which repositories are currently connected to your Jules account:

```bash
jules-cli sources
```

## Session Management

### Creating a Session
Start a new coding task by creating a session.

```bash
jules-cli session create --prompt "Fix CSS alignment in header" --branch "main"
```
**Flags:**
- `--prompt`: (Required) The specific task for Jules.
- `--branch`: (Required) The branch Jules should start from.
- `--source`: (Optional) Override the default source.
- `--title`: (Optional) A custom title for the session.

### Listing Sessions
View your 10 most recent sessions and their current states.

```bash
jules-cli session list
```

### Approving a Plan
Jules often pauses to ask for approval after generating an implementation plan.

```bash
jules-cli session approve <session_id>
```

### Tracking Status
Get a detailed breakdown of a session's progress.

```bash
jules-cli session status <session_id>
```
This shows the session state and the three most recent activities (e.g., "Planning", "Executing").

## Local Synchronization
Once Jules has completed a task and created a branch/PR, you can pull those changes into your local directory.

```bash
jules-cli pull <session_id>
```
This command automatically fetches from origin and checks out the branch created by Jules (usually named `jules-session-<id>`).

## Auto-Repo Detection
`jules-cli` is intelligent. If you are inside a Git repository that has a GitHub remote, the CLI will automatically detect it. 
- During `init`, it suggests the detected repo as the default.
- During `session create`, it uses the detected repo if no source is provided.

## Debugging & Logs
If you encounter issues, refer to the internal debug log.

```bash
cat ~/.config/jules-cli/debug.log
```
This log contains every API request, raw JSON response, and any error stack traces.
