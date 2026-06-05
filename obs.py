"""
obs.py — OBS WebSocket Client
-------------------------------
Maintains a persistent connection to OBS WebSocket (v5, port 4455).
Exposes get_recording_timestamp() for use in listeners.py.

Returns None if:
    - OBS is not running
    - OBS is not recording
    - Connection is lost

No password required — disable auth in OBS:
    Tools → WebSocket Server Settings → uncheck Enable Authentication
"""

import json
import time
import threading
import websocket  # pip install websocket-client


OBS_URL      = "ws://localhost:4455"
RETRY_DELAY  = 5    # seconds between reconnect attempts
POLL_INTERVAL = 0.5  # seconds between GetRecordStatus polls while recording


# ─── OBS WebSocket v5 opcode constants ───────────────────────────────────────

OP_HELLO        = 0
OP_IDENTIFY     = 1
OP_IDENTIFIED   = 2
OP_EVENT        = 5
OP_REQUEST      = 6
OP_REQUEST_RESP = 7


# ─── State ────────────────────────────────────────────────────────────────────

_lock         = threading.Lock()
_ws           = None    # Active WebSocket connection
_connected    = False   # Identified and ready
_recording    = False   # Whether OBS is currently recording
_rec_timecode = None    # Latest timecode e.g. "00:01:23.456"
_poll_thread  = None    # Background polling thread


# ─── Public API ───────────────────────────────────────────────────────────────

def get_recording_timestamp():
    """
    Returns the current OBS recording timecode string, or None if
    OBS is not running or not recording.

    Example: "00:04:23.120"
    """
    with _lock:
        if not _connected or not _recording:
            return None
        return _rec_timecode


def is_connected():
    with _lock:
        return _connected


# ─── Polling ──────────────────────────────────────────────────────────────────

def _poll_record_status(stop_event):
    """
    Continuously polls GetRecordStatus while recording is active.
    This keeps _rec_timecode fresh since RecordStateChanged only
    fires on start/stop — not every frame.
    """
    while not stop_event.is_set():
        with _lock:
            should_poll = _connected and _recording
            ws = _ws

        if should_poll and ws:
            try:
                ws.send(json.dumps({
                    "op": OP_REQUEST,
                    "d": {
                        "requestType": "GetRecordStatus",
                        "requestId":   "poll"
                    }
                }))
            except Exception:
                pass

        time.sleep(POLL_INTERVAL)


# ─── WebSocket handlers ───────────────────────────────────────────────────────

def _on_open(ws):
    pass  # OBS sends Hello automatically


def _on_message(ws, raw):
    global _connected, _recording, _rec_timecode

    try:
        msg = json.loads(raw)
    except json.JSONDecodeError:
        return

    op   = msg.get("op")
    data = msg.get("d", {})

    # ── Hello → Identify (no auth, subscribe to all default events) ───────────
    if op == OP_HELLO:
        ws.send(json.dumps({
            "op": OP_IDENTIFY,
            "d": {"rpcVersion": 1}
            # No eventSubscriptions = subscribe to all non-high-volume events
        }))

    # ── Identified → query current record state ───────────────────────────────
    elif op == OP_IDENTIFIED:
        with _lock:
            _connected = True
        ws.send(json.dumps({
            "op": OP_REQUEST,
            "d": {"requestType": "GetRecordStatus", "requestId": "init"}
        }))

    # ── Request response ──────────────────────────────────────────────────────
    elif op == OP_REQUEST_RESP:
        req_type  = data.get("requestType")
        resp      = data.get("responseData", {})
        status    = data.get("requestStatus", {})

        if not status.get("result"):
            return

        if req_type == "GetRecordStatus":
            with _lock:
                _recording    = resp.get("outputActive", False)
                _rec_timecode = resp.get("outputTimecode") if _recording else None

    # ── Events ────────────────────────────────────────────────────────────────
    elif op == OP_EVENT:
        event_type = data.get("eventType")
        event_data = data.get("eventData", {})

        if event_type == "RecordStateChanged":
            with _lock:
                _recording    = event_data.get("outputActive", False)
                _rec_timecode = event_data.get("outputTimecode") if _recording else None


def _on_error(ws, error):
    pass  # Reconnect loop handles this


def _on_close(ws, close_status_code, close_msg):
    global _connected, _recording, _rec_timecode
    with _lock:
        _connected    = False
        _recording    = False
        _rec_timecode = None


# ─── Connection loop ──────────────────────────────────────────────────────────

def _connect_once():
    global _ws
    try:
        ws = websocket.WebSocketApp(
            OBS_URL,
            on_open=_on_open,
            on_message=_on_message,
            on_error=_on_error,
            on_close=_on_close,
        )
        _ws = ws
        ws.run_forever()
    except Exception:
        pass
    finally:
        _ws = None


def run_obs_client(stop_event):
    """
    Starts the background poll thread, then loops connecting to OBS.
    Silently retries if OBS isn't running.
    """
    global _poll_thread

    # Start the polling thread once — it runs for the daemon's lifetime
    _poll_thread = threading.Thread(
        target=_poll_record_status,
        args=(stop_event,),
        daemon=True
    )
    _poll_thread.start()

    while not stop_event.is_set():
        _connect_once()
        # Wait before retrying
        for _ in range(RETRY_DELAY * 10):
            if stop_event.is_set():
                return
            time.sleep(0.1)
