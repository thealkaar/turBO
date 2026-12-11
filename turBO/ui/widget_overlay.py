from PySide6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QCheckBox, 
                                QFrame, QScrollArea, QSizePolicy, QProgressBar)
from PySide6.QtCore import Qt, Signal, QTimer, QPoint, QRect, QPropertyAnimation, QEasingCurve, QEvent
from PySide6.QtGui import QFont, QMouseEvent, QEnterEvent, QPainter, QColor, QBrush, QPen

from core.services import DashboardService
from core.database import get_database
from ui.components.task_card import TaskCard


class WidgetOverlay(QWidget):
    _instance = None

    @classmethod
    def get_instance(cls):
        return cls._instance

    def __init__(self, parent=None):
        super().__init__(parent)
        WidgetOverlay._instance = self
        
        self.db = get_database()
        self.dashboard_svc = DashboardService()
        self.drag_position = None
        self.is_hovered = False
        self.click_through_enabled = True
        
        self._setup_window_flags()
        self._setup_ui()
        self._load_position()
        self._setup_timers()

    def _setup_window_flags(self):
        self.setWindowFlags(
            Qt.WindowType.FramelessWindowHint |
            Qt.WindowType.Tool |
            Qt.WindowType.X11BypassWindowManagerHint
        )
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self.setAttribute(Qt.WidgetAttribute.WA_ShowWithoutActivating)
        self.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents, True)
        
        self._parent_to_desktop()

    def _parent_to_desktop(self):
        try:
            import ctypes
            user32 = ctypes.windll.user32
            
            progman = user32.FindWindowW("Progman", None)
            if progman:
                result = ctypes.c_ulong()
                user32.SendMessageTimeoutW(
                    progman, 0x052C, 0, 0, 0x0000, 1000, ctypes.byref(result)
                )
                
                def enum_windows(hwnd, lparam):
                    if user32.GetClassNameW(hwnd) == "WorkerW":
                        parent = user32.GetParent(hwnd)
                        if parent == 0 or parent == progman:
                            ctypes.windll.user32.SetParent(int(self.winId()), hwnd)
                            return False
                    return True
                
                EnumWindowsProc = ctypes.WINFUNCTYPE(ctypes.c_bool, ctypes.c_int, ctypes.c_int)
                user32.EnumWindows(EnumWindowsProc(enum_windows), 0)
        except Exception:
            pass

    def _setup_ui(self):
        self.setFixedWidth(380)
        self.setSizePolicy(QSizePolicy.Policy.Fixed, QSizePolicy.Policy.Minimum)

        self.main_container = QFrame()
        self.main_container.setObjectName("widgetContainer")
        self.main_container.setStyleSheet("""
            #widgetContainer {
                background-color: rgba(10, 10, 15, 0.95);
                border-radius: 16px;
                border: 1px solid rgba(30, 30, 46, 0.8);
            }
        """)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.addWidget(self.main_container)

        container_layout = QVBoxLayout(self.main_container)
        container_layout.setContentsMargins(20, 20, 20, 20)
        container_layout.setSpacing(20)

        header = QHBoxLayout()
        title = QLabel("turBO")
        title.setStyleSheet("font-size: 20px; font-weight: 700; color: #00d4aa; letter-spacing: -0.5px;")
        header.addWidget(title)

        header.addStretch()

        self.pin_btn = QPushButton("📌")
        self.pin_btn.setFixedSize(32, 32)
        self.pin_btn.setCheckable(True)
        self.pin_btn.setToolTip("Pin/Unpin widget (disable click-through)")
        self.pin_btn.setStyleSheet("""
            QPushButton { background: transparent; border: none; color: #8888a0; border-radius: 8px; font-size: 16px; }
            QPushButton:hover { background-color: rgba(255, 255, 255, 0.08); color: #ffffff; }
            QPushButton:checked { background-color: #00d4aa; color: #0a0a0f; }
        """)
        self.pin_btn.toggled.connect(self._on_pin_toggled)
        header.addWidget(self.pin_btn)

        close_btn = QPushButton("✕")
        close_btn.setFixedSize(32, 32)
        close_btn.setStyleSheet("""
            QPushButton { background: transparent; border: none; color: #8888a0; border-radius: 8px; font-size: 16px; font-weight: 500; }
            QPushButton:hover { background-color: rgba(255, 71, 87, 0.15); color: #ff4757; }
        """)
        close_btn.clicked.connect(self.hide)
        header.addWidget(close_btn)

        container_layout.addLayout(header)

        self.tasks_section = QWidget()
        tasks_layout = QVBoxLayout(self.tasks_section)
        tasks_layout.setContentsMargins(0, 0, 0, 0)
        tasks_layout.setSpacing(10)

        tasks_header = QHBoxLayout()
        tasks_label = QLabel("Tasks")
        tasks_label.setStyleSheet("font-size: 14px; font-weight: 600; color: #e0e0e0;")
        tasks_header.addWidget(tasks_label)
        tasks_header.addStretch()
        tasks_layout.addLayout(tasks_header)

        self.tasks_container = QWidget()
        self.tasks_layout = QVBoxLayout(self.tasks_container)
        self.tasks_layout.setContentsMargins(0, 0, 0, 0)
        self.tasks_layout.setSpacing(8)
        tasks_layout.addWidget(self.tasks_container)

        container_layout.addWidget(self.tasks_section)

        self.goal_section = QWidget()
        goal_layout = QVBoxLayout(self.goal_section)
        goal_layout.setContentsMargins(0, 0, 0, 0)
        goal_layout.setSpacing(10)

        goal_header = QHBoxLayout()
        goal_label = QLabel("Goal Progress")
        goal_label.setStyleSheet("font-size: 14px; font-weight: 600; color: #e0e0e0;")
        goal_header.addWidget(goal_label)
        goal_header.addStretch()
        goal_layout.addLayout(goal_header)

        self.goal_progress_bar = QProgressBar()
        self.goal_progress_bar.setRange(0, 100)
        self.goal_progress_bar.setTextVisible(True)
        self.goal_progress_bar.setFormat("%p%")
        self.goal_progress_bar.setStyleSheet("""
            QProgressBar {
                background-color: #1e1e2e;
                border-radius: 8px;
                height: 12px;
                text-align: center;
                color: #e0e0e0;
                font-size: 11px;
                font-weight: 600;
                border: none;
            }
            QProgressBar::chunk {
                background-color: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #00d4aa, stop:1 #00b8d4);
                border-radius: 8px;
            }
        """)
        goal_layout.addWidget(self.goal_progress_bar)

        self.goal_title = QLabel("No active goals")
        self.goal_title.setStyleSheet("font-size: 12px; color: #8888a0;")
        self.goal_title.setWordWrap(True)
        goal_layout.addWidget(self.goal_title)

        container_layout.addWidget(self.goal_section)

        self.quote_section = QWidget()
        quote_layout = QVBoxLayout(self.quote_section)
        quote_layout.setContentsMargins(0, 0, 0, 0)
        quote_layout.setSpacing(10)

        quote_header = QHBoxLayout()
        quote_label = QLabel("Daily Inspiration")
        quote_label.setStyleSheet("font-size: 14px; font-weight: 600; color: #e0e0e0;")
        quote_header.addWidget(quote_label)
        quote_header.addStretch()
        quote_layout.addLayout(quote_header)

        self.quote_text = QLabel()
        self.quote_text.setStyleSheet("font-size: 13px; color: #e0e0e0; font-style: italic; line-height: 1.6;")
        self.quote_text.setWordWrap(True)
        self.quote_text.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
        quote_layout.addWidget(self.quote_text)

        self.quote_author = QLabel()
        self.quote_author.setStyleSheet("font-size: 11px; color: #6b7288;")
        quote_layout.addWidget(self.quote_author)

        container_layout.addWidget(self.quote_section)

        footer = QHBoxLayout()
        footer.setSpacing(12)
        
        quick_add = QPushButton("+ Add Task")
        quick_add.setObjectName("primaryButton")
        quick_add.setMinimumHeight(40)
        quick_add.setStyleSheet("""
            QPushButton#primaryButton { 
                background-color: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #00d4aa, stop:1 #00b8d4); 
                color: #0a0a0f; 
                border: none; 
                border-radius: 10px; 
                padding: 10px 20px; 
                font-weight: 600; 
                font-size: 13px;
            }
            QPushButton#primaryButton:hover { 
                background-color: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #2ee8c0, stop:1 #2ecce8); 
            }
        """)
        quick_add.clicked.connect(self._quick_add_task)
        footer.addWidget(quick_add, 1)

        open_app = QPushButton("Open App")
        open_app.setMinimumHeight(40)
        open_app.setStyleSheet("""
            QPushButton { 
                background-color: rgba(255, 255, 255, 0.06); 
                color: #e0e0e0; 
                border: 1px solid rgba(255, 255, 255, 0.12); 
                border-radius: 10px; 
                padding: 10px 20px; 
                font-weight: 500;
                font-size: 13px;
            }
            QPushButton:hover { 
                background-color: rgba(255, 255, 255, 0.12); 
                border-color: rgba(255, 255, 255, 0.2);
            }
        """)
        open_app.clicked.connect(self._open_main_app)
        footer.addWidget(open_app, 1)

        container_layout.addLayout(footer)

    def _setup_timers(self):
        self.refresh_timer = QTimer()
        self.refresh_timer.timeout.connect(self.refresh_content)
        self.refresh_timer.start(30000)

    def _on_pin_toggled(self, checked: bool):
        self.click_through_enabled = not checked
        self.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents, self.click_through_enabled and not self.is_hovered)

    def enterEvent(self, event: QEnterEvent):
        self.is_hovered = True
        if self.click_through_enabled:
            self.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents, False)

    def leaveEvent(self, event: QEvent):
        self.is_hovered = False
        if self.click_through_enabled:
            self.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents, True)

    def mousePressEvent(self, event: QMouseEvent):
        if event.button() == Qt.MouseButton.LeftButton:
            self.drag_position = event.globalPosition().toPoint() - self.frameGeometry().topLeft()

    def mouseMoveEvent(self, event: QMouseEvent):
        if event.buttons() == Qt.MouseButton.LeftButton and self.drag_position:
            self.move(event.globalPosition().toPoint() - self.drag_position)
            self._save_position()

    def mouseReleaseEvent(self, event: QMouseEvent):
        self.drag_position = None
        self._save_position()

    def _save_position(self):
        self.db.set_setting("widget.x", self.x())
        self.db.set_setting("widget.y", self.y())

    def _load_position(self):
        x = self.db.get_setting("widget.x", 50)
        y = self.db.get_setting("widget.y", 50)
        width = self.db.get_setting("widget.width", 360)
        self.setFixedWidth(width)
        self.move(x, y)

        visible = self.db.get_setting("widget.visible", True)
        if visible:
            self.show()

    def refresh_content(self):
        data = self.dashboard_svc.get_widget_data()

        while self.tasks_layout.count():
            item = self.tasks_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()

        for task in data.get('tasks', []):
            card = TaskCard(task)
            card.setFixedWidth(320)
            self.tasks_layout.addWidget(card)

        if not data.get('tasks'):
            empty = QLabel("No tasks for today ✨")
            empty.setStyleSheet("color: #6c7086; font-size: 12px; padding: 8px;")
            empty.setAlignment(Qt.AlignmentFlag.AlignCenter)
            self.tasks_layout.addWidget(empty)

        goal = data.get('goal')
        if goal:
            self.goal_progress_bar.setValue(int(goal.progress))
            self.goal_title.setText(goal.title)
        else:
            self.goal_progress_bar.setValue(0)
            self.goal_title.setText("No active goals")

        shayri = data.get('shayri')
        note = data.get('note')
        if shayri:
            self.quote_text.setText(f'"{shayri.content}"')
            meta = []
            if shayri.language:
                meta.append(shayri.language)
            if shayri.mood:
                meta.append(shayri.mood)
            self.quote_author.setText(" — " + ", ".join(meta) if meta else "")
        elif note:
            self.quote_text.setText(f'"{note.content[:200]}..."' if len(note.content) > 200 else f'"{note.content}"')
            self.quote_author.setText(f" — {note.title}")
        else:
            self.quote_text.setText('"Stay focused and keep moving forward."')
            self.quote_author.setText(" — turBO")

    def _quick_add_task(self):
        from ui.components.quick_add import QuickAddDialog
        dialog = QuickAddDialog("task", parent=self)
        if dialog.exec():
            data = dialog.get_data()
            from core.services import TaskService
            from core.models import Task
            task = Task(**data)
            TaskService().create(task)
            self.refresh_content()

    def _open_main_app(self):
        from PySide6.QtWidgets import QApplication
        for widget in QApplication.topLevelWidgets():
            if widget.objectName() == "MainWindow":
                widget.show()
                widget.raise_()
                widget.activateWindow()
                break

    def showEvent(self, event):
        super().showEvent(event)
        self.refresh_content()
        self.db.set_setting("widget.visible", True)

    def hideEvent(self, event):
        super().hideEvent(event)
        self.db.set_setting("widget.visible", False)

    def closeEvent(self, event):
        WidgetOverlay._instance = None
        super().closeEvent(event)