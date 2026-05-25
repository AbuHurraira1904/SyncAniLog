import threading
from listeners.keyboard_listener import run_keyboard_listener
from listeners.mouse_listener import run_mouse_listener
from tray import run_tray

# ─────────────────────────────────────────────
#  ENTRY POINT
# ─────────────────────────────────────────────
 
if __name__ == "__main__":
    stop_event = threading.Event()
 
    # Start keyboard and mouse listeners in background threads
    kb_thread = threading.Thread(target=run_keyboard_listener, args=(stop_event,), daemon=True)
    ms_thread = threading.Thread(target=run_mouse_listener,    args=(stop_event,), daemon=True)
    kb_thread.start()
    ms_thread.start()
 
    # Run tray icon on the main thread (required on Windows)
    run_tray(stop_event)
 