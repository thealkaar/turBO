from PySide6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QListWidget, 
                                QListWidgetItem, QTabWidget, QScrollArea, QGridLayout, QComboBox)
from PySide6.QtCore import Qt, Signal, QSize
from PySide6.QtGui import QFont

from core.services import MovieService, SongService
from core.models import Movie, Song
from ui.components.media_card import MediaCard
from ui.components.search_bar import SearchBar
from ui.components.quick_add import QuickAddDialog
from core.metadata import get_tmdb_client, get_lastfm_client


class MediaGridWidget(QWidget):
    item_selected = Signal(object)
    item_deleted = Signal(str)

    def __init__(self, parent=None):
        super().__init__(parent)
        self._setup_ui()

    def _setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(16)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setStyleSheet("""
            QScrollArea { border: none; background: transparent; }
        """)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)

        self.container = QWidget()
        self.grid_layout = QGridLayout(self.container)
        self.grid_layout.setContentsMargins(8, 8, 8, 8)
        self.grid_layout.setSpacing(16)
        self.grid_layout.setAlignment(Qt.AlignmentFlag.AlignTop | Qt.AlignmentFlag.AlignLeft)

        scroll.setWidget(self.container)
        layout.addWidget(scroll, 1)

    def populate(self, items: list):
        while self.grid_layout.count():
            item = self.grid_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()

        for i, item in enumerate(items):
            row, col = divmod(i, 5)
            card = MediaCard(item)
            card.media_clicked.connect(self.item_selected.emit)
            card.media_deleted.connect(self.item_deleted.emit)
            self.grid_layout.addWidget(card, row, col)


class MediaTab(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.movie_svc = MovieService()
        self.song_svc = SongService()
        self.tmdb_client = get_tmdb_client()
        self.lastfm_client = get_lastfm_client()
        self._setup_ui()
        self.refresh()

    def _setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 24, 24, 24)
        layout.setSpacing(16)

        header_layout = QHBoxLayout()
        title = QLabel("Media Library")
        title.setStyleSheet("font-size: 28px; font-weight: 700; color: #cdd6f4;")
        header_layout.addWidget(title)

        header_layout.addStretch()

        self.search_bar = SearchBar("Search movies/songs...")
        self.search_bar.setFixedWidth(300)
        self.search_bar.search_changed.connect(self._on_search)
        header_layout.addWidget(self.search_bar)

        self.tab_widget = QTabWidget()
        self.tab_widget.addTab(QWidget(), "Movies")
        self.tab_widget.addTab(QWidget(), "Songs")
        self.tab_widget.currentChanged.connect(self._on_tab_change)
        header_layout.addWidget(self.tab_widget)

        add_movie_btn = QPushButton("+ Movie")
        add_movie_btn.setObjectName("primaryButton")
        add_movie_btn.clicked.connect(lambda: self._add_media("movie"))
        header_layout.addWidget(add_movie_btn)

        add_song_btn = QPushButton("+ Song")
        add_song_btn.setObjectName("primaryButton")
        add_song_btn.clicked.connect(lambda: self._add_media("song"))
        header_layout.addWidget(add_song_btn)

        layout.addLayout(header_layout)

        self.movie_grid = MediaGridWidget()
        self.movie_grid.item_selected.connect(self._show_detail)
        self.movie_grid.item_deleted.connect(lambda: self.refresh())

        self.song_grid = MediaGridWidget()
        self.song_grid.item_selected.connect(self._show_detail)
        self.song_grid.item_deleted.connect(lambda: self.refresh())

        movie_tab = self.tab_widget.widget(0)
        movie_layout = QVBoxLayout(movie_tab)
        movie_layout.setContentsMargins(0, 0, 0, 0)
        movie_layout.addWidget(self.movie_grid)

        song_tab = self.tab_widget.widget(1)
        song_layout = QVBoxLayout(song_tab)
        song_layout.setContentsMargins(0, 0, 0, 0)
        song_layout.addWidget(self.song_grid)

    def _on_tab_change(self, index: int):
        self.refresh()

    def _on_search(self, query: str):
        self.refresh(query)

    def _add_media(self, media_type: str):
        from ui.components.quick_add import QuickAddDialog
        dialog = QuickAddDialog(media_type, parent=self)
        if dialog.exec():
            data = dialog.get_data()
            if media_type == "movie":
                from core.models import Movie
                movie = Movie(**data)
                self.movie_svc.create(movie)
            else:
                from core.models import Song
                song = Song(**data)
                self.song_svc.create(song)
            self.refresh()

    def _show_detail(self, media):
        from ui.components.media_card import MediaDetailDialog
        dialog = MediaDetailDialog(media, self)
        dialog.exec()

    def refresh(self, query: str = ""):
        current_tab = self.tab_widget.currentIndex()

        if current_tab == 0:
            if query:
                items = self.movie_svc.search(query)
            else:
                items = self.movie_svc.get_all(order_by="created_at DESC")
            self.movie_grid.populate(items)
        else:
            if query:
                items = self.song_svc.search(query)
            else:
                items = self.song_svc.get_all(order_by="created_at DESC")
            self.song_grid.populate(items)