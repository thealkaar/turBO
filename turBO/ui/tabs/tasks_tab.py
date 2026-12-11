from PySide6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QListWidget, 
                                QListWidgetItem, QComboBox, QTabWidget, QSplitter, QFrame, QScrollArea)
from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QFont

from core.services import TaskService
from core.models import Task
from ui.components.task_card import TaskCard
from ui.components.search_bar import SearchBar
from ui.components.quick_add import QuickAddDialog


class KanbanColumn(QFrame):
    task_moved = Signal(str, str)

    def __init__(self, title: str, status: str, parent=None):
        super().__init__(parent)
        self.status = status
        self.setFrameShape(QFrame.Shape.StyledPanel)
        self.setStyleSheet("""
            QFrame {
                background-color: #181825;
                border-radius: 10px;
                border: 1px solid #313244;
            }
        """)
        self.setMinimumWidth(280)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(12, 12, 12, 12)
        layout.setSpacing(8)

        header = QHBoxLayout()
        title_label = QLabel(title)
        title_label.setStyleSheet("font-size: 14px; font-weight: 600; color: #cdd6f4;")
        header.addWidget(title_label)

        self.count_label = QLabel("0")
        self.count_label.setStyleSheet("color: #a6adc8; font-size: 12px;")
        header.addWidget(self.count_label)
        header.addStretch()

        layout.addLayout(header)

        self.list = QListWidget()
        self.list.setSpacing(8)
        self.list.setStyleSheet("""
            QListWidget { border: none; background: transparent; }
            QListWidget::item { border: none; }
        """)
        self.list.setDragDropMode(QListWidget.DragDropMode.InternalMove)
        self.list.setDefaultDropAction(Qt.DropAction.MoveAction)
        layout.addWidget(self.list, 1)

        add_btn = QPushButton("+ Add Task")
        add_btn.setStyleSheet("""
            QPushButton { background-color: #313244; border: 1px dashed #45475a; color: #a6adc8; border-radius: 6px; padding: 8px; }
            QPushButton:hover { background-color: #45475a; border-color: #89b4fa; color: #cdd6f4; }
        """)
        add_btn.clicked.connect(lambda: self._add_task())
        layout.addWidget(add_btn)

    def _add_task(self):
        dialog = QuickAddDialog("task", parent=self)
        if dialog.exec():
            data = dialog.get_data()
            data['status'] = self.status
            from core.services import TaskService
            from core.models import Task
            task = Task(**data)
            TaskService().create(task)
            self.task_moved.emit(task.id, self.status)

    def add_task_card(self, task: Task):
        card = TaskCard(task)
        card.task_updated.connect(lambda tid: self.parent().refresh())
        card.task_deleted.connect(lambda tid: self.parent().refresh())
        item = QListWidgetItem()
        item.setSizeHint(card.sizeHint())
        self.list.addItem(item)
        self.list.setItemWidget(item, card)
        self.count_label.setText(str(self.list.count()))

    def clear(self):
        self.list.clear()
        self.count_label.setText("0")


class TasksTab(QWidget):
    task_updated = Signal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self.task_svc = TaskService()
        self._setup_ui()
        self.refresh()

    def _setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 24, 24, 24)
        layout.setSpacing(16)

        header_layout = QHBoxLayout()
        title = QLabel("Tasks")
        title.setStyleSheet("font-size: 28px; font-weight: 700; color: #cdd6f4;")
        header_layout.addWidget(title)

        header_layout.addStretch()

        self.search_bar = SearchBar("Search tasks...")
        self.search_bar.setFixedWidth(300)
        self.search_bar.search_changed.connect(self._on_search)
        header_layout.addWidget(self.search_bar)

        self.view_toggle = QComboBox()
        self.view_toggle.addItems(["Kanban", "List"])
        self.view_toggle.currentTextChanged.connect(self._on_view_change)
        self.view_toggle.setFixedWidth(120)
        header_layout.addWidget(self.view_toggle)

        add_btn = QPushButton("+ New Task")
        add_btn.setObjectName("primaryButton")
        add_btn.clicked.connect(self._add_task)
        header_layout.addWidget(add_btn)

        layout.addLayout(header_layout)

        self.stack = QWidget()
        self.stack_layout = QVBoxLayout(self.stack)
        self.stack_layout.setContentsMargins(0, 0, 0, 0)

        self.kanban_widget = QWidget()
        kanban_layout = QHBoxLayout(self.kanban_widget)
        kanban_layout.setSpacing(16)
        kanban_layout.setContentsMargins(0, 0, 0, 0)

        self.todo_col = KanbanColumn("To Do", "todo")
        self.doing_col = KanbanColumn("In Progress", "doing")
        self.done_col = KanbanColumn("Done", "done")

        self.todo_col.task_moved.connect(self._on_task_moved)
        self.doing_col.task_moved.connect(self._on_task_moved)
        self.done_col.task_moved.connect(self._on_task_moved)

        kanban_layout.addWidget(self.todo_col)
        kanban_layout.addWidget(self.doing_col)
        kanban_layout.addWidget(self.done_col)

        self.list_widget = QListWidget()
        self.list_widget.setSpacing(8)
        self.list_widget.setStyleSheet("""
            QListWidget { border: none; background: transparent; }
        """)

        self.stack_layout.addWidget(self.kanban_widget)
        self.stack_layout.addWidget(self.list_widget)
        self.list_widget.hide()

        layout.addWidget(self.stack, 1)

    def _on_view_change(self, view: str):
        if view == "Kanban":
            self.kanban_widget.show()
            self.list_widget.hide()
        else:
            self.kanban_widget.hide()
            self.list_widget.show()
        self.refresh()

    def _on_search(self, query: str):
        self.refresh(query)

    def _on_task_moved(self, task_id: str, new_status: str):
        task = self.task_svc.get(task_id)
        if task and task.status != new_status:
            task.status = new_status
            self.task_svc.update(task)
            self.refresh()

    def _add_task(self):
        dialog = QuickAddDialog("task", parent=self)
        if dialog.exec():
            data = dialog.get_data()
            from core.models import Task
            task = Task(**data)
            self.task_svc.create(task)
            self.refresh()

    def refresh(self, query: str = ""):
        if query:
            tasks = self.task_svc.search(query)
        else:
            tasks = self.task_svc.get_all(order_by="priority DESC, due_date ASC")

        if self.view_toggle.currentText() == "Kanban":
            self.todo_col.clear()
            self.doing_col.clear()
            self.done_col.clear()

            for task in tasks:
                if task.status == 'todo':
                    self.todo_col.add_task_card(task)
                elif task.status == 'doing':
                    self.doing_col.add_task_card(task)
                elif task.status == 'done':
                    self.done_col.add_task_card(task)
        else:
            self.list_widget.clear()
            for task in tasks:
                card = TaskCard(task)
                card.task_updated.connect(lambda: self.refresh())
                card.task_deleted.connect(lambda: self.refresh())
                item = QListWidgetItem()
                item.setSizeHint(card.sizeHint())
                self.list_widget.addItem(item)
                self.list_widget.setItemWidget(item, card)

        self.task_updated.emit()