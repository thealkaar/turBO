from PySide6.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QMenu, QFrame
from PySide6.QtCore import Qt, Signal, QSize
from PySide6.QtGui import QPixmap, QAction, QFont, QIcon
from PySide6.QtNetwork import QNetworkAccessManager, QNetworkRequest, QNetworkReply

from core.models import Movie, Song
from core.services import MovieService, SongService


class MediaCard(QWidget):
    media_clicked = Signal(str)
    media_deleted = Signal(str)

    def __init__(self, media, parent=None):
        super().__init__(parent)
        self.media = media
        self.is_movie = isinstance(media, Movie)
        self.service = MovieService() if self.is_movie else SongService()
        self._setup_ui()

    def _setup_ui(self):
        self.setFixedSize(180, 280)
        self.setStyleSheet("""
            QWidget {
                background-color: #313244;
                border-radius: 10px;
            }
            QWidget:hover {
                background-color: #45475a;
            }
        """)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(8, 8, 8, 8)
        layout.setSpacing(8)

        self.poster_label = QLabel()
        self.poster_label.setFixedSize(164, 220)
        self.poster_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.poster_label.setStyleSheet("background-color: #181825; border-radius: 6px;")
        self._load_poster()
        layout.addWidget(self.poster_label, 0, Qt.AlignmentFlag.AlignCenter)

        title = QLabel(self.media.title)
        title.setStyleSheet("font-size: 13px; font-weight: 600; color: #cdd6f4;")
        title.setWordWrap(True)
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(title)

        if self.is_movie:
            meta = []
            if self.media.year:
                meta.append(str(self.media.year))
            if self.media.rating > 0:
                meta.append(f"★ {self.media.rating:.1f}")
            if meta:
                meta_label = QLabel(" • ".join(meta))
                meta_label.setStyleSheet("color: #a6adc8; font-size: 11px;")
                meta_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
                layout.addWidget(meta_label)

            status_colors = {"want": "#89b4fa", "watching": "#f9e2af", "watched": "#a6e3a1"}
            status_label = QLabel(self.media.status.capitalize())
            status_label.setStyleSheet(f"""
                background-color: {status_colors.get(self.media.status, '#45475a')};
                color: #1e1e2e;
                padding: 2px 8px;
                border-radius: 8px;
                font-size: 10px;
                font-weight: 600;
            """)
            status_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
            layout.addWidget(status_label, 0, Qt.AlignmentFlag.AlignCenter)
        else:
            artist_label = QLabel(self.media.artist)
            artist_label.setStyleSheet("color: #a6adc8; font-size: 11px;")
            artist_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
            artist_label.setWordWrap(True)
            layout.addWidget(artist_label)

            if self.media.album:
                album_label = QLabel(self.media.album)
                album_label.setStyleSheet("color: #89b4fa; font-size: 10px;")
                album_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
                layout.addWidget(album_label)

    def _load_poster(self):
        path = self.media.poster_path if self.is_movie else self.media.cover_path
        if path:
            pixmap = QPixmap(path)
            if not pixmap.isNull():
                scaled = pixmap.scaled(164, 220, Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation)
                self.poster_label.setPixmap(scaled)
                return

        placeholder = QLabel()
        if self.is_movie:
            placeholder.setText("🎬")
        else:
            placeholder.setText("🎵")
        placeholder.setStyleSheet("font-size: 48px; color: #45475a;")
        placeholder.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.poster_label.clear()
        self.poster_label.setLayout(QVBoxLayout())
        self.poster_label.layout().addWidget(placeholder)

    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self.media_clicked.emit(self.media.id)
        elif event.button() == Qt.MouseButton.RightButton:
            self._show_menu(event.globalPosition().toPoint())

    def _show_menu(self, pos):
        menu = QMenu(self)
        menu.setStyleSheet("""
            QMenu { background-color: #1e1e2e; border: 1px solid #313244; border-radius: 6px; }
            QMenu::item { padding: 8px 20px; border-radius: 4px; }
            QMenu::item:selected { background-color: #313244; }
        """)

        edit_action = QAction("Edit", self)
        edit_action.triggered.connect(lambda: self._edit_media())
        menu.addAction(edit_action)

        if self.is_movie:
            for status in ["want", "watching", "watched"]:
                action = QAction(f"Mark as {status.capitalize()}", self)
                action.setCheckable(True)
                action.setChecked(self.media.status == status)
                action.triggered.connect(lambda checked, s=status: self._change_status(s))
                menu.addAction(action)
        else:
            for status in ["want", "listening", "listened"]:
                action = QAction(f"Mark as {status.capitalize()}", self)
                action.setCheckable(True)
                action.setChecked(self.media.status == status)
                action.triggered.connect(lambda checked, s=status: self._change_status(s))
                menu.addAction(action)

        menu.addSeparator()

        delete_action = QAction("Delete", self)
        delete_action.triggered.connect(lambda: self.media_deleted.emit(self.media.id))
        menu.addAction(delete_action)

        menu.exec(pos)

    def _change_status(self, status: str):
        self.media.status = status
        self.service.update(self.media)
        self._setup_ui()

    def _edit_media(self):
        from ui.components.quick_add import QuickAddDialog
        media_type = "movie" if self.is_movie else "song"
        dialog = QuickAddDialog(media_type, self.media, self)
        if dialog.exec():
            updated = dialog.get_data()
            for key, value in updated.items():
                setattr(self.media, key, value)
            self.service.update(self.media)
            self._setup_ui()


class MediaDetailDialog(QWidget):
    def __init__(self, media, parent=None):
        super().__init__(parent)
        self.media = media
        self.is_movie = isinstance(media, Movie)
        self.setWindowTitle(self.media.title)
        self.setMinimumSize(500, 600)
        self._setup_ui()

    def _setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setStyleSheet("QScrollArea { border: none; background: #1e1e2e; }")

        container = QWidget()
        container_layout = QVBoxLayout(container)
        container_layout.setContentsMargins(24, 24, 24, 24)
        container_layout.setSpacing(16)

        self.poster_label = QLabel()
        self.poster_label.setFixedSize(200, 300)
        self.poster_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.poster_label.setStyleSheet("background-color: #313244; border-radius: 8px;")
        self._load_poster()
        container_layout.addWidget(self.poster_label, 0, Qt.AlignmentFlag.AlignCenter)

        title = QLabel(self.media.title)
        title.setStyleSheet("font-size: 24px; font-weight: 700; color: #cdd6f4;")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        title.setWordWrap(True)
        container_layout.addWidget(title)

        if self.is_movie:
            meta = []
            if self.media.year:
                meta.append(str(self.media.year))
            if self.media.rating > 0:
                meta.append(f"★ {self.media.rating:.1f}/10")
            if meta:
                meta_label = QLabel(" • ".join(meta))
                meta_label.setStyleSheet("color: #a6adc8; font-size: 14px;")
                meta_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
                container_layout.addWidget(meta_label)

        if self.is_movie and self.media.review:
            review_label = QLabel(self.media.review)
            review_label.setStyleSheet("color: #cdd6f4; font-size: 13px; line-height: 1.6;")
            review_label.setWordWrap(True)
            container_layout.addWidget(review_label)
        elif not self.is_movie and self.media.lyrics_snippet:
            lyrics_label = QLabel(self.media.lyrics_snippet)
            lyrics_label.setStyleSheet("color: #cdd6f4; font-size: 13px; line-height: 1.6; font-style: italic;")
            lyrics_label.setWordWrap(True)
            container_layout.addWidget(lyrics_label)

        if self.media.tags:
            tags_text = "  ".join([f"#{t}" for t in self.media.tags])
            tags_label = QLabel(tags_text)
            tags_label.setStyleSheet("color: #89b4fa; font-size: 12px;")
            tags_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
            container_layout.addWidget(tags_label)

        container_layout.addStretch()
        scroll.setWidget(container)
        layout.addWidget(scroll)

    def _load_poster(self):
        path = self.media.poster_path if self.is_movie else self.media.cover_path
        if path:
            pixmap = QPixmap(path)
            if not pixmap.isNull():
                scaled = pixmap.scaled(200, 300, Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation)
                self.poster_label.setPixmap(scaled)
                return

        placeholder = QLabel()
        if self.is_movie:
            placeholder.setText("🎬")
        else:
            placeholder.setText("🎵")
        placeholder.setStyleSheet("font-size: 64px; color: #45475a;")
        placeholder.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.poster_label.clear()
        self.poster_label.setLayout(QVBoxLayout())
        self.poster_label.layout().addWidget(placeholder)


from PySide6.QtWidgets import QScrollArea