from PySide6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QListWidget, 
                                QListWidgetItem, QLineEdit, QFrame, QScrollArea)
from PySide6.QtCore import Qt, Signal, QPropertyAnimation, QEasingCurve, QRect, QPoint, QTimer
from PySide6.QtGui import QFont, QMouseEvent

from core.services import TaskService, NoteService
from core.models import Task, Note
from ui.components.task_card import TaskCard
from ui.components.quick_add import QuickAddDialog


class TrayPopup(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowFlags(
            Qt.WindowType.FramelessWindowHint |
            Qt.WindowType.Popup |
            Qt.WindowType.WindowStaysOnTopHint
        )
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self.setFixedWidth(360)
        
        self.animation = QPropertyAnimation(self, b"geometry")
        self.animation.setDuration(200)
        self.animation.setEasingCurve(QEasingCurve.Type.OutCubic)
        
        self._setup_ui()
        self.hide()

    def _setup_ui(self):
        self.container = QFrame()
        self.container.setStyleSheet("""
            QFrame {
                background-color: #1e1e2e;
                border-radius: 12px;
                border: 1px solid #313244;
            }
        """)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(8, 8, 8, 8)
        layout.addWidget(self.container)

        container_layout = QVBoxLayout(self.container)
        container_layout.setContentsMargins(16, 16, 16, 16)
        container_layout.setSpacing(16)

        header = QHBoxLayout()
        title = QLabel("turBO Quick Access")
        title.setStyleSheet("font-size: 16px; font-weight: 700; color: #cdd6f4;")
        header.addWidget(title)
        header.addStretch()

        close_btn = QPushButton("✕")
        close_btn.setFixedSize(24, 24)
        close_btn.setStyleSheet("""
            QPushButton { background: transparent; border: none; color: #a6adc8; border-radius: 4px; }
            QPushButton:hover { background-color: #313244; color: #cdd6f4; }
        """)
        close_btn.clicked.connect(self.hide)
        header.addWidget(close_btn)

        container_layout.addLayout(header)

        quick_actions = QHBoxLayout()
        quick_actions.setSpacing(8)

        for text, icon, action_type in [
            ("Task", "➕", "task"),
            ("Note", "📝", "note"),
            ("Goal", "🎯", "goal"),
            ("Shayri", "📜", "shayri"),
        ]:
            btn = QPushButton(f"{icon} {text}")
            btn.setStyleSheet("""
                QPushButton { background-color: #313244; color: #cdd6f4; border: 1px solid #45475a; border-radius: 6px; padding: 8px 12px; font-size: 12px; }
                QPushButton:hover { background-color: #45475a; border-color: #89b4fa; }
            """)
            btn.clicked.connect(lambda checked, t=action_type: self._quick_add(t))
            quick_actions.addWidget(btn)

        container_layout.addLayout(quick_actions)

        line = QFrame()
        line.setFrameShape(QFrame.Shape.HLine)
        line.setStyleSheet("color: #313244;")
        container_layout.addWidget(line)

        today_label = QLabel("Today's Tasks")
        today_label.setStyleSheet("font-size: 13px; font-weight: 600; color: #cdd6f4;")
        container_layout.addWidget(today_label)

        self.tasks_list = QListWidget()
        self.tasks_list.setSpacing(4)
        self.tasks_list.setStyleSheet("""
            QListWidget { border: none; background: transparent; }
        """)
        self.tasks_list.setMaximumHeight(200)
        container_layout.addWidget(self.tasks_list)

        footer = QHBoxLayout()
        open_app = QPushButton("Open Full App")
        open_app.setObjectName("primaryButton")
        open_app.setStyleSheet("""
            QPushButton#primaryButton { background-color: #89b4fa; color: #1e1e2e; border: none; border-radius: 6px; padding: 10px; font-weight: 600; }
            QPushButton#primaryButton:hover { background-color: #b4befe; }
        """)
        open_app.clicked.connect(self._open_main_app)
        footer.addWidget(open_app)

        container_layout.addLayout(footer)

    def show_at_position(self, pos: QPoint):
        self.move(pos)
        self.refresh_content()
        self.show()
        self.raise_()
        self.activateWindow()

        start_rect = QRect(pos.x(), pos.y(), self.width(), 0)
        end_rect = QRect(pos.x(), pos.y(), self.width(), self.height())
        self.animation.setStartValue(start_rect)
        self.animation.setEndValue(end_rect)
        self.animation.start()

    def hideEvent(self, event):
        self.animation.stop()
        super().hideEvent(event)

    def _quick_add(self, action_type: str):
        dialog = QuickAddDialog(action_type, parent=self)
        if dialog.exec():
            data = dialog.get_data()
            if action_type == "task":
                from core.services import TaskService
                from core.models import Task
                task = Task(**data)
                TaskService().create(task)
            elif action_type == "note":
                from core.services import NoteService
                from core.models import Note
                note = Note(**data)
                NoteService().create(note)
            elif action_type == "goal":
                from core.services import GoalService
                from core.models import Goal
                goal = Goal(**data)
                GoalService().create(goal)
            elif action_type == "shayri":
                from core.services import ShayriService
                from core.models import Shayri
                shayri = Shayri(**data)
                ShayriService().create(shayri)
            self.refresh_content()
        self.hide()

    def _open_main_app(self):
        from PySide6.QtWidgets import QApplication
        for widget in QApplication.topLevelWidgets():
            if widget.objectName() == "MainWindow":
                widget.show()
                widget.raise_()
                widget.activateWindow()
                break
        self.hide()

    def refresh_content(self):
        self.tasks_list.clear()
        tasks = TaskService().get_today_tasks()[:5]
        for task in tasks:
            card = TaskCard(task)
            card.setFixedWidth(320)
            item = QListWidgetItem()
            item.setSizeHint(card.sizeHint())
            self.tasks_list.addItem(item)
            self.tasks_list.setItemWidget(item, card)

        if not tasks:
            empty = QLabel("No tasks for today ✨")
            empty.setStyleSheet("color: #6c7086; font-size: 12px; padding: 16px;")
            empty.setAlignment(Qt.AlignmentFlag.AlignCenter)
            item = QListWidgetItem()
            item.setSizeHint(empty.sizeHint())
            self.tasks_list.addItem(item)
            self.tasks_list.setItemWidget(item, empty)