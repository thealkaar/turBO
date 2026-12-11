from PySide6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QComboBox, 
                                 QSpinBox, QColorDialog, QFileDialog, QListWidget, QListWidgetItem,
                                 QGroupBox, QFormLayout, QScrollArea, QFrame, QSplitter, QSizePolicy,
                                 QMessageBox, QLineEdit, QCheckBox, QFontComboBox, QSlider)
from PySide6.QtCore import Qt, Signal, QRect, QPoint, QTimer, QPropertyAnimation, QEasingCurve, QMimeData
from PySide6.QtGui import QPixmap, QPainter, QColor, QPen, QFont, QMouseEvent, QDragEnterEvent, QDropEvent, QCursor, QDrag

from core.wallpaper import WallpaperService, ClockWidget, TextOverlay
from core.database import get_database
from ui.desktop_clock_overlay import DesktopClockOverlay
from pathlib import Path
import json


class DraggableItem(QFrame):
    selected = Signal(object)
    
    def __init__(self, item_type: str, data: dict, parent=None):
        super().__init__(parent)
        self.item_type = item_type
        self.data = data
        self.drag_start = None
        self.setMouseTracking(True)
        self.setCursor(Qt.CursorShape.OpenHandCursor)
        self._setup_style()
        
    def _setup_style(self):
        self.setStyleSheet("""
            DraggableItem {
                border: 2px solid transparent;
                border-radius: 8px;
                background: rgba(255, 255, 255, 0.05);
            }
            DraggableItem:hover {
                border-color: #89b4fa;
                background: rgba(137, 180, 250, 0.1);
            }
            DraggableItem[selected="true"] {
                border-color: #a6e3a1;
                background: rgba(166, 227, 161, 0.15);
            }
        """)
    
    def mousePressEvent(self, event: QMouseEvent):
        if event.button() == Qt.MouseButton.LeftButton:
            self.drag_start = event.position().toPoint()
            self.selected.emit(self)
    
    def mouseMoveEvent(self, event: QMouseEvent):
        if event.buttons() == Qt.MouseButton.LeftButton and self.drag_start:
            delta = event.position().toPoint() - self.drag_start
            self.move(self.pos() + delta)
            self.data['position'] = [self.x(), self.y()]
    
    def mouseReleaseEvent(self, event: QMouseEvent):
        self.drag_start = None
    
    def set_selected(self, selected: bool):
        self.setProperty("selected", selected)
        self.style().unpolish(self)
        self.style().polish(self)


class ClockItem(DraggableItem):
    def __init__(self, clock: ClockWidget, canvas_size: tuple, parent=None):
        super().__init__("clock", clock.to_dict(), parent)
        self.clock = clock
        self.canvas_size = canvas_size
        self.setFixedSize(300, 150)
        self.move(*clock.position)
        self.update_display()
    
    def update_display(self):
        self._sync_from_data()
        self.update()
    
    def _sync_from_data(self):
        self.clock = ClockWidget.from_dict(self.data)
    
    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        
        rect = self.rect().adjusted(4, 4, -4, -4)
        painter.fillRect(rect, QColor(30, 30, 40, 200))
        painter.setPen(QPen(QColor(*self.clock.color[:3], 200), 2))
        painter.drawRoundedRect(rect, 8, 8)
        
        from datetime import datetime
        import pytz
        
        if self.clock.timezone == "local":
            now = datetime.now()
        else:
            tz = pytz.timezone(self.clock.timezone)
            now = datetime.now(tz)
        
        font = QFont(self.clock.font_family, self.clock.font_size // 2)
        painter.setFont(font)
        painter.setPen(QColor(*self.clock.color))
        
        if self.clock.style == "digital_7segment":
            time_str = now.strftime("%H:%M:%S" if self.clock.show_seconds else "%H:%M")
        elif self.clock.style == "flip_clock":
            time_str = now.strftime("%H:%M")
        else:
            time_str = now.strftime("%H:%M:%S" if self.clock.show_seconds else "%H:%M")
        
        painter.drawText(rect, Qt.AlignmentFlag.AlignCenter, time_str)
        
        if self.clock.show_date:
            date_font = QFont(self.clock.font_family, self.clock.font_size // 6)
            painter.setFont(date_font)
            date_str = now.strftime("%A, %B %d")
            date_rect = rect.adjusted(0, rect.height() // 2, 0, -10)
            painter.drawText(date_rect, Qt.AlignmentFlag.AlignBottom | Qt.AlignmentFlag.AlignHCenter, date_str)


class TextItem(DraggableItem):
    def __init__(self, text_overlay: TextOverlay, canvas_size: tuple, parent=None):
        super().__init__("text", text_overlay.to_dict(), parent)
        self.text_overlay = text_overlay
        self.canvas_size = canvas_size
        self.move(*text_overlay.position)
        self.update_display()
    
    def update_display(self):
        self._sync_from_data()
        self.update()
        fm = self.fontMetrics()
        w = fm.horizontalAdvance(self.text_overlay.text) + 20
        h = fm.height() + 20
        self.setFixedSize(max(w, 150), max(h, 60))
    
    def _sync_from_data(self):
        self.text_overlay = TextOverlay.from_dict(self.data)
    
    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        
        rect = self.rect().adjusted(4, 4, -4, -4)
        
        if self.text_overlay.shadow:
            shadow_color = QColor(*self.text_overlay.shadow_color)
            painter.setPen(shadow_color)
            font = QFont(self.text_overlay.font_family, self.text_overlay.font_size)
            if self.text_overlay.font_weight == "bold":
                font.setBold(True)
            painter.setFont(font)
            shadow_rect = rect.translated(*self.text_overlay.shadow_offset)
            painter.drawText(shadow_rect, Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter, self.text_overlay.text)
        
        if self.text_overlay.outline:
            outline_color = QColor(*self.text_overlay.outline_color)
            painter.setPen(QPen(outline_color, self.text_overlay.outline_width))
            font = QFont(self.text_overlay.font_family, self.text_overlay.font_size)
            if self.text_overlay.font_weight == "bold":
                font.setBold(True)
            painter.setFont(font)
            painter.drawText(rect, Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter, self.text_overlay.text)
        
        font = QFont(self.text_overlay.font_family, self.text_overlay.font_size)
        if self.text_overlay.font_weight == "bold":
            font.setBold(True)
        painter.setFont(font)
        painter.setPen(QColor(*self.text_overlay.color))
        painter.drawText(rect, Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter, self.text_overlay.text)


class CanvasWidget(QFrame):
    item_selected = Signal(object)
    item_added = Signal(object, str)
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setMinimumSize(800, 500)
        self.setAcceptDrops(True)
        self.setStyleSheet("""
            CanvasWidget {
                background-color: #181825;
                border: 2px dashed #313244;
                border-radius: 12px;
            }
            CanvasWidget[dragActive="true"] {
                border-color: #89b4fa;
                background-color: #1e1e2e;
            }
        """)
        self.background_pixmap = None
        self.items = []
        self.selected_item = None
        self.aspect_ratio = 16/9
    
    def set_background(self, pixmap: QPixmap):
        self.background_pixmap = pixmap
        self.update()
    
    def mousePressEvent(self, event: QMouseEvent):
        if event.button() == Qt.MouseButton.LeftButton and not self.background_pixmap:
            parent = self.parent()
            while parent and not hasattr(parent, '_browse_wallpaper'):
                parent = parent.parent()
            if parent and hasattr(parent, '_browse_wallpaper'):
                parent._browse_wallpaper()
        super().mousePressEvent(event)
    
    def dragEnterEvent(self, event: QDragEnterEvent):
        if event.mimeData().hasText():
            event.acceptProposedAction()
            self.setProperty("dragActive", True)
            self.style().unpolish(self)
            self.style().polish(self)
    
    def dragLeaveEvent(self, event):
        self.setProperty("dragActive", False)
        self.style().unpolish(self)
        self.style().polish(self)
    
    def dropEvent(self, event: QDropEvent):
        self.setProperty("dragActive", False)
        self.style().unpolish(self)
        self.style().polish(self)
        
        mime_text = event.mimeData().text()
        try:
            data = json.loads(mime_text)
            item_type = data.pop('type', None)
            pos = event.position().toPoint()
            data['position'] = [pos.x(), pos.y()]
            
            if item_type == 'clock':
                clock = ClockWidget.from_dict(data)
                item = ClockItem(clock, (self.width(), self.height()), self)
                self.items.append(item)
                item.selected.connect(self._on_item_selected)
                item.show()
                self.item_added.emit(clock, 'clock')
            elif item_type == 'text':
                text_overlay = TextOverlay.from_dict(data)
                item = TextItem(text_overlay, (self.width(), self.height()), self)
                self.items.append(item)
                item.selected.connect(self._on_item_selected)
                item.show()
                self.item_added.emit(text_overlay, 'text')
        except Exception as e:
            print(f"Drop error: {e}")
        
        event.acceptProposedAction()
    
    def _on_item_selected(self, item: DraggableItem):
        if self.selected_item:
            self.selected_item.set_selected(False)
        self.selected_item = item
        item.set_selected(True)
        self.item_selected.emit(item)
    
    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        
        if self.background_pixmap:
            scaled = self.background_pixmap.scaled(
                self.size(), Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation
            )
            x = (self.width() - scaled.width()) // 2
            y = (self.height() - scaled.height()) // 2
            painter.drawPixmap(x, y, scaled)
        else:
            painter.fillRect(self.rect(), QColor(24, 24, 37))
            painter.setPen(QPen(QColor(49, 50, 68), 2, Qt.PenStyle.DashLine))
            painter.drawRoundedRect(self.rect().adjusted(10, 10, -10, -10), 12, 12)
            painter.setPen(QColor(166, 173, 200))
            painter.setFont(QFont("Segoe UI", 16))
            painter.drawText(self.rect(), Qt.AlignmentFlag.AlignCenter, "Drop wallpaper or click to browse")


class PropertyPanel(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.current_item = None
        self.current_type = None
        self._setup_ui()
    
    def _setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(16, 16, 16, 16)
        layout.setSpacing(16)
        
        self.title = QLabel("Select an item to edit")
        self.title.setStyleSheet("font-size: 18px; font-weight: 600; color: #cdd6f4;")
        layout.addWidget(self.title)
        
        self.scroll = QScrollArea()
        self.scroll.setWidgetResizable(True)
        self.scroll.setStyleSheet("QScrollArea { border: none; background: transparent; }")
        
        self.content = QWidget()
        self.form_layout = QFormLayout(self.content)
        self.form_layout.setSpacing(12)
        self.scroll.setWidget(self.content)
        
        layout.addWidget(self.scroll, 1)
        
        self.btn_layout = QHBoxLayout()
        self.btn_layout.addStretch()
        
        self.delete_btn = QPushButton("Delete")
        self.delete_btn.setObjectName("dangerButton")
        self.delete_btn.clicked.connect(self._delete_item)
        self.delete_btn.setVisible(False)
        self.btn_layout.addWidget(self.delete_btn)
        
        self.duplicate_btn = QPushButton("Duplicate")
        self.duplicate_btn.clicked.connect(self._duplicate_item)
        self.duplicate_btn.setVisible(False)
        self.btn_layout.addWidget(self.duplicate_btn)
        
        layout.addLayout(self.btn_layout)
    
    def set_item(self, item: DraggableItem, item_type: str):
        self.current_item = item
        self.current_type = item_type
        self.title.setText(f"Edit {item_type.capitalize()}")
        self.delete_btn.setVisible(True)
        self.duplicate_btn.setVisible(True)
        self._build_form()
    
    def clear(self):
        self.current_item = None
        self.current_type = None
        self.title.setText("Select an item to edit")
        self.delete_btn.setVisible(False)
        self.duplicate_btn.setVisible(False)
        while self.form_layout.count():
            item = self.form_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()
    
    def _build_form(self):
        while self.form_layout.count():
            item = self.form_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()
        
        data = self.current_item.data
        
        if self.current_type == 'clock':
            self._build_clock_form(data)
        elif self.current_type == 'text':
            self._build_text_form(data)
    
    def _build_clock_form(self, data: dict):
        style_combo = QComboBox()
        style_combo.addItems(list(ClockWidget.STYLES.values()))
        style_combo.setCurrentText(ClockWidget.STYLES.get(data.get('style', 'digital_modern'), 'Digital Modern'))
        style_combo.currentTextChanged.connect(lambda v: self._update_data('style', [k for k, v2 in ClockWidget.STYLES.items() if v2 == v][0]))
        self.form_layout.addRow("Style:", style_combo)
        
        x_spin = QSpinBox()
        x_spin.setRange(0, 5000)
        x_spin.setValue(data.get('position', [50, 50])[0])
        x_spin.valueChanged.connect(lambda v: self._update_position(v, data.get('position', [50, 50])[1]))
        self.form_layout.addRow("X Position:", x_spin)
        
        y_spin = QSpinBox()
        y_spin.setRange(0, 5000)
        y_spin.setValue(data.get('position', [50, 50])[1])
        y_spin.valueChanged.connect(lambda v: self._update_position(data.get('position', [50, 50])[0], v))
        self.form_layout.addRow("Y Position:", y_spin)
        
        font_size = QSpinBox()
        font_size.setRange(12, 300)
        font_size.setValue(data.get('font_size', 72))
        font_size.valueChanged.connect(lambda v: self._update_data('font_size', v))
        self.form_layout.addRow("Font Size:", font_size)
        
        font_combo = QFontComboBox()
        font_combo.setCurrentFont(QFont(data.get('font_family', 'Segoe UI')))
        font_combo.currentFontChanged.connect(lambda f: self._update_data('font_family', f.family()))
        self.form_layout.addRow("Font:", font_combo)
        
        color_btn = QPushButton("Pick Color")
        color_btn.clicked.connect(lambda: self._pick_color('color'))
        self.form_layout.addRow("Color:", color_btn)
        
        tz_combo = QComboBox()
        tz_combo.addItems(["local", "UTC", "US/Eastern", "US/Pacific", "Europe/London", "Asia/Tokyo", "Australia/Sydney"])
        tz_combo.setCurrentText(data.get('timezone', 'local'))
        tz_combo.currentTextChanged.connect(lambda v: self._update_data('timezone', v))
        self.form_layout.addRow("Timezone:", tz_combo)
        
        show_sec = QCheckBox("Show Seconds")
        show_sec.setChecked(data.get('show_seconds', True))
        show_sec.toggled.connect(lambda v: self._update_data('show_seconds', v))
        self.form_layout.addRow("", show_sec)
        
        show_date = QCheckBox("Show Date")
        show_date.setChecked(data.get('show_date', True))
        show_date.toggled.connect(lambda v: self._update_data('show_date', v))
        self.form_layout.addRow("", show_date)
    
    def _build_text_form(self, data: dict):
        text_edit = QLineEdit()
        text_edit.setText(data.get('text', 'Your Text'))
        text_edit.textChanged.connect(lambda v: self._update_data('text', v))
        text_edit.textChanged.connect(lambda: self.current_item.update_display())
        self.form_layout.addRow("Text:", text_edit)
        
        x_spin = QSpinBox()
        x_spin.setRange(0, 5000)
        x_spin.setValue(data.get('position', [50, 50])[0])
        x_spin.valueChanged.connect(lambda v: self._update_position(v, data.get('position', [50, 50])[1]))
        self.form_layout.addRow("X Position:", x_spin)
        
        y_spin = QSpinBox()
        y_spin.setRange(0, 5000)
        y_spin.setValue(data.get('position', [50, 50])[1])
        y_spin.valueChanged.connect(lambda v: self._update_position(data.get('position', [50, 50])[0], v))
        self.form_layout.addRow("Y Position:", y_spin)
        
        font_size = QSpinBox()
        font_size.setRange(8, 300)
        font_size.setValue(data.get('font_size', 48))
        font_size.valueChanged.connect(lambda v: self._update_data('font_size', v))
        font_size.valueChanged.connect(lambda: self.current_item.update_display())
        self.form_layout.addRow("Font Size:", font_size)
        
        font_combo = QFontComboBox()
        font_combo.setCurrentFont(QFont(data.get('font_family', 'Segoe UI')))
        font_combo.currentFontChanged.connect(lambda f: self._update_data('font_family', f.family()))
        font_combo.currentFontChanged.connect(lambda: self.current_item.update_display())
        self.form_layout.addRow("Font:", font_combo)
        
        weight_combo = QComboBox()
        weight_combo.addItems(["regular", "bold", "light", "medium"])
        weight_combo.setCurrentText(data.get('font_weight', 'regular'))
        weight_combo.currentTextChanged.connect(lambda v: self._update_data('font_weight', v))
        weight_combo.currentTextChanged.connect(lambda: self.current_item.update_display())
        self.form_layout.addRow("Weight:", weight_combo)
        
        align_combo = QComboBox()
        align_combo.addItems(["left", "center", "right"])
        align_combo.setCurrentText(data.get('alignment', 'left'))
        align_combo.currentTextChanged.connect(lambda v: self._update_data('alignment', v))
        self.form_layout.addRow("Alignment:", align_combo)
        
        color_btn = QPushButton("Pick Color")
        color_btn.clicked.connect(lambda: self._pick_color('color'))
        self.form_layout.addRow("Color:", color_btn)
        
        shadow_check = QCheckBox("Shadow")
        shadow_check.setChecked(data.get('shadow', True))
        shadow_check.toggled.connect(lambda v: self._update_data('shadow', v))
        self.form_layout.addRow("", shadow_check)
        
        outline_check = QCheckBox("Outline")
        outline_check.setChecked(data.get('outline', False))
        outline_check.toggled.connect(lambda v: self._update_data('outline', v))
        self.form_layout.addRow("", outline_check)
    
    def _update_data(self, key: str, value):
        if self.current_item:
            self.current_item.data[key] = value
            self.current_item.update_display()
    
    def _update_position(self, x: int, y: int):
        if self.current_item:
            self.current_item.data['position'] = [x, y]
            self.current_item.move(x, y)
    
    def _pick_color(self, key: str):
        if not self.current_item:
            return
        current = QColor(*self.current_item.data.get(key, [255, 255, 255, 255]))
        color = QColorDialog.getColor(current, self, "Pick Color", QColorDialog.ColorDialogOption.ShowAlphaChannel)
        if color.isValid():
            self.current_item.data[key] = [color.red(), color.green(), color.blue(), color.alpha()]
            self.current_item.update_display()
    
    def _delete_item(self):
        if self.current_item:
            self.current_item.deleteLater()
            self.clear()
    
    def _duplicate_item(self):
        if self.current_item and self.current_item.parent():
            canvas = self.current_item.parent()
            data = self.current_item.data.copy()
            data['position'] = [data['position'][0] + 20, data['position'][1] + 20]
            
            if self.current_type == 'clock':
                clock = ClockWidget.from_dict(data)
                item = ClockItem(clock, (canvas.width(), canvas.height()), canvas)
                canvas.items.append(item)
                item.selected.connect(canvas._on_item_selected)
                item.show()
            elif self.current_type == 'text':
                text_overlay = TextOverlay.from_dict(data)
                item = TextItem(text_overlay, (canvas.width(), canvas.height()), canvas)
                canvas.items.append(item)
                item.selected.connect(canvas._on_item_selected)
                item.show()


class DraggableToolItem(QFrame):
    def __init__(self, item_type: str, label: str, icon: str, data: dict, parent=None):
        super().__init__(parent)
        self.item_type = item_type
        self.data = data
        self.setFixedSize(160, 100)
        self.setCursor(Qt.CursorShape.OpenHandCursor)
        self.setAcceptDrops(False)
        self._setup_ui(label, icon)
    
    def _setup_ui(self, label: str, icon: str):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(12, 12, 12, 12)
        layout.setSpacing(8)
        
        icon_label = QLabel(icon)
        icon_label.setStyleSheet("font-size: 32px;")
        icon_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(icon_label)
        
        text_label = QLabel(label)
        text_label.setStyleSheet("font-size: 12px; font-weight: 500; color: #cdd6f4;")
        text_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        text_label.setWordWrap(True)
        layout.addWidget(text_label)
        
        self.setStyleSheet("""
            DraggableToolItem {
                background-color: #313244;
                border-radius: 10px;
                border: 1px solid #45475a;
            }
            DraggableToolItem:hover {
                background-color: #45475a;
                border-color: #89b4fa;
            }
        """)
    
    def mousePressEvent(self, event: QMouseEvent):
        if event.button() == Qt.MouseButton.LeftButton:
            drag = QDrag(self)
            mime_data = QMimeData()
            data = self.data.copy()
            data['type'] = self.item_type
            mime_data.setText(json.dumps(data))
            drag.setMimeData(mime_data)
            drag.exec(Qt.DropAction.CopyAction)


class WallpaperTab(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.wallpaper_service = WallpaperService()
        self.db = get_database()
        self.current_wallpaper = None
        self._setup_ui()
        self._load_saved_wallpapers()
    
    def _setup_ui(self):
        main_layout = QHBoxLayout(self)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)
        
        splitter = QSplitter(Qt.Orientation.Horizontal)
        main_layout.addWidget(splitter)
        
        left_panel = self._create_left_panel()
        splitter.addWidget(left_panel)
        
        center_panel = self._create_center_panel()
        splitter.addWidget(center_panel)
        
        right_panel = self._create_right_panel()
        splitter.addWidget(right_panel)
        
        splitter.setSizes([280, 700, 320])
        splitter.setStretchFactor(0, 0)
        splitter.setStretchFactor(1, 1)
        splitter.setStretchFactor(2, 0)
    
    def _create_left_panel(self) -> QWidget:
        widget = QWidget()
        widget.setFixedWidth(280)
        widget.setStyleSheet("background-color: #181825; border-right: 1px solid #313244;")
        
        layout = QVBoxLayout(widget)
        layout.setContentsMargins(16, 16, 16, 16)
        layout.setSpacing(16)
        
        title = QLabel("🖼  Wallpaper Designer")
        title.setStyleSheet("font-size: 20px; font-weight: 700; color: #cdd6f4;")
        layout.addWidget(title)
        
        wallpaper_group = QGroupBox("Background")
        wallpaper_group.setStyleSheet("""
            QGroupBox { border: 1px solid #313244; border-radius: 8px; margin-top: 12px; padding-top: 16px; font-weight: 600; color: #cdd6f4; }
            QGroupBox::title { subcontrol-origin: margin; left: 12px; padding: 0 8px; color: #89b4fa; }
        """)
        wp_layout = QVBoxLayout(wallpaper_group)
        wp_layout.setSpacing(12)
        
        self.wp_preview = QLabel()
        self.wp_preview.setFixedHeight(140)
        self.wp_preview.setStyleSheet("background-color: #1e1e2e; border-radius: 8px; border: 1px solid #313244;")
        self.wp_preview.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.wp_preview.setText("No wallpaper selected")
        self.wp_preview.setStyleSheet(self.wp_preview.styleSheet() + " color: #6c7086;")
        wp_layout.addWidget(self.wp_preview)
        
        browse_btn = QPushButton("Browse Image")
        browse_btn.setObjectName("primaryButton")
        browse_btn.clicked.connect(self._browse_wallpaper)
        wp_layout.addWidget(browse_btn)
        
        self.saved_list = QListWidget()
        self.saved_list.setMaximumHeight(200)
        self.saved_list.setStyleSheet("""
            QListWidget { background-color: #1e1e2e; border: 1px solid #313244; border-radius: 8px; }
            QListWidget::item { padding: 8px; border-bottom: 1px solid #313244; }
            QListWidget::item:selected { background-color: #89b4fa; color: #1e1e2e; }
        """)
        self.saved_list.itemClicked.connect(self._on_saved_wallpaper_clicked)
        wp_layout.addWidget(self.saved_list)
        
        layout.addWidget(wallpaper_group)
        
        tools_group = QGroupBox("Add Elements")
        tools_group.setStyleSheet(wallpaper_group.styleSheet())
        tools_layout = QVBoxLayout(tools_group)
        tools_layout.setSpacing(12)
        
        clock_label = QLabel("Clocks")
        clock_label.setStyleSheet("font-size: 13px; font-weight: 600; color: #a6adc8;")
        tools_layout.addWidget(clock_label)
        
        clock_grid = QWidget()
        clock_grid_layout = QHBoxLayout(clock_grid)
        clock_grid_layout.setSpacing(8)
        
        clock_styles = [
            ("digital_modern", "🕐 Modern Digital"),
            ("digital_minimal", "🕑 Minimal Digital"),
            ("digital_7segment", "🕒 7-Segment"),
            ("analog_classic", "🕓 Classic Analog"),
            ("analog_minimal", "🕔 Minimal Analog"),
            ("analog_neon", "🕕 Neon Analog"),
            ("flip_clock", "🕖 Flip Clock"),
            ("world_clocks", "🕗 World Clocks"),
        ]
        
        for style_id, label in clock_styles:
            data = {
                'style': style_id,
                'position': [100, 100],
                'font_size': 72,
                'color': [255, 255, 255, 255],
                'font_family': 'Segoe UI',
                'timezone': 'local',
                'show_seconds': True,
                'show_date': True,
            }
            item = DraggableToolItem('clock', label.split(' ', 1)[1], label[0], data)
            clock_grid_layout.addWidget(item)
        
        clock_scroll = QScrollArea()
        clock_scroll.setWidgetResizable(True)
        clock_scroll.setWidget(clock_grid)
        clock_scroll.setFixedHeight(140)
        clock_scroll.setStyleSheet("QScrollArea { border: none; background: transparent; }")
        tools_layout.addWidget(clock_scroll)
        
        text_label = QLabel("Text Overlays")
        text_label.setStyleSheet("font-size: 13px; font-weight: 600; color: #a6adc8;")
        tools_layout.addWidget(text_label)
        
        text_grid = QWidget()
        text_grid_layout = QHBoxLayout(text_grid)
        text_grid_layout.setSpacing(8)
        
        text_presets = [
            ("motivation", "💪 Motivation", "Stay Focused"),
            ("quote", "💭 Quote", "\"Your Text Here\""),
            ("date", "📅 Date", "Monday, January 1"),
            ("custom", "✏️ Custom", "Add your text"),
        ]
        
        for preset_id, label, default_text in text_presets:
            data = {
                'text': default_text,
                'position': [200, 200],
                'font_size': 48,
                'color': [255, 255, 255, 255],
                'font_family': 'Segoe UI',
                'font_weight': 'bold' if preset_id == 'motivation' else 'regular',
                'alignment': 'center',
                'shadow': True,
                'shadow_offset': [2, 2],
                'shadow_color': [0, 0, 0, 180],
                'outline': False,
                'outline_width': 2,
                'outline_color': [0, 0, 0, 255],
            }
            item = DraggableToolItem('text', label, label[0], data)
            text_grid_layout.addWidget(item)
        
        text_scroll = QScrollArea()
        text_scroll.setWidgetResizable(True)
        text_scroll.setWidget(text_grid)
        text_scroll.setFixedHeight(140)
        text_scroll.setStyleSheet("QScrollArea { border: none; background: transparent; }")
        tools_layout.addWidget(text_scroll)
        
        layout.addWidget(tools_group)
        layout.addStretch()
        
        return widget
    
    def _create_center_panel(self) -> QWidget:
        widget = QWidget()
        layout = QVBoxLayout(widget)
        layout.setContentsMargins(16, 16, 16, 16)
        layout.setSpacing(16)
        
        header = QHBoxLayout()
        title = QLabel("Canvas Preview")
        title.setStyleSheet("font-size: 18px; font-weight: 600; color: #cdd6f4;")
        header.addWidget(title)
        header.addStretch()
        
        self.apply_btn = QPushButton("Apply as Wallpaper")
        self.apply_btn.setObjectName("primaryButton")
        self.apply_btn.setMinimumWidth(180)
        self.apply_btn.clicked.connect(self._apply_wallpaper)
        header.addWidget(self.apply_btn)
        
        self.save_composite_btn = QPushButton("Save Composite")
        self.save_composite_btn.clicked.connect(self._save_composite)
        header.addWidget(self.save_composite_btn)
        
        layout.addLayout(header)
        
        self.canvas = CanvasWidget()
        self.canvas.item_selected.connect(self._on_canvas_item_selected)
        self.canvas.item_added.connect(self._on_item_added)
        layout.addWidget(self.canvas, 1)
        
        return widget
    
    def _create_right_panel(self) -> QWidget:
        widget = QWidget()
        widget.setFixedWidth(320)
        widget.setStyleSheet("background-color: #181825; border-left: 1px solid #313244;")
        
        layout = QVBoxLayout(widget)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)
        
        self.property_panel = PropertyPanel()
        layout.addWidget(self.property_panel, 1)
        
        return widget
    
    def _browse_wallpaper(self):
        file_path, _ = QFileDialog.getOpenFileName(
            self, "Select Wallpaper", "", "Images (*.jpg *.jpeg *.png *.bmp *.webp)",
            options=QFileDialog.Option.DontUseNativeDialog
        )
        if file_path:
            self._load_wallpaper(file_path)
    
    def _load_wallpaper(self, path: str):
        pixmap = QPixmap(path)
        if not pixmap.isNull():
            self.current_wallpaper = path
            self.canvas.set_background(pixmap)
            
            scaled = pixmap.scaled(240, 140, Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation)
            self.wp_preview.setPixmap(scaled)
            self.wp_preview.setText("")
    
    def _load_saved_wallpapers(self):
        self.saved_list.clear()
        for wp_path in self.wallpaper_service.list_saved_wallpapers():
            item = QListWidgetItem(Path(wp_path).name)
            item.setData(Qt.ItemDataRole.UserRole, wp_path)
            pixmap = QPixmap(wp_path)
            if not pixmap.isNull():
                item.setIcon(pixmap.scaled(40, 40, Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation))
            self.saved_list.addItem(item)
    
    def _on_saved_wallpaper_clicked(self, item: QListWidgetItem):
        path = item.data(Qt.ItemDataRole.UserRole)
        self._load_wallpaper(path)
    
    def _on_canvas_item_selected(self, item: DraggableItem):
        if isinstance(item, ClockItem):
            self.property_panel.set_item(item, 'clock')
        elif isinstance(item, TextItem):
            self.property_panel.set_item(item, 'text')
    
    def _on_item_added(self, obj, item_type: str):
        pass
    
    def _apply_wallpaper(self):
        if not self.current_wallpaper:
            QMessageBox.warning(self, "No Wallpaper", "Please select a wallpaper first.")
            return
        
        try:
            if self.wallpaper_service.set_wallpaper(self.current_wallpaper, "fill"):
                self.wallpaper_service.save_wallpaper_copy(self.current_wallpaper)
                self._load_saved_wallpapers()
                
                overlay = DesktopClockOverlay.get_instance()
                if overlay is None:
                    overlay = DesktopClockOverlay()
                
                for item in self.canvas.items:
                    if isinstance(item, ClockItem):
                        overlay.add_clock(item.clock)
                    elif isinstance(item, TextItem):
                        overlay.add_text_overlay(item.text_overlay)
                
                overlay.show()
                overlay.raise_()
                
                QMessageBox.information(self, "Success", "Wallpaper applied with live clocks!\nClocks now update in real-time on your desktop.")
            else:
                QMessageBox.critical(self, "Error", "Failed to apply wallpaper.")
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Failed to apply wallpaper: {e}")
    
    def _save_composite(self):
        if not self.current_wallpaper:
            QMessageBox.warning(self, "No Wallpaper", "Please select a wallpaper first.")
            return
        
        clock_widgets = []
        text_overlays = []
        
        for item in self.canvas.items:
            if isinstance(item, ClockItem):
                clock_widgets.append(item.clock)
            elif isinstance(item, TextItem):
                text_overlays.append(item.text_overlay)
        
        try:
            composite_path = self.wallpaper_service.create_composite_wallpaper(
                self.current_wallpaper,
                clock_widgets[0] if clock_widgets else None,
                text_overlays if text_overlays else None
            )
            
            saved_path = self.wallpaper_service.save_wallpaper_copy(composite_path)
            QMessageBox.information(self, "Saved", f"Composite saved to:\n{saved_path}")
            self._load_saved_wallpapers()
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Failed to save: {e}")