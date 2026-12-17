"""
MT5 Connect MCP — Pure MetaTrader 5 + TradeMemory MCP Auto-Setup Utility
Publisher: Riyadiquant Software (MIT License)

Entrypoints:
  python main.py                    -> Launch PyQt6 Setup & MCP Launcher GUI
  python main.py --mcp-server ...   -> Run embedded metatrader-mcp-server CLI
  python main.py --tradememory-mcp  -> Run embedded tradememory-protocol MCP server
"""

from __future__ import annotations

import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path


def _base_dir() -> Path:
    if getattr(sys, "frozen", False):
        return Path(getattr(sys, "_MEIPASS", Path(sys.executable).parent))
    return Path(__file__).resolve().parent


def _run_mcp_server() -> None:
    """Run the metatrader-mcp-server CLI entrypoint."""
    if sys.stderr is None:
        sys.stderr = open(os.devnull, "w", encoding="utf-8")

    sys.argv = [sys.argv[0]] + [arg for arg in sys.argv[1:] if arg != "--mcp-server"]
    from metatrader_mcp.cli import main as mcp_main

    mcp_main()


def _run_tradememory_mcp() -> None:
    """Run the TradeMemory Protocol MCP server entrypoint."""
    if sys.stderr is None:
        sys.stderr = open(os.devnull, "w", encoding="utf-8")

    args = [arg for arg in sys.argv[1:] if arg != "--tradememory-mcp"]
    sys.argv = [sys.argv[0]] + args
    try:
        from tradememory.mcp_server import main as tm_main

        tm_main()
    except ImportError:
        tm_bin = shutil.which("tradememory-protocol")
        if tm_bin:
            sys.exit(subprocess.call([tm_bin, *args]))
        raise RuntimeError(
            "TradeMemory MCP is not installed. Run: pip install tradememory-protocol"
        )


def _run_gui() -> None:
    """Launch the PyQt6 MCP Auto-Setup desktop utility."""
    log_path = os.path.join(tempfile.gettempdir(), "mt5_connect_mcp.log")
    if sys.stdout is None:
        sys.stdout = open(log_path, "w", encoding="utf-8")
    if sys.stderr is None:
        sys.stderr = sys.stdout

    base_dir = _base_dir()

    if getattr(sys, "frozen", False):
        qt_bin = base_dir / "PyQt6" / "Qt6" / "bin"
        if qt_bin.is_dir():
            os.environ["PATH"] = str(qt_bin) + os.pathsep + os.environ.get("PATH", "")
            if hasattr(os, "add_dll_directory"):
                try:
                    os.add_dll_directory(str(qt_bin))
                except OSError:
                    pass
        qt_plugins = base_dir / "PyQt6" / "Qt6" / "plugins"
        if qt_plugins.is_dir():
            os.environ["QT_PLUGIN_PATH"] = str(qt_plugins)
            if (qt_plugins / "platforms").is_dir():
                os.environ["QT_QPA_PLATFORM_PLUGIN_PATH"] = str(qt_plugins / "platforms")

    from PyQt6.QtGui import QIcon
    from PyQt6.QtWidgets import QApplication
    from app.gui.main_window import AppWindow

    app = QApplication(sys.argv)
    icon_path = base_dir / "app_icon.ico"
    if icon_path.exists():
        app.setWindowIcon(QIcon(str(icon_path)))

    window = AppWindow()
    window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    if "--mcp-server" in sys.argv:
        _run_mcp_server()
    elif "--tradememory-mcp" in sys.argv:
        _run_tradememory_mcp()
    else:
        _run_gui()
