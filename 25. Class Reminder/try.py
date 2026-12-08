"""STAGE 1 - minimal MeetingOpener: one hardcoded meeting, opened in the chosen browser.

Edit the three settings below, run `python stage1_minimal.py`, and wait.
"""
import tkinter as tk
import webbrowser
from datetime import datetime, timedelta

# ---- EDIT THESE -------------------------------------------------------------
MEETING_LINK = "https://zoom.us/j/1234567890"      # or a zoommtg:// link
BROWSER_PATH = r"C:\Program Files\Google\Chrome\Application\chrome.exe"  # "" = system default
OPEN_AT = (datetime.now() + timedelta(minutes=1)).strftime("%H:%M")      # default: 1 min from now
# -----------------------------------------------------------------------------

root = tk.Tk()
root.title("MeetingOpener - stage 1")
label = tk.Label(root, padx=30, pady=20, font=("Segoe UI", 12))
label.pack()
fired_for = None  # remembers which minute we already opened, so we never open twice


def open_meeting():
    if BROWSER_PATH:
        # Teach Python about this browser, then use it (like registering a handler in JS)
        webbrowser.register("chosen", None, webbrowser.BackgroundBrowser(BROWSER_PATH))
        webbrowser.get("chosen").open(MEETING_LINK)
    else:
        webbrowser.open(MEETING_LINK)


def tick():
    """Runs every second via root.after (same idea as setTimeout in JS). No threads."""
    global fired_for
    now = datetime.now()
    label.config(text=f"Now {now:%H:%M:%S}  |  will open at {OPEN_AT}")
    minute_key = now.strftime("%Y-%m-%d %H:%M")
    if now.strftime("%H:%M") == OPEN_AT and fired_for != minute_key:
        fired_for = minute_key
        open_meeting()
    root.after(1000, tick)


tick()
root.mainloop()