r"""
listeners.py — MPV IPC Listener
---------------------------------
Connects to MPV's named pipe, subscribes to property changes,
and dispatches events to handlers.py.

MPV must be launched with:
    mpv --input-ipc-server=\\.\pipe\mpv <file>

Or add this line to mpv.conf (recommended):
    input-ipc-server=\\.\pipe\mpv
"""

import json
import time
import win32file
import win32pipe
import pywintypes
import handlers
import obs


PIPE_NAME   = r"\\.\pipe\mpv"
RETRY_DELAY = 3  # seconds between reconnect attempts

# Request ID reserved for get_property queries
_TIME_POS_REQUEST_ID = 99


# ─── OBS-aware fire helper ────────────────────────────────────────────────────

def _fire(handler, *args):
    """
    Call a handler only if OBS is active and recording.
    Appends the current OBS recording timestamp as the last argument.
    Silently skips if OBS is not running or not recording.
    """
    obs_ts = obs.get_recording_timestamp()
    if obs_ts is None:
        return  # OBS not running or not recording — skip
    handler(*args, obs_ts)


# ─── Properties to observe ───────────────────────────────────────────────────

OBSERVED_PROPERTIES = [
    ("pause", 1),   # True = paused, False = playing
    ("path",  2),   # Current file path
]


# ─── IPC helpers ─────────────────────────────────────────────────────────────

# Shared pipe handle — set once connected, used by query helpers
_pipe = None


def send(payload: dict):
    """Send a JSON command to MPV over the pipe."""
    if _pipe is None:
        return
    message = json.dumps(payload) + "\n"
    win32file.WriteFile(_pipe, message.encode())


def subscribe_properties():
    """Ask MPV to notify us when our observed properties change."""
    for prop_name, observe_id in OBSERVED_PROPERTIES:
        send({"command": ["observe_property", observe_id, prop_name]})


def query_time_pos():
    """
    Request time-pos from MPV synchronously.
    MPV will send back a response with request_id=99 which dispatch() catches.
    We use a flag + value pattern since we're on a single read thread.
    """
    send({"command": ["get_property", "time-pos"], "request_id": _TIME_POS_REQUEST_ID})


# ─── State ────────────────────────────────────────────────────────────────────

_state = {
    "paused":       None,
    "path":         None,
    "seeking":      False,   # True between 'seek' and 'playback-restart'
    "pending_time": None,    # time-pos value returned after seek completes
}


# ─── Event dispatcher ─────────────────────────────────────────────────────────

def dispatch(event: dict):
    """Route an MPV event or response to the appropriate handler."""
    event_name = event.get("event")
    observe_id = event.get("id")
    request_id = event.get("request_id")
    data       = event.get("data")
    error      = event.get("error")

    # ── get_property response (time-pos query) ────────────────────────────────
    if request_id == _TIME_POS_REQUEST_ID:
        if error == "success" and isinstance(data, (int, float)):
            if _state["seeking"]:
                # Seek just completed — report the landed timestamp
                _state["seeking"] = False
                _fire(handlers.on_seek, data)
            # else: it was a play/pause timestamp query — handled inline below
        return

    if error and error != "success":
        return  # Ignore other error responses

    # ── Property change events ────────────────────────────────────────────────
    if event_name == "property-change":

        if observe_id == 1:  # pause
            if data is True and _state["paused"] is not True:
                _state["paused"] = True
                # Query time-pos; on_pause will be called from the response handler
                _pause_resume_query("pause")
            elif data is False and _state["paused"] is not False:
                _state["paused"] = False
                _pause_resume_query("play")

        elif observe_id == 2:  # path
            if data and data != _state["path"]:
                _state["path"] = data
                handlers.on_file_open(data)

    # ── Named events ──────────────────────────────────────────────────────────
    elif event_name == "seek":
        # Seek started — wait for playback-restart to get the landed position
        _state["seeking"] = True

    elif event_name == "playback-restart":
        if _state["seeking"]:
            # Seek has landed — query time-pos now
            query_time_pos()

    elif event_name == "end-file":
        _state["paused"]  = None
        _state["path"]    = None
        _state["seeking"] = False
        handlers.on_file_end()

    elif event_name == "shutdown":
        handlers.on_shutdown()


# ─── Play/Pause timestamp helper ──────────────────────────────────────────────

# We need to know whether the pending time-pos query is for play or pause.
# Use a small queue since events arrive on a single thread.
_pending_action = []   # holds "play" or "pause"


def _pause_resume_query(action: str):
    """Send a time-pos query tagged with the play/pause action."""
    _pending_action.append(action)
    send({"command": ["get_property", "time-pos"], "request_id": _TIME_POS_REQUEST_ID + 1})


def dispatch_time_for_action(event: dict):
    """Handle time-pos responses for play/pause events."""
    request_id = event.get("request_id")
    data       = event.get("data")
    error      = event.get("error")

    if request_id == _TIME_POS_REQUEST_ID + 1 and _pending_action:
        action = _pending_action.pop(0)
        ts = data if (error == "success" and isinstance(data, (int, float))) else None
        if action == "pause":
            _fire(handlers.on_pause, ts)
        elif action == "play":
            _fire(handlers.on_play, ts)


# ─── Main listener loop ───────────────────────────────────────────────────────

def _connect_and_listen(stop_event):
    global _pipe

    try:
        _pipe = win32file.CreateFile(
            PIPE_NAME,
            win32file.GENERIC_READ | win32file.GENERIC_WRITE,
            0, None,
            win32file.OPEN_EXISTING,
            0, None
        )
        win32pipe.SetNamedPipeHandleState(
            _pipe,
            win32pipe.PIPE_READMODE_MESSAGE,
            None, None
        )
    except pywintypes.error:
        _pipe = None
        return False  # MPV not running yet

    handlers.on_connect()
    subscribe_properties()

    buffer = ""
    try:
        while not stop_event.is_set():
            try:
                _, raw = win32file.ReadFile(_pipe, 4096)
                buffer += raw.decode(errors="replace")
                while "\n" in buffer:
                    line, buffer = buffer.split("\n", 1)
                    line = line.strip()
                    if line:
                        try:
                            event = json.loads(line)
                            dispatch_time_for_action(event)
                            dispatch(event)
                        except json.JSONDecodeError:
                            pass
            except pywintypes.error:
                break
    finally:
        win32file.CloseHandle(_pipe)
        _pipe = None
        handlers.on_disconnect()

    return True


def run_mpv_listener(stop_event):
    """
    Main listener loop with auto-reconnect.
    Keeps retrying until MPV opens, then reconnects whenever it's closed.
    """
    while not stop_event.is_set():
        connected = _connect_and_listen(stop_event)
        if not connected:
            time.sleep(RETRY_DELAY)
        else:
            time.sleep(1)
