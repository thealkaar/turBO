from PySide6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QListWidget, 
                                QListWidgetItem, QSplitter, QTextEdit, QComboBox, QLineEdit)
from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QFont

from core.services import NoteService
from core.models import Note
from ui.components.note_editor import MarkdownEditor, NoteCard
from ui.components.search_bar import SearchBar
from ui.components.quick_add import QuickAddDialog


class NotesTab(QWidget):
    note_updated = Signal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self.note_svc = NoteService()
        self._setup_ui()
        self.refresh()

    def _setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 24, 24, 24)
        layout.setSpacing(16)

        header_layout = QHBoxLayout()
        title = QLabel("Notes")
        title.setStyleSheet("font-size: 28px; font-weight: 700; color: #cdd6f4;")
        header_layout.addWidget(title)

        header_layout.addStretch()

        self.search_bar = SearchBar("Search notes...")
        self.search_bar.setFixedWidth(300)
        self.search_bar.search_changed.connect(self._on_search)
        header_layout.addWidget(self.search_bar)

        self.filter_combo = QComboBox()
        self.filter_combo.addItems(["All", "Favorites", "Recent"])
        self.filter_combo.currentTextChanged.connect(self._on_filter_change)
        self.filter_combo.setFixedWidth(120)
        header_layout.addWidget(self.filter_combo)

        add_btn = QPushButton("+ New Note")
        add_btn.setObjectName("primaryButton")
        add_btn.clicked.connect(self._add_note)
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

        self.notes_list = QListWidget()
        self.notes_list.setSpacing(4)
        self.notes_list.setStyleSheet("""
            QListWidget { border: none; background: transparent; }
            QListWidget::item { border: none; padding: 4px; }
        """)
        self.notes_list.currentItemChanged.connect(self._on_note_selected)
        left_layout.addWidget(self.notes_list, 1)

        splitter.addWidget(left_panel)

        self.editor = MarkdownEditor()
        self.editor.content_changed.connect(self._on_content_changed)
        self.editor.title_changed.connect(self._on_title_changed)
        splitter.addWidget(self.editor)

        splitter.setSizes([300, 700])
        layout.addWidget(splitter, 1)

        self.current_note = None
        self._updating = False

    def _on_search(self, query: str):
        self.refresh(query)

    def _on_filter_change(self, filter_text: str):
        self.refresh()

    def _add_note(self):
        dialog = QuickAddDialog("note", parent=self)
        if dialog.exec():
            data = dialog.get_data()
            from core.models import Note
            note = Note(**data)
            self.note_svc.create(note)
            self.refresh()

    def refresh(self, query: str = ""):
        filter_text = self.filter_combo.currentText()

        if query:
            notes = self.note_svc.search(query)
        elif filter_text == "Favorites":
            notes = self.note_svc.get_favorites()
        elif filter_text == "Recent":
            notes = self.note_svc.get_all(order_by="updated_at DESC LIMIT 50")
        else:
            notes = self.note_svc.get_all(order_by="updated_at DESC")

        current_id = self.current_note.id if self.current_note else None

        self.notes_list.clear()
        for note in notes:
            card = NoteCard(note)
            card.note_clicked.connect(lambda nid: self._select_note(nid))
            item = QListWidgetItem()
            item.setSizeHint(card.sizeHint())
            item.setData(Qt.ItemDataRole.UserRole, note.id)
            self.notes_list.addItem(item)
            self.notes_list.setItemWidget(item, card)

        if current_id:
            for i in range(self.notes_list.count()):
                item = self.notes_list.item(i)
                if item.data(Qt.ItemDataRole.UserRole) == current_id:
                    self.notes_list.setCurrentItem(item)
                    break
        elif self.notes_list.count() > 0:
            self.notes_list.setCurrentRow(0)
        else:
            self.current_note = None
            self.editor.set_content("")

        self.note_updated.emit()

    def _select_note(self, note_id: str):
        for i in range(self.notes_list.count()):
            item = self.notes_list.item(i)
            if item.data(Qt.ItemDataRole.UserRole) == note_id:
                self.notes_list.setCurrentItem(item)
                break

    def _on_note_selected(self, current, previous):
        if current:
            note_id = current.data(Qt.ItemDataRole.UserRole)
            note = self.note_svc.get(note_id)
            if note:
                self.current_note = note
                self._updating = True
                self.editor.set_content(note.content)
                self._updating = False
        else:
            self.current_note = None
            self.editor.set_content("")

    def _on_content_changed(self, content: str):
        if self._updating or not self.current_note:
            return
        self.current_note.content = content
        self.current_note.updated_at = __import__('datetime').datetime.now().isoformat()
        self.note_svc.update(self.current_note)

    def _on_title_changed(self, title: str):
        if self._updating or not self.current_note:
            return
        self.current_note.title = title
        self.current_note.updated_at = __import__('datetime').datetime.now().isoformat()
        self.note_svc.update(self.current_note)