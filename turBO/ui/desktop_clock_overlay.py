from PySide6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel, QFrame, 
                                 QApplication, QPushButton)
from PySide6.QtCore import Qt, QTimer, QPoint, QPropertyAnimation, QEasingCurve, QRect, Signal
from PySide6.QtGui import QFont, QPainter, QColor, QPen, QMouseEvent, QEnterEvent, QPaintEvent, QFontDatabase

from core.wallpaper import ClockWidget, TextOverlay
from core.database import get_database
import math


class DesktopClockOverlay(QWidget):
    _instance = None

    @classmethod
    def get_instance(cls):
        return cls._instance

    def __init__(self, parent=None):
        super().__init__(parent)
        DesktopClockOverlay._instance = self
        
        self.db = get_database()
        self.clocks = []
        self.text_overlays = []
        self.drag_position = None
        self.is_hovered = False
        self.click_through_enabled = True
        self.pinned = False
        
        self._setup_window_flags()
        self._setup_ui()
        self._load_settings()
        self._setup_timers()

    def _setup_window_flags(self):
        self.setWindowFlags(
            Qt.WindowType.FramelessWindowHint |
            Qt.WindowType.Tool |
            Qt.WindowType.WindowStaysOnTopHint |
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
        self.main_container = QFrame()
        self.main_container.setObjectName("clockOverlayContainer")
        self.main_container.setStyleSheet("""
            #clockOverlayContainer {
                background-color: rgba(10, 10, 15, 0.85);
                border-radius: 16px;
                border: 1px solid rgba(0, 212, 170, 0.3);
            }
        """)
        
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.addWidget(self.main_container)

        self.container_layout = QVBoxLayout(self.main_container)
        self.container_layout.setContentsMargins(20, 20, 20, 20)
        self.container_layout.setSpacing(16)

        header = QHBoxLayout()
        title = QLabel("🕐 Desktop Clocks")
        title.setStyleSheet("font-size: 16px; font-weight: 700; color: #00d4aa;")
        header.addWidget(title)

        header.addStretch()

        self.pin_btn = QPushButton("📌")
        self.pin_btn.setFixedSize(32, 32)
        self.pin_btn.setCheckable(True)
        self.pin_btn.setToolTip("Pin/Unpin (disable click-through)")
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

        self.container_layout.addLayout(header)

        self.content_widget = QWidget()
        self.content_layout = QVBoxLayout(self.content_widget)
        self.content_layout.setContentsMargins(0, 0, 0, 0)
        self.content_layout.setSpacing(12)
        
        self.container_layout.addWidget(self.content_widget)

    def _setup_timers(self):
        self.update_timer = QTimer()
        self.update_timer.timeout.connect(self._update_clocks)
        self.update_timer.start(1000)

        self.animation_timer = QTimer()
        self.animation_timer.timeout.connect(self._animate)
        self.animation_timer.start(50)
        self._animation_frame = 0

    def _load_settings(self):
        x = self.db.get_setting("clock_overlay.x", 50)
        y = self.db.get_setting("clock_overlay.y", 50)
        width = self.db.get_setting("clock_overlay.width", 360)
        self.move(x, y)
        self.setMinimumWidth(width)

        visible = self.db.get_setting("clock_overlay.visible", False)
        if visible:
            self.show()

        clocks_data = self.db.get_setting("clock_overlay.clocks", [])
        for cdata in clocks_data:
            clock = ClockWidget.from_dict(cdata)
            self.add_clock(clock)

        texts_data = self.db.get_setting("clock_overlay.texts", [])
        for tdata in texts_data:
            text = TextOverlay.from_dict(tdata)
            self.add_text_overlay(text)

    def _save_settings(self):
        self.db.set_setting("clock_overlay.x", self.x())
        self.db.set_setting("clock_overlay.y", self.y())
        self.db.set_setting("clock_overlay.width", self.width())
        self.db.set_setting("clock_overlay.visible", self.isVisible())
        self.db.set_setting("clock_overlay.clocks", [c.to_dict() for c in self.clocks])
        self.db.set_setting("clock_overlay.texts", [t.to_dict() for t in self.text_overlays])

    def _on_pin_toggled(self, checked: bool):
        self.pinned = checked
        self.click_through_enabled = not checked
        self.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents, self.click_through_enabled and not self.is_hovered)
        self._save_settings()

    def enterEvent(self, event: QEnterEvent):
        self.is_hovered = True
        if self.click_through_enabled:
            self.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents, False)

    def leaveEvent(self, event):
        self.is_hovered = False
        if self.click_through_enabled:
            self.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents, True)

    def mousePressEvent(self, event: QMouseEvent):
        if event.button() == Qt.MouseButton.LeftButton:
            self.drag_position = event.globalPosition().toPoint() - self.frameGeometry().topLeft()

    def mouseMoveEvent(self, event: QMouseEvent):
        if event.buttons() == Qt.MouseButton.LeftButton and self.drag_position:
            self.move(event.globalPosition().toPoint() - self.drag_position)
            self._save_settings()

    def mouseReleaseEvent(self, event: QMouseEvent):
        self.drag_position = None
        self._save_settings()

    def add_clock(self, clock: ClockWidget):
        self.clocks.append(clock)
        self._rebuild_ui()
        self._save_settings()

    def add_text_overlay(self, text: TextOverlay):
        self.text_overlays.append(text)
        self._rebuild_ui()
        self._save_settings()

    def remove_clock(self, index: int):
        if 0 <= index < len(self.clocks):
            self.clocks.pop(index)
            self._rebuild_ui()
            self._save_settings()

    def remove_text_overlay(self, index: int):
        if 0 <= index < len(self.text_overlays):
            self.text_overlays.pop(index)
            self._rebuild_ui()
            self._save_settings()

    def _rebuild_ui(self):
        while self.content_layout.count():
            item = self.content_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()

        for i, clock in enumerate(self.clocks):
            widget = ClockDisplayWidget(clock, self)
            widget.remove_requested.connect(lambda idx=i: self.remove_clock(idx))
            self.content_layout.addWidget(widget)

        for i, text in enumerate(self.text_overlays):
            widget = TextDisplayWidget(text, self)
            widget.remove_requested.connect(lambda idx=i: self.remove_text_overlay(idx))
            self.content_layout.addWidget(widget)

    def _update_clocks(self):
        for i in range(self.content_layout.count()):
            widget = self.content_layout.itemAt(i).widget()
            if hasattr(widget, 'update_time'):
                widget.update_time()

    def _animate(self):
        self._animation_frame += 1
        for i in range(self.content_layout.count()):
            widget = self.content_layout.itemAt(i).widget()
            if hasattr(widget, 'animate'):
                widget.animate(self._animation_frame)

    def showEvent(self, event):
        super().showEvent(event)
        self._save_settings()

    def hideEvent(self, event):
        super().hideEvent(event)
        self._save_settings()

    def closeEvent(self, event):
        DesktopClockOverlay._instance = None
        super().closeEvent(event)


class ClockDisplayWidget(QFrame):
    remove_requested = Signal()

    def __init__(self, clock: ClockWidget, parent=None):
        super().__init__(parent)
        self.clock = clock
        self.setMouseTracking(True)
        self.setCursor(Qt.CursorShape.OpenHandCursor)
        self._setup_style()
        self._setup_ui()
        self._second_hand_angle = 0
        self._flip_animation = 0

    def _setup_style(self):
        self.setStyleSheet("""
            ClockDisplayWidget {
                background-color: rgba(18, 18, 26, 0.9);
                border-radius: 12px;
                border: 1px solid rgba(0, 212, 170, 0.2);
            }
            ClockDisplayWidget:hover {
                border-color: #00d4aa;
                background-color: rgba(22, 22, 32, 0.95);
            }
        """)

    def _setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(16, 12, 16, 12)
        layout.setSpacing(8)

        header = QHBoxLayout()
        
        style_names = {
            "digital_modern": "Modern Digital",
            "digital_minimal": "Minimal Digital",
            "digital_7segment": "7-Segment",
            "analog_classic": "Classic Analog",
            "analog_minimal": "Minimal Analog",
            "analog_neon": "Neon Analog",
            "flip_clock": "Flip Clock",
            "world_clocks": "World Clocks",
        }
        style_label = QLabel(style_names.get(self.clock.style, self.clock.style))
        style_label.setStyleSheet("font-size: 11px; font-weight: 600; color: #00d4aa; text-transform: uppercase; letter-spacing: 0.5px;")
        header.addWidget(style_label)
        header.addStretch()

        remove_btn = QPushButton("✕")
        remove_btn.setFixedSize(24, 24)
        remove_btn.setStyleSheet("""
            QPushButton { background: transparent; border: none; color: #666680; border-radius: 4px; font-size: 12px; }
            QPushButton:hover { background-color: rgba(255, 71, 87, 0.15); color: #ff4757; }
        """)
        remove_btn.clicked.connect(self.remove_requested.emit)
        header.addWidget(remove_btn)

        layout.addLayout(header)

        self.display_area = QFrame()
        self.display_area.setMinimumHeight(80)
        self.display_area.setStyleSheet("background: transparent;")
        layout.addWidget(self.display_area)

    def update_time(self):
        self.display_area.update()

    def animate(self, frame):
        if self.clock.style in ["analog_classic", "analog_minimal", "analog_neon"] and self.clock.show_seconds:
            self._second_hand_angle = (frame * 6) % 360
            self.display_area.update()
        elif self.clock.style == "flip_clock":
            self._flip_animation = (frame * 0.1) % 1.0
            self.display_area.update()

    def paintEvent(self, event: QPaintEvent):
        painter = QPainter(self.display_area)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        
        rect = self.display_area.rect()
        
        from datetime import datetime
        import pytz
        
        if self.clock.timezone == "local":
            now = datetime.now()
        else:
            tz = pytz.timezone(self.clock.timezone)
            now = datetime.now(tz)

        if self.clock.style.startswith("digital"):
            self._paint_digital(painter, rect, now)
        elif self.clock.style.startswith("analog"):
            self._paint_analog(painter, rect, now)
        elif self.clock.style == "flip_clock":
            self._paint_flip(painter, rect, now)
        elif self.clock.style == "world_clocks":
            self._paint_world(painter, rect, now)

    def _paint_digital(self, painter: QPainter, rect, now):
        try:
            font = QFont(self.clock.font_family, max(24, rect.height() // 2))
        except Exception:
            font = QFont("Segoe UI", max(24, rect.height() // 2))
        painter.setFont(font)
        painter.setPen(QColor(*self.clock.color))

        if self.clock.style == "digital_7segment":
            time_str = now.strftime("%H:%M:%S" if self.clock.show_seconds else "%H:%M")
        else:
            time_str = now.strftime("%H:%M:%S" if self.clock.show_seconds else "%H:%M")

        painter.drawText(rect, Qt.AlignmentFlag.AlignCenter, time_str)

        if self.clock.show_date:
            date_font = QFont(self.clock.font_family, max(10, rect.height() // 6))
            painter.setFont(date_font)
            painter.setPen(QColor(*self.clock.color[:3], 180))
            date_str = now.strftime("%A, %B %d, %Y")
            date_rect = rect.adjusted(0, rect.height() // 2, 0, -4)
            painter.drawText(date_rect, Qt.AlignmentFlag.AlignBottom | Qt.AlignmentFlag.AlignHCenter, date_str)

    def _paint_analog(self, painter: QPainter, rect, now):
        cx, cy = rect.center().x(), rect.center().y()
        radius = min(rect.width(), rect.height()) // 2 - 10

        if self.clock.style == "analog_neon":
            for r in range(radius + 15, radius - 5, -1):
                alpha = int(100 * (r - radius + 5) / 20)
                painter.setPen(QPen(QColor(*self.clock.color[:3], alpha), 2))
                painter.drawEllipse(cx - r, cy - r, r * 2, r * 2)

        painter.setPen(QPen(QColor(*self.clock.color), 3))
        painter.drawEllipse(cx - radius, cy - radius, radius * 2, radius * 2)

        for i in range(12):
            angle = math.radians(i * 30 - 90)
            inner = radius - 12
            outer = radius - 4
            x1 = cx + inner * math.cos(angle)
            y1 = cy + inner * math.sin(angle)
            x2 = cx + outer * math.cos(angle)
            y2 = cy + outer * math.sin(angle)
            painter.setPen(QPen(QColor(*self.clock.color), 2))
            painter.drawLine(int(x1), int(y1), int(x2), int(y2))

        hour_angle = math.radians((now.hour % 12) * 30 + now.minute * 0.5 - 90)
        minute_angle = math.radians(now.minute * 6 - 90)
        second_angle = math.radians((now.second + self._second_hand_angle / 6) * 6 - 90) if self.clock.show_seconds else minute_angle

        hour_len = radius * 0.5
        minute_len = radius * 0.75
        second_len = radius * 0.85

        painter.setPen(QPen(QColor(*self.clock.color), 5, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap))
        painter.drawLine(cx, cy, int(cx + hour_len * math.cos(hour_angle)), int(cy + hour_len * math.sin(hour_angle)))

        painter.setPen(QPen(QColor(*self.clock.color), 3, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap))
        painter.drawLine(cx, cy, int(cx + minute_len * math.cos(minute_angle)), int(cy + minute_len * math.sin(minute_angle)))

        if self.clock.show_seconds:
            painter.setPen(QPen(QColor(255, 100, 100, 255), 2, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap))
            painter.drawLine(cx, cy, int(cx + second_len * math.cos(second_angle)), int(cy + second_len * math.sin(second_angle)))

        painter.setBrush(QColor(*self.clock.color))
        painter.setPen(Qt.PenStyle.NoPen)
        painter.drawEllipse(cx - 6, cy - 6, 12, 12)

        if self.clock.show_date:
            try:
                font = QFont(self.clock.font_family, max(10, radius // 6))
            except Exception:
                font = QFont("Segoe UI", max(10, radius // 6))
            painter.setFont(font)
            painter.setPen(QColor(*self.clock.color))
            date_str = now.strftime("%A, %B %d")
            painter.drawText(rect.adjusted(0, radius + 15, 0, -5), Qt.AlignmentFlag.AlignTop | Qt.AlignmentFlag.AlignHCenter, date_str)

    def _paint_flip(self, painter: QPainter, rect, now):
        try:
            font = QFont(self.clock.font_family, max(28, rect.height() // 2))
        except Exception:
            font = QFont("Segoe UI", max(28, rect.height() // 2))
        
        time_str = now.strftime("%H:%M")
        
        card_width = max(40, rect.width() // 6)
        card_height = max(60, rect.height() - 10)
        gap = 6
        total_width = len(time_str) * card_width + (len(time_str) - 1) * gap
        start_x = (rect.width() - total_width) // 2
        start_y = (rect.height() - card_height) // 2

        painter.setFont(font)
        for i, char in enumerate(time_str):
            card_x = start_x + i * (card_width + gap)
            card_rect = QRect(card_x, start_y, card_width, card_height)
            
            painter.setPen(QPen(QColor(*self.clock.color), 2))
            painter.setBrush(QColor(20, 20, 30, 230))
            painter.drawRoundedRect(card_rect, 8, 8)
            
            painter.setPen(QColor(*self.clock.color))
            bbox = painter.fontMetrics().boundingRect(char)
            text_x = card_x + (card_width - bbox.width()) // 2
            text_y = start_y + (card_height + bbox.height()) // 2 - 2
            painter.drawText(text_x, text_y, char)

    def _paint_world(self, painter: QPainter, rect, now):
        import pytz
        timezones = ["UTC", "US/Eastern", "US/Pacific", "Europe/London", "Asia/Tokyo", "Australia/Sydney"]
        labels = ["UTC", "New York", "Los Angeles", "London", "Tokyo", "Sydney"]
        
        try:
            font = QFont(self.clock.font_family, max(14, rect.height() // 10))
        except Exception:
            font = QFont("Segoe UI", max(14, rect.height() // 10))
        painter.setFont(font)
        painter.setPen(QColor(*self.clock.color))

        line_height = rect.height() // len(timezones)
        for i, (tz_name, label) in enumerate(zip(timezones, labels)):
            tz = pytz.timezone(tz_name)
            local_time = now.astimezone(tz)
            time_str = local_time.strftime("%H:%M:%S" if self.clock.show_seconds else "%H:%M")
            y = i * line_height + line_height // 2 + 4
            painter.drawText(rect.adjusted(10, y, -10, 0), Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter, f"{label}: {time_str}")


class TextDisplayWidget(QFrame):
    remove_requested = Signal()

    def __init__(self, text_overlay: TextOverlay, parent=None):
        super().__init__(parent)
        self.text_overlay = text_overlay
        self.setMouseTracking(True)
        self.setCursor(Qt.CursorShape.OpenHandCursor)
        self._setup_style()
        self._setup_ui()

    def _setup_style(self):
        self.setStyleSheet("""
            TextDisplayWidget {
                background-color: rgba(18, 18, 26, 0.9);
                border-radius: 12px;
                border: 1px solid rgba(255, 184, 144, 0.2);
            }
            TextDisplayWidget:hover {
                border-color: #ffb890;
                background-color: rgba(22, 22, 32, 0.95);
            }
        """)

    def _setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(16, 12, 16, 12)
        layout.setSpacing(8)

        header = QHBoxLayout()
        type_label = QLabel("Text Overlay")
        type_label.setStyleSheet("font-size: 11px; font-weight: 600; color: #ffb890; text-transform: uppercase; letter-spacing: 0.5px;")
        header.addWidget(type_label)
        header.addStretch()

        remove_btn = QPushButton("✕")
        remove_btn.setFixedSize(24, 24)
        remove_btn.setStyleSheet("""
            QPushButton { background: transparent; border: none; color: #666680; border-radius: 4px; font-size: 12px; }
            QPushButton:hover { background-color: rgba(255, 71, 87, 0.15); color: #ff4757; }
        """)
        remove_btn.clicked.connect(self.remove_requested.emit)
        header.addWidget(remove_btn)

        layout.addLayout(header)

        self.display_area = QFrame()
        self.display_area.setMinimumHeight(50)
        self.display_area.setStyleSheet("background: transparent;")
        layout.addWidget(self.display_area)

    def paintEvent(self, event: QPaintEvent):
        painter = QPainter(self.display_area)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        
        rect = self.display_area.rect().adjusted(8, 8, -8, -8)
        
        try:
            font = QFont(self.text_overlay.font_family, max(16, self.text_overlay.font_size))
            if self.text_overlay.font_weight == "bold":
                font.setBold(True)
        except Exception:
            font = QFont("Segoe UI", max(16, self.text_overlay.font_size))
            if self.text_overlay.font_weight == "bold":
                font.setBold(True)
        
        painter.setFont(font)

        if self.text_overlay.shadow:
            shadow_color = QColor(*self.text_overlay.shadow_color)
            painter.setPen(shadow_color)
            shadow_rect = rect.translated(*self.text_overlay.shadow_offset)
            painter.drawText(shadow_rect, Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter, self.text_overlay.text)

        if self.text_overlay.outline:
            outline_color = QColor(*self.text_overlay.outline_color)
            painter.setPen(QPen(outline_color, self.text_overlay.outline_width))
            painter.drawText(rect, Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter, self.text_overlay.text)

        painter.setPen(QColor(*self.text_overlay.color))
        painter.drawText(rect, Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter, self.text_overlay.text)