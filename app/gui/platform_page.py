from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import (
    QLabel,
    QPushButton,
    QScrollArea,
    QVBoxLayout,
    QWidget,
)

from app.core.config_writer import PLATFORMS, ConfigWriter


class PlatformPage(QWidget):
    def __init__(self, app):
        super().__init__()
        self.app = app
        self._buttons: dict[str, QPushButton] = {}
        self.init_ui()

    def init_ui(self):
        outer = QVBoxLayout(self)
        outer.setContentsMargins(0, 0, 0, 0)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        outer.addWidget(scroll)

        content = QWidget()
        scroll.setWidget(content)

        main_layout = QVBoxLayout(content)
        main_layout.setContentsMargins(40, 28, 40, 32)
        main_layout.setSpacing(10)

        title = QLabel("Select AI Platform")
        title.setProperty("class", "H1")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        main_layout.addWidget(title)

        subtitle = QLabel("Choose the MCP-compatible AI client you want to connect to MetaTrader 5")
        subtitle.setProperty("class", "Subtitle")
        subtitle.setAlignment(Qt.AlignmentFlag.AlignCenter)
        main_layout.addWidget(subtitle)

        main_layout.addSpacing(14)

        for key, info in PLATFORMS.items():
            btn = QPushButton()
            btn.setStyleSheet("text-align: left; font-size: 13.5px; padding: 13px 16px;")
            btn.setCursor(Qt.CursorShape.PointingHandCursor)
            btn.clicked.connect(lambda _checked, k=key: self._select_platform(k))
            main_layout.addWidget(btn)
            self._buttons[key] = btn

        main_layout.addSpacing(14)

        btn_back = QPushButton("◀ Back to MT5 Login")
        btn_back.clicked.connect(lambda: self.app.show_page("login"))
        main_layout.addWidget(btn_back)
        main_layout.addStretch()

    def on_show(self):
        for key, info in PLATFORMS.items():
            exists = ConfigWriter.check_config_exists(key)
            tag = "  [Config Detected]" if exists else ""
            self._buttons[key].setText(f"{info['name']}{tag}  —  {info['description']}")

    def _select_platform(self, pk: str):
        self.app.selected_platform = pk
        self.app.show_page("setup")
