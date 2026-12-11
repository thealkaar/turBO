from typing import Optional, List, Dict, Any
from datetime import datetime, timedelta
import json

from core.database import get_database
from core.models import Task, Note, Goal, Movie, Song, Shayri, JournalEntry


class BaseService:
    def __init__(self, table: str, model_class):
        self.table = table
        self.model_class = model_class
        self.db = get_database()

    def _row_to_model(self, row: dict):
        return self.model_class.from_row(row)

    def create(self, model) -> str:
        self.db.insert(self.table, model.to_dict())
        return model.id

    def get(self, id: str):
        row = self.db.fetchone(f"SELECT * FROM {self.table} WHERE id = ?", (id,))
        return self._row_to_model(row) if row else None

    def get_all(self, where: str = "", params: tuple = (), order_by: str = "") -> List:
        query = f"SELECT * FROM {self.table}"
        if where:
            query += f" WHERE {where}"
        if order_by:
            query += f" ORDER BY {order_by}"
        rows = self.db.fetchall(query, params)
        return [self._row_to_model(r) for r in rows]

    def update(self, model) -> bool:
        data = model.to_dict()
        id_val = data.pop('id')
        return self.db.update(self.table, data, "id = ?", (id_val,)) > 0

    def delete(self, id: str) -> bool:
        return self.db.delete(self.table, "id = ?", (id,)) > 0

    def count(self, where: str = "", params: tuple = ()) -> int:
        query = f"SELECT COUNT(*) as c FROM {self.table}"
        if where:
            query += f" WHERE {where}"
        row = self.db.fetchone(query, params)
        return row['c'] if row else 0


class TaskService(BaseService):
    def __init__(self):
        super().__init__("tasks", Task)

    def get_by_status(self, status: str) -> List[Task]:
        return self.get_all("status = ?", (status,), "priority DESC, due_date ASC")

    def get_today_tasks(self) -> List[Task]:
        today = datetime.now().date().isoformat()
        return self.get_all("(due_date = ? OR due_date IS NULL) AND status != 'done'", (today,), "priority DESC")

    def get_upcoming(self, days: int = 7) -> List[Task]:
        today = datetime.now().date()
        end = today + timedelta(days=days)
        return self.get_all(
            "due_date BETWEEN ? AND ? AND status != 'done'",
            (today.isoformat(), end.isoformat()),
            "due_date, priority DESC"
        )

    def get_overdue(self) -> List[Task]:
        today = datetime.now().date().isoformat()
        return self.get_all("due_date < ? AND status != 'done'", (today,), "due_date")

    def get_pending_reminders(self) -> List[Task]:
        now = datetime.now().isoformat()
        return self.get_all("reminder_at <= ? AND reminder_at IS NOT NULL AND status != 'done'", (now,))

    def search(self, query: str) -> List[Task]:
        return self.get_all(
            "(title LIKE ? OR description LIKE ?) AND status != 'done'",
            (f"%{query}%", f"%{query}%"),
            "priority DESC"
        )

    def toggle_complete(self, id: str) -> Optional[Task]:
        task = self.get(id)
        if task:
            task.status = 'done' if task.status != 'done' else 'todo'
            task.completed_at = datetime.now().isoformat() if task.status == 'done' else None
            self.update(task)
        return task


class NoteService(BaseService):
    def __init__(self):
        super().__init__("notes", Note)

    def get_favorites(self) -> List[Note]:
        return self.get_all("is_favorite = 1", order_by="updated_at DESC")

    def get_by_tag(self, tag: str) -> List[Note]:
        return self.get_all("tags LIKE ?", (f"%{tag}%",), "updated_at DESC")

    def search(self, query: str) -> List[Note]:
        return self.get_all(
            "(title LIKE ? OR content LIKE ?)",
            (f"%{query}%", f"%{query}%"),
            "updated_at DESC"
        )

    def toggle_favorite(self, id: str) -> Optional[Note]:
        note = self.get(id)
        if note:
            note.is_favorite = not note.is_favorite
            note.updated_at = datetime.now().isoformat()
            self.update(note)
        return note


class GoalService(BaseService):
    def __init__(self):
        super().__init__("goals", Goal)

    def get_active(self) -> List[Goal]:
        return self.get_all("progress < 100", order_by="target_date ASC")

    def get_completed(self) -> List[Goal]:
        return self.get_all("progress >= 100", order_by="target_date DESC")

    def update_progress(self, id: str, progress: float) -> Optional[Goal]:
        goal = self.get(id)
        if goal:
            goal.progress = max(0, min(100, progress))
            self.update(goal)
        return goal


class MovieService(BaseService):
    def __init__(self):
        super().__init__("movies", Movie)

    def get_by_status(self, status: str) -> List[Movie]:
        return self.get_all("status = ?", (status,), "created_at DESC")

    def search(self, query: str) -> List[Movie]:
        return self.get_all("(title LIKE ? OR review LIKE ?)", (f"%{query}%", f"%{query}%"), "created_at DESC")


class SongService(BaseService):
    def __init__(self):
        super().__init__("songs", Song)

    def get_by_status(self, status: str) -> List[Song]:
        return self.get_all("status = ?", (status,), "created_at DESC")

    def get_by_artist(self, artist: str) -> List[Song]:
        return self.get_all("artist LIKE ?", (f"%{artist}%",), "created_at DESC")

    def search(self, query: str) -> List[Song]:
        return self.get_all("(title LIKE ? OR artist LIKE ? OR album LIKE ?)",
                           (f"%{query}%", f"%{query}%", f"%{query}%"), "created_at DESC")


class ShayriService(BaseService):
    def __init__(self):
        super().__init__("shayri", Shayri)

    def get_favorites(self) -> List[Shayri]:
        return self.get_all("is_favorite = 1", order_by="created_at DESC")

    def get_by_mood(self, mood: str) -> List[Shayri]:
        return self.get_all("mood = ?", (mood,), "created_at DESC")

    def get_random(self) -> Optional[Shayri]:
        row = self.db.fetchone("SELECT * FROM shayri ORDER BY RANDOM() LIMIT 1")
        return self._row_to_model(row) if row else None

    def search(self, query: str) -> List[Shayri]:
        return self.get_all("(content LIKE ? OR tags LIKE ?)", (f"%{query}%", f"%{query}%"), "created_at DESC")

    def toggle_favorite(self, id: str) -> Optional[Shayri]:
        shayri = self.get(id)
        if shayri:
            shayri.is_favorite = not shayri.is_favorite
            self.update(shayri)
        return shayri


class JournalService(BaseService):
    def __init__(self):
        super().__init__("journal", JournalEntry)

    def get_by_date(self, date: str) -> Optional[JournalEntry]:
        row = self.db.fetchone("SELECT * FROM journal WHERE date = ?", (date,))
        return self._row_to_model(row) if row else None

    def get_range(self, start: str, end: str) -> List[JournalEntry]:
        return self.get_all("date BETWEEN ? AND ?", (start, end), "date DESC")

    def get_by_mood(self, mood: str) -> List[JournalEntry]:
        return self.get_all("mood = ?", (mood,), "date DESC")

    def search(self, query: str) -> List[JournalEntry]:
        return self.get_all("(content LIKE ? OR tags LIKE ?)", (f"%{query}%", f"%{query}%"), "date DESC")


class DashboardService:
    def __init__(self):
        self.task_svc = TaskService()
        self.goal_svc = GoalService()
        self.shayri_svc = ShayriService()
        self.note_svc = NoteService()

    def get_stats(self) -> Dict[str, Any]:
        return {
            'tasks_todo': self.task_svc.count("status = 'todo'"),
            'tasks_doing': self.task_svc.count("status = 'doing'"),
            'tasks_done': self.task_svc.count("status = 'done'"),
            'tasks_overdue': len(self.task_svc.get_overdue()),
            'goals_active': self.goal_svc.count("progress < 100"),
            'goals_completed': self.goal_svc.count("progress >= 100"),
            'notes_total': self.note_svc.count(),
            'notes_favorites': self.note_svc.count("is_favorite = 1"),
            'shayri_total': self.shayri_svc.count(),
            'shayri_favorites': self.shayri_svc.count("is_favorite = 1"),
        }

    def get_widget_data(self) -> Dict[str, Any]:
        tasks = self.task_svc.get_today_tasks()[:3]
        goals = self.goal_svc.get_active()[:1]
        random_shayri = self.shayri_svc.get_random()
        random_note = self.note_svc.get_all(order_by="RANDOM() LIMIT 1")
        return {
            'tasks': tasks,
            'goal': goals[0] if goals else None,
            'shayri': random_shayri,
            'note': random_note[0] if random_note else None,
        }