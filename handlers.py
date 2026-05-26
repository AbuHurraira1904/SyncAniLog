"""
handlers.py — Your Logic Goes Here
------------------------------------
This is the only file you need to edit.
Each function is called automatically when the corresponding MPV event fires.

Timestamps are in seconds (float). Format them however you like:
    minutes, seconds = divmod(timestamp, 60)
    print(f"{int(minutes):02}:{seconds:05.2f}")

Available handlers:
    on_connect()             — Daemon successfully connected to MPV pipe
    on_disconnect()          — MPV was closed or pipe was lost
    on_play(timestamp)       — Playback resumed; timestamp = position in seconds
    on_pause(timestamp)      — Playback paused; timestamp = position in seconds
    on_seek(timestamp)       — Seek completed; timestamp = landed position in seconds
    on_file_open(path)       — A new file started playing
    on_file_end()            — Current file ended or was closed
    on_shutdown()            — MPV is shutting down
"""


def _fmt(seconds):
    """Format a timestamp in seconds to MM:SS.ss — handy utility."""
    if seconds is None:
        return "unknown"
    m, s = divmod(seconds, 60)
    h, m = divmod(m, 60)
    return f"{int(h):02}:{int(m):02}:{s:05.3f}"


def on_connect():
    """Called when the daemon successfully connects to MPV."""
    # TODO: Add your logic here
    print("MPV event handler connected. Ready to receive events.")
    pass


def on_disconnect():
    """Called when MPV closes or the pipe is lost."""
    # TODO: Add your logic here
    print("MPV event handler disconnected. No longer receiving events.")
    pass


def on_play(timestamp: float):
    """Called when playback resumes. timestamp = current position in seconds."""
    # TODO: Add your logic here
    # Example: print(f"Play  @ {_fmt(timestamp)}")
    print(f"Play  @ {_fmt(timestamp)}")
    pass


def on_pause(timestamp: float):
    """Called when playback is paused. timestamp = current position in seconds."""
    # TODO: Add your logic here
    # Example: print(f"Pause @ {_fmt(timestamp)}")
    print(f"Pause @ {_fmt(timestamp)}")
    pass


def on_seek(timestamp: float):
    """Called when a seek completes. timestamp = landed position in seconds."""
    # TODO: Add your logic here
    # Example: print(f"Seek  → {_fmt(timestamp)}")
    print(f"Seek  → {_fmt(timestamp)}")
    pass


def on_file_open(path: str):
    """Called when a new file starts playing. path = full file path."""
    # TODO: Add your logic here
    # Example: print(f"Now playing: {path}")
    print(f"Now playing: {path}")
    pass


def on_file_end():
    """Called when the current file ends or is closed."""
    # TODO: Add your logic here
    print("File ended.")
    pass


def on_shutdown():
    """Called when MPV sends a shutdown event."""
    # TODO: Add your logic here
    print("MPV is shutting down.")
    pass
