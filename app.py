import os
import sys
import time
import traceback
from pathlib import Path

# ── Log directory ──────────────────────────────────────────────────────────
# In a frozen (PyInstaller) build, log beside the EXE.
# In dev mode, log inside the project's logs/ folder (cwd).
def _get_log_dir() -> Path:
    if getattr(sys, "frozen", False):
        base = Path(sys.executable).parent
    else:
        base = Path.cwd()
    d = base / "logs"
    try:
        d.mkdir(parents=True, exist_ok=True)
    except Exception:
        pass
    return d

_LOG_DIR = _get_log_dir()

def log_pipeline_event(phase: str, status: str = "START", detail: str = ""):
    """Write a timestamped entry to both startup.log and conversion.log."""
    timestamp = time.strftime("%Y-%m-%d %H:%M:%S")
    log_line = f"[{timestamp}] [{phase}] [{status}] {detail}\n"
    for filename in ("startup.log", "conversion.log"):
        try:
            with open(_LOG_DIR / filename, "a", encoding="utf-8") as f:
                f.write(log_line)
        except Exception:
            pass
    # Safe stdout print — None in windowed (console=False) builds
    if sys.stdout is not None:
        try:
            print(log_line.strip())
        except Exception:
            pass

# Legacy alias used by main_window.py imports
log_startup = log_pipeline_event

# ── Global unhandled-exception handler ────────────────────────────────────
def _global_exception_handler(exc_type, exc_value, exc_tb):
    """Catch any unhandled exception, write crash.log, show a popup dialog."""
    if issubclass(exc_type, KeyboardInterrupt):
        sys.__excepthook__(exc_type, exc_value, exc_tb)
        return

    tb_str = "".join(traceback.format_exception(exc_type, exc_value, exc_tb))
    log_pipeline_event("CRASH", "CRITICAL", f"{exc_type.__name__}: {exc_value}")

    # Write dedicated crash.log
    try:
        crash_path = _LOG_DIR / "crash.log"
        with open(crash_path, "a", encoding="utf-8") as f:
            f.write(f"\n{'=' * 60}\n")
            f.write(f"CRASH REPORT — {time.strftime('%Y-%m-%d %H:%M:%S')}\n")
            f.write(f"{'=' * 60}\n")
            f.write(tb_str)
            f.write("\n")
    except Exception:
        pass

    # Show a user-friendly error dialog (no terminal required)
    try:
        import tkinter as tk
        import tkinter.messagebox as mb
        root = tk.Tk()
        root.withdraw()
        mb.showerror(
            "AI Document Preprocessor — Unexpected Error",
            f"An unexpected error occurred.\n\n"
            f"{exc_type.__name__}: {exc_value}\n\n"
            f"Details saved to:\n  logs\\crash.log",
        )
        root.destroy()
    except Exception:
        pass

sys.excepthook = _global_exception_handler

# ── Splash screen ──────────────────────────────────────────────────────────
def _show_splash() -> None:
    """Display a brief dark 'Initializing…' splash while Flet loads."""
    try:
        import tkinter as tk

        splash = tk.Tk()
        splash.overrideredirect(True)        # Borderless, no title bar
        splash.configure(bg="#0D1322")
        splash.attributes("-topmost", True)

        # Centre on primary monitor
        sw = splash.winfo_screenwidth()
        sh = splash.winfo_screenheight()
        w, h = 360, 130
        splash.geometry(f"{w}x{h}+{(sw - w) // 2}+{(sh - h) // 2}")

        tk.Label(
            splash,
            text="AI Document Preprocessor",
            font=("Segoe UI", 13, "bold"),
            fg="#00B4D8",
            bg="#0D1322",
        ).pack(pady=(26, 6))

        tk.Label(
            splash,
            text="Initializing…",
            font=("Segoe UI", 10),
            fg="#8892A4",
            bg="#0D1322",
        ).pack()

        splash.update()                      # Force immediate render

        # Auto-close after 2.5 s; Flet window will be visible by then
        splash.after(2500, splash.quit)
        splash.mainloop()
        splash.destroy()
    except Exception:
        pass   # Splash is cosmetic — fail silently if tkinter unavailable

# ── Resource path helper (PyInstaller _MEIPASS support) ───────────────────
def resource_path(relative):
    if getattr(sys, "_MEIPASS", None):
        return Path(sys._MEIPASS) / relative
    return Path(".") / relative

# ── Heavy imports (after splash, so they don't delay first pixel) ──────────
import flet as ft
from ui.theme import COLOR_BG, COLOR_ACCENT_INDIGO
from ui.main_window import MainWindow

# ── Flet page initializer ─────────────────────────────────────────────────
def main(page: ft.Page):
    log_pipeline_event("UI init", "STAGE", "Flet page callback received.")
    page.title          = "AI Document Preprocessor"
    page.theme_mode     = ft.ThemeMode.DARK
    page.bgcolor        = COLOR_BG
    page.window_width   = 1220
    page.window_height  = 860
    page.window_min_width  = 1000
    page.window_min_height = 700
    page.window_resizable  = True
    page.padding           = 22
    page.theme = ft.Theme(
        font_family="system-ui",
        color_scheme_seed=COLOR_ACCENT_INDIGO,
        visual_density=ft.VisualDensity.COMFORTABLE,
    )
    log_pipeline_event("UI init", "STAGE", "Initializing MainWindow orchestrator…")
    orchestrator = MainWindow(page)
    page.add(orchestrator)
    page.update()
    log_pipeline_event("UI init", "SUCCESS", "MainWindow mounted successfully.")

# ── Entry point ────────────────────────────────────────────────────────────
if __name__ == "__main__":
    log_pipeline_event("app boot", "START", "Entry point reached.")
    try:
        _show_splash()                            # Show splash while Flet initializes
        log_pipeline_event("UI init", "START", "Starting Flet event loop.")
        ft.run(main)
        log_pipeline_event("UI init", "SUCCESS", "Flet event loop exited cleanly.")
    except Exception as e:
        tb = traceback.format_exc()
        log_pipeline_event("app boot", "CRITICAL_ERROR",
                           f"Startup failed: {e}\n{tb}")
        # Trigger global handler for popup display
        raise
