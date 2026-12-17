from PyQt6.QtCore import QSettings, Qt
from PyQt6.QtWidgets import (
    QApplication,
    QCheckBox,
    QFileDialog,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QPushButton,
    QSizePolicy,
    QSpacerItem,
    QVBoxLayout,
    QWidget,
)


class LoginPage(QWidget):
    def __init__(self, app):
        super().__init__()
        self.app = app
        self.settings = QSettings("RiyadiquantSoftware", "MT5ConnectMCP")
        self.init_ui()
        self.load_credentials()

    def init_ui(self):
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(36, 20, 36, 24)
        main_layout.setSpacing(6)

        main_layout.addItem(QSpacerItem(20, 12, QSizePolicy.Policy.Minimum, QSizePolicy.Policy.Expanding))

        title = QLabel("Connect MetaTrader 5 via MCP")
        title.setProperty("class", "H1")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        main_layout.addWidget(title)

        subtitle = QLabel("Pure MetaTrader 5 MCP + TradeMemory Auto-Setup for Antigravity, Claude & AI IDEs")
        subtitle.setProperty("class", "Subtitle")
        subtitle.setAlignment(Qt.AlignmentFlag.AlignCenter)
        main_layout.addWidget(subtitle)

        main_layout.addSpacing(14)

        form_panel = QWidget()
        form_panel.setProperty("class", "GlassPanel")
        form_layout = QVBoxLayout(form_panel)
        form_layout.setContentsMargins(24, 20, 24, 20)
        form_layout.setSpacing(10)

        form_layout.addWidget(QLabel("MT5 ACCOUNT LOGIN"))
        self.entry_login = QLineEdit()
        self.entry_login.setPlaceholderText("e.g. 100023456")
        form_layout.addWidget(self.entry_login)

        form_layout.addWidget(QLabel("MT5 PASSWORD"))
        self.entry_password = QLineEdit()
        self.entry_password.setPlaceholderText("••••••••")
        self.entry_password.setEchoMode(QLineEdit.EchoMode.Password)
        form_layout.addWidget(self.entry_password)

        form_layout.addWidget(QLabel("BROKER SERVER"))
        self.entry_server = QLineEdit()
        self.entry_server.setPlaceholderText("e.g. MetaQuotes-Demo or Exness-MT5Real")
        form_layout.addWidget(self.entry_server)

        form_layout.addWidget(QLabel("MT5 TERMINAL PATH (Optional — auto-detected)"))
        path_row = QHBoxLayout()
        path_row.setSpacing(8)
        self.entry_mt5_path = QLineEdit()
        self.entry_mt5_path.setPlaceholderText(r"e.g. C:\Program Files\MetaTrader 5\terminal64.exe")
        path_row.addWidget(self.entry_mt5_path, 1)

        btn_browse = QPushButton("Browse...")
        btn_browse.clicked.connect(self._browse_mt5)
        path_row.addWidget(btn_browse)
        form_layout.addLayout(path_row)

        self.chk_save = QCheckBox("Remember credentials locally on this PC")
        self.chk_save.setStyleSheet("color: #c9d1d9; font-size: 13px;")
        form_layout.addWidget(self.chk_save)

        form_layout.addSpacing(6)

        self.lbl_error = QLabel("")
        self.lbl_error.setStyleSheet("color: #ff7b72;")
        self.lbl_error.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.lbl_error.setWordWrap(True)
        self.lbl_error.hide()
        form_layout.addWidget(self.lbl_error)

        self.btn_connect = QPushButton("Verify & Connect MetaTrader 5")
        self.btn_connect.setProperty("class", "Primary")
        self.btn_connect.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_connect.clicked.connect(self._do_login)
        form_layout.addWidget(self.btn_connect)

        btn_skip = QPushButton("Skip MT5 Verification (Generate Config Only)")
        btn_skip.setCursor(Qt.CursorShape.PointingHandCursor)
        btn_skip.clicked.connect(self._skip_verify)
        form_layout.addWidget(btn_skip)

        main_layout.addWidget(form_panel)
        main_layout.addItem(QSpacerItem(20, 30, QSizePolicy.Policy.Minimum, QSizePolicy.Policy.Expanding))

    def _browse_mt5(self):
        path, _ = QFileDialog.getOpenFileName(
            self,
            "Select MetaTrader 5 terminal64.exe",
            self.entry_mt5_path.text().strip() or r"C:\Program Files",
            "MT5 Terminal (terminal64.exe);;Executable (*.exe)",
        )
        if path:
            self.entry_mt5_path.setText(path)

    def load_credentials(self):
        if self.settings.value("saved", False, type=bool):
            self.entry_login.setText(str(self.settings.value("login", "")))
            self.entry_password.setText(str(self.settings.value("password", "")))
            self.entry_server.setText(str(self.settings.value("server", "")))
            self.entry_mt5_path.setText(str(self.settings.value("mt5_path", "")))
            self.chk_save.setChecked(True)

        if not self.entry_mt5_path.text().strip():
            detected = self.app.mt5.find_mt5_terminal()
            if detected:
                self.entry_mt5_path.setText(detected)

    def _collect_inputs(self):
        login_str = self.entry_login.text().strip()
        pwd = self.entry_password.text().strip()
        srv = self.entry_server.text().strip()
        mt5_path = self.entry_mt5_path.text().strip().strip('"').strip("'")

        if not mt5_path:
            mt5_path = self.app.mt5.find_mt5_terminal()
            if mt5_path:
                self.entry_mt5_path.setText(mt5_path)

        if not login_str or not pwd or not srv:
            self.lbl_error.setText("Please fill in Account Login, Password, and Broker Server.")
            self.lbl_error.show()
            return None

        try:
            login_id = int(login_str)
        except ValueError:
            self.lbl_error.setText("Account Login must be a numeric ID.")
            self.lbl_error.show()
            return None

        return login_id, login_str, pwd, srv, mt5_path

    def _persist_credentials(self, login_str: str, pwd: str, srv: str, mt5_path: str):
        if self.chk_save.isChecked():
            self.settings.setValue("login", login_str)
            self.settings.setValue("password", pwd)
            self.settings.setValue("server", srv)
            self.settings.setValue("mt5_path", mt5_path)
            self.settings.setValue("saved", True)
        else:
            for k in ("login", "password", "server", "mt5_path"):
                self.settings.remove(k)
            self.settings.setValue("saved", False)

    def _skip_verify(self):
        parsed = self._collect_inputs()
        if not parsed:
            return
        login_id, login_str, pwd, srv, mt5_path = parsed
        self.lbl_error.hide()
        self.app.credentials = {
            "login": login_id,
            "password": pwd,
            "server": srv,
            "mt5_path": mt5_path,
        }
        self._persist_credentials(login_str, pwd, srv, mt5_path)
        self.app.show_page("platform")

    def _do_login(self):
        parsed = self._collect_inputs()
        if not parsed:
            return
        login_id, login_str, pwd, srv, mt5_path = parsed

        self.btn_connect.setText("Connecting to MT5...")
        self.btn_connect.setEnabled(False)
        self.lbl_error.hide()
        QApplication.processEvents()

        ok, msg = self.app.mt5.connect(login_str, pwd, srv, path=mt5_path or None)
        if ok:
            self.app.credentials = {
                "login": login_id,
                "password": pwd,
                "server": srv,
                "mt5_path": mt5_path,
            }
            self._persist_credentials(login_str, pwd, srv, mt5_path)
            self.app.show_page("platform")
        else:
            self.lbl_error.setText(f"Connection failed: {msg}")
            self.lbl_error.show()

        self.btn_connect.setText("Verify & Connect MetaTrader 5")
        self.btn_connect.setEnabled(True)
