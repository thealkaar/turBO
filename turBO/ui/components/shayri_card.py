from PySide6.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QMenu, QTextEdit, QComboBox, QLineEdit
from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QAction, QFont, QTextDocument

from core.models import Shayri
from core.services import ShayriService


class ShayriCard(QWidget):
    shayri_clicked = Signal(str)
    shayri_deleted = Signal(str)

    def __init__(self, shayri: Shayri, parent=None):
        super().__init__(parent)
        self.shayri = shayri
        self.shayri_svc = ShayriService()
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

        if self.shayri.language:
            lang_label = QLabel(self.shayri.language)
            lang_label.setStyleSheet("""
                background-color: #cba6f7;
                color: #1e1e2e;
                padding: 2px 8px;
                border-radius: 10px;
                font-size: 10px;
                font-weight: 600;
            """)
            header_layout.addWidget(lang_label)

        if self.shayri.mood:
            mood_label = QLabel(self.shayri.mood)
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

        if self.shayri.is_favorite:
            fav = QLabel("★")
            fav.setStyleSheet("color: #f9e2af; font-size: 18px;")
            header_layout.addWidget(fav)

        menu_btn = QPushButton("⋮")
        menu_btn.setFixedSize(28, 28)
        menu_btn.setStyleSheet("""
            QPushButton { background: transparent; border: none; color: #a6adc8; font-size: 16px; border-radius: 4px; }
            QPushButton:hover { background-color: #45475a; color: #cdd6f4; }
        """)
        menu_btn.clicked.connect(self._show_menu)
        header_layout.addWidget(menu_btn)

        layout.addLayout(header_layout)

        content = QLabel(self.shayri.content)
        content.setStyleSheet("color: #cdd6f4; font-size: 14px; line-height: 1.7;")
        content.setWordWrap(True)
        content.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
        layout.addWidget(content)

        if self.shayri.tags:
            tags_text = "  ".join([f"#{t}" for t in self.shayri.tags])
            tags_label = QLabel(tags_text)
            tags_label.setStyleSheet("color: #89b4fa; font-size: 11px;")
            layout.addWidget(tags_label)

        self.mousePressEvent = lambda e: self.shayri_clicked.emit(self.shayri.id) if e.button() == Qt.MouseButton.LeftButton else None

    def _show_menu(self):
        menu = QMenu(self)
        menu.setStyleSheet("""
            QMenu { background-color: #1e1e2e; border: 1px solid #313244; border-radius: 6px; }
            QMenu::item { padding: 8px 20px; border-radius: 4px; }
            QMenu::item:selected { background-color: #313244; }
        """)

        edit_action = QAction("Edit", self)
        edit_action.triggered.connect(lambda: self._edit_shayri())
        menu.addAction(edit_action)

        fav_action = QAction("Remove from Favorites" if self.shayri.is_favorite else "Add to Favorites", self)
        fav_action.triggered.connect(lambda: self._toggle_favorite())
        menu.addAction(fav_action)

        menu.addSeparator()

        copy_action = QAction("Copy Text", self)
        copy_action.triggered.connect(lambda: self._copy_text())
        menu.addAction(copy_action)

        delete_action = QAction("Delete", self)
        delete_action.triggered.connect(lambda: self.shayri_deleted.emit(self.shayri.id))
        menu.addAction(delete_action)

        menu.exec(self.mapToGlobal(self.rect().bottomRight()))

    def _toggle_favorite(self):
        self.shayri.is_favorite = not self.shayri.is_favorite
        self.shayri_svc.update(self.shayri)

    def _copy_text(self):
        from PySide6.QtWidgets import QApplication
        QApplication.clipboard().setText(self.shayri.content)

    def _edit_shayri(self):
        from ui.components.quick_add import QuickAddDialog
        dialog = QuickAddDialog("shayri", self.shayri, self)
        if dialog.exec():
            updated = dialog.get_data()
            for key, value in updated.items():
                setattr(self.shayri, key, value)
            self.shayri_svc.update(self.shayri)
            self._refresh()

    def _refresh(self):
        pass


class ShayriEditor(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self._setup_ui()

    def _setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(12)

        self.content_edit = QTextEdit()
        self.content_edit.setPlaceholderText("Write your shayri...")
        self.content_edit.setStyleSheet("""
            QTextEdit {
                background-color: #181825;
                color: #cdd6f4;
                border: 1px solid #313244;
                border-radius: 8px;
                padding: 16px;
                font-family: 'Noto Nastaliq Urdu', 'Segoe UI', sans-serif;
                font-size: 16px;
                line-height: 1.8;
            }
            QTextEdit:focus { border-color: #89b4fa; }
        """)
        layout.addWidget(self.content_edit, 1)

        meta_layout = QHBoxLayout()

        self.language_combo = QComboBox()
        self.language_combo.addItems(["Hindi", "Urdu", "English", "Punjabi", "Gujarati", "Marathi", "Bengali", "Other"])
        self.language_combo.setEditable(True)
        self.language_combo.setStyleSheet("""
            QComboBox { background-color: #181825; color: #cdd6f4; border: 1px solid #313244; border-radius: 6px; padding: 8px 12px; }
        """)
        meta_layout.addWidget(QLabel("Language:"))
        meta_layout.addWidget(self.language_combo)

        self.mood_combo = QComboBox()
        self.mood_combo.addItems(["Romantic", "Sad", "Motivational", "Funny", "Philosophical", "Friendship", "Patriotic", "Other"])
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

    def get_data(self) -> dict:
        return {
            'content': self.content_edit.toPlainText().strip(),
            'language': self.language_combo.currentText().strip(),
            'mood': self.mood_combo.currentText().strip(),
            'tags': [t.strip() for t in self.tags_edit.text().split(',') if t.strip()]
        }

    def set_data(self, data: dict):
        self.content_edit.setPlainText(data.get('content', ''))
        self.language_combo.setCurrentText(data.get('language', ''))
        self.mood_combo.setCurrentText(data.get('mood', ''))
        self.tags_edit.setText(', '.join(data.get('tags', [])))


from PySide6.QtWidgets import QLineEdit