# HourJournal — Hourly Accountability Tracker

**HourJournal** is a sleek, distraction-free desktop application designed to help you stay accountable hour by hour throughout the day. It combines a 24-hour fill-in-the-blank progress journal with a monthly calendar view and productivity heatmaps.

---

## 🚀 How to Pin to Windows Taskbar

1. Open the folder: `C:\Users\Agastya\Downloads\HourJournal`
2. You will see **`HourJournal.lnk`** (the shortcut with the custom indigo clock icon).
3. **Right-click `HourJournal.lnk`**:
   - On **Windows 11**: Click **"Show more options"** ➔ **"Pin to taskbar"**.
   - On **Windows 10**: Click **"Pin to taskbar"** directly.
4. That's it! HourJournal is now pinned to your Windows taskbar with its custom icon. Clicking it launches the app silently with no command prompt window.

---

## ✨ Key Features

- **Hour-Wise Fill-in-the-Blank**:
  - Each hour has its own card with time badge (e.g. `09:00 AM ➔ 10:00 AM`).
  - Auto-highlights the **⚡ CURRENT HOUR** with an indigo glow so you always know where you are.
  - Multi-line progress text input with seamless debounced **auto-save** as you type.
- **Accountability Tags**:
  - Quick 1-click tags: `🎯 Deep Work`, `💼 Work`, `📚 Learn`, `👥 Meeting`, `☕ Break`, `🏃 Fitness`, `⚠️ Distracted`.
- **1–5 Star Rating**:
  - Rate your energy, focus, or productivity for every hour (`★ ★ ★ ★ ★`).
- **Calendar & Heatmap View**:
  - Press the **`📅 Calendar View`** button (or press `Alt + Left` / `Esc`) to switch to a monthly calendar.
  - Shows your **Daily Streak** (🔥) and total hours logged this month.
  - Days are color-coded with green/cyan activity heatmaps based on logged hours.
  - **Click any date** in the calendar to jump straight into that day's hour journal.
- **⚡ Jump to Now**:
  - Automatically scrolls to the current hour so you don't need to manually scroll.
- **📌 Pin on Top**:
  - Float the app above your IDE or browser windows while working.
- **📑 Markdown Export**:
  - Export your day's accomplishments into a clean Markdown table in the `exports/` folder.
- **Offline & Private**:
  - Stored in a local SQLite database (`journal.db`). Zero cloud lag, completely private.

---

## ⌨️ Keyboard Shortcuts

| Shortcut | Action |
| :--- | :--- |
| `Ctrl + J` | ⚡ Jump to current hour |
| `Ctrl + Left` | ◀ Previous day |
| `Ctrl + Right` | ▶ Next day |
| `Ctrl + T` | Jump to Today |
| `Alt + Left` or `Esc` | Toggle between Calendar View & Day View |

---

## 📁 File Structure

- `app.py`: Main application
- `db.py`: SQLite database manager
- `HourJournal.lnk`: Taskbar/Desktop shortcut
- `Launch_HourJournal.vbs`: Silent launcher (no console window)
- `assets/app.ico` & `app.png`: Custom high-res application icons
- `journal.db`: Local SQLite database
- `exports/`: Saved daily markdown summaries
