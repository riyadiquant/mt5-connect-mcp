"""
Config Writer — Generates, previews, backs up, and writes MCP configuration files
for MetaTrader 5 MCP + optional TradeMemory Protocol MCP across AI clients:
  - Google Antigravity
  - Claude Desktop
  - Claude Code
  - Cursor
  - Windsurf
  - VS Code (GitHub Copilot)
  - OpenAI Codex CLI
"""

from __future__ import annotations

import importlib.util
import json
import os
import shutil
import sys
from datetime import datetime
from pathlib import Path

_APPDATA = os.environ.get("APPDATA", "")


def _resolve_antigravity_config_path() -> Path:
    """Detect the active Antigravity MCP config path on Windows/macOS/Linux."""
    candidates = [
        Path.home() / ".gemini" / "antigravity" / "mcp_config.json",
        Path.home() / ".gemini" / "config" / "mcp_config.json",
    ]
    for p in candidates:
        if p.exists():
            return p
    return candidates[0]


PLATFORMS: dict[str, dict] = {
    "antigravity": {
        "name": "Google Antigravity",
        "config_path": _resolve_antigravity_config_path(),
        "format": "json",
        "root_key": "mcpServers",
        "description": "Google Antigravity AI coding & agent environment",
        "restart_hint": "Reload the MCP Servers panel or restart Antigravity.",
    },
    "claude_desktop": {
        "name": "Claude Desktop",
        "config_path": Path(_APPDATA) / "Claude" / "claude_desktop_config.json",
        "format": "json",
        "root_key": "mcpServers",
        "description": "Anthropic Claude Desktop application",
        "restart_hint": "Fully quit and restart Claude Desktop.",
    },
    "claude_code": {
        "name": "Claude Code",
        "config_path": Path.home() / ".claude.json",
        "format": "json",
        "root_key": "mcpServers",
        "description": "Anthropic Claude Code CLI",
        "restart_hint": "Start a new 'claude' CLI session to load the updated MCP servers.",
    },
    "cursor": {
        "name": "Cursor",
        "config_path": Path.home() / ".cursor" / "mcp.json",
        "format": "json",
        "root_key": "mcpServers",
        "description": "Cursor AI IDE",
        "restart_hint": "Open Cursor Settings -> MCP -> Refresh or restart Cursor.",
    },
    "windsurf": {
        "name": "Windsurf",
        "config_path": Path.home() / ".codeium" / "windsurf" / "mcp_config.json",
        "format": "json",
        "root_key": "mcpServers",
        "description": "Windsurf AI IDE",
        "restart_hint": "Refresh MCP Servers in Windsurf or restart Windsurf.",
    },
    "vscode": {
        "name": "VS Code",
        "config_path": Path(_APPDATA) / "Code" / "User" / "mcp.json",
        "format": "json",
        "root_key": "servers",
        "description": "Visual Studio Code with GitHub Copilot MCP",
        "restart_hint": "Reload VS Code window (Ctrl+Shift+P -> Developer: Reload Window).",
    },
    "codex": {
        "name": "OpenAI Codex CLI",
        "config_path": Path.home() / ".codex" / "config.toml",
        "format": "toml",
        "root_key": "mcp_servers",
        "description": "OpenAI Codex CLI",
        "restart_hint": "Start a new 'codex' CLI session to load the updated MCP servers.",
    },
}


class ConfigWriter:
    """Generates and writes platform-specific MCP configuration files."""

    @staticmethod
    def get_all_platforms() -> dict[str, dict]:
        return PLATFORMS

    @staticmethod
    def get_platform_info(platform_key: str) -> dict | None:
        return PLATFORMS.get(platform_key)

    @staticmethod
    def check_config_exists(platform_key: str) -> bool:
        info = PLATFORMS.get(platform_key)
        if info is None:
            return False
        p = info["config_path"]
        return p.exists() and p.stat().st_size > 0

    @staticmethod
    def check_mt5_mcp_installed() -> bool:
        if getattr(sys, "frozen", False):
            return True
        return (
            importlib.util.find_spec("metatrader_mcp") is not None
            or shutil.which("metatrader-mcp-server") is not None
        )

    @staticmethod
    def check_tradememory_installed() -> bool:
        if getattr(sys, "frozen", False):
            return True
        return (
            importlib.util.find_spec("tradememory") is not None
            or shutil.which("tradememory-protocol") is not None
        )

    @staticmethod
    def _get_command_and_prefix() -> tuple[str, list[str]]:
        if getattr(sys, "frozen", False):
            return sys.executable, ["--mcp-server"]
        main_py = str(Path(__file__).resolve().parents[2] / "main.py")
        return sys.executable, [main_py, "--mcp-server"]

    @staticmethod
    def _to_windows_short_path(raw_path: str) -> str:
        cleaned = raw_path.strip('"').strip("'")
        if os.path.isdir(cleaned):
            candidate = os.path.join(cleaned, "terminal64.exe")
            if os.path.isfile(candidate):
                cleaned = candidate
        if os.name == "nt":
            try:
                import ctypes

                buf = ctypes.create_unicode_buffer(260)
                if ctypes.windll.kernel32.GetShortPathNameW(cleaned, buf, 260) and buf.value:
                    return buf.value
            except Exception:
                pass
        return cleaned

    @classmethod
    def _mt5_entry(
        cls,
        login: str,
        password: str,
        server: str,
        mt5_path: str = "",
    ) -> dict:
        command, prefix_args = cls._get_command_and_prefix()
        args = [
            *prefix_args,
            "--login",
            str(login),
            "--password",
            password,
            "--server",
            server,
            "--transport",
            "stdio",
        ]
        if mt5_path:
            args.extend(["--path", cls._to_windows_short_path(mt5_path)])
        return {"command": command, "args": args}

    @classmethod
    def _tradememory_entry(cls) -> dict:
        """Return MCP config entry for TradeMemory Protocol."""
        tm_cli = shutil.which("tradememory-protocol")
        if tm_cli and not getattr(sys, "frozen", False):
            return {"command": tm_cli, "args": []}

        if getattr(sys, "frozen", False):
            return {"command": sys.executable, "args": ["--tradememory-mcp"]}
        main_py = str(Path(__file__).resolve().parents[2] / "main.py")
        return {"command": sys.executable, "args": [main_py, "--tradememory-mcp"]}

    @classmethod
    def get_config_preview(
        cls,
        platform_key: str,
        login: str,
        password: str,
        server: str,
        mt5_path: str = "",
        include_tradememory: bool = True,
    ) -> str:
        """Return a masked preview of the config that will be written."""
        info = PLATFORMS[platform_key]
        entry = cls._mt5_entry(login, "••••••••", server, mt5_path)

        if info["format"] == "json":
            servers_map: dict = {"metatrader": entry}
            if include_tradememory:
                servers_map["tradememory"] = cls._tradememory_entry()
            return json.dumps({info["root_key"]: servers_map}, indent=2)

        args_str = ", ".join(json.dumps(a) for a in entry["args"])
        preview = (
            f'[{info["root_key"]}.metatrader]\n'
            f'command = {json.dumps(entry["command"])}\n'
            f"args = [{args_str}]\n"
            "startup_timeout_sec = 60\n"
            "enabled = true"
        )
        if include_tradememory:
            tm = cls._tradememory_entry()
            tm_args = ", ".join(json.dumps(a) for a in tm["args"])
            preview += (
                f'\n\n[{info["root_key"]}.tradememory]\n'
                f'command = {json.dumps(tm["command"])}\n'
                f"args = [{tm_args}]\n"
                "startup_timeout_sec = 60\n"
                "enabled = true"
            )
        return preview

    @classmethod
    def backup_config(cls, platform_key: str) -> str | None:
        info = PLATFORMS[platform_key]
        p = info["config_path"]
        if p.exists() and p.stat().st_size > 0:
            ts = datetime.now().strftime("%Y%m%d_%H%M%S")
            backup = p.with_name(f"{p.stem}.backup_{ts}{p.suffix}")
            shutil.copy2(p, backup)
            return str(backup)
        return None

    @classmethod
    def write_config(
        cls,
        platform_key: str,
        login: str,
        password: str,
        server: str,
        mt5_path: str = "",
        include_tradememory: bool = True,
    ) -> tuple[bool, str]:
        """Backup existing config and merge MT5 (+ optional TradeMemory) MCP entries."""
        info = PLATFORMS[platform_key]
        entry = cls._mt5_entry(login, password, server, mt5_path)
        cls.backup_config(platform_key)
        tm_entry = cls._tradememory_entry() if include_tradememory else None

        if info["format"] == "json":
            return cls._write_json(info["config_path"], info["root_key"], entry, tm_entry)
        return cls._write_toml(info["config_path"], entry, tm_entry)

    @staticmethod
    def _write_json(
        path: Path,
        root_key: str,
        entry: dict,
        tm_entry: dict | None = None,
    ) -> tuple[bool, str]:
        existing: dict = {}
        if path.exists() and path.stat().st_size > 0:
            try:
                with open(path, "r", encoding="utf-8") as fh:
                    existing = json.load(fh)
            except (json.JSONDecodeError, OSError):
                existing = {}

        if root_key not in existing or not isinstance(existing[root_key], dict):
            existing[root_key] = {}
        existing[root_key]["metatrader"] = entry
        if tm_entry is not None:
            existing[root_key]["tradememory"] = tm_entry
        else:
            existing[root_key].pop("tradememory", None)

        path.parent.mkdir(parents=True, exist_ok=True)
        with open(path, "w", encoding="utf-8") as fh:
            json.dump(existing, fh, indent=2)
        return True, str(path)

    @staticmethod
    def _write_toml(
        path: Path,
        entry: dict,
        tm_entry: dict | None = None,
    ) -> tuple[bool, str]:
        path.parent.mkdir(parents=True, exist_ok=True)
        existing = ""
        if path.exists():
            with open(path, "r", encoding="utf-8") as fh:
                existing = fh.read()

        lines = existing.splitlines(keepends=True)
        filtered: list[str] = []
        skip = False
        for line in lines:
            st = line.strip()
            if st.startswith("[mcp_servers.metatrader]") or st.startswith("[mcp_servers.tradememory]"):
                skip = True
                continue
            if skip and st.startswith("["):
                skip = False
            if not skip:
                filtered.append(line)

        args_str = ", ".join(json.dumps(a) for a in entry["args"])
        section = (
            "\n[mcp_servers.metatrader]\n"
            f'command = {json.dumps(entry["command"])}\n'
            f"args = [{args_str}]\n"
            "startup_timeout_sec = 60\n"
            "enabled = true\n"
        )
        if tm_entry is not None:
            tm_args = ", ".join(json.dumps(a) for a in tm_entry["args"])
            section += (
                "\n[mcp_servers.tradememory]\n"
                f'command = {json.dumps(tm_entry["command"])}\n'
                f"args = [{tm_args}]\n"
                "startup_timeout_sec = 60\n"
                "enabled = true\n"
            )
        filtered.append(section)

        with open(path, "w", encoding="utf-8") as fh:
            fh.writelines(filtered)
        return True, str(path)
