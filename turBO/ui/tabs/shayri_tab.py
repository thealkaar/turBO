from PySide6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QListWidget, 
                                QListWidgetItem, QScrollArea, QSplitter, QComboBox, QLineEdit)
from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QFont

from core.services import ShayriService
from core.models import Shayri
from ui.components.shayri_card import ShayriCard, ShayriEditor
from ui.components.search_bar import SearchBar
from ui.components.quick_add import QuickAddDialog


class ShayriTab(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.shayri_svc = ShayriService()
        self._setup_ui()
        self.refresh()

    def _setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 24, 24, 24)
        layout.setSpacing(16)

        header_layout = QHBoxLayout()
        title = QLabel("Shayri & Quotes")
        title.setStyleSheet("font-size: 28px; font-weight: 700; color: #cdd6f4;")
        header_layout.addWidget(title)

        header_layout.addStretch()

        self.search_bar = SearchBar("Search shayri...")
        self.search_bar.setFixedWidth(300)
        self.search_bar.search_changed.connect(self._on_search)
        header_layout.addWidget(self.search_bar)

        self.filter_combo = QComboBox()
        self.filter_combo.addItems(["All", "Favorites", "Recent"])
        self.filter_combo.currentTextChanged.connect(self._on_filter_change)
        self.filter_combo.setFixedWidth(120)
        header_layout.addWidget(self.filter_combo)

        self.mood_combo = QComboBox()
        self.mood_combo.addItems(["All Moods", "Romantic", "Sad", "Motivational", "Funny", "Philosophical", "Friendship", "Patriotic"])
        self.mood_combo.currentTextChanged.connect(self._on_filter_change)
        self.mood_combo.setFixedWidth(150)
        header_layout.addWidget(self.mood_combo)

        add_btn = QPushButton("+ New Shayri")
        add_btn.setObjectName("primaryButton")
        add_btn.clicked.connect(self._add_shayri)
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

        self.shayri_list = QListWidget()
        self.shayri_list.setSpacing(8)
        self.shayri_list.setStyleSheet("""
            QListWidget { border: none; background: transparent; }
        """)
        self.shayri_list.currentItemChanged.connect(self._on_shayri_selected)
        left_layout.addWidget(self.shayri_list, 1)

        splitter.addWidget(left_panel)

        self.editor = ShayriEditor()
        splitter.addWidget(self.editor)

        splitter.setSizes([400, 600])
        layout.addWidget(splitter, 1)

        btn_layout = QHBoxLayout()
        btn_layout.addStretch()

        save_btn = QPushButton("Save")
        save_btn.setObjectName("primaryButton")
        save_btn.clicked.connect(self._save_shayri)
        btn_layout.addWidget(save_btn)

        layout.addLayout(btn_layout)

        self.current_shayri = None

    def _on_search(self, query: str):
        self.refresh(query)

    def _on_filter_change(self, _):
        self.refresh()

    def _add_shayri(self):
        self.current_shayri = None
        self.shayri_list.clearSelection()
        self.editor.set_data({})
        self.editor.content_edit.setFocus()

    def refresh(self, query: str = ""):
        filter_text = self.filter_combo.currentText()
        mood_filter = self.mood_combo.currentText()

        if query:
            items = self.shayri_svc.search(query)
        elif filter_text == "Favorites":
            items = self.shayri_svc.get_favorites()
        elif filter_text == "Recent":
            items = self.shayri_svc.get_all(order_by="created_at DESC LIMIT 50")
        else:
            items = self.shayri_svc.get_all(order_by="created_at DESC")

        if mood_filter != "All Moods":
            items = [s for s in items if s.mood == mood_filter]

        current_id = self.current_shayri.id if self.current_shayri else None

        self.shayri_list.clear()
        for shayri in items:
            card = ShayriCard(shayri)
            card.shayri_clicked.connect(lambda sid: self._select_shayri(sid))
            card.shayri_deleted.connect(lambda: self.refresh())
            item = QListWidgetItem()
            item.setSizeHint(card.sizeHint())
            item.setData(Qt.ItemDataRole.UserRole, shayri.id)
            self.shayri_list.addItem(item)
            self.shayri_list.setItemWidget(item, card)

        if current_id:
            for i in range(self.shayri_list.count()):
                item = self.shayri_list.item(i)
                if item.data(Qt.ItemDataRole.UserRole) == current_id:
                    self.shayri_list.setCurrentItem(item)
                    break
        elif self.shayri_list.count() > 0:
            self.shayri_list.setCurrentRow(0)

    def _select_shayri(self, shayri_id: str):
        for i in range(self.shayri_list.count()):
            item = self.shayri_list.item(i)
            if item.data(Qt.ItemDataRole.UserRole) == shayri_id:
                self.shayri_list.setCurrentItem(item)
                break

    def _on_shayri_selected(self, current, previous):
        if current:
            shayri_id = current.data(Qt.ItemDataRole.UserRole)
            shayri = self.shayri_svc.get(shayri_id)
            if shayri:
                self.current_shayri = shayri
                self.editor.set_data({
                    'content': shayri.content,
                    'language': shayri.language,
                    'mood': shayri.mood,
                    'tags': shayri.tags,
                })

    def _save_shayri(self):
        data = self.editor.get_data()
        if not data.get('content'):
            return

        if self.current_shayri:
            for key, value in data.items():
                setattr(self.current_shayri, key, value)
            self.shayri_svc.update(self.current_shayri)
        else:
            from core.models import Shayri
            shayri = Shayri(**data)
            self.shayri_svc.create(shayri)
            self.current_shayri = shayri

        self.refresh()