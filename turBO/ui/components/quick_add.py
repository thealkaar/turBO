from PySide6.QtWidgets import (QDialog, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit, QTextEdit, QComboBox, 
                                QDateEdit, QSpinBox, QCheckBox, QPushButton, QTabWidget, QWidget, QFormLayout,
                                QScrollArea, QMessageBox)
from PySide6.QtCore import Qt, QDate
from PySide6.QtGui import QFont

from core.models import Task, Note, Goal, Movie, Song, Shayri, JournalEntry


class QuickAddDialog(QDialog):
    def __init__(self, item_type: str, existing_item=None, parent=None):
        super().__init__(parent)
        self.item_type = item_type
        self.existing_item = existing_item
        self.setWindowTitle(f"{'Edit' if existing_item else 'Add'} {item_type.capitalize()}")
        self.setMinimumWidth(500)
        self.setModal(True)
        self._setup_ui()
        if existing_item:
            self._load_data(existing_item)

    def _setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 24, 24, 24)
        layout.setSpacing(16)

        self.tabs = QTabWidget()
        self.tabs.setStyleSheet("""
            QTabWidget::pane { border: 1px solid #313244; background: #1e1e2e; border-radius: 8px; }
            QTabBar::tab { background: #313244; color: #a6adc8; padding: 10px 20px; border-top-left-radius: 8px; border-top-right-radius: 8px; }
            QTabBar::tab:selected { background: #1e1e2e; color: #cdd6f4; }
        """)

        if self.item_type == "task":
            self._create_task_tab()
        elif self.item_type == "note":
            self._create_note_tab()
        elif self.item_type == "goal":
            self._create_goal_tab()
        elif self.item_type == "movie":
            self._create_movie_tab()
        elif self.item_type == "song":
            self._create_song_tab()
        elif self.item_type == "shayri":
            self._create_shayri_tab()
        elif self.item_type == "journal":
            self._create_journal_tab()

        layout.addWidget(self.tabs, 1)

        btn_layout = QHBoxLayout()
        btn_layout.addStretch()

        cancel_btn = QPushButton("Cancel")
        cancel_btn.clicked.connect(self.reject)
        btn_layout.addWidget(cancel_btn)

        save_btn = QPushButton("Save")
        save_btn.setObjectName("primaryButton")
        save_btn.clicked.connect(self._validate_and_accept)
        btn_layout.addWidget(save_btn)

        layout.addLayout(btn_layout)

    def _create_task_tab(self):
        tab = QWidget()
        layout = QFormLayout(tab)
        layout.setSpacing(12)
        layout.setLabelAlignment(Qt.AlignmentFlag.AlignRight)

        self.title_edit = QLineEdit()
        self.title_edit.setPlaceholderText("Task title")
        layout.addRow("Title:", self.title_edit)

        self.desc_edit = QTextEdit()
        self.desc_edit.setPlaceholderText("Description (optional)")
        self.desc_edit.setMaximumHeight(80)
        layout.addRow("Description:", self.desc_edit)

        self.priority_spin = QSpinBox()
        self.priority_spin.setRange(0, 2)
        self.priority_spin.setSpecialValueText("Low (0)")
        self.priority_spin.setSuffix(" - Medium" if self.priority_spin.value() == 1 else " - High" if self.priority_spin.value() == 2 else "")
        layout.addRow("Priority:", self.priority_spin)

        self.due_date = QDateEdit()
        self.due_date.setCalendarPopup(True)
        self.due_date.setDate(QDate.currentDate())
        self.due_date.setSpecialValueText("No due date")
        layout.addRow("Due Date:", self.due_date)

        self.tags_edit = QLineEdit()
        self.tags_edit.setPlaceholderText("work, personal, urgent (comma separated)")
        layout.addRow("Tags:", self.tags_edit)

        self.recurring_check = QCheckBox("Recurring task")
        layout.addRow("", self.recurring_check)

        self.recurrence_combo = QComboBox()
        self.recurrence_combo.addItems(["Daily", "Weekdays", "Weekly", "Monthly", "Yearly", "Custom (rrule)"])
        self.recurrence_combo.setEnabled(False)
        self.recurring_check.toggled.connect(self.recurrence_combo.setEnabled)
        layout.addRow("Recurrence:", self.recurrence_combo)

        self.reminder_check = QCheckBox("Set reminder")
        layout.addRow("", self.reminder_check)

        self.reminder_time = QDateEdit()
        self.reminder_time.setCalendarPopup(True)
        self.reminder_time.setDateTime(QDate.currentDate().addDays(1).startOfDay())
        self.reminder_time.setEnabled(False)
        self.reminder_check.toggled.connect(self.reminder_time.setEnabled)
        layout.addRow("Reminder:", self.reminder_time)

        self.tabs.addTab(tab, "Details")

    def _create_note_tab(self):
        tab = QWidget()
        layout = QVBoxLayout(tab)
        layout.setSpacing(12)

        self.note_title = QLineEdit()
        self.note_title.setPlaceholderText("Note title")
        layout.addWidget(self.note_title)

        self.note_content = QTextEdit()
        self.note_content.setPlaceholderText("Write your note in Markdown...")
        self.note_content.setStyleSheet("""
            QTextEdit { background-color: #181825; color: #cdd6f4; border: 1px solid #313244; border-radius: 8px; padding: 12px; font-family: monospace; }
        """)
        layout.addWidget(self.note_content, 1)

        tags_layout = QHBoxLayout()
        self.note_tags = QLineEdit()
        self.note_tags.setPlaceholderText("Tags (comma separated)")
        tags_layout.addWidget(QLabel("Tags:"))
        tags_layout.addWidget(self.note_tags)
        layout.addLayout(tags_layout)

        self.tabs.addTab(tab, "Note")

    def _create_goal_tab(self):
        tab = QWidget()
        layout = QFormLayout(tab)
        layout.setSpacing(12)

        self.goal_title = QLineEdit()
        self.goal_title.setPlaceholderText("Goal title")
        layout.addRow("Title:", self.goal_title)

        self.goal_desc = QTextEdit()
        self.goal_desc.setPlaceholderText("Description (optional)")
        self.goal_desc.setMaximumHeight(80)
        layout.addRow("Description:", self.goal_desc)

        self.goal_category = QLineEdit()
        self.goal_category.setPlaceholderText("health, career, learning, finance...")
        layout.addRow("Category:", self.goal_category)

        self.goal_target = QDateEdit()
        self.goal_target.setCalendarPopup(True)
        self.goal_target.setDate(QDate.currentDate().addMonths(3))
        self.goal_target.setSpecialValueText("No target date")
        layout.addRow("Target Date:", self.goal_target)

        self.goal_progress = QSpinBox()
        self.goal_progress.setRange(0, 100)
        self.goal_progress.setSuffix("%")
        layout.addRow("Progress:", self.goal_progress)

        self.tabs.addTab(tab, "Goal")

        milestones_tab = QWidget()
        m_layout = QVBoxLayout(milestones_tab)
        m_layout.addWidget(QLabel("Milestones (one per line: Title | YYYY-MM-DD)"))

        self.milestones_edit = QTextEdit()
        self.milestones_edit.setPlaceholderText("First milestone | 2024-02-15\nSecond milestone | 2024-03-15")
        m_layout.addWidget(self.milestones_edit)

        self.tabs.addTab(milestones_tab, "Milestones")

    def _create_movie_tab(self):
        tab = QWidget()
        layout = QFormLayout(tab)
        layout.setSpacing(12)

        self.movie_title = QLineEdit()
        self.movie_title.setPlaceholderText("Movie title")
        layout.addRow("Title:", self.movie_title)

        self.movie_year = QSpinBox()
        self.movie_year.setRange(1900, 2030)
        self.movie_year.setValue(QDate.currentDate().year())
        self.movie_year.setSpecialValueText("Unknown")
        layout.addRow("Year:", self.movie_year)

        self.movie_status = QComboBox()
        self.movie_status.addItems(["want", "watching", "watched"])
        layout.addRow("Status:", self.movie_status)

        self.movie_rating = QSpinBox()
        self.movie_rating.setRange(0, 10)
        self.movie_rating.setSuffix("/10")
        self.movie_rating.setSpecialValueText("Not rated")
        layout.addRow("Rating:", self.movie_rating)

        self.movie_review = QTextEdit()
        self.movie_review.setPlaceholderText("Your review...")
        self.movie_review.setMaximumHeight(100)
        layout.addRow("Review:", self.movie_review)

        self.movie_tags = QLineEdit()
        self.movie_tags.setPlaceholderText("sci-fi, thriller, favorite (comma separated)")
        layout.addRow("Tags:", self.movie_tags)

        self.tabs.addTab(tab, "Movie")

    def _create_song_tab(self):
        tab = QWidget()
        layout = QFormLayout(tab)
        layout.setSpacing(12)

        self.song_title = QLineEdit()
        self.song_title.setPlaceholderText("Song title")
        layout.addRow("Title:", self.song_title)

        self.song_artist = QLineEdit()
        self.song_artist.setPlaceholderText("Artist name")
        layout.addRow("Artist:", self.song_artist)

        self.song_album = QLineEdit()
        self.song_album.setPlaceholderText("Album (optional)")
        layout.addRow("Album:", self.song_album)

        self.song_genre = QLineEdit()
        self.song_genre.setPlaceholderText("Genre (optional)")
        layout.addRow("Genre:", self.song_genre)

        self.song_status = QComboBox()
        self.song_status.addItems(["want", "listening", "listened"])
        layout.addRow("Status:", self.song_status)

        self.song_rating = QSpinBox()
        self.song_rating.setRange(0, 10)
        self.song_rating.setSuffix("/10")
        self.song_rating.setSpecialValueText("Not rated")
        layout.addRow("Rating:", self.song_rating)

        self.song_lyrics = QTextEdit()
        self.song_lyrics.setPlaceholderText("Lyrics snippet...")
        self.song_lyrics.setMaximumHeight(80)
        layout.addRow("Lyrics:", self.song_lyrics)

        self.tabs.addTab(tab, "Song")

    def _create_shayri_tab(self):
        tab = QWidget()
        layout = QVBoxLayout(tab)
        layout.setSpacing(12)

        self.shayri_content = QTextEdit()
        self.shayri_content.setPlaceholderText("Write your shayri...")
        self.shayri_content.setStyleSheet("""
            QTextEdit { background-color: #181825; color: #cdd6f4; border: 1px solid #313244; border-radius: 8px; padding: 16px; font-size: 16px; line-height: 1.8; }
        """)
        layout.addWidget(self.shayri_content, 1)

        meta_layout = QHBoxLayout()
        self.shayri_language = QComboBox()
        self.shayri_language.addItems(["Hindi", "Urdu", "English", "Punjabi", "Gujarati", "Marathi", "Bengali", "Other"])
        self.shayri_language.setEditable(True)
        meta_layout.addWidget(QLabel("Language:"))
        meta_layout.addWidget(self.shayri_language)

        self.shayri_mood = QComboBox()
        self.shayri_mood.addItems(["Romantic", "Sad", "Motivational", "Funny", "Philosophical", "Friendship", "Patriotic", "Other"])
        self.shayri_mood.setEditable(True)
        meta_layout.addWidget(QLabel("Mood:"))
        meta_layout.addWidget(self.shayri_mood)
        layout.addLayout(meta_layout)

        self.shayri_tags = QLineEdit()
        self.shayri_tags.setPlaceholderText("Tags (comma separated)")
        layout.addWidget(self.shayri_tags)

        self.tabs.addTab(tab, "Shayri")

    def _create_journal_tab(self):
        tab = QWidget()
        layout = QVBoxLayout(tab)
        layout.setSpacing(12)

        date_layout = QHBoxLayout()
        self.journal_date = QDateEdit()
        self.journal_date.setCalendarPopup(True)
        self.journal_date.setDate(QDate.currentDate())
        date_layout.addWidget(QLabel("Date:"))
        date_layout.addWidget(self.journal_date)
        date_layout.addStretch()
        layout.addLayout(date_layout)

        self.journal_content = QTextEdit()
        self.journal_content.setPlaceholderText("Write your journal entry...")
        self.journal_content.setStyleSheet("""
            QTextEdit { background-color: #181825; color: #cdd6f4; border: 1px solid #313244; border-radius: 8px; padding: 16px; font-size: 14px; line-height: 1.7; }
        """)
        layout.addWidget(self.journal_content, 1)

        meta_layout = QHBoxLayout()
        self.journal_mood = QComboBox()
        self.journal_mood.addItems(["😊 Happy", "😢 Sad", "😠 Angry", "😰 Anxious", "😌 Peaceful", "🤔 Reflective", "😴 Tired", "😍 Grateful", "Other"])
        self.journal_mood.setEditable(True)
        meta_layout.addWidget(QLabel("Mood:"))
        meta_layout.addWidget(self.journal_mood)

        self.journal_private = QCheckBox("Private")
        meta_layout.addWidget(self.journal_private)
        meta_layout.addStretch()
        layout.addLayout(meta_layout)

        self.journal_tags = QLineEdit()
        self.journal_tags.setPlaceholderText("Tags (comma separated)")
        layout.addWidget(self.journal_tags)

        self.tabs.addTab(tab, "Journal")

    def _load_data(self, item):
        if self.item_type == "task":
            self.title_edit.setText(item.title)
            self.desc_edit.setPlainText(item.description or '')
            self.priority_spin.setValue(item.priority)
            if item.due_date:
                self.due_date.setDate(QDate.fromString(item.due_date, "yyyy-MM-dd"))
            self.tags_edit.setText(', '.join(item.tags))
            self.recurring_check.setChecked(item.is_recurring)
            if item.recurrence_rule:
                self.recurrence_combo.setCurrentText(item.recurrence_rule)
            if item.reminder_at:
                self.reminder_check.setChecked(True)
                self.reminder_time.setDateTime(QDate.fromString(item.reminder_at[:10], "yyyy-MM-dd").startOfDay())
        elif self.item_type == "note":
            self.note_title.setText(item.title)
            self.note_content.setPlainText(item.content)
            self.note_tags.setText(', '.join(item.tags))
        elif self.item_type == "goal":
            self.goal_title.setText(item.title)
            self.goal_desc.setPlainText(item.description or '')
            self.goal_category.setText(item.category)
            if item.target_date:
                self.goal_target.setDate(QDate.fromString(item.target_date, "yyyy-MM-dd"))
            self.goal_progress.setValue(int(item.progress))
            if item.milestones:
                lines = [f"{m.get('title','')} | {m.get('date','')}" for m in item.milestones]
                self.milestones_edit.setPlainText('\n'.join(lines))
        elif self.item_type == "movie":
            self.movie_title.setText(item.title)
            self.movie_year.setValue(item.year or QDate.currentDate().year())
            self.movie_status.setCurrentText(item.status)
            self.movie_rating.setValue(int(item.rating))
            self.movie_review.setPlainText(item.review)
            self.movie_tags.setText(', '.join(item.tags))
        elif self.item_type == "song":
            self.song_title.setText(item.title)
            self.song_artist.setText(item.artist)
            self.song_album.setText(item.album)
            self.song_genre.setText(item.genre)
            self.song_status.setCurrentText(item.status)
            self.song_rating.setValue(int(item.rating))
            self.song_lyrics.setPlainText(item.lyrics_snippet)
        elif self.item_type == "shayri":
            self.shayri_content.setPlainText(item.content)
            self.shayri_language.setCurrentText(item.language)
            self.shayri_mood.setCurrentText(item.mood)
            self.shayri_tags.setText(', '.join(item.tags))
        elif self.item_type == "journal":
            self.journal_date.setDate(QDate.fromString(item.date, "yyyy-MM-dd"))
            self.journal_content.setPlainText(item.content)
            self.journal_mood.setCurrentText(item.mood)
            self.journal_private.setChecked(item.is_private)
            self.journal_tags.setText(', '.join(item.tags))

    def _validate_and_accept(self):
        if self.item_type == "task" and not self.title_edit.text().strip():
            QMessageBox.warning(self, "Validation", "Title is required")
            return
        if self.item_type == "note" and not self.note_title.text().strip():
            QMessageBox.warning(self, "Validation", "Title is required")
            return
        if self.item_type == "goal" and not self.goal_title.text().strip():
            QMessageBox.warning(self, "Validation", "Title is required")
            return
        if self.item_type == "movie" and not self.movie_title.text().strip():
            QMessageBox.warning(self, "Validation", "Title is required")
            return
        if self.item_type == "song" and not self.song_title.text().strip():
            QMessageBox.warning(self, "Validation", "Title is required")
            return
        if self.item_type == "shayri" and not self.shayri_content.toPlainText().strip():
            QMessageBox.warning(self, "Validation", "Content is required")
            return
        if self.item_type == "journal" and not self.journal_content.toPlainText().strip():
            QMessageBox.warning(self, "Validation", "Content is required")
            return
        self.accept()

    def get_data(self) -> dict:
        if self.item_type == "task":
            return {
                'title': self.title_edit.text().strip(),
                'description': self.desc_edit.toPlainText().strip(),
                'priority': self.priority_spin.value(),
                'due_date': self.due_date.date().toString("yyyy-MM-dd") if self.due_date.date().isValid() else None,
                'tags': [t.strip() for t in self.tags_edit.text().split(',') if t.strip()],
                'is_recurring': self.recurring_check.isChecked(),
                'recurrence_rule': self.recurrence_combo.currentText() if self.recurring_check.isChecked() else None,
                'reminder_at': self.reminder_time.dateTime().toString("yyyy-MM-ddTHH:mm:ss") if self.reminder_check.isChecked() else None,
            }
        elif self.item_type == "note":
            return {
                'title': self.note_title.text().strip(),
                'content': self.note_content.toPlainText().strip(),
                'tags': [t.strip() for t in self.note_tags.text().split(',') if t.strip()],
            }
        elif self.item_type == "goal":
            milestones = []
            for line in self.milestones_edit.toPlainText().split('\n'):
                if '|' in line:
                    title, date = line.split('|', 1)
                    milestones.append({'title': title.strip(), 'date': date.strip(), 'done': False})
            return {
                'title': self.goal_title.text().strip(),
                'description': self.goal_desc.toPlainText().strip(),
                'category': self.goal_category.text().strip(),
                'target_date': self.goal_target.date().toString("yyyy-MM-dd") if self.goal_target.date().isValid() else None,
                'progress': self.goal_progress.value(),
                'milestones': milestones,
            }
        elif self.item_type == "movie":
            return {
                'title': self.movie_title.text().strip(),
                'year': self.movie_year.value() if self.movie_year.value() > 1900 else None,
                'status': self.movie_status.currentText(),
                'rating': self.movie_rating.value() if self.movie_rating.value() > 0 else 0.0,
                'review': self.movie_review.toPlainText().strip(),
                'tags': [t.strip() for t in self.movie_tags.text().split(',') if t.strip()],
            }
        elif self.item_type == "song":
            return {
                'title': self.song_title.text().strip(),
                'artist': self.song_artist.text().strip(),
                'album': self.song_album.text().strip(),
                'genre': self.song_genre.text().strip(),
                'status': self.song_status.currentText(),
                'rating': self.song_rating.value() if self.song_rating.value() > 0 else 0.0,
                'lyrics_snippet': self.song_lyrics.toPlainText().strip(),
            }
        elif self.item_type == "shayri":
            return {
                'content': self.shayri_content.toPlainText().strip(),
                'language': self.shayri_language.currentText().strip(),
                'mood': self.shayri_mood.currentText().strip(),
                'tags': [t.strip() for t in self.shayri_tags.text().split(',') if t.strip()],
            }
        elif self.item_type == "journal":
            return {
                'date': self.journal_date.date().toString("yyyy-MM-dd"),
                'content': self.journal_content.toPlainText().strip(),
                'mood': self.journal_mood.currentText().strip(),
                'tags': [t.strip() for t in self.journal_tags.text().split(',') if t.strip()],
                'is_private': self.journal_private.isChecked(),
            }
        return {}