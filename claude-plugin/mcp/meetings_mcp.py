"""Alertness Meetings / Reuniones Bautistas Historicos: MCP server (stdio) for YOUR OWN self-hosted instance.

Lets Claude check the server, list live rooms, open a meeting room, schedule one-time or recurring meetings,
list or delete schedules, and list recordings. It talks only to the server named in MEETINGS_URL (default
http://127.0.0.1:8765) and authenticates with MEETINGS_ADMIN_PASSWORD. Python standard library only.

It never publishes recordings, never starts a live stream and never changes streaming settings: those stay
in the host's own browser.
"""
import json
import os
import sys
import urllib.error
import urllib.parse
import urllib.request

VERSION = "0.1.0"
BASE = (os.environ.get("MEETINGS_URL") or "http://127.0.0.1:8765").rstrip("/")
PASSWORD = os.environ.get("MEETINGS_ADMIN_PASSWORD") or ""
BRANDS = ("alertness", "bh")


class ApiError(Exception):
    pass


def api(method, path, body=None, auth=True, raw=False):
    url = BASE + path
    data = json.dumps(body).encode("utf-8") if body is not None else None
    headers = {"Accept": "application/json", "User-Agent": "alertness-meetings-mcp/" + VERSION}
    if data is not None:
        headers["Content-Type"] = "application/json"
    if auth:
        if not PASSWORD:
            raise ApiError("MEETINGS_ADMIN_PASSWORD is not set for this plugin. Set it to your server's host "
                           "password (see the server's .env or .admin_secret) and restart Claude.")
        headers["Authorization"] = "Bearer " + PASSWORD
    req = urllib.request.Request(url, data=data, method=method, headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=20) as r:
            payload = r.read()
    except urllib.error.HTTPError as e:
        if e.code == 401:
            raise ApiError("The server refused the host password (HTTP 401). Check MEETINGS_ADMIN_PASSWORD.")
        if e.code == 429:
            raise ApiError("Too many failed logins from this address; wait a minute and try again.")
        raise ApiError(f"HTTP {e.code} from {path}")
    except (urllib.error.URLError, OSError) as e:
        raise ApiError(f"Cannot reach the meetings server at {BASE} ({getattr(e, 'reason', e)}). "
                       "Is it running? Set MEETINGS_URL if it is not on this machine.")
    if raw:
        return payload.decode("utf-8", errors="replace")
    return json.loads(payload.decode("utf-8") or "{}")


def join_url(code, brand):
    return f"{BASE}/?room={urllib.parse.quote(code)}&brand={brand}"


def brand_of(args):
    b = str(args.get("brand") or "alertness").strip().lower()
    return b if b in BRANDS else "alertness"


# --- tools -------------------------------------------------------------------------------------------------

def t_status(args):
    h = api("GET", "/api/health", auth=False)
    return {k: h.get(k) for k in ("ok", "version", "service", "activeRooms", "activeParticipants", "ffmpegReady")} \
        | {"server": BASE}


def t_list_rooms(args):
    q = f"?brand={brand_of(args)}" if args.get("brand") else ""
    rooms = api("GET", "/api/rooms" + q, auth=False).get("rooms", [])
    for r in rooms:
        r["joinUrl"] = join_url(r.get("code", ""), r.get("brand", "alertness"))
    return {"rooms": rooms}


def t_create_room(args):
    brand = brand_of(args)
    body = {"brand": brand, "title": str(args.get("title") or ""), "code": str(args.get("code") or ""),
            "passcode": str(args.get("passcode") or ""), "waitingRoom": bool(args.get("waiting_room", False))}
    res = api("POST", "/api/rooms", body)
    room = res.get("room", {})
    return {"room": room, "existing": bool(res.get("existing")), "joinUrl": join_url(room.get("code", ""), brand),
            "hostNote": "Open the join link in a browser where you are signed in with Host Login to run the "
                        "meeting as host. Guests need only the link (and the passcode, if one was set)."}


def t_list_schedules(args):
    q = f"?brand={brand_of(args)}" if args.get("brand") else ""
    items = api("GET", "/api/schedules" + q).get("schedules", [])
    for s in items:
        s["joinUrl"] = join_url(s.get("code", ""), s.get("brand", "alertness"))
        s["icsUrl"] = f"{BASE}/api/schedules/{urllib.parse.quote(s.get('id', ''))}/ics"
    return {"schedules": items}


def t_schedule(args):
    brand = brand_of(args)
    body = {"brand": brand, "title": str(args.get("title") or ""), "code": str(args.get("code") or ""),
            "recurrence": str(args.get("recurrence") or "once"), "days": list(args.get("days") or []),
            "date": str(args.get("date") or ""), "time": str(args.get("time") or "11:00"),
            "durationMin": int(args.get("duration_min") or 60), "waitingRoom": bool(args.get("waiting_room", False)),
            "passcode": str(args.get("passcode") or ""), "notes": str(args.get("notes") or "")}
    s = api("POST", "/api/schedules", body).get("schedule", {})
    s["joinUrl"] = join_url(s.get("code", ""), brand)
    s["icsUrl"] = f"{BASE}/api/schedules/{urllib.parse.quote(s.get('id', ''))}/ics"
    return {"schedule": s}


def t_delete_schedule(args):
    sid = str(args.get("id") or "").strip()
    if not sid:
        raise ApiError("id is required (from list_schedules).")
    return api("DELETE", "/api/schedules/" + urllib.parse.quote(sid))


def t_list_recordings(args):
    res = api("GET", "/api/recordings")
    return {"recordings": res.get("recordings", []), "ivooxRssUrl": res.get("ivooxRssUrl")}


BRAND_PROP = {"type": "string", "enum": list(BRANDS),
              "description": "alertness = English 'Alertness Meetings'; bh = Spanish 'Reuniones Bautistas Históricos'."}
TOOLS = [
    ("meetings_status", "Check that the self-hosted meetings server is up: version, live rooms and participants.",
     {}, [], t_status, True),
    ("list_active_rooms", "List meeting rooms that are live right now, with participant counts and join links.",
     {"brand": BRAND_PROP}, [], t_list_rooms, True),
    ("create_meeting_room", "Open a meeting room now and return its join link. Reuses a room that is already live "
     "under the same code.",
     {"title": {"type": "string", "description": "Meeting title (up to 80 characters)."},
      "brand": BRAND_PROP,
      "code": {"type": "string", "description": "Optional fixed room code, e.g. 'bible-study'."},
      "passcode": {"type": "string", "description": "Optional passcode guests must enter."},
      "waiting_room": {"type": "boolean", "description": "Hold guests in a waiting room until the host admits them."}},
     [], t_create_room, False),
    ("list_schedules", "List scheduled one-time and recurring meetings, with join and calendar (.ics) links.",
     {"brand": BRAND_PROP}, [], t_list_schedules, True),
    ("schedule_meeting", "Create a one-time or recurring scheduled meeting with a permanent room code; returns the "
     "join link and a calendar (.ics) link. Times are in the server's local time.",
     {"title": {"type": "string"}, "brand": BRAND_PROP,
      "recurrence": {"type": "string", "enum": ["once", "daily", "weekly", "monthly"]},
      "days": {"type": "array", "items": {"type": "integer", "minimum": 0, "maximum": 6},
               "description": "For weekly meetings: weekdays, 0 = Sunday ... 6 = Saturday."},
      "date": {"type": "string", "description": "YYYY-MM-DD (for once or monthly)."},
      "time": {"type": "string", "description": "HH:MM, 24-hour."},
      "duration_min": {"type": "integer", "minimum": 15, "maximum": 480},
      "code": {"type": "string", "description": "Optional permanent room code."},
      "passcode": {"type": "string"}, "waiting_room": {"type": "boolean"},
      "notes": {"type": "string", "description": "Up to 300 characters."}},
     ["title", "recurrence", "time"], t_schedule, False),
    ("delete_schedule", "Delete one scheduled meeting by its id (from list_schedules). Cannot be undone.",
     {"id": {"type": "string"}}, ["id"], t_delete_schedule, False),
    ("list_recordings", "List the server's recordings (MP4/MP3 readiness and which were published to the podcast "
     "feed). Read-only: it never publishes or uploads anything.",
     {}, [], t_list_recordings, True),
]
BY_NAME = {t[0]: t for t in TOOLS}


def tool_defs():
    out = []
    for name, desc, props, req, _fn, ro in TOOLS:
        out.append({"name": name, "description": desc,
                    "inputSchema": {"type": "object", "properties": props, "required": req,
                                    "additionalProperties": False},
                    "annotations": {"readOnlyHint": ro, "destructiveHint": name == "delete_schedule",
                                    "openWorldHint": False}})
    return out


# --- JSON-RPC over stdio (one JSON message per line) --------------------------------------------------------

def reply(mid, result=None, error=None):
    msg = {"jsonrpc": "2.0", "id": mid}
    if error is not None:
        msg["error"] = error
    else:
        msg["result"] = result
    sys.stdout.write(json.dumps(msg, ensure_ascii=False) + "\n")
    sys.stdout.flush()


def handle(msg):
    method, mid, params = msg.get("method"), msg.get("id"), msg.get("params") or {}
    if mid is None:  # notification (e.g. notifications/initialized): no reply
        return
    if method == "initialize":
        reply(mid, {"protocolVersion": params.get("protocolVersion") or "2025-06-18",
                    "capabilities": {"tools": {}},
                    "serverInfo": {"name": "alertness-meetings", "version": VERSION}})
    elif method == "ping":
        reply(mid, {})
    elif method == "tools/list":
        reply(mid, {"tools": tool_defs()})
    elif method == "tools/call":
        t = BY_NAME.get(params.get("name"))
        if not t:
            reply(mid, error={"code": -32602, "message": f"Unknown tool: {params.get('name')}"})
            return
        try:
            out = t[4](params.get("arguments") or {})
            reply(mid, {"content": [{"type": "text", "text": json.dumps(out, ensure_ascii=False, indent=1)}],
                        "isError": False})
        except ApiError as e:
            reply(mid, {"content": [{"type": "text", "text": str(e)}], "isError": True})
        except Exception as e:  # never crash the server on one bad call
            reply(mid, {"content": [{"type": "text", "text": f"Unexpected error: {type(e).__name__}: {e}"}],
                        "isError": True})
    else:
        reply(mid, error={"code": -32601, "message": f"Method not found: {method}"})


def main():
    try:
        sys.stdin.reconfigure(encoding="utf-8")
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        try:
            msg = json.loads(line)
        except json.JSONDecodeError:
            reply(None, error={"code": -32700, "message": "Parse error"})
            continue
        handle(msg)


if __name__ == "__main__":
    main()
