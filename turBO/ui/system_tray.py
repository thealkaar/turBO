from PySide6.QtWidgets import QSystemTrayIcon, QMenu, QApplication
from PySide6.QtCore import Qt, Signal, QTimer, QObject
from PySide6.QtGui import QIcon, QAction, QPixmap, QPainter, QColor, QFont


class SystemTrayManager(QObject):
    show_main_window = Signal()
    toggle_widget = Signal()
    open_settings = Signal()
    quit_app = Signal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self.tray_icon = QSystemTrayIcon(parent)
        self._setup_icon()
        self._setup_menu()

    def _setup_icon(self):
        pixmap = QPixmap(32, 32)
        pixmap.fill(Qt.GlobalColor.transparent)
        painter = QPainter(pixmap)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        painter.setBrush(QColor("#89b4fa"))
        painter.setPen(Qt.PenStyle.NoPen)
        painter.drawRoundedRect(4, 4, 24, 24, 6, 6)
        painter.setPen(QColor("#1e1e2e"))
        painter.setFont(QFont("Segoe UI", 14, QFont.Weight.Bold))
        painter.drawText(pixmap.rect(), Qt.AlignmentFlag.AlignCenter, "T")
        painter.end()
        self.tray_icon.setIcon(QIcon(pixmap))
        self.tray_icon.setToolTip("turBO - Personal Life Manager")

    def _setup_menu(self):
        menu = QMenu()
        menu.setStyleSheet("""
            QMenu { background-color: #1e1e2e; border: 1px solid #313244; border-radius: 8px; padding: 4px; }
            QMenu::item { padding: 10px 24px; border-radius: 4px; color: #cdd6f4; }
            QMenu::item:selected { background-color: #313244; }
            QMenu::separator { height: 1px; background-color: #313244; margin: 4px 8px; }
        """)

        show_action = QAction("Show turBO", self.tray_icon)
        show_action.triggered.connect(self.show_main_window.emit)
        menu.addAction(show_action)

        self.widget_action = QAction("Toggle Widget", self.tray_icon)
        self.widget_action.triggered.connect(self.toggle_widget.emit)
        menu.addAction(self.widget_action)

        menu.addSeparator()

        settings_action = QAction("Settings", self.tray_icon)
        settings_action.triggered.connect(self.open_settings.emit)
        menu.addAction(settings_action)

        menu.addSeparator()

        quit_action = QAction("Quit", self.tray_icon)
        quit_action.triggered.connect(self.quit_app.emit)
        menu.addAction(quit_action)

        self.tray_icon.setContextMenu(menu)
        self.tray_icon.activated.connect(self._on_activated)

    def _on_activated(self, reason):
        if reason == QSystemTrayIcon.ActivationReason.Trigger:
            self.show_main_window.emit()

    def show(self):
        self.tray_icon.show()

    def hide(self):
        self.tray_icon.hide()

    def set_widget_visible(self, visible: bool):
        self.widget_action.setText("Hide Widget" if visible else "Show Widget")

    def show_message(self, title: str, message: str, icon=QSystemTrayIcon.MessageIcon.Information, msecs=3000):
        self.tray_icon.showMessage(title, message, icon, msecs)