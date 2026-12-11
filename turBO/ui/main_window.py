from PySide6.QtWidgets import (QMainWindow, QTabWidget, QVBoxLayout, QWidget, QMessageBox, QSplashScreen,
                                QApplication)
from PySide6.QtCore import Qt, QTimer, QSettings
from PySide6.QtGui import QIcon, QPixmap, QFont, QColor, QPainter

from ui.tabs import (DashboardTab, TasksTab, NotesTab, GoalsTab, MediaTab, 
                      ShayriTab, JournalTab, SettingsTab, WallpaperTab)
from ui.system_tray import SystemTrayManager
from ui.widget_overlay import WidgetOverlay
from ui.tray_popup import TrayPopup
from ui.styles import get_theme
from core.database import get_database
from core.scheduler import ReminderScheduler
from core.metadata import get_tmdb_client, get_lastfm_client


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setObjectName("MainWindow")
        self.setWindowTitle("turBO")
        self.setMinimumSize(1200, 800)
        
        self.db = get_database()
        self.tray_manager = SystemTrayManager(self)
        self.widget_overlay = None
        self.tray_popup = TrayPopup(self)
        self.reminder_scheduler = ReminderScheduler(self)
        
        self._setup_ui()
        self._setup_connections()
        self._apply_theme()
        self._setup_tray()
        self._start_services()

    def _setup_ui(self):
        central = QWidget()
        self.setCentralWidget(central)
        layout = QVBoxLayout(central)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        self.tabs = QTabWidget()
        self.tabs.setDocumentMode(True)
        self.tabs.setMovable(True)
        self.tabs.setStyleSheet("""
            QTabWidget::pane { border: none; background: #1e1e2e; }
        """)

        self.dashboard_tab = DashboardTab()
        self.tasks_tab = TasksTab()
        self.notes_tab = NotesTab()
        self.goals_tab = GoalsTab()
        self.media_tab = MediaTab()
        self.shayri_tab = ShayriTab()
        self.journal_tab = JournalTab()
        self.wallpaper_tab = WallpaperTab()
        self.settings_tab = SettingsTab()

        self.tabs.addTab(self.dashboard_tab, "📊 Dashboard")
        self.tabs.addTab(self.tasks_tab, "✓ Tasks")
        self.tabs.addTab(self.notes_tab, "📝 Notes")
        self.tabs.addTab(self.goals_tab, "🎯 Goals")
        self.tabs.addTab(self.media_tab, "🎬 Media")
        self.tabs.addTab(self.shayri_tab, "📜 Shayri")
        self.tabs.addTab(self.journal_tab, "📖 Journal")
        self.tabs.addTab(self.wallpaper_tab, "🖼 Wallpaper")
        self.tabs.addTab(self.settings_tab, "⚙ Settings")

        layout.addWidget(self.tabs)

    def _setup_connections(self):
        self.tray_manager.show_main_window.connect(self.show_normal)
        self.tray_manager.toggle_widget.connect(self._toggle_widget)
        self.tray_manager.open_settings.connect(self._open_settings)
        self.tray_manager.quit_app.connect(self._quit_app)

        self.reminder_scheduler.reminder_triggered.connect(self._on_reminder_triggered)

        self.settings_tab.settings_changed.connect(self._on_settings_changed)
        self.settings_tab.set_reminder_scheduler(self.reminder_scheduler)

        self.tasks_tab.task_updated.connect(lambda: self.dashboard_tab.refresh())
        self.notes_tab.note_updated.connect(lambda: self.dashboard_tab.refresh())
        self.goals_tab.goal_updated.connect(lambda: self.dashboard_tab.refresh())

    def _setup_tray(self):
        self.tray_manager.show()

    def _start_services(self):
        self.reminder_scheduler.start()
        
        tmdb_key = self.db.get_setting("tmdb_api_key", "")
        lastfm_key = self.db.get_setting("lastfm_api_key", "")
        if tmdb_key:
            get_tmdb_client().set_api_key(tmdb_key)
        if lastfm_key:
            get_lastfm_client().set_api_key(lastfm_key)

        if self.db.get_setting("widget.visible", True):
            QTimer.singleShot(1000, self._show_widget)

    def _show_widget(self):
        if not self.widget_overlay:
            self.widget_overlay = WidgetOverlay()
        self.widget_overlay.show()
        self.tray_manager.set_widget_visible(True)

    def _toggle_widget(self):
        if self.widget_overlay and self.widget_overlay.isVisible():
            self.widget_overlay.hide()
            self.tray_manager.set_widget_visible(False)
        else:
            self._show_widget()

    def _open_settings(self):
        self.show_normal()
        self.tabs.setCurrentWidget(self.settings_tab)

    def _on_settings_changed(self):
        self._apply_theme()
        tmdb_key = self.db.get_setting("tmdb_api_key", "")
        lastfm_key = self.db.get_setting("lastfm_api_key", "")
        if tmdb_key:
            get_tmdb_client().set_api_key(tmdb_key)
        if lastfm_key:
            get_lastfm_client().set_api_key(lastfm_key)

    def _apply_theme(self):
        theme = self.db.get_setting("theme", "system")
        self.setStyleSheet(get_theme(theme))

    def _on_reminder_triggered(self, reminder_data: dict):
        from core.scheduler import ToastNotifier
        notifier = ToastNotifier()
        notifier.show(
            reminder_data.get('title', 'Reminder'),
            reminder_data.get('message', ''),
            sound=reminder_data.get('sound', True)
        )
        self.tray_manager.show_message(
            reminder_data.get('title', 'Reminder'),
            reminder_data.get('message', '')
        )

    def show_normal(self):
        self.show()
        self.raise_()
        self.activateWindow()

    def closeEvent(self, event):
        event.ignore()
        self.hide()
        self.tray_manager.show_message("turBO", "Running in background. Click tray icon to open.")

    def _quit_app(self):
        if self.widget_overlay:
            self.widget_overlay.close()
        self.reminder_scheduler.stop()
        self.tray_manager.hide()
        QApplication.quit()


def create_splash_screen():
    pixmap = QPixmap(400, 250)
    pixmap.fill(Qt.GlobalColor.transparent)
    painter = QPainter(pixmap)
    painter.setRenderHint(QPainter.RenderHint.Antialiasing)
    
    painter.setBrush(QColor("#1e1e2e"))
    painter.setPen(Qt.PenStyle.NoPen)
    painter.drawRoundedRect(0, 0, 400, 250, 16, 16)
    
    painter.setPen(QColor("#89b4fa"))
    painter.setFont(QFont("Segoe UI", 48, QFont.Weight.Bold))
    painter.drawText(pixmap.rect().adjusted(0, 0, 0, -60), Qt.AlignmentFlag.AlignCenter, "turBO")
    
    painter.setPen(QColor("#a6adc8"))
    painter.setFont(QFont("Segoe UI", 14))
    painter.drawText(pixmap.rect().adjusted(0, 60, 0, 0), Qt.AlignmentFlag.AlignCenter, "Personal Life Manager")
    
    painter.end()
    
    splash = QSplashScreen(pixmap)
    splash.setWindowFlags(Qt.WindowType.FramelessWindowHint | Qt.WindowType.WindowStaysOnTopHint)
    return splash