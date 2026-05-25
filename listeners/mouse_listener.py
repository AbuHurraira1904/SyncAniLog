from pynput import mouse
from handlers import on_mouse_click, on_mouse_move, on_mouse_scroll

# ─────────────────────────────────────────────
#  MOUSE
def run_mouse_listener(stop_event):
    with mouse.Listener(
        on_click=on_mouse_click,
        on_move=on_mouse_move,
        on_scroll=on_mouse_scroll
    ) as listener:
        stop_event.wait()   # Block until tray quits
        listener.stop()