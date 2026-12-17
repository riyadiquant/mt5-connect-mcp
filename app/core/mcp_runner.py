"""
MCP Runner — Start / stop metatrader-mcp-server in SSE or stdio mode
and capture its stderr logs for live troubleshooting.
"""

from __future__ import annotations

import os
import socket
import subprocess
import sys
import tempfile
import threading


class MCPRunner:
    """Manages the local MetaTrader 5 MCP server subprocess."""

    def __init__(self) -> None:
        self.process: subprocess.Popen | None = None
        self.log_lines: list[str] = []
        self.active_url: str = ""
        self._reader_thread: threading.Thread | None = None

    @staticmethod
    def _find_free_port(start_port: int = 8080) -> int:
        for p in range(start_port, start_port + 100):
            with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
                if s.connect_ex(("127.0.0.1", p)) != 0:
                    return p
        return start_port

    def start_server(
        self,
        login: str,
        password: str,
        server: str,
        mt5_path: str = "",
        transport: str = "sse",
        host: str = "127.0.0.1",
        port: int = 8080,
    ) -> tuple[bool, str]:
        if self.is_running():
            return False, "MCP server is already running."

        if transport == "sse":
            port = self._find_free_port(port)

        if getattr(sys, "frozen", False):
            cmd = [sys.executable, "--mcp-server"]
        else:
            main_py = os.path.abspath(
                os.path.join(os.path.dirname(__file__), "..", "..", "main.py")
            )
            cmd = [sys.executable, main_py, "--mcp-server"]

        cmd.extend(["--login", str(login), "--password", password, "--server", server])

        if mt5_path:
            cleaned = mt5_path.strip('"').strip("'")
            if os.path.isdir(cleaned):
                exe = os.path.join(cleaned, "terminal64.exe")
                if os.path.isfile(exe):
                    cleaned = exe
            if os.name == "nt":
                try:
                    import ctypes

                    buf = ctypes.create_unicode_buffer(260)
                    if ctypes.windll.kernel32.GetShortPathNameW(cleaned, buf, 260) and buf.value:
                        cleaned = buf.value
                except Exception:
                    pass
            cmd.extend(["--path", cleaned])

        if transport == "sse":
            cmd.extend(["--transport", "sse", "--host", host, "--port", str(port)])
            self.active_url = f"http://{host}:{port}/sse"
        else:
            cmd.extend(["--transport", "stdio"])
            self.active_url = "stdio"

        try:
            creation_flags = subprocess.CREATE_NO_WINDOW if os.name == "nt" else 0
            self.process = subprocess.Popen(
                cmd,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.PIPE,
                text=True,
                creationflags=creation_flags,
            )
            self.log_lines = [f"[MT5 Connect MCP] Started PID {self.process.pid} ({self.active_url})"]
            self._reader_thread = threading.Thread(target=self._read_stderr, daemon=True)
            self._reader_thread.start()
            return True, f"Running on {self.active_url} (PID {self.process.pid})"
        except Exception as exc:  # noqa: BLE001
            self.active_url = ""
            return False, str(exc)

    def stop_server(self) -> tuple[bool, str]:
        if self.process is None:
            return False, "No MCP server running."
        self.process.terminate()
        try:
            self.process.wait(timeout=5)
        except subprocess.TimeoutExpired:
            self.process.kill()
            self.process.wait(timeout=3)
        self.process = None
        self.active_url = ""
        self.log_lines.append("[MT5 Connect MCP] Server stopped.")
        return True, "Server stopped."

    def is_running(self) -> bool:
        return self.process is not None and self.process.poll() is None

    def get_log(self) -> str:
        return "\n".join(self.log_lines[-80:])

    def _read_stderr(self) -> None:
        if self.process is None or self.process.stderr is None:
            return
        try:
            log_path = os.path.join(tempfile.gettempdir(), "mt5_connect_mcp_server.log")
            with open(log_path, "w", encoding="utf-8") as fh:
                for line in self.process.stderr:
                    fh.write(line)
                    fh.flush()
                    self.log_lines.append(line.rstrip())
                    if len(self.log_lines) > 250:
                        self.log_lines.pop(0)
        except (ValueError, OSError):
            pass
