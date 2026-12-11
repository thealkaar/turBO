from PySide6.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QLabel, QProgressBar, QPushButton, QMenu, QFrame
from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QAction, QFont

from core.models import Goal
from core.services import GoalService


class GoalCard(QWidget):
    goal_updated = Signal(str)
    goal_deleted = Signal(str)

    def __init__(self, goal: Goal, parent=None):
        super().__init__(parent)
        self.goal = goal
        self.goal_svc = GoalService()
        self._setup_ui()

    def _setup_ui(self):
        self.setStyleSheet("""
            QWidget {
                background-color: #313244;
                border-radius: 12px;
            }
            QWidget:hover {
                background-color: #45475a;
            }
        """)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(16, 16, 16, 16)
        layout.setSpacing(12)

        header_layout = QHBoxLayout()
        title = QLabel(self.goal.title)
        title.setStyleSheet("font-size: 15px; font-weight: 600; color: #cdd6f4;")
        title.setWordWrap(True)
        header_layout.addWidget(title, 1)

        if self.goal.category:
            cat_label = QLabel(self.goal.category)
            cat_label.setStyleSheet("""
                background-color: #89b4fa;
                color: #1e1e2e;
                padding: 2px 8px;
                border-radius: 10px;
                font-size: 11px;
                font-weight: 600;
            """)
            header_layout.addWidget(cat_label)

        menu_btn = QPushButton("⋮")
        menu_btn.setFixedSize(28, 28)
        menu_btn.setStyleSheet("""
            QPushButton { background: transparent; border: none; color: #a6adc8; font-size: 16px; border-radius: 4px; }
            QPushButton:hover { background-color: #45475a; color: #cdd6f4; }
        """)
        menu_btn.clicked.connect(self._show_menu)
        header_layout.addWidget(menu_btn)

        layout.addLayout(header_layout)

        if self.goal.description:
            desc = QLabel(self.goal.description)
            desc.setStyleSheet("color: #a6adc8; font-size: 12px;")
            desc.setWordWrap(True)
            layout.addWidget(desc)

        progress_layout = QHBoxLayout()
        self.progress_bar = QProgressBar()
        self.progress_bar.setRange(0, 100)
        self.progress_bar.setValue(int(self.goal.progress))
        self.progress_bar.setTextVisible(True)
        self.progress_bar.setFormat(f"{int(self.goal.progress)}%")
        self.progress_bar.setStyleSheet("""
            QProgressBar {
                background-color: #181825;
                border-radius: 6px;
                height: 16px;
                text-align: center;
                color: #cdd6f4;
                font-size: 11px;
                font-weight: 600;
            }
            QProgressBar::chunk {
                background-color: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #89b4fa, stop:1 #a6e3a1);
                border-radius: 6px;
            }
        """)
        progress_layout.addWidget(self.progress_bar)

        layout.addLayout(progress_layout)

        meta_layout = QHBoxLayout()

        if self.goal.target_date:
            target = QLabel(f"Target: {self.goal.target_date}")
            target.setStyleSheet("color: #f9e2af; font-size: 11px;")
            meta_layout.addWidget(target)

        if self.goal.milestones:
            done = sum(1 for m in self.goal.milestones if m.get('done'))
            total = len(self.goal.milestones)
            milestones_label = QLabel(f"Milestones: {done}/{total}")
            milestones_label.setStyleSheet("color: #89b4fa; font-size: 11px;")
            meta_layout.addWidget(milestones_label)

        meta_layout.addStretch()
        layout.addLayout(meta_layout)

        if self.goal.milestones:
            line = QFrame()
            line.setFrameShape(QFrame.Shape.HLine)
            line.setStyleSheet("color: #45475a;")
            layout.addWidget(line)

            for i, milestone in enumerate(self.goal.milestones):
                m_layout = QHBoxLayout()
                m_layout.setSpacing(8)

                checkbox = QCheckBox(milestone.get('title', ''))
                checkbox.setChecked(milestone.get('done', False))
                checkbox.setStyleSheet("""
                    QCheckBox { color: #cdd6f4; font-size: 12px; }
                    QCheckBox::indicator { width: 16px; height: 16px; border-radius: 3px; border: 2px solid #45475a; background: #181825; }
                    QCheckBox::indicator:checked { background: #a6e3a1; border-color: #a6e3a1; }
                """)
                checkbox.stateChanged.connect(lambda state, idx=i: self._toggle_milestone(idx, state))
                m_layout.addWidget(checkbox)

                if milestone.get('date'):
                    date_label = QLabel(milestone['date'])
                    date_label.setStyleSheet("color: #a6adc8; font-size: 11px;")
                    m_layout.addWidget(date_label)

                m_layout.addStretch()
                layout.addLayout(m_layout)

    def _toggle_milestone(self, index: int, state: int):
        self.goal.milestones[index]['done'] = state == Qt.CheckState.Checked.value
        done = sum(1 for m in self.goal.milestones if m.get('done'))
        total = len(self.goal.milestones)
        self.goal.progress = (done / total * 100) if total > 0 else 0
        self.progress_bar.setValue(int(self.goal.progress))
        self.progress_bar.setFormat(f"{int(self.goal.progress)}%")
        self.goal_svc.update(self.goal)
        self.goal_updated.emit(self.goal.id)

    def _show_menu(self):
        menu = QMenu(self)
        menu.setStyleSheet("""
            QMenu { background-color: #1e1e2e; border: 1px solid #313244; border-radius: 6px; }
            QMenu::item { padding: 8px 20px; border-radius: 4px; }
            QMenu::item:selected { background-color: #313244; }
        """)

        edit_action = QAction("Edit", self)
        edit_action.triggered.connect(lambda: self._edit_goal())
        menu.addAction(edit_action)

        duplicate_action = QAction("Duplicate", self)
        duplicate_action.triggered.connect(lambda: self._duplicate_goal())
        menu.addAction(duplicate_action)

        menu.addSeparator()

        delete_action = QAction("Delete", self)
        delete_action.triggered.connect(lambda: self.goal_deleted.emit(self.goal.id))
        menu.addAction(delete_action)

        menu.exec(self.mapToGlobal(self.rect().bottomRight()))

    def _edit_goal(self):
        from ui.components.quick_add import QuickAddDialog
        dialog = QuickAddDialog("goal", self.goal, self)
        if dialog.exec():
            updated = dialog.get_data()
            for key, value in updated.items():
                setattr(self.goal, key, value)
            self.goal_svc.update(self.goal)
            self.goal_updated.emit(self.goal.id)
            self._refresh()

    def _duplicate_goal(self):
        new_goal = Goal(
            title=self.goal.title + " (copy)",
            description=self.goal.description,
            target_date=self.goal.target_date,
            category=self.goal.category,
            milestones=self.goal.milestones.copy()
        )
        self.goal_svc.create(new_goal)
        self.goal_updated.emit(new_goal.id)

    def _refresh(self):
        self.progress_bar.setValue(int(self.goal.progress))
        self.progress_bar.setFormat(f"{int(self.goal.progress)}%")