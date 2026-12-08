"""MeetingOpener - opens saved meeting links at scheduled times in your chosen browser.

It ONLY opens the link (Zoom's page then hands off to the Zoom app).
It never joins, records or stays in a call. Standard library only.
Build: pyinstaller --onefile --noconsole app.py
"""
import json
import os
import subprocess
import sys
import tkinter as tk
import uuid
import webbrowser
from datetime import datetime, timedelta
from pathlib import Path
from tkinter import filedialog, messagebox, ttk

# ----------------------------------------------------------------------------
# Constants
# ----------------------------------------------------------------------------
APP_NAME = "MeetingOpener"
APPDATA = Path(os.environ.get("APPDATA", str(Path.home())))
DATA_DIR = APPDATA / APP_NAME
DATA_FILE = DATA_DIR / "meetings.json"
STARTUP_DIR = APPDATA / "Microsoft" / "Windows" / "Start Menu" / "Programs" / "Startup"
SHORTCUT = STARTUP_DIR / f"{APP_NAME}.lnk"

DAYS = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]   # index == datetime.weekday()
LINK_PREFIXES = ("http://", "https://", "zoommtg://")
GRACE_SECONDS = 120          # only open if we are at most 2 minutes late
SYSTEM_DEFAULT = "System default"


# ----------------------------------------------------------------------------
# Pure helper functions (no UI) - easy to read and test
# ----------------------------------------------------------------------------
def check_fields(name, link, time_text, days):
    """Return (error_message_or_None, normalised "HH:MM" time)."""
    if not name:
        return "Name can't be empty.", None
    if not link.lower().startswith(LINK_PREFIXES):
        return "Link must start with http://, https:// or zoommtg://", None
    try:
        t = datetime.strptime(time_text.strip(), "%H:%M").strftime("%H:%M")
    except ValueError:
        return "Time must be 24-hour HH:MM, for example 08:30 or 14:05.", None
    if not days:
        return "Pick at least one day of the week.", None
    return None, t


def clean_meeting(raw):
    """Validate a meeting loaded from JSON. Returns a clean dict, or None if unusable."""
    try:
        days = sorted({int(d) for d in raw["days"] if 0 <= int(d) <= 6})
        name, link = str(raw["name"]).strip(), str(raw["link"]).strip()
        err, t = check_fields(name, link, str(raw["time"]), days)
        if err:
            return None
        return {"id": str(raw.get("id") or uuid.uuid4().hex), "name": name, "link": link,
                "time": t, "days": days, "enabled": bool(raw.get("enabled", True))}
    except (KeyError, TypeError, ValueError, AttributeError):
        return None


def occurrences(meeting, now, offsets):
    """Yield the datetimes this meeting is scheduled for, on days now+offset."""
    hour, minute = (int(x) for x in meeting["time"].split(":"))
    for offset in offsets:
        day = (now + timedelta(days=offset)).date()
        when = datetime(day.year, day.month, day.day, hour, minute)
        if when.weekday() in meeting["days"]:
            yield when


def format_delta(delta):
    """timedelta -> '45 sec', '12 min', '2h 05m', '3d 4h'."""
    secs = max(0, int(delta.total_seconds()))
    if secs < 60:
        return f"{secs} sec"
    mins = -(-secs // 60)                      # round up
    if mins < 60:
        return f"{mins} min"
    hours, mins = divmod(mins, 60)
    if hours < 24:
        return f"{hours}h {mins:02d}m"
    days, hours = divmod(hours, 24)
    return f"{days}d {hours}h"


def days_text(days):
    if len(days) == 7:
        return "Every day"
    if days == [0, 1, 2, 3, 4]:
        return "Weekdays"
    return " ".join(DAYS[d] for d in days)


def detect_browsers():
    """Look for browsers in their default install folders. Returns {name: path}."""
    pf = os.environ.get("ProgramFiles", r"C:\Program Files")
    pf86 = os.environ.get("ProgramFiles(x86)", r"C:\Program Files (x86)")
    local = os.environ.get("LocalAppData", "")
    j = os.path.join
    candidates = {
        "Chrome": [j(pf, "Google", "Chrome", "Application", "chrome.exe"),
                   j(pf86, "Google", "Chrome", "Application", "chrome.exe"),
                   j(local, "Google", "Chrome", "Application", "chrome.exe")],
        "Edge": [j(pf86, "Microsoft", "Edge", "Application", "msedge.exe"),
                 j(pf, "Microsoft", "Edge", "Application", "msedge.exe")],
        "Firefox": [j(pf, "Mozilla Firefox", "firefox.exe"),
                    j(pf86, "Mozilla Firefox", "firefox.exe")],
        "Brave": [j(pf, "BraveSoftware", "Brave-Browser", "Application", "brave.exe"),
                  j(pf86, "BraveSoftware", "Brave-Browser", "Application", "brave.exe"),
                  j(local, "BraveSoftware", "Brave-Browser", "Application", "brave.exe")],
    }
    found = {}
    for name, paths in candidates.items():
        for p in paths:
            if os.path.isfile(p):
                found[name] = p
                break
    return found


# ----------------------------------------------------------------------------
# The application
# ----------------------------------------------------------------------------
class App:
    def __init__(self, root):
        self.root = root
        self.settings = {"browser_path": "", "early_minutes": 0, "dark_mode": False}
        self.meetings = []
        self.fired = set()      # (meeting id, scheduled time) already opened -> never open twice
        self.warned = set()     # same, for the "1 minute left" popup
        self.notice = ""        # temporary message shown in the status line
        self.notice_until = datetime.min

        load_problem = self.load()
        self.build_ui()
        self.apply_theme()
        self.refresh_table()
        if load_problem:
            self.show_notice(load_problem, 30)

        root.protocol("WM_DELETE_WINDOW", self.on_close)
        if "--minimized" in sys.argv:           # used by "Start with Windows"
            root.iconify()
        self.tick()

    # ---------------- persistence ----------------
    def load(self):
        """Read meetings.json. Never crashes; returns a message if something was wrong."""
        if not DATA_FILE.exists():
            return ""
        try:
            data = json.loads(DATA_FILE.read_text(encoding="utf-8"))
            saved = data.get("settings", {})
            self.settings["browser_path"] = str(saved.get("browser_path", ""))
            self.settings["dark_mode"] = bool(saved.get("dark_mode", False))
            try:
                self.settings["early_minutes"] = min(60, max(0, int(saved.get("early_minutes", 0))))
            except (TypeError, ValueError):
                pass
            for raw in data.get("meetings", []):
                m = clean_meeting(raw)
                if m:
                    self.meetings.append(m)
            return ""
        except (OSError, ValueError, AttributeError, TypeError):
            self.meetings = []
            try:   # keep the broken file so nothing is lost
                DATA_FILE.replace(DATA_FILE.with_suffix(".corrupt.json"))
            except OSError:
                pass
            return "meetings.json was unreadable, so the list starts empty (old file kept as meetings.corrupt.json)."

    def save(self):
        """Write to a temp file, then swap it in, so a crash can't leave half a file."""
        try:
            DATA_DIR.mkdir(parents=True, exist_ok=True)
            tmp = DATA_FILE.with_suffix(".tmp")
            tmp.write_text(json.dumps({"settings": self.settings, "meetings": self.meetings},
                                      indent=2), encoding="utf-8")
            os.replace(tmp, DATA_FILE)
        except OSError as e:
            messagebox.showerror("Save failed", f"Could not save {DATA_FILE}:\n{e}")

    # ---------------- UI ----------------
    def build_ui(self):
        root = self.root
        root.title("MeetingOpener")
        root.geometry("780x660")
        root.minsize(720, 600)
        self.style = ttk.Style()

        outer = ttk.Frame(root, padding=10)
        outer.pack(fill="both", expand=True)
        outer.rowconfigure(0, weight=1)
        outer.columnconfigure(0, weight=1)

        # --- meetings table (top) ---
        table = ttk.Frame(outer)
        table.grid(row=0, column=0, sticky="nsew")
        table.rowconfigure(0, weight=1)
        table.columnconfigure(0, weight=1)
        cols = ("on", "name", "time", "days", "link")
        self.tree = ttk.Treeview(table, columns=cols, show="headings", selectmode="browse", height=8)
        for col, title, width in (("on", "On", 40), ("name", "Name", 170), ("time", "Time", 60),
                                  ("days", "Days", 170), ("link", "Link", 300)):
            self.tree.heading(col, text=title)
            self.tree.column(col, width=width, anchor="w", stretch=(col in ("name", "link")))
        self.tree.grid(row=0, column=0, sticky="nsew")
        bar = ttk.Scrollbar(table, orient="vertical", command=self.tree.yview)
        bar.grid(row=0, column=1, sticky="ns")
        self.tree.configure(yscrollcommand=bar.set)
        self.tree.tag_configure("off", foreground="gray")
        self.tree.bind("<<TreeviewSelect>>", self.on_select)

        # --- form (middle) ---
        form = ttk.LabelFrame(outer, text="Meeting", padding=10)
        form.grid(row=1, column=0, sticky="ew", pady=10)
        form.columnconfigure(1, weight=1)
        self.name_var = tk.StringVar()
        self.link_var = tk.StringVar()
        self.time_var = tk.StringVar(value="09:00")
        self.enabled_var = tk.BooleanVar(value=True)
        self.day_vars = [tk.BooleanVar(value=(i < 5)) for i in range(7)]   # Mon-Fri by default

        ttk.Label(form, text="Name").grid(row=0, column=0, sticky="w")
        ttk.Entry(form, textvariable=self.name_var).grid(row=0, column=1, sticky="ew", padx=6, pady=2)
        ttk.Label(form, text="Time (HH:MM)").grid(row=0, column=2, sticky="w", padx=(10, 0))
        ttk.Entry(form, textvariable=self.time_var, width=8).grid(row=0, column=3, padx=6)
        ttk.Label(form, text="Link").grid(row=1, column=0, sticky="w")
        ttk.Entry(form, textvariable=self.link_var).grid(row=1, column=1, columnspan=3,
                                                         sticky="ew", padx=6, pady=2)
        days_row = ttk.Frame(form)
        days_row.grid(row=2, column=0, columnspan=4, sticky="w", pady=4)
        for i, d in enumerate(DAYS):
            ttk.Checkbutton(days_row, text=d, variable=self.day_vars[i]).pack(side="left", padx=3)
        ttk.Checkbutton(days_row, text="Enabled", variable=self.enabled_var).pack(side="left", padx=(20, 0))

        buttons = ttk.Frame(form)
        buttons.grid(row=3, column=0, columnspan=4, sticky="w", pady=(6, 0))
        for text, cmd in (("Add", self.add_meeting), ("Update selected", self.update_meeting),
                          ("Delete", self.delete_meeting), ("Open now", self.open_now),
                          ("Clear form", self.clear_form)):
            ttk.Button(buttons, text=text, command=cmd).pack(side="left", padx=(0, 6))

        # --- browser + options (bottom) ---
        bottom = ttk.LabelFrame(outer, text="Settings", padding=10)
        bottom.grid(row=2, column=0, sticky="ew")
        bottom.columnconfigure(1, weight=1)

        self.browser_options = {SYSTEM_DEFAULT: ""}
        for name, path in detect_browsers().items():
            self.browser_options[name] = path
        saved = self.settings["browser_path"]
        if saved and saved not in self.browser_options.values():
            self.browser_options[f"Custom: {saved}"] = saved
        current = next((k for k, v in self.browser_options.items() if v == saved), SYSTEM_DEFAULT)

        ttk.Label(bottom, text="Browser").grid(row=0, column=0, sticky="w")
        self.browser_var = tk.StringVar(value=current)
        self.browser_box = ttk.Combobox(bottom, textvariable=self.browser_var, state="readonly",
                                        values=list(self.browser_options))
        self.browser_box.grid(row=0, column=1, sticky="ew", padx=6)
        self.browser_box.bind("<<ComboboxSelected>>", self.on_browser_picked)
        ttk.Button(bottom, text="Choose browser...", command=self.choose_browser).grid(row=0, column=2)

        opts = ttk.Frame(bottom)
        opts.grid(row=1, column=0, columnspan=3, sticky="w", pady=(8, 0))
        ttk.Label(opts, text="Open").pack(side="left")
        self.early_var = tk.IntVar(value=self.settings["early_minutes"])
        spin = ttk.Spinbox(opts, from_=0, to=60, width=4, textvariable=self.early_var,
                           command=self.on_early_changed)
        spin.pack(side="left", padx=4)
        spin.bind("<FocusOut>", lambda e: self.on_early_changed())
        spin.bind("<Return>", lambda e: self.on_early_changed())
        ttk.Label(opts, text="minutes early").pack(side="left")
        self.dark_var = tk.BooleanVar(value=self.settings["dark_mode"])
        ttk.Checkbutton(opts, text="Dark mode", variable=self.dark_var,
                        command=self.on_dark_toggled).pack(side="left", padx=(24, 0))
        self.startup_var = tk.BooleanVar(value=SHORTCUT.exists())
        ttk.Checkbutton(opts, text="Start with Windows", variable=self.startup_var,
                        command=self.toggle_startup).pack(side="left", padx=(24, 0))

        # --- status line ---
        self.status_var = tk.StringVar(value="Starting...")
        ttk.Label(outer, textvariable=self.status_var, anchor="w", font=("Segoe UI", 10, "bold"),
                  wraplength=740).grid(row=3, column=0, sticky="ew", pady=(10, 0))

    def apply_theme(self):
        dark = self.dark_var.get()
        bg, fg, field = ("#1e1e1e", "#e6e6e6", "#2b2b2b") if dark else ("#f0f0f0", "#000000", "#ffffff")
        head = "#333333" if dark else "#e1e1e1"
        s = self.style
        s.theme_use("clam")
        self.root.configure(bg=bg)
        s.configure(".", background=bg, foreground=fg, fieldbackground=field, bordercolor="#777777")
        s.configure("Treeview", background=field, fieldbackground=field, foreground=fg)
        s.configure("Treeview.Heading", background=head, foreground=fg)
        s.map("Treeview", background=[("selected", "#3a6ea5")], foreground=[("selected", "#ffffff")])
        s.map("TCombobox", fieldbackground=[("readonly", field)], foreground=[("readonly", fg)])
        s.configure("TEntry", insertcolor=fg)
        self.root.option_add("*TCombobox*Listbox.background", field)
        self.root.option_add("*TCombobox*Listbox.foreground", fg)
        self.tree.tag_configure("off", foreground="#888888")

    # ---------------- table + form actions ----------------
    def refresh_table(self):
        self.tree.delete(*self.tree.get_children())
        for m in sorted(self.meetings, key=lambda m: m["time"]):
            self.tree.insert("", "end", iid=m["id"], tags=(() if m["enabled"] else ("off",)),
                             values=("✔" if m["enabled"] else "", m["name"], m["time"],
                                     days_text(m["days"]), m["link"]))

    def selected_meeting(self):
        sel = self.tree.selection()
        return next((m for m in self.meetings if sel and m["id"] == sel[0]), None)

    def on_select(self, _event=None):
        m = self.selected_meeting()
        if not m:
            return
        self.name_var.set(m["name"])
        self.link_var.set(m["link"])
        self.time_var.set(m["time"])
        self.enabled_var.set(m["enabled"])
        for i, v in enumerate(self.day_vars):
            v.set(i in m["days"])

    def read_form(self):
        """Validate the form. Returns a dict of fields, or None after showing an error."""
        name, link = self.name_var.get().strip(), self.link_var.get().strip()
        days = [i for i, v in enumerate(self.day_vars) if v.get()]
        err, t = check_fields(name, link, self.time_var.get(), days)
        if err:
            messagebox.showerror("Invalid meeting", err)
            return None
        return {"name": name, "link": link, "time": t, "days": days, "enabled": self.enabled_var.get()}

    def add_meeting(self):
        fields = self.read_form()
        if fields:
            fields["id"] = uuid.uuid4().hex
            self.meetings.append(fields)
            self.save()
            self.refresh_table()

    def update_meeting(self):
        m = self.selected_meeting()
        if not m:
            messagebox.showinfo("Update", "Select a meeting in the table first.")
            return
        fields = self.read_form()
        if fields:
            m.update(fields)
            self.save()
            self.refresh_table()
            self.tree.selection_set(m["id"])

    def delete_meeting(self):
        m = self.selected_meeting()
        if not m:
            messagebox.showinfo("Delete", "Select a meeting in the table first.")
            return
        if messagebox.askyesno("Delete", f"Delete '{m['name']}'?"):
            self.meetings.remove(m)
            self.save()
            self.refresh_table()
            self.clear_form()

    def clear_form(self):
        self.tree.selection_remove(self.tree.selection())
        self.name_var.set("")
        self.link_var.set("")
        self.time_var.set("09:00")
        self.enabled_var.set(True)
        for i, v in enumerate(self.day_vars):
            v.set(i < 5)

    def open_now(self):
        m = self.selected_meeting()
        if not m:
            messagebox.showinfo("Open now", "Select a meeting in the table first.")
            return
        self.open_link(m["link"], manual=True)

    # ---------------- browser ----------------
    def on_browser_picked(self, _event=None):
        self.settings["browser_path"] = self.browser_options.get(self.browser_var.get(), "")
        self.save()

    def choose_browser(self):
        path = filedialog.askopenfilename(title="Select your browser's .exe",
                                          filetypes=[("Programs", "*.exe"), ("All files", "*.*")])
        if not path:
            return
        path = os.path.normpath(path)
        label = next((k for k, v in self.browser_options.items() if v == path), f"Custom: {path}")
        self.browser_options[label] = path
        self.browser_box.configure(values=list(self.browser_options))
        self.browser_var.set(label)
        self.on_browser_picked()

    def open_link(self, link, manual=False):
        """Open the link in the chosen browser (or the system default). Never raises."""
        path = self.settings["browser_path"]
        if path and not os.path.isfile(path):
            msg = (f"The chosen browser no longer exists:\n{path}\n\n"
                   "The link was opened in your system default browser instead. "
                   "Please choose a browser again.")
            if manual:
                messagebox.showwarning("Browser not found", msg)
            else:
                self.show_notice("Chosen browser not found - used the system default. Choose a browser again.", 120)
            path = ""
        try:
            if path:
                webbrowser.register("meetingopener", None, webbrowser.BackgroundBrowser(path))
                ok = webbrowser.get("meetingopener").open(link)
            else:
                ok = webbrowser.open(link)
            if not ok:
                raise RuntimeError("no browser accepted the link")
        except Exception as e:
            if manual:
                messagebox.showerror("Could not open link", str(e))
            else:
                self.show_notice(f"Could not open the link: {e}", 120)

    # ---------------- settings handlers ----------------
    def early_minutes(self):
        try:
            return min(60, max(0, int(self.early_var.get())))
        except (tk.TclError, ValueError):
            return 0

    def on_early_changed(self):
        self.settings["early_minutes"] = self.early_minutes()
        self.save()

    def on_dark_toggled(self):
        self.settings["dark_mode"] = self.dark_var.get()
        self.apply_theme()
        self.save()

    def toggle_startup(self):
        """Create or delete a shortcut in the Windows Startup folder."""
        try:
            if self.startup_var.get():
                if getattr(sys, "frozen", False):                  # running as the built .exe
                    target, args = sys.executable, "--minimized"
                else:                                              # running as a .py script
                    pyw = Path(sys.executable).with_name("pythonw.exe")
                    target = str(pyw if pyw.exists() else sys.executable)
                    args = f'"{Path(__file__).resolve()}" --minimized'
                STARTUP_DIR.mkdir(parents=True, exist_ok=True)
                q = lambda s: str(s).replace("'", "''")            # escape for PowerShell
                ps = ("$s=(New-Object -ComObject WScript.Shell).CreateShortcut('%s');"
                      "$s.TargetPath='%s';$s.Arguments='%s';$s.Save()" % (q(SHORTCUT), q(target), q(args)))
                subprocess.run(["powershell", "-NoProfile", "-Command", ps], check=True,
                               creationflags=0x08000000)           # CREATE_NO_WINDOW
            elif SHORTCUT.exists():
                SHORTCUT.unlink()
        except Exception as e:
            self.startup_var.set(SHORTCUT.exists())
            messagebox.showerror("Start with Windows", f"Could not change the startup shortcut:\n{e}")

    def on_close(self):
        if messagebox.askyesno("Quit MeetingOpener?",
                               "If you quit, meetings will NOT open automatically.\n\n"
                               "Yes = quit    No = keep running (minimised)"):
            self.root.destroy()
        else:
            self.root.iconify()

    # ---------------- scheduler ----------------
    def tick(self):
        """Runs once a second. Uses root.after (like setTimeout), so the UI never freezes."""
        self.root.after(1000, self.tick)        # schedule the next tick FIRST so an error can't stop it
        try:
            now = datetime.now()
            early = timedelta(minutes=self.early_minutes())
            for m in self.meetings:
                if not m["enabled"]:
                    continue
                # yesterday/today/tomorrow covers meetings that are opened early across midnight
                for when in occurrences(m, now, (-1, 0, 1)):
                    open_at = when - early
                    key = (m["id"], when.isoformat())
                    if open_at <= now < open_at + timedelta(seconds=GRACE_SECONDS):
                        # inside the window: open once. A late start/wake-up is fine up to 2 min;
                        # anything older never matches, so missed meetings are skipped.
                        if key not in self.fired:
                            self.fired.add(key)
                            self.open_link(m["link"])
                    elif open_at - timedelta(seconds=60) <= now < open_at and key not in self.warned:
                        self.warned.add(key)
                        self.show_popup(m["name"])
            # forget old bookkeeping so the sets don't grow forever
            cutoff = now - timedelta(days=2)
            self.fired = {k for k in self.fired if datetime.fromisoformat(k[1]) > cutoff}
            self.warned = {k for k in self.warned if datetime.fromisoformat(k[1]) > cutoff}
            self.update_status(now)
        except Exception as e:                  # keep the app alive no matter what
            self.status_var.set(f"Scheduler error: {e}")

    def update_status(self, now):
        if now < self.notice_until:
            self.status_var.set(self.notice)
            return
        early = timedelta(minutes=self.early_minutes())
        best = None
        for m in self.meetings:
            if m["enabled"]:
                for when in occurrences(m, now, range(0, 8)):
                    open_at = when - early
                    if open_at > now and (best is None or open_at < best[0]):
                        best = (open_at, m["name"])
        if best:
            self.status_var.set(f"Next: {best[1]}, in {format_delta(best[0] - now)}")
        else:
            self.status_var.set("No upcoming meetings (add one or enable one above).")

    def show_notice(self, text, seconds):
        self.notice = text
        self.notice_until = datetime.now() + timedelta(seconds=seconds)

    def show_popup(self, name):
        """Small always-on-top reminder 1 minute before the link opens."""
        win = tk.Toplevel(self.root)
        win.title("Meeting soon")
        win.attributes("-topmost", True)
        win.resizable(False, False)
        ttk.Label(win, text=f"'{name}' opens in 1 minute", padding=20).pack()
        ttk.Button(win, text="OK", command=win.destroy).pack(pady=(0, 14))
        win.after(15000, lambda: win.winfo_exists() and win.destroy())


if __name__ == "__main__":
    tk_root = tk.Tk()
    App(tk_root)
    tk_root.mainloop()