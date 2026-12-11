from PySide6.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QMenu, QTextEdit, QLineEdit, QComboBox, QDateEdit
from PySide6.QtCore import Qt, Signal, QDate
from PySide6.QtGui import QAction, QFont

from core.models import JournalEntry
from core.services import JournalService


class JournalEntryWidget(QWidget):
    entry_clicked = Signal(str)
    entry_deleted = Signal(str)

    def __init__(self, entry: JournalEntry, parent=None):
        super().__init__(parent)
        self.entry = entry
        self.journal_svc = JournalService()
        self._setup_ui()

    def _setup_ui(self):
        self.setStyleSheet("""
            QWidget {
                background-color: #313244;
                border-radius: 12px;
            }
            QWidget:hover {
                background-color: #45475a;
            }
        """)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(16, 16, 16, 16)
        layout.setSpacing(12)

        header_layout = QHBoxLayout()

        date_label = QLabel(self.entry.date)
        date_label.setStyleSheet("font-size: 13px; font-weight: 600; color: #89b4fa;")
        header_layout.addWidget(date_label)

        if self.entry.mood:
            mood_label = QLabel(self.entry.mood)
            mood_label.setStyleSheet("""
                background-color: #f9e2af;
                color: #1e1e2e;
                padding: 2px 8px;
                border-radius: 10px;
                font-size: 10px;
                font-weight: 600;
            """)
            header_layout.addWidget(mood_label)

        header_layout.addStretch()

        if self.entry.is_private:
            private_label = QLabel("🔒")
            private_label.setStyleSheet("font-size: 16px;")
            header_layout.addWidget(private_label)

        menu_btn = QPushButton("⋮")
        menu_btn.setFixedSize(28, 28)
        menu_btn.setStyleSheet("""
            QPushButton { background: transparent; border: none; color: #a6adc8; font-size: 16px; border-radius: 4px; }
            QPushButton:hover { background-color: #45475a; color: #cdd6f4; }
        """)
        menu_btn.clicked.connect(self._show_menu)
        header_layout.addWidget(menu_btn)

        layout.addLayout(header_layout)

        content = QLabel(self.entry.content[:300] + ("..." if len(self.entry.content) > 300 else ""))
        content.setStyleSheet("color: #cdd6f4; font-size: 13px; line-height: 1.6;")
        content.setWordWrap(True)
        content.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
        layout.addWidget(content)

        if self.entry.tags:
            tags_text = "  ".join([f"#{t}" for t in self.entry.tags])
            tags_label = QLabel(tags_text)
            tags_label.setStyleSheet("color: #89b4fa; font-size: 11px;")
            layout.addWidget(tags_label)

        self.mousePressEvent = lambda e: self.entry_clicked.emit(self.entry.id) if e.button() == Qt.MouseButton.LeftButton else None

    def _show_menu(self):
        menu = QMenu(self)
        menu.setStyleSheet("""
            QMenu { background-color: #1e1e2e; border: 1px solid #313244; border-radius: 6px; }
            QMenu::item { padding: 8px 20px; border-radius: 4px; }
            QMenu::item:selected { background-color: #313244; }
        """)

        edit_action = QAction("Edit", self)
        edit_action.triggered.connect(lambda: self._edit_entry())
        menu.addAction(edit_action)

        menu.addSeparator()

        delete_action = QAction("Delete", self)
        delete_action.triggered.connect(lambda: self.entry_deleted.emit(self.entry.id))
        menu.addAction(delete_action)

        menu.exec(self.mapToGlobal(self.rect().bottomRight()))

    def _edit_entry(self):
        from ui.components.quick_add import QuickAddDialog
        dialog = QuickAddDialog("journal", self.entry, self)
        if dialog.exec():
            updated = dialog.get_data()
            for key, value in updated.items():
                setattr(self.entry, key, value)
            self.journal_svc.update(self.entry)
            self._refresh()

    def _refresh(self):
        pass


class JournalEditor(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self._setup_ui()

    def _setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(12)

        date_layout = QHBoxLayout()
        self.date_edit = QDateEdit()
        self.date_edit.setDate(QDate.currentDate())
        self.date_edit.setCalendarPopup(True)
        self.date_edit.setStyleSheet("""
            QDateEdit { background-color: #181825; color: #cdd6f4; border: 1px solid #313244; border-radius: 6px; padding: 8px 12px; }
            QCalendarWidget { background-color: #1e1e2e; color: #cdd6f4; }
        """)
        date_layout.addWidget(QLabel("Date:"))
        date_layout.addWidget(self.date_edit)
        date_layout.addStretch()
        layout.addLayout(date_layout)

        self.content_edit = QTextEdit()
        self.content_edit.setPlaceholderText("Write your journal entry...")
        self.content_edit.setAcceptRichText(False)
        self.content_edit.setStyleSheet("""
            QTextEdit {
                background-color: #181825;
                color: #cdd6f4;
                border: 1px solid #313244;
                border-radius: 8px;
                padding: 16px;
                font-family: 'Segoe UI', sans-serif;
                font-size: 14px;
                line-height: 1.7;
            }
            QTextEdit:focus { border-color: #89b4fa; }
        """)
        layout.addWidget(self.content_edit, 1)

        meta_layout = QHBoxLayout()

        self.mood_combo = QComboBox()
        self.mood_combo.addItems(["😊 Happy", "😢 Sad", "😠 Angry", "😰 Anxious", "😌 Peaceful", "🤔 Reflective", "😴 Tired", "😍 Grateful", "Other"])
        self.mood_combo.setEditable(True)
        self.mood_combo.setStyleSheet("""
            QComboBox { background-color: #181825; color: #cdd6f4; border: 1px solid #313244; border-radius: 6px; padding: 8px 12px; }
        """)
        meta_layout.addWidget(QLabel("Mood:"))
        meta_layout.addWidget(self.mood_combo)

        meta_layout.addStretch()
        layout.addLayout(meta_layout)

        tags_layout = QHBoxLayout()
        self.tags_edit = QLineEdit()
        self.tags_edit.setPlaceholderText("Tags (comma separated)")
        self.tags_edit.setStyleSheet("""
            QLineEdit { background-color: #181825; color: #cdd6f4; border: 1px solid #313244; border-radius: 6px; padding: 8px 12px; }
        """)
        tags_layout.addWidget(QLabel("Tags:"))
        tags_layout.addWidget(self.tags_edit)
        layout.addLayout(tags_layout)

        private_layout = QHBoxLayout()
        self.private_check = QCheckBox("Private entry")
        self.private_check.setStyleSheet("QCheckBox { color: #cdd6f4; }")
        private_layout.addWidget(self.private_check)
        private_layout.addStretch()
        layout.addLayout(private_layout)

    def get_data(self) -> dict:
        return {
            'date': self.date_edit.date().toString("yyyy-MM-dd"),
            'content': self.content_edit.toPlainText().strip(),
            'mood': self.mood_combo.currentText().strip(),
            'tags': [t.strip() for t in self.tags_edit.text().split(',') if t.strip()],
            'is_private': self.private_check.isChecked()
        }

    def set_data(self, data: dict):
        self.date_edit.setDate(QDate.fromString(data.get('date', ''), "yyyy-MM-dd"))
        self.content_edit.setPlainText(data.get('content', ''))
        self.mood_combo.setCurrentText(data.get('mood', ''))
        self.tags_edit.setText(', '.join(data.get('tags', [])))
        self.private_check.setChecked(data.get('is_private', False))


from PySide6.QtWidgets import QCheckBox