from PySide6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QGridLayout, 
                                QFrame, QScrollArea, QSizePolicy)
from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QFont

from core.services import DashboardService
from core.database import get_database
from ui.components.quick_add import QuickAddDialog


class StatCard(QFrame):
    def __init__(self, title: str, value: str, icon: str, color: str, parent=None):
        super().__init__(parent)
        self.setFrameShape(QFrame.Shape.StyledPanel)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setStyleSheet(f"""
            QFrame {{
                background-color: #12121a;
                border-radius: 16px;
                border: 1px solid #1e1e2e;
            }}
            QFrame:hover {{
                background-color: #15151d;
                border-color: {color};
            }}
        """)

        layout = QHBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(16)

        icon_container = QFrame()
        icon_container.setFixedSize(56, 56)
        icon_container.setStyleSheet(f"""
            QFrame {{
                background-color: {color}20;
                border-radius: 12px;
                border: 1px solid {color}40;
            }}
        """)
        icon_layout = QVBoxLayout(icon_container)
        icon_layout.setContentsMargins(0, 0, 0, 0)

        icon_label = QLabel(icon)
        icon_label.setStyleSheet(f"font-size: 28px; color: {color};")
        icon_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        icon_layout.addWidget(icon_label)

        layout.addWidget(icon_container)

        text_layout = QVBoxLayout()
        text_layout.setSpacing(6)

        value_label = QLabel(value)
        value_label.setStyleSheet("font-size: 32px; font-weight: 700; color: #ffffff; letter-spacing: -1px;")
        text_layout.addWidget(value_label)

        title_label = QLabel(title)
        title_label.setStyleSheet("font-size: 13px; font-weight: 500; color: #8888a0; text-transform: uppercase; letter-spacing: 0.5px;")
        text_layout.addWidget(title_label)

        layout.addLayout(text_layout, 1)

        trend = QLabel("▲")
        trend.setStyleSheet(f"font-size: 14px; color: {color}; font-weight: 600;")
        trend.setAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignTop)
        layout.addWidget(trend)


class QuickActionCard(QFrame):
    clicked = Signal(str)

    def __init__(self, title: str, subtitle: str, icon: str, action_id: str, parent=None):
        super().__init__(parent)
        self.action_id = action_id
        self.setFrameShape(QFrame.Shape.StyledPanel)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setStyleSheet("""
            QFrame {
                background-color: #12121a;
                border-radius: 14px;
                border: 1px solid #1e1e2e;
            }
            QFrame:hover {
                background-color: #15151d;
                border-color: #00d4aa;
            }
        """)

        layout = QHBoxLayout(self)
        layout.setContentsMargins(18, 16, 18, 16)
        layout.setSpacing(14)

        icon_container = QFrame()
        icon_container.setFixedSize(48, 48)
        icon_container.setStyleSheet("""
            QFrame {
                background-color: rgba(0, 212, 170, 0.1);
                border-radius: 12px;
                border: 1px solid rgba(0, 212, 170, 0.2);
            }
        """)
        icon_layout = QVBoxLayout(icon_container)
        icon_layout.setContentsMargins(0, 0, 0, 0)

        icon_label = QLabel(icon)
        icon_label.setStyleSheet("font-size: 24px;")
        icon_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        icon_layout.addWidget(icon_label)

        layout.addWidget(icon_container)

        text_layout = QVBoxLayout()
        text_layout.setSpacing(4)

        title_label = QLabel(title)
        title_label.setStyleSheet("font-size: 15px; font-weight: 600; color: #ffffff;")
        text_layout.addWidget(title_label)

        subtitle_label = QLabel(subtitle)
        subtitle_label.setStyleSheet("font-size: 12px; color: #8888a0;")
        text_layout.addWidget(subtitle_label)

        layout.addLayout(text_layout, 1)

        arrow = QLabel("→")
        arrow.setStyleSheet("font-size: 20px; color: #00d4aa; font-weight: 600;")
        arrow.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(arrow)

    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self.clicked.emit(self.action_id)

    def enterEvent(self, event):
        self.setStyleSheet("""
            QFrame {
                background-color: #15151d;
                border-radius: 14px;
                border: 1px solid #00d4aa;
            }
        """)
        super().enterEvent(event)

    def leaveEvent(self, event):
        self.setStyleSheet("""
            QFrame {
                background-color: #12121a;
                border-radius: 14px;
                border: 1px solid #1e1e2e;
            }
            QFrame:hover {
                background-color: #15151d;
                border-color: #00d4aa;
            }
        """)
        super().leaveEvent(event)


class DashboardTab(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.dashboard_svc = DashboardService()
        self.db = get_database()
        self._setup_ui()
        self.refresh()

    def _setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(28, 28, 28, 28)
        layout.setSpacing(28)

        header_layout = QHBoxLayout()
        title = QLabel("Dashboard")
        title.setStyleSheet("font-size: 32px; font-weight: 700; color: #ffffff; letter-spacing: -1px;")
        header_layout.addWidget(title)
        header_layout.addStretch()

        refresh_btn = QPushButton("↻ Refresh")
        refresh_btn.setObjectName("ghostButton")
        refresh_btn.setMinimumHeight(40)
        refresh_btn.clicked.connect(self.refresh)
        header_layout.addWidget(refresh_btn)

        layout.addLayout(header_layout)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setStyleSheet("QScrollArea { border: none; background: transparent; }")
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)

        content = QWidget()
        content_layout = QVBoxLayout(content)
        content_layout.setContentsMargins(0, 0, 0, 0)
        content_layout.setSpacing(28)

        self.stats_grid = QGridLayout()
        self.stats_grid.setSpacing(20)
        content_layout.addLayout(self.stats_grid)

        divider = QFrame()
        divider.setFrameShape(QFrame.Shape.HLine)
        divider.setStyleSheet("background-color: #1e1e2e; border: none; height: 1px; margin: 4px 0;")
        content_layout.addWidget(divider)

        quick_actions_label = QLabel("Quick Actions")
        quick_actions_label.setStyleSheet("font-size: 20px; font-weight: 600; color: #ffffff; letter-spacing: -0.5px;")
        content_layout.addWidget(quick_actions_label)

        self.actions_grid = QGridLayout()
        self.actions_grid.setSpacing(16)
        content_layout.addLayout(self.actions_grid)

        content_layout.addStretch()
        scroll.setWidget(content)
        layout.addWidget(scroll, 1)

    def refresh(self):
        stats = self.dashboard_svc.get_stats()

        while self.stats_grid.count():
            item = self.stats_grid.takeAt(0)
            if item.widget():
                item.widget().deleteLater()

        stat_data = [
            ("Tasks Todo", str(stats['tasks_todo']), "📋", "#89b4fa"),
            ("In Progress", str(stats['tasks_doing']), "⚡", "#f9e2af"),
            ("Completed", str(stats['tasks_done']), "✓", "#a6e3a1"),
            ("Overdue", str(stats['tasks_overdue']), "⚠", "#f38ba8"),
            ("Active Goals", str(stats['goals_active']), "🎯", "#cba6f7"),
            ("Completed Goals", str(stats['goals_completed']), "🏆", "#f9e2af"),
            ("Notes", str(stats['notes_total']), "📝", "#89b4fa"),
            ("Shayri", str(stats['shayri_total']), "📜", "#fab387"),
        ]

        for i, (title, value, icon, color) in enumerate(stat_data):
            row, col = divmod(i, 4)
            card = StatCard(title, value, icon, color)
            self.stats_grid.addWidget(card, row, col)

        while self.actions_grid.count():
            item = self.actions_grid.takeAt(0)
            if item.widget():
                item.widget().deleteLater()

        actions = [
            ("Add Task", "Create a new task", "➕", "task"),
            ("Add Note", "Write a quick note", "📝", "note"),
            ("Add Goal", "Set a new goal", "🎯", "goal"),
            ("Add Movie", "Track a movie", "🎬", "movie"),
            ("Add Song", "Track a song", "🎵", "song"),
            ("Write Shayri", "Compose shayri", "📜", "shayri"),
            ("Journal Entry", "Today's journal", "📖", "journal"),
            ("Open Widget", "Show desktop widget", "🖥", "widget"),
        ]

        for i, (title, subtitle, icon, action_id) in enumerate(actions):
            row, col = divmod(i, 4)
            card = QuickActionCard(title, subtitle, icon, action_id)
            card.clicked.connect(self._on_action)
            self.actions_grid.addWidget(card, row, col)

    def _on_action(self, action_id: str):
        if action_id == "widget":
            from ui.widget_overlay import WidgetOverlay
            widget = WidgetOverlay.get_instance()
            if widget:
                widget.show()
                widget.raise_()
        else:
            dialog = QuickAddDialog(action_id, parent=self)
            if dialog.exec():
                from core.services import TaskService, NoteService, GoalService, MovieService, SongService, ShayriService, JournalService
                data = dialog.get_data()
                
                services = {
                    'task': TaskService(),
                    'note': NoteService(),
                    'goal': GoalService(),
                    'movie': MovieService(),
                    'song': SongService(),
                    'shayri': ShayriService(),
                    'journal': JournalService(),
                }
                
                if action_id in services:
                    from core.models import Task, Note, Goal, Movie, Song, Shayri, JournalEntry
                    model_map = {
                        'task': Task,
                        'note': Note,
                        'goal': Goal,
                        'movie': Movie,
                        'song': Song,
                        'shayri': Shayri,
                        'journal': JournalEntry,
                    }
                    model = model_map[action_id](**data)
                    services[action_id].create(model)
                    self.refresh()