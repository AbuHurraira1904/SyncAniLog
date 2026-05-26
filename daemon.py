"""
daemon.py — Entry Point
------------------------
Starts the MPV IPC listener and system tray icon.
Run this file to launch the daemon.

Usage:
    python daemon.py

Build as silent .exe:
    pyinstaller --noconsole --onefile daemon.py
"""

import threading
from tray import run_tray
from listeners import run_mpv_listener


if __name__ == "__main__":
    stop_event = threading.Event()

    # Start MPV IPC listener in a background thread
    mpv_thread = threading.Thread(
        target=run_mpv_listener,
        args=(stop_event,),
        daemon=True
    )
    mpv_thread.start()

    # Run tray icon on the main thread (required on Windows)
    run_tray(stop_event)
