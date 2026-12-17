"""
MT5 Manager — Lightweight wrapper around the MetaTrader5 Python API.
Handles auto-detection of terminal64.exe, login verification, and clean disconnect.
"""

from __future__ import annotations

import glob
import os

try:
    import MetaTrader5 as mt5

    _MT5_AVAILABLE = True
except ImportError:
    _MT5_AVAILABLE = False


class MT5Manager:
    """Manages MetaTrader 5 terminal discovery and connection verification."""

    def __init__(self) -> None:
        self.connected: bool = False
        self.account_info: dict | None = None

    @staticmethod
    def find_mt5_terminal() -> str:
        """Locate ``terminal64.exe`` across common Windows install paths."""
        candidates: list[str] = [
            os.path.expandvars(r"%ProgramFiles%\MetaTrader 5\terminal64.exe"),
            os.path.expandvars(r"%ProgramFiles%\MetaTrader 5 EXNESS\terminal64.exe"),
            os.path.expandvars(r"%ProgramFiles(x86)%\MetaTrader 5\terminal64.exe"),
            os.path.expandvars(r"%ProgramFiles%\MetaTrader 5 - ICMarkets\terminal64.exe"),
            os.path.expandvars(r"%ProgramFiles%\Exness MetaTrader 5\terminal64.exe"),
        ]
        for path in candidates:
            if os.path.isfile(path):
                return path

        for drive in ("C", "D", "E"):
            patterns = [
                f"{drive}:\\Program Files\\*MetaTrader*\\terminal64.exe",
                f"{drive}:\\Program Files (x86)\\*MetaTrader*\\terminal64.exe",
                f"{drive}:\\*MetaTrader*\\terminal64.exe",
            ]
            for pat in patterns:
                results = glob.glob(pat)
                if results:
                    return results[0]
        return ""

    def connect(
        self,
        login: str,
        password: str,
        server: str,
        path: str | None = None,
    ) -> tuple[bool, str]:
        """Initialize the MT5 terminal and verify credentials."""
        if not _MT5_AVAILABLE:
            return (
                False,
                "MetaTrader5 package not installed. Run: pip install MetaTrader5",
            )

        try:
            init_kwargs: dict = {}
            if path:
                cleaned = path.strip('"').strip("'")
                if os.path.isdir(cleaned):
                    exe = os.path.join(cleaned, "terminal64.exe")
                    if os.path.isfile(exe):
                        cleaned = exe
                init_kwargs["path"] = cleaned

            if not mt5.initialize(**init_kwargs):
                return False, f"MT5 init failed: {mt5.last_error()}"

            if not mt5.login(login=int(login), password=password, server=server):
                err = mt5.last_error()
                mt5.shutdown()
                return False, f"MT5 login failed: {err}"

            info = mt5.account_info()
            if info is None:
                mt5.shutdown()
                return False, "Connected, but could not retrieve MT5 account info."

            self.account_info = {
                "name": info.name,
                "login": info.login,
                "balance": info.balance,
                "equity": info.equity,
                "leverage": info.leverage,
                "server": info.server,
                "currency": info.currency,
            }
            self.connected = True
            return True, "Connected successfully"
        except Exception as exc:  # noqa: BLE001
            return False, str(exc)

    def disconnect(self) -> None:
        if _MT5_AVAILABLE:
            try:
                mt5.shutdown()
            except Exception:  # noqa: BLE001
                pass
        self.connected = False
        self.account_info = None
