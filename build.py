"""
Build a standalone portable Windows executable (MT5_Connect_MCP.exe)
bundling the PyQt6 Setup GUI + metatrader-mcp-server + tradememory-protocol.

Usage:
    pip install -r requirements.txt pyinstaller
    python build.py
"""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

PROJECT_DIR = Path(__file__).parent
OUTPUT_NAME = "MT5_Connect_MCP"


def build() -> None:
    collect_pkgs = [
        "metatrader_mcp",
        "metatrader_client",
        "tradememory",
        "fastmcp",
        "mcp",
        "click",
        "dotenv",
        "httpx",
        "httpcore",
        "pydantic",
        "pydantic_settings",
        "starlette",
        "sse_starlette",
        "anyio",
    ]
    hidden_imports = [
        "PyQt6",
        "MetaTrader5",
        "metatrader_mcp.cli",
        "metatrader_mcp.server",
        "tradememory.mcp_server",
        "uvicorn",
        "uvicorn.logging",
        "uvicorn.loops.auto",
        "uvicorn.protocols.http.auto",
        "uvicorn.lifespan.on",
    ]
    excludes = [
        "torch",
        "scipy",
        "matplotlib",
        "cv2",
        "sklearn",
        "tensorflow",
        "tkinter",
        "pytest",
        "PySide6",
        "PyQt5",
    ]

    cmd = [
        sys.executable,
        "-m",
        "PyInstaller",
        "--noconfirm",
        "--clean",
        "--onefile",
        "--windowed",
        "--name",
        OUTPUT_NAME,
        "--add-data",
        f"{PROJECT_DIR / 'app' / 'gui' / 'style.qss'};app/gui",
    ]

    icon_path = PROJECT_DIR / "app_icon.ico"
    if icon_path.exists():
        cmd.extend(["--icon", str(icon_path), "--add-data", f"{icon_path};."])

    # Bundle essential PyQt6 Qt6 platform/style/image plugins so GUI boots cleanly on every Windows PC
    import PyQt6
    qt_plugins_root = Path(PyQt6.__file__).parent / "Qt6" / "plugins"
    for sub in ("platforms", "styles", "imageformats", "iconengines"):
        sub_dir = qt_plugins_root / sub
        if sub_dir.is_dir():
            cmd.extend(["--add-binary", f"{sub_dir};PyQt6/Qt6/plugins/{sub}"])

    # Auto-include Conda/Anaconda runtime DLLs (ffi, sqlite3, bz2, lzma, openssl) if present
    conda_bin = Path(sys.base_prefix) / "Library" / "bin"
    if conda_bin.is_dir():
        for dll_name in (
            "ffi.dll",
            "ffi-7.dll",
            "ffi-8.dll",
            "sqlite3.dll",
            "libbz2.dll",
            "LIBBZ2.dll",
            "liblzma.dll",
            "libssl-1_1-x64.dll",
            "libcrypto-1_1-x64.dll",
            "libssl-3-x64.dll",
            "libcrypto-3-x64.dll",
            "libexpat.dll",
        ):
            dll_path = conda_bin / dll_name
            if dll_path.is_file():
                cmd.extend(["--add-binary", f"{dll_path};."])

    for pkg in collect_pkgs:
        cmd.extend(["--collect-all", pkg])
    for mod in hidden_imports:
        cmd.extend(["--hidden-import", mod])
    for ex in excludes:
        cmd.extend(["--exclude-module", ex])

    cmd.append(str(PROJECT_DIR / "main.py"))

    print("Building standalone executable:", OUTPUT_NAME)
    subprocess.check_call(cmd, cwd=str(PROJECT_DIR))
    print(f"Done -> {PROJECT_DIR / 'dist' / (OUTPUT_NAME + '.exe')}")


if __name__ == "__main__":
    build()
