import threading

from PIL import Image, ImageDraw
import pystray
from pystray import MenuItem as item 
 
# ─────────────────────────────────────────────
#  TRAY ICON
# ─────────────────────────────────────────────
 
def create_tray_icon():
    """Draw a simple colored circle as the tray icon."""
    size = 64
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    # Filled circle — change color to whatever you like
    draw.ellipse([4, 4, size - 4, size - 4], fill=(70, 130, 180, 255))
    return img
 
 
def on_show_status(icon, item):
    """Tray menu → Show Status (customize as needed)."""
    import ctypes
    def show():
        ctypes.windll.user32.MessageBoxW(
            0,
            "Daemon is running.\n\nKeyboard and mouse hooks are active.",
            "Daemon Status",
            0x40
        )
    threading.Thread(target=show, daemon=True).start()
 
 
def on_quit(icon, item):
    """Tray menu → Quit: stop listeners and exit."""
    icon.stop()
 
 
def run_tray(stop_event):
    """Run the system tray icon (blocking until quit)."""
    icon = pystray.Icon(
        name="daemon",
        icon=create_tray_icon(),
        title="Daemon",  # Tooltip on hover
        menu=pystray.Menu(
            item("Show Status", on_show_status),
            item("Quit", on_quit),
        )
    )
    icon.run()
    stop_event.set()  # Signal listeners to stop when tray exits