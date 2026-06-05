"""
handlers.py — Your Logic Goes Here
------------------------------------
This is the only file you need to edit.

Handlers only fire when OBS is running AND recording.
If OBS is inactive, events are silently ignored.

Timestamps:
    mpv_ts  — position in the video file, in seconds (float)
    obs_ts  — position in the OBS recording, as a timecode string "HH:MM:SS.mmm"

Utility:
    _fmt(seconds) — converts MPV seconds to "MM:SS.ss" string
"""


def _fmt(seconds):
    """Format MPV seconds to MM:SS.ss — handy utility."""
    if seconds is None:
        return "unknown"
    m, s = divmod(seconds, 60)
    return f"{int(m):02}:{s:05.2f}"


def on_connect():
    """Called when the daemon successfully connects to MPV (no OBS check here)."""
    # TODO: Add your logic here
    print("Connected to MPV.")
    pass


def on_disconnect():
    """Called when MPV closes or the pipe is lost (no OBS check here)."""
    # TODO: Add your logic here
    print("Disconnected from MPV.")
    pass


def on_play(mpv_ts: float, obs_ts: str):
    """
    Called when playback resumes AND OBS is recording.

    mpv_ts  — video position in seconds  e.g. 263.4
    obs_ts  — OBS recording timecode     e.g. "00:04:23.120"
    """
    # TODO: Add your logic here
    # Example:
    # print(f"[PLAY]  MPV @ {_fmt(mpv_ts)}  |  OBS @ {obs_ts}")
    print(f"[PLAY]  MPV @ {_fmt(mpv_ts)}  |  OBS @ {obs_ts}")
    pass


def on_pause(mpv_ts: float, obs_ts: str):
    """
    Called when playback is paused AND OBS is recording.

    mpv_ts  — video position in seconds  e.g. 263.4
    obs_ts  — OBS recording timecode     e.g. "00:04:23.120"
    """
    # TODO: Add your logic here
    # Example:
    # print(f"[PAUSE] MPV @ {_fmt(mpv_ts)}  |  OBS @ {obs_ts}")
    print(f"[PAUSE] MPV @ {_fmt(mpv_ts)}  |  OBS @ {obs_ts}")
    pass


def on_seek(mpv_ts: float, obs_ts: str):
    """
    Called when a seek completes AND OBS is recording.

    mpv_ts  — landed video position in seconds  e.g. 120.0
    obs_ts  — OBS recording timecode            e.g. "00:02:05.440"
    """
    # TODO: Add your logic here
    # Example:
    # print(f"[SEEK]  MPV → {_fmt(mpv_ts)}  |  OBS @ {obs_ts}")
    print(f"[SEEK]  MPV → {_fmt(mpv_ts)}  |  OBS @ {obs_ts}")
    pass


def on_file_open(path: str):
    """Called when a new file starts playing (no OBS check — always fires)."""
    # TODO: Add your logic here
    print(f"Now playing: {path}")
    pass


def on_file_end():
    """Called when the current file ends or is closed (no OBS check — always fires)."""
    # TODO: Add your logic here
    print("File ended.")
    pass


def on_shutdown():
    """Called when MPV sends a shutdown event (no OBS check — always fires)."""
    # TODO: Add your logic here
    print("MPV is shutting down.")
    pass
