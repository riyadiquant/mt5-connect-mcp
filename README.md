<p align="center">
  <img src="docs/logo.png" alt="MT5 Connect MCP Official Icon" width="128" />
</p>

<h1 align="center">MT5 Connect MCP</h1>

<p align="center">
  <strong>Pure MetaTrader 5 + TradeMemory Protocol MCP Auto-Setup Utility</strong><br/>
  Connect MetaTrader 5 directly to <strong>Google Antigravity</strong>, <strong>Claude Desktop</strong>, <strong>Claude Code</strong>, <strong>Cursor</strong>, <strong>Windsurf</strong>, <strong>VS Code</strong>, and <strong>OpenAI Codex</strong> in 30 seconds — zero EA/strategy bloat.
</p>

<p align="center">
  <a href="https://github.com/riyadiquant/mt5-connect-mcp/releases/latest">
    <img src="https://img.shields.io/github/v/release/riyadiquant/mt5-connect-mcp?style=for-the-badge&color=00F0FF&label=Latest%20Release" alt="Latest Release" />
  </a>
  <a href="https://github.com/riyadiquant/mt5-connect-mcp/releases/latest/download/MT5_Connect_MCP.exe">
    <img src="https://img.shields.io/badge/Windows-Download%20Portable%20EXE-22C55E?style=for-the-badge&logo=windows&logoColor=white" alt="Download Portable EXE" />
  </a>
  <a href="LICENSE">
    <img src="https://img.shields.io/badge/License-MIT-38BDF8?style=for-the-badge" alt="MIT License" />
  </a>
  <img src="https://img.shields.io/badge/Python-3.10%20--%203.12-1E293B?style=for-the-badge&logo=python&logoColor=00F0FF" alt="Python 3.10-3.12" />
</p>

<p align="center">
  <img src="docs/banner.png" alt="MT5 Connect MCP Architecture Overview" width="920" />
</p>

### Official Full-Feature Product Demo (78s Narrated HD Reels · 1080×1920 60fps)

<p align="center">
  <a href="https://github.com/riyadiquant/mt5-connect-mcp/releases/latest/download/MT5-Connect-MCP-Demo-Reels.mp4">
    <img src="docs/demo-preview.gif" alt="MT5 Connect MCP Animated Demo Preview" width="300" />
  </a>
</p>

<p align="center">
  <a href="https://github.com/riyadiquant/mt5-connect-mcp/releases/latest/download/MT5-Connect-MCP-Demo-Reels.mp4">
    <img src="https://img.shields.io/badge/%E2%96%B6%20Watch%20Full%20Narrated%20HD%20Demo-1080x1920%2060fps%20MP4-00F0FF?style=for-the-badge&logo=youtube&logoColor=061019" alt="Watch Full Narrated HD Demo MP4" />
  </a>
</p>

---

## Direct Download (Zero Python Setup Required)

| Package | Platform | Download | Notes |
| :--- | :--- | :--- | :--- |
| **MT5_Connect_MCP.exe** | Windows 10 / 11 (x64) | [Download Portable EXE (Latest)](https://github.com/riyadiquant/mt5-connect-mcp/releases/latest/download/MT5_Connect_MCP.exe) | Self-contained portable app bundling GUI + `metatrader-mcp-server` + `tradememory-protocol` |
| **Python Source** | Windows 10 / 11 (Python 3.10–3.12) | `git clone https://github.com/riyadiquant/mt5-connect-mcp.git` | Clean lightweight source — installs upstream MCP servers directly from PyPI |

---

## Why MT5 Connect MCP?

Manually configuring MetaTrader 5 MCP servers across multiple AI clients is error-prone (escaping Windows paths with spaces, handling JSON vs TOML schemas, breaking existing MCP servers, or wiring TradeMemory separately).

**MT5 Connect MCP** focuses **100% on clean MCP connectivity** — nothing else:
- **Zero Strategy / EA Bloat:** No indicators, no chart daemons, no hidden trading scripts — purely a bridge and auto-configurator for MCP.
- **Auto-Detect Standard & Portable MT5:** Automatically locates `terminal64.exe`, verifies your MT5 credentials live, and converts paths with spaces into safe Windows short paths.
- **Safe Non-Destructive Config Writer:** Always previews the masked JSON/TOML output, automatically creates a timestamped backup (`*.backup_YYYYMMDD_HHMMSS.*`), and merges `metatrader` (+ optional `tradememory`) without wiping your other MCP servers.
- **Optional TradeMemory Protocol Toggle:** Enable or disable `tradememory-protocol` (persistent episodic/semantic trading memory + SHA-256 decision audit trail) with a single checkbox.
- **Built-In Local SSE Runner + Live Logs:** Test your MT5 MCP connection in local SSE mode (`http://127.0.0.1:8080/sse`) and inspect stderr logs directly inside the app.

---

## Supported AI Platforms (7 Clients)

| AI Platform | Auto-Managed Config File | Schema | Root Key |
| :--- | :--- | :--- | :--- |
| **Google Antigravity** | `~/.gemini/antigravity/mcp_config.json` *(or `~/.gemini/config/mcp_config.json`)* | JSON | `mcpServers` |
| **Claude Desktop** | `%APPDATA%\Claude\claude_desktop_config.json` | JSON | `mcpServers` |
| **Claude Code CLI** | `~/.claude.json` | JSON | `mcpServers` |
| **Cursor** | `~/.cursor/mcp.json` | JSON | `mcpServers` |
| **Windsurf** | `~/.codeium/windsurf/mcp_config.json` | JSON | `mcpServers` |
| **VS Code (GitHub Copilot)** | `%APPDATA%\Code\User\mcp.json` | JSON | `servers` |
| **OpenAI Codex CLI** | `~/.codex/config.toml` | TOML | `mcp_servers` |

---

## 3-Step Setup Workflow

1. **Step 1 — Connect MetaTrader 5:** Enter your MT5 Account Login, Password, and Broker Server. Your `terminal64.exe` path is auto-detected (or browse manually for Portable MT5 installations). Click **Verify & Connect MetaTrader 5**.
2. **Step 2 — Select AI Platform:** Pick **Google Antigravity**, **Claude Desktop**, **Claude Code**, **Cursor**, **Windsurf**, **VS Code**, or **OpenAI Codex**. Existing config files are highlighted automatically.
3. **Step 3 — Auto-Configure & Restart:** Toggle **Include TradeMemory Protocol MCP** if desired, inspect the masked config preview, click **Auto-Configure (Backup & Write MCP Config File)**, and restart/reload your AI client.

---

## Running or Building from Source

```bash
git clone https://github.com/riyadiquant/mt5-connect-mcp.git
cd mt5-connect-mcp
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python main.py
```

Or double-click `RUN_APP.bat`.

### Build Standalone Portable `.exe`
```bash
pip install pyinstaller
python build.py
```
The compiled portable executable is created at `dist/MT5_Connect_MCP.exe`.

---

## Legal, Privacy, License & Disclaimers

- **Publisher:** **Riyadiquant Software** (`© 2026`)
- **Open-Source License ([LICENSE](LICENSE)):** Licensed under the **MIT License**.
- **Privacy Policy ([PRIVACY.md](PRIVACY.md)):** Runs **100% locally** with zero telemetry, zero remote license checks, and zero data collection by Riyadiquant Software.
- **Upstream Open-Source Credits ([THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md)):** Wraps [`ariadng/metatrader-mcp-server`](https://github.com/ariadng/metatrader-mcp-server) *(MIT License)* and [`mnemox-ai/tradememory-protocol`](https://github.com/mnemox-ai/tradememory-protocol) *(MIT License — Copyright © 2026 Sean / Mnemox)*.

> **"AS IS" / NO WARRANTY & RISK DISCLAIMER:**  
> THIS SOFTWARE IS PROVIDED **"AS IS"**, WITHOUT WARRANTY OF ANY KIND, EXPRESS OR IMPLIED, INCLUDING BUT NOT LIMITED TO MERCHANTABILITY, FITNESS FOR A PARTICULAR PURPOSE, ACCURACY, OR NON-INFRINGEMENT.  
> MT5 Connect MCP is strictly a local Model Context Protocol (MCP) configuration helper and does **not** provide financial advice, investment management, trading signals, or profit guarantees. Automated or AI-assisted trading in Forex, CFDs, and Crypto carries extreme risk of total capital loss. Users assume 100% responsibility for all API keys, MT5 credentials, AI prompts, and trading actions executed through connected AI clients. *MetaTrader 5 (MT5)* is a trademark of MetaQuotes Ltd.; this project is independent and not affiliated with or endorsed by MetaQuotes Ltd.
