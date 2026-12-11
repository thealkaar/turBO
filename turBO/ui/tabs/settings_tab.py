from PySide6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QLineEdit, 
                                QComboBox, QCheckBox, QSpinBox, QGroupBox, QFormLayout, QScrollArea,
                                QFileDialog, QMessageBox, QTabWidget)
from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QFont

from core.database import get_database
from core.scheduler import ReminderScheduler, ToastNotifier
from ui.styles import get_theme


class SettingsTab(QWidget):
    settings_changed = Signal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self.db = get_database()
        self.reminder_scheduler = None
        self.toast_notifier = ToastNotifier()
        self._setup_ui()
        self._load_settings()

    def _setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 24, 24, 24)
        layout.setSpacing(16)

        title = QLabel("Settings")
        title.setStyleSheet("font-size: 28px; font-weight: 700; color: #cdd6f4;")
        layout.addWidget(title)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setStyleSheet("QScrollArea { border: none; background: transparent; }")

        content = QWidget()
        content_layout = QVBoxLayout(content)
        content_layout.setContentsMargins(0, 0, 0, 0)
        content_layout.setSpacing(24)

        # Appearance
        appearance_group = QGroupBox("Appearance")
        appearance_layout = QFormLayout(appearance_group)
        appearance_layout.setSpacing(12)

        self.theme_combo = QComboBox()
        self.theme_combo.addItems(["System", "Dark", "Light"])
        self.theme_combo.currentTextChanged.connect(self._on_theme_change)
        appearance_layout.addRow("Theme:", self.theme_combo)

        content_layout.addWidget(appearance_group)

        # Widget
        widget_group = QGroupBox("Desktop Widget")
        widget_layout = QFormLayout(widget_group)
        widget_layout.setSpacing(12)

        self.widget_visible = QCheckBox("Show widget on startup")
        widget_layout.addRow("", self.widget_visible)

        self.widget_width = QSpinBox()
        self.widget_width.setRange(300, 600)
        self.widget_width.setSuffix(" px")
        widget_layout.addRow("Widget Width:", self.widget_width)

        self.auto_hide_fullscreen = QCheckBox("Hide when fullscreen app active")
        self.auto_hide_fullscreen.setChecked(True)
        widget_layout.addRow("", self.auto_hide_fullscreen)

        content_layout.addWidget(widget_group)

        # Reminders
        reminder_group = QGroupBox("Reminders")
        reminder_layout = QFormLayout(reminder_group)
        reminder_layout.setSpacing(12)

        self.reminders_enabled = QCheckBox("Enable reminders")
        self.reminders_enabled.toggled.connect(self._on_reminders_toggle)
        reminder_layout.addRow("", self.reminders_enabled)

        self.default_reminder_time = QLineEdit()
        self.default_reminder_time.setPlaceholderText("HH:MM (24-hour)")
        self.default_reminder_time.setInputMask("99:99")
        reminder_layout.addRow("Default Time:", self.default_reminder_time)

        self.reminder_sound = QCheckBox("Play notification sound")
        reminder_layout.addRow("", self.reminder_sound)

        test_reminder_btn = QPushButton("Test Notification")
        test_reminder_btn.clicked.connect(self._test_notification)
        reminder_layout.addRow("", test_reminder_btn)

        content_layout.addWidget(reminder_group)

        # API Keys
        api_group = QGroupBox("API Keys (for auto-fetch)")
        api_layout = QFormLayout(api_group)
        api_layout.setSpacing(12)

        self.tmdb_key = QLineEdit()
        self.tmdb_key.setPlaceholderText("TMDB API Key")
        self.tmdb_key.setEchoMode(QLineEdit.EchoMode.Password)
        api_layout.addRow("TMDB (Movies):", self.tmdb_key)

        self.lastfm_key = QLineEdit()
        self.lastfm_key.setPlaceholderText("Last.fm API Key")
        self.lastfm_key.setEchoMode(QLineEdit.EchoMode.Password)
        api_layout.addRow("Last.fm (Songs):", self.lastfm_key)

        api_help = QLabel("Get free keys: TMDB → themoviedb.org/settings/api | Last.fm → last.fm/api/account/create")
        api_help.setStyleSheet("color: #6c7086; font-size: 11px;")
        api_help.setWordWrap(True)
        api_layout.addRow("", api_help)

        content_layout.addWidget(api_group)

        # Auto-start
        startup_group = QGroupBox("Startup")
        startup_layout = QFormLayout(startup_group)
        startup_layout.setSpacing(12)

        self.auto_start = QCheckBox("Start turBO on Windows login")
        self.auto_start.toggled.connect(self._on_auto_start_toggle)
        startup_layout.addRow("", self.auto_start)

        content_layout.addWidget(startup_group)

        # Backup
        backup_group = QGroupBox("Backup & Data")
        backup_layout = QFormLayout(backup_group)
        backup_layout.setSpacing(12)

        self.auto_backup = QCheckBox("Auto backup")
        backup_layout.addRow("", self.auto_backup)

        self.backup_interval = QSpinBox()
        self.backup_interval.setRange(1, 30)
        self.backup_interval.setSuffix(" days")
        backup_layout.addRow("Backup Interval:", self.backup_interval)

        backup_btn = QPushButton("Create Backup Now")
        backup_btn.clicked.connect(self._create_backup)
        backup_layout.addRow("", backup_btn)

        restore_btn = QPushButton("Restore from Backup")
        restore_btn.clicked.connect(self._restore_backup)
        backup_layout.addRow("", restore_btn)

        export_btn = QPushButton("Export All Data (JSON)")
        export_btn.clicked.connect(self._export_data)
        backup_layout.addRow("", export_btn)

        open_data_btn = QPushButton("Open Data Folder")
        open_data_btn.clicked.connect(self._open_data_folder)
        backup_layout.addRow("", open_data_btn)

        content_layout.addWidget(backup_group)

        content_layout.addStretch()
        scroll.setWidget(content)
        layout.addWidget(scroll, 1)

        # Save button
        btn_layout = QHBoxLayout()
        btn_layout.addStretch()

        save_btn = QPushButton("Save Settings")
        save_btn.setObjectName("primaryButton")
        save_btn.setMinimumWidth(150)
        save_btn.clicked.connect(self._save_settings)
        btn_layout.addWidget(save_btn)

        layout.addLayout(btn_layout)

    def _load_settings(self):
        self.theme_combo.setCurrentText(self.db.get_setting("theme", "System").capitalize())
        self.widget_visible.setChecked(self._to_bool(self.db.get_setting("widget.visible", True)))
        self.widget_width.setValue(int(self.db.get_setting("widget.width", 360)))

        self.reminders_enabled.setChecked(self._to_bool(self.db.get_setting("reminders.enabled", True)))
        self.default_reminder_time.setText(str(self.db.get_setting("reminders.default_time", "09:00")))
        self.reminder_sound.setChecked(self._to_bool(self.db.get_setting("reminders.sound", True)))

        self.tmdb_key.setText(str(self.db.get_setting("tmdb_api_key", "")))
        self.lastfm_key.setText(str(self.db.get_setting("lastfm_api_key", "")))

        self.auto_start.setChecked(self._to_bool(self.db.get_setting("auto_start", True)))
        self.auto_backup.setChecked(self._to_bool(self.db.get_setting("backup.enabled", True)))
        self.backup_interval.setValue(int(self.db.get_setting("backup.interval_days", 7)))

    def _to_bool(self, val):
        if isinstance(val, bool):
            return val
        if isinstance(val, str):
            return val.lower() in ("true", "1", "yes", "on")
        return bool(val)

    def _on_theme_change(self, theme: str):
        theme_map = {"System": "system", "Dark": "dark", "Light": "light"}
        self.db.set_setting("theme", theme_map.get(theme, "system"))
        self.settings_changed.emit()

    def _on_reminders_toggle(self, enabled: bool):
        if self.reminder_scheduler:
            self.reminder_scheduler.set_enabled(enabled)

    def _on_auto_start_toggle(self, enabled: bool):
        self._set_auto_start(enabled)

    def _set_auto_start(self, enabled: bool):
        import winreg
        try:
            key = winreg.OpenKey(
                winreg.HKEY_CURRENT_USER,
                r"Software\Microsoft\Windows\CurrentVersion\Run",
                0, winreg.KEY_SET_VALUE
            )
            if enabled:
                import sys
                exe_path = sys.executable if getattr(sys, 'frozen', False) else sys.argv[0]
                winreg.SetValueEx(key, "turBO", 0, winreg.REG_SZ, f'"{exe_path}"')
            else:
                try:
                    winreg.DeleteValue(key, "turBO")
                except FileNotFoundError:
                    pass
            winreg.CloseKey(key)
            self.db.set_setting("auto_start", enabled)
        except Exception as e:
            QMessageBox.warning(self, "Error", f"Failed to set auto-start: {e}")

    def _test_notification(self):
        self.toast_notifier.show("turBO Test", "Reminders are working!", sound=self.reminder_sound.isChecked())

    def _create_backup(self):
        backup_file = self.db.backup_to_json(str(self.db.db_path).replace("turbo.db", "backups"))
        QMessageBox.information(self, "Backup Created", f"Backup saved to:\n{backup_file}")

    def _restore_backup(self):
        file_path, _ = QFileDialog.getOpenFileName(self, "Select Backup File", 
            str(self.db.db_path).replace("turbo.db", "backups"), "JSON Files (*.json)")
        if file_path:
            reply = QMessageBox.question(self, "Confirm Restore", 
                "This will replace all current data. Continue?",
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
            if reply == QMessageBox.StandardButton.Yes:
                self.db.restore_from_json(file_path)
                QMessageBox.information(self, "Restored", "Data restored successfully. Please restart the app.")
                self._load_settings()

    def _export_data(self):
        file_path, _ = QFileDialog.getSaveFileName(self, "Export Data", 
            "turbo_export.json", "JSON Files (*.json)")
        if file_path:
            import json
            from datetime import datetime
            data = {}
            tables = ['tasks', 'notes', 'goals', 'movies', 'songs', 'shayri', 'journal', 'settings']
            with self.db.get_cursor() as cur:
                for table in tables:
                    cur.execute(f"SELECT * FROM {table}")
                    data[table] = [dict(row) for row in cur.fetchall()]
            with open(file_path, 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=2, ensure_ascii=False)
            QMessageBox.information(self, "Exported", f"Data exported to:\n{file_path}")

    def _open_data_folder(self):
        import os
        data_dir = os.path.dirname(self.db.db_path)
        os.startfile(data_dir)

    def _save_settings(self):
        self.db.set_setting("theme", self.theme_combo.currentText().lower())
        self.db.set_setting("widget.visible", self.widget_visible.isChecked())
        self.db.set_setting("widget.width", self.widget_width.value())

        self.db.set_setting("reminders.enabled", self.reminders_enabled.isChecked())
        self.db.set_setting("reminders.default_time", self.default_reminder_time.text())
        self.db.set_setting("reminders.sound", self.reminder_sound.isChecked())

        self.db.set_setting("tmdb_api_key", self.tmdb_key.text())
        self.db.set_setting("lastfm_api_key", self.lastfm_key.text())

        self.db.set_setting("auto_start", self.auto_start.isChecked())
        self._set_auto_start(self.auto_start.isChecked())

        self.db.set_setting("backup.enabled", self.auto_backup.isChecked())
        self.db.set_setting("backup.interval_days", self.backup_interval.value())

        if self.reminder_scheduler:
            self.reminder_scheduler.set_enabled(self.reminders_enabled.isChecked())
            self.reminder_scheduler.set_default_time(self.default_reminder_time.text())
            self.reminder_scheduler.set_sound(self.reminder_sound.isChecked())

        QMessageBox.information(self, "Saved", "Settings saved successfully!")
        self.settings_changed.emit()

    def set_reminder_scheduler(self, scheduler: ReminderScheduler):
        self.reminder_scheduler = scheduler