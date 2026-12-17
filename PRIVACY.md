# Privacy Policy — MT5 Connect MCP

**Effective Date:** December 18, 2026  
**Publisher:** Riyadiquant Software (`riyadiquant@gmail.com`)

**MT5 Connect MCP** operates **100% locally on your own computer**.

## 1. Zero Telemetry & Zero External Data Collection
- MT5 Connect MCP does **NOT** send your MetaTrader 5 Login, Password, Broker Server, terminal paths, account balance, or trade history to any Riyadiquant Software server or third-party analytics endpoint.
- There are **no tracking pixels, crash telemetry servers, or remote analytics** inside this application.

## 2. Local Credential & Config Storage
- If you check **"Remember credentials locally on this PC"**, your inputs are stored locally in Windows user settings (`QSettings` under `RiyadiquantSoftware\MT5ConnectMCP`).
- When you click **Auto-Configure**, your MCP configuration is written strictly to the local configuration file on your PC for your chosen AI client (e.g., `mcp_config.json`, `claude_desktop_config.json`, `config.toml`), with a local timestamped backup created alongside it.
- Preview screens mask your MT5 password (`••••••••`), and you can delete saved credentials or MCP configuration entries at any time on your machine.

## 3. Third-Party AI Platforms & TradeMemory
- Once configured, your chosen AI platform (Antigravity, Claude, Cursor, Windsurf, VS Code, or Codex) communicates locally with `metatrader-mcp-server` and (if enabled) `tradememory-protocol` (`~/.tradememory/tradememory.db` stored locally on your disk).
- Any prompts or trading data you subsequently share with an external LLM provider are governed by that AI platform's own privacy policy.
