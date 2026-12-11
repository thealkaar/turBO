from PySide6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QListWidget, 
                                QListWidgetItem, QComboBox, QScrollArea, QFrame)
from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QFont

from core.services import GoalService
from core.models import Goal
from ui.components.goal_card import GoalCard
from ui.components.search_bar import SearchBar
from ui.components.quick_add import QuickAddDialog


class GoalsTab(QWidget):
    goal_updated = Signal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self.goal_svc = GoalService()
        self._setup_ui()
        self.refresh()

    def _setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 24, 24, 24)
        layout.setSpacing(16)

        header_layout = QHBoxLayout()
        title = QLabel("Goals")
        title.setStyleSheet("font-size: 28px; font-weight: 700; color: #cdd6f4;")
        header_layout.addWidget(title)

        header_layout.addStretch()

        self.search_bar = SearchBar("Search goals...")
        self.search_bar.setFixedWidth(300)
        self.search_bar.search_changed.connect(self._on_search)
        header_layout.addWidget(self.search_bar)

        self.filter_combo = QComboBox()
        self.filter_combo.addItems(["Active", "Completed", "All"])
        self.filter_combo.currentTextChanged.connect(self._on_filter_change)
        self.filter_combo.setFixedWidth(120)
        header_layout.addWidget(self.filter_combo)

        add_btn = QPushButton("+ New Goal")
        add_btn.setObjectName("primaryButton")
        add_btn.clicked.connect(self._add_goal)
        header_layout.addWidget(add_btn)

        layout.addLayout(header_layout)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setStyleSheet("""
            QScrollArea { border: none; background: transparent; }
            QScrollArea > QWidget > QWidget { background: transparent; }
        """)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)

        self.container = QWidget()
        self.container_layout = QVBoxLayout(self.container)
        self.container_layout.setContentsMargins(0, 0, 0, 0)
        self.container_layout.setSpacing(16)
        self.container_layout.addStretch()

        scroll.setWidget(self.container)
        layout.addWidget(scroll, 1)

    def _on_search(self, query: str):
        self.refresh(query)

    def _on_filter_change(self, filter_text: str):
        self.refresh()

    def _add_goal(self):
        dialog = QuickAddDialog("goal", parent=self)
        if dialog.exec():
            data = dialog.get_data()
            from core.models import Goal
            goal = Goal(**data)
            self.goal_svc.create(goal)
            self.refresh()

    def refresh(self, query: str = ""):
        filter_text = self.filter_combo.currentText()

        if query:
            goals = self.goal_svc.search(query)
        elif filter_text == "Active":
            goals = self.goal_svc.get_active()
        elif filter_text == "Completed":
            goals = self.goal_svc.get_completed()
        else:
            goals = self.goal_svc.get_all(order_by="progress ASC, target_date ASC")

        while self.container_layout.count() > 1:
            item = self.container_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()

        for goal in goals:
            card = GoalCard(goal)
            card.goal_updated.connect(lambda: self.refresh())
            card.goal_deleted.connect(lambda: self.refresh())
            self.container_layout.insertWidget(self.container_layout.count() - 1, card)

        if not goals:
            empty_label = QLabel("No goals yet. Click '+ New Goal' to create one.")
            empty_label.setStyleSheet("color: #6c7086; font-size: 14px; padding: 40px;")
            empty_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
            self.container_layout.insertWidget(self.container_layout.count() - 1, empty_label)

        self.goal_updated.emit()