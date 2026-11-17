import os
import sys
import math
import calendar
import traceback
from datetime import datetime, date, timedelta
import tkinter as tk
from tkinter import ttk, messagebox

APP_DIR = os.path.dirname(os.path.abspath(__file__))
if APP_DIR not in sys.path:
    sys.path.insert(0, APP_DIR)

LOG_FILE = os.path.join(APP_DIR, 'app.log')
CRASH_LOG = os.path.join(APP_DIR, 'crash.log')

# CRITICAL FIX FOR WINDOWS pythonw.exe:
# When running via pythonw.exe, sys.stdout and sys.stderr are None.
# Writing to None crashes the interpreter. Redirect them to app.log.
if sys.stdout is None:
    try:
        sys.stdout = open(LOG_FILE, 'a', encoding='utf-8', buffering=1)
    except Exception:
        pass

if sys.stderr is None:
    try:
        sys.stderr = open(LOG_FILE, 'a', encoding='utf-8', buffering=1)
    except Exception:
        pass

def handle_uncaught_exception(exc_type, exc_value, exc_traceback):
    err_msg = "".join(traceback.format_exception(exc_type, exc_value, exc_traceback))
    try:
        with open(CRASH_LOG, 'a', encoding='utf-8') as f:
            f.write(f"[{datetime.now().isoformat()}] Uncaught Exception:\n{err_msg}\n\n")
    except Exception:
        pass

sys.excepthook = handle_uncaught_exception

import db

# Windows DPI Awareness & AppUserModelID
if sys.platform == 'win32':
    try:
        import ctypes
        ctypes.windll.shcore.SetProcessDpiAwareness(1)
    except Exception:
        try:
            ctypes.windll.user32.SetProcessDPIAware()
        except Exception:
            pass

    try:
        import ctypes
        ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID('HourJournal.Accountability.App.1.0')
    except Exception:
        pass


# Modern Dark Palette
C_BG = "#0B0F19"          # Deep background
C_TOPBAR = "#111827"      # Top header
C_SURFACE = "#151D2C"     # Card surface
C_SURFACE_HOVER = "#1B263B"
C_BORDER = "#222F46"      # Card border
C_ACCENT = "#6366F1"      # Indigo Primary
C_ACCENT_HOVER = "#4F46E5"
C_ACCENT_LIGHT = "#EEF2FF"
C_TEXT = "#F8FAFC"        # Primary text
C_TEXT_MUTED = "#94A3B8"  # Secondary text
C_TEXT_DIM = "#64748B"    # Subtle/placeholder
C_INPUT_BG = "#0D1524"    # Text input
C_NOW_BG = "#1E1B4B"      # Current hour highlight
C_NOW_BORDER = "#818CF8"

TAGS = [
    ("🎯 Deep Work", "#818CF8"),
    ("💼 Work", "#38BDF8"),
    ("📚 Learn", "#A78BFA"),
    ("👥 Meeting", "#F472B6"),
    ("☕ Break", "#FBBF24"),
    ("🏃 Fitness", "#34D399"),
    ("⚠️ Distracted", "#F87171"),
]


class ModernScrollableFrame(tk.Frame):
    """Custom smooth scrollable frame with mousewheel support."""
    def __init__(self, container, bg=C_BG, *args, **kwargs):
        super().__init__(container, bg=bg, *args, **kwargs)
        self.canvas = tk.Canvas(self, bg=bg, highlightthickness=0, bd=0)
        self.scrollbar = tk.Scrollbar(self, orient="vertical", command=self.canvas.yview)
        self.scrollable_window = tk.Frame(self.canvas, bg=bg)

        self.scrollable_window.bind(
            "<Configure>",
            lambda e: self._update_scrollregion()
        )

        self.canvas_window = self.canvas.create_window((0, 0), window=self.scrollable_window, anchor="nw")
        self.canvas.configure(xscrollcommand=None, yscrollcommand=self.scrollbar.set)

        self.canvas.pack(side="left", fill="both", expand=True)
        self.scrollbar.pack(side="right", fill="y")

        self.canvas.bind('<Configure>', self._on_canvas_configure)
        self.bind_mousewheel(self)
        self.bind_mousewheel(self.canvas)
        self.bind_mousewheel(self.scrollable_window)

    def _update_scrollregion(self):
        try:
            self.canvas.configure(scrollregion=self.canvas.bbox("all"))
        except Exception:
            pass

    def _on_canvas_configure(self, event):
        try:
            self.canvas.itemconfig(self.canvas_window, width=event.width)
        except Exception:
            pass

    def bind_mousewheel(self, widget):
        try:
            widget.bind("<MouseWheel>", self._on_mousewheel, add="+")
            for child in widget.winfo_children():
                self.bind_mousewheel(child)
        except Exception:
            pass

    def _on_mousewheel(self, event):
        try:
            self.canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")
        except Exception:
            pass


class HourCard(tk.Frame):
    """Interactive card for logging progress in a specific hour."""
    def __init__(self, parent, hour, date_str, is_current_hour, entry_data, on_change_callback, **kwargs):
        self.hour = hour
        self.date_str = date_str
        self.is_current = is_current_hour
        self.entry_data = entry_data or {}
        self.on_change = on_change_callback
        self.save_timer = None
        self.has_placeholder = False

        bg_color = C_NOW_BG if self.is_current else C_SURFACE
        border_color = C_NOW_BORDER if self.is_current else C_BORDER

        super().__init__(
            parent,
            bg=bg_color,
            highlightbackground=border_color,
            highlightthickness=2 if self.is_current else 1,
            padx=14,
            pady=12,
            **kwargs
        )

        self.selected_tag = tk.StringVar(value=self.entry_data.get('tag', ''))
        self.rating_var = tk.IntVar(value=self.entry_data.get('rating', 0))

        self._build_ui(bg_color)

    def _build_ui(self, bg_color):
        header = tk.Frame(self, bg=bg_color)
        header.pack(fill="x", pady=(0, 8))

        time_text = self._format_hour_range(self.hour)
        lbl_time = tk.Label(
            header,
            text=time_text,
            font=("Segoe UI", 10, "bold"),
            fg=C_TEXT if not self.is_current else "#A5B4FC",
            bg=bg_color
        )
        lbl_time.pack(side="left")

        if self.is_current:
            badge = tk.Label(
                header,
                text=" ⚡ CURRENT HOUR ",
                font=("Segoe UI", 8, "bold"),
                fg="#FFFFFF",
                bg=C_ACCENT,
                padx=6,
                pady=2
            )
            badge.pack(side="left", padx=(10, 0))

        # Star Rating
        self.star_frame = tk.Frame(header, bg=bg_color)
        self.star_frame.pack(side="right")
        self.star_btns = []
        for i in range(1, 6):
            btn = tk.Label(
                self.star_frame,
                text="★" if i <= self.rating_var.get() else "☆",
                font=("Segoe UI", 12),
                fg="#FBBF24" if i <= self.rating_var.get() else C_TEXT_DIM,
                bg=bg_color,
                cursor="hand2"
            )
            btn.pack(side="left", padx=1)
            btn.bind("<Button-1>", lambda e, score=i: self._set_rating(score))
            self.star_btns.append(btn)

        self.lbl_save = tk.Label(
            header,
            text="✓ Saved",
            font=("Segoe UI", 8),
            fg=C_TEXT_DIM,
            bg=bg_color
        )
        self.lbl_save.pack(side="right", padx=(0, 10))

        # Tag Pills Row
        tag_row = tk.Frame(self, bg=bg_color)
        tag_row.pack(fill="x", pady=(0, 8))

        self.tag_labels = {}
        for tag_text, tag_color in TAGS:
            is_active = (self.selected_tag.get() == tag_text)
            lbl = tk.Label(
                tag_row,
                text=f" {tag_text} ",
                font=("Segoe UI", 8, "bold" if is_active else "normal"),
                fg="#FFFFFF" if is_active else C_TEXT_MUTED,
                bg=tag_color if is_active else "#1E293B",
                padx=6,
                pady=3,
                cursor="hand2"
            )
            lbl.pack(side="left", padx=(0, 6), pady=2)
            lbl.bind("<Button-1>", lambda e, t=tag_text: self._toggle_tag(t))
            self.tag_labels[tag_text] = (lbl, tag_color)

        # Fill-in-the-blank Text Input
        self.text_input = tk.Text(
            self,
            height=2,
            font=("Segoe UI", 10),
            bg=C_INPUT_BG,
            fg=C_TEXT,
            insertbackground=C_ACCENT,
            relief="flat",
            bd=0,
            padx=10,
            pady=8,
            wrap="word",
            highlightthickness=1,
            highlightbackground=C_BORDER,
            highlightcolor=C_ACCENT
        )
        self.text_input.pack(fill="x")

        existing_text = self.entry_data.get('text', '')
        if existing_text:
            self.text_input.insert("1.0", existing_text)
            self.has_placeholder = False
        else:
            self._set_placeholder()

        self.text_input.bind("<FocusIn>", self._on_focus_in)
        self.text_input.bind("<FocusOut>", self._on_focus_out)
        self.text_input.bind("<KeyRelease>", self._on_key_release)

    def _format_hour_range(self, h):
        def fmt(val):
            val_mod = val % 24
            period = "AM" if val_mod < 12 else "PM"
            num = val_mod % 12
            if num == 0:
                num = 12
            return f"{num:02d}:00 {period}"
        return f"{fmt(h)}  ➔  {fmt(h + 1)}"

    def _set_placeholder(self):
        try:
            self.text_input.delete("1.0", "end")
            self.text_input.insert("1.0", "What did you accomplish this hour? (Fill in your progress...)")
            self.text_input.configure(fg=C_TEXT_DIM)
            self.has_placeholder = True
        except Exception:
            pass

    def _on_focus_in(self, event):
        try:
            if self.has_placeholder:
                self.text_input.delete("1.0", "end")
                self.text_input.configure(fg=C_TEXT)
                self.has_placeholder = False
        except Exception:
            pass

    def _on_focus_out(self, event):
        try:
            text = self.get_text()
            if not text:
                self._set_placeholder()
            self._trigger_save()
        except Exception:
            pass

    def _on_key_release(self, event):
        try:
            if self.has_placeholder:
                return
            if self.save_timer:
                self.after_cancel(self.save_timer)
            self.lbl_save.configure(text="Saving...", fg="#FBBF24")
            self.save_timer = self.after(350, self._trigger_save)
        except Exception:
            pass

    def _toggle_tag(self, tag_text):
        try:
            if self.selected_tag.get() == tag_text:
                self.selected_tag.set("")
            else:
                self.selected_tag.set(tag_text)
            self._refresh_tags()
            self._trigger_save()
        except Exception:
            pass

    def _refresh_tags(self):
        try:
            current = self.selected_tag.get()
            for t_text, (lbl, color) in self.tag_labels.items():
                if not lbl.winfo_exists():
                    continue
                if t_text == current:
                    lbl.configure(bg=color, fg="#FFFFFF", font=("Segoe UI", 8, "bold"))
                else:
                    lbl.configure(bg="#1E293B", fg=C_TEXT_MUTED, font=("Segoe UI", 8, "normal"))
        except Exception:
            pass

    def _set_rating(self, score):
        try:
            if self.rating_var.get() == score:
                self.rating_var.set(0)
            else:
                self.rating_var.set(score)
            val = self.rating_var.get()
            for i, btn in enumerate(self.star_btns, 1):
                if btn.winfo_exists():
                    btn.configure(
                        text="★" if i <= val else "☆",
                        fg="#FBBF24" if i <= val else C_TEXT_DIM
                    )
            self._trigger_save()
        except Exception:
            pass

    def get_text(self):
        try:
            if self.has_placeholder:
                return ""
            return self.text_input.get("1.0", "end-1c").strip()
        except Exception:
            return ""

    def _trigger_save(self):
        try:
            if not self.winfo_exists():
                return
            text = self.get_text()
            tag = self.selected_tag.get()
            rating = self.rating_var.get()
            db.save_entry(self.date_str, self.hour, text, tag, rating)
            if hasattr(self, 'lbl_save') and self.lbl_save.winfo_exists():
                self.lbl_save.configure(text="✓ Saved", fg="#10B981")
            if self.on_change:
                self.on_change()
        except Exception as e:
            try:
                sys.stderr.write(f"Save error in hour {self.hour}: {e}\n")
            except Exception:
                pass

    def destroy(self):
        if self.save_timer:
            try:
                self.after_cancel(self.save_timer)
            except Exception:
                pass
            self.save_timer = None
        super().destroy()


class DayView(tk.Frame):
    """Hour-by-hour accountability view."""
    def __init__(self, parent, target_date, on_open_calendar, app_instance, **kwargs):
        super().__init__(parent, bg=C_BG, **kwargs)
        self.parent = parent
        self.current_date = target_date
        self.on_open_calendar = on_open_calendar
        self.app = app_instance
        self.cards = {}

        self._build_ui()

    def _build_ui(self):
        self.top_bar = tk.Frame(self, bg=C_TOPBAR, padx=14, pady=10)
        self.top_bar.pack(fill="x")

        # Back to Calendar button
        self.btn_cal = tk.Button(
            self.top_bar,
            text=" 📅  Calendar View ",
            font=("Segoe UI", 9, "bold"),
            bg=C_SURFACE,
            fg=C_TEXT,
            activebackground=C_SURFACE_HOVER,
            activeforeground=C_TEXT,
            relief="flat",
            bd=0,
            padx=10,
            pady=5,
            cursor="hand2",
            command=self.on_open_calendar
        )
        self.btn_cal.pack(side="left")

        # Center Date Navigator
        date_nav = tk.Frame(self.top_bar, bg=C_TOPBAR)
        date_nav.pack(side="left", expand=True)

        btn_prev = tk.Button(
            date_nav,
            text=" ◀ ",
            font=("Segoe UI", 9, "bold"),
            bg="#1F2937",
            fg=C_TEXT,
            relief="flat",
            bd=0,
            padx=8,
            pady=3,
            cursor="hand2",
            command=self._prev_day
        )
        btn_prev.pack(side="left", padx=4)

        self.lbl_date = tk.Label(
            date_nav,
            text=self._format_header_date(),
            font=("Segoe UI", 11, "bold"),
            fg=C_TEXT,
            bg=C_TOPBAR
        )
        self.lbl_date.pack(side="left", padx=6)

        btn_next = tk.Button(
            date_nav,
            text=" ▶ ",
            font=("Segoe UI", 9, "bold"),
            bg="#1F2937",
            fg=C_TEXT,
            relief="flat",
            bd=0,
            padx=8,
            pady=3,
            cursor="hand2",
            command=self._next_day
        )
        btn_next.pack(side="left", padx=4)

        # Right Action Buttons
        right_actions = tk.Frame(self.top_bar, bg=C_TOPBAR)
        right_actions.pack(side="right")

        btn_today = tk.Button(
            right_actions,
            text="Today",
            font=("Segoe UI", 9),
            bg="#1F2937",
            fg=C_TEXT,
            relief="flat",
            bd=0,
            padx=8,
            pady=5,
            cursor="hand2",
            command=self._go_today
        )
        btn_today.pack(side="left", padx=3)

        btn_jump = tk.Button(
            right_actions,
            text="⚡ Now",
            font=("Segoe UI", 9, "bold"),
            bg=C_ACCENT,
            fg="#FFFFFF",
            relief="flat",
            bd=0,
            padx=8,
            pady=5,
            cursor="hand2",
            command=self.jump_to_current_hour
        )
        btn_jump.pack(side="left", padx=3)

        self.btn_pin = tk.Button(
            right_actions,
            text="📌 Pin",
            font=("Segoe UI", 9),
            bg="#1F2937",
            fg=C_TEXT,
            relief="flat",
            bd=0,
            padx=8,
            pady=5,
            cursor="hand2",
            command=self._toggle_pin
        )
        self.btn_pin.pack(side="left", padx=3)

        # Accountability Summary Bar
        self.summary_bar = tk.Frame(self, bg=C_SURFACE, padx=14, pady=8)
        self.summary_bar.pack(fill="x", pady=(2, 0))

        self.lbl_stats = tk.Label(
            self.summary_bar,
            text="",
            font=("Segoe UI", 9, "bold"),
            fg=C_TEXT,
            bg=C_SURFACE
        )
        self.lbl_stats.pack(side="left")

        btn_export = tk.Label(
            self.summary_bar,
            text="📑 Export Markdown",
            font=("Segoe UI", 8),
            fg="#38BDF8",
            bg=C_SURFACE,
            cursor="hand2"
        )
        btn_export.pack(side="right", padx=(10, 0))
        btn_export.bind("<Button-1>", lambda e: self.export_to_markdown())

        self.progress_canvas = tk.Canvas(self.summary_bar, width=130, height=10, bg=C_SURFACE, highlightthickness=0)
        self.progress_canvas.pack(side="right", padx=(10, 0))

        # Scrollable Cards Area
        self.scroll_frame = ModernScrollableFrame(self, bg=C_BG)
        self.scroll_frame.pack(fill="both", expand=True, padx=10, pady=8)

        self._load_day()

    def _format_header_date(self):
        is_today = (self.current_date == date.today())
        prefix = "Today • " if is_today else ""
        return f"{prefix}{self.current_date.strftime('%a, %b %d')}"

    def _toggle_pin(self):
        try:
            is_pinned = self.app.toggle_always_on_top()
            if is_pinned:
                self.btn_pin.configure(bg=C_ACCENT, fg="#FFFFFF", text="📌 Pinned")
            else:
                self.btn_pin.configure(bg="#1F2937", fg=C_TEXT, text="📌 Pin")
        except Exception:
            pass

    def _load_day(self):
        try:
            for widget in self.scroll_frame.scrollable_window.winfo_children():
                widget.destroy()
            self.cards.clear()

            date_str = self.current_date.strftime('%Y-%m-%d')
            entries = db.get_day_entries(date_str)
            now = datetime.now()
            is_today = (self.current_date == date.today())

            for h in range(24):
                is_current = (is_today and h == now.hour)
                entry = entries.get(h, {})
                card = HourCard(
                    self.scroll_frame.scrollable_window,
                    hour=h,
                    date_str=date_str,
                    is_current_hour=is_current,
                    entry_data=entry,
                    on_change_callback=self._refresh_stats
                )
                card.pack(fill="x", pady=5)
                self.cards[h] = card

            self.scroll_frame.bind_mousewheel(self.scroll_frame.scrollable_window)
            self._refresh_stats()

            if is_today:
                self.after(100, self.jump_to_current_hour)
        except Exception as e:
            try:
                sys.stderr.write(f"Error loading day: {e}\n")
            except Exception:
                pass

    def _refresh_stats(self):
        try:
            if not self.winfo_exists():
                return
            date_str = self.current_date.strftime('%Y-%m-%d')
            entries = db.get_day_entries(date_str)
            logged_hours = sum(1 for e in entries.values() if (e.get('text') or e.get('tag')))
            total_hours = 24
            pct = int((logged_hours / total_hours) * 100)

            if hasattr(self, 'lbl_stats') and self.lbl_stats.winfo_exists():
                self.lbl_stats.configure(
                    text=f"Score: {logged_hours}/24 hrs logged ({pct}%)"
                )

            if hasattr(self, 'progress_canvas') and self.progress_canvas.winfo_exists():
                self.progress_canvas.delete("all")
                w, h = 130, 10
                self.progress_canvas.create_rectangle(0, 1, w, h-1, fill="#334155", outline="", width=0)
                fill_w = max(0, int((logged_hours / total_hours) * w))
                if fill_w > 0:
                    color = "#10B981" if pct >= 50 else C_ACCENT
                    self.progress_canvas.create_rectangle(0, 1, fill_w, h-1, fill=color, outline="", width=0)
        except Exception:
            pass

    def jump_to_current_hour(self):
        try:
            now_hour = datetime.now().hour
            fraction = max(0.0, min(1.0, (now_hour - 1) / 24.0))
            self.scroll_frame.canvas.yview_moveto(fraction)
        except Exception:
            pass

    def _prev_day(self):
        self.current_date -= timedelta(days=1)
        self.lbl_date.configure(text=self._format_header_date())
        self._load_day()

    def _next_day(self):
        self.current_date += timedelta(days=1)
        self.lbl_date.configure(text=self._format_header_date())
        self._load_day()

    def _go_today(self):
        self.current_date = date.today()
        self.lbl_date.configure(text=self._format_header_date())
        self._load_day()

    def set_date(self, new_date):
        self.current_date = new_date
        self.lbl_date.configure(text=self._format_header_date())
        self._load_day()

    def export_to_markdown(self):
        try:
            date_str = self.current_date.strftime('%Y-%m-%d')
            entries = db.get_day_entries(date_str)
            exports_dir = os.path.join(APP_DIR, 'exports')
            os.makedirs(exports_dir, exist_ok=True)
            file_path = os.path.join(exports_dir, f"journal_{date_str}.md")

            lines = [
                f"# Daily Accountability Journal — {self.current_date.strftime('%A, %B %d, %Y')}\n",
                f"*Generated by HourJournal on {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}*\n\n",
                "| Hour | Focus Tag | Rating | Accomplishment / Progress |",
                "| :--- | :--- | :--- | :--- |"
            ]

            for h in range(24):
                e = entries.get(h, {})
                text = e.get('text', '').replace('|', '\\|')
                tag = e.get('tag', '')
                rating = e.get('rating', 0)
                star_str = "★" * rating + "☆" * (5 - rating) if rating > 0 else "-"
                
                period_start = "AM" if h < 12 else "PM"
                num_start = h % 12
                if num_start == 0:
                    num_start = 12
                h_next = (h + 1) % 24
                period_end = "AM" if h_next < 12 else "PM"
                num_end = h_next % 12
                if num_end == 0:
                    num_end = 12
                time_range = f"{num_start:02d}:00 {period_start} - {num_end:02d}:00 {period_end}"

                lines.append(f"| {time_range} | {tag or '-'} | {star_str} | {text or '-'} |")

            with open(file_path, 'w', encoding='utf-8') as f:
                f.write("\n".join(lines))

            messagebox.showinfo(
                "Export Successful",
                f"Daily journal exported to:\n\n{file_path}"
            )
        except Exception as e:
            messagebox.showerror("Export Error", str(e))


class CalendarView(tk.Frame):
    """Monthly calendar overview with heatmap and streak counters."""
    def __init__(self, parent, on_select_date, **kwargs):
        super().__init__(parent, bg=C_BG, **kwargs)
        self.parent = parent
        self.on_select_date = on_select_date

        today = date.today()
        self.year = today.year
        self.month = today.month

        self._build_ui()

    def _build_ui(self):
        top_bar = tk.Frame(self, bg=C_TOPBAR, padx=14, pady=10)
        top_bar.pack(fill="x")

        # Back to Day button
        btn_back = tk.Button(
            top_bar,
            text=" ◀  Back to Day Journal ",
            font=("Segoe UI", 9, "bold"),
            bg=C_SURFACE,
            fg=C_TEXT,
            activebackground=C_SURFACE_HOVER,
            activeforeground=C_TEXT,
            relief="flat",
            bd=0,
            padx=10,
            pady=5,
            cursor="hand2",
            command=lambda: self.on_select_date(date.today())
        )
        btn_back.pack(side="left")

        # Month Navigation
        month_nav = tk.Frame(top_bar, bg=C_TOPBAR)
        month_nav.pack(side="left", expand=True)

        btn_prev = tk.Button(
            month_nav,
            text=" ◀ ",
            font=("Segoe UI", 9, "bold"),
            bg="#1F2937",
            fg=C_TEXT,
            relief="flat",
            bd=0,
            padx=8,
            pady=3,
            cursor="hand2",
            command=self._prev_month
        )
        btn_prev.pack(side="left", padx=4)

        self.lbl_month = tk.Label(
            month_nav,
            text="",
            font=("Segoe UI", 11, "bold"),
            fg=C_TEXT,
            bg=C_TOPBAR
        )
        self.lbl_month.pack(side="left", padx=8)

        btn_next = tk.Button(
            month_nav,
            text=" ▶ ",
            font=("Segoe UI", 9, "bold"),
            bg="#1F2937",
            fg=C_TEXT,
            relief="flat",
            bd=0,
            padx=8,
            pady=3,
            cursor="hand2",
            command=self._next_month
        )
        btn_next.pack(side="left", padx=4)

        btn_today = tk.Button(
            top_bar,
            text="Current Month",
            font=("Segoe UI", 9),
            bg="#1F2937",
            fg=C_TEXT,
            relief="flat",
            bd=0,
            padx=8,
            pady=5,
            cursor="hand2",
            command=self._go_current_month
        )
        btn_today.pack(side="right")

        # Monthly Stats Ribbon
        self.stats_bar = tk.Frame(self, bg=C_SURFACE, padx=14, pady=8)
        self.stats_bar.pack(fill="x", pady=(2, 8))

        self.lbl_stats = tk.Label(
            self.stats_bar,
            text="",
            font=("Segoe UI", 9, "bold"),
            fg=C_TEXT,
            bg=C_SURFACE
        )
        self.lbl_stats.pack(side="left")

        # Calendar Grid
        self.grid_container = tk.Frame(self, bg=C_BG, padx=12)
        self.grid_container.pack(fill="both", expand=True)

        # Legend Footer
        legend = tk.Frame(self, bg=C_BG, pady=8)
        legend.pack(fill="x")

        lbl_hint = tk.Label(
            legend,
            text="💡 Click any day in the calendar to open its hour-by-hour journal",
            font=("Segoe UI", 9),
            fg=C_TEXT_MUTED,
            bg=C_BG
        )
        lbl_hint.pack()

        self._render_calendar()

    def _render_calendar(self):
        try:
            month_name = calendar.month_name[self.month]
            self.lbl_month.configure(text=f"{month_name} {self.year}")

            activity = db.get_month_activity(self.year, self.month)
            stats = db.get_stats()
            month_hours = sum(activity.values())
            active_days = len(activity)

            self.lbl_stats.configure(
                text=f"🔥 {stats['streak']}-Day Streak  •  ⏱ {month_hours} Total Hours Logged  •  📅 {active_days} Active Days"
            )

            for widget in self.grid_container.winfo_children():
                widget.destroy()

            days = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
            header_frame = tk.Frame(self.grid_container, bg=C_BG)
            header_frame.pack(fill="x", pady=(0, 6))
            for d in days:
                lbl = tk.Label(
                    header_frame,
                    text=d,
                    font=("Segoe UI", 9, "bold"),
                    fg=C_TEXT_DIM,
                    bg=C_BG,
                    width=8
                )
                lbl.pack(side="left", expand=True, fill="x")

            cal = calendar.Calendar(firstweekday=0)
            month_days = cal.monthdatescalendar(self.year, self.month)
            today = date.today()

            for week in month_days:
                week_frame = tk.Frame(self.grid_container, bg=C_BG)
                week_frame.pack(fill="x", pady=2)

                for d in week:
                    is_cur_month = (d.month == self.month)
                    is_today = (d == today)
                    date_str = d.strftime('%Y-%m-%d')
                    logged_count = activity.get(date_str, 0)

                    cell_bg = C_SURFACE if is_cur_month else "#0E1522"
                    border_color = C_ACCENT if is_today else C_BORDER

                    cell = tk.Frame(
                        week_frame,
                        bg=cell_bg,
                        highlightbackground=border_color,
                        highlightthickness=2 if is_today else 1,
                        padx=6,
                        pady=8,
                        cursor="hand2"
                    )
                    cell.pack(side="left", expand=True, fill="both", padx=2)

                    day_fg = C_TEXT if is_cur_month else "#475569"
                    if is_today:
                        day_fg = "#A5B4FC"
                    lbl_num = tk.Label(
                        cell,
                        text=str(d.day),
                        font=("Segoe UI", 9, "bold" if is_today else "normal"),
                        fg=day_fg,
                        bg=cell_bg
                    )
                    lbl_num.pack(anchor="nw")

                    if logged_count > 0:
                        dot_color = "#34D399" if logged_count >= 8 else ("#38BDF8" if logged_count >= 4 else "#818CF8")
                        lbl_act = tk.Label(
                            cell,
                            text=f"● {logged_count}h",
                            font=("Segoe UI", 8, "bold"),
                            fg=dot_color,
                            bg=cell_bg
                        )
                        lbl_act.pack(anchor="se", pady=(4, 0))
                    else:
                        lbl_act = tk.Label(cell, text=" ", font=("Segoe UI", 8), bg=cell_bg)
                        lbl_act.pack(anchor="se", pady=(4, 0))

                    cell.bind("<Button-1>", lambda e, sel_date=d: self.on_select_date(sel_date))
                    lbl_num.bind("<Button-1>", lambda e, sel_date=d: self.on_select_date(sel_date))
                    lbl_act.bind("<Button-1>", lambda e, sel_date=d: self.on_select_date(sel_date))

                    if is_cur_month:
                        cell.bind("<Enter>", lambda e, c=cell, bg="#222F46": c.configure(bg=bg))
                        cell.bind("<Leave>", lambda e, c=cell, bg=cell_bg: c.configure(bg=bg))
        except Exception as e:
            try:
                sys.stderr.write(f"Error rendering calendar: {e}\n")
            except Exception:
                pass

    def _prev_month(self):
        if self.month == 1:
            self.month = 12
            self.year -= 1
        else:
            self.month -= 1
        self._render_calendar()

    def _next_month(self):
        if self.month == 12:
            self.month = 1
            self.year += 1
        else:
            self.month += 1
        self._render_calendar()

    def _go_current_month(self):
        today = date.today()
        self.year = today.year
        self.month = today.month
        self._render_calendar()

    def refresh(self):
        self._render_calendar()


class HourJournalApp(tk.Tk):
    """Main Application Window."""
    def __init__(self):
        super().__init__()
        self.title("HourJournal — Hourly Accountability Tracker")
        self.geometry("540x840")
        self.minsize(460, 600)
        self.configure(bg=C_BG)

        # Icons
        ico_path = os.path.join(APP_DIR, 'assets', 'app.ico')
        png_path = os.path.join(APP_DIR, 'assets', 'app.png')
        if os.path.exists(ico_path):
            try:
                self.iconbitmap(ico_path)
            except Exception:
                pass
        if os.path.exists(png_path):
            try:
                self.app_icon = tk.PhotoImage(file=png_path)
                self.iconphoto(False, self.app_icon)
            except Exception:
                pass

        self.always_on_top = False
        db.init_db()

        self.container = tk.Frame(self, bg=C_BG)
        self.container.pack(fill="both", expand=True)

        self.current_date = date.today()

        self.day_view = DayView(self.container, self.current_date, on_open_calendar=self.show_calendar, app_instance=self)
        self.calendar_view = CalendarView(self.container, on_select_date=self.show_day)

        self.current_view_name = "day"
        self.day_view.pack(fill="both", expand=True)

        # Global Hotkeys
        self.bind("<Control-Left>", lambda e: self.day_view._prev_day() if self.current_view_name == "day" else None)
        self.bind("<Control-Right>", lambda e: self.day_view._next_day() if self.current_view_name == "day" else None)
        self.bind("<Control-t>", lambda e: self.day_view._go_today() if self.current_view_name == "day" else None)
        self.bind("<Control-j>", lambda e: self.day_view.jump_to_current_hour() if self.current_view_name == "day" else None)
        self.bind("<Alt-Left>", lambda e: self.show_calendar() if self.current_view_name == "day" else None)
        self.bind("<Escape>", lambda e: self.toggle_view())

        # Clean Exit protocol
        self.protocol("WM_DELETE_WINDOW", self._on_close)

    def report_callback_exception(self, exc, val, tb):
        """Intercept Tkinter callback errors to prevent pythonw crashes."""
        err_msg = "".join(traceback.format_exception(exc, val, tb))
        try:
            with open(CRASH_LOG, 'a', encoding='utf-8') as f:
                f.write(f"[{datetime.now().isoformat()}] Tkinter Callback Exception:\n{err_msg}\n\n")
        except Exception:
            pass

    def toggle_view(self):
        try:
            if self.current_view_name == "day":
                self.show_calendar()
            else:
                self.show_day(self.current_date)
        except Exception:
            pass

    def show_calendar(self):
        try:
            self.current_view_name = "calendar"
            self.day_view.pack_forget()
            self.calendar_view.refresh()
            self.calendar_view.pack(fill="both", expand=True)
        except Exception:
            pass

    def show_day(self, target_date):
        try:
            self.current_date = target_date
            self.current_view_name = "day"
            self.calendar_view.pack_forget()
            self.day_view.set_date(target_date)
            self.day_view.pack(fill="both", expand=True)
        except Exception:
            pass

    def toggle_always_on_top(self):
        try:
            self.always_on_top = not self.always_on_top
            self.wm_attributes("-topmost", self.always_on_top)
            return self.always_on_top
        except Exception:
            return False

    def _on_close(self):
        try:
            self.destroy()
        except Exception:
            pass
        sys.exit(0)


if __name__ == '__main__':
    app = HourJournalApp()
    app.mainloop()
