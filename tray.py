"""
tray.py — System Tray Icon
---------------------------
Draws the tray icon and handles the right-click menu.
Edit the icon color or menu items here.
"""

import threading
import pystray
from pystray import MenuItem as item
from PIL import Image, ImageDraw


def create_icon():
    """Draw a simple circle as the tray icon. Change fill color to customize."""
    size = 64
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    draw.ellipse([4, 4, size - 4, size - 4], fill=(70, 130, 180, 255))
    return img


def show_status(icon, item):
    """Tray menu → Show Status popup."""
    import ctypes
    def _show():
        ctypes.windll.user32.MessageBoxW(
            0,
            "Daemon is running.\n\nListening for MPV events via IPC pipe.\nPipe: \\\\.\\pipe\\mpv",
            "Daemon Status",
            0x40  # MB_ICONINFORMATION
        )
    threading.Thread(target=_show, daemon=True).start()


def on_quit(icon, item):
    """Tray menu → Quit."""
    icon.stop()


def run_tray(stop_event):
    """Run the system tray icon. Blocks until the user quits."""
    icon = pystray.Icon(
        name="daemon",
        icon=create_icon(),
        title="MPV Daemon",
        menu=pystray.Menu(
            item("Show Status", show_status),
            item("Quit", on_quit),
        )
    )
    icon.run()
    stop_event.set()  # Signal listener thread to shut down
