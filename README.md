# 🚀 turBO - Personal Life Manager

> Your complete personal productivity hub for tasks, notes, goals, journaling, media tracking, shayri, and daily life management.

<p align="center">
  <img width="1492" height="1017" alt="image" src="https://github.com/user-attachments/assets/cc0b9068-3e0c-42e2-8c08-1199aa3d9ae0" />

</p>

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.10+-blue.svg" />
  <img src="https://img.shields.io/badge/Platform-Windows%2010%2F11-success.svg" />
  <img src="https://img.shields.io/badge/GUI-PySide6-green.svg" />
  <img src="https://img.shields.io/badge/Database-SQLite-orange.svg" />
  <img src="https://img.shields.io/badge/License-Personal%20Use-red.svg" />
</p>

---
<p align="center">
<img width="1915" height="970" alt="image" src="https://github.com/user-attachments/assets/64fedaa7-1c69-4076-9822-4d2ccd9ccc48" />

</p>
 
## ✨ Overview
 
**turBO** is an all-in-one desktop application designed to organize every part of your life in a single place.
 
Whether you're managing tasks, tracking goals, maintaining journals, collecting shayri, organizing notes, or building your watch/listen lists, turBO keeps everything synchronized in a clean and distraction-free experience.
 
The application runs quietly in the system tray while providing a persistent desktop widget for instant access to important information.
 
---
 
# 🎯 Core Features
 
## ✅ Task Management
 
Powerful productivity system with:
 
- Kanban Board (Todo → Doing → Done)
- Traditional List View
- Priorities & Categories
- Due Dates
- Recurring Tasks
- Smart Reminders
- Search & Filters
 
---
 
## 📝 Notes
 
Markdown-powered note taking.
 
### Features
 
- Live Markdown Preview
- Rich Text Formatting
- Tags & Categories
- Favorites
- Fast Search
- Local Storage
 
---
 
## 🎯 Goals
 
Track your personal and professional ambitions.
 
### Includes
 
- Progress Tracking
- Milestone Management
- Deadlines
- Categories
- Visual Progress Indicators
 
---
 
## 🎬 Movies Library
 
Keep your watchlist organized.
 
### Features
 
- Watch Status Tracking
- Personal Ratings
- Reviews & Notes
- Poster Downloads
- TMDB Integration
- Metadata Auto-Fetch
 
---
 
## 🎵 Music Library
 
Manage songs and albums you love.
 
### Features
 
- Listening Wishlist
- Ratings
- Album Art
- Artist Metadata
- Last.fm Integration
 
---
 
## ✍️ Shayri Collection
 
A dedicated place for poetry and emotions.
 
### Organize By
 
- Mood
- Language
- Tags
- Favorites
- Collections
 
---
 
## 📔 Journal
 
Capture your daily thoughts.
 
### Features
 
- Daily Entries
- Mood Tracking
- Calendar Navigation
- Private Entries
- Search History
- Personal Reflection Space
 
---
 
## 🖥️ Desktop Widget
 
Always stay updated without opening the app.
 
### Shows
 
- Upcoming Tasks
- Goal Progress
- Productivity Stats
- Daily Inspiration
 
### Widget Features
 
- Always on Top
- Frameless Design
- Draggable
- Lightweight
- Click Through When Unfocused
 
---
 
## 🔔 Smart Reminders
 
Never miss what matters.
 
Receive native Windows notifications for:
 
- Due Tasks
- Goal Milestones
- Custom Reminders
- Recurring Events
 
---
 
## 🖱️ System Tray Integration
 
Quick access from anywhere.
 
### Tray Actions
 
- Create Task
- Create Note
- Toggle Widget
- Open Dashboard
- Exit Application
 
---
 
## 🔄 Backup & Portability
 
Your data remains fully under your control.
 
### Features
 
- Automatic JSON Backups
- Import / Export
- Portable Installation
- Offline First
 
Move to a new laptop by simply copying one folder.
 
---
 
# 📸 Screenshots
 
> Add screenshots after implementation.
 
| Dashboard | Tasks |
|-----------|--------|
| Screenshot | Screenshot |
 
| Notes | Widget |
|--------|---------|
| Screenshot | Screenshot |
 
---
 
# 🏗️ Architecture
 
```text
turBO/
├── main.py
├── config.json
├── requirements.txt
├── build.py
│
├── core/
│   ├── database.py
│   ├── models.py
│   ├── services.py
│   ├── metadata.py
│   └── scheduler.py
│
├── ui/
│   ├── main_window.py
│   ├── widget_overlay.py
│   ├── tray_popup.py
│   ├── system_tray.py
│   ├── styles.py
│   ├── components/
│   └── tabs/
│
├── resources/
│   ├── icons/
│   └── fonts/
│
└── data/
```
 
---
 
# ⚡ Quick Start
 
## Prerequisites
 
- Python 3.10+
- Windows 10 / 11
 
---
 
## Installation
 
```bash
git clone https://github.com/yourusername/turBO.git
 
cd turBO
 
pip install -r requirements.txt
```
 
---
 
## Run Application
 
```bash
python main.py
```
 
---
 
# 🔑 Optional API Keys
 
## TMDB
 
Used for:
 
- Movie Posters
- Movie Metadata
- Ratings
 
Get Free API Key:
 
https://www.themoviedb.org/settings/api
 
---
 
## Last.fm
 
Used for:
 
- Album Artwork
- Song Information
- Artist Metadata
 
Get Free API Key:
 
https://www.last.fm/api/account/create
 
---
 
# 📦 Build Executable
 
Install PyInstaller:
 
```bash
pip install pyinstaller
```
 
Build:
 
```bash
python build.py
```
 
Output:
 
```text
dist/
└── turBO.exe
```
 
---
 
# 📂 Data Storage
 
All application data remains local.
 
```text
turBO/
├── turbo.exe
├── data/
│   ├── turbo.db
│   ├── backups/
│   └── media_cache/
│
└── config.json
```
 
---
 
# ⌨️ Keyboard Shortcuts
 
| Shortcut | Action |
|-----------|----------|
| Ctrl + N | New Task |
| Ctrl + Shift + N | New Note |
| Escape | Close Dialog / Clear Search |
| Tab | Navigate Tabs |
 
---
 
# 🧪 Development
 
## Start Development Mode
 
```bash
python main.py
```
 
---
 
## Run Tests
 
```bash
pytest tests/
```
 
---
 
## Linting
 
```bash
ruff check .
```
 
---
 
## Formatting
 
```bash
black .
```
 
---
 
# 🔧 Troubleshooting
 
## Widget Not Showing
 
- Enable **Show Widget on Startup**
- Right Click Tray Icon → Toggle Widget
 
### Reminders Not Working
 
- Enable reminders in Settings
- Verify Windows notifications are enabled
 
### Auto-Fetch Failing
 
- Check API keys
- Verify internet connection
 
### App Doesn't Start
 
- Delete `config.json`
- Restore database from backups
 
---
 
# 🛠️ Tech Stack
 
### Frontend
 
- PySide6 (Qt for Python)
 
### Backend
 
- Python
 
### Database
 
- SQLite
 
### Services
 
- TMDB API
- Last.fm API
- MusicBrainz
 
### Libraries
 
- markdown-it-py
- requests
- Pillow
- windows-toasts
 
---
 
# 🌟 Why turBO?
 
Most productivity apps focus on only one aspect of life.
 
**turBO combines:**
 
✅ Tasks  
✅ Notes  
✅ Goals  
✅ Journal  
✅ Movies  
✅ Music  
✅ Shayri  
✅ Reminders  
✅ Desktop Widget  
 
into a single lightweight desktop application that works offline and keeps your data completely under your control.
 
---
 
# 🤝 Contributing
 
Contributions, feature requests, and suggestions are welcome.
 
1. Fork the repository
2. Create your feature branch
3. Commit your changes
4. Open a Pull Request
 
---
 
# 📜 License
 
Personal Use Only.
 
Built using:
 
- PySide6
- SQLite
- markdown-it-py
- Pillow
- Requests
 
---
 
# ❤️ Credits
 
- TMDB
- Last.fm
- MusicBrainz
- Qt for Python (PySide6)
- Catppuccin Color Palette
 
---
 
<p align="center">
  Made with ❤️ to organize every part of life in one place.
</p>


---

## 🔔 Smart Reminders

Never miss
