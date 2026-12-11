from PySide6.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QCheckBox, QLabel, QMenu, QPushButton
from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QAction, QFont

from core.models import Task
from core.services import TaskService


class TaskCard(QWidget):
    task_updated = Signal(str)
    task_deleted = Signal(str)

    def __init__(self, task: Task, parent=None):
        super().__init__(parent)
        self.task = task
        self.task_svc = TaskService()
        self._setup_ui()

    def _setup_ui(self):
        self.setObjectName("taskCard")
        self.setStyleSheet("""
            #taskCard {
                background-color: #313244;
                border-radius: 8px;
                padding: 4px;
            }
            #taskCard:hover {
                background-color: #45475a;
            }
        """)

        layout = QHBoxLayout(self)
        layout.setContentsMargins(12, 8, 12, 8)
        layout.setSpacing(12)

        self.checkbox = QCheckBox()
        self.checkbox.setChecked(self.task.status == 'done')
        self.checkbox.stateChanged.connect(self._on_status_change)
        layout.addWidget(self.checkbox)

        content_layout = QVBoxLayout()
        content_layout.setSpacing(4)

        title_layout = QHBoxLayout()
        self.title_label = QLabel(self.task.title)
        self.title_label.setWordWrap(True)
        font = QFont()
        font.setPointSize(13)
        if self.task.status == 'done':
            font.setStrikeOut(True)
            self.title_label.setStyleSheet("color: #6c7086;")
        self.title_label.setFont(font)
        title_layout.addWidget(self.title_label, 1)

        if self.task.priority > 0:
            priority_colors = {1: "#a6e3a1", 2: "#fab387"}
            priority_label = QLabel("!" * self.task.priority)
            priority_label.setStyleSheet(f"color: {priority_colors.get(self.task.priority, '#cdd6f4')}; font-weight: bold; font-size: 14px;")
            title_layout.addWidget(priority_label)

        content_layout.addLayout(title_layout)

        if self.task.description:
            desc_label = QLabel(self.task.description)
            desc_label.setStyleSheet("color: #a6adc8; font-size: 11px;")
            desc_label.setWordWrap(True)
            content_layout.addWidget(desc_label)

        meta_layout = QHBoxLayout()
        meta_layout.setSpacing(16)

        if self.task.due_date:
            due_label = QLabel(f"📅 {self.task.due_date}")
            due_label.setStyleSheet("color: #f9e2af; font-size: 11px;")
            if self.task.status != 'done':
                from datetime import datetime
                due = datetime.fromisoformat(self.task.due_date).date()
                if due < datetime.now().date():
                    due_label.setStyleSheet("color: #f38ba8; font-size: 11px; font-weight: bold;")
            meta_layout.addWidget(due_label)

        if self.task.tags:
            tags_text = ", ".join(self.task.tags)
            tags_label = QLabel(f"🏷 {tags_text}")
            tags_label.setStyleSheet("color: #89b4fa; font-size: 11px;")
            meta_layout.addWidget(tags_label)

        meta_layout.addStretch()
        content_layout.addLayout(meta_layout)

        layout.addLayout(content_layout, 1)

        menu_btn = QPushButton("⋮")
        menu_btn.setFixedSize(28, 28)
        menu_btn.setStyleSheet("""
            QPushButton {
                background: transparent;
                border: none;
                color: #a6adc8;
                font-size: 16px;
                border-radius: 4px;
            }
            QPushButton:hover {
                background-color: #45475a;
                color: #cdd6f4;
            }
        """)
        menu_btn.clicked.connect(self._show_menu)
        layout.addWidget(menu_btn)

    def _on_status_change(self, state):
        new_status = 'done' if state == Qt.CheckState.Checked.value else 'todo'
        if new_status != self.task.status:
            self.task.status = new_status
            self.task.completed_at = datetime.now().isoformat() if new_status == 'done' else None
            self.task_svc.update(self.task)
            self.task_updated.emit(self.task.id)
            self._refresh_style()

    def _refresh_style(self):
        if self.task.status == 'done':
            self.title_label.setStyleSheet("color: #6c7086; text-decoration: line-through;")
        else:
            self.title_label.setStyleSheet("color: #cdd6f4;")

    def _show_menu(self):
        menu = QMenu(self)
        menu.setStyleSheet("""
            QMenu { background-color: #1e1e2e; border: 1px solid #313244; border-radius: 6px; }
            QMenu::item { padding: 8px 20px; border-radius: 4px; }
            QMenu::item:selected { background-color: #313244; }
        """)

        edit_action = QAction("Edit", self)
        edit_action.triggered.connect(lambda: self._edit_task())
        menu.addAction(edit_action)

        duplicate_action = QAction("Duplicate", self)
        duplicate_action.triggered.connect(lambda: self._duplicate_task())
        menu.addAction(duplicate_action)

        menu.addSeparator()

        delete_action = QAction("Delete", self)
        delete_action.triggered.connect(lambda: self.task_deleted.emit(self.task.id))
        menu.addAction(delete_action)

        menu.exec(self.mapToGlobal(self.rect().bottomRight()))

    def _edit_task(self):
        from ui.components.quick_add import QuickAddDialog
        dialog = QuickAddDialog("task", self.task, self)
        if dialog.exec():
            updated = dialog.get_data()
            for key, value in updated.items():
                setattr(self.task, key, value)
            self.task_svc.update(self.task)
            self.task_updated.emit(self.task.id)
            self._refresh_content()

    def _duplicate_task(self):
        new_task = Task(
            title=self.task.title + " (copy)",
            description=self.task.description,
            priority=self.task.priority,
            tags=self.task.tags.copy()
        )
        self.task_svc.create(new_task)
        self.task_updated.emit(new_task.id)

    def _refresh_content(self):
        self.title_label.setText(self.task.title)
        self.checkbox.setChecked(self.task.status == 'done')
        self._refresh_style()


from datetime import datetime