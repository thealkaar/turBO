from PySide6.QtWidgets import QWidget, QHBoxLayout, QLineEdit, QPushButton, QMenu, QLabel
from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QIcon, QKeySequence, QShortcut, QAction


class SearchBar(QWidget):
    search_changed = Signal(str)
    search_submitted = Signal(str)
    filter_changed = Signal(dict)

    def __init__(self, placeholder="Search...", parent=None):
        super().__init__(parent)
        self.placeholder = placeholder
        self._filters = {}
        self._setup_ui()

    def _setup_ui(self):
        self.setFixedHeight(44)
        self.setStyleSheet("""
            QWidget {
                background-color: #181825;
                border-radius: 8px;
                border: 1px solid #313244;
            }
        """)

        layout = QHBoxLayout(self)
        layout.setContentsMargins(12, 4, 12, 4)
        layout.setSpacing(8)

        self.search_icon = QLabel("🔍")
        self.search_icon.setStyleSheet("color: #6c7086; font-size: 14px;")
        layout.addWidget(self.search_icon)

        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText(self.placeholder)
        self.search_input.setStyleSheet("""
            QLineEdit {
                background: transparent;
                border: none;
                color: #cdd6f4;
                font-size: 13px;
            }
            QLineEdit:focus { color: #cdd6f4; }
        """)
        self.search_input.textChanged.connect(self._on_text_changed)
        self.search_input.returnPressed.connect(self._on_return_pressed)
        layout.addWidget(self.search_input, 1)

        self.clear_btn = QPushButton("✕")
        self.clear_btn.setFixedSize(24, 24)
        self.clear_btn.setStyleSheet("""
            QPushButton { background: transparent; border: none; color: #6c7086; border-radius: 4px; }
            QPushButton:hover { background-color: #313244; color: #cdd6f4; }
        """)
        self.clear_btn.clicked.connect(self.clear)
        self.clear_btn.hide()
        layout.addWidget(self.clear_btn)

        self.filter_btn = QPushButton("⚙")
        self.filter_btn.setFixedSize(24, 24)
        self.filter_btn.setStyleSheet("""
            QPushButton { background: transparent; border: none; color: #6c7086; border-radius: 4px; }
            QPushButton:hover { background-color: #313244; color: #cdd6f4; }
        """)
        self.filter_btn.clicked.connect(self._show_filter_menu)
        layout.addWidget(self.filter_btn)

        shortcut = QShortcut(QKeySequence(Qt.Key.Key_Escape), self)
        shortcut.activated.connect(self.clear)

    def _on_text_changed(self, text: str):
        self.clear_btn.setVisible(bool(text))
        self.search_changed.emit(text)

    def _on_return_pressed(self):
        self.search_submitted.emit(self.search_input.text())

    def _show_filter_menu(self):
        menu = QMenu(self)
        menu.setStyleSheet("""
            QMenu { background-color: #1e1e2e; border: 1px solid #313244; border-radius: 6px; }
            QMenu::item { padding: 8px 20px; border-radius: 4px; }
            QMenu::item:selected { background-color: #313244; }
        """)

        clear_filters = QAction("Clear All Filters", self)
        clear_filters.triggered.connect(self._clear_filters)
        menu.addAction(clear_filters)

        menu.addSeparator()

        menu.exec(self.filter_btn.mapToGlobal(self.filter_btn.rect().bottomLeft()))

    def _clear_filters(self):
        self._filters = {}
        self.filter_changed.emit({})
        self.filter_btn.setStyleSheet("""
            QPushButton { background: transparent; border: none; color: #6c7086; border-radius: 4px; }
            QPushButton:hover { background-color: #313244; color: #cdd6f4; }
        """)

    def set_filters(self, filters: dict):
        self._filters = filters
        has_filters = bool(filters)
        self.filter_btn.setStyleSheet(f"""
            QPushButton {{ background: transparent; border: none; color: {"#89b4fa" if has_filters else "#6c7086"}; border-radius: 4px; }}
            QPushButton:hover {{ background-color: #313244; color: #cdd6f4; }}
        """)
        self.filter_changed.emit(filters)

    def get_filters(self) -> dict:
        return self._filters.copy()

    def clear(self):
        self.search_input.clear()
        self.search_input.setFocus()

    def set_text(self, text: str):
        self.search_input.setText(text)

    def get_text(self) -> str:
        return self.search_input.text()