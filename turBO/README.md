# turBO - Personal Life Manager

A comprehensive desktop application for managing your entire personal life: tasks, notes, goals, media library, shayri, journal, and more. Runs as a background tray app with a persistent desktop widget.

## Features

- **Tasks** - Kanban board (Todo/Doing/Done) + list view, priorities, due dates, recurring tasks, reminders
- **Notes** - Markdown editor with live preview, tags, favorites, full-text search
- **Goals** - Progress tracking, milestones, deadlines, categories
- **Movies & Songs** - Track what you want to watch/listen, ratings, reviews, auto-fetch posters/metadata from TMDB/Last.fm
- **Shayri** - Write and organize shayri/quotes with mood tags, language, favorites
- **Journal** - Daily entries with mood tracking, tags, private entries, calendar navigation
- **Desktop Widget** - Always-on-top, frameless, draggable, click-through when unfocused, shows next tasks, goal progress, daily inspiration
- **System Tray** - Quick access popup for rapid task/note creation
- **Reminders** - Windows toast notifications for due tasks, goal milestones, custom reminders
- **Auto-start** - Optional Windows startup integration
- **Backup/Export** - Auto JSON backups, manual export/import, portable data folder

## Quick Start

### Prerequisites

- Python 3.10+
- Windows 10/11

### Installation

```bash
cd turBO
pip install -r requirements.txt
```

### API Keys (Optional - for auto-fetch)

1. **TMDB** (movie posters/metadata): 
   - Go to https://www.themoviedb.org/settings/api
   - Create free account → Request API key
   - Paste in Settings → API Keys

2. **Last.fm** (song metadata/album art):
   - Go to https://www.last.fm/api/account/create
   - Create free account → Get API key
   - Paste in Settings → API Keys

### Run

```bash
python main.py
```

### Build Executable

```bash
pip install pyinstaller
python build.py
```

Output: `dist/turBO.exe` - single portable executable.

Copy the entire `turBO` folder (with `data/` subfolder) to any Windows machine to transfer all your data.

## Data Portability

All data lives in the `data/` folder next to the executable:
```
turBO/
├── turbo.exe
├── data/
│   ├── turbo.db          # SQLite database
│   ├── backups/          # Auto JSON backups
│   └── media_cache/      # Downloaded posters/album art
└── config.json           # Settings
```

To move to another laptop: copy the entire folder.

## Keyboard Shortcuts

| Shortcut | Action |
|----------|--------|
| `Ctrl+N` | New task (in Tasks tab) |
| `Ctrl+Shift+N` | New note (in Notes tab) |
| `Escape` | Clear search / close dialogs |
| `Tab` | Navigate between tabs |

## Project Structure

```
turBO/
├── main.py                 # Entry point
├── config.json             # Settings (created on first run)
├── requirements.txt        # Python dependencies
├── build.py                # PyInstaller build script
├── core/
│   ├── database.py         # SQLite connection & migrations
│   ├── models.py           # Dataclasses (Task, Note, Goal, etc.)
│   ├── services.py         # Business logic (CRUD, search, filters)
│   ├── metadata.py         # TMDB/Last.fm API clients
│   └── scheduler.py        # Reminder checker, background jobs
├── ui/
│   ├── main_window.py      # Main app window with tabs
│   ├── widget_overlay.py   # Desktop widget (frameless, always-on-top)
│   ├── tray_popup.py       # System tray quick-access popup
│   ├── system_tray.py      # System tray icon & menu
│   ├── styles.py           # Dark/Light QSS themes
│   ├── components/         # Reusable UI components
│   └── tabs/               # Tab implementations
├── resources/
│   ├── icons/
│   └── fonts/
└── data/                   # Created at runtime
```

## Development

### Run in Dev Mode

```bash
python main.py
```

### Run Tests

```bash
pytest tests/
```

### Code Style

```bash
ruff check .
black .
```

## Troubleshooting

### Widget not showing
- Check Settings → Desktop Widget → "Show widget on startup"
- Right-click tray icon → "Toggle Widget"

### Reminders not working
- Check Settings → Reminders → "Enable reminders"
- Ensure Windows notifications are enabled for the app

### Auto-fetch not working
- Verify API keys in Settings → API Keys
- Check internet connection

### App won't start
- Delete `config.json` to reset settings
- Check `data/turbo.db` isn't corrupted (restore from `data/backups/`)

## License

Personal use only. Built with PySide6 (LGPL), markdown-it-py, requests, Pillow, windows-toasts.

## Credits

- TMDB API for movie data
- Last.fm API for music data
- MusicBrainz for additional music metadata
- PySide6 (Qt for Python)
- Catppuccin color palette inspiration