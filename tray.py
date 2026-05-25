from PIL import Image, ImageDraw
from tray import create_tray_icon, on_show_status
import pystray
from pystray import MenuItem as item

# ─────────────────────────────────────────────
#  EVENT HANDLERS — Add your logic here
# ─────────────────────────────────────────────
 
def on_key_press(key):
    """Called when any key is pressed."""
    try:
        # Regular character key
        char = key.char
        # TODO: Add your logic here
        # Example: print(f"Key pressed: {char}")
    except AttributeError:
        # Special key (Ctrl, Alt, F1, etc.)
        special = key
        # TODO: Add your logic here
        # Example: print(f"Special key: {special}")
 
 
def on_key_release(key):
    """Called when any key is released."""
    # TODO: Add your logic here
    pass
 
 
def on_mouse_click(x, y, button, pressed):
    """Called on mouse button press or release."""
    if pressed:
        # TODO: Add your logic here
        # Example: print(f"Mouse clicked at ({x}, {y}) with {button}")
        pass
 
 
def on_mouse_move(x, y):
    """Called when the mouse moves. High frequency — keep logic light."""
    # TODO: Add your logic here (be careful, fires very often)
    pass
 
 
def on_mouse_scroll(x, y, dx, dy):
    """Called when the mouse wheel is scrolled."""
    # TODO: Add your logic here
    pass
 
 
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
    ctypes.windll.user32.MessageBoxW(
        0,
        "Daemon is running.\n\nKeyboard and mouse hooks are active.",
        "Daemon Status",
        0x40  # MB_ICONINFORMATION
    )
 
 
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