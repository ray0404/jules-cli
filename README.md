# Google Jules CLI Suite (`jules-cli`)

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Python: 3.13+](https://img.shields.io/badge/python-3.13+-blue.svg)](https://www.python.org/downloads/)
[![Termux Optimized](https://img.shields.io/badge/Platform-Termux-orange.svg)](https://termux.dev/)

A professional-grade, multi-interface development suite for the **Google Jules `v1alpha` REST API**. Engineered for high-performance AI-assisted coding, with primary optimization for the **Termux** environment on Android.

---

## 🚀 Key Features

*   **Multi-Interface Control**: Choose between a high-speed **CLI**, a sleek **TUI Dashboard**, or a robust **MCP Server**.
*   **Intelligent Auto-Repo Detection**: Automatically resolves target GitHub repositories from local `.git` metadata.
*   **Real-time Activity Streams**: Monitor Jules' progress (Planning, Executing, Validating) with live updates in the TUI.
*   **Agent Integration**: Built-in **MCP Server** (Model Context Protocol) allows AI agents (like Claude or Gemini) to orchestrate Jules sessions autonomously.
*   **AI Tool Skill**: Includes a structured `skill/` library to prime AI assistants on optimal Jules usage patterns.
*   **Local Workspace Sync**: Seamlessly fetch and checkout Jules' remote work branches with a single command.
*   **Termux First**: Uses absolute paths, ANSI colorized output, and zero `stdout` pollution for a premium mobile experience.

---

## 📦 Installation

### Prerequisites

*   **Termux** (Android)
*   **Git**
*   **uv** (The high-performance Python package manager)

### Quick Install

```bash
# Update Termux and install dependencies
pkg update && pkg upgrade
pkg install uv clang python-numpy git -y

# Install jules-cli globally (requires Python 3.13+)
uv tool install --python 3.13 jules-cli --from git+https://github.com/ray0404/Jules
```

---

## 🛠️ Getting Started

### 1. Initialization
First, link your Google Jules API Key and establish a default repository.
```bash
jules-cli init
```

### 2. Choose Your Interface

#### **A. The CLI (Command Line Interface)**
Perfect for rapid execution and scripting.
```bash
# Create a coding session
jules-cli session create --prompt "Fix the race condition in the cache" --branch "main"

# Check status
jules-cli session status <session_id>

# Pull changes locally
jules-cli pull <session_id>
```

#### **B. The TUI (Terminal User Interface)**
A powerful visual dashboard for session management and activity tracking.
```bash
jules-cli tui
```
*   **Navigation**: Use arrow keys/mouse to select sessions.
*   **Hotkeys**: `n` (New Session), `r` (Refresh), `a` (Approve Plan), `q` (Quit).

#### **C. The MCP Server**
Expose Jules tools to your favorite AI agents.
```bash
jules-mcp
```
Configure your AI client (e.g., Claude Desktop) to use `uv run jules-mcp` as a tool provider.

---

## 📂 Documentation

*   **[User Guide](docs/USER_GUIDE.md)**: Comprehensive walkthrough of features and typical workflows.
*   **[Man Page](docs/jules-cli.1.md)**: Technical reference for all commands and flags.
*   **[API Reference](docs/JulesAPI.md)**: Deep dive into the underlying Google Jules REST API.
*   **[AI Tool Skill](skill/SKILL.md)**: Instructions for priming AI agents to use this suite.

---

## ⚙️ Configuration & Logging

All persistent data is stored in a secure, non-polluting directory:
*   **Path**: `~/.config/jules-cli/`
*   **`config.json`**: Stores your API key and default repository source.
*   **`debug.log`**: Detailed transaction logs, raw JSON responses, and stack traces. Use `tail -f ~/.config/jules-cli/debug.log` for real-time debugging.

---

## ⚖️ License

Distributed under the **MIT License**. See `LICENSE` for more information.

Developed by **ray0404**.
