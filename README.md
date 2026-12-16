# HourJournal

A lightweight desktop app for logging what you did each hour of the day. Built with Python, Tkinter, and SQLite, with no external dependencies or cloud sync.

## Features

- **Hourly journal view:** 24-hour list with a fill-in-the-blank text box per hour, highlighted current-hour card, and debounced auto-save.
- **Tags and ratings:** One-click activity tags (`Deep Work`, `Work`, `Learn`, `Meeting`, `Break`, `Fitness`, `Distracted`) and a 1–5 star rating for each hour.
- **Calendar view:** Monthly grid showing how many hours were logged each day and your current daily streak. Click any date to open that day's entries.
- **Daily score and export:** Tracks hours logged out of 24 and exports any day to a Markdown table under `exports/`.
- **Always on top:** Pin button keeps the window above other apps while you work.

## Requirements

- Python 3.x with `tkinter` and `sqlite3` (included in standard Windows Python installers; no `pip install` needed).
- Windows 10 or 11 (for DPI scaling, `AppUserModelID`, and taskbar pinning).

## Running

Clone the repository and launch the app directly:

```bash
git clone https://github.com/coolbros/hour-journal.git
cd hour-journal
python app.py
```

To run without a console window on Windows, use `pythonw`:

```powershell
pythonw app.py
```

If you want console output for troubleshooting, run `Debug_HourJournal.bat`.

## Pinning to the Windows Taskbar

1. Open the project folder in File Explorer.
2. Right-click `HourJournal.lnk` and choose **Pin to taskbar** (on Windows 11, click **Show more options** first).

> Note: `HourJournal.lnk`, `Launch_HourJournal.bat`, `Launch_HourJournal.vbs`, and `setup_shortcuts.ps1` reference the default installation path (`C:\Users\Agastya\Downloads\HourJournal`). Update the paths in `setup_shortcuts.ps1` and re-run it if you clone the repo elsewhere.

## Keyboard Shortcuts

| Shortcut | Action |
| :--- | :--- |
| `Ctrl + J` | Scroll to the current hour |
| `Ctrl + Left` | Previous day |
| `Ctrl + Right` | Next day |
| `Ctrl + T` | Jump to today |
| `Alt + Left` or `Esc` | Switch between Day view and Calendar view |

## Project Structure

```text
HourJournal/
├── app.py                  # Main Tkinter UI and application state
├── db.py                   # SQLite schema and queries
├── assets/
│   ├── app.ico             # Windows taskbar/shortcut icon
│   └── app.png             # Window icon
├── setup_shortcuts.ps1     # Creates Windows shortcuts
├── Launch_HourJournal.vbs  # Silent launcher (no console window)
├── Launch_HourJournal.bat  # Batch launcher
└── Debug_HourJournal.bat   # Launches with console output attached
```

Your entries are stored locally in `journal.db`, and exported summaries are written to `exports/`. Both are listed in `.gitignore` so personal logs stay local.
