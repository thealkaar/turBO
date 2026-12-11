from PySide6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QListWidget, 
                                QListWidgetItem, QSplitter, QComboBox, QCalendarWidget, QDateEdit)
from PySide6.QtCore import Qt, Signal, QDate
from PySide6.QtGui import QFont

from core.services import JournalService
from core.models import JournalEntry
from ui.components.journal_entry import JournalEntryWidget, JournalEditor
from ui.components.search_bar import SearchBar
from ui.components.quick_add import QuickAddDialog


class JournalTab(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.journal_svc = JournalService()
        self._setup_ui()
        self.refresh()

    def _setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 24, 24, 24)
        layout.setSpacing(16)

        header_layout = QHBoxLayout()
        title = QLabel("Journal")
        title.setStyleSheet("font-size: 28px; font-weight: 700; color: #cdd6f4;")
        header_layout.addWidget(title)

        header_layout.addStretch()

        self.search_bar = SearchBar("Search journal...")
        self.search_bar.setFixedWidth(300)
        self.search_bar.search_changed.connect(self._on_search)
        header_layout.addWidget(self.search_bar)

        self.filter_combo = QComboBox()
        self.filter_combo.addItems(["All", "This Month", "This Year"])
        self.filter_combo.currentTextChanged.connect(self._on_filter_change)
        self.filter_combo.setFixedWidth(120)
        header_layout.addWidget(self.filter_combo)

        self.mood_combo = QComboBox()
        self.mood_combo.addItems(["All Moods", "😊 Happy", "😢 Sad", "😠 Angry", "😰 Anxious", "😌 Peaceful", "🤔 Reflective", "😴 Tired", "😍 Grateful"])
        self.mood_combo.currentTextChanged.connect(self._on_filter_change)
        self.mood_combo.setFixedWidth(150)
        header_layout.addWidget(self.mood_combo)

        add_btn = QPushButton("+ New Entry")
        add_btn.setObjectName("primaryButton")
        add_btn.clicked.connect(self._add_entry)
        header_layout.addWidget(add_btn)

        layout.addLayout(header_layout)

        splitter = QSplitter(Qt.Orientation.Horizontal)
        splitter.setStyleSheet("""
            QSplitter::handle { background-color: #313244; width: 2px; }
            QSplitter::handle:hover { background-color: #89b4fa; }
        """)

        left_panel = QWidget()
        left_layout = QVBoxLayout(left_panel)
        left_layout.setContentsMargins(0, 0, 0, 0)
        left_layout.setSpacing(8)

        self.calendar = QCalendarWidget()
        self.calendar.setGridVisible(True)
        self.calendar.setVerticalHeaderFormat(QCalendarWidget.VerticalHeaderFormat.NoVerticalHeader)
        self.calendar.setStyleSheet("""
            QCalendarWidget { background-color: #1e1e2e; color: #cdd6f4; }
            QCalendarWidget QWidget { background-color: #1e1e2e; }
            QCalendarWidget QToolButton { color: #cdd6f4; background-color: #313244; border-radius: 4px; padding: 6px; }
            QCalendarWidget QMenu { background-color: #1e1e2e; color: #cdd6f4; border: 1px solid #313244; }
            QCalendarWidget QSpinBox { background-color: #181825; color: #cdd6f4; border: 1px solid #313244; }
            QCalendarWidget QAbstractItemView:enabled { color: #cdd6f4; background-color: #1e1e2e; selection-background-color: #89b4fa; selection-color: #1e1e2e; }
        """)
        self.calendar.clicked.connect(self._on_date_selected)
        left_layout.addWidget(self.calendar)

        self.entries_list = QListWidget()
        self.entries_list.setSpacing(4)
        self.entries_list.setStyleSheet("""
            QListWidget { border: none; background: transparent; }
        """)
        self.entries_list.currentItemChanged.connect(self._on_entry_selected)
        left_layout.addWidget(self.entries_list, 1)

        splitter.addWidget(left_panel)

        self.editor = JournalEditor()
        splitter.addWidget(self.editor)

        splitter.setSizes([400, 700])
        layout.addWidget(splitter, 1)

        btn_layout = QHBoxLayout()
        btn_layout.addStretch()

        save_btn = QPushButton("Save")
        save_btn.setObjectName("primaryButton")
        save_btn.clicked.connect(self._save_entry)
        btn_layout.addWidget(save_btn)

        layout.addLayout(btn_layout)

        self.current_entry = None
        self._selected_date = QDate.currentDate()

    def _on_search(self, query: str):
        self.refresh(query)

    def _on_filter_change(self, _):
        self.refresh()

    def _on_date_selected(self, date: QDate):
        self._selected_date = date
        self.editor.date_edit.setDate(date)
        self._load_entries_for_date(date)

    def _load_entries_for_date(self, date: QDate):
        date_str = date.toString("yyyy-MM-dd")
        entry = self.journal_svc.get_by_date(date_str)

        self.entries_list.clear()
        if entry:
            widget = JournalEntryWidget(entry)
            widget.entry_clicked.connect(lambda: self._select_entry(entry.id))
            widget.entry_deleted.connect(lambda: self._load_entries_for_date(date))
            item = QListWidgetItem()
            item.setSizeHint(widget.sizeHint())
            item.setData(Qt.ItemDataRole.UserRole, entry.id)
            self.entries_list.addItem(item)
            self.entries_list.setItemWidget(item, widget)
            self.entries_list.setCurrentRow(0)

    def _add_entry(self):
        self.current_entry = None
        self.entries_list.clearSelection()
        self.editor.set_data({'date': self._selected_date.toString("yyyy-MM-dd")})
        self.editor.content_edit.setFocus()

    def _select_entry(self, entry_id: str):
        for i in range(self.entries_list.count()):
            item = self.entries_list.item(i)
            if item.data(Qt.ItemDataRole.UserRole) == entry_id:
                self.entries_list.setCurrentItem(item)
                break

    def _on_entry_selected(self, current, previous):
        if current:
            entry_id = current.data(Qt.ItemDataRole.UserRole)
            entry = self.journal_svc.get(entry_id)
            if entry:
                self.current_entry = entry
                self.editor.set_data({
                    'date': entry.date,
                    'content': entry.content,
                    'mood': entry.mood,
                    'tags': entry.tags,
                    'is_private': entry.is_private,
                })

    def refresh(self, query: str = ""):
        filter_text = self.filter_combo.currentText()
        mood_filter = self.mood_combo.currentText()

        if query:
            entries = self.journal_svc.search(query)
        elif filter_text == "This Month":
            from datetime import datetime
            start = datetime.now().replace(day=1).strftime("%Y-%m-%d")
            end = datetime.now().strftime("%Y-%m-%d")
            entries = self.journal_svc.get_range(start, end)
        elif filter_text == "This Year":
            from datetime import datetime
            start = datetime.now().replace(month=1, day=1).strftime("%Y-%m-%d")
            end = datetime.now().strftime("%Y-%m-%d")
            entries = self.journal_svc.get_range(start, end)
        else:
            entries = self.journal_svc.get_all(order_by="date DESC LIMIT 100")

        if mood_filter != "All Moods":
            mood = mood_filter.split(" ", 1)[1] if " " in mood_filter else mood_filter
            entries = [e for e in entries if e.mood == mood]

        self._load_entries_for_date(self._selected_date)

        self._update_calendar_highlights(entries)

    def _update_calendar_highlights(self, entries):
        pass

    def _save_entry(self):
        data = self.editor.get_data()
        if not data.get('content'):
            return

        date_str = data['date']
        existing = self.journal_svc.get_by_date(date_str)

        if existing and existing.id != (self.current_entry.id if self.current_entry else None):
            from PySide6.QtWidgets import QMessageBox
            reply = QMessageBox.question(self, "Entry Exists", 
                f"An entry for {date_str} already exists. Overwrite?",
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
            if reply == QMessageBox.StandardButton.No:
                return

        if self.current_entry and self.current_entry.date == date_str:
            for key, value in data.items():
                setattr(self.current_entry, key, value)
            self.journal_svc.update(self.current_entry)
        else:
            from core.models import JournalEntry
            entry = JournalEntry(**data)
            self.journal_svc.create(entry)
            self.current_entry = entry

        self.refresh()
        self._selected_date = QDate.fromString(date_str, "yyyy-MM-dd")
        self.calendar.setSelectedDate(self._selected_date)