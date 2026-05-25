from pynput import keyboard
from handlers import on_key_press, on_key_release

# ─────────────────────────────────────────────
#  KEYBOARD
def run_keyboard_listener(stop_event):
    with keyboard.Listener(
        on_press=on_key_press,
        on_release=on_key_release
    ) as listener:
        stop_event.wait()   # Block until tray quits
        listener.stop()
 