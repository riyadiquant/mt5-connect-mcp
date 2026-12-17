import os
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QColor, QIcon, QPixmap
from PyQt6.QtWidgets import (
    QGraphicsDropShadowEffect,
    QHBoxLayout,
    QLabel,
    QMainWindow,
    QPushButton,
    QStackedWidget,
    QVBoxLayout,
    QWidget,
)

from app.core.mcp_runner import MCPRunner
from app.core.mt5_manager import MT5Manager
from app.gui.login_page import LoginPage
from app.gui.platform_page import PlatformPage
from app.gui.setup_page import SetupPage


class CustomTitleBar(QWidget):
    def __init__(self, parent: "AppWindow"):
        super().__init__(parent)
        self.parent_win = parent
        self.setObjectName("CustomTitleBar")
        self.setFixedHeight(40)

        layout = QHBoxLayout(self)
        layout.setContentsMargins(15, 0, 0, 0)
        layout.setSpacing(0)

        base_dir = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
        logo_path = os.path.join(base_dir, "app_icon.ico")
        self.icon_label = QLabel()
        if os.path.exists(logo_path):
            pixmap = QPixmap(logo_path).scaled(
                18,
                18,
                Qt.AspectRatioMode.KeepAspectRatio,
                Qt.TransformationMode.SmoothTransformation,
            )
            self.icon_label.setPixmap(pixmap)
        layout.addWidget(self.icon_label)
        layout.addSpacing(10)

        self.title_label = QLabel("MT5 CONNECT MCP — AUTO-SETUP")
        self.title_label.setStyleSheet(
            "color: #c9d1d9; font-weight: bold; font-size: 11px; letter-spacing: 1px;"
        )
        layout.addWidget(self.title_label)
        layout.addStretch()

        self.btn_min = QPushButton("—")
        self.btn_min.setObjectName("MinBtn")
        self.btn_min.setFixedSize(45, 40)
        self.btn_min.clicked.connect(self.parent_win.showMinimized)

        self.btn_max = QPushButton("□")
        self.btn_max.setObjectName("MaxBtn")
        self.btn_max.setFixedSize(45, 40)
        self.btn_max.setToolTip("Maximize / Restore")
        self.btn_max.clicked.connect(self.parent_win.toggle_maximize)

        self.btn_close = QPushButton("✕")
        self.btn_close.setObjectName("CloseBtn")
        self.btn_close.setFixedSize(45, 40)
        self.btn_close.clicked.connect(self.parent_win.close)

        layout.addWidget(self.btn_min)
        layout.addWidget(self.btn_max)
        layout.addWidget(self.btn_close)
        self._start_pos = None

    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self._start_pos = event.globalPosition().toPoint()

    def mouseMoveEvent(self, event):
        if self._start_pos:
            if self.parent_win.isMaximized():
                gpos = event.globalPosition().toPoint()
                self.parent_win.toggle_maximize()
                self.parent_win.move(gpos.x() - self.parent_win.width() // 2, max(0, gpos.y() - 20))
                self._start_pos = gpos
                return
            delta = event.globalPosition().toPoint() - self._start_pos
            self.parent_win.move(self.parent_win.pos() + delta)
            self._start_pos = event.globalPosition().toPoint()

    def mouseReleaseEvent(self, event):
        self._start_pos = None

    def mouseDoubleClickEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self.parent_win.toggle_maximize()


class AppWindow(QMainWindow):
    """Main frameless PyQt6 wizard window for Pure MT5 + TradeMemory MCP setup."""

    def __init__(self):
        super().__init__()
        self.credentials: dict = {}
        self.selected_platform: str | None = None
        self.mt5 = MT5Manager()
        self.mcp = MCPRunner()

        self.setWindowFlags(Qt.WindowType.FramelessWindowHint)
        self.setMinimumSize(620, 680)
        self.resize(660, 740)

        self.central_widget = QWidget()
        self.central_widget.setObjectName("CentralWidget")
        self.setCentralWidget(self.central_widget)

        shadow = QGraphicsDropShadowEffect(self)
        shadow.setBlurRadius(20)
        shadow.setColor(QColor(0, 0, 0, 150))
        shadow.setOffset(0, 5)
        self.central_widget.setGraphicsEffect(shadow)

        self.main_layout = QVBoxLayout(self.central_widget)
        self.main_layout.setContentsMargins(0, 0, 0, 0)
        self.main_layout.setSpacing(0)

        self.title_bar = CustomTitleBar(self)
        self.main_layout.addWidget(self.title_bar)

        self.stacked_widget = QStackedWidget()
        self.main_layout.addWidget(self.stacked_widget)

        self.login_page = LoginPage(self)
        self.platform_page = PlatformPage(self)
        self.setup_page = SetupPage(self)

        self.stacked_widget.addWidget(self.login_page)
        self.stacked_widget.addWidget(self.platform_page)
        self.stacked_widget.addWidget(self.setup_page)

        base_dir = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
        qss_path = os.path.join(base_dir, "app", "gui", "style.qss")
        if os.path.exists(qss_path):
            with open(qss_path, "r", encoding="utf-8") as fh:
                self.setStyleSheet(fh.read())

        icon_path = os.path.join(base_dir, "app_icon.ico")
        if os.path.exists(icon_path):
            self.setWindowIcon(QIcon(icon_path))

        self.show_page("login")

    def toggle_maximize(self):
        if self.isMaximized():
            self.showNormal()
        else:
            self.showMaximized()

    def show_page(self, name: str):
        mapping = {
            "login": self.login_page,
            "platform": self.platform_page,
            "setup": self.setup_page,
        }
        page = mapping.get(name)
        if page is not None:
            self.stacked_widget.setCurrentWidget(page)
            if hasattr(page, "on_show"):
                page.on_show()

    def closeEvent(self, event):
        try:
            self.mcp.stop_server()
            self.mt5.disconnect()
        except Exception:
            pass
        event.accept()
