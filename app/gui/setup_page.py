from PyQt6.QtCore import Qt, QTimer
from PyQt6.QtGui import QGuiApplication
from PyQt6.QtWidgets import (
    QCheckBox,
    QFrame,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QScrollArea,
    QTextEdit,
    QVBoxLayout,
    QWidget,
)

from app.core.config_writer import ConfigWriter


class SetupPage(QWidget):
    """Pure MCP Setup & Local SSE Server Launcher page."""

    def __init__(self, app):
        super().__init__()
        self.app = app
        self._config_written = False
        self.init_ui()
        self._log_timer = QTimer(self)
        self._log_timer.timeout.connect(self._poll_server_logs)

    def init_ui(self):
        outer = QVBoxLayout(self)
        outer.setContentsMargins(0, 0, 0, 0)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        outer.addWidget(scroll)

        content = QWidget()
        scroll.setWidget(content)

        self.layout = QVBoxLayout(content)
        self.layout.setContentsMargins(36, 20, 36, 32)
        self.layout.setSpacing(12)

        self.lbl_title = QLabel("Setup MCP Connection")
        self.lbl_title.setProperty("class", "H1")
        self.layout.addWidget(self.lbl_title)

        self.lbl_path = QLabel("Config file:")
        self.lbl_path.setProperty("class", "Subtitle")
        self.lbl_path.setWordWrap(True)
        self.layout.addWidget(self.lbl_path)

        # Checklist card
        chk_box = QFrame()
        chk_box.setProperty("class", "GlassPanel")
        chk_layout = QVBoxLayout(chk_box)
        chk_layout.setContentsMargins(16, 14, 16, 14)
        chk_layout.setSpacing(6)

        lbl_chk = QLabel("MCP Readiness Checklist")
        lbl_chk.setProperty("class", "H2")
        chk_layout.addWidget(lbl_chk)

        self.chk_mt5 = QLabel("⬜ metatrader-mcp-server installed")
        self.chk_tm = QLabel("⬜ tradememory-protocol installed (optional)")
        self.chk_cfg = QLabel("⬜ MCP config file written")
        self.chk_restart = QLabel("⬜ Restart AI platform to load tools")
        for c in (self.chk_mt5, self.chk_tm, self.chk_cfg, self.chk_restart):
            c.setStyleSheet("font-size: 13px; color: #c9d1d9;")
            chk_layout.addWidget(c)

        self.layout.addWidget(chk_box)

        # TradeMemory toggle
        self.chk_include_tm = QCheckBox("Include TradeMemory Protocol MCP (persistent trading memory & audit trail)")
        self.chk_include_tm.setChecked(True)
        self.chk_include_tm.stateChanged.connect(self._refresh_preview)
        self.layout.addWidget(self.chk_include_tm)

        # Masked config preview
        prev_row = QHBoxLayout()
        lbl_preview = QLabel("Configuration Preview (password masked)")
        lbl_preview.setProperty("class", "H2")
        prev_row.addWidget(lbl_preview)
        prev_row.addStretch()
        self.btn_copy = QPushButton("Copy Preview")
        self.btn_copy.clicked.connect(self._copy_config)
        prev_row.addWidget(self.btn_copy)
        self.layout.addLayout(prev_row)

        self.txt_preview = QTextEdit()
        self.txt_preview.setReadOnly(True)
        self.txt_preview.setFixedHeight(165)
        self.layout.addWidget(self.txt_preview)

        # Primary Auto-Configure Action
        self.btn_auto = QPushButton("Auto-Configure (Backup & Write MCP Config File)")
        self.btn_auto.setProperty("class", "Primary")
        self.btn_auto.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_auto.clicked.connect(self._auto_configure)
        self.layout.addWidget(self.btn_auto)

        # Optional local SSE MCP server runner
        self.btn_server = QPushButton("Start Local MT5 MCP Server (SSE Mode)")
        self.btn_server.setProperty("class", "Success")
        self.btn_server.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_server.clicked.connect(self._toggle_server)
        self.layout.addWidget(self.btn_server)

        self.lbl_status = QLabel("⚫ Local SSE MCP Server: Stopped (stdio clients auto-launch automatically)")
        self.lbl_status.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.lbl_status.setWordWrap(True)
        self.layout.addWidget(self.lbl_status)

        self.txt_log = QTextEdit()
        self.txt_log.setReadOnly(True)
        self.txt_log.setFixedHeight(95)
        self.txt_log.setPlaceholderText("Live MCP server logs will appear here when SSE mode is running...")
        self.layout.addWidget(self.txt_log)

        self.lbl_hint = QLabel("")
        self.lbl_hint.setStyleSheet("color: #f0883e; font-size: 12px;")
        self.lbl_hint.setWordWrap(True)
        self.layout.addWidget(self.lbl_hint)

        btn_back = QPushButton("◀ Back to Platform Selection")
        btn_back.clicked.connect(lambda: self.app.show_page("platform"))
        self.layout.addWidget(btn_back)

    def on_show(self):
        pk = self.app.selected_platform
        if not pk:
            return

        info = ConfigWriter.get_platform_info(pk)
        if not info:
            return

        self.lbl_title.setText(f"Setup: {info['name']}")
        self.lbl_path.setText(f"Target config file: {info['config_path']}")
        self.lbl_hint.setText(f"Next step after Auto-Configure: {info['restart_hint']}")

        mt5_ok = ConfigWriter.check_mt5_mcp_installed()
        tm_ok = ConfigWriter.check_tradememory_installed()
        cfg_ok = self._config_written or ConfigWriter.check_config_exists(pk)

        self._update_check(self.chk_mt5, mt5_ok, "metatrader-mcp-server ready")
        self._update_check(self.chk_tm, tm_ok, "tradememory-protocol ready (optional)")
        self._update_check(self.chk_cfg, cfg_ok, "MCP config file present")
        self._update_check(self.chk_restart, False, f"Restart / reload {info['name']}")

        self._refresh_preview()
        self._refresh_server_ui()

    def _refresh_preview(self):
        pk = self.app.selected_platform
        creds = self.app.credentials
        if not pk or not creds:
            return
        preview = ConfigWriter.get_config_preview(
            pk,
            str(creds["login"]),
            str(creds["password"]),
            str(creds["server"]),
            str(creds.get("mt5_path", "")),
            include_tradememory=self.chk_include_tm.isChecked(),
        )
        self.txt_preview.setPlainText(preview)

    @staticmethod
    def _update_check(lbl: QLabel, done: bool, text: str):
        icon = "✅" if done else "⬜"
        color = "#3fb950" if done else "#8b949e"
        lbl.setText(f"{icon} {text}")
        lbl.setStyleSheet(f"color: {color}; font-size: 13px;")

    def _copy_config(self):
        QGuiApplication.clipboard().setText(self.txt_preview.toPlainText())
        self.btn_copy.setText("Copied!")
        QTimer.singleShot(1800, lambda: self.btn_copy.setText("Copy Preview"))

    def _auto_configure(self):
        pk = self.app.selected_platform
        creds = self.app.credentials
        if not pk or not creds:
            return
        try:
            ok, path = ConfigWriter.write_config(
                pk,
                str(creds["login"]),
                str(creds["password"]),
                str(creds["server"]),
                str(creds.get("mt5_path", "")),
                include_tradememory=self.chk_include_tm.isChecked(),
            )
            if ok:
                self._config_written = True
                self._update_check(self.chk_cfg, True, f"Written to {path}")
                self.btn_auto.setText("✅ Config Written Successfully (Backup Created)")
                self.btn_auto.setProperty("class", "Success")
                self.btn_auto.style().unpolish(self.btn_auto)
                self.btn_auto.style().polish(self.btn_auto)
                QTimer.singleShot(2800, self._reset_auto_btn)
        except Exception as exc:
            self.btn_auto.setText(f"Error: {str(exc)[:55]}")
            self.btn_auto.setProperty("class", "Danger")
            self.btn_auto.style().unpolish(self.btn_auto)
            self.btn_auto.style().polish(self.btn_auto)
            QTimer.singleShot(3200, self._reset_auto_btn)

    def _reset_auto_btn(self):
        self.btn_auto.setText("Auto-Configure (Backup & Write MCP Config File)")
        self.btn_auto.setProperty("class", "Primary")
        self.btn_auto.style().unpolish(self.btn_auto)
        self.btn_auto.style().polish(self.btn_auto)

    def _toggle_server(self):
        if self.app.mcp.is_running():
            self.app.mcp.stop_server()
            self._log_timer.stop()
        else:
            creds = self.app.credentials
            ok, msg = self.app.mcp.start_server(
                login=str(creds["login"]),
                password=str(creds["password"]),
                server=str(creds["server"]),
                mt5_path=str(creds.get("mt5_path", "")),
                transport="sse",
            )
            if not ok:
                self.lbl_status.setText(f"❌ Failed to start SSE server: {msg}")
                self.lbl_status.setStyleSheet("color: #ff7b72; font-weight: bold;")
                return
            self._log_timer.start(1000)
        self._refresh_server_ui()
        self._poll_server_logs()

    def _poll_server_logs(self):
        self.txt_log.setPlainText(self.app.mcp.get_log())
        if not self.app.mcp.is_running():
            self._log_timer.stop()
            self._refresh_server_ui()

    def _refresh_server_ui(self):
        if self.app.mcp.is_running():
            self.lbl_status.setText(f"🟢 Local SSE MCP Server Running: {self.app.mcp.active_url}")
            self.lbl_status.setStyleSheet("color: #3fb950; font-weight: bold;")
            self.btn_server.setText("Stop Local MT5 MCP Server")
            self.btn_server.setProperty("class", "Danger")
        else:
            self.lbl_status.setText("⚫ Local SSE MCP Server: Stopped (stdio clients auto-launch automatically)")
            self.lbl_status.setStyleSheet("color: #8b949e;")
            self.btn_server.setText("Start Local MT5 MCP Server (SSE Mode)")
            self.btn_server.setProperty("class", "Success")
        self.btn_server.style().unpolish(self.btn_server)
        self.btn_server.style().polish(self.btn_server)
