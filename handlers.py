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