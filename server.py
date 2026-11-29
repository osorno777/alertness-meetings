# -*- coding: utf-8 -*-
"""
Reuniones Bautistas Históricos / Alertness Meetings — v2.0 (Zoom-Class WebRTC Suite)
- Multi-party WebRTC mesh signaling (camera/mic/screen share/virtual backgrounds/rename/DM chat/reactions)
- Host controls: Admit Directly OR Waiting Room (Admit / Admit All / Deny), Lock, Mute/Mute All, Rename any participant, Remove, End for All
- Scheduled & Recurring Fixed-Schedule Meetings (persisted in meetings_db.json + .ics Calendar download)
- Live RTMP/RTMPS simulcast to YouTube Live, Facebook Live, and Custom RTMP via ffmpeg (/ws/stream)
- Server-side Recording upload -> automatic MP4 (YouTube/Facebook) + 192 kbps MP3 (iVoox) + live iVoox RSS feed (/feed/ivoox.xml) + YouTube/Facebook upload workers
- Installable PWA (/manifest.webmanifest + /sw.js) AND downloadable Windows/Mac/Linux desktop apps (/download/*)
"""
from __future__ import annotations

import asyncio
import datetime
import hashlib
import hmac
import ipaddress
import json
import os
import secrets
import socket
import ssl
import time
from collections import defaultdict
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from aiohttp import WSMsgType, web

import media_pipeline as MP

BASE_DIR = Path(__file__).resolve().parent
STATIC_DIR = BASE_DIR / "static"
CERTS_DIR = BASE_DIR / "certs"
DB_FILE = BASE_DIR / "meetings_db.json"
ADMIN_SECRET_FILE = BASE_DIR / ".admin_secret"
HTTP_PORT = int(MP.read_dotenv_val("MEETINGS_HTTP_PORT") or "8765")
HTTPS_PORT = int(MP.read_dotenv_val("MEETINGS_HTTPS_PORT") or "8766")
BIND_HOST = MP.read_dotenv_val("MEETINGS_HOST") or "127.0.0.1"
ENABLE_LAN_HTTPS = (BIND_HOST in ("0.0.0.0", "::")) or (MP.read_dotenv_val("MEETINGS_ENABLE_LAN_HTTPS") == "1")
VALID_BRANDS = {"bh", "alertness"}
SESSION_COOKIE = "meetings_host_session"
TRUST_PROXY = MP.read_dotenv_val("MEETINGS_TRUST_PROXY") == "1"
SESSION_TTL_SEC = 12 * 3600
_LOGIN_FAILS: dict[str, list[float]] = defaultdict(list)


def _load_or_init_admin_password() -> tuple[str, str]:
    pw = MP.read_dotenv_val("MEETINGS_ADMIN_PASSWORD")
    if pw and pw.strip().lower().startswith("change-me"):
        # The .env.example placeholder is public; never accept it as a real password.
        print("[meetings] MEETINGS_ADMIN_PASSWORD is still the .env.example placeholder: ignored; "
              "using .admin_secret instead. Set a real password in .env.", flush=True)
        pw = ""
    if pw:
        return pw, "env"
    if ADMIN_SECRET_FILE.is_file():
        saved = ADMIN_SECRET_FILE.read_text(encoding="utf-8", errors="ignore").strip()
        if saved:
            return saved, ".admin_secret"
    gen = secrets.token_urlsafe(18)
    ADMIN_SECRET_FILE.write_text(gen + "\n", encoding="utf-8")
    return gen, ".admin_secret (auto-generated)"


ADMIN_PASSWORD, ADMIN_PASSWORD_SOURCE = _load_or_init_admin_password()
_SESSION_SECRET_RAW = MP.read_dotenv_val("MEETINGS_SESSION_SECRET")
SESSION_SECRET: bytes = (
    _SESSION_SECRET_RAW.encode("utf-8") if _SESSION_SECRET_RAW else secrets.token_bytes(32)
)


def _sign_session(exp_ts: int) -> str:
    msg = f"host:{exp_ts}".encode("ascii")
    sig = hmac.new(SESSION_SECRET, msg, hashlib.sha256).hexdigest()
    return f"{exp_ts}.{sig}"


def _verify_session(cookie_val: str) -> bool:
    if not cookie_val or "." not in cookie_val:
        return False
    ts_s, sig = cookie_val.split(".", 1)
    if not ts_s.isdigit():
        return False
    exp_ts = int(ts_s)
    if exp_ts < int(time.time()):
        return False
    expected = hmac.new(SESSION_SECRET, f"host:{exp_ts}".encode("ascii"), hashlib.sha256).hexdigest()
    return hmac.compare_digest(sig, expected)


def _client_ip(request: web.Request) -> str:
    # X-Forwarded-For can be forged by any caller; trust it only behind a declared reverse proxy.
    fwd = request.headers.get("X-Forwarded-For", "").split(",")[0].strip() if TRUST_PROXY else ""
    return fwd or (request.remote or "local")


def is_host_authenticated(request: web.Request) -> bool:
    auth_hdr = request.headers.get("Authorization", "")
    if auth_hdr.startswith("Bearer "):
        tok = auth_hdr[7:].strip()
        ip = _client_ip(request)
        now = time.time()
        _LOGIN_FAILS[ip] = [t for t in _LOGIN_FAILS[ip] if now - t < 60.0]
        if len(_LOGIN_FAILS[ip]) >= 10:
            return False  # same limit as /api/auth/login
        if tok and secrets.compare_digest(tok, ADMIN_PASSWORD):
            return True
        _LOGIN_FAILS[ip].append(now)
    return _verify_session(request.cookies.get(SESSION_COOKIE, ""))


def require_host(request: web.Request) -> None:
    if not is_host_authenticated(request):
        raise web.HTTPUnauthorized(
            text=json.dumps({"error": "host_auth_required", "message": "Host login required."}),
            content_type="application/json",
        )


async def handle_auth_status(request: web.Request) -> web.Response:
    return web.json_response({"authenticated": is_host_authenticated(request), "authRequired": True})


async def handle_auth_login(request: web.Request) -> web.Response:
    ip = _client_ip(request)
    now = time.time()
    recent = [t for t in _LOGIN_FAILS[ip] if now - t < 60.0]
    _LOGIN_FAILS[ip] = recent
    if len(recent) >= 10:
        return web.json_response({"error": "too_many_attempts"}, status=429)
    try:
        data = await request.json()
    except Exception:
        data = {}
    pw = str(data.get("password") or "")
    if not pw or not secrets.compare_digest(pw, ADMIN_PASSWORD):
        _LOGIN_FAILS[ip].append(now)
        return web.json_response({"authenticated": False, "error": "invalid_password"}, status=401)
    _LOGIN_FAILS.pop(ip, None)
    exp = int(now) + SESSION_TTL_SEC
    resp = web.json_response({"authenticated": True, "expiresAt": exp * 1000})
    is_https = (request.headers.get("X-Forwarded-Proto") or request.scheme) == "https"
    resp.set_cookie(
        SESSION_COOKIE,
        _sign_session(exp),
        max_age=SESSION_TTL_SEC,
        httponly=True,
        samesite="Lax",
        secure=is_https,
        path="/",
    )
    return resp


async def handle_auth_logout(request: web.Request) -> web.Response:
    resp = web.json_response({"authenticated": False})
    resp.del_cookie(SESSION_COOKIE, path="/")
    return resp


def detect_lan_ip() -> str:
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))
        ip = s.getsockname()[0]
        s.close()
        return ip
    except Exception:
        return "127.0.0.1"


def ensure_self_signed_cert(lan_ip: str) -> tuple[Path, Path] | None:
    CERTS_DIR.mkdir(parents=True, exist_ok=True)
    crt, key, meta = CERTS_DIR / "lan.crt", CERTS_DIR / "lan.key", CERTS_DIR / "lan_ip.txt"
    if crt.is_file() and key.is_file() and meta.is_file() and meta.read_text(encoding="utf-8").strip() == lan_ip:
        return crt, key
    try:
        from cryptography import x509
        from cryptography.hazmat.primitives import hashes, serialization
        from cryptography.hazmat.primitives.asymmetric import rsa
        from cryptography.x509.oid import NameOID

        priv = rsa.generate_private_key(public_exponent=65537, key_size=2048)
        subject = issuer = x509.Name([
            x509.NameAttribute(NameOID.ORGANIZATION_NAME, "Alertness Meetings / Bautistas Historicos"),
            x509.NameAttribute(NameOID.COMMON_NAME, lan_ip),
        ])
        sans: list[x509.GeneralName] = [
            x509.DNSName("localhost"),
            x509.IPAddress(ipaddress.IPv4Address("127.0.0.1")),
        ]
        try:
            sans.append(x509.IPAddress(ipaddress.ip_address(lan_ip)))
        except ValueError:
            pass
        now = datetime.datetime.now(datetime.timezone.utc)
        cert = (
            x509.CertificateBuilder()
            .subject_name(subject).issuer_name(issuer).public_key(priv.public_key())
            .serial_number(x509.random_serial_number())
            .not_valid_before(now - datetime.timedelta(days=1))
            .not_valid_after(now + datetime.timedelta(days=365))
            .add_extension(x509.SubjectAlternativeName(sans), critical=False)
            .sign(priv, hashes.SHA256())
        )
        key.write_bytes(priv.private_bytes(serialization.Encoding.PEM, serialization.PrivateFormat.TraditionalOpenSSL, serialization.NoEncryption()))
        crt.write_bytes(cert.public_bytes(serialization.Encoding.PEM))
        meta.write_text(lan_ip, encoding="utf-8")
        return crt, key
    except Exception as exc:
        print(f"[meetings] LAN HTTPS cert skipped: {exc}", flush=True)
        return None


def gen_room_code() -> str:
    alphabet = "abcdefghjkmnpqrstuvwxyz23456789"
    part = lambda n: "".join(secrets.choice(alphabet) for _ in range(n))
    return f"{part(3)}-{part(4)}-{part(3)}"


def clean_code(raw: str) -> str:
    return "".join(c for c in (raw or "").strip().lower() if c.isalnum() or c in "-_")[:48]


# --- Persistent DB (Scheduled/Recurring Meetings + Recordings) ---------------

DEFAULT_SCHEDULES = [
    {
        "id": "bh-domingo",
        "brand": "bh",
        "title": "Culto Dominical — Bautistas Históricos",
        "code": "culto-dominical",
        "recurrence": "weekly",
        "days": [0],  # 0=Sun..6=Sat
        "date": "",
        "time": "11:00",
        "durationMin": 90,
        "waitingRoom": False,
        "passcode": "",
        "autoRecord": True,
        "notes": "Reunión semanal todos los domingos.",
    },
    {
        "id": "bh-miercoles",
        "brand": "bh",
        "title": "Estudio Bíblico y Oración",
        "code": "estudio-biblico",
        "recurrence": "weekly",
        "days": [3],
        "date": "",
        "time": "19:30",
        "durationMin": 60,
        "waitingRoom": True,
        "passcode": "",
        "autoRecord": True,
        "notes": "Estudio bíblico fijo cada miércoles.",
    },
    {
        "id": "al-briefing",
        "brand": "alertness",
        "title": "Alertness Weekly Executive Briefing",
        "code": "alertness-briefing",
        "recurrence": "weekly",
        "days": [1],
        "date": "",
        "time": "09:00",
        "durationMin": 45,
        "waitingRoom": True,
        "passcode": "",
        "autoRecord": False,
        "notes": "Recurring weekly Alertness AI / Books briefing.",
    },
]


def load_db() -> dict[str, Any]:
    if DB_FILE.is_file():
        try:
            d = json.loads(DB_FILE.read_text(encoding="utf-8"))
            if isinstance(d, dict):
                d.setdefault("schedules", list(DEFAULT_SCHEDULES))
                d.setdefault("recordings", [])
                return d
        except Exception:
            pass
    d = {"schedules": list(DEFAULT_SCHEDULES), "recordings": []}
    save_db(d)
    return d


def save_db(d: dict[str, Any]) -> None:
    tmp = DB_FILE.with_suffix(".tmp")
    tmp.write_text(json.dumps(d, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    tmp.replace(DB_FILE)


# --- Live Room & Peer State --------------------------------------------------

@dataclass
class Peer:
    peer_id: str
    name: str
    ws: web.WebSocketResponse
    joined_at: float = field(default_factory=time.time)
    muted: bool = False
    video_off: bool = False
    hand_raised: bool = False
    sharing: bool = False
    speaking: bool = False
    vbg: str = "none"

    def public_info(self, host_id: str | None) -> dict[str, Any]:
        return {
            "peerId": self.peer_id,
            "name": self.name,
            "isHost": self.peer_id == host_id,
            "muted": self.muted,
            "videoOff": self.video_off,
            "handRaised": self.hand_raised,
            "sharing": self.sharing,
            "speaking": self.speaking,
            "vbg": self.vbg,
        }


@dataclass
class Room:
    code: str
    title: str
    brand: str = "alertness"
    passcode: str = ""
    waiting_room: bool = False
    locked: bool = False
    host_token: str = field(default_factory=lambda: secrets.token_urlsafe(18))
    host_id: str | None = None
    created_at: float = field(default_factory=time.time)
    peers: dict[str, Peer] = field(default_factory=dict)
    waiting: dict[str, Peer] = field(default_factory=dict)
    chat: list[dict[str, Any]] = field(default_factory=list)
    live_targets: list[str] = field(default_factory=list)

    def summary(self) -> dict[str, Any]:
        return {
            "code": self.code,
            "title": self.title,
            "brand": self.brand,
            "participants": len(self.peers),
            "waitingCount": len(self.waiting),
            "locked": self.locked,
            "waitingRoom": self.waiting_room,
            "hasPasscode": bool(self.passcode),
            "liveTargets": list(self.live_targets),
            "createdAt": int(self.created_at * 1000),
        }


ROOMS: dict[str, Room] = {}
LAN_IP = detect_lan_ip()


async def send_json(ws: web.WebSocketResponse, payload: dict[str, Any]) -> None:
    if not ws.closed:
        try:
            await ws.send_json(payload)
        except Exception:
            pass


async def broadcast(room: Room, payload: dict[str, Any], exclude: str | None = None) -> None:
    tasks = [send_json(peer.ws, payload) for pid, peer in list(room.peers.items()) if pid != exclude]
    if tasks:
        await asyncio.gather(*tasks, return_exceptions=True)


async def notify_host_waiting(room: Room) -> None:
    if not room.host_id or room.host_id not in room.peers:
        return
    queue = [{"peerId": p.peer_id, "name": p.name, "since": int(p.joined_at * 1000)} for p in room.waiting.values()]
    await send_json(room.peers[room.host_id].ws, {"type": "waiting_queue", "queue": queue})


async def admit_peer_to_room(room: Room, peer: Peer, make_host: bool = False) -> None:
    if make_host or room.host_id is None:
        room.host_id = peer.peer_id
    existing = [p.public_info(room.host_id) for p in room.peers.values()]
    room.peers[peer.peer_id] = peer
    await send_json(peer.ws, {
        "type": "joined",
        "peerId": peer.peer_id,
        "room": room.summary(),
        "isHost": peer.peer_id == room.host_id,
        "hostToken": room.host_token if peer.peer_id == room.host_id else None,
        "peers": existing,
        "chat": room.chat[-100:],
    })
    await broadcast(room, {
        "type": "peer_joined",
        "peer": peer.public_info(room.host_id),
        "room": room.summary(),
    }, exclude=peer.peer_id)
    if peer.peer_id == room.host_id:
        await notify_host_waiting(room)


def cleanup_empty_rooms() -> None:
    now = time.time()
    for code in [c for c, r in ROOMS.items() if not r.peers and not r.waiting and (now - r.created_at) > 3600]:
        ROOMS.pop(code, None)


def request_origin(request: web.Request) -> str:
    scheme = (request.headers.get("X-Forwarded-Proto") if TRUST_PROXY else None) or request.scheme
    host = (request.headers.get("X-Forwarded-Host") if TRUST_PROXY else None) or request.host
    return f"{scheme}://{host}"


# --- HTTP Endpoints ----------------------------------------------------------

async def handle_index(request: web.Request) -> web.StreamResponse:
    return web.FileResponse(STATIC_DIR / "index.html")


async def handle_sw(request: web.Request) -> web.StreamResponse:
    return web.FileResponse(STATIC_DIR / "sw.js", headers={"Service-Worker-Allowed": "/"})


async def handle_manifest(request: web.Request) -> web.Response:
    brand = request.query.get("brand", "alertness").lower()
    if brand not in VALID_BRANDS:
        brand = "alertness"
    if brand == "bh":
        manifest = {
            "name": "Reuniones Bautistas Históricos",
            "short_name": "Reuniones BH",
            "description": "Videoconferencias, predicaciones y estudios bíblicos de Bautistas Históricos.",
            "start_url": "/?brand=bh",
            "display": "standalone",
            "background_color": "#0c1726",
            "theme_color": "#0c1726",
            "icons": [
                {"src": "/static/icon-bh-192.png", "sizes": "192x192", "type": "image/png", "purpose": "any maskable"},
                {"src": "/static/icon-bh-512.png", "sizes": "512x512", "type": "image/png", "purpose": "any maskable"},
            ],
        }
    else:
        manifest = {
            "name": "Alertness Meetings",
            "short_name": "Alertness",
            "description": "HD video meetings, screen sharing, recording, and live streaming by Alertness AI.",
            "start_url": "/?brand=alertness",
            "display": "standalone",
            "background_color": "#081320",
            "theme_color": "#081320",
            "icons": [
                {"src": "/static/icon-alertness-192.png", "sizes": "192x192", "type": "image/png", "purpose": "any maskable"},
                {"src": "/static/icon-alertness-512.png", "sizes": "512x512", "type": "image/png", "purpose": "any maskable"},
            ],
        }
    return web.json_response(manifest, content_type="application/manifest+json")


def handle_brand_redirect(brand: str):
    async def _h(request: web.Request) -> web.StreamResponse:
        qs = f"?brand={brand}"
        room = clean_code(request.query.get("room", ""))
        if room:
            qs += f"&room={room}"
        raise web.HTTPFound("/" + qs)
    return _h


async def handle_room_redirect(request: web.Request) -> web.StreamResponse:
    code = clean_code(request.match_info.get("code", ""))
    brand = request.query.get("brand", "")
    if brand not in VALID_BRANDS:
        brand = ROOMS[code].brand if code in ROOMS else "alertness"
    raise web.HTTPFound(f"/?room={code}&brand={brand}")


async def handle_health(request: web.Request) -> web.Response:
    cleanup_empty_rooms()
    return web.json_response({
        "ok": True,
        "version": "2.1",
        "service": "Reuniones Bautistas Históricos / Alertness Meetings",
        "brands": ["bh", "alertness"],
        "bindHost": BIND_HOST,
        "lanIp": LAN_IP,
        "httpUrl": f"http://localhost:{HTTP_PORT}",
        "httpsUrl": f"https://{LAN_IP}:{HTTPS_PORT}" if ENABLE_LAN_HTTPS else None,
        "authRequired": True,
        "ffmpegReady": bool(MP.find_ffmpeg()),
        "activeRooms": len(ROOMS),
        "activeParticipants": sum(len(r.peers) for r in ROOMS.values()),
    })


async def handle_list_rooms(request: web.Request) -> web.Response:
    cleanup_empty_rooms()
    brand = request.query.get("brand", "").strip().lower()
    rooms = [
        r.summary() for r in sorted(ROOMS.values(), key=lambda x: x.created_at, reverse=True)
        if (not brand or brand not in VALID_BRANDS or r.brand == brand)
    ]
    return web.json_response({"rooms": rooms})


async def handle_create_room(request: web.Request) -> web.Response:
    require_host(request)
    cleanup_empty_rooms()
    try:
        data = await request.json()
    except Exception:
        data = {}
    brand = str(data.get("brand", "alertness")).strip().lower()
    if brand not in VALID_BRANDS:
        brand = "alertness"
    default_title = "Reunión Bautista Histórica" if brand == "bh" else "Alertness Meeting"
    title = str(data.get("title") or "").strip()[:80] or default_title
    code = clean_code(str(data.get("code") or "")) or gen_room_code()
    if code in ROOMS and ROOMS[code].peers:
        return web.json_response({"room": ROOMS[code].summary(), "hostToken": ROOMS[code].host_token, "existing": True})
    room = Room(
        code=code,
        title=title,
        brand=brand,
        passcode=str(data.get("passcode") or "").strip()[:32],
        waiting_room=bool(data.get("waitingRoom", False)),
    )
    ROOMS[code] = room
    return web.json_response({"room": room.summary(), "hostToken": room.host_token, "existing": False})


# --- Schedules (One-Time & Fixed Recurring) + .ics Export --------------------

async def handle_get_schedules(request: web.Request) -> web.Response:
    db = load_db()
    brand = request.query.get("brand", "").strip().lower()
    authed = is_host_authenticated(request)
    items = []
    for s in db["schedules"]:
        if brand and brand in VALID_BRANDS and s.get("brand") != brand:
            continue
        copy_s = dict(s)
        copy_s["hasPasscode"] = bool(copy_s.get("passcode"))
        if not authed:
            copy_s["passcode"] = ""
        items.append(copy_s)
    return web.json_response({"schedules": items})


async def handle_save_schedule(request: web.Request) -> web.Response:
    require_host(request)
    data = await request.json()
    brand = str(data.get("brand", "alertness")).strip().lower()
    if brand not in VALID_BRANDS:
        brand = "alertness"
    sid = clean_code(str(data.get("id") or "")) or ("sch-" + secrets.token_hex(4))
    code = clean_code(str(data.get("code") or "")) or gen_room_code()
    days = [int(d) for d in (data.get("days") or []) if str(d).isdigit() and 0 <= int(d) <= 6]
    item = {
        "id": sid,
        "brand": brand,
        "title": str(data.get("title") or "").strip()[:80] or ("Reunión Programada" if brand == "bh" else "Scheduled Meeting"),
        "code": code,
        "recurrence": str(data.get("recurrence") or "once") if str(data.get("recurrence") or "once") in ("once", "daily", "weekly", "monthly") else "once",
        "days": sorted(set(days)),
        "date": str(data.get("date") or "").strip()[:16],
        "time": str(data.get("time") or "11:00").strip()[:8],
        "durationMin": max(15, min(480, int(data.get("durationMin") or 60))),
        "waitingRoom": bool(data.get("waitingRoom", False)),
        "passcode": str(data.get("passcode") or "").strip()[:32],
        "autoRecord": bool(data.get("autoRecord", False)),
        "notes": str(data.get("notes") or "").strip()[:300],
    }
    db = load_db()
    db["schedules"] = [s for s in db["schedules"] if s.get("id") != sid]
    db["schedules"].insert(0, item)
    save_db(db)
    return web.json_response({"schedule": item})


async def handle_delete_schedule(request: web.Request) -> web.Response:
    require_host(request)
    sid = request.match_info.get("sid", "")
    db = load_db()
    before = len(db["schedules"])
    db["schedules"] = [s for s in db["schedules"] if s.get("id") != sid]
    save_db(db)
    return web.json_response({"deleted": before != len(db["schedules"])})


async def handle_schedule_ics(request: web.Request) -> web.Response:
    sid = request.match_info.get("sid", "")
    db = load_db()
    s = next((x for x in db["schedules"] if x.get("id") == sid), None)
    if not s:
        raise web.HTTPNotFound()
    origin = request_origin(request)
    join_url = f"{origin}/?room={s['code']}&brand={s['brand']}"
    now_dt = datetime.datetime.now()
    hh, mm = (s.get("time") or "11:00").split(":")[:2]
    if s.get("date"):
        try:
            start_dt = datetime.datetime.strptime(f"{s['date']} {hh}:{mm}", "%Y-%m-%d %H:%M")
        except ValueError:
            start_dt = now_dt.replace(hour=int(hh), minute=int(mm), second=0)
    else:
        start_dt = now_dt.replace(hour=int(hh), minute=int(mm), second=0)
    end_dt = start_dt + datetime.timedelta(minutes=int(s.get("durationMin") or 60))
    rrule = ""
    if s["recurrence"] == "daily":
        rrule = "RRULE:FREQ=DAILY\r\n"
    elif s["recurrence"] == "weekly":
        ical_days = ["SU", "MO", "TU", "WE", "TH", "FR", "SA"]
        byday = ",".join(ical_days[d] for d in (s.get("days") or [(start_dt.weekday() + 1) % 7]))  # days use 0 = Sunday
        rrule = f"RRULE:FREQ=WEEKLY;BYDAY={byday}\r\n"
    elif s["recurrence"] == "monthly":
        rrule = "RRULE:FREQ=MONTHLY\r\n"
    include_pass = is_host_authenticated(request) and bool(s.get("passcode"))
    desc = f"Join: {join_url}\\nRoom: {s['code']}" + (f"\\nPasscode: {s['passcode']}" if include_pass else "")
    ics = (
        "BEGIN:VCALENDAR\r\nVERSION:2.0\r\nPRODID:-//Alertness Meetings//ES-EN//EN\r\n"
        "BEGIN:VEVENT\r\n"
        f"UID:{sid}@alertnessmeetings\r\n"
        f"DTSTAMP:{datetime.datetime.now(datetime.timezone.utc).strftime('%Y%m%dT%H%M%SZ')}\r\n"
        f"DTSTART:{start_dt.strftime('%Y%m%dT%H%M%S')}\r\n"
        f"DTEND:{end_dt.strftime('%Y%m%dT%H%M%S')}\r\n"
        f"{rrule}"
        f"SUMMARY:{s['title']}\r\n"
        f"DESCRIPTION:{desc}\r\n"
        f"LOCATION:{join_url}\r\n"
        "END:VEVENT\r\nEND:VCALENDAR\r\n"
    )
    return web.Response(
        text=ics,
        content_type="text/calendar",
        headers={"Content-Disposition": f'attachment; filename="{s["code"]}.ics"'},
    )


# --- Integrations Settings & Recordings / Auto-Upload / iVoox RSS -----------

async def handle_get_integrations(request: web.Request) -> web.Response:
    require_host(request)
    return web.json_response(MP.public_integrations_view())


async def handle_save_integrations(request: web.Request) -> web.Response:
    require_host(request)
    data = await request.json()
    MP.save_integrations(data)
    return web.json_response(MP.public_integrations_view())


async def handle_list_recordings(request: web.Request) -> web.Response:
    require_host(request)
    db = load_db()
    origin = request_origin(request)
    return web.json_response({
        "recordings": db["recordings"],
        "ivooxRssUrl": f"{origin}/feed/ivoox.xml",
    })


async def handle_get_recording_file(request: web.Request) -> web.StreamResponse:
    fname = request.match_info.get("filename", "")
    if not fname or "/" in fname or "\\" in fname or ".." in fname:
        raise web.HTTPNotFound()
    target = (MP.RECORDINGS_DIR / fname).resolve()
    if target.parent != MP.RECORDINGS_DIR.resolve() or not target.is_file():
        raise web.HTTPNotFound()
    if not is_host_authenticated(request):
        # Allow public download ONLY for MP3 files explicitly published to the iVoox RSS feed
        db = load_db()
        pub_ok = fname.endswith(".mp3") and any(
            r.get("mp3") == fname and r.get("ivooxPublished") is True
            for r in db.get("recordings", [])
        )
        if not pub_ok:
            require_host(request)
    return web.FileResponse(target)


async def _process_recording_bg(rec_id: str, webm_path: Path) -> None:
    conv = await asyncio.to_thread(MP.convert_recording_sync, webm_path)
    db = load_db()
    rec = next((r for r in db["recordings"] if r["id"] == rec_id), None)
    if not rec:
        return
    rec["mp4"] = conv.get("mp4")
    rec["mp3"] = conv.get("mp3")
    rec["convertError"] = conv.get("error")
    rec["status"] = "ready"
    cfg = MP.load_integrations()
    rec["ivooxPublished"] = bool(conv.get("mp3") and cfg.get("ivoox_auto_feed", False))
    save_db(db)

    mp4_path = MP.RECORDINGS_DIR / rec["mp4"] if rec.get("mp4") else None
    if mp4_path and mp4_path.is_file():
        if cfg.get("youtube_auto_upload"):
            yt_res = await asyncio.to_thread(MP.upload_to_youtube_sync, mp4_path, rec["title"], rec.get("description", ""), cfg)
            db = load_db()
            r2 = next((r for r in db["recordings"] if r["id"] == rec_id), None)
            if r2:
                r2["uploads"]["youtube"] = yt_res
                save_db(db)
        if cfg.get("facebook_auto_upload"):
            fb_res = await asyncio.to_thread(MP.upload_to_facebook_sync, mp4_path, rec["title"], rec.get("description", ""), cfg)
            db = load_db()
            r2 = next((r for r in db["recordings"] if r["id"] == rec_id), None)
            if r2:
                r2["uploads"]["facebook"] = fb_res
                save_db(db)


async def handle_upload_recording(request: web.Request) -> web.Response:
    require_host(request)
    reader = await request.multipart()
    title, room_code, brand, desc = "Recording", "", "alertness", ""
    rec_id = "rec_" + datetime.datetime.now().strftime("%Y%m%d_%H%M%S") + "_" + secrets.token_hex(3)
    webm_name = f"{rec_id}.webm"
    webm_path = MP.RECORDINGS_DIR / webm_name
    size = 0
    while True:
        part = await reader.next()
        if part is None:
            break
        if part.name == "title":
            title = (await part.text()).strip()[:120] or title
        elif part.name == "roomCode":
            room_code = clean_code(await part.text())
        elif part.name == "brand":
            b = (await part.text()).strip().lower()
            if b in VALID_BRANDS:
                brand = b
        elif part.name == "description":
            desc = (await part.text()).strip()[:2000]
        elif part.name == "file":
            with webm_path.open("wb") as fh:
                while True:
                    chunk = await part.read_chunk(1024 * 256)
                    if not chunk:
                        break
                    fh.write(chunk)
                    size += len(chunk)
    if size == 0:
        return web.json_response({"error": "empty recording"}, status=400)
    entry = {
        "id": rec_id,
        "title": title,
        "roomCode": room_code,
        "brand": brand,
        "description": desc,
        "webm": webm_name,
        "mp4": None,
        "mp3": None,
        "bytes": size,
        "status": "processing",
        "ivooxPublished": False,
        "uploads": {"youtube": None, "facebook": None},
        "createdAt": int(time.time() * 1000),
    }
    db = load_db()
    db["recordings"].insert(0, entry)
    save_db(db)
    asyncio.create_task(_process_recording_bg(rec_id, webm_path))
    return web.json_response({"recording": entry})


async def handle_publish_recording(request: web.Request) -> web.Response:
    require_host(request)
    rec_id = request.match_info.get("rec_id", "")
    data = await request.json()
    target = str(data.get("target") or "").lower()
    db = load_db()
    rec = next((r for r in db["recordings"] if r["id"] == rec_id), None)
    if not rec:
        raise web.HTTPNotFound()
    cfg = MP.load_integrations()
    if target == "ivoox":
        rec["ivooxPublished"] = bool(data.get("enabled", True))
        save_db(db)
        return web.json_response({"ok": True, "recording": rec, "rssUrl": f"{request_origin(request)}/feed/ivoox.xml"})
    mp4_name = rec.get("mp4")
    if not mp4_name or not (MP.RECORDINGS_DIR / mp4_name).is_file():
        return web.json_response({"status": "error", "message": "MP4 still processing or unavailable."}, status=409)
    mp4_path = MP.RECORDINGS_DIR / mp4_name
    if target == "youtube":
        res = await asyncio.to_thread(MP.upload_to_youtube_sync, mp4_path, rec["title"], rec.get("description", ""), cfg)
        rec["uploads"]["youtube"] = res
        save_db(db)
        return web.json_response({"result": res, "recording": rec})
    if target == "facebook":
        res = await asyncio.to_thread(MP.upload_to_facebook_sync, mp4_path, rec["title"], rec.get("description", ""), cfg)
        rec["uploads"]["facebook"] = res
        save_db(db)
        return web.json_response({"result": res, "recording": rec})
    return web.json_response({"error": "unknown target"}, status=400)


async def handle_ivoox_rss(request: web.Request) -> web.Response:
    db = load_db()
    xml = MP.build_ivoox_rss(db["recordings"], request_origin(request), MP.load_integrations())
    return web.Response(text=xml, content_type="application/rss+xml")


# --- Downloadable Client Apps (Windows / Mac / Linux) ------------------------

async def handle_download_client(request: web.Request) -> web.Response:
    platform_id = request.match_info.get("platform", "windows").lower()
    brand = request.query.get("brand", "alertness").lower()
    if brand not in VALID_BRANDS:
        brand = "alertness"
    room = clean_code(request.query.get("room", ""))
    origin = request_origin(request)
    url = f"{origin}/?brand={brand}" + (f"&room={room}" if room else "")
    app_name = "Reuniones Bautistas Historicos" if brand == "bh" else "Alertness Meetings"
    slug = "Reuniones-BH" if brand == "bh" else "Alertness-Meetings"

    if platform_id == "windows":
        body = (
            "@echo off\r\n"
            f"title {app_name}\r\n"
            f'set "URL={url}"\r\n'
            'set "BROWSER="\r\n'
            'if exist "%ProgramFiles(x86)%\\Microsoft\\Edge\\Application\\msedge.exe" set "BROWSER=%ProgramFiles(x86)%\\Microsoft\\Edge\\Application\\msedge.exe"\r\n'
            'if exist "%ProgramFiles%\\Microsoft\\Edge\\Application\\msedge.exe" set "BROWSER=%ProgramFiles%\\Microsoft\\Edge\\Application\\msedge.exe"\r\n'
            'if exist "%ProgramFiles%\\Google\\Chrome\\Application\\chrome.exe" set "BROWSER=%ProgramFiles%\\Google\\Chrome\\Application\\chrome.exe"\r\n'
            'if exist "%LocalAppData%\\BraveSoftware\\Brave-Browser\\Application\\brave.exe" set "BROWSER=%LocalAppData%\\BraveSoftware\\Brave-Browser\\Application\\brave.exe"\r\n'
            'if not defined BROWSER (\r\n'
            '    start "" "%URL%"\r\n'
            '    exit /b 0\r\n'
            ')\r\n'
            f'powershell -NoProfile -Command "$s=(New-Object -ComObject WScript.Shell).CreateShortcut(\'$env:USERPROFILE\\Desktop\\{app_name}.lnk\'); $s.TargetPath=\'%BROWSER%\'; $s.Arguments=\'--app=%URL%\'; $s.Save()" 2>nul\r\n'
            'start "" "%BROWSER%" --app="%URL%"\r\n'
        )
        return web.Response(
            text=body,
            content_type="application/octet-stream",
            headers={"Content-Disposition": f'attachment; filename="{slug}-Windows.cmd"'},
        )
    if platform_id == "mac":
        body = (
            "#!/bin/bash\n"
            f'URL="{url}"\n'
            'if [ -d "/Applications/Google Chrome.app" ]; then\n'
            '  open -na "Google Chrome" --args --app="$URL"\n'
            'elif [ -d "/Applications/Microsoft Edge.app" ]; then\n'
            '  open -na "Microsoft Edge" --args --app="$URL"\n'
            'else\n'
            '  open "$URL"\n'
            'fi\n'
        )
        return web.Response(
            text=body,
            content_type="application/octet-stream",
            headers={"Content-Disposition": f'attachment; filename="{slug}-Mac.command"'},
        )
    if platform_id == "linux":
        body = (
            "[Desktop Entry]\nType=Application\n"
            f"Name={app_name}\n"
            f"Exec=xdg-open {url}\n"
            "Terminal=false\nCategories=Network;AudioVideo;\n"
        )
        return web.Response(
            text=body,
            content_type="application/octet-stream",
            headers={"Content-Disposition": f'attachment; filename="{slug}.desktop"'},
        )
    raise web.HTTPNotFound()


# --- WebSocket: Live RTMP Simulcast (YouTube Live / Facebook Live / Custom) --

async def handle_ws_stream(request: web.Request) -> web.WebSocketResponse:
    ws = web.WebSocketResponse(heartbeat=20.0, max_msg_size=8 * 1024 * 1024)
    await ws.prepare(request)
    bridge: MP.LiveRtmpBridge | None = None
    room: Room | None = None
    try:
        first = await ws.receive()
        if first.type != WSMsgType.TEXT:
            return ws
        cfg_msg = json.loads(first.data)
        code = clean_code(str(cfg_msg.get("room") or ""))
        htok = str(cfg_msg.get("hostToken") or "")
        room = ROOMS.get(code)
        if not room or not secrets.compare_digest(htok, room.host_token):
            await send_json(ws, {"type": "stream_error", "message": "Only the meeting host can live stream."})
            return ws

        saved = MP.load_integrations()
        targets: list[tuple[str, str]] = []
        active_names: list[str] = []
        if cfg_msg.get("youtube"):
            yk = str(cfg_msg.get("youtubeKey") or saved.get("youtube_stream_key") or "").strip()
            yu = str(saved.get("youtube_rtmp_url") or "rtmp://a.rtmp.youtube.com/live2").rstrip("/")
            if yk:
                targets.append(("YouTube Live", f"{yu}/{yk}"))
                active_names.append("YouTube Live")
        if cfg_msg.get("facebook"):
            fk = str(cfg_msg.get("facebookKey") or saved.get("facebook_stream_key") or "").strip()
            fu = str(saved.get("facebook_rtmp_url") or "rtmps://live-api-s.facebook.com:443/rtmp/").rstrip("/")
            if fk:
                targets.append(("Facebook Live", f"{fu}/{fk}"))
                active_names.append("Facebook Live")
        if cfg_msg.get("custom"):
            ck = str(cfg_msg.get("customKey") or saved.get("custom_rtmp_key") or "").strip()
            cu = str(cfg_msg.get("customUrl") or saved.get("custom_rtmp_url") or "").rstrip("/")
            if cu:
                targets.append(("RTMP", f"{cu}/{ck}" if ck else cu))
                active_names.append("Custom RTMP")
        if not targets:
            await send_json(ws, {"type": "stream_error", "message": "Add at least one Stream Key (YouTube Live or Facebook Live) in Settings -> Streaming."})
            return ws

        bridge = MP.LiveRtmpBridge(targets)
        await bridge.start()
        room.live_targets = active_names
        await broadcast(room, {"type": "room_updated", "room": room.summary()})
        await send_json(ws, {"type": "stream_started", "targets": active_names})

        async for msg in ws:
            if msg.type == WSMsgType.BINARY:
                ok = await bridge.write(msg.data)
                if not ok:
                    await send_json(ws, {"type": "stream_error", "message": bridge.last_err or "ffmpeg stopped"})
                    break
            elif msg.type == WSMsgType.TEXT:
                try:
                    j = json.loads(msg.data)
                    if j.get("type") == "stop":
                        break
                except Exception:
                    pass
    except Exception as exc:
        await send_json(ws, {"type": "stream_error", "message": str(exc)})
    finally:
        if bridge:
            await bridge.stop()
        if room:
            room.live_targets = []
            await broadcast(room, {"type": "room_updated", "room": room.summary()})
    return ws


# --- WebSocket: WebRTC Room Signaling ---------------------------------------

async def handle_ws(request: web.Request) -> web.WebSocketResponse:
    ws_authed_host = is_host_authenticated(request)
    ws = web.WebSocketResponse(heartbeat=25.0, max_msg_size=2 * 1024 * 1024)
    await ws.prepare(request)
    peer_id = secrets.token_hex(6)
    current_room: Room | None = None

    try:
        async for msg in ws:
            if msg.type != WSMsgType.TEXT:
                continue
            try:
                data = json.loads(msg.data)
            except Exception:
                continue
            mtype = data.get("type")

            if mtype == "join":
                code = clean_code(str(data.get("room") or "")) or gen_room_code()
                brand = str(data.get("brand") or "alertness").strip().lower()
                if brand not in VALID_BRANDS:
                    brand = "alertness"
                name = str(data.get("name") or "").strip()[:50] or ("Invitado" if brand == "bh" else "Guest")
                passcode = str(data.get("passcode") or "").strip()
                host_token = str(data.get("hostToken") or "").strip()
                title = str(data.get("title") or "").strip()[:80]

                room = ROOMS.get(code)
                is_new = room is None
                if room is None:
                    if not ws_authed_host:
                        await send_json(ws, {"type": "error", "code": "room_not_found"})
                        continue
                    room = Room(
                        code=code,
                        title=title or ("Reunión Bautista Histórica" if brand == "bh" else "Alertness Meeting"),
                        brand=brand,
                        passcode=passcode,
                        waiting_room=bool(data.get("waitingRoom", False)),
                    )
                    ROOMS[code] = room

                is_host = ws_authed_host or (bool(host_token) and secrets.compare_digest(host_token, room.host_token))
                if not is_host:
                    if room.locked:
                        await send_json(ws, {"type": "error", "code": "room_locked"})
                        continue
                    if room.passcode and passcode != room.passcode:
                        await send_json(ws, {"type": "error", "code": "bad_passcode"})
                        continue

                peer = Peer(
                    peer_id=peer_id,
                    name=name,
                    ws=ws,
                    muted=bool(data.get("muted", False)),
                    video_off=bool(data.get("videoOff", False)),
                    vbg=str(data.get("vbg") or "none")[:32],
                )
                current_room = room
                if not is_host and room.waiting_room and room.host_id and room.host_id in room.peers:
                    room.waiting[peer_id] = peer
                    await send_json(ws, {"type": "waiting", "peerId": peer_id, "room": room.summary()})
                    await notify_host_waiting(room)
                else:
                    await admit_peer_to_room(room, peer, make_host=is_host)

            elif current_room is None:
                continue

            elif mtype in ("offer", "answer", "ice"):
                if peer_id not in current_room.peers:
                    continue
                target = current_room.peers.get(str(data.get("to") or ""))
                if target:
                    await send_json(target.ws, {
                        "type": mtype, "from": peer_id,
                        "sdp": data.get("sdp"), "candidate": data.get("candidate"),
                    })

            elif mtype == "state":
                peer = current_room.peers.get(peer_id)
                if not peer:
                    continue
                for attr, key in (("muted", "muted"), ("video_off", "videoOff"), ("hand_raised", "handRaised"), ("sharing", "sharing"), ("speaking", "speaking")):
                    if key in data:
                        setattr(peer, attr, bool(data[key]))
                if "vbg" in data:
                    peer.vbg = str(data["vbg"])[:32]
                if "name" in data:
                    nm = str(data["name"]).strip()[:50]
                    if nm:
                        peer.name = nm
                await broadcast(current_room, {"type": "peer_state", "peer": peer.public_info(current_room.host_id)})

            elif mtype == "rename":
                target_id = str(data.get("peerId") or peer_id)
                new_name = str(data.get("name") or "").strip()[:50]
                if not new_name:
                    continue
                if target_id == peer_id or peer_id == current_room.host_id:
                    target = current_room.peers.get(target_id)
                    if target:
                        target.name = new_name
                        await broadcast(current_room, {"type": "peer_state", "peer": target.public_info(current_room.host_id)})

            elif mtype == "reaction":
                peer = current_room.peers.get(peer_id)
                emoji = str(data.get("emoji") or "").strip()[:8]
                if peer and emoji:
                    await broadcast(current_room, {"type": "reaction", "peerId": peer_id, "name": peer.name, "emoji": emoji})

            elif mtype == "chat":
                peer = current_room.peers.get(peer_id)
                if not peer:
                    continue
                text = str(data.get("text") or "").strip()[:1500]
                if not text:
                    continue
                to_id = str(data.get("to") or "").strip()
                target = current_room.peers.get(to_id) if to_id else None
                entry = {
                    "id": secrets.token_hex(4),
                    "from": peer.peer_id,
                    "name": peer.name,
                    "to": target.peer_id if target else None,
                    "toName": target.name if target else None,
                    "text": text,
                    "ts": int(time.time() * 1000),
                }
                if target:
                    await send_json(peer.ws, {"type": "chat", "message": entry})
                    if target.peer_id != peer.peer_id:
                        await send_json(target.ws, {"type": "chat", "message": entry})
                else:
                    current_room.chat.append(entry)
                    if len(current_room.chat) > 200:
                        current_room.chat = current_room.chat[-200:]
                    await broadcast(current_room, {"type": "chat", "message": entry})

            elif mtype == "admit" and peer_id == current_room.host_id:
                wp = current_room.waiting.pop(str(data.get("peerId") or ""), None)
                if wp:
                    await admit_peer_to_room(current_room, wp, make_host=False)
                await notify_host_waiting(current_room)

            elif mtype == "admit_all" and peer_id == current_room.host_id:
                for wp in list(current_room.waiting.values()):
                    current_room.waiting.pop(wp.peer_id, None)
                    await admit_peer_to_room(current_room, wp, make_host=False)
                await notify_host_waiting(current_room)

            elif mtype == "deny" and peer_id == current_room.host_id:
                wp = current_room.waiting.pop(str(data.get("peerId") or ""), None)
                if wp:
                    await send_json(wp.ws, {"type": "denied"})
                await notify_host_waiting(current_room)

            elif mtype == "host_mute_all" and peer_id == current_room.host_id:
                await broadcast(current_room, {"type": "force_mute", "by": current_room.peers[peer_id].name}, exclude=peer_id)

            elif mtype == "host_mute" and peer_id == current_room.host_id:
                target = current_room.peers.get(str(data.get("peerId") or ""))
                if target and target.peer_id != peer_id:
                    await send_json(target.ws, {"type": "force_mute", "by": current_room.peers[peer_id].name})

            elif mtype == "host_kick" and peer_id == current_room.host_id:
                target = current_room.peers.get(str(data.get("peerId") or ""))
                if target and target.peer_id != peer_id:
                    await send_json(target.ws, {"type": "kicked"})
                    await target.ws.close()

            elif mtype == "host_settings" and peer_id == current_room.host_id:
                if "locked" in data:
                    current_room.locked = bool(data["locked"])
                if "waitingRoom" in data:
                    current_room.waiting_room = bool(data["waitingRoom"])
                if "brand" in data and str(data["brand"]) in VALID_BRANDS:
                    current_room.brand = str(data["brand"])
                if "title" in data:
                    t = str(data["title"]).strip()[:80]
                    if t:
                        current_room.title = t
                await broadcast(current_room, {"type": "room_updated", "room": current_room.summary()})

            elif mtype == "host_end" and peer_id == current_room.host_id:
                await broadcast(current_room, {"type": "meeting_ended", "by": current_room.peers[peer_id].name})
                for p in list(current_room.waiting.values()):
                    await send_json(p.ws, {"type": "meeting_ended"})
                current_room.waiting.clear()
                for p in list(current_room.peers.values()):
                    if p.peer_id != peer_id:
                        await p.ws.close()
                ROOMS.pop(current_room.code, None)
                current_room = None
                break

            elif mtype == "leave":
                break
    finally:
        if current_room is not None:
            current_room.waiting.pop(peer_id, None)
            removed = current_room.peers.pop(peer_id, None)
            if removed:
                if current_room.host_id == peer_id:
                    # Do NOT auto-promote unauthenticated guests to host
                    current_room.host_id = None
                await broadcast(current_room, {
                    "type": "peer_left", "peerId": peer_id,
                    "hostId": current_room.host_id, "room": current_room.summary(),
                })
            else:
                await notify_host_waiting(current_room)
    return ws


@web.middleware
async def security_and_cache_middleware(request: web.Request, handler):
    resp = await handler(request)
    resp.headers.setdefault("X-Content-Type-Options", "nosniff")
    resp.headers.setdefault("Referrer-Policy", "no-referrer")
    resp.headers.setdefault("X-Frame-Options", "SAMEORIGIN")
    p = request.path
    if p in ("/", "/sw.js", "/manifest.webmanifest") or p.startswith("/static/"):
        if not p.endswith((".png", ".jpg", ".jpeg", ".webp")):
            resp.headers["Cache-Control"] = "no-store, no-cache, must-revalidate, max-age=0"
            resp.headers["Pragma"] = "no-cache"
            resp.headers["Expires"] = "0"
    return resp


def create_app() -> web.Application:
    app = web.Application(client_max_size=1024 * 1024 * 1024, middlewares=[security_and_cache_middleware])  # up to 1 GB recordings
    app.router.add_get("/", handle_index)
    app.router.add_get("/sw.js", handle_sw)
    app.router.add_get("/manifest.webmanifest", handle_manifest)
    app.router.add_get("/bh", handle_brand_redirect("bh"))
    app.router.add_get("/reuniones", handle_brand_redirect("bh"))
    app.router.add_get("/alertness", handle_brand_redirect("alertness"))
    app.router.add_get("/room/{code}", handle_room_redirect)
    app.router.add_get("/download/{platform}", handle_download_client)
    app.router.add_get("/feed/ivoox.xml", handle_ivoox_rss)
    app.router.add_get("/api/health", handle_health)
    app.router.add_get("/api/auth/status", handle_auth_status)
    app.router.add_post("/api/auth/login", handle_auth_login)
    app.router.add_post("/api/auth/logout", handle_auth_logout)
    app.router.add_get("/api/rooms", handle_list_rooms)
    app.router.add_post("/api/rooms", handle_create_room)
    app.router.add_get("/api/schedules", handle_get_schedules)
    app.router.add_post("/api/schedules", handle_save_schedule)
    app.router.add_delete("/api/schedules/{sid}", handle_delete_schedule)
    app.router.add_get("/api/schedules/{sid}/ics", handle_schedule_ics)
    app.router.add_get("/api/integrations", handle_get_integrations)
    app.router.add_post("/api/integrations", handle_save_integrations)
    app.router.add_get("/api/recordings", handle_list_recordings)
    app.router.add_post("/api/recordings", handle_upload_recording)
    app.router.add_post("/api/recordings/{rec_id}/publish", handle_publish_recording)
    app.router.add_get("/recordings/{filename}", handle_get_recording_file)
    app.router.add_get("/ws", handle_ws)
    app.router.add_get("/ws/stream", handle_ws_stream)
    app.router.add_static("/static", STATIC_DIR, show_index=False)
    return app


async def serve() -> None:
    app = create_app()
    runner = web.AppRunner(app)
    await runner.setup()

    await web.TCPSite(runner, BIND_HOST, HTTP_PORT).start()
    if BIND_HOST == "127.0.0.1":
        try:
            await web.TCPSite(runner, "::1", HTTP_PORT).start()
        except OSError:
            pass
    print(f"[meetings v2.1] HTTP  -> http://{BIND_HOST}:{HTTP_PORT}  (auth={ADMIN_PASSWORD_SOURCE}, ffmpeg={MP.find_ffmpeg() or 'missing'})", flush=True)
    print(f"                BH    -> http://localhost:{HTTP_PORT}/?brand=bh", flush=True)
    print(f"                Alert -> http://localhost:{HTTP_PORT}/?brand=alertness", flush=True)

    if ENABLE_LAN_HTTPS:
        cert_pair = ensure_self_signed_cert(LAN_IP)
        if cert_pair:
            ctx = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
            ctx.load_cert_chain(str(cert_pair[0]), str(cert_pair[1]))
            await web.TCPSite(runner, BIND_HOST, HTTPS_PORT, ssl_context=ctx).start()
            print(f"[meetings v2.1] HTTPS -> https://{LAN_IP}:{HTTPS_PORT}", flush=True)

    await asyncio.Event().wait()


if __name__ == "__main__":
    try:
        asyncio.run(serve())
    except KeyboardInterrupt:
        pass
