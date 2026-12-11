DARK_THEME = """
QWidget {
    background-color: #0d0d12;
    color: #e0e0e0;
    font-family: 'Segoe UI Variable', 'Segoe UI', 'Inter', sans-serif;
    font-size: 13px;
}

QMainWindow {
    background-color: #0a0a0f;
}

QTabWidget::pane {
    border: 1px solid #1e1e2e;
    background-color: #0d0d12;
    border-radius: 12px;
}

QTabBar::tab {
    background-color: #15151d;
    color: #8888a0;
    padding: 12px 24px;
    border-top-left-radius: 10px;
    border-top-right-radius: 10px;
    margin-right: 4px;
    font-weight: 500;
    min-width: 100px;
}

QTabBar::tab:selected {
    background-color: #0d0d12;
    color: #ffffff;
    border-bottom: 3px solid #00d4aa;
}

QTabBar::tab:hover:!selected {
    background-color: #1c1c2a;
    color: #b0b0c8;
}

QPushButton {
    background-color: #1a1a25;
    color: #e0e0e0;
    border: 1px solid #2a2a3a;
    border-radius: 8px;
    padding: 10px 20px;
    font-weight: 500;
}

QPushButton:hover {
    background-color: #222230;
    border-color: #3a3a4a;
}

QPushButton:pressed {
    background-color: #15151d;
}

QPushButton:disabled {
    background-color: #12121a;
    color: #555565;
    border-color: #1e1e2a;
}

QPushButton#primaryButton {
    background-color: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #00d4aa, stop:1 #00b8d4);
    color: #0a0a0f;
    border: none;
    font-weight: 600;
}

QPushButton#primaryButton:hover {
    background-color: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #2ee8c0, stop:1 #2ecce8);
}

QPushButton#primaryButton:pressed {
    background-color: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #00b890, stop:1 #0098b0);
}

QPushButton#dangerButton {
    background-color: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #ff4757, stop:1 #ff6b47);
    color: #ffffff;
    border: none;
    font-weight: 600;
}

QPushButton#dangerButton:hover {
    background-color: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #ff6b70, stop:1 #ff8560);
}

QPushButton#ghostButton {
    background-color: transparent;
    color: #00d4aa;
    border: 1px solid #00d4aa;
}

QPushButton#ghostButton:hover {
    background-color: rgba(0, 212, 170, 0.1);
}

QLineEdit, QTextEdit, QPlainTextEdit, QComboBox, QSpinBox, QDateEdit {
    background-color: #12121a;
    color: #e0e0e0;
    border: 1px solid #2a2a3a;
    border-radius: 8px;
    padding: 10px 14px;
    selection-background-color: #00d4aa;
    selection-color: #0a0a0f;
}

QLineEdit:focus, QTextEdit:focus, QPlainTextEdit:focus, QComboBox:focus, QSpinBox:focus, QDateEdit:focus {
    border-color: #00d4aa;
    background-color: #15151d;
}

QComboBox::drop-down {
    border: none;
    width: 28px;
}



QComboBox QAbstractItemView {
    background-color: #12121a;
    color: #e0e0e0;
    selection-background-color: #00d4aa;
    selection-color: #0a0a0f;
    border: 1px solid #2a2a3a;
    border-radius: 8px;
    padding: 4px;
}

QScrollBar:vertical {
    background-color: #0d0d12;
    width: 10px;
    border: none;
    margin: 4px 2px;
}

QScrollBar::handle:vertical {
    background-color: #2a2a3a;
    border-radius: 5px;
    min-height: 40px;
    margin: 0 2px;
}

QScrollBar::handle:vertical:hover {
    background-color: #3a3a4a;
}

QScrollBar::handle:vertical:pressed {
    background-color: #00d4aa;
}

QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {
    height: 0;
}

QScrollBar:horizontal {
    background-color: #0d0d12;
    height: 10px;
    border: none;
    margin: 2px 4px;
}

QScrollBar::handle:horizontal {
    background-color: #2a2a3a;
    border-radius: 5px;
    min-width: 40px;
    margin: 2px 0;
}

QScrollBar::handle:horizontal:hover {
    background-color: #3a3a4a;
}

QListWidget, QTreeWidget, QTableWidget {
    background-color: #0d0d12;
    border: 1px solid #1e1e2e;
    border-radius: 10px;
    outline: none;
    alternate-background-color: #12121a;
}

QListWidget::item, QTreeWidget::item {
    padding: 12px 16px;
    border-bottom: 1px solid #1e1e2e;
}

QListWidget::item:selected, QTreeWidget::item:selected {
    background-color: rgba(0, 212, 170, 0.15);
    color: #ffffff;
    border-left: 3px solid #00d4aa;
}

QListWidget::item:hover, QTreeWidget::item:hover {
    background-color: #15151d;
}

QHeaderView::section {
    background-color: #12121a;
    color: #8888a0;
    padding: 12px 16px;
    border: none;
    border-right: 1px solid #1e1e2e;
    border-bottom: 1px solid #1e1e2e;
    font-weight: 600;
    font-size: 12px;
    text-transform: uppercase;
    letter-spacing: 0.5px;
}

QTableWidget {
    gridline-color: #1e1e2e;
    selection-background-color: rgba(0, 212, 170, 0.1);
}

QGroupBox {
    border: 1px solid #1e1e2e;
    border-radius: 12px;
    margin-top: 16px;
    padding-top: 20px;
    font-weight: 600;
    color: #e0e0e0;
}

QGroupBox::title {
    subcontrol-origin: margin;
    left: 16px;
    padding: 0 10px;
    color: #00d4aa;
    font-size: 13px;
    font-weight: 600;
}

QCheckBox, QRadioButton {
    spacing: 10px;
    color: #e0e0e0;
}

QCheckBox::indicator, QRadioButton::indicator {
    width: 20px;
    height: 20px;
    border-radius: 6px;
    border: 2px solid #2a2a3a;
    background-color: #12121a;
}

QCheckBox::indicator:hover, QRadioButton::indicator:hover {
    border-color: #00d4aa;
}

QCheckBox::indicator:checked {
    background-color: #00d4aa;
    border-color: #00d4aa;
}

QRadioButton::indicator {
    border-radius: 10px;
}

QRadioButton::indicator:checked {
    background-color: #00d4aa;
    border-color: #00d4aa;
}

QSlider::groove:horizontal {
    height: 6px;
    background: #1e1e2e;
    border-radius: 3px;
}

QSlider::handle:horizontal {
    width: 20px;
    height: 20px;
    background: qlineargradient(x1:0, y1:0, x2:1, y2:1, stop:0 #00d4aa, stop:1 #00b8d4);
    border-radius: 10px;
    margin: -7px 0;
    border: 2px solid #0a0a0f;
}

QSlider::handle:horizontal:hover {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:1, stop:0 #2ee8c0, stop:1 #2ecce8);
}

QSlider::groove:vertical {
    width: 6px;
    background: #1e1e2e;
    border-radius: 3px;
}

QSlider::handle:vertical {
    width: 20px;
    height: 20px;
    background: qlineargradient(x1:0, y1:0, x2:1, y2:1, stop:0 #00d4aa, stop:1 #00b8d4);
    border-radius: 10px;
    margin: 0 -7px;
    border: 2px solid #0a0a0f;
}

QProgressBar {
    background-color: #1e1e2e;
    border-radius: 8px;
    text-align: center;
    color: #e0e0e0;
    font-weight: 600;
    height: 12px;
    border: none;
}

QProgressBar::chunk {
    background-color: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #00d4aa, stop:1 #00b8d4);
    border-radius: 8px;
}

QMenu {
    background-color: #12121a;
    border: 1px solid #2a2a3a;
    border-radius: 10px;
    padding: 6px;
}

QMenu::item {
    padding: 10px 24px;
    border-radius: 6px;
    color: #e0e0e0;
}

QMenu::item:selected {
    background-color: rgba(0, 212, 170, 0.15);
    color: #ffffff;
}

QMenu::separator {
    height: 1px;
    background-color: #2a2a3a;
    margin: 6px 12px;
}

QToolTip {
    background-color: #1a1a25;
    color: #e0e0e0;
    border: 1px solid #2a2a3a;
    border-radius: 8px;
    padding: 8px 12px;
    font-size: 12px;
}

QDockWidget {
}

QDockWidget::title {
    background-color: #12121a;
    padding: 10px 16px;
    font-weight: 600;
    color: #e0e0e0;
    border-bottom: 1px solid #1e1e2e;
}

QSplitter::handle {
    background-color: #1e1e2e;
    width: 2px;
    height: 2px;
}

QSplitter::handle:hover {
    background-color: #00d4aa;
}

QStatusBar {
    background-color: #0a0a0f;
    color: #8888a0;
    border-top: 1px solid #1e1e2e;
    padding: 4px 16px;
}

QStatusBar::item {
    border: none;
}
"""

LIGHT_THEME = """
QWidget {
    background-color: #f8f9fb;
    color: #2d2d3a;
    font-family: 'Segoe UI Variable', 'Segoe UI', 'Inter', sans-serif;
    font-size: 13px;
}

QMainWindow {
    background-color: #f0f2f7;
}

QTabWidget::pane {
    border: 1px solid #dce0e8;
    background-color: #f8f9fb;
    border-radius: 12px;
}

QTabBar::tab {
    background-color: #e8ebf2;
    color: #6b7288;
    padding: 12px 24px;
    border-top-left-radius: 10px;
    border-top-right-radius: 10px;
    margin-right: 4px;
    font-weight: 500;
    min-width: 100px;
}

QTabBar::tab:selected {
    background-color: #f8f9fb;
    color: #1a1a2e;
    border-bottom: 3px solid #00b890;
}

QTabBar::tab:hover:!selected {
    background-color: #dce0e8;
    color: #4c4f69;
}

QPushButton {
    background-color: #ffffff;
    color: #2d2d3a;
    border: 1px solid #dce0e8;
    border-radius: 8px;
    padding: 10px 20px;
    font-weight: 500;
}

QPushButton:hover {
    background-color: #f0f2f7;
    border-color: #cdd2dc;
}

QPushButton:pressed {
    background-color: #e8ebf2;
}

QPushButton:disabled {
    background-color: #f5f6fa;
    color: #a5a9c0;
    border-color: #e0e4ec;
}

QPushButton#primaryButton {
    background-color: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #00b890, stop:1 #0098c8);
    color: #ffffff;
    border: none;
    font-weight: 600;
}

QPushButton#primaryButton:hover {
    background-color: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #10d8a8, stop:1 #10a8e8);
}

QPushButton#primaryButton:pressed {
    background-color: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #00a080, stop:1 #0088b0);
}

QPushButton#dangerButton {
    background-color: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #e84545, stop:1 #e86b3a);
    color: #ffffff;
    border: none;
    font-weight: 600;
}

QPushButton#dangerButton:hover {
    background-color: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #f05a5a, stop:1 #f07d4a);
}

QPushButton#ghostButton {
    background-color: transparent;
    color: #00b890;
    border: 1px solid #00b890;
}

QPushButton#ghostButton:hover {
    background-color: rgba(0, 184, 144, 0.08);
}

QLineEdit, QTextEdit, QPlainTextEdit, QComboBox, QSpinBox, QDateEdit {
    background-color: #ffffff;
    color: #2d2d3a;
    border: 1px solid #dce0e8;
    border-radius: 8px;
    padding: 10px 14px;
    selection-background-color: #00b890;
    selection-color: #ffffff;
}

QLineEdit:focus, QTextEdit:focus, QPlainTextEdit:focus, QComboBox:focus, QSpinBox:focus, QDateEdit:focus {
    border-color: #00b890;
    background-color: #f8f9fb;
}

QComboBox::drop-down {
    border: none;
    width: 28px;
}



QComboBox QAbstractItemView {
    background-color: #ffffff;
    color: #2d2d3a;
    selection-background-color: #00b890;
    selection-color: #ffffff;
    border: 1px solid #dce0e8;
    border-radius: 8px;
    padding: 4px;
}

QScrollBar:vertical {
    background-color: #f8f9fb;
    width: 10px;
    border: none;
    margin: 4px 2px;
}

QScrollBar::handle:vertical {
    background-color: #dce0e8;
    border-radius: 5px;
    min-height: 40px;
    margin: 0 2px;
}

QScrollBar::handle:vertical:hover {
    background-color: #cdd2dc;
}

QScrollBar::handle:vertical:pressed {
    background-color: #00b890;
}

QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {
    height: 0;
}

QScrollBar:horizontal {
    background-color: #f8f9fb;
    height: 10px;
    border: none;
    margin: 2px 4px;
}

QScrollBar::handle:horizontal {
    background-color: #dce0e8;
    border-radius: 5px;
    min-width: 40px;
    margin: 2px 0;
}

QScrollBar::handle:horizontal:hover {
    background-color: #cdd2dc;
}

QListWidget, QTreeWidget, QTableWidget {
    background-color: #f8f9fb;
    border: 1px solid #dce0e8;
    border-radius: 10px;
    outline: none;
    alternate-background-color: #f0f2f7;
}

QListWidget::item, QTreeWidget::item {
    padding: 12px 16px;
    border-bottom: 1px solid #e8ebf2;
}

QListWidget::item:selected, QTreeWidget::item:selected {
    background-color: rgba(0, 184, 144, 0.12);
    color: #1a1a2e;
    border-left: 3px solid #00b890;
}

QListWidget::item:hover, QTreeWidget::item:hover {
    background-color: #f0f2f7;
}

QHeaderView::section {
    background-color: #f0f2f7;
    color: #6b7288;
    padding: 12px 16px;
    border: none;
    border-right: 1px solid #dce0e8;
    border-bottom: 1px solid #dce0e8;
    font-weight: 600;
    font-size: 12px;
    text-transform: uppercase;
    letter-spacing: 0.5px;
}

QTableWidget {
    gridline-color: #e8ebf2;
    selection-background-color: rgba(0, 184, 144, 0.1);
}

QGroupBox {
    border: 1px solid #dce0e8;
    border-radius: 12px;
    margin-top: 16px;
    padding-top: 20px;
    font-weight: 600;
    color: #2d2d3a;
}

QGroupBox::title {
    subcontrol-origin: margin;
    left: 16px;
    padding: 0 10px;
    color: #00b890;
    font-size: 13px;
    font-weight: 600;
}

QCheckBox, QRadioButton {
    spacing: 10px;
    color: #2d2d3a;
}

QCheckBox::indicator, QRadioButton::indicator {
    width: 20px;
    height: 20px;
    border-radius: 6px;
    border: 2px solid #dce0e8;
    background-color: #ffffff;
}

QCheckBox::indicator:hover, QRadioButton::indicator:hover {
    border-color: #00b890;
}

QCheckBox::indicator:checked {
    background-color: #00b890;
    border-color: #00b890;
}

QRadioButton::indicator {
    border-radius: 10px;
}

QRadioButton::indicator:checked {
    background-color: #00b890;
    border-color: #00b890;
}

QSlider::groove:horizontal {
    height: 6px;
    background: #e8ebf2;
    border-radius: 3px;
}

QSlider::handle:horizontal {
    width: 20px;
    height: 20px;
    background: qlineargradient(x1:0, y1:0, x2:1, y2:1, stop:0 #00b890, stop:1 #0098c8);
    border-radius: 10px;
    margin: -7px 0;
    border: 2px solid #ffffff;
}

QSlider::handle:horizontal:hover {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:1, stop:0 #10d8a8, stop:1 #10a8e8);
}

QSlider::groove:vertical {
    width: 6px;
    background: #e8ebf2;
    border-radius: 3px;
}

QSlider::handle:vertical {
    width: 20px;
    height: 20px;
    background: qlineargradient(x1:0, y1:0, x2:1, y2:1, stop:0 #00b890, stop:1 #0098c8);
    border-radius: 10px;
    margin: 0 -7px;
    border: 2px solid #ffffff;
}

QProgressBar {
    background-color: #e8ebf2;
    border-radius: 8px;
    text-align: center;
    color: #2d2d3a;
    font-weight: 600;
    height: 12px;
    border: none.
}

QProgressBar::chunk {
    background-color: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #00b890, stop:1 #0098c8);
    border-radius: 8px;
}

QMenu {
    background-color: #ffffff;
    border: 1px solid #dce0e8;
    border-radius: 10px;
    padding: 6px;
}

QMenu::item {
    padding: 10px 24px;
    border-radius: 6px;
    color: #2d2d3a;
}

QMenu::item:selected {
    background-color: rgba(0, 184, 144, 0.1);
    color: #1a1a2e;
}

QMenu::separator {
    height: 1px.
    background-color: #e8ebf2.
    margin: 6px 12px.
}

QToolTip {
    background-color: #2d2d3a.
    color: #f8f9fb.
    border: 1px solid #3d3d4d.
    border-radius: 8px.
    padding: 8px 12px.
    font-size: 12px.
}

QDockWidget {
}

QDockWidget::title {
    background-color: #f0f2f7.
    padding: 10px 16px.
    font-weight: 600.
    color: #2d2d3a.
    border-bottom: 1px solid #dce0e8.
}

QSplitter::handle {
    background-color: #dce0e8.
    width: 2px.
    height: 2px.
}

QSplitter::handle:hover {
    background-color: #00b890.
}

QStatusBar {
    background-color: #f0f2f7.
    color: #6b7288.
    border-top: 1px solid #dce0e8.
    padding: 4px 16px.
}

QStatusBar::item {
    border: none.
}
"""


def get_theme(theme_name: str) -> str:
    if theme_name == "dark":
        return DARK_THEME
    elif theme_name == "light":
        return LIGHT_THEME
    else:
        return DARK_THEME