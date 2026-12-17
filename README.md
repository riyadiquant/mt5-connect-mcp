# MT5 Connect MCP — Pure MetaTrader 5 + TradeMemory Auto-Setup

A lightweight, **pure MCP connection & auto-configuration desktop utility** that connects **MetaTrader 5 (MT5)** and optional **TradeMemory Protocol** via **Model Context Protocol (MCP)** to your favorite AI coding and agent platforms — with **zero extra strategy/EA bloat**.

Built by **Riyadiquant Software** · **MIT License**

---

## Supported AI Platforms (1-Click Auto-Configure)

| AI Platform | Config File Managed Automatically | Format |
| :--- | :--- | :--- |
| **Google Antigravity** | `~/.gemini/antigravity/mcp_config.json` (or `~/.gemini/config/mcp_config.json`) | JSON |
| **Claude Desktop** | `%APPDATA%\Claude\claude_desktop_config.json` | JSON |
| **Claude Code CLI** | `~/.claude.json` | JSON |
| **Cursor** | `~/.cursor/mcp.json` | JSON |
| **Windsurf** | `~/.codeium/windsurf/mcp_config.json` | JSON |
| **VS Code (GitHub Copilot)** | `%APPDATA%\Code\User\mcp.json` | JSON |
| **OpenAI Codex CLI** | `~/.codex/config.toml` | TOML |

---

## What This Tool Does (Pure MCP Only)

1. **Auto-Detect & Verify MetaTrader 5:** Automatically finds `terminal64.exe` (Standard or Portable), verifies your MT5 Login / Password / Broker Server, and resolves Windows short paths safely.
2. **Safe 1-Click MCP Config Generation:**
   - Previews the exact JSON/TOML configuration with your password masked.
   - Automatically creates a timestamped backup (`*.backup_YYYYMMDD_HHMMSS.*`) before modifying any existing AI platform config.
   - Merges cleanly without erasing your other installed MCP servers.
3. **Optional TradeMemory Protocol MCP Toggle:** Check or uncheck **Include TradeMemory Protocol MCP (`tradememory`)** to configure persistent trading memory & decision audit trails alongside `metatrader` in one click.
4. **Local SSE MCP Launcher + Live Logs:** Optionally start/stop `metatrader-mcp-server` in local SSE mode (`http://127.0.0.1:8080/sse`) with live stderr logs for debugging.

---

## Quick Start (Windows + Python 3.10–3.12)

```bash
git clone https://github.com/riyadiquant/mt5-connect-mcp.git
cd mt5-connect-mcp
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python main.py
```

Or simply double-click `RUN_APP.bat`.

### Build a Standalone Portable `.exe` (Optional)
```bash
pip install pyinstaller
python build.py
```
The compiled portable executable is saved to `dist/MT5_Connect_MCP.exe`.

---

## Upstream Credits & Open-Source Attributions

This project is a clean GUI setup wrapper that connects two open-source MIT-licensed MCP servers:
- **MetaTrader MCP Server:** [`ariadng/metatrader-mcp-server`](https://github.com/ariadng/metatrader-mcp-server) (MIT License)
- **TradeMemory Protocol:** [`mnemox-ai/tradememory-protocol`](https://github.com/mnemox-ai/tradememory-protocol) (MIT License)

See [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md) and [LICENSE](LICENSE) for full details.

> **Disclaimer:** *MetaTrader 5 (MT5)* is a trademark of MetaQuotes Ltd. This tool is strictly a local Model Context Protocol (MCP) connectivity helper and does not provide financial advice or automated trading guarantees.
