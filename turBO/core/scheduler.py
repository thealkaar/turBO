from datetime import datetime
from typing import Callable, Optional
import threading
import time

from PySide6.QtCore import QThread, QTimer, Signal, QObject
from PySide6.QtWidgets import QApplication

from core.database import get_database
from core.services import TaskService


class ReminderScheduler(QObject):
    reminder_triggered = Signal(dict)
    check_completed = Signal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self.db = get_database()
        self.task_svc = TaskService()
        self._running = False
        self._timer = QTimer()
        self._timer.timeout.connect(self.check_reminders)
        self._timer.setInterval(60000)

        self._enabled = self.db.get_setting("reminders.enabled", True)
        self._default_time = self.db.get_setting("reminders.default_time", "09:00")
        self._sound = self.db.get_setting("reminders.sound", True)

    def start(self):
        if not self._running:
            self._running = True
            self._timer.start()
            self.check_reminders()

    def stop(self):
        self._running = False
        self._timer.stop()

    def set_enabled(self, enabled: bool):
        self._enabled = enabled
        self.db.set_setting("reminders.enabled", enabled)

    def set_default_time(self, time_str: str):
        self._default_time = time_str
        self.db.set_setting("reminders.default_time", time_str)

    def set_sound(self, sound: bool):
        self._sound = sound
        self.db.set_setting("reminders.sound", sound)

    def check_reminders(self):
        if not self._enabled:
            return

        now = datetime.now()
        current_time = now.strftime("%H:%M")

        tasks = self.task_svc.get_pending_reminders()
        for task in tasks:
            if task.reminder_at:
                reminder_dt = datetime.fromisoformat(task.reminder_at)
                if reminder_dt <= now:
                    self._trigger_reminder(task)
            elif task.due_date and task.due_date == now.date().isoformat():
                if current_time >= self._default_time:
                    self._trigger_reminder(task)

        self.check_completed.emit()

    def _trigger_reminder(self, task):
        reminder_data = {
            'id': task.id,
            'title': task.title,
            'type': 'task',
            'message': f"Task due: {task.title}",
            'sound': self._sound
        }
        self.reminder_triggered.emit(reminder_data)

        task.reminder_at = None
        self.task_svc.update(task)


class ToastNotifier:
    def __init__(self):
        self._toaster = None
        self._init_toaster()

    def _init_toaster(self):
        try:
            from windows_toasts import Toast, WindowsToaster
            self._toaster = WindowsToaster("turBO")
        except ImportError:
            self._toaster = None

    def show(self, title: str, message: str, sound: bool = True):
        if not self._toaster:
            return

        try:
            toast = Toast()
            toast.text_fields = [title, message]
            if sound:
                toast.audio = toast.Audio.Default
            self._toaster.show_toast(toast)
        except Exception:
            pass


class BackgroundJobRunner(QThread):
    job_finished = Signal(object)
    job_error = Signal(str)

    def __init__(self, func: Callable, *args, **kwargs):
        super().__init__()
        self.func = func
        self.args = args
        self.kwargs = kwargs

    def run(self):
        try:
            result = self.func(*self.args, **self.kwargs)
            self.job_finished.emit(result)
        except Exception as e:
            self.job_error.emit(str(e))


def run_in_background(func: Callable, *args, on_finished: Callable = None, on_error: Callable = None, **kwargs) -> BackgroundJobRunner:
    runner = BackgroundJobRunner(func, *args, **kwargs)
    if on_finished:
        runner.job_finished.connect(on_finished)
    if on_error:
        runner.job_error.connect(on_error)
    runner.start()
    return runner