from PySide6.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QTextEdit, QToolBar, QComboBox, QLabel
from PySide6.QtCore import Qt, Signal, Slot
from PySide6.QtGui import QAction, QFont, QTextCharFormat, QTextCursor, QColor, QIcon
from markdown_it import MarkdownIt
from pygments import highlight
from pygments.lexers import get_lexer_by_name
from pygments.formatters import HtmlFormatter


class MarkdownEditor(QWidget):
    content_changed = Signal(str)
    title_changed = Signal(str)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.md = MarkdownIt()
        self._setup_ui()

    def _setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(8)

        toolbar = QToolBar()
        from PySide6.QtCore import QSize
        toolbar.setIconSize(QSize(int(self.fontMetrics().height() * 1.2), int(self.fontMetrics().height() * 1.2)))
        toolbar.setStyleSheet("QToolBar { border: none; background: transparent; spacing: 4px; }")

        actions = [
            ("Bold", "B", "Ctrl+B", self._bold),
            ("Italic", "I", "Ctrl+I", self._italic),
            ("Code", "`", "Ctrl+E", self._code),
            ("Link", "🔗", "Ctrl+L", self._link),
            ("Image", "🖼", "", self._image),
            (None, None, None, None),
            ("Heading 1", "H1", "Ctrl+1", lambda: self._heading(1)),
            ("Heading 2", "H2", "Ctrl+2", lambda: self._heading(2)),
            ("Heading 3", "H3", "Ctrl+3", lambda: self._heading(3)),
            (None, None, None, None),
            ("Bullet List", "•", "Ctrl+Shift+8", self._bullet_list),
            ("Numbered List", "1.", "Ctrl+Shift+9", self._numbered_list),
            ("Task List", "☑", "", self._task_list),
            (None, None, None, None),
            ("Quote", "❝", "Ctrl+Shift+Q", self._quote),
            ("Divider", "—", "", self._hr),
        ]

        for text, shortcut_text, shortcut, handler in actions:
            if text is None:
                toolbar.addSeparator()
                continue
            action = QAction(text, self)
            if shortcut:
                action.setShortcut(shortcut)
            action.triggered.connect(handler)
            toolbar.addAction(action)

        layout.addWidget(toolbar)

        self.editor = QTextEdit()
        self.editor.setPlaceholderText("Write your note in Markdown...")
        self.editor.setAcceptRichText(False)
        self.editor.textChanged.connect(self._on_text_changed)
        self.editor.setStyleSheet("""
            QTextEdit {
                background-color: #181825;
                color: #cdd6f4;
                border: 1px solid #313244;
                border-radius: 8px;
                padding: 12px;
                font-family: 'JetBrains Mono', 'Fira Code', monospace;
                font-size: 13px;
                line-height: 1.6;
            }
            QTextEdit:focus {
                border-color: #89b4fa;
            }
        """)
        layout.addWidget(self.editor, 1)

        self.preview = QTextEdit()
        self.preview.setReadOnly(True)
        self.preview.setStyleSheet("""
            QTextEdit {
                background-color: #1e1e2e;
                color: #cdd6f4;
                border: 1px solid #313244;
                border-radius: 8px;
                padding: 12px;
                font-family: 'Segoe UI', sans-serif;
                font-size: 13px;
                line-height: 1.7;
            }
        """)
        self.preview.hide()
        layout.addWidget(self.preview, 1)

        self.show_preview = False

    def _on_text_changed(self):
        text = self.editor.toPlainText()
        self.content_changed.emit(text)
        if self.show_preview:
            self._update_preview(text)

    def _update_preview(self, text: str):
        html = self.md.render(text)
        css = """
        <style>
            body { font-family: 'Segoe UI', sans-serif; line-height: 1.7; color: #cdd6f4; }
            h1 { color: #89b4fa; border-bottom: 1px solid #313244; padding-bottom: 4px; }
            h2 { color: #b4befe; }
            h3 { color: #cba6f7; }
            code { background: #313244; padding: 2px 6px; border-radius: 4px; font-family: 'JetBrains Mono', monospace; color: #fab387; }
            pre { background: #181825; padding: 12px; border-radius: 8px; overflow-x: auto; border: 1px solid #313244; }
            pre code { background: none; padding: 0; color: #cdd6f4; }
            blockquote { border-left: 3px solid #89b4fa; padding-left: 12px; margin: 8px 0; color: #a6adc8; }
            ul, ol { padding-left: 24px; }
            li { margin: 4px 0; }
            input[type=checkbox] { margin-right: 8px; }
            a { color: #89b4fa; }
            hr { border: none; border-top: 1px solid #313244; margin: 16px 0; }
            table { border-collapse: collapse; width: 100%; }
            th, td { border: 1px solid #313244; padding: 8px; text-align: left; }
            th { background: #313244; }
        </style>
        """
        self.preview.setHtml(css + html)

    def set_content(self, text: str):
        self.editor.setPlainText(text)
        if self.show_preview:
            self._update_preview(text)

    def get_content(self) -> str:
        return self.editor.toPlainText()

    def toggle_preview(self, show: bool):
        self.show_preview = show
        self.editor.setVisible(not show)
        self.preview.setVisible(show)
        if show:
            self._update_preview(self.editor.toPlainText())

    def _apply_format(self, fmt: QTextCharFormat):
        cursor = self.editor.textCursor()
        if cursor.hasSelection():
            cursor.mergeCharFormat(fmt)
        else:
            cursor.select(QTextCursor.SelectionType.WordUnderCursor)
            cursor.mergeCharFormat(fmt)
        self.editor.setTextCursor(cursor)

    def _bold(self):
        fmt = QTextCharFormat()
        fmt.setFontWeight(QFont.Weight.Bold)
        self._apply_format(fmt)

    def _italic(self):
        fmt = QTextCharFormat()
        fmt.setFontItalic(True)
        self._apply_format(fmt)

    def _code(self):
        fmt = QTextCharFormat()
        fmt.setFontFamily("JetBrains Mono")
        fmt.setBackground(QColor("#313244"))
        fmt.setForeground(QColor("#fab387"))
        self._apply_format(fmt)

    def _heading(self, level: int):
        cursor = self.editor.textCursor()
        cursor.beginEditBlock()
        cursor.movePosition(QTextCursor.MoveOperation.StartOfBlock)
        cursor.movePosition(QTextCursor.MoveOperation.EndOfBlock, QTextCursor.MoveMode.KeepAnchor)
        text = cursor.selectedText()
        prefix = "#" * level + " "
        if not text.startswith(prefix):
            cursor.insertText(prefix + text)
        cursor.endEditBlock()

    def _bullet_list(self):
        cursor = self.editor.textCursor()
        cursor.beginEditBlock()
        cursor.movePosition(QTextCursor.MoveOperation.StartOfBlock)
        cursor.movePosition(QTextCursor.MoveOperation.EndOfBlock, QTextCursor.MoveMode.KeepAnchor)
        text = cursor.selectedText()
        lines = text.split('\n')
        new_lines = [f"- {line}" if line and not line.startswith(('- ', '* ')) else line for line in lines]
        cursor.insertText('\n'.join(new_lines))
        cursor.endEditBlock()

    def _numbered_list(self):
        cursor = self.editor.textCursor()
        cursor.beginEditBlock()
        cursor.movePosition(QTextCursor.MoveOperation.StartOfBlock)
        cursor.movePosition(QTextCursor.MoveOperation.EndOfBlock, QTextCursor.MoveMode.KeepAnchor)
        text = cursor.selectedText()
        lines = text.split('\n')
        new_lines = [f"{i+1}. {line}" if line and not line[0].isdigit() else line for i, line in enumerate(lines)]
        cursor.insertText('\n'.join(new_lines))
        cursor.endEditBlock()

    def _task_list(self):
        cursor = self.editor.textCursor()
        cursor.beginEditBlock()
        cursor.movePosition(QTextCursor.MoveOperation.StartOfBlock)
        cursor.movePosition(QTextCursor.MoveOperation.EndOfBlock, QTextCursor.MoveMode.KeepAnchor)
        text = cursor.selectedText()
        lines = text.split('\n')
        new_lines = [f"- [ ] {line}" if line and not line.startswith('- [') else line for line in lines]
        cursor.insertText('\n'.join(new_lines))
        cursor.endEditBlock()

    def _quote(self):
        cursor = self.editor.textCursor()
        cursor.beginEditBlock()
        cursor.movePosition(QTextCursor.MoveOperation.StartOfBlock)
        cursor.movePosition(QTextCursor.MoveOperation.EndOfBlock, QTextCursor.MoveMode.KeepAnchor)
        text = cursor.selectedText()
        lines = text.split('\n')
        new_lines = [f"> {line}" if line and not line.startswith('> ') else line for line in lines]
        cursor.insertText('\n'.join(new_lines))
        cursor.endEditBlock()

    def _hr(self):
        cursor = self.editor.textCursor()
        cursor.insertText("\n---\n")

    def _link(self):
        cursor = self.editor.textCursor()
        if cursor.hasSelection():
            text = cursor.selectedText()
            cursor.insertText(f"[{text}](url)")
        else:
            cursor.insertText("[link](url)")

    def _image(self):
        cursor = self.editor.textCursor()
        cursor.insertText("![alt text](image_url)")


class NoteCard(QWidget):
    note_clicked = Signal(str)

    def __init__(self, note, parent=None):
        super().__init__(parent)
        self.note = note
        self._setup_ui()

    def _setup_ui(self):
        self.setStyleSheet("""
            QWidget {
                background-color: #313244;
                border-radius: 8px;
            }
            QWidget:hover {
                background-color: #45475a;
            }
        """)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(16, 12, 16, 12)
        layout.setSpacing(8)

        header_layout = QHBoxLayout()
        title = QLabel(self.note.title)
        title.setStyleSheet("font-size: 14px; font-weight: 600; color: #cdd6f4;")
        title.setWordWrap(True)
        header_layout.addWidget(title, 1)

        if self.note.is_favorite:
            fav = QLabel("★")
            fav.setStyleSheet("color: #f9e2af; font-size: 16px;")
            header_layout.addWidget(fav)

        layout.addLayout(header_layout)

        preview = self.note.content[:150] + ("..." if len(self.note.content) > 150 else "")
        preview_label = QLabel(preview)
        preview_label.setStyleSheet("color: #a6adc8; font-size: 12px;")
        preview_label.setWordWrap(True)
        layout.addWidget(preview_label)

        if self.note.tags:
            tags_text = "  ".join([f"#{t}" for t in self.note.tags])
            tags_label = QLabel(tags_text)
            tags_label.setStyleSheet("color: #89b4fa; font-size: 11px;")
            layout.addWidget(tags_label)

        self.mousePressEvent = lambda e: self.note_clicked.emit(self.note.id) if e.button() == Qt.MouseButton.LeftButton else None