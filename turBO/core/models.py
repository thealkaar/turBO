from dataclasses import dataclass, field, asdict
from datetime import datetime
from typing import Optional
import json
import uuid


def now_iso() -> str:
    return datetime.now().isoformat()


def new_id() -> str:
    return str(uuid.uuid4())


@dataclass
class Task:
    id: str = field(default_factory=new_id)
    title: str = ""
    description: str = ""
    status: str = "todo"
    priority: int = 0
    due_date: Optional[str] = None
    tags: list = field(default_factory=list)
    created_at: str = field(default_factory=now_iso)
    completed_at: Optional[str] = None
    reminder_at: Optional[str] = None
    is_recurring: bool = False
    recurrence_rule: Optional[str] = None

    def to_dict(self) -> dict:
        d = asdict(self)
        d['tags'] = json.dumps(self.tags)
        return d

    @staticmethod
    def from_row(row: dict) -> 'Task':
        return Task(
            id=row['id'],
            title=row['title'],
            description=row['description'] or '',
            status=row['status'],
            priority=row['priority'],
            due_date=row['due_date'],
            tags=json.loads(row['tags']) if row['tags'] else [],
            created_at=row['created_at'],
            completed_at=row['completed_at'],
            reminder_at=row['reminder_at'],
            is_recurring=bool(row['is_recurring']),
            recurrence_rule=row['recurrence_rule']
        )


@dataclass
class Note:
    id: str = field(default_factory=new_id)
    title: str = ""
    content: str = ""
    tags: list = field(default_factory=list)
    is_favorite: bool = False
    created_at: str = field(default_factory=now_iso)
    updated_at: str = field(default_factory=now_iso)

    def to_dict(self) -> dict:
        d = asdict(self)
        d['tags'] = json.dumps(self.tags)
        d['is_favorite'] = int(self.is_favorite)
        return d

    @staticmethod
    def from_row(row: dict) -> 'Note':
        return Note(
            id=row['id'],
            title=row['title'],
            content=row['content'] or '',
            tags=json.loads(row['tags']) if row['tags'] else [],
            is_favorite=bool(row['is_favorite']),
            created_at=row['created_at'],
            updated_at=row['updated_at']
        )


@dataclass
class Goal:
    id: str = field(default_factory=new_id)
    title: str = ""
    description: str = ""
    target_date: Optional[str] = None
    progress: float = 0.0
    category: str = ""
    milestones: list = field(default_factory=list)
    created_at: str = field(default_factory=now_iso)

    def to_dict(self) -> dict:
        d = asdict(self)
        d['milestones'] = json.dumps(self.milestones)
        return d

    @staticmethod
    def from_row(row: dict) -> 'Goal':
        return Goal(
            id=row['id'],
            title=row['title'],
            description=row['description'] or '',
            target_date=row['target_date'],
            progress=row['progress'],
            category=row['category'] or '',
            milestones=json.loads(row['milestones']) if row['milestones'] else [],
            created_at=row['created_at']
        )


@dataclass
class Movie:
    id: str = field(default_factory=new_id)
    title: str = ""
    year: Optional[int] = None
    tmdb_id: Optional[int] = None
    rating: float = 0.0
    status: str = "want"
    review: str = ""
    tags: list = field(default_factory=list)
    poster_path: Optional[str] = None
    created_at: str = field(default_factory=now_iso)

    def to_dict(self) -> dict:
        d = asdict(self)
        d['tags'] = json.dumps(self.tags)
        return d

    @staticmethod
    def from_row(row: dict) -> 'Movie':
        return Movie(
            id=row['id'],
            title=row['title'],
            year=row['year'],
            tmdb_id=row['tmdb_id'],
            rating=row['rating'],
            status=row['status'],
            review=row['review'] or '',
            tags=json.loads(row['tags']) if row['tags'] else [],
            poster_path=row['poster_path'],
            created_at=row['created_at']
        )


@dataclass
class Song:
    id: str = field(default_factory=new_id)
    title: str = ""
    artist: str = ""
    album: str = ""
    genre: str = ""
    rating: float = 0.0
    status: str = "want"
    lyrics_snippet: str = ""
    lastfm_mbid: Optional[str] = None
    cover_path: Optional[str] = None
    created_at: str = field(default_factory=now_iso)

    def to_dict(self) -> dict:
        return asdict(self)

    @staticmethod
    def from_row(row: dict) -> 'Song':
        return Song(
            id=row['id'],
            title=row['title'],
            artist=row['artist'] or '',
            album=row['album'] or '',
            genre=row['genre'] or '',
            rating=row['rating'],
            status=row['status'],
            lyrics_snippet=row['lyrics_snippet'] or '',
            lastfm_mbid=row['lastfm_mbid'],
            cover_path=row['cover_path'],
            created_at=row['created_at']
        )


@dataclass
class Shayri:
    id: str = field(default_factory=new_id)
    content: str = ""
    language: str = ""
    mood: str = ""
    tags: list = field(default_factory=list)
    is_favorite: bool = False
    created_at: str = field(default_factory=now_iso)

    def to_dict(self) -> dict:
        d = asdict(self)
        d['tags'] = json.dumps(self.tags)
        d['is_favorite'] = int(self.is_favorite)
        return d

    @staticmethod
    def from_row(row: dict) -> 'Shayri':
        return Shayri(
            id=row['id'],
            content=row['content'],
            language=row['language'] or '',
            mood=row['mood'] or '',
            tags=json.loads(row['tags']) if row['tags'] else [],
            is_favorite=bool(row['is_favorite']),
            created_at=row['created_at']
        )


@dataclass
class JournalEntry:
    id: str = field(default_factory=new_id)
    date: str = ""
    content: str = ""
    mood: str = ""
    tags: list = field(default_factory=list)
    is_private: bool = False
    created_at: str = field(default_factory=now_iso)

    def to_dict(self) -> dict:
        d = asdict(self)
        d['tags'] = json.dumps(self.tags)
        d['is_private'] = int(self.is_private)
        return d

    @staticmethod
    def from_row(row: dict) -> 'JournalEntry':
        return JournalEntry(
            id=row['id'],
            date=row['date'],
            content=row['content'] or '',
            mood=row['mood'] or '',
            tags=json.loads(row['tags']) if row['tags'] else [],
            is_private=bool(row['is_private']),
            created_at=row['created_at']
        )