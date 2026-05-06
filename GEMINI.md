# Google Jules CLI Suite (`jules-cli`) - Project Context

## Project Overview
`jules-cli` is a professional-grade, multi-interface development suite for the **Google Jules `v1alpha` REST API**. It is specifically engineered for high-performance AI-assisted coding and optimized for the **Termux** environment on Android.

The project provides three primary interfaces:
1.  **CLI**: High-speed command-line interface for rapid execution and scripting.
2.  **TUI**: A sleek Terminal User Interface dashboard for session management and real-time activity tracking.
3.  **MCP Server**: A Model Context Protocol server that allows external AI agents (like Claude or Gemini) to orchestrate Jules sessions autonomously.

### Core Tech Stack
- **Language**: Python 3.13+
- **Package Manager**: `uv`
- **TUI Framework**: `textual`
- **MCP Framework**: `fastmcp`
- **API Communication**: `urllib` (Standard Library)
- **Testing**: `pytest`, `pytest-mock`

## Architecture & Structure

### Source Code (`src/jules_cli/`)
- **`cli.py`**: Entry point for the `jules-cli` command. Manages argument parsing and command routing.
- **`client.py`**: Core `JulesClient` that handles all communication with the Google Jules REST API. Implements exclusive authentication logic (OAuth2 Bearer token vs. API Key).
- **`mcp.py`**: Entry point for `jules-mcp`. Implements the MCP server with tools for listing sources, creating sessions, approving plans, and checking status.
- **`tui.py`**: Entry point for `jules-tui`. Implements the `textual`-based interactive dashboard.
- **`config.py`**: Handles persistent configuration (`~/.config/jules-cli/config.json`) and logging (`~/.config/jules-cli/debug.log`).
- **`utils.py`**: Utility functions for GitHub repository auto-detection, gcloud access token retrieval, and git command execution.

### Key Directories
- **`tests/`**: Unit tests for the client and utilities.
- **`docs/`**: User guide, man page, and technical references.
- **`skill/`**: Structured instructions for priming AI assistants on Jules usage patterns.
- **`conductor/`**: (If present) Internal workflow tracking for complex project changes.

## Development & Operations

### Building and Running
The project uses `uv` for all development tasks.
- **Install Dependencies**: `uv sync`
- **Run CLI**: `uv run jules-cli`
- **Run TUI**: `uv run jules-cli tui` or `uv run jules-tui`
- **Run MCP**: `uv run jules-mcp`
- **Testing**: `uv run pytest`

### Authentication
Jules requires authentication via:
1.  **API Key**: Stored in `config.json` via `jules-cli init`.
2.  **OAuth2 Access Token**: Can be provided in `config.json`, the `JULES_ACCESS_TOKEN` environment variable, or proactively fetched via `gcloud auth print-access-token`.

### Conventions & Standards
- **Termux Optimization**: Always prefer absolute paths for binaries (e.g., `/data/data/com.termux/files/usr/bin/git`). Avoid `stdout` pollution to ensure clean output in mobile terminals.
- **Logging**: All internal transactions and errors are logged to `~/.config/jules-cli/debug.log`. Use this for debugging.
- **TDD**: Maintain ~80% test coverage. New features should be accompanied by tests in `tests/`.
- **Branching**: Jules sessions create remote branches following the pattern `jules-session-{id}`. The `pull` command automates fetching and checking out these branches.

## AI Interaction Guidelines
- **Context Priming**: Before suggesting changes, analyze the impact on all three interfaces (CLI, TUI, MCP).
- **Tool Usage**: Use the MCP tools provided by `mcp.py` when orchestrating Jules sessions.
- **Configuration Changes**: Any modification to how data is stored or retrieved must be reflected in `config.py` and `jules-cli init` logic.
- **Error Handling**: Follow the `JulesCLIError` pattern with ANSI colorization for user-facing errors.
