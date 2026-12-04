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
import base64
import html as _html
import datetime
import hashlib
import unicodedata
import hmac
import ipaddress
import json
import math
import os
import re
import secrets
import shutil
import socket
import ssl
import subprocess
import time
from collections import defaultdict
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from aiohttp import WSMsgType, web

import media_pipeline as MP
import proyector as PJ
import cameras as CAM

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = MP.DATA_DIR
STATIC_DIR = BASE_DIR / "static"
CERTS_DIR = BASE_DIR / "certs"
ROOM_MEDIA_DIR = DATA_DIR / "room_media"
DB_FILE = DATA_DIR / "meetings_db.json"
ADMIN_SECRET_FILE = DATA_DIR / ".admin_secret"
HTTP_PORT = int(MP.read_dotenv_val("MEETINGS_HTTP_PORT") or "8765")
HTTPS_PORT = int(MP.read_dotenv_val("MEETINGS_HTTPS_PORT") or "8766")
BIND_HOST = MP.read_dotenv_val("MEETINGS_HOST") or "127.0.0.1"
ENABLE_LAN_HTTPS = (BIND_HOST in ("0.0.0.0", "::")) or (MP.read_dotenv_val("MEETINGS_ENABLE_LAN_HTTPS") == "1")
VALID_BRANDS = {"bh", "alertness", "ab"}  # alertness = AAI (Alertness AI), ab = Alertness Books, bh = Bautistas Historicos

# --- Three public sites (John, 29 Nov 2026): the Host header picks the brand ---------------------------------
# request.host only (cloudflared passes the original Host); X-Forwarded-Host is never used for this.
_DEFAULT_HOST_BRANDS = "meet.alertnessai.com:alertness,meet.alertnessbooks.com:ab,meet.bautistashistoricos.com:bh"


def _parse_host_brands(raw: str) -> dict[str, str]:
    out: dict[str, str] = {}
    for part in (raw or "").split(","):
        if ":" in part:
            h, b = part.rsplit(":", 1)
            b = {"aai": "alertness"}.get(b.strip().lower(), b.strip().lower())
            if h.strip() and b in VALID_BRANDS:
                out[h.strip().lower()] = b
    return out


HOST_BRANDS = _parse_host_brands(MP.read_dotenv_val("MEETINGS_HOST_BRANDS") or _DEFAULT_HOST_BRANDS)

# Guest entry passwords per ROOM brand (simple anti-spam, John's choice). Values ONLY from .env; empty = none.
GUEST_PASSWORDS = {
    "bh": (MP.read_dotenv_val("MEETINGS_GUEST_PASSWORD_BH") or "").strip(),
    "ab": (MP.read_dotenv_val("MEETINGS_GUEST_PASSWORD_AB") or "").strip(),
    "alertness": (MP.read_dotenv_val("MEETINGS_GUEST_PASSWORD_AAI") or "").strip(),
}


GUEST_PW_MAX_TRIES = 10      # wrong guest entry passwords per address and brand ...
GUEST_PW_WINDOW_SEC = 60.0   # ... within this many seconds, then a short cool-down (no long lockout)


def site_brand(request) -> str:
    """Brand of the site the visitor opened (meet.bautistashistoricos.com -> bh, ...); unknown hosts -> alertness."""
    host = (request.host or "").split(":")[0].strip().lower()
    return HOST_BRANDS.get(host, "alertness")


def brand_or_site(raw, request) -> str:
    """An explicit valid ?brand= wins; otherwise the site's brand."""
    b = str(raw or "").strip().lower()
    b = {"aai": "alertness"}.get(b, b)
    return b if b in VALID_BRANDS else site_brand(request)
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


HOST_GENERATION = 0  # +1 on every password change: host sockets opened before it lose host rights
_HOST_SOCKETS: set = set()  # sockets opened with a host cookie (closed when the password changes)


def _session_msg(exp_ts: int) -> bytes:
    pw_tag = hashlib.sha256(_b(ADMIN_PASSWORD)).hexdigest()[:16]
    return f"host:{exp_ts}:{pw_tag}".encode("ascii")


def _sign_session(exp_ts: int) -> str:
    msg = _session_msg(exp_ts)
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
    expected = hmac.new(SESSION_SECRET, _session_msg(exp_ts), hashlib.sha256).hexdigest()
    return hmac.compare_digest(sig, expected)


def _client_ip(request: web.Request) -> str:
    # Forwarding headers can be forged by any caller; trust them only behind a declared reverse proxy.
    # Behind a Cloudflare Tunnel every request arrives from 127.0.0.1, so the real address must come from
    # CF-Connecting-IP (set by Cloudflare's edge, which overwrites any client value). The FIRST X-Forwarded-For
    # element is whatever the client sent, so only the LAST one (appended by our own proxy) is used as a fallback.
    if TRUST_PROXY:
        cf = request.headers.get("CF-Connecting-IP", "").strip()
        if cf:
            return _addr_key(cf)
        fwd = request.headers.get("X-Forwarded-For", "").split(",")[-1].strip()
        if fwd:
            return _addr_key(fwd)
    return _addr_key(request.remote or "local")


def _addr_key(addr: str) -> str:
    """Limits key on the address; an IPv6 client owns a whole /64, so it counts as one (no rotation around limits)."""
    try:
        a = ipaddress.ip_address(addr.strip("[]"))
    except ValueError:
        return addr
    if a.version == 6:
        if a.ipv4_mapped:
            return str(a.ipv4_mapped)
        return str(ipaddress.ip_network(f"{a}/64", strict=False))
    return str(a)


def is_host_authenticated(request: web.Request) -> bool:
    auth_hdr = request.headers.get("Authorization", "")
    if auth_hdr.startswith("Bearer "):
        tok = auth_hdr[7:].strip()
        ip = _client_ip(request)
        now = time.time()
        _LOGIN_FAILS[ip] = [t for t in _LOGIN_FAILS[ip] if now - t < 60.0]
        if len(_LOGIN_FAILS[ip]) >= 10:
            return False  # same limit as /api/auth/login
        if tok and secrets.compare_digest(_b(tok), _b(ADMIN_PASSWORD)):
            return True
        _LOGIN_FAILS[ip].append(now)
    return _verify_session(request.cookies.get(SESSION_COOKIE, ""))


# --- Abuse limits for public exposure (29 Nov 2026 security review) -----------
MAX_PEERS_PER_ROOM = 25        # WebRTC mesh: every peer connects to every other peer
MAX_WAITING_PER_ROOM = 50
MAX_WS_PER_IP = 30             # concurrent sockets from one address (carrier NAT / church Wi-Fi share one)
WS_RATE_PER_SEC = 60.0         # signalling/whiteboard messages per peer (ICE bursts fit in the bucket)
WS_RATE_BURST = 600.0
# Frame sizes (cold review of f89937b..c1d5c57, HIGH: the 1 MB limit for voice notes applied to EVERY message type).
WS_PRE_JOIN_MAX = 8 * 1024       # before admission (join, waiting): tiny messages only
WS_BIG_MAX = 64 * 1024           # admitted: signalling/whiteboard; only a chat message (voice/video note) may be larger
WS_BYTES_PER_TOKEN = 4096        # the per-socket bucket is charged by size, so big frames cannot be sent at full rate
_CHAT_PREFIX = re.compile(r'\{\s*"type"\s*:\s*"chat"')
CHAT_RATE_PER_SEC = 2.0        # chat + reactions per peer
CHAT_RATE_BURST = 10.0
MEDIA_NOTE_PER_SEC = 1.0 / 20.0  # one voice/video note per 20 s per person ...
MEDIA_NOTE_BURST = 2.0           # ... with a burst of 2
MEDIA_NOTE_MAX_CHARS = 900_000   # a voice/video note as a data URL (~650 KB of audio)
_WS_OPEN: dict[str, int] = defaultdict(int)


class _Bucket:
    __slots__ = ("rate", "cap", "tokens", "t")

    def __init__(self, rate: float, cap: float) -> None:
        self.rate, self.cap, self.tokens, self.t = rate, cap, cap, time.monotonic()

    def take(self, n: float = 1.0) -> bool:
        now = time.monotonic()
        self.tokens = min(self.cap, self.tokens + (now - self.t) * self.rate)
        self.t = now
        if self.tokens >= n:
            self.tokens -= n
            return True
        return False


def _b(s: str) -> bytes:
    """Bytes for constant-time compares; lone surrogates from JSON must not raise (500)."""
    return s.encode("utf-8", "surrogatepass")


def _norm_pw(s: str) -> str:
    """Typed entry passwords / passcodes as phones send them (John 2 Dec 2026: a Bengali keyboard types 2027 as ২০২৭):
    every Unicode decimal digit -> ASCII, NFKC (full-width forms), no spaces or invisible marks, case ignored."""
    out = []
    for ch in unicodedata.normalize("NFKC", str(s or "")):
        if ch.isspace() or unicodedata.category(ch) in ("Cf", "Cc"):
            continue
        d = unicodedata.decimal(ch, None)
        out.append(str(d) if d is not None else ch)
    return "".join(out).casefold()


_SHARED_BUCKETS: dict[tuple, "_Bucket"] = {}


def _shared_bucket(key: tuple, rate: float, cap: float) -> "_Bucket":
    if len(_SHARED_BUCKETS) > 20000:  # bounded: drop the oldest half
        for k in list(_SHARED_BUCKETS)[:10000]:
            _SHARED_BUCKETS.pop(k, None)
    b = _SHARED_BUCKETS.get(key)
    if b is None:
        b = _SHARED_BUCKETS[key] = _Bucket(rate, cap)
    return b


def _origin_ok(request: web.Request) -> bool:
    """Browsers always send Origin on WebSocket upgrades: refuse pages from another site (cross-site WS hijack)."""
    origin = request.headers.get("Origin")
    if not origin:
        return True  # non-browser clients (tests, MCP) send none
    try:
        from urllib.parse import urlsplit
        return urlsplit(origin).netloc.lower() == (request.host or "").lower()
    except Exception:
        return False


def _finite01(v: Any, lo: float = -1.0, hi: float = 2.0) -> float:
    """Whiteboard coordinates are fractions of the canvas; reject NaN/inf and clamp wild values."""
    f = float(v)
    if not math.isfinite(f):
        raise ValueError("non-finite")
    return round(max(lo, min(hi, f)), 4)


def _sweep_fail_keys() -> None:
    if len(_LOGIN_FAILS) > 5000:
        now = time.time()
        for k in [k for k, v in _LOGIN_FAILS.items() if not v or now - max(v) > 600]:
            _LOGIN_FAILS.pop(k, None)


def _may_moderate(room: "Room", actor: str, target: str) -> bool:
    """Host controls on another person: never on oneself, and a co-host never on the primary host."""
    return bool(target) and target != actor and (target != room.host_id or actor == room.host_id)


def require_host(request: web.Request) -> None:
    if not is_host_authenticated(request):
        raise web.HTTPUnauthorized(
            text=json.dumps({"error": "host_auth_required", "message": "Host login required."}),
            content_type="application/json",
        )


async def handle_auth_status(request: web.Request) -> web.Response:
    return web.json_response({"authenticated": is_host_authenticated(request), "authRequired": True})


async def handle_auth_login(request: web.Request) -> web.Response:
    _sweep_fail_keys()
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
    if not pw or not secrets.compare_digest(_b(pw), _b(ADMIN_PASSWORD)):
        _LOGIN_FAILS[ip].append(now)
        return web.json_response({"authenticated": False, "error": "invalid_password"}, status=401)
    _LOGIN_FAILS.pop(ip, None)
    exp = int(now) + SESSION_TTL_SEC
    resp = web.json_response({"authenticated": True, "expiresAt": exp * 1000})
    is_https = TRUST_PROXY or (request.headers.get("X-Forwarded-Proto") or request.scheme) == "https"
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


async def handle_auth_change_password(request: web.Request) -> web.Response:
    """Rotate the Host password live. Requires a host session AND the current password (a stolen session alone
    cannot take the account over); every existing session is signed out by rotating the session key."""
    global ADMIN_PASSWORD, ADMIN_PASSWORD_SOURCE, SESSION_SECRET, HOST_GENERATION
    require_host(request)
    if ADMIN_PASSWORD_SOURCE == "env":
        # A password set in .env wins at every start; a live change would silently revert. Change it in .env.
        return web.json_response({"error": "password_set_in_env", "message": "Change MEETINGS_ADMIN_PASSWORD in .env."}, status=409)
    ip = _client_ip(request)
    key = f"chgpw:{ip}"
    now = time.time()
    _LOGIN_FAILS[key] = [t for t in _LOGIN_FAILS[key] if now - t < 600.0]
    if len(_LOGIN_FAILS[key]) >= 5:  # stricter than login: 5 wrong current passwords per 10 minutes
        return web.json_response({"error": "too_many_attempts"}, status=429)
    try:
        data = await request.json()
    except Exception:
        data = {}
    cur_pw = str(data.get("currentPassword") or "")
    new_pw = str(data.get("newPassword") or "").strip()
    if not cur_pw or not secrets.compare_digest(_b(cur_pw), _b(ADMIN_PASSWORD)):
        _LOGIN_FAILS[key].append(now)
        return web.json_response({"error": "invalid_current_password"}, status=401)
    if len(new_pw) < 12 or len(new_pw) > 128 or new_pw.lower().startswith("change-me"):
        return web.json_response({"error": "weak_password", "message": "Password must be 12-128 chars and not a placeholder."}, status=400)
    try:
        new_pw.encode("utf-8")
    except UnicodeEncodeError:
        return web.json_response({"error": "invalid_password_chars"}, status=400)
    tmp = ADMIN_SECRET_FILE.with_suffix(".tmp")
    tmp.write_text(new_pw + "\n", encoding="utf-8")
    tmp.replace(ADMIN_SECRET_FILE)
    ADMIN_PASSWORD = new_pw
    ADMIN_PASSWORD_SOURCE = ".admin_secret (updated)"
    SESSION_SECRET = secrets.token_bytes(32)  # every old session cookie stops working; the caller gets a new one below
    HOST_GENERATION += 1  # open host WebSockets from before the change lose host rights ...
    for hws in list(_HOST_SOCKETS):  # ... and are closed; the real host reconnects with the new cookie
        t = asyncio.get_running_loop().create_task(hws.close(code=4401, message=b"host password changed"))
        _CLOSE_TASKS.add(t); t.add_done_callback(_CLOSE_TASKS.discard)
    _HOST_SOCKETS.clear()
    _LOGIN_FAILS.pop(key, None)
    exp = int(now) + SESSION_TTL_SEC
    resp = web.json_response({"ok": True, "persistedTo": ".admin_secret", "expiresAt": exp * 1000})
    is_https = TRUST_PROXY or (request.headers.get("X-Forwarded-Proto") or request.scheme) == "https"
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


MAIN_ROOMS = {"bh": "reunion-bh", "alertness": "reunion-aai", "ab": "reunion-ab"}  # empty room box -> this room
# John 2 Dec 2026: BH has three fixed rooms, picked from a dropdown (BH Room 1 = reunion-bh, the default).
BH_ROOMS = ("reunion-bh", "reunion-bh-2", "reunion-bh-3")
FIXED_ROOMS = frozenset(MAIN_ROOMS.values()) | frozenset(BH_ROOMS)  # never a passcode; brand fixed by the code


# --- TURN relay (Cloudflare Realtime) for phones / strict networks ----------------------------------------------
TURN_KEY_ID = (MP.read_dotenv_val("MEETINGS_TURN_KEY_ID") or "").strip()
TURN_KEY_TOKEN = (MP.read_dotenv_val("MEETINGS_TURN_KEY_TOKEN") or "").strip()
TURN_API_BASE = (MP.read_dotenv_val("MEETINGS_TURN_API_BASE") or "https://rtc.live.cloudflare.com").strip().rstrip("/")
TURN_TTL = 86400  # 24 h; each admitted participant gets their own credential, revoked when they leave
_TURN_STATE: dict[str, float] = {"fail_until": 0.0}
_TURN_SEM = asyncio.Semaphore(4)  # at most 4 requests to Cloudflare at once
_TURN_TASKS: set = set()
TURN_REVOKE_DELAYS = (0, 2, 5, 10)  # seconds before each revoke try (a brand-new credential answers 404 for ~1-2 s)
TURN_UA = {"User-Agent": "alertness-meetings/2.3"}  # Cloudflare answers 403 'error code 1010' to bare client signatures
_TURN_ISSUED_AT: dict[str, float] = {}
# Ceiling on relay credentials per day (John 29 Nov: "a limit that makes sense"): a church day is a few dozen joins;
# past the ceiling joins fall back to STUN (direct connection) so a flood of fake joins can never run up a bill.
def _int_env(key: str, default: int) -> int:
    try:
        v = int(str(MP.read_dotenv_val(key) or default).split("#")[0].strip())
    except ValueError:
        return default
    return v if v >= 0 else default  # 0 is a deliberate "off"; a negative value is a typo


TURN_DAILY_MAX = _int_env("MEETINGS_TURN_DAILY_MAX", 150)
TURN_ADDR_DAILY_MAX = _int_env("MEETINGS_TURN_ADDR_DAILY_MAX", 40)  # one address cannot spend the whole day's ceiling
_TURN_ADDR_COUNT: dict[str, int] = {}
_TURN_DAY: dict[str, Any] = {"day": "", "n": 0, "warned": False}
_TURN_ISSUED: set[str] = set()  # usernames handed out and not yet revoked (also on disk: a restart revokes leftovers)


def _turn_issued_file() -> Path:
    return DB_FILE.parent / "turn_issued.json"


def _pid_alive(pid: int) -> bool:
    if pid <= 0:
        return False
    if os.name == "nt":
        import ctypes
        k = ctypes.WinDLL("kernel32", use_last_error=True)
        k.OpenProcess.restype = ctypes.c_void_p
        h = k.OpenProcess(0x1000, False, pid)  # PROCESS_QUERY_LIMITED_INFORMATION
        if not h:
            return ctypes.get_last_error() == 5  # access denied = the process exists (e.g. runs with higher privilege)
        code = ctypes.c_ulong()
        ok = k.GetExitCodeProcess(ctypes.c_void_p(h), ctypes.byref(code))
        k.CloseHandle(ctypes.c_void_p(h))
        return bool(ok) and code.value == 259  # STILL_ACTIVE
    try:
        os.kill(pid, 0)
        return True
    except ProcessLookupError:
        return False
    except PermissionError:
        return True


def _turn_issued_read() -> dict[str, list]:
    try:
        d = json.loads(_turn_issued_file().read_text(encoding="utf-8"))
        return {str(k): [u for u in v if isinstance(u, str) and u] for k, v in d.items() if isinstance(v, list)} if isinstance(d, dict) else {}
    except Exception:
        return {}


def _turn_issued_save() -> None:
    """The file is {process id: [usernames]}: two server processes on one data folder never erase each other's list."""
    try:
        d = _turn_issued_read()
        mine = str(os.getpid())
        if _TURN_ISSUED:
            d[mine] = sorted(_TURN_ISSUED)
        else:
            d.pop(mine, None)
        f = _turn_issued_file()
        tmp = f.with_suffix(".tmp")
        tmp.write_text(json.dumps(d), encoding="utf-8")
        os.replace(tmp, f)
    except Exception as exc:
        print(f"[meetings] could not save the TURN issued list ({type(exc).__name__})", flush=True)
STUN_ONLY = [{"urls": ["stun:stun.cloudflare.com:3478", "stun:stun.l.google.com:19302"]}]


def _turn_username(servers: list) -> str:
    for s in servers:
        if isinstance(s, dict) and isinstance(s.get("username"), str) and s["username"]:
            return s["username"]
    return ""


async def ice_servers_for(peer: "Peer") -> list[dict[str, Any]]:
    """ICE servers for ONE admitted participant: a fresh Cloudflare TURN credential (24 h) when a TURN key is
    configured, else STUN only. The username is kept on the peer so it can be revoked when they leave. Never raises;
    the key and its token never leave the server and are never logged."""
    if not (TURN_KEY_ID and TURN_KEY_TOKEN):
        return STUN_ONLY
    if time.time() < _TURN_STATE["fail_until"]:
        return STUN_ONLY  # Cloudflare failed recently: do not slow every join down
    today = time.strftime("%Y-%m-%d", time.gmtime())
    if _TURN_DAY["day"] != today:
        _TURN_DAY.update(day=today, n=0, warned=False)
        _TURN_ADDR_COUNT.clear()
    if peer.addr and _TURN_ADDR_COUNT.get(peer.addr, 0) >= TURN_ADDR_DAILY_MAX:
        return STUN_ONLY
    if _TURN_DAY["n"] >= TURN_DAILY_MAX:
        if not _TURN_DAY["warned"]:
            _TURN_DAY["warned"] = True
            print(f"[meetings] TURN daily ceiling reached ({TURN_DAILY_MAX}); STUN only until 00:00 UTC", flush=True)
        return STUN_ONLY
    async with _TURN_SEM:
        if time.time() < _TURN_STATE["fail_until"]:
            return STUN_ONLY  # it failed while this join waited for a slot
        url = f"{TURN_API_BASE}/v1/turn/keys/{TURN_KEY_ID}/credentials/generate-ice-servers"
        status: Any = None
        try:
            import aiohttp as _ah
            async with _ah.ClientSession(timeout=_ah.ClientTimeout(total=3)) as s:
                async with s.post(url, json={"ttl": TURN_TTL}, headers={"Authorization": f"Bearer {TURN_KEY_TOKEN}", **TURN_UA}) as r:
                    status = r.status
                    data = await r.json(content_type=None) if r.status in (200, 201) else {}
            servers = data.get("iceServers") if isinstance(data, dict) else None
            if isinstance(servers, dict):
                servers = [servers]
            if isinstance(servers, list) and servers:
                user = _turn_username(servers)
                if user:
                    _TURN_DAY["n"] += 1
                    if peer.addr:
                        _TURN_ADDR_COUNT[peer.addr] = _TURN_ADDR_COUNT.get(peer.addr, 0) + 1
                    peer.turn_username = user
                    _TURN_ISSUED.add(user)
                    _TURN_ISSUED_AT[user] = time.time()
                    _turn_issued_save()
                    return servers
                status = "no_username"
        except Exception as exc:
            status = type(exc).__name__
        _TURN_STATE["fail_until"] = time.time() + 60
        print(f"[meetings] TURN credentials unavailable ({status}); using STUN only for 60 s", flush=True)
        return STUN_ONLY


async def _turn_revoke(username: str) -> bool:
    """Revoke one credential: up to 3 tries (0 s, 2 s, 6 s). 404 = already gone. On success it leaves the issued list;
    on failure it stays there and the next start of the server tries again (it expires within 24 h anyway)."""
    from urllib.parse import quote
    url = f"{TURN_API_BASE}/v1/turn/keys/{TURN_KEY_ID}/credentials/{quote(username, safe='')}/revoke"
    status: Any = None
    for delay in TURN_REVOKE_DELAYS:
        if delay:
            await asyncio.sleep(delay)
        try:
            import aiohttp as _ah
            async with _ah.ClientSession(timeout=_ah.ClientTimeout(total=5)) as s:
                async with s.post(url, data=b"", headers={"Authorization": f"Bearer {TURN_KEY_TOKEN}", **TURN_UA}) as r:
                    status = r.status
        except Exception as exc:
            status = type(exc).__name__
        # 404 = 'cannot find specified username': final only for an older credential; a brand-new one (seen live
        # 29 Nov) answers 404 for a second or two, so keep trying
        young = time.time() - _TURN_ISSUED_AT.get(username, 0.0) < 30
        if status in (200, 204) or (status == 404 and not young):
            _TURN_ISSUED.discard(username)
            _TURN_ISSUED_AT.pop(username, None)
            _turn_issued_save()
            return True
    print(f"[meetings] TURN revoke failed {len(TURN_REVOKE_DELAYS)} times ({status}); retried at the next start, expires within 24 h", flush=True)
    return False


async def _turn_startup_sweep(app: web.Application | None = None) -> None:
    """Credentials issued by a server process that is no longer running (killed, crashed) are revoked. Called from
    serve() only AFTER this server has bound its port; entries of a process that is still alive are left alone."""
    if not (TURN_KEY_ID and TURN_KEY_TOKEN):
        return
    d = _turn_issued_read()
    adopted: list[str] = []
    for pid, users in d.items():
        if pid == str(os.getpid()) or (pid.isdigit() and _pid_alive(int(pid))):
            continue
        adopted.extend(users)
    if not adopted:
        return
    _TURN_ISSUED.update(adopted)
    for pid in [p for p in d if p != str(os.getpid()) and not (p.isdigit() and _pid_alive(int(p)))]:
        d.pop(pid, None)
    try:  # the dead processes' lists now belong to this process until revoked
        d[str(os.getpid())] = sorted(_TURN_ISSUED)
        _turn_issued_file().write_text(json.dumps(d), encoding="utf-8")
    except Exception:
        pass
    for user in adopted:
        task = asyncio.create_task(_turn_revoke(user))
        _TURN_TASKS.add(task)
        task.add_done_callback(_TURN_TASKS.discard)


async def _turn_shutdown(app: web.Application) -> None:
    """A clean stop revokes every credential still out (best effort, 8 s at most)."""
    if not (TURN_KEY_ID and TURN_KEY_TOKEN):
        return
    for room in list(ROOMS.values()):
        for p in list(room.peers.values()) + list(room.waiting.values()):
            turn_release(p)
    if _TURN_TASKS:
        await asyncio.wait(list(_TURN_TASKS), timeout=8)


def turn_release(peer: "Peer | None") -> None:
    """Revoke this participant's TURN credential (left, kicked, meeting ended). Idempotent; runs in the background."""
    if peer is None or not peer.turn_username or not (TURN_KEY_ID and TURN_KEY_TOKEN):
        return
    user, peer.turn_username = peer.turn_username, ""
    task = asyncio.create_task(_turn_revoke(user))
    _TURN_TASKS.add(task)
    task.add_done_callback(_TURN_TASKS.discard)


# --- Live subtitles (Cloudflare Workers AI) ----------------------------------------------------------------------
CAPTION_LANGS = ("en", "es", "it", "pt", "fr", "bn", "hi", "ur", "ml", "ko", "yo", "sw", "ln", "am", "af", "id", "vi", "ar", "fa",
                 "zh", "ja")
AI_ACCOUNT_ID = (MP.read_dotenv_val("MEETINGS_AI_ACCOUNT_ID") or MP.read_dotenv_val("CLOUDFLARE_ACCOUNT_ID") or "").strip()
AI_TOKEN = (MP.read_dotenv_val("MEETINGS_AI_TOKEN") or "").strip()
AI_API_BASE = (MP.read_dotenv_val("MEETINGS_AI_API_BASE") or "https://api.cloudflare.com/client/v4").strip().rstrip("/")
# John 30 Nov 19:0x: the FASTEST option (Nova-3 speech + Llama 3.3 70B fast translation), measured above
AI_STT_MODEL = (MP.read_dotenv_val("MEETINGS_AI_STT_MODEL") or "@cf/deepgram/nova-3").strip()
AI_STT_FALLBACK = (MP.read_dotenv_val("MEETINGS_AI_STT_FALLBACK") or "@cf/openai/whisper-large-v3-turbo").strip()
NOVA_LANGS = {"en", "es", "fr", "de", "hi", "ru", "pt", "ja", "it", "nl"}  # Nova-3 'multi' (code-switching) languages
AI_MT_MODEL = (MP.read_dotenv_val("MEETINGS_AI_MT_MODEL") or "@cf/meta/llama-3.3-70b-instruct-fp8-fast").strip()
# John 1 Dec (route A, measured: Bengali on Cloudflare Whisper 32% character errors, Scribe 1.5%; Google Translate the
# best into/out of Bengali): these languages are heard by ElevenLabs Scribe and translated by Google Translate.
def _lang_set(key: str, default: str) -> set:
    raw = (MP.read_dotenv_val(key) or default).split("#", 1)[0]  # an inline .env comment is not a language
    return {x.strip().lower() for x in raw.split(",") if x.strip()}


SCRIBE_KEY = (MP.read_dotenv_val("MEETINGS_ELEVENLABS_KEY") or MP.read_dotenv_val("ELEVENLABS_API_KEY") or "").strip()
SCRIBE_MODEL = (MP.read_dotenv_val("MEETINGS_SCRIBE_MODEL") or "scribe_v2").strip()
SCRIBE_API_BASE = (MP.read_dotenv_val("MEETINGS_SCRIBE_API_BASE") or "https://api.elevenlabs.io").strip().rstrip("/")
SCRIBE_LANGS = _lang_set("MEETINGS_SCRIBE_LANGS", "bn")
SCRIBE_ISO3 = {"bn": "ben", "hi": "hin", "ur": "urd", "ml": "mal", "ko": "kor", "yo": "yor", "sw": "swa", "ln": "lin",
               "am": "amh", "af": "afr", "id": "ind", "vi": "vie", "ar": "ara", "fa": "fas", "zh": "cmn", "ja": "jpn",
               "en": "eng", "es": "spa", "it": "ita", "pt": "por", "fr": "fra"}
SCRIBE_DAILY_SEC = _int_env("MEETINGS_SCRIBE_DAILY_SEC", 4 * 3600)        # ~USD 0.80 a day at most (USD 0.20/h)
GT_KEY = (MP.read_dotenv_val("MEETINGS_GOOGLE_TRANSLATE_KEY") or MP.read_dotenv_val("GOOGLE_MEETINGS_API_KEY")
          or MP.read_dotenv_val("GOOGLE_CLOUD_TRANSLATE_QC_API_KEY") or "").strip()
GT_LANGS = _lang_set("MEETINGS_GOOGLE_MT_LANGS", "bn")
GT_API_BASE = (MP.read_dotenv_val("MEETINGS_GOOGLE_MT_API_BASE") or "https://translation.googleapis.com").strip().rstrip("/")
GT_DAILY_CHARS = _int_env("MEETINGS_GOOGLE_DAILY_CHARS", 250000)          # ~USD 5 a day at most (USD 20 per million)
_EXT_DAY: dict[str, Any] = {"day": "", "scribe_sec": 0.0, "gt_chars": 0, "said": set()}
_EXT_FAIL: dict[str, float] = {"scribe": 0.0, "google": 0.0}  # after a failure the engine rests 60 s (review e878177)
CAPTION_LANG_NAMES = {"en": "English", "es": "Spanish", "it": "Italian", "pt": "Portuguese", "fr": "French",
                      "bn": "Bengali", "hi": "Hindi", "ur": "Urdu", "ml": "Malayalam", "ko": "Korean", "yo": "Yoruba",
                      "sw": "Swahili", "ln": "Lingala", "am": "Amharic", "af": "Afrikaans", "id": "Indonesian",
                      "vi": "Vietnamese", "ar": "Arabic", "fa": "Persian (Farsi)", "zh": "Mandarin Chinese (Simplified)",
                      "ja": "Japanese"}
# Cost (Cloudflare price list, 30 Nov): Whisper turbo 46.63 neurons per audio minute; m2m100 31,050 neurons per million
# tokens in and out. The free pool is 10,000 neurons a day, so the default ceiling stays inside it (USD 0).
# John 30 Nov: "zero or very low": 20,000 neurons a day at most = the free 10,000 + at most ~USD 0.11 a day
# John 30 Nov 19:0x "raise the ceiling": 120,000 neurons a day = the free 10,000 + at most ~USD 1.21 a day
# (USD 0.011 per 1,000). Nova-3 speech ~475 neurons per audio minute: ~3 h of speech a day plus translations.
CAPTION_DAILY_NEURONS = _int_env("MEETINGS_CAPTION_DAILY_NEURONS", 120000)  # all rooms together; 0 = subtitles off
CAPTION_ROOM_SHARE = 0.8           # one room may use at most 80% of the day's ceiling
STT_NEURONS_PER_MIN = 46.63        # Whisper turbo
NOVA_NEURONS_PER_MIN = 480.0       # Deepgram Nova-3 (61.1 neurons for a 7.7 s phrase, 30 Nov)
MT_NEURONS_PER_TOKEN = 31050 / 1_000_000
CAPTION_AUDIO_PER_SEC = 1.2        # audio seconds a person may send per second (speech is ~1.0) ...
CAPTION_AUDIO_BURST = 20.0         # ... after a burst of 20 s
CAPTION_STALE_SEC = 8.0            # a phrase that waited longer is dropped (it would show far too late)
CAPTION_MAX_WAITING = 8
_CAP_FF_SEM = asyncio.Semaphore(2)  # at most 2 ffmpeg conversions at once
_CAP_WAITING = {"n": 0}
CAPTION_MAX_BYTES = 600 * 1024     # one spoken phrase (<= 15 s) as compressed audio
CAPTION_MAX_SEC = 16.0
CAPTION_PER_SEC = 1.0 / 2.0        # audio posts per person: one every 2 s on average ...
CAPTION_BURST = 4.0                # ... after a burst of 4
_CAP_DAY: dict[str, Any] = {"day": "", "n": 0.0, "rooms": {}, "warned": False}


CAP_PREFS_MAX = 3000
_CAP_PREFS: dict[str, Any] = {"loaded": False, "data": {}}


def _cap_prefs_file() -> Path:
    return DB_FILE.parent / "caption_prefs.json"


def _cap_prefs_key(brand: str, name: str) -> str:
    nm = re.sub(r"\s+", " ", str(name or "")).strip().casefold()[:60]
    return f"{brand}:{nm}"


def cap_prefs_get(brand: str, name: str) -> dict[str, Any] | None:
    """The subtitle languages this person (site + name) chose last time, on any device (John 30 Nov)."""
    if not _CAP_PREFS["loaded"]:
        f = _cap_prefs_file()
        try:
            d = json.loads(f.read_text(encoding="utf-8")) if f.exists() else {}
            _CAP_PREFS["data"] = {k: v for k, v in d.items() if isinstance(v, dict)} if isinstance(d, dict) else {}
        except Exception:
            _CAP_PREFS["data"] = {}
            try:  # never silently overwrite a damaged file: keep it aside
                f.replace(f.with_name(f"caption_prefs.corrupt-{int(time.time())}.json"))
            except Exception:
                pass
        _CAP_PREFS["loaded"] = True
    v = _CAP_PREFS["data"].get(_cap_prefs_key(brand, name))
    return {k: v.get(k) for k in ("read", "speak", "also")} if isinstance(v, dict) else None


def cap_prefs_put(brand: str, name: str, read: str, speak: str, also: list[str]) -> None:
    if not str(name or "").strip():
        return
    old = cap_prefs_get(brand, name)  # loads the file once
    if old == {"read": read, "speak": speak, "also": list(also)[:6]}:
        return  # nothing changed: no write
    data = _CAP_PREFS["data"]
    data[_cap_prefs_key(brand, name)] = {"read": read, "speak": speak, "also": list(also)[:6], "at": int(time.time())}
    if len(data) > CAP_PREFS_MAX:
        for k in sorted(data, key=lambda k: data[k].get("at", 0) if isinstance(data[k], dict) else 0)[:len(data) - CAP_PREFS_MAX]:
            data.pop(k, None)
    now = time.time()
    if now - _CAP_PREFS.get("written", 0.0) < 2.0:  # at most one write every 2 s; the latest state is written later
        if not _CAP_PREFS.get("pending"):
            _CAP_PREFS["pending"] = True
            try:
                asyncio.get_running_loop().call_later(2.0, _cap_prefs_flush)
            except RuntimeError:
                _cap_prefs_flush()
        return
    _cap_prefs_flush()


def _cap_prefs_flush() -> None:
    _CAP_PREFS["pending"] = False
    _CAP_PREFS["written"] = time.time()
    data = _CAP_PREFS["data"]
    try:
        f = _cap_prefs_file()
        tmp = f.with_suffix(".tmp")
        tmp.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
        tmp.replace(f)
    except Exception as exc:
        print(f"[meetings] caption prefs not saved ({type(exc).__name__})", flush=True)


def _cap_usage_file() -> Path:
    return DB_FILE.parent / "captions_usage.json"


def _cap_day_load() -> None:
    """Today's spend, also after a restart (the counter lives on disk)."""
    today = time.strftime("%Y-%m-%d", time.gmtime())
    if _CAP_DAY["day"] == today:
        return
    _CAP_DAY.update(day=today, n=0.0, rooms={}, warned=False)
    try:
        d = json.loads(_cap_usage_file().read_text(encoding="utf-8"))
        if isinstance(d, dict) and d.get("day") == today:
            _CAP_DAY["n"] = float(d.get("n") or 0.0)
            _CAP_DAY["rooms"] = {str(k): float(v) for k, v in (d.get("rooms") or {}).items()}
    except Exception:
        pass


def _cap_charge(code: str, neurons: float, force: bool = False) -> bool:
    """Charge an estimate BEFORE a call; False (nothing charged) if it would pass the day's or the room's ceiling.
    force=True records what was actually spent after a call (never refused)."""
    _cap_day_load()
    room_n = _CAP_DAY["rooms"].get(code, 0.0)
    if not force and (_CAP_DAY["n"] + neurons > CAPTION_DAILY_NEURONS or room_n + neurons > CAPTION_DAILY_NEURONS * CAPTION_ROOM_SHARE):
        if not _CAP_DAY["warned"]:
            _CAP_DAY["warned"] = True
            print(f"[meetings] subtitles ceiling reached ({CAPTION_DAILY_NEURONS} neurons/day); off until 00:00 UTC", flush=True)
        return False
    _CAP_DAY["n"] += neurons
    _CAP_DAY["rooms"][code] = room_n + neurons
    try:
        f = _cap_usage_file()
        tmp = f.with_suffix(".tmp")
        tmp.write_text(json.dumps({"day": _CAP_DAY["day"], "n": round(_CAP_DAY["n"], 2), "rooms": _CAP_DAY["rooms"]}), encoding="utf-8")
        os.replace(tmp, f)
    except Exception:
        pass
    return True
_CAP_SEM = asyncio.Semaphore(3)    # at most 3 phrases with Cloudflare at once
_CAP_FAIL: dict[str, float] = {"until": 0.0}


def _ext_charge(kind: str, amount: float) -> bool:
    """Daily ceilings for the paid engines (UTC day, in memory): False = over the ceiling, use the Cloudflare engine."""
    day = time.strftime("%Y-%m-%d", time.gmtime())
    if _EXT_DAY["day"] != day:
        _EXT_DAY.update(day=day, scribe_sec=0.0, gt_chars=0, said=set())
    cap = SCRIBE_DAILY_SEC if kind == "scribe_sec" else GT_DAILY_CHARS
    if _EXT_DAY[kind] + amount > cap:
        if kind not in _EXT_DAY["said"]:
            _EXT_DAY["said"].add(kind)
            print(f"[meetings] subtitles: daily ceiling reached for {kind}; Cloudflare engines until 00:00 UTC", flush=True)
        return False
    _EXT_DAY[kind] += amount
    return True


async def _scribe_stt(wav: bytes, lang: str) -> tuple[str, str] | None:
    """ElevenLabs Scribe: (text, language) or None on any failure (the key is never logged)."""
    if not SCRIBE_KEY or time.time() < _EXT_FAIL["scribe"]:
        return None
    try:
        import aiohttp as _ah
        form = _ah.FormData()
        form.add_field("file", wav, filename="phrase.wav", content_type="audio/wav")
        form.add_field("model_id", SCRIBE_MODEL)
        if lang:
            form.add_field("language_code", SCRIBE_ISO3.get(lang, lang))
        form.add_field("tag_audio_events", "false")
        form.add_field("diarize", "false")
        async with _ah.ClientSession(timeout=_ah.ClientTimeout(total=6)) as s:
            async with s.post(f"{SCRIBE_API_BASE}/v1/speech-to-text", data=form,
                              headers={"xi-api-key": SCRIBE_KEY, **TURN_UA}) as r:
                if r.status != 200:
                    print(f"[meetings] subtitles: Scribe answered {r.status}", flush=True)
                    _EXT_FAIL["scribe"] = time.time() + 60
                    return None
                d = await r.json(content_type=None)
        if not isinstance(d, dict) or not isinstance(d.get("text"), str):
            return None
        lc = str(d.get("language_code") or "").lower()
        back = {v: k for k, v in SCRIBE_ISO3.items()}
        return d["text"], back.get(lc, lc if len(lc) == 2 else lang)
    except Exception as exc:
        print(f"[meetings] subtitles: Scribe failed ({type(exc).__name__})", flush=True)
        _EXT_FAIL["scribe"] = time.time() + 60
        return None


async def _google_mt(text: str, src: str, tgt: str) -> str | None:
    """Google Translate v2 (plain text). None on any failure; the key goes in a header, never in a URL or a log."""
    if not GT_KEY or time.time() < _EXT_FAIL["google"]:
        return None
    try:
        import aiohttp as _ah
        body: dict[str, Any] = {"q": text, "target": tgt, "format": "text"}
        if src:
            body["source"] = src
        async with _ah.ClientSession(timeout=_ah.ClientTimeout(total=4)) as s:
            async with s.post(f"{GT_API_BASE}/language/translate/v2", json=body,
                              headers={"X-Goog-Api-Key": GT_KEY, **TURN_UA}) as r:
                if r.status != 200:
                    print(f"[meetings] subtitles: Google Translate answered {r.status}", flush=True)
                    _EXT_FAIL["google"] = time.time() + 60
                    return None
                d = await r.json(content_type=None)
        out = d["data"]["translations"][0]["translatedText"]
        if not (isinstance(out, str) and out.strip()):
            return None
        return _html.unescape(out) if "&" in out else out  # never show &#39; to a reader
    except Exception as exc:
        print(f"[meetings] subtitles: Google Translate failed ({type(exc).__name__})", flush=True)
        _EXT_FAIL["google"] = time.time() + 60
        return None
# Whisper's well-known inventions on silence or music (never shown)
_CAP_JUNK = re.compile(r"(^\W*(thank you for watching|thanks for watching|gracias por ver( el video)?|\.\.\.)\W*$)|"
                       r"subt[ií]tulos? (realizados|por la comunidad)|amara\.org", re.I)


_AI_STATE: dict[str, Any] = {"ok": False, "checked": 0.0}


def captions_available() -> bool:
    return bool(AI_ACCOUNT_ID and AI_TOKEN and CAPTION_DAILY_NEURONS > 0 and _AI_STATE["ok"])


async def _ai_check_once() -> bool:
    """Free, read-only call: can this token use Workers AI on this account?"""
    if not (AI_ACCOUNT_ID and AI_TOKEN):
        return False
    url = f"{AI_API_BASE}/accounts/{AI_ACCOUNT_ID}/ai/models/search?per_page=1"
    try:
        import aiohttp as _ah
        async with _ah.ClientSession(timeout=_ah.ClientTimeout(total=10)) as s:
            async with s.get(url, headers={"Authorization": f"Bearer {AI_TOKEN}", **TURN_UA}) as r:
                return r.status == 200
    except Exception:
        return False


async def _ai_check_loop(app: web.Application | None = None) -> None:
    """Re-check every minute until the token works, then every 10 minutes (a revoked token turns subtitles off)."""
    while True:
        ok = await _ai_check_once()
        if ok != _AI_STATE["ok"]:
            print(f"[meetings] subtitles {'ON (Workers AI token verified)' if ok else 'OFF (Workers AI token not usable)'}", flush=True)
        _AI_STATE.update(ok=ok, checked=time.time())
        await asyncio.sleep(600 if ok else 60)


async def _ai_check_start(app: web.Application) -> None:
    if AI_TOKEN and AI_ACCOUNT_ID:
        app["ai_check"] = asyncio.create_task(_ai_check_loop())


async def _ai_check_stop(app: web.Application) -> None:
    t = app.get("ai_check")
    if t:
        t.cancel()


def _cap_lang(v: Any) -> str:
    s = str(v or "").strip().lower()[:5]
    return s if s in CAPTION_LANGS else ""


# Cloudflare Workers FREE plan: 429 code 4006 "used up your daily free allocation" until 00:00 UTC (30 Nov 2026)
_CF_OUT = {"until": 0.0}


def _cf_limit_hit(status: int, body: str) -> None:
    if status != 429:
        return
    try:
        errs = json.loads(body).get("errors") or []
        hit = any(isinstance(e, dict) and str(e.get("code")) == "4006" for e in errs)
    except Exception:
        hit = "daily free allocation" in body
    if hit:
        nxt = (int(time.time()) // 86400 + 1) * 86400  # next 00:00 UTC
        if _CF_OUT["until"] < nxt:
            print("[meetings] subtitles: Cloudflare daily free allocation used up; paused until 00:00 UTC", flush=True)
            _CF_OUT["announce"] = True  # tell every room once (review: not once per queued phrase)
        _CF_OUT["until"] = float(nxt)


def captions_state(room: "Room") -> dict[str, Any]:
    langs = sorted({p.cap_read for p in room.peers.values() if p.cap_read})
    return {"available": captions_available(), "active": captions_available() and bool(langs), "langs": langs,
            "limit": time.time() < _CF_OUT["until"]}


def cap_status_of(room: "Room") -> dict[str, Any]:
    """Every participant's subtitle settings, for the hosts' view (John 1 Dec)."""
    return {pid: {"read": p.cap_read, "speak": p.cap_speak, "also": list(p.cap_also), "capturing": p.cap_capturing}
            for pid, p in room.peers.items()}


async def send_cap_status(room: "Room", only: Any = None) -> None:
    """Send the subtitle view to ONE moderator's socket (on request), or to every host/co-host if it changed."""
    snap = cap_status_of(room)
    if only is None:
        if room.cap_status_last == snap:
            return  # nothing changed: no message (review a9f61d1: a toggling page flooded the hosts)
        room.cap_status_last = snap
    msg = {"type": "cap_status", "peers": snap}
    socks = [only] if only is not None else [p.ws for pid, p in list(room.peers.items()) if room.is_moderator(pid)]
    await asyncio.gather(*[send_json(w, msg) for w in socks], return_exceptions=True)


_CAP_LIVE_TASKS: set = set()


def schedule_cap_status(room: "Room") -> None:
    """At most one hosts' view update per room every 300 ms, and only if something changed."""
    if room.cap_status_pending:
        return
    room.cap_status_pending = True

    async def _later() -> None:
        try:
            await asyncio.sleep(0.3)
        finally:
            room.cap_status_pending = False
        if ROOMS.get(room.code) is not room:
            return
        await send_cap_status(room)
    t = asyncio.get_running_loop().create_task(_later())
    _CAP_LIVE_TASKS.add(t); t.add_done_callback(_CAP_LIVE_TASKS.discard)


async def send_cap_live(room: "Room", peer: "Peer", status: str, missing: list | tuple = ()) -> None:
    """One transcribed (or failed) phrase: the hosts' lights. Readers = the people who were sent this subtitle;
    missing = reader languages this phrase could not be translated into."""
    readers = [pid for pid, p in room.peers.items() if p.cap_read] if status == "ok" else []
    msg = {"type": "cap_live", "peerId": peer.peer_id, "status": status, "readers": readers,
           "missing": list(missing) if status == "ok" else []}
    socks = [p.ws for pid, p in list(room.peers.items()) if room.is_moderator(pid)]
    await asyncio.gather(*[send_json(w, msg) for w in socks], return_exceptions=True)


async def _ai_run(model: str, payload: dict[str, Any], timeout: float) -> dict[str, Any] | None:
    """One Workers AI call; None on any failure (the token is never logged)."""
    url = f"{AI_API_BASE}/accounts/{AI_ACCOUNT_ID}/ai/run/{model}"
    try:
        import aiohttp as _ah
        async with _ah.ClientSession(timeout=_ah.ClientTimeout(total=timeout)) as s:
            async with s.post(url, json=payload, headers={"Authorization": f"Bearer {AI_TOKEN}", **TURN_UA}) as r:
                if r.status != 200:
                    print(f"[meetings] subtitles: {model} answered {r.status}", flush=True)
                    _cf_limit_hit(r.status, (await r.text())[:2000])
                    return None
                d = await r.json(content_type=None)
        res = d.get("result") if isinstance(d, dict) else None
        return res if isinstance(res, dict) else None
    except Exception as exc:
        print(f"[meetings] subtitles: {model} failed ({type(exc).__name__})", flush=True)
        return None


async def _ai_run_raw(model: str, query: str, body: bytes, ctype: str, timeout: float) -> dict[str, Any] | None:
    """Workers AI call with a raw audio body (Deepgram Nova-3 takes the WAV bytes; options in the query)."""
    url = f"{AI_API_BASE}/accounts/{AI_ACCOUNT_ID}/ai/run/{model}?{query}"
    try:
        import aiohttp as _ah
        async with _ah.ClientSession(timeout=_ah.ClientTimeout(total=timeout)) as s:
            async with s.post(url, data=body, headers={"Authorization": f"Bearer {AI_TOKEN}", "Content-Type": ctype, **TURN_UA}) as r:
                if r.status != 200:
                    print(f"[meetings] subtitles: {model} answered {r.status}", flush=True)
                    _cf_limit_hit(r.status, (await r.text())[:2000])
                    return None
                d = await r.json(content_type=None)
        res = d.get("result") if isinstance(d, dict) else None
        return res if isinstance(res, dict) else None
    except Exception as exc:
        print(f"[meetings] subtitles: {model} failed ({type(exc).__name__})", flush=True)
        return None


def _nova_text(res: dict[str, Any]) -> tuple[str, str]:
    """(transcript, language) from a Nova-3 answer; language = the one most words were in."""
    try:
        alt = res["results"]["channels"][0]["alternatives"][0]
    except Exception:
        return "", ""
    text = str(alt.get("transcript") or "")
    counts: dict[str, int] = {}
    for w in alt.get("words") or []:
        lg = _cap_lang(w.get("language")) if isinstance(w, dict) else ""
        if lg:
            counts[lg] = counts.get(lg, 0) + 1
    lang = max(counts, key=counts.get) if counts else ""
    if not lang:
        langs = alt.get("languages") or []
        lang = _cap_lang(langs[0]) if langs else ""
    return text, lang


def _to_wav16k(raw: bytes) -> bytes | None:
    """Any browser phrase (webm/opus, mp4/aac, ogg) -> 16 kHz mono 16-bit WAV; None if ffmpeg fails."""
    ff = MP.find_ffmpeg()
    if not ff:
        return None
    try:
        p = subprocess.run([ff, "-hide_banner", "-loglevel", "error", "-i", "pipe:0", "-t", str(CAPTION_MAX_SEC),
                            "-ac", "1", "-ar", "16000", "-f", "wav", "pipe:1"],
                           input=raw, capture_output=True, timeout=15,
                           creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
        return p.stdout if p.returncode == 0 and len(p.stdout) > 44 else None
    except Exception:
        return None


async def caption_phrase(room: "Room", peer: "Peer", raw: bytes, ph_report: dict | None = None) -> str:
    """Transcribe one phrase, translate it into every language someone in the room reads, send it to the readers.
    Returns a short status for the HTTP answer."""
    t0 = time.time()
    _cap_day_load()
    if time.time() < _CF_OUT["until"]:
        return "daily_cap"  # Cloudflare's free allocation is used up until 00:00 UTC: never call it again today
    if _CAP_DAY["n"] >= CAPTION_DAILY_NEURONS or _CAP_DAY["rooms"].get(room.code, 0.0) >= CAPTION_DAILY_NEURONS * CAPTION_ROOM_SHARE:
        return "daily_cap"
    if time.time() < _CAP_FAIL["until"]:
        return "unavailable"
    async with _CAP_FF_SEM:
        wav = await asyncio.to_thread(_to_wav16k, raw)
    if not wav:
        return "bad_audio"
    secs = (len(wav) - 44) / 32000.0
    if secs < 0.4:
        return "too_short"
    if peer.cap_audio is None:
        peer.cap_audio = _Bucket(CAPTION_AUDIO_PER_SEC, CAPTION_AUDIO_BURST)
    if not peer.cap_audio.take(secs):
        return "rate_limited"  # more audio than anyone can speak: never sent to Cloudflare
    spoken = [x for x in (peer.cap_speak, *peer.cap_also) if x]  # native first, then the others he ticked
    # John 1 Dec route A: a speaker of a Scribe language (Bengali) is heard by ElevenLabs Scribe
    use_scribe = bool(SCRIBE_KEY) and any(x in SCRIBE_LANGS for x in spoken) and _ext_charge("scribe_sec", secs)
    use_nova = not use_scribe and "nova" in AI_STT_MODEL and all(x in NOVA_LANGS for x in spoken)
    stt_est = 0.0 if use_scribe else secs / 60.0 * (NOVA_NEURONS_PER_MIN if use_nova else STT_NEURONS_PER_MIN)
    if not _cap_charge(room.code, stt_est):
        return "daily_cap"
    async with _CAP_SEM:
        if time.time() - t0 > CAPTION_STALE_SEC:
            return "stale"
        if time.time() < _CF_OUT["until"]:
            return "daily_cap"  # the limit was found while this phrase waited its turn

        t_stt = time.time()
        res = None
        if use_scribe:
            got = await _scribe_stt(wav, spoken[0] if len(spoken) == 1 else "")
            if got is not None:
                res = {"scribe": True}
                text, src = got
                src = _cap_lang(src) or (spoken[0] if spoken else "")
            else:  # Scribe failed: Cloudflare Whisper as before (charged now)
                _cap_charge(room.code, secs / 60.0 * STT_NEURONS_PER_MIN, force=True)
        if use_nova:
            q = "punctuate=true&smart_format=true&language=" + (spoken[0] if len(spoken) == 1 else "multi")
            res = await _ai_run_raw(AI_STT_MODEL, q, wav, "audio/wav", timeout=12)
            if res is not None:
                text, src = _nova_text(res)
                u = res.get("usage") if isinstance(res.get("usage"), dict) else {}
                if float(u.get("neurons") or 0) > stt_est:
                    _cap_charge(room.code, float(u["neurons"]) - stt_est, force=True)
                src = src or (spoken[0] if spoken else "")
        if res is None and time.time() < _CF_OUT["until"]:
            return "daily_cap"  # Nova found the limit: Whisper would be refused too
        if res is None:  # Whisper: languages Nova does not know, or Nova failed
            stt_model = AI_STT_FALLBACK if "nova" in AI_STT_MODEL else AI_STT_MODEL
            stt_in: dict[str, Any] = {"audio": base64.b64encode(wav).decode("ascii"), "task": "transcribe", "vad_filter": True}
            if len(spoken) == 1:
                stt_in["language"] = spoken[0]
            res = await _ai_run(stt_model, stt_in, timeout=20)
            if res is None:
                _CAP_FAIL["until"] = time.time() + 30
                return "unavailable"
            text = str(res.get("text") or "")
            info = res.get("transcription_info") if isinstance(res.get("transcription_info"), dict) else {}
            src = _cap_lang(info.get("language")) or (spoken[0] if spoken else "")
        text = re.sub(r"\s+", " ", text).strip()[:600]
        stt_ms = int((time.time() - t_stt) * 1000)
        if spoken and src not in spoken:
            src = spoken[0]  # detection outside the languages he declared: trust his native language
        if not text or _CAP_JUNK.match(text):
            return "silence"
        if peer.gone or room.peers.get(peer.peer_id) is not peer:
            return "left"
        # John 30 Nov: every reader gets HIS language. Only a speaker who declared exactly ONE language is trusted to be
        # in it already; otherwise the translator also gets that reader's language (it leaves text already in it alone)
        sure = len(spoken) == 1 and src == spoken[0]
        targets = sorted({p.cap_read for p in room.peers.values() if p.cap_read and not (sure and p.cap_read == src)})
        tr: dict[str, str] = {}
        llm = "m2m100" not in AI_MT_MODEL
        # estimate per language: Llama 3.3 70B fast measured 7.6 (en) - 28 (bn) neurons for a 110-character phrase
        est_each = (8.0 + len(text) / 5.0) if llm else ((len(text) / 3.0) * 2.4 + 8) * MT_NEURONS_PER_TOKEN
        t_mt = time.time()
        wanted = list(targets)  # every reader language this phrase should reach (the hosts see what it did not)
        # John 1 Dec route A: from or into Bengali -> Google Translate (falls back to Llama if it fails)
        gt_targets = [t for t in targets if GT_KEY and (src in GT_LANGS or t in GT_LANGS)]
        if gt_targets and not _ext_charge("gt_chars", len(text) * len(gt_targets)):
            gt_targets = []
        if gt_targets:
            gt_outs = await asyncio.gather(*[_google_mt(text, src if sure else "", t) for t in gt_targets])
            for t, o in zip(gt_targets, gt_outs):
                if o:
                    tr[t] = o.strip()[:900]
        targets = [t for t in targets if t not in tr]
        if targets and not _cap_charge(room.code, len(targets) * est_each):
            targets = []  # over the ceiling: the original line is still shown
        if targets:
            src_name = (CAPTION_LANG_NAMES.get(src, src) if src else "the speaker's language")
            if len(spoken) > 1:
                src_name = " / ".join(CAPTION_LANG_NAMES.get(x, x) for x in ([src] + [x for x in spoken if x != src]))

            def _mt_payload(t: str) -> dict[str, Any]:
                if not llm:
                    return {"text": text, "source_lang": src or "en", "target_lang": t}
                return {"messages": [
                    {"role": "system", "content": f"You translate live church-meeting speech from {src_name} "
                                                  f"into {CAPTION_LANG_NAMES.get(t, t)}. Output ONLY the complete translation, "
                                                  "nothing else. Keep names and Bible references accurate. If the text is "
                                                  f"already in {CAPTION_LANG_NAMES.get(t, t)}, output it unchanged."},
                    {"role": "user", "content": text}],
                    "max_tokens": min(600, 60 + len(text) * 2), "temperature": 0.1}
            outs = await asyncio.gather(*[_ai_run(AI_MT_MODEL, _mt_payload(t), timeout=20) for t in targets])
            spent = 0.0
            for t, o in zip(targets, outs):
                if not o:
                    continue
                out = o.get("response") if llm else o.get("translated_text")
                if isinstance(out, (dict, list)):
                    out = json.dumps(out, ensure_ascii=False)
                if isinstance(out, str) and out.strip():
                    tr[t] = out.strip().strip('"').strip()[:900]
                u = o.get("usage") if isinstance(o.get("usage"), dict) else {}
                spent += float(u.get("neurons") or est_each)
            extra = spent - len(targets) * est_each  # charge what Cloudflare actually counted
            if extra > 0:
                _cap_charge(room.code, extra, force=True)
        mt_ms = int((time.time() - t_mt) * 1000) if tr else 0
        if ph_report is not None:  # a name used nowhere else here ("out" and "info" are locals above)
            ph_report["missing"] = [t for t in wanted if t not in tr]
    msg = {"type": "caption", "peerId": peer.peer_id, "name": peer.name, "lang": src, "text": text, "tr": tr,
           "at": int(time.time() * 1000), "ms": int((time.time() - t0) * 1000), "sttMs": stt_ms, "mtMs": mt_ms}
    await asyncio.gather(*[send_json(p.ws, msg) for p in list(room.peers.values()) if p.cap_read], return_exceptions=True)
    return "ok"


# ------------------------------------------------------------------ Proyector (v2.5, John 30 Nov 2026)
PROY_BIBLE = PJ.Bible(DATA_DIR / "bible_cache", user_agent=TURN_UA["User-Agent"],
                      bolls_base=(MP.read_dotenv_val("MEETINGS_BOLLS_BASE") or PJ.BOLLS_BASE),
                      getbible_base=(MP.read_dotenv_val("MEETINGS_GETBIBLE_BASE") or PJ.GETBIBLE_BASE))
PROY_LIB = PJ.Library(DATA_DIR / "library")
PROY_IMPORT_MAX = 2 * 1024 * 1024


def _proy_auth(request: web.Request) -> tuple[str, str, str] | None:
    """(brand, who, room code) for the logged-in host (any room, ?brand= or the site's brand) or a host/co-host of a
    live room (X-Room-Code + X-Mod-Token: only that room's brand and that room's agenda)."""
    code = clean_code(request.headers.get("X-Room-Code", ""))
    tok = request.headers.get("X-Mod-Token", "").strip()
    room = ROOMS.get(code) if code else None
    if room is not None and tok and _mod_token_ok(room, tok):
        return room.brand, "co-host", code
    if is_host_authenticated(request):
        b = brand_or_site(request.query.get("brand"), request)
        return (room.brand if room is not None else b), "host", code
    return None


def _proy_deny() -> web.Response:
    return web.json_response({"error": "host_or_cohost_required"}, status=401)


async def handle_proy_bible(request: web.Request) -> web.Response:
    a = _proy_auth(request)
    if not a:
        return _proy_deny()
    brand = a[0]
    ref = PJ.parse_ref(request.query.get("ref", "")[:60])
    if not ref:
        return web.json_response({"error": "bad_reference"}, status=400)
    ver = request.query.get("v") or PJ.DEFAULT_VERSION.get(brand, "RVR1960")
    if ver not in PJ.VERSIONS:
        return web.json_response({"error": "bad_version", "versions": list(PJ.VERSIONS)}, status=400)
    alt: dict[int, str] = {}
    for part in request.query.get("alt", "")[:600].split(","):
        if ":" in part:
            n, v = part.split(":", 1)
            if re.fullmatch(r"[0-9]{1,3}", n.strip()) and v.strip() in PJ.VERSIONS:
                alt[int(n)] = v.strip()
    try:
        verses = await PJ_passage(ref, ver, alt)
    except ValueError:
        return web.json_response({"error": "bad_reference"}, status=400)
    except Exception:
        return web.json_response({"error": "bible_unavailable"}, status=503)
    if not verses:
        return web.json_response({"error": "verses_not_found"}, status=404)
    lang = PJ.VERSIONS[ver]["lang"]
    return web.json_response({"ref": PJ.format_ref(ref, lang), "version": ver, "verses": verses})


async def PJ_passage(ref: dict[str, Any], ver: str, alt: dict[int, str]) -> list[dict[str, Any]]:
    return await asyncio.wait_for(PROY_BIBLE.passage(ref, ver, alt), 25)


async def handle_proy_griego_json(request: web.Request) -> web.Response:
    """Public read-only Greek/Hebrew glossary cards JSON for the current site brand (/proyector/griego.json)."""
    brand = brand_or_site(request.query.get("brand"), request)
    public_keys = ("id", "kind", "title", "orig", "translit", "meaning", "heading", "note", "ref", "script", "tags")
    cards = [
        {k: it[k] for k in public_keys if k in it}
        for it in PROY_LIB.items(brand)
        if it.get("kind") == "greek"
    ]
    return web.json_response(
        {"brand": brand, "count": len(cards), "items": cards},
        headers={"Cache-Control": "public, max-age=60"},
    )


async def handle_proy_library(request: web.Request) -> web.Response:
    a = _proy_auth(request)
    if not a:
        return _proy_deny()
    brand = a[0]
    return web.json_response({"brand": brand, "items": PROY_LIB.items(brand), "versions": list(PJ.VERSIONS),
                              "defaultVersion": PJ.DEFAULT_VERSION.get(brand, "RVR1960")})


async def handle_proy_library_put(request: web.Request) -> web.Response:
    a = _proy_auth(request)
    if not a:
        return _proy_deny()
    try:
        raw = await request.json()
    except Exception:
        return web.json_response({"error": "bad_json"}, status=400)
    if not isinstance(raw, dict):
        return web.json_response({"error": "bad_item"}, status=400)
    res = await PROY_LIB.upsert(a[0], raw, a[1])
    if isinstance(res, str):
        return web.json_response({"error": res}, status=400)
    return web.json_response({"ok": True, "item": res})


async def handle_proy_library_delete(request: web.Request) -> web.Response:
    a = _proy_auth(request)
    if not a:
        return _proy_deny()
    ok = await PROY_LIB.delete(a[0], request.match_info.get("item", "")[:24])
    return web.json_response({"ok": ok}, status=200 if ok else 404)


async def handle_proy_import(request: web.Request) -> web.Response:
    """Songs from plain text (.txt), OpenLyrics (.xml with <song>) or OpenSong (.xml with <lyrics>)."""
    a = _proy_auth(request)
    if not a:
        return _proy_deny()
    try:
        reader = await request.multipart()
    except Exception:
        return web.json_response({"error": "multipart_required"}, status=400)
    songs: list[dict[str, Any]] = []
    failed: list[str] = []
    n = 0
    total = 0
    while True:
        part = await reader.next()
        if part is None:
            break
        if part.name != "file":
            while await part.read_chunk(65536):  # drained, but counted against the request cap
                total += 65536
                if total > 4 * PROY_IMPORT_MAX:
                    return web.json_response({"error": "request_too_large"}, status=413)
            continue
        n += 1
        if n > 50:
            break
        name = Path(part.filename or "cancion.txt").name[:120]
        raw = b""
        while True:
            chunk = await part.read_chunk(65536)
            if not chunk:
                break
            raw += chunk
            total += len(chunk)
            if len(raw) > PROY_IMPORT_MAX or total > 4 * PROY_IMPORT_MAX:
                return web.json_response({"error": "file_too_large", "file": name}, status=413)
        try:
            low = name.lower()
            if low.endswith((".html", ".htm")):  # sermon glossary page: Greek/Hebrew cards (text only, no script runs)
                cards = await asyncio.wait_for(asyncio.to_thread(PJ.glossary_cards_from_html, raw), 10)
                songs.extend(cards)
                if not cards:
                    failed.append(name)
                continue
            if low.endswith(".docx"):  # sermon document: outline cards
                cards = await asyncio.wait_for(asyncio.to_thread(PJ.outline_cards_from_docx, raw), 10)
                songs.extend(cards)
                if not cards:
                    failed.append(name)
                continue
            if low.endswith((".vpc", ".json")):  # VideoPsalm songbook or Greek/Hebrew glossary JSON
                try:
                    vp = await asyncio.wait_for(asyncio.to_thread(PJ.items_from_videopsalm, raw), 10)
                except ValueError as e:
                    if str(e) != "videopsalm_locked":
                        raise
                    failed.append(f"{name} (locked by VideoPsalm / bloqueado por VideoPsalm)")
                    continue
                if vp:
                    songs.extend(vp)
                    continue
                if low.endswith(".json"):
                    gcards = await asyncio.wait_for(asyncio.to_thread(PJ.greek_cards_from_json, raw), 10)
                    if gcards:
                        songs.extend(gcards)
                        continue
                failed.append(name)
                continue
            if low.endswith(".txt"):
                text = raw.decode("utf-8-sig", "replace")
                song = PJ.song_from_text(Path(name).stem, text)
            elif low.endswith(".xml") or b"<song" in raw[:400] or b"<lyrics" in raw:
                song = PJ.song_from_openlyrics(raw) if b"openlyrics" in raw[:600].lower() else PJ.song_from_opensong(raw)
            else:
                song = PJ.song_from_opensong(raw)  # OpenSong files often have no extension
        except Exception:
            song = None
        if song:
            songs.append(song)
        else:
            failed.append(name)
    added, bad = await PROY_LIB.add_many(a[0], songs, a[1]) if songs else (0, 0)
    return web.json_response({"ok": True, "added": added, "failed": failed + ([f"{bad} over the limit"] if bad else [])})


async def handle_proy_agenda(request: web.Request) -> web.Response:
    a = _proy_auth(request)
    if not a:
        return _proy_deny()
    code = clean_code(request.match_info.get("code", ""))
    if a[1] != "host" and code != a[2]:
        return _proy_deny()
    if request.method == "GET":
        return web.json_response({"code": code, "entries": PROY_LIB.agenda(a[0], code)})
    try:
        body = await request.json()
    except Exception:
        return web.json_response({"error": "bad_json"}, status=400)
    entries = await PROY_LIB.set_agenda(a[0], code, (body or {}).get("entries") if isinstance(body, dict) else None, a[1])
    return web.json_response({"ok": True, "code": code, "entries": entries})


# ------------------------------------------------------------------ IP cameras (v2.6, John 30 Nov 2026)
CAM_STORE = CAM.CameraStore(DATA_DIR / "cameras.json")
CAM_TICKETS = CAM.Tickets()
CAM_HUBS: dict[str, CAM.Hub] = {}
# John 30 Nov 2026: cameras only in the AlertnessAI.com version (Sergio's copy is a rebrand of it), never on BH.
_CAM_RAW = MP.read_dotenv_val("MEETINGS_CAMERA_BRANDS")  # unset = alertness; "none" = off everywhere; aai = alertness
CAM_BRANDS = {{"aai": "alertness"}.get(b.strip().lower(), b.strip().lower())
              for b in (_CAM_RAW if _CAM_RAW is not None and _CAM_RAW.strip() else "alertness").split(",")} & VALID_BRANDS


def _cam_hub_stop_later(cam_id: str, hub: CAM.Hub) -> None:
    async def later() -> None:
        await asyncio.sleep(hub.idle_sec)
        if hub.viewers == 0 and CAM_HUBS.get(cam_id) is hub:
            CAM_HUBS.pop(cam_id, None)  # first unpublish (a new viewer then gets a fresh hub), then stop
            await hub.stop_proc()
            if hub.task:
                hub.task.cancel()
    asyncio.create_task(later())


async def handle_cameras_list(request: web.Request) -> web.Response:
    a = _proy_auth(request)
    if not a:
        return _proy_deny()
    host = is_host_authenticated(request)
    on = a[0] in CAM_BRANDS
    return web.json_response({"brand": a[0], "enabled": on, "cameras": CAM_STORE.public(a[0], with_mask=host) if on else [],
                              "canEdit": bool(host and on)})


async def handle_cameras_add(request: web.Request) -> web.Response:
    if not is_host_authenticated(request):
        return web.json_response({"error": "host_login_required"}, status=401)
    try:
        body = await request.json()
    except Exception:
        return web.json_response({"error": "bad_json"}, status=400)
    if not isinstance(body, dict):
        return web.json_response({"error": "bad_json"}, status=400)
    brand = brand_or_site(body.get("brand"), request)
    if brand not in CAM_BRANDS:
        return web.json_response({"error": "camera_brand_off"}, status=400)
    res = await CAM_STORE.add(str(body.get("name") or ""), str(body.get("url") or ""), brand)
    if isinstance(res, str):
        return web.json_response({"error": res}, status=400)
    return web.json_response({"ok": True, "camera": res})


async def handle_cameras_delete(request: web.Request) -> web.Response:
    if not is_host_authenticated(request):
        return web.json_response({"error": "host_login_required"}, status=401)
    cam_id = request.match_info.get("cam", "")[:20]
    ok = await CAM_STORE.delete(cam_id)
    hub = CAM_HUBS.pop(cam_id, None)
    if hub:
        await hub.stop_proc()
        if hub.task:
            hub.task.cancel()
    return web.json_response({"ok": ok}, status=200 if ok else 404)


async def handle_camera_ticket(request: web.Request) -> web.Response:
    a = _proy_auth(request)
    if not a:
        return _proy_deny()
    cam = CAM_STORE.get(request.match_info.get("cam", "")[:20])
    if not cam or cam.get("brand") not in CAM_BRANDS or (cam.get("brand") != a[0] and a[1] != "host"):
        return web.json_response({"error": "camera_not_found"}, status=404)
    t = CAM_TICKETS.issue(cam["id"])
    return web.json_response({"ticket": t, "stream": f"/api/cameras/{cam['id']}/mjpeg?t={t}",
                              "snapshot": f"/api/cameras/{cam['id']}/snapshot?t={t}", "expiresIn": int(CAM.TICKET_SEC)})


def _camera_hub(cam: dict[str, Any]) -> CAM.Hub | str:
    hub = CAM_HUBS.get(cam["id"])
    if hub is None:
        if sum(1 for h in CAM_HUBS.values() if h.running()) >= CAM.MAX_RUNNING:
            return "too_many_cameras_running"
        ff = MP.find_ffmpeg()
        if not ff:
            return "ffmpeg_missing"
        hub = CAM.Hub(ff, cam["url"])
        CAM_HUBS[cam["id"]] = hub
    return hub


async def handle_camera_mjpeg(request: web.Request) -> web.StreamResponse:
    cam_id = request.match_info.get("cam", "")[:20]
    if not CAM_TICKETS.ok(request.query.get("t", ""), cam_id):
        return web.json_response({"error": "ticket_required"}, status=401)
    cam = CAM_STORE.get(cam_id)
    if not cam or cam.get("brand") not in CAM_BRANDS:
        return web.json_response({"error": "camera_not_found"}, status=404)
    hub = _camera_hub(cam)
    if isinstance(hub, str):
        return web.json_response({"error": hub}, status=503)
    if hub.viewers >= CAM.MAX_VIEWERS:
        return web.json_response({"error": "too_many_viewers"}, status=503)
    hub.viewers += 1
    hub.last_viewer = time.time()
    resp = web.StreamResponse(headers={"Content-Type": "multipart/x-mixed-replace; boundary=camframe",
                                       "Cache-Control": "no-store", "X-Accel-Buffering": "no"})
    try:
        await hub.start()
        await resp.prepare(request)
        seq, waited = 0, 0.0
        until = time.time() + CAM.STREAM_MAX_SEC  # a stream ends after a few hours; the tile asks for a new ticket
        while time.time() < until:
            frame, new_seq = await hub.next_frame(seq, 10.0)
            if new_seq == seq:
                waited += 10.0
                if not hub.running() or waited >= 30.0:
                    break  # camera unreachable / stopped sending
                continue
            waited, seq = 0.0, new_seq
            await asyncio.wait_for(resp.write(b"--camframe\r\nContent-Type: image/jpeg\r\nContent-Length: " + str(len(frame)).encode()
                                              + b"\r\n\r\n" + frame + b"\r\n"), 15)
    except (ConnectionResetError, asyncio.CancelledError, RuntimeError, asyncio.TimeoutError):
        pass
    finally:
        hub.viewers -= 1
        hub.last_viewer = time.time()
        if hub.viewers == 0:
            _cam_hub_stop_later(cam_id, hub)
    return resp


async def handle_camera_snapshot(request: web.Request) -> web.Response:
    cam_id = request.match_info.get("cam", "")[:20]
    if not CAM_TICKETS.ok(request.query.get("t", ""), cam_id):
        return web.json_response({"error": "ticket_required"}, status=401)
    cam = CAM_STORE.get(cam_id)
    if not cam or cam.get("brand") not in CAM_BRANDS:
        return web.json_response({"error": "camera_not_found"}, status=404)
    hub = _camera_hub(cam)
    if isinstance(hub, str):
        return web.json_response({"error": hub}, status=503)
    hub.viewers += 1
    try:
        await hub.start()
        frame, _ = await hub.next_frame(0, 12.0) if not hub.frame else (hub.frame, hub.seq)
    finally:
        hub.viewers -= 1
        hub.last_viewer = time.time()
        if hub.viewers == 0:
            _cam_hub_stop_later(cam_id, hub)
    if not frame:
        return web.json_response({"error": "camera_unreachable"}, status=504)
    return web.Response(body=frame, content_type="image/jpeg", headers={"Cache-Control": "no-store"})


async def handle_caption_audio(request: web.Request) -> web.Response:
    """POST one spoken phrase of the sender's OWN microphone (headers X-Peer-Id + X-Cap-Ticket)."""
    room = ROOMS.get(clean_code(request.match_info.get("code", "")))
    peer = room.peers.get(request.headers.get("X-Peer-Id", "")) if room else None
    tok = request.headers.get("X-Cap-Ticket", "")
    if not peer or not tok or not secrets.compare_digest(_b(tok), _b(peer.cap_ticket)):
        return web.json_response({"error": "not_in_room"}, status=403)
    if not captions_state(room)["active"]:
        return web.json_response({"error": "captions_off"}, status=409)
    if peer.muted:
        return web.json_response({"error": "muted"}, status=409)
    if peer.cap_bucket is None:
        peer.cap_bucket = _Bucket(CAPTION_PER_SEC, CAPTION_BURST)
    if not peer.cap_bucket.take():
        return web.json_response({"error": "rate_limited"}, status=429)
    if (request.content_length or 0) > CAPTION_MAX_BYTES:
        return web.json_response({"error": "too_big"}, status=413)
    if _CAP_WAITING["n"] >= CAPTION_MAX_WAITING:
        return web.json_response({"error": "busy"}, status=503)
    try:  # the WHOLE body (content.read(n) returns only what is buffered: review a0b4268, HIGH)
        raw = await asyncio.wait_for(request.read(), timeout=20)
    except asyncio.TimeoutError:
        return web.json_response({"error": "timeout"}, status=408)
    except web.HTTPRequestEntityTooLarge:
        return web.json_response({"error": "too_big"}, status=413)
    if len(raw) > CAPTION_MAX_BYTES:
        return web.json_response({"error": "too_big"}, status=413)
    _CAP_WAITING["n"] += 1
    try:
        ph_report: dict = {}
        status = await caption_phrase(room, peer, raw, ph_report)
        if status not in ("too_short", "left") and ROOMS.get(room.code) is room:
            # in the background: a slow host phone never delays this reply (review a9f61d1)
            t = asyncio.get_running_loop().create_task(send_cap_live(room, peer, status, ph_report.get("missing", ())))
            _CAP_LIVE_TASKS.add(t); t.add_done_callback(_CAP_LIVE_TASKS.discard)
        if _CF_OUT.pop("announce", False):  # the limit was just found: every room with subtitles hears it once
            for r in list(ROOMS.values()):
                if any(p.cap_read for p in r.peers.values()):
                    await broadcast(r, {"type": "captions_state", "captions": captions_state(r)})
    finally:
        _CAP_WAITING["n"] -= 1
    code = 429 if status in ("daily_cap", "rate_limited") else 200
    return web.json_response({"status": status}, status=code)


def main_room(brand: str) -> str:
    return MAIN_ROOMS.get(brand, "reunion-aai")


def _main_room_brand(code: str) -> str:
    if code in BH_ROOMS:
        return "bh"
    return next((b for b, c in MAIN_ROOMS.items() if c == code), "")


def room_for_empty_box(brand: str) -> str:
    """Empty room box for a guest: the site's main room if it is running; otherwise, if exactly ONE room of this site
    is running with a host present (e.g. started from the schedule as 'culto-adoracion'), that room."""
    main = main_room(brand)
    if main in ROOMS and ROOMS[main].peers:
        return main
    # only OPEN rooms: no passcode, not locked, guests wait for admission (a private room is never revealed)
    live = [r.code for r in ROOMS.values() if r.brand == brand and r.host_id and r.host_id in r.peers
            and not r.passcode and not r.locked and r.waiting_room]
    if len(live) == 1:
        return live[0]
    if live or main in ROOMS:
        return main
    # Bob (30 Nov) opened another site while John's reunion-aai was the only meeting: nothing of this site is running,
    # so ONE open meeting anywhere is the one he wants (its own entry password and waiting room still apply)
    anywhere = [r.code for r in ROOMS.values() if r.host_id and r.host_id in r.peers and not r.passcode and not r.locked
                and (r.waiting_room or r.code in FIXED_ROOMS)]
    return anywhere[0] if len(anywhere) == 1 else main


def gen_room_code() -> str:
    alphabet = "abcdefghjkmnpqrstuvwxyz23456789"
    part = lambda n: "".join(secrets.choice(alphabet) for _ in range(n))
    return f"{part(3)}-{part(4)}-{part(3)}"


def clean_code(raw: str) -> str:
    return "".join(c for c in (raw or "").strip().lower() if c.isalnum() or c in "-_")[:48]


_STREAM_ADDR = re.compile(r"rtmps?:|live-api|facebook\.com|youtube\.com|youtu\.be|ivoox", re.I)
_STREAM_CODE = re.compile(r"^rtmps?|live-?api|facebook|youtube|ivoox")  # the same, after clean_code (no ':' '/' '.')


def room_code_for(brand: str, raw) -> str:
    """The room a host starts or a guest joins (John 2 Dec 2026: 'We only need one room in BH'). Every BH meeting is
    reunion-bh whatever the box says; elsewhere a pasted stream address (Facebook/YouTube RTMP, iVoox) is ignored, so
    the empty-box rules pick the site's main room. '' = empty box."""
    raw = str(raw or "")
    code = "" if _STREAM_ADDR.search(raw) else clean_code(raw)
    if _STREAM_CODE.search(code):
        code = ""
    if code in FIXED_ROOMS:
        return code  # a site's main room or BH Room 2/3, chosen on purpose (John switches AAI | AB | BH)
    return MAIN_ROOMS["bh"] if brand == "bh" else code


# --- Persistent DB (Scheduled/Recurring Meetings + Recordings) ---------------

DEFAULT_SCHEDULES = [
    {
        "id": "bh-escuela-dominical",
        "brand": "bh",
        "title": "Escuela Dominical de Bautistas Históricos",
        "code": "escuela-dominical",
        "recurrence": "weekly",
        "days": [0],  # 0=Sun..6=Sat
        "date": "",
        "time": "10:30",
        "durationMin": 90,
        "waitingRoom": True,
        "passcode": "",  # entry protection = MEETINGS_GUEST_PASSWORD_BH in .env (never in the public repo)
        "autoRecord": True,
        "notes": "Domingo 10:30 (Hora de Chile) — Horario fijo de ministerio.php.",
    },
    {
        "id": "bh-culto-adoracion",
        "brand": "bh",
        "title": "Culto de Adoración de Bautistas Históricos",
        "code": "culto-adoracion",
        "recurrence": "weekly",
        "days": [0],
        "date": "",
        "time": "18:30",
        "durationMin": 90,
        "waitingRoom": True,
        "passcode": "",  # entry protection = MEETINGS_GUEST_PASSWORD_BH in .env (never in the public repo)
        "autoRecord": True,
        "notes": "Domingo 18:30 (Hora de Chile) — Horario fijo de ministerio.php.",
    },
    {
        "id": "bh-estudio-martes",
        "brand": "bh",
        "title": "Estudio de Libro Teológico o Comentario Bíblico - Martes",
        "code": "estudio-martes",
        "recurrence": "weekly",
        "days": [2],
        "date": "",
        "time": "21:05",
        "durationMin": 75,
        "waitingRoom": True,
        "passcode": "",  # entry protection = MEETINGS_GUEST_PASSWORD_BH in .env (never in the public repo)
        "autoRecord": True,
        "notes": "Martes 21:05 (Hora de Chile) — Horario fijo de ministerio.php.",
    },
    {
        "id": "bh-discipulado-viernes",
        "brand": "bh",
        "title": "Discipulado de Bautistas Históricos - Viernes",
        "code": "discipulado-viernes",
        "recurrence": "weekly",
        "days": [5],
        "date": "",
        "time": "21:00",
        "durationMin": 60,
        "waitingRoom": True,
        "passcode": "",  # entry protection = MEETINGS_GUEST_PASSWORD_BH in .env (never in the public repo)
        "autoRecord": True,
        "notes": "Viernes 21:00 (Hora de Chile) — Discipulado (John, 29 Nov 2026).",
    },
    {
        "id": "bh-discipulado-sabado",
        "brand": "bh",
        "title": "Discipulado de Bautistas Históricos - Sábado",
        "code": "discipulado-sabado",
        "recurrence": "weekly",
        "days": [6],
        "date": "",
        "time": "21:00",
        "durationMin": 60,
        "waitingRoom": True,
        "passcode": "",  # entry protection = MEETINGS_GUEST_PASSWORD_BH in .env (never in the public repo)
        "autoRecord": True,
        "notes": "Sábado 21:00 (Hora de Chile) — Discipulado (John, 29 Nov 2026).",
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
                if int(d.get("defaults_version") or 0) < 2:
                    # 29 Nov 2026: Discipulado split into Friday + Saturday; BH times follow ministerio.php
                    d["schedules"] = [s for s in d["schedules"] if s.get("id") != "bh-discipulado"]
                    have = {s.get("id") for s in d["schedules"]}
                    d["schedules"] += [dict(s) for s in DEFAULT_SCHEDULES if s["brand"] == "bh" and s["id"] not in have]
                    d["defaults_version"] = 2
                    save_db(d)
                return d
        except Exception:
            pass
    d = {"schedules": list(DEFAULT_SCHEDULES), "recordings": [], "defaults_version": 2}
    save_db(d)
    return d


def save_db(d: dict[str, Any]) -> None:
    tmp = DB_FILE.with_suffix(".tmp")
    tmp.write_text(json.dumps(d, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    tmp.replace(DB_FILE)


# --- RSVP: Yes / No / Maybe per scheduled meeting and occurrence (John 1 Dec 2026) --------------------------
RSVP_ANSWERS = ("yes", "no", "maybe")
RSVP_MAX_PER_OCC = 400        # answers kept for one meeting date
RSVP_KEEP_DAYS = 14           # older meeting dates are dropped (re-check 35d1e8f: 120 days filled the global cap)
RSVP_PER_SEC = 1.0 / 6.0      # answers per address: one every 6 s on average ...
RSVP_BURST = 8.0              # ... after a burst of 8
RSVP_PER_ADDR = 40            # answers one address may add for one meeting date (a church Wi-Fi shares one address)
RSVP_MAX_TOTAL = 6000         # all dates of all meetings together
_RSVP: dict[str, Any] = {"loaded": False, "data": {}}
_RSVP_RATE: dict[str, Any] = {}


def _clean_text(v: Any, n: int) -> str:
    """Plain printable text: no lone surrogates (review e80b3ba BLOCKER), no control/format characters."""
    if not isinstance(v, str):
        return ""
    v = v.encode("utf-8", "replace").decode("utf-8", "replace")
    v = re.sub(r"[\t\r\n]+", " ", v)
    v = "".join(c for c in v if c in "\u200c\u200d" or unicodedata.category(c) not in ("Cc", "Cf", "Cs", "Co", "Cn"))
    return re.sub(r"\s+", " ", v).strip()[:n]


def _rsvp_file() -> Path:
    return DB_FILE.parent / "rsvp.json"


def _rsvp_load() -> dict[str, Any]:
    if not _RSVP["loaded"]:
        f = _rsvp_file()
        try:
            raw = f.read_text(encoding="utf-8") if f.exists() else "{}"
        except OSError:
            raise  # e.g. a lock: never treat a good file as corrupt (review e80b3ba); the caller answers 500
        try:
            d = json.loads(raw)
            _RSVP["data"] = {k: v for k, v in d.items() if isinstance(v, dict)} if isinstance(d, dict) else {}
        except ValueError:
            _RSVP["data"] = {}
            try:
                f.replace(f.with_name(f"rsvp.corrupt-{int(time.time())}.json"))
            except Exception:
                pass
        _RSVP["loaded"] = True
    return _RSVP["data"]


def _rsvp_save() -> None:
    data = _RSVP["data"]
    cutoff = (datetime.date.today() - datetime.timedelta(days=RSVP_KEEP_DAYS)).isoformat()
    for k in [k for k in data if k.split("|", 1)[-1] < cutoff]:
        data.pop(k, None)
    f = _rsvp_file()
    tmp = f.with_suffix(".tmp")
    tmp.write_text(json.dumps(data, ensure_ascii=True, separators=(",", ":")) + "\n", encoding="utf-8")
    tmp.replace(f)


def next_occurrence(s: dict[str, Any], now: datetime.datetime | None = None) -> str:
    """The date (YYYY-MM-DD, server local time = Chile) of this schedule's next meeting, counting a meeting until it
    has ended. '' if it cannot be worked out (never raises: the public schedule list depends on it)."""
    try:
        return _next_occurrence(s, now or datetime.datetime.now())
    except Exception:
        return ""


def _next_occurrence(s: dict[str, Any], now: datetime.datetime) -> str:
    m = re.fullmatch(r"(\d{1,2}):(\d{2})", str(s.get("time") or "11:00").strip()[:5])
    if not m or int(m.group(1)) > 23 or int(m.group(2)) > 59:
        return ""
    hh, mm = int(m.group(1)), int(m.group(2))
    try:
        dur = datetime.timedelta(minutes=max(1, min(1440, int(s.get("durationMin") or 60))))
    except (TypeError, ValueError):
        dur = datetime.timedelta(minutes=60)
    rec = s.get("recurrence")

    def ends(d: datetime.date) -> datetime.datetime:
        return datetime.datetime(d.year, d.month, d.day, hh, mm) + dur
    if rec == "once":
        d = datetime.date.fromisoformat(str(s.get("date") or "")[:10])
        return d.isoformat() if now < ends(d) else ""  # a past one-time meeting takes no more answers
    if rec == "daily":
        for k in (-1, 0, 1):  # -1: a meeting that crossed midnight is still running
            d = now.date() + datetime.timedelta(days=k)
            if now < ends(d) and (k >= 0 or now >= ends(d) - dur):
                return d.isoformat()
        return ""
    if rec == "weekly":
        raw = s.get("days") or []
        days = {int(x) for x in (raw if isinstance(raw, list) else []) if isinstance(x, int) or (isinstance(x, str) and x.isascii() and x.isdigit())}
        for k in range(-1, 8):
            d = now.date() + datetime.timedelta(days=k)
            if (d.weekday() + 1) % 7 in days and now < ends(d) and (k >= 0 or now >= ends(d) - dur):
                return d.isoformat()
        return ""
    if rec == "monthly":
        try:
            dom = int(str(s.get("date") or "")[8:10])
        except ValueError:
            return ""
        y, m = now.year, now.month
        for _ in range(3):
            try:
                d = datetime.date(y, m, dom)
                if now < ends(d):
                    return d.isoformat()
            except ValueError:
                pass
            y, m = (y + 1, 1) if m == 12 else (y, m + 1)
    return ""


def _find_schedule(sid: str) -> dict[str, Any] | None:
    return next((x for x in load_db()["schedules"] if x.get("id") == sid), None)


def rsvp_report(s: dict[str, Any], occ: str) -> dict[str, Any]:
    """Names by answer for one meeting date: for the host / co-hosts only."""
    entries = _rsvp_load().get(f"{s['id']}|{occ}", {})
    out: dict[str, Any] = {"id": s["id"], "title": s.get("title", ""), "occurrence": occ,
                           "yes": [], "no": [], "maybe": []}
    for e in sorted(entries.values(), key=lambda e: str(e.get("name", "")).casefold()):
        if isinstance(e, dict) and e.get("answer") in RSVP_ANSWERS:
            out[e["answer"]].append({"name": e.get("name", ""), "at": e.get("at", 0)})
    return out


async def handle_rsvp_get(request: web.Request) -> web.Response:
    """Public: the meeting's next date and THIS person's own answer (from their private token). No names of others."""
    s = _find_schedule(request.match_info.get("sid", ""))
    if not s:
        raise web.HTTPNotFound()
    occ = next_occurrence(s)
    tok = str(request.query.get("token") or "")[:40]
    mine = _rsvp_load().get(f"{s['id']}|{occ}", {}).get(tok) if tok else None
    return web.json_response({"id": s["id"], "title": s.get("title", ""), "occurrence": occ,
                              "mine": {"name": mine.get("name", ""), "answer": mine.get("answer", "")} if mine else None})


async def handle_rsvp_post(request: web.Request) -> web.Response:
    """Public: answer Yes / No / Maybe for the meeting's next date (or change one's answer with the token)."""
    ip = _client_ip(request)
    if not _shared_bucket(("rsvp", ip), RSVP_PER_SEC, RSVP_BURST).take():  # before any DB read (review e80b3ba)
        return web.json_response({"error": "rate_limited"}, status=429)
    s = _find_schedule(request.match_info.get("sid", ""))
    if not s:
        raise web.HTTPNotFound()
    try:
        data = await request.json()
    except Exception:
        return web.json_response({"error": "bad_request"}, status=400)
    if not isinstance(data, dict):
        return web.json_response({"error": "bad_request"}, status=400)
    answer = data.get("answer") if isinstance(data.get("answer"), str) else ""
    answer = answer.lower()
    name = _clean_text(data.get("name"), 60)
    if answer not in RSVP_ANSWERS or not name:
        return web.json_response({"error": "name_and_answer_needed"}, status=400)
    occ = next_occurrence(s)
    if not occ:
        return web.json_response({"error": "no_upcoming_date"}, status=409)
    data_all = _rsvp_load()
    key = f"{s['id']}|{occ}"
    entries = data_all.setdefault(key, {})
    tok = data.get("token") if isinstance(data.get("token"), str) else ""
    tok = tok[:40]
    addr = hashlib.sha256(("rsvp|" + ip).encode()).hexdigest()[:12]  # the address itself is never stored
    if not (tok and tok in entries):
        today = datetime.date.today().isoformat()
        live = sum(len(v) for k, v in data_all.items() if k.split("|", 1)[-1] >= today)  # past dates never block
        if len(entries) >= RSVP_MAX_PER_OCC or live >= RSVP_MAX_TOTAL:
            return web.json_response({"error": "full"}, status=429)
        if sum(1 for e in entries.values() if isinstance(e, dict) and e.get("a") == addr) >= RSVP_PER_ADDR:
            return web.json_response({"error": "too_many_from_address"}, status=429)
        tok = secrets.token_urlsafe(12)
    before = entries.get(tok)
    entries[tok] = {"name": name, "answer": answer, "at": int(time.time()), "a": addr}
    try:
        _rsvp_save()
    except Exception:
        if before is None:  # a failed save never leaves a half-made answer behind
            entries.pop(tok, None)
        else:
            entries[tok] = before
        return web.json_response({"error": "save_failed"}, status=500)
    return web.json_response({"token": tok, "answer": answer, "occurrence": occ})


async def handle_rsvp_list(request: web.Request) -> web.Response:
    """Host only: who answered Yes / No / Maybe for the next date (or ?occ=YYYY-MM-DD)."""
    require_host(request)
    s = _find_schedule(request.match_info.get("sid", ""))
    if not s:
        raise web.HTTPNotFound()
    occ = str(request.query.get("occ") or "")[:10] or next_occurrence(s)
    return web.json_response(rsvp_report(s, occ))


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
    screen_stream_id: str = ""
    speaking: bool = False
    vbg: str = "none"
    wants_present: bool = False  # asked at login to share hymnal pages (a host/co-host decides)
    turn_username: str = ""      # this participant's own TURN credential (revoked when they leave)
    gone: bool = False           # the socket's handler has finished (set first thing in its cleanup)
    addr: str = ""               # rate-limit key of the connection (per-address TURN allowance)
    cap_read: str = ""           # subtitle language this person reads ("" = subtitles off)
    cap_also: tuple = ()         # other languages this person may speak (John 30 Nov)
    cap_speak: str = ""          # language this person speaks ("" = detect it)
    cap_ticket: str = field(default_factory=lambda: secrets.token_urlsafe(18))  # authorises this person's audio posts
    cap_bucket: Any = None
    cap_audio: Any = None
    rejoin_token: str = ""       # re-entry pass for this meeting (John 30 Nov: admitted people skip the waiting room)
    cap_capturing: bool = False  # this person's page is transcribing their microphone right now (John 1 Dec host view)

    def public_info(self, room: Room) -> dict[str, Any]:
        return {
            "peerId": self.peer_id,
            "name": self.name,
            "isHost": self.peer_id == room.host_id,
            "isCoHost": self.peer_id in room.cohost_ids,
            "canPresent": room.can_present(self.peer_id),
            "muted": self.muted,
            "videoOff": self.video_off,
            "handRaised": self.hand_raised,
            "sharing": self.sharing,
            "screenStreamId": self.screen_stream_id,
            "speaking": self.speaking,
            "vbg": self.vbg,
            "wantsPresent": self.wants_present and not room.can_present(self.peer_id),
        }


VALID_CHAT_POLICIES = {"everyone", "public_only", "hosts_only", "disabled"}
MAX_WB_STROKES = 2000
MAX_WB_POINTS = 60000  # all strokes of a room together (one full board stays a few MB at most)


@dataclass
class Room:
    code: str
    title: str
    brand: str = "alertness"
    passcode: str = ""
    waiting_room: bool = True  # public internet: guests wait for a host unless the host opens the room
    locked: bool = False
    allow_participant_share: bool = False  # only hosts/co-hosts share until a host allows participants
    chat_policy: str = "everyone"  # everyone | public_only | hosts_only | disabled
    mute_on_entry: bool = False
    spotlight_id: str | None = None
    screen_sharer_id: str | None = None
    wb_open: bool = False
    wb_owner_id: str | None = None
    wb_allow_all: bool = False
    wb_theme: str = "light"
    wb_strokes: list[dict[str, Any]] = field(default_factory=list)
    host_token: str = field(default_factory=lambda: secrets.token_urlsafe(18))
    presenter_token: str = field(default_factory=lambda: secrets.token_urlsafe(18))
    # host + co-hosts: go live and upload recordings without the host login (John 30 Nov: co-hosts get every power)
    mod_token: str = field(default_factory=lambda: secrets.token_urlsafe(18))
    host_id: str | None = None
    cohost_ids: set[str] = field(default_factory=set)
    presenter_ids: set[str] = field(default_factory=set)
    created_at: float = field(default_factory=time.time)
    empty_since: float = 0.0  # when the room last became empty (media purge ages from here)
    host_capable: set = field(default_factory=set)
    readmit: dict = field(default_factory=dict)  # re-entry pass -> (issued at, name casefold); admitted = no waiting again
    readmit_until: float = 0.0   # the room emptied: passes still valid until then (a whole-room drop, review 738d1ff)
    cap_status_pending: bool = False  # a hosts' subtitle-view update is already scheduled (John 1 Dec)
    cap_status_last: Any = None       # the last subtitle view sent to the hosts
    peers: dict[str, Peer] = field(default_factory=dict)
    waiting: dict[str, Peer] = field(default_factory=dict)
    chat: list[dict[str, Any]] = field(default_factory=list)
    live_targets: list[str] = field(default_factory=list)
    recording_destinations: list[str] = field(default_factory=list)
    slides: list[dict[str, Any]] = field(default_factory=list)
    active_slide: dict[str, Any] | None = None
    text_overlay: dict[str, Any] | None = None
    audio_state: dict[str, Any] | None = None

    def is_moderator(self, pid: str | None) -> bool:
        return bool(pid) and (pid == self.host_id or pid in self.cohost_ids)

    def can_present(self, pid: str | None) -> bool:
        return self.is_moderator(pid) or (bool(pid) and pid in self.presenter_ids)

    def has_online_moderator(self) -> bool:
        return (self.host_id in self.peers) or any(c in self.peers for c in self.cohost_ids)

    def wb_state(self) -> dict[str, Any]:
        return {
            "open": self.wb_open,
            "ownerId": self.wb_owner_id,
            "allowAll": self.wb_allow_all,
            "theme": self.wb_theme,
            "strokes": self.wb_strokes[-MAX_WB_STROKES:],
        }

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
            "allowParticipantShare": self.allow_participant_share,
            "chatPolicy": self.chat_policy,
            "muteOnEntry": self.mute_on_entry,
            "spotlightId": self.spotlight_id,
            "screenSharerId": self.screen_sharer_id,
            "wbOpen": self.wb_open,
            "wbAllowAll": self.wb_allow_all,
            "hostId": self.host_id,
            "cohostIds": sorted(self.cohost_ids),
            "liveTargets": list(self.live_targets),
            "recordingDestinations": list(self.recording_destinations),
            "createdAt": int(self.created_at * 1000),
        }


ROOMS: dict[str, Room] = {}
LAN_IP = detect_lan_ip()


SEND_TIMEOUT_SEC = 5.0  # a peer that stops reading must not stall the room


_CLOSE_TASKS: set = set()


async def send_json(ws: web.WebSocketResponse, payload: dict[str, Any]) -> None:
    if not ws.closed:
        try:
            data = json.dumps(payload)
            # 5 s, plus time for big frames at a slow 32 KB/s (a full whiteboard is not a "stuck" peer)
            await asyncio.wait_for(ws.send_str(data), timeout=SEND_TIMEOUT_SEC + len(data) / 32768)
        except asyncio.TimeoutError:
            # Drop the stuck connection in the background; everyone else keeps receiving.
            t = asyncio.get_running_loop().create_task(ws.close(code=1011, message=b"send timeout"))
            _CLOSE_TASKS.add(t); t.add_done_callback(_CLOSE_TASKS.discard)
        except Exception:
            pass


async def broadcast(room: Room, payload: dict[str, Any], exclude: str | None = None) -> None:
    tasks = [send_json(peer.ws, payload) for pid, peer in list(room.peers.items()) if pid != exclude]
    if tasks:
        await asyncio.gather(*tasks, return_exceptions=True)


async def notify_host_waiting(room: Room) -> None:
    queue = [{"peerId": p.peer_id, "name": p.name, "since": int(p.joined_at * 1000)} for p in room.waiting.values()]
    tasks = [
        send_json(peer.ws, {"type": "waiting_queue", "queue": queue})
        for pid, peer in list(room.peers.items())
        if room.is_moderator(pid)
    ]
    if tasks:
        await asyncio.gather(*tasks, return_exceptions=True)


READMIT_MAX = 400
READMIT_SEC = 12 * 3600


def readmit_ok(room: Room, token: Any) -> bool:
    if room.readmit_until and time.time() > room.readmit_until:
        room.readmit.clear()  # the meeting really is over: the next one starts with the waiting room again
        room.readmit_until = 0.0
        return False
    t = str(token or "")[:40]
    v = room.readmit.get(t) if t else None
    return bool(v) and time.time() - v[0] < READMIT_SEC


async def admit_peer_to_room(room: Room, peer: Peer, make_host: bool = False, ice: list | None = None) -> None:
    # The TURN credential is made BEFORE the peer becomes visible: nobody may see 'peer_joined' for someone whose own
    # 'joined' (with the current peer list) has not been sent yet (cold review of cf0da24, HIGH).
    if ice is None:
        ice = await ice_servers_for(peer)
    if (peer.gone or peer.ws.closed or ROOMS.get(room.code) is not room
            or (not make_host and len(room.peers) >= MAX_PEERS_PER_ROOM)):
        turn_release(peer)  # left, meeting ended, or the room filled up while the credential was being made
        room.cohost_ids.discard(peer.peer_id)
        room.host_capable.discard(peer.peer_id)
        if not (peer.gone or peer.ws.closed):
            await send_json(peer.ws, {"type": "error", "code": "room_full" if ROOMS.get(room.code) is room else "room_not_found"})
        return
    if make_host and room.host_id in room.peers and room.host_id != peer.peer_id:
        # another host took the seat while this credential was being made: a logged-in host becomes co-host (the
        # 'second pastor' rule); a bare host token never takes or shares the seat while a host is online
        make_host = False
        if peer.peer_id in room.host_capable:
            room.cohost_ids.add(peer.peer_id)
    if make_host:
        room.host_id = peer.peer_id
        room.cohost_ids.discard(peer.peer_id)
    elif room.mute_on_entry:
        peer.muted = True
    if not peer.rejoin_token:
        peer.rejoin_token = secrets.token_urlsafe(18)
        room.readmit[peer.rejoin_token] = (time.time(), peer.name.casefold())
        if len(room.readmit) > READMIT_MAX:
            held = {p.rejoin_token for p in room.peers.values()}
            old = sorted((k for k in room.readmit if k not in held), key=lambda k: room.readmit[k][0])
            for k in old[:len(room.readmit) - READMIT_MAX]:
                room.readmit.pop(k, None)
    existing = [p.public_info(room) for p in room.peers.values()]
    room.peers[peer.peer_id] = peer
    room.readmit_until = 0.0  # someone is back: the passes stay valid for the meeting
    is_host = peer.peer_id == room.host_id
    is_cohost = peer.peer_id in room.cohost_ids
    can_pres = room.can_present(peer.peer_id)
    await send_json(peer.ws, {
        "type": "joined",
        "peerId": peer.peer_id,
        "room": room.summary(),
        "isHost": is_host,
        "isCoHost": is_cohost,
        "canPresent": can_pres,
        "hostToken": room.host_token if is_host else None,
        "presenterToken": room.presenter_token if can_pres else None,
        "modToken": room.mod_token if room.is_moderator(peer.peer_id) else None,
        "rejoinToken": peer.rejoin_token,
        "capPrefs": cap_prefs_get(room.brand, peer.name),
        "captions": captions_state(room),
        "capTicket": peer.cap_ticket,
        "peers": existing,
        "chat": room.chat[-100:],
        "whiteboard": room.wb_state(),
        "iceServers": ice,
        "slides": room.slides[-60:] if can_pres else [],
        "activeSlide": room.active_slide,
        "textOverlay": room.text_overlay,
        "audioState": room.audio_state,
        "muteOnEntry": (not is_host and not is_cohost and room.mute_on_entry),
    })
    await broadcast(room, {
        "type": "peer_joined",
        "peer": peer.public_info(room),
        "room": room.summary(),
    }, exclude=peer.peer_id)
    if room.is_moderator(peer.peer_id):
        await notify_host_waiting(room)
    elif peer.wants_present and not room.can_present(peer.peer_id):
        # tell the hosts/co-hosts once; granting stays a deliberate click (🎞️ next to the name)
        for pid, p in list(room.peers.items()):
            if room.is_moderator(pid):
                await send_json(p.ws, {"type": "present_request", "peerId": peer.peer_id, "name": peer.name})


def cleanup_empty_rooms() -> None:
    now = time.time()
    for r in ROOMS.values():
        if r.peers or r.waiting:
            r.empty_since = 0.0
        elif not getattr(r, "empty_since", 0.0):
            r.empty_since = now
    for code in [c for c, r in ROOMS.items() if not r.peers and not r.waiting and (now - r.created_at) > 3600
                 and (now - (getattr(r, "empty_since", 0.0) or now)) > 900]:
        ROOMS.pop(code, None)
        _cleanup_room_media(code)
    if ROOM_MEDIA_DIR.exists():  # folders of rooms that no longer exist (e.g. after a restart)
        for d in ROOM_MEDIA_DIR.iterdir():
            if d.is_dir() and d.name not in ROOMS:
                shutil.rmtree(d, ignore_errors=True)


def request_origin(request: web.Request) -> str:
    scheme = (request.headers.get("X-Forwarded-Proto") if TRUST_PROXY else None) or request.scheme
    host = request.host  # cloudflared passes the original Host; X-Forwarded-Host is client-controlled
    return f"{scheme}://{host}"


# --- HTTP Endpoints ----------------------------------------------------------

async def handle_index(request: web.Request) -> web.StreamResponse:
    return web.FileResponse(STATIC_DIR / "index.html")


async def handle_sw(request: web.Request) -> web.StreamResponse:
    return web.FileResponse(STATIC_DIR / "sw.js", headers={"Service-Worker-Allowed": "/"})


async def handle_manifest(request: web.Request) -> web.Response:
    brand = brand_or_site(request.query.get("brand"), request)
    if brand == "bh":
        manifest = {
            "name": "Reuniones Bautistas Históricos",
            "short_name": "Reuniones BH",
            "description": "Videoconferencias, predicaciones y estudios bíblicos de Bautistas Históricos.",
            "start_url": "/" if site_brand(request) == "bh" else "/?brand=bh",
            "display": "standalone",
            "background_color": "#0c1726",
            "theme_color": "#0c1726",
            "icons": [
                {"src": "/static/icon-bh-192.png?v=2", "sizes": "192x192", "type": "image/png", "purpose": "any maskable"},
                {"src": "/static/icon-bh-512.png?v=2", "sizes": "512x512", "type": "image/png", "purpose": "any maskable"},
            ],
        }
    elif brand == "ab":
        manifest = {
            "name": "Alertness Books Meetings",
            "short_name": "AB Meetings",
            "description": "Author talks, readings and video meetings by Alertness Books.",
            "start_url": "/" if site_brand(request) == "ab" else "/?brand=ab",
            "display": "standalone",
            "background_color": "#1a1208",
            "theme_color": "#1a1208",
            "icons": [
                {"src": "/static/icon-alertness-192.png", "sizes": "192x192", "type": "image/png", "purpose": "any maskable"},
                {"src": "/static/icon-alertness-512.png", "sizes": "512x512", "type": "image/png", "purpose": "any maskable"},
            ],
        }
    else:
        manifest = {
            "name": "Alertness Meetings",
            "short_name": "Alertness",
            "description": "HD video meetings, screen sharing, recording, and live streaming by Alertness AI.",
            "start_url": "/" if site_brand(request) == "alertness" else "/?brand=alertness",
            "display": "standalone",
            "background_color": "#081320",
            "theme_color": "#081320",
            "icons": [
                {"src": "/static/icon-aai-192.png?v=1", "sizes": "192x192", "type": "image/png", "purpose": "any maskable"},
                {"src": "/static/icon-aai-512.png?v=1", "sizes": "512x512", "type": "image/png", "purpose": "any maskable"},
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
        brand = ROOMS[code].brand if code in ROOMS else site_brand(request)
    raise web.HTTPFound(f"/?room={code}&brand={brand}")


async def handle_site(request: web.Request) -> web.Response:
    """Which site this is, and which room brands ask guests for an entry password (never the passwords)."""
    return web.json_response({
        "siteBrand": site_brand(request),
        "guestPasswordRequired": {b: bool(pw) for b, pw in GUEST_PASSWORDS.items()},
        "cameraBrands": sorted(CAM_BRANDS),
    })


async def handle_health(request: web.Request) -> web.Response:
    cleanup_empty_rooms()
    return web.json_response({
        "ok": True,
        "version": "2.3",
        "service": "Reuniones Bautistas Históricos / Alertness Meetings",
        "brands": ["bh", "alertness", "ab"],
        "bindHost": BIND_HOST,
        "lanIp": None if TRUST_PROXY else LAN_IP,  # do not publish the private LAN address behind a public proxy
        "httpUrl": f"http://localhost:{HTTP_PORT}",
        "httpsUrl": f"https://{LAN_IP}:{HTTPS_PORT}" if ENABLE_LAN_HTTPS else None,
        "authRequired": True,
        "ffmpegReady": bool(MP.find_ffmpeg()),
        "captions": captions_available(),
        "activeRooms": len(ROOMS),
        "activeParticipants": sum(len(r.peers) for r in ROOMS.values()),
    })


async def handle_list_rooms(request: web.Request) -> web.Response:
    cleanup_empty_rooms()
    if not is_host_authenticated(request):
        # Live room codes, host ids and co-host ids are for hosts only (anyone could otherwise walk in).
        return web.json_response({"rooms": []})
    brand = request.query.get("brand", "").strip().lower()
    rooms = [
        r.summary() for r in sorted(ROOMS.values(), key=lambda x: x.created_at, reverse=True)
        if (not brand or brand not in VALID_BRANDS or r.brand == brand)
    ]
    return web.json_response({"rooms": rooms})


def _cleanup_room_media(code: str) -> None:
    d = ROOM_MEDIA_DIR / code
    if d.exists():
        shutil.rmtree(d, ignore_errors=True)


async def _rotate_presenter_token(room: Room) -> None:
    """New upload token whenever someone loses presenter rights (revoke, co-host removal, leaving); only the people
    who still may present receive it, quietly."""
    room.presenter_token = secrets.token_urlsafe(18)
    for pid, p in list(room.peers.items()):
        if room.can_present(pid):
            await send_json(p.ws, {"type": "presenter_token", "presenterToken": room.presenter_token})


_STREAM_TOKENS: dict[str, tuple[Any, str]] = {}     # room code -> (stream socket, token it was opened with)
_RETIRED_MOD: dict[str, list[tuple[str, float]]] = {}  # room code -> [(old token, valid until)]: recording upload only
RETIRED_MOD_SECS = 900  # a recording finishes uploading after its owner left or the meeting ended


def _retire_mod_tokens(code: str, *toks: str) -> None:
    now = time.time()
    keep = [(t, u) for t, u in _RETIRED_MOD.get(code, []) if u > now]
    keep += [(t, now + RETIRED_MOD_SECS) for t in toks if t]
    _RETIRED_MOD[code] = keep[-20:]


_STREAM_WHY: dict[str, str] = {}


def _stream_close(code: str, why: bytes) -> None:
    """Stop this room's live stream (its /ws/stream socket); the stream handler cleans up and logs the STOP."""
    st = _STREAM_TOKENS.get(code)
    if st:
        _STREAM_WHY[code] = why.decode("utf-8", "replace")
        t = asyncio.get_running_loop().create_task(st[0].close(code=1008, message=why))
        _CLOSE_TASKS.add(t); t.add_done_callback(_CLOSE_TASKS.discard)


async def _rotate_mod_token(room: Room) -> None:
    """New moderator token whenever someone stops being host/co-host (removed, left); only the people who still
    moderate receive it. A live stream opened with the old token stops (review a0b4268)."""
    old = room.mod_token
    _retire_mod_tokens(room.code, old)
    new = secrets.token_urlsafe(18)
    st = _STREAM_TOKENS.get(room.code)
    if st:
        # John 30 Nov: the stream died whenever ANY host/co-host left. It now belongs to the person who started it
        # (proven by their private ticket): it goes on while that person is here and still a moderator, and stops
        # when they leave, are removed or lose co-host rights (review 36c87fb: decided on the starter alone).
        starter = st[2] if len(st) > 2 else ""
        if starter and starter in room.peers and room.is_moderator(starter):
            _STREAM_TOKENS[room.code] = (st[0], new, starter)
        else:
            _stream_close(room.code, b"moderator change")
    room.mod_token = new
    for pid, p in list(room.peers.items()):
        if room.is_moderator(pid):
            await send_json(p.ws, {"type": "mod_token", "modToken": room.mod_token})


def _mod_token_ok(room: Room | None, tok: str) -> bool:
    """The host token or the moderator token of this room."""
    if room is None or not tok:
        return False
    return secrets.compare_digest(_b(tok), _b(room.host_token)) or secrets.compare_digest(_b(tok), _b(room.mod_token))


def _host_or_moderator(request: web.Request) -> bool:
    """Recording upload: logged-in host, or a host/co-host of the room (headers X-Room-Code + X-Mod-Token), including
    a token retired in the last 15 minutes (the recorder uploads after its owner left or the meeting ended)."""
    if is_host_authenticated(request):
        return True
    code = clean_code(request.headers.get("X-Room-Code", ""))
    tok = request.headers.get("X-Mod-Token", "").strip()
    if not tok:
        return False
    if _mod_token_ok(ROOMS.get(code), tok):
        return True
    now = time.time()
    return any(u > now and secrets.compare_digest(_b(tok), _b(t)) for t, u in _RETIRED_MOD.get(code, []))


def _scrub_rtmp(s: Any) -> str:
    """ffmpeg prints the full rtmp://host/app/KEY in its errors: never send that to a browser."""
    return re.sub(r"rtmps?://\S+", "rtmp://…", str(s or ""))[:240]


def _presenter_authorized(request: web.Request, room: Room) -> bool:
    if is_host_authenticated(request):
        return True
    tok = request.headers.get("X-Presenter-Token", "").strip()
    return bool(tok) and secrets.compare_digest(_b(tok), _b(room.presenter_token))


MEDIA_MAX_PARTS = 10                    # files per upload request
UPLOAD_PER_SEC = 1.0 / 10.0             # upload requests per address and room: one every 10 s ...
UPLOAD_BURST = 12.0                     # ... after a burst of 12 (a helper photographing hymnal pages fits easily)
IMAGE_MAX_PIXELS = 24_000_000           # a 24-megapixel phone photo; anything larger is refused (memory)
_IMAGE_SEM = asyncio.Semaphore(2)       # at most 2 photos re-encoded at once (each needs ~2 copies of its pixels)


def _strip_image_metadata_sync(path: Path, ext: str) -> None:
    """Re-encode an uploaded photo from its pixels only: EXIF (GPS position, camera, time), XMP, ICC and PNG text
    chunks are dropped. The EXIF orientation is applied first so a phone photo stays upright."""
    from PIL import Image, ImageOps
    with Image.open(path) as src:
        if src.width * src.height > IMAGE_MAX_PIXELS:
            raise ValueError("image_too_large")
        im = ImageOps.exif_transpose(src)
        jpeg = ext in (".jpg", ".jpeg")
        if jpeg and im.mode not in ("RGB", "L"):
            im = im.convert("RGB")
        elif not jpeg and im.mode not in ("RGB", "RGBA", "L", "LA"):
            im = im.convert("RGBA")
        clean = Image.new(im.mode, im.size)
        clean.paste(im)  # pixels only, no info/exif carried over
        del im
    tmp = path.with_suffix(path.suffix + ".clean")
    try:
        if jpeg:
            clean.save(tmp, "JPEG", quality=90)
        elif ext == ".png":
            clean.save(tmp, "PNG")
        else:
            clean.save(tmp, "WEBP", quality=90)
        os.replace(tmp, path)
    finally:
        tmp.unlink(missing_ok=True)
MEDIA_MAX_ROOM_BYTES = 200 * 1024 * 1024  # all uploads of one room together
PDF_MAX_PIXELS = 2000                    # longest side of a rendered PDF page


def _magic_ok(ext: str, head: bytes) -> bool:
    """The file must BE what its name says (an SVG or HTML renamed .pdf/.png is refused)."""
    if ext == ".png":
        return head.startswith(b"\x89PNG\r\n\x1a\n")
    if ext in (".jpg", ".jpeg"):
        return head.startswith(b"\xff\xd8\xff")
    if ext == ".webp":
        return head[:4] == b"RIFF" and head[8:12] == b"WEBP"
    if ext == ".pdf":
        return head.lstrip(b"\x00\t\r\n \xef\xbb\xbf").startswith(b"%PDF-")
    if ext == ".mp3":
        return head.startswith(b"ID3") or (len(head) > 1 and head[0] == 0xFF and (head[1] & 0xE0) == 0xE0)
    if ext == ".wav":
        return head[:4] == b"RIFF" and head[8:12] == b"WAVE"
    if ext == ".ogg":
        return head.startswith(b"OggS")
    if ext in (".xml", ".musicxml"):
        return head.lstrip(b"\xef\xbb\xbf\t\r\n ").startswith(b"<")
    return False


def _room_media_url_ok(room: "Room", url: str) -> bool:
    """Only a file that exists in THIS room's media folder: /api/rooms/<code>/media/<safe-name> (no ../ tricks)."""
    prefix = f"/api/rooms/{room.code}/media/"
    if not url.startswith(prefix):
        return False
    name = url[len(prefix):]
    if not re.fullmatch(r"[A-Za-z0-9._\-]{1,96}", name) or ".." in name:
        return False
    base = (ROOM_MEDIA_DIR / room.code).resolve()
    target = (base / name).resolve()
    return target.parent == base and target.is_file()


def _room_media_bytes(code: str) -> int:
    d = ROOM_MEDIA_DIR / code
    return sum(f.stat().st_size for f in d.glob("*") if f.is_file()) if d.exists() else 0


def _render_pdf_slides_sync(pdf_path: Path, out_dir: Path, stem: str, room_code: str, max_pages: int = 40) -> list[dict[str, Any]]:
    import pymupdf
    slides: list[dict[str, Any]] = []
    doc = pymupdf.open(pdf_path, filetype="pdf")
    try:
        if not doc.is_pdf:
            raise ValueError("not a PDF")
        for i in range(min(doc.page_count, max_pages)):
            fname = f"{stem}_p{i + 1:02d}.png"
            out_file = out_dir / fname
            # 150 dpi, but never more than PDF_MAX_PIXELS on the longest side (a huge page cannot eat gigabytes)
            r = doc[i].rect
            longest_pt = max(r.width, r.height, 1.0)
            zoom = min(150 / 72, PDF_MAX_PIXELS / longest_pt)
            pix = doc[i].get_pixmap(matrix=pymupdf.Matrix(zoom, zoom))
            pix.save(str(out_file))
            slides.append({
                "id": secrets.token_hex(4),
                "kind": "image",
                "title": f"{pdf_path.stem} — p.{i + 1}",
                "url": f"/api/rooms/{room_code}/media/{fname}",
            })
    finally:
        doc.close()
    return slides


async def handle_upload_room_slide(request: web.Request) -> web.Response:
    code = clean_code(request.match_info.get("code", ""))
    room = ROOMS.get(code)
    if not room:
        raise web.HTTPNotFound()
    if not _presenter_authorized(request, room):
        raise web.HTTPUnauthorized(text=json.dumps({"error": "presenter_auth_required"}), content_type="application/json")
    if not _shared_bucket(("upload", _client_ip(request), code), UPLOAD_PER_SEC, UPLOAD_BURST).take():
        return web.json_response({"error": "upload_rate_limited", "retryAfter": int(1 / UPLOAD_PER_SEC)}, status=429)
    if len(room.slides) >= 60:
        return web.json_response({"error": "deck_limit_reached"}, status=400)

    reader = await request.multipart()
    room_dir = ROOM_MEDIA_DIR / code
    room_dir.mkdir(parents=True, exist_ok=True)
    added: list[dict[str, Any]] = []
    extracted_notes = ""
    MAX_FILE = 15 * 1024 * 1024
    parts_seen = 0
    room_bytes = _room_media_bytes(code)

    while True:
        part = await reader.next()
        if part is None:
            break
        if part.name != "file":
            continue
        parts_seen += 1
        if parts_seen > MEDIA_MAX_PARTS:
            return web.json_response({"error": "too_many_files", "max": MEDIA_MAX_PARTS, "added": added}, status=400)
        raw_name = Path(part.filename or "slide").name
        ext = Path(raw_name).suffix.lower()
        if ext not in (".png", ".jpg", ".jpeg", ".webp", ".pdf", ".mp3", ".wav", ".ogg", ".xml", ".musicxml"):
            return web.json_response({"error": "unsupported_file_type", "allowed": [".png", ".jpg", ".webp", ".pdf", ".mp3", ".wav", ".ogg", ".xml", ".musicxml"]}, status=400)
        stem = "sl_" + secrets.token_hex(16)
        tmp_path = room_dir / f"{stem}{ext}"
        total = 0
        head = b""
        with tmp_path.open("wb") as fh:
            while True:
                chunk = await part.read_chunk(1024 * 128)
                if not chunk:
                    break
                if len(head) < 16:
                    head = (head + chunk)[:16]
                total += len(chunk)
                if total > MAX_FILE or room_bytes + total > MEDIA_MAX_ROOM_BYTES:
                    fh.close()
                    tmp_path.unlink(missing_ok=True)
                    return web.json_response({"error": "file_too_large" if total > MAX_FILE else "room_media_full"}, status=413)
                fh.write(chunk)
        if total == 0:
            tmp_path.unlink(missing_ok=True)
            continue
        if not _magic_ok(ext, head):
            tmp_path.unlink(missing_ok=True)
            return web.json_response({"error": "file_content_does_not_match_type", "file": raw_name[:80]}, status=400)
        if ext in (".png", ".jpg", ".jpeg", ".webp"):
            try:
                async with _IMAGE_SEM:
                    await asyncio.to_thread(_strip_image_metadata_sync, tmp_path, ext)
                total = tmp_path.stat().st_size
            except Exception:
                tmp_path.unlink(missing_ok=True)
                return web.json_response({"error": "image_unreadable", "file": raw_name[:80]}, status=400)
        room_bytes += total
        if ext in (".png", ".jpg", ".jpeg", ".webp"):
            added.append({
                "id": secrets.token_hex(4),
                "kind": "image",
                "title": raw_name[:80],
                "url": f"/api/rooms/{code}/media/{tmp_path.name}",
            })
        elif ext in (".mp3", ".wav", ".ogg"):
            added.append({
                "id": secrets.token_hex(4),
                "kind": "audio",
                "title": raw_name[:80],
                "url": f"/api/rooms/{code}/media/{tmp_path.name}",
            })
        elif ext == ".pdf":
            try:
                budget = 60 - len(room.slides) - len(added)
                if budget <= 0:
                    tmp_path.unlink(missing_ok=True)
                    return web.json_response({"error": "deck_limit_reached", "added": added}, status=400)
                pdf_slides = await asyncio.to_thread(_render_pdf_slides_sync, tmp_path, room_dir, stem, code, budget)
                room_bytes = _room_media_bytes(code)
                if room_bytes > MEDIA_MAX_ROOM_BYTES:
                    for s_ in pdf_slides:
                        (room_dir / s_["url"].rsplit("/", 1)[-1]).unlink(missing_ok=True)
                    tmp_path.unlink(missing_ok=True)
                    return web.json_response({"error": "room_media_full", "added": added}, status=413)
                added.extend(pdf_slides)
            except Exception:
                return web.json_response({"error": "pdf_render_failed"}, status=400)
            finally:
                tmp_path.unlink(missing_ok=True)
        elif ext in (".xml", ".musicxml"):
            extracted_notes = tmp_path.read_text(encoding="utf-8", errors="ignore")[:200_000]
            tmp_path.unlink(missing_ok=True)

    room.slides.extend(added)
    room.slides = room.slides[-60:]
    for pid, p in list(room.peers.items()):
        if room.can_present(pid):
            await send_json(p.ws, {"type": "deck_updated", "slides": room.slides})
    return web.json_response({"added": added, "slides": room.slides, "musicXml": extracted_notes})


async def handle_get_room_media(request: web.Request) -> web.StreamResponse:
    code = clean_code(request.match_info.get("code", ""))
    fname = request.match_info.get("filename", "")
    if code not in ROOMS or not re.fullmatch(r"[A-Za-z0-9._\-]{1,96}", fname):
        raise web.HTTPNotFound()
    base = (ROOM_MEDIA_DIR / code).resolve()
    target = (base / fname).resolve()
    if target.parent != base or not target.is_file():
        raise web.HTTPNotFound()
    return web.FileResponse(target)


async def handle_create_room(request: web.Request) -> web.Response:
    require_host(request)
    cleanup_empty_rooms()
    try:
        data = await request.json()
    except Exception:
        data = {}
    brand = brand_or_site(data.get("brand"), request)
    default_title = {"bh": "Reunión Bautistas Históricos", "ab": "Alertness Books Meeting"}.get(brand, "Avance de Asesoría")
    title = str(data.get("title") or "").strip()[:80] or default_title
    # Empty box = the site's main room, so every host and guest lands in the SAME room (29 Nov test: two hosts got
    # two random rooms and nobody else could find either).
    code = room_code_for(brand, data.get("code")) or main_room(brand)
    brand = _main_room_brand(code) or brand  # reunion-bh is always BH (its entry password BH2027 always applies)
    if code in ROOMS and (ROOMS[code].peers or ROOMS[code].waiting):  # never orphan guests sitting in the waiting room
        return web.json_response({"room": ROOMS[code].summary(), "hostToken": ROOMS[code].host_token, "existing": True})
    room = Room(
        code=code,
        title=title,
        brand=brand,
        # the site's main room never has a passcode: the entry password (BH2027) is the only key (29 Nov 22:5x: a
        # browser auto-filled the passcode box and nobody could enter)
        passcode="" if code in FIXED_ROOMS else str(data.get("passcode") or "").strip()[:32],
        waiting_room=bool(data.get("waitingRoom", True)),
    )
    old = ROOMS.get(code)
    if old and old.readmit_until and time.time() < old.readmit_until:
        # the host re-opens a room everyone just dropped out of (tunnel blip): the same meeting continues, so its
        # re-entry passes and lock carry over (re-check of 1f04b50, N1)
        room.readmit = old.readmit
        room.readmit_until = old.readmit_until
        room.locked = old.locked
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
        copy_s["nextOcc"] = next_occurrence(s)
        if not authed:
            copy_s["passcode"] = ""
        items.append(copy_s)
    # Sunday first, then the week in order; same day by time; one-date meetings last (John 29 Nov)
    def _key(s):
        if s.get("recurrence") == "once":
            return (100, str(s.get("date") or ""), str(s.get("time") or ""))
        days = [int(d) for d in (s.get("days") or []) if str(d).isdigit() and 0 <= int(d) <= 6]
        return (-1 if s.get("recurrence") == "daily" else (min(days) if days else 50), "", str(s.get("time") or ""))
    items.sort(key=_key)
    return web.json_response({"schedules": items})


async def handle_save_schedule(request: web.Request) -> web.Response:
    require_host(request)
    data = await request.json()
    brand = brand_or_site(data.get("brand"), request)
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
        "time": (lambda t: t if re.fullmatch(r"([01]?\d|2[0-3]):[0-5]\d", t) else "11:00")(str(data.get("time") or "11:00").strip()[:5]),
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
    try:
        rs = _rsvp_load()
        if any(k.startswith(sid + "|") for k in rs):
            for k in [k for k in rs if k.startswith(sid + "|")]:
                rs.pop(k, None)
            _rsvp_save()
    except Exception:
        pass  # the schedule is gone either way; old answers expire after RSVP_KEEP_DAYS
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


async def handle_room_live_view(request: web.Request) -> web.Response:
    room = ROOMS.get(clean_code(request.match_info.get("code", "")))
    if not _mod_token_ok(room, request.headers.get("X-Mod-Token", "").strip()):
        raise web.HTTPForbidden(text=json.dumps({"error": "moderator_only"}), content_type="application/json")
    view = MP.public_integrations_view()
    keep = ("id", "kind", "name_es", "name_en", "url", "default_brands", "key_set")
    return web.json_response({
        "presets": [{k: p.get(k) for k in keep if k in p} for p in view.get("presets", [])],
        "custom_destinations": [{k: c.get(k) for k in ("id", "platform", "name", "url", "stream_key_set")}
                                for c in view.get("custom_destinations", [])],
    })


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


async def _process_recording_bg(rec_id: str, webm_path: Path, publish_ivoox: bool = False) -> None:
    async with _REC_CONV_SEM:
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
    rec["ivooxPublished"] = bool(conv.get("mp3") and (publish_ivoox or cfg.get("ivoox_auto_feed", False)))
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


REC_TOKEN_MAX_BYTES = 3 * 1024 ** 3   # a two-hour service in WebM is ~2.2 GB
_REC_CONV_SEM = asyncio.Semaphore(1)  # one MP4/MP3 conversion at a time (the box runs near its memory limit)


async def handle_upload_recording(request: web.Request) -> web.Response:
    by_token = not is_host_authenticated(request)
    if by_token and not _host_or_moderator(request):
        require_host(request)
    reader = await request.multipart()
    title, room_code, brand, desc = "Recording", "", "alertness", ""
    publish_ivoox = False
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
        elif part.name == "publishIvoox":
            publish_ivoox = (await part.text()).strip().lower() in ("1", "true", "yes")
        elif part.name == "file":
            with webm_path.open("wb") as fh:
                while True:
                    chunk = await part.read_chunk(1024 * 256)
                    if not chunk:
                        break
                    fh.write(chunk)
                    size += len(chunk)
                    if by_token and size > REC_TOKEN_MAX_BYTES:
                        fh.close()
                        webm_path.unlink(missing_ok=True)
                        return web.json_response({"error": "recording too large"}, status=413)
    if size == 0:
        return web.json_response({"error": "empty recording"}, status=400)
    if by_token:
        room_code = clean_code(request.headers.get("X-Room-Code", "")) or room_code  # the room the token belongs to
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
    asyncio.create_task(_process_recording_bg(rec_id, webm_path, publish_ivoox=publish_ivoox))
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
    brand = brand_or_site(request.query.get("brand"), request)
    room = clean_code(request.query.get("room", ""))
    origin = request_origin(request)
    url = f"{origin}/?brand={brand}" + (f"&room={room}" if room else "")
    app_name = {"bh": "Reuniones Bautistas Historicos", "ab": "Alertness Books Meetings"}.get(brand, "Alertness Meetings")
    slug = {"bh": "Reuniones-BH", "ab": "Alertness-Books-Meetings"}.get(brand, "Alertness-Meetings")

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

def _safe_rtmp_url(u: str) -> bool:
    """Only rtmp(s) network targets: no local files, pipes, other protocols or ffmpeg options."""
    u = u.strip()
    return bool(re.fullmatch(r"rtmps?://[A-Za-z0-9.\-]+(:\d{1,5})?(/[A-Za-z0-9._~\-/?=&%+]*)?", u)) and ".." not in u


def _public_rtmp_host(u: str) -> bool:
    """Refuse loopback, private, link-local and reserved targets (no reaching this PC's or the LAN's services)."""
    from urllib.parse import urlsplit
    host = (urlsplit(u.strip()).hostname or "").lower()
    if not host or host == "localhost" or host.endswith(".local"):
        return False
    try:
        infos = socket.getaddrinfo(host, None)
    except OSError:
        return False
    for info in infos:
        ip_s = info[4][0].split("%")[0]
        try:
            a = ipaddress.ip_address(ip_s)
        except ValueError:
            return False
        if not a.is_global or a.is_multicast:
            return False
    return True


def _safe_stream_key(k: str) -> bool:
    return bool(re.fullmatch(r"[A-Za-z0-9._~\-?=&%+]{1,256}", k))


_STREAMING_ROOMS: set[str] = set()


async def handle_ws_stream(request: web.Request) -> web.WebSocketResponse:
    if not _origin_ok(request):
        raise web.HTTPForbidden(text="cross-site WebSocket refused")
    ip = _client_ip(request)
    if _WS_OPEN[ip] >= MAX_WS_PER_IP:
        raise web.HTTPTooManyRequests(text="too many open connections from this address")
    ws = web.WebSocketResponse(heartbeat=20.0, max_msg_size=8 * 1024 * 1024)
    await ws.prepare(request)
    _WS_OPEN[ip] += 1
    bridge: MP.LiveRtmpBridge | None = None
    stream_t0 = 0.0
    stop_reason = "not started"
    room: Room | None = None
    registered = False  # cleanup only for the stream THIS socket started (a failed attempt must not reset another)
    try:
        try:
            first = await asyncio.wait_for(ws.receive(), timeout=10.0)
        except asyncio.TimeoutError:
            return ws
        if first.type != WSMsgType.TEXT or len(first.data) > 4096:
            return ws
        cfg_msg = json.loads(first.data)
        if not isinstance(cfg_msg, dict):
            return ws
        code = clean_code(str(cfg_msg.get("room") or ""))
        htok = str(cfg_msg.get("hostToken") or "")
        room = ROOMS.get(code)
        if not _mod_token_ok(room, htok):
            await send_json(ws, {"type": "stream_error", "message": "Only the meeting host or a co-host can live stream."})
            return ws
        if room.code in _STREAMING_ROOMS:
            await send_json(ws, {"type": "stream_error", "message": "This meeting is already streaming."})
            return ws
        stream_tok = htok

        saved = MP.load_integrations()  # host token or co-host token checked above (John 30 Nov: co-hosts go live too)
        targets: list[tuple[str, str]] = []
        active_names: list[str] = []
        selected_ids = cfg_msg.get("destinations")
        override_keys = cfg_msg.get("overrideKeys") if isinstance(cfg_msg.get("overrideKeys"), dict) else {}
        if isinstance(selected_ids, list) and selected_ids:
            presets_by_id = {p["id"]: p for p in MP.PRESET_DESTINATIONS}
            customs_by_id = {c["id"]: c for c in saved.get("custom_destinations", [])}
            for did in selected_ids[:10]:
                did_s = str(did or "").strip()
                if did_s in presets_by_id:
                    p = presets_by_id[did_s]
                    if p["kind"] not in ("youtube", "facebook"):
                        continue
                    kf = p.get("key_field", "")
                    fkf = p.get("fallback_key_field", "")
                    key = str(override_keys.get(did_s) or (saved.get(kf) if kf else "") or (saved.get(fkf) if fkf else "") or "").strip()
                    base_rtmp = str(p.get("rtmp_url") or "").rstrip("/")
                    if key and base_rtmp:
                        if not _safe_stream_key(key):
                            await send_json(ws, {"type": "stream_error", "message": "Invalid stream key format."})
                            return ws
                        lbl = p["name_es"] if room.brand == "bh" else p["name_en"]
                        targets.append((lbl, f"{base_rtmp}/{key}"))
                        active_names.append(lbl)
                elif did_s in customs_by_id:
                    c = customs_by_id[did_s]
                    plat = str(c.get("platform") or "").lower()
                    if plat not in MP.LIVE_PLATFORMS or plat == "ivoox":
                        continue
                    default_base = {
                        "youtube": "rtmp://a.rtmp.youtube.com/live2",
                        "facebook": "rtmps://live-api-s.facebook.com:443/rtmp/",
                        "twitch": "rtmp://live.twitch.tv/app",
                    }.get(plat, "")  # the others: Server URL from the platform's own live dashboard
                    base_rtmp = str(c.get("rtmp_url") or default_base).rstrip("/")
                    key = str(override_keys.get(did_s) or c.get("stream_key") or "").strip()
                    if not base_rtmp or not (key or plat == "rtmp"):
                        await send_json(ws, {"type": "stream_error", "message":
                                             f"'{str(c.get('name') or did_s)[:40]}': add the Server URL and Stream Key from that platform's Go Live page."})
                        return ws
                    if base_rtmp and (key or plat == "rtmp"):
                        if key and not _safe_stream_key(key):
                            await send_json(ws, {"type": "stream_error", "message": "Invalid custom stream key."})
                            return ws
                        lbl = str(c.get("name") or did_s)
                        targets.append((lbl, f"{base_rtmp}/{key}" if key else base_rtmp))
                        active_names.append(lbl)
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
            saved_cu = str(saved.get("custom_rtmp_url") or "").rstrip("/")
            cu = str(cfg_msg.get("customUrl") or saved_cu).rstrip("/")
            # a SAVED key goes only to the SAVED address (cold review a0b4268, HIGH: a co-host could aim it elsewhere)
            ck = str(cfg_msg.get("customKey") or (saved.get("custom_rtmp_key") if cu == saved_cu else "") or "").strip()
            if cu:
                if not _safe_rtmp_url(cu) or (ck and not _safe_stream_key(ck)):
                    await send_json(ws, {"type": "stream_error", "message": "Custom target must be an rtmp:// or rtmps:// address."})
                    return ws
                targets.append(("RTMP", f"{cu}/{ck}" if ck else cu))
                active_names.append("Custom RTMP")
        for _name, _url in targets:  # saved/typed YouTube, Facebook & custom values pass the same check
            if not _safe_rtmp_url(_url) or not await asyncio.to_thread(_public_rtmp_host, _url):
                await send_json(ws, {"type": "stream_error", "message": "Invalid stream address or key."})
                return ws
        if not targets:
            await send_json(ws, {"type": "stream_error", "message": "Add at least one Stream Key (YouTube Live or Facebook Live) in Settings -> Streaming."})
            return ws

        # Who starts the stream is proven by that person's private ticket (review 36c87fb: a claimed peer id was trusted)
        tk = str(cfg_msg.get("capTicket") or "")[:64]
        starter = next((pid for pid, p in room.peers.items() if tk and secrets.compare_digest(_b(p.cap_ticket), _b(tk))), "")
        # the address checks above can take a while: the room, the token and the person's rights are checked again
        if (ROOMS.get(room.code) is not room or not _mod_token_ok(room, htok) or room.code in _STREAMING_ROOMS
                or (tk and not (starter and room.is_moderator(starter)))):
            await send_json(ws, {"type": "stream_error", "message": "Only the meeting host or a co-host can live stream."})
            return ws
        _STREAMING_ROOMS.add(room.code)
        _STREAM_TOKENS[room.code] = (ws, stream_tok, starter)
        registered = True
        bridge = MP.LiveRtmpBridge(targets)
        await bridge.start()
        stream_t0 = time.time()
        print(f"[meetings] live stream START room={room.code} to {', '.join(active_names)}", flush=True)
        room.live_targets = active_names
        await broadcast(room, {"type": "room_updated", "room": room.summary()})
        await broadcast(room, {"type": "broadcast_notice", "action": "started", "destinations": active_names})
        await send_json(ws, {"type": "stream_started", "targets": active_names})

        stop_reason = "the browser closed the stream connection"
        async for msg in ws:
            if msg.type == WSMsgType.BINARY:
                ok = await bridge.write(msg.data)
                if not ok:
                    stop_reason = "ffmpeg stopped: " + _scrub_rtmp(bridge.last_err or "no error text")
                    await send_json(ws, {"type": "stream_error", "message": _scrub_rtmp(bridge.last_err or "ffmpeg stopped")})
                    break
            elif msg.type == WSMsgType.TEXT:
                try:
                    j = json.loads(msg.data)
                    if j.get("type") == "stop":
                        stop_reason = "the host pressed stop"
                        break
                except Exception:
                    pass
            elif msg.type == WSMsgType.ERROR:
                stop_reason = f"stream connection error ({type(ws.exception()).__name__})"
    except Exception as exc:
        stop_reason = "server error: " + _scrub_rtmp(exc)
        await send_json(ws, {"type": "stream_error", "message": _scrub_rtmp(exc)})
    finally:
        _WS_OPEN[ip] -= 1
        if _WS_OPEN[ip] <= 0:
            _WS_OPEN.pop(ip, None)
        proc = bridge.proc if bridge else None
        if bridge:
            await bridge.stop()
        if bridge and stream_t0:
            try:  # after the cleanup: a logging problem can never leave ffmpeg running or the room 'already streaming'
                why = _STREAM_WHY.pop(room.code, "") if room else ""
                if why:
                    stop_reason = "the server ended it: " + why
                print(f"[meetings] live stream STOP room={room.code if room else '?'} after {int(time.time() - stream_t0)} s, "
                      f"{bridge.bytes_in // 1024} KB in, ffmpeg rc={proc.returncode if proc else None}, ws close={ws.close_code}, "
                      f"reason: {stop_reason}; last ffmpeg line: {_scrub_rtmp(bridge.last_err)[:200] or '-'}", flush=True)
            except Exception:
                pass
        if room and registered:
            prev_live = list(room.live_targets)
            _STREAMING_ROOMS.discard(room.code)
            _STREAM_TOKENS.pop(room.code, None)
            room.live_targets = []
            await broadcast(room, {"type": "room_updated", "room": room.summary()})
            if prev_live:
                await broadcast(room, {"type": "broadcast_notice", "action": "stopped", "destinations": prev_live})
    return ws


# --- WebSocket: WebRTC Room Signaling ---------------------------------------

async def handle_ws(request: web.Request) -> web.WebSocketResponse:
    if not _origin_ok(request):
        raise web.HTTPForbidden(text="cross-site WebSocket refused")
    ip = _client_ip(request)
    if _WS_OPEN[ip] >= MAX_WS_PER_IP:
        raise web.HTTPTooManyRequests(text="too many open connections from this address")
    ws_authed_host_at_connect = is_host_authenticated(request)
    ws_generation = HOST_GENERATION

    def ws_host_now() -> bool:
        return ws_authed_host_at_connect and ws_generation == HOST_GENERATION

    # 1 MB: a phone voice note (~600 KB as text) must fit; a bigger message would CLOSE the socket (drop the person)
    ws = web.WebSocketResponse(heartbeat=25.0, max_msg_size=1024 * 1024)
    await ws.prepare(request)
    _WS_OPEN[ip] += 1
    if ws_authed_host_at_connect:
        _HOST_SOCKETS.add(ws)
    peer_id = secrets.token_hex(6)
    current_room: Room | None = None
    my_peer: Peer | None = None  # whatever happens to the room, this socket's TURN credential is revoked at the end
    bucket = _Bucket(WS_RATE_PER_SEC, WS_RATE_BURST)
    chat_bucket = _Bucket(CHAT_RATE_PER_SEC, CHAT_RATE_BURST)  # replaced by the shared (address, room) bucket at join
    media_bucket = _Bucket(MEDIA_NOTE_PER_SEC, MEDIA_NOTE_BURST)
    dropped = 0

    try:
        async for msg in ws:
            if msg.type != WSMsgType.TEXT:
                continue
            size = len(msg.data)
            admitted = current_room is not None and peer_id in current_room.peers
            if (size > WS_PRE_JOIN_MAX and not admitted) or (size > WS_BIG_MAX and not _CHAT_PREFIX.match(msg.data, 0, 40)):
                await ws.close(code=1009, message=b"message too big")
                break
            if not bucket.take(1.0 + size / WS_BYTES_PER_TOKEN):
                if size > WS_BIG_MAX:  # a voice/video note over the allowance: tell the sender instead of silence
                    await send_json(ws, {"type": "chat_blocked", "reason": "media_rate_limited"})
                dropped += 1
                if dropped > 2000:  # sustained flooding: drop the connection
                    await ws.close(code=1008, message=b"rate limit")
                    break
                continue
            try:
                data = json.loads(msg.data)
            except Exception:
                continue
            if not isinstance(data, dict):
                continue
            mtype = data.get("type")
            if size > WS_BIG_MAX and mtype != "chat":
                # the chat prefix passed, but the parsed type differs (e.g. a repeated "type" key): not a note
                await ws.close(code=1009, message=b"message too big")
                break
            if mtype in ("chat", "reaction") and not chat_bucket.take():
                await send_json(ws, {"type": "chat_blocked", "reason": "rate_limited"})
                continue

            if mtype == "join" and current_room is not None:
                continue  # one room per socket

            if mtype == "join":
                code = room_code_for(brand_or_site(data.get("brand"), request), data.get("room")) \
                    or room_for_empty_box(brand_or_site(data.get("brand"), request))
                brand = brand_or_site(data.get("brand"), request)
                name = str(data.get("name") or "").strip()[:50] or ("Invitado" if brand == "bh" else "Guest")
                passcode = str(data.get("passcode") or "").strip()
                host_token = str(data.get("hostToken") or "").strip()
                title = str(data.get("title") or "").strip()[:80]

                room = ROOMS.get(code)
                is_new = room is None
                if room is None:
                    if not ws_host_now():
                        await send_json(ws, {"type": "error", "code": "room_not_found"})
                        continue
                    brand = _main_room_brand(code) or brand
                    room = Room(
                        code=code,
                        title=title or {"bh": "Reunión Bautistas Históricos", "ab": "Alertness Books Meeting"}.get(brand, "Avance de Asesoría"),
                        brand=brand,
                        passcode="" if code in FIXED_ROOMS else passcode[:32],
                        waiting_room=bool(data.get("waitingRoom", True)),
                    )
                    ROOMS[code] = room

                token_ok = bool(host_token) and secrets.compare_digest(_b(host_token), _b(room.host_token))
                # A host TOKEN alone (no host login) only works while the room has no online host; with a host present
                # its holder goes through the entry password, passcode and waiting room like any guest.
                is_host = ws_host_now() or (token_ok and room.host_id not in room.peers)
                if not is_host:
                    if room.locked and not readmit_ok(room, data.get("rejoinToken")):  # a dropped participant may return
                        await send_json(ws, {"type": "error", "code": "room_locked"})
                        continue
                    # Guest entry password of the ROOM's brand (BH rooms: the BH one; AAI/AB rooms: theirs). From .env only.
                    gpw = GUEST_PASSWORDS.get(room.brand, "")
                    if gpw:
                        # John 29 Nov: "We want people to come to church. We just do not want to be spammed."
                        # Gentle: 10 wrong tries from one address within 60 s -> wait until the oldest is 60 s old
                        # (a short cool-down, never a ban). Spam control is the host's (waiting room, remove, caps).
                        gkey = f"guestpw:{ip}:{room.brand}"
                        now = time.time()
                        _LOGIN_FAILS[gkey] = [t for t in _LOGIN_FAILS[gkey] if now - t < GUEST_PW_WINDOW_SEC]
                        if len(_LOGIN_FAILS[gkey]) >= GUEST_PW_MAX_TRIES:
                            wait = int(GUEST_PW_WINDOW_SEC - (now - _LOGIN_FAILS[gkey][0])) + 1
                            await send_json(ws, {"type": "error", "code": "site_password_wait", "retryAfter": max(1, wait)})
                            continue
                        given = _norm_pw(data.get("sitePassword") or "")
                        if not given:
                            await send_json(ws, {"type": "error", "code": "site_password_required", "brand": room.brand})
                            continue
                        if not secrets.compare_digest(_b(given), _b(_norm_pw(gpw))):  # phones capitalise; ২০২৭ = 2027
                            _LOGIN_FAILS[gkey].append(now)
                            await send_json(ws, {"type": "error", "code": "bad_site_password", "brand": room.brand})
                            continue
                        _LOGIN_FAILS.pop(gkey, None)
                    if room.passcode:
                        fkey = f"passcode:{ip}:{code}"
                        now = time.time()
                        _LOGIN_FAILS[fkey] = [t for t in _LOGIN_FAILS[fkey] if now - t < 300.0]
                        if len(_LOGIN_FAILS[fkey]) >= 20:  # per address+room; shared NAT gets headroom
                            await send_json(ws, {"type": "error", "code": "too_many_attempts"})
                            continue
                        want = _norm_pw(room.passcode) or room.passcode  # an invisible-only passcode compares raw (review L1)
                        if not secrets.compare_digest(_b(_norm_pw(passcode) if _norm_pw(room.passcode) else passcode), _b(want)):
                            _LOGIN_FAILS[fkey].append(now)
                            await send_json(ws, {"type": "error", "code": "bad_passcode"})
                            continue
                        _LOGIN_FAILS.pop(fkey, None)
                    if len(room.peers) >= MAX_PEERS_PER_ROOM or len(room.waiting) >= MAX_WAITING_PER_ROOM:
                        await send_json(ws, {"type": "error", "code": "room_full"})
                        continue

                peer = Peer(
                    peer_id=peer_id,
                    name=name,
                    ws=ws,
                    muted=bool(data.get("muted", False)),
                    video_off=bool(data.get("videoOff", False)),
                    vbg=str(data.get("vbg") or "none")[:32],
                    wants_present=bool(data.get("wantsPresent")),
                    addr=ip,
                )
                turn_release(my_peer)
                my_peer = peer
                current_room = room
                # Text chat and reactions stay per socket (a whole congregation can share one church Wi-Fi address);
                # only the heavy voice/video notes share one allowance per address and room, sized for a few people.
                media_bucket = _shared_bucket(("media", ip, room.code), MEDIA_NOTE_PER_SEC * 4, MEDIA_NOTE_BURST * 4)
                # Waiting room holds guests even when no host is online yet (they are admitted when one arrives).
                if readmit_ok(room, data.get("rejoinToken")):
                    peer.rejoin_token = str(data.get("rejoinToken"))[:40]  # back in this meeting: no waiting room again
                if not is_host and room.waiting_room and not peer.rejoin_token:
                    room.waiting[peer_id] = peer
                    await send_json(ws, {"type": "waiting", "peerId": peer_id, "room": room.summary()})
                    await notify_host_waiting(room)
                else:
                    if ws_host_now():
                        room.host_capable.add(peer_id)  # logged-in host: may take the seat back if the host leaves
                    if ws_host_now() and room.host_id in room.peers and room.host_id != peer_id:
                        # A second host (the other pastor) joins the SAME room as co-host; nobody's seat is taken.
                        room.cohost_ids.add(peer_id)
                        await admit_peer_to_room(room, peer, make_host=False)
                    else:
                        await admit_peer_to_room(room, peer, make_host=is_host)

            elif current_room is None:
                continue

            elif peer_id not in current_room.peers and mtype != "leave":
                continue  # waiting-room peers may only leave; everything else needs admission

            elif mtype in ("offer", "answer", "ice"):
                if peer_id not in current_room.peers:
                    continue
                sdp, cand = data.get("sdp"), data.get("candidate")
                if (sdp is not None and not (isinstance(sdp, (str, dict)) and len(json.dumps(sdp)) <= WS_BIG_MAX)) or (
                        cand is not None and not (isinstance(cand, (str, dict)) and len(json.dumps(cand)) <= 4096)):
                    continue  # signalling is small; anything else is not relayed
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
                for attr, key in (("muted", "muted"), ("video_off", "videoOff"), ("hand_raised", "handRaised"), ("speaking", "speaking")):
                    if key in data:
                        setattr(peer, attr, bool(data[key]))
                if "sharing" in data:
                    want_share = bool(data["sharing"])
                    if want_share:
                        # Taking the stage goes only through "screen_share" (which checks who may displace whom);
                        # here a peer can only confirm a share it already holds.
                        if current_room.screen_sharer_id == peer_id:
                            peer.sharing = True
                    else:
                        peer.sharing = False
                        peer.screen_stream_id = ""
                        if current_room.screen_sharer_id == peer_id:
                            current_room.screen_sharer_id = None
                if "vbg" in data:
                    peer.vbg = str(data["vbg"])[:32]
                if "name" in data:
                    nm = str(data["name"]).strip()[:50]
                    if nm:
                        peer.name = nm
                await broadcast(current_room, {"type": "peer_state", "peer": peer.public_info(current_room)})

            elif mtype == "screen_share":
                peer = current_room.peers.get(peer_id)
                if not peer:
                    continue
                active = bool(data.get("active"))
                if active:
                    if not (current_room.allow_participant_share or current_room.is_moderator(peer_id)):
                        await send_json(ws, {"type": "share_blocked", "reason": "hosts_only"})
                        continue
                    # Stop any previous sharer cleanly so only one screen is active.
                    # A participant may never take the stage from a host/co-host (anti Zoom-bombing).
                    if current_room.screen_sharer_id and current_room.screen_sharer_id != peer_id:
                        prev = current_room.peers.get(current_room.screen_sharer_id)
                        if prev and current_room.is_moderator(prev.peer_id) and not current_room.is_moderator(peer_id):
                            await send_json(ws, {"type": "share_blocked", "reason": "host_sharing"})
                            continue
                    if current_room.wb_open and not current_room.is_moderator(peer_id):
                        await send_json(ws, {"type": "share_blocked", "reason": "whiteboard_open"})
                        continue
                    if current_room.screen_sharer_id and current_room.screen_sharer_id != peer_id:
                        prev = current_room.peers.get(current_room.screen_sharer_id)
                        if prev:
                            prev.sharing = False
                            prev.screen_stream_id = ""
                            await send_json(prev.ws, {"type": "force_stop_share", "by": peer.name})
                            await broadcast(current_room, {"type": "peer_state", "peer": prev.public_info(current_room)})
                    peer.sharing = True
                    peer.screen_stream_id = str(data.get("streamId") or "")[:96]
                    current_room.screen_sharer_id = peer_id
                    if current_room.wb_open:
                        current_room.wb_open = False
                        await broadcast(current_room, {"type": "wb_state", "whiteboard": current_room.wb_state()})
                else:
                    peer.sharing = False
                    peer.screen_stream_id = ""
                    if current_room.screen_sharer_id == peer_id:
                        current_room.screen_sharer_id = None
                await broadcast(current_room, {
                    "type": "screen_share",
                    "peerId": peer_id,
                    "active": peer.sharing,
                    "streamId": peer.screen_stream_id,
                    "room": current_room.summary(),
                })
                await broadcast(current_room, {"type": "peer_state", "peer": peer.public_info(current_room)})

            elif mtype == "caption_prefs":
                peer = current_room.peers.get(peer_id)
                if peer:
                    before = captions_state(current_room)
                    if "read" in data:
                        peer.cap_read = _cap_lang(data.get("read"))
                    if "speak" in data:
                        peer.cap_speak = _cap_lang(data.get("speak"))
                    if "also" in data:
                        al = data.get("also") if isinstance(data.get("also"), list) else []
                        peer.cap_also = tuple(dict.fromkeys(x for x in (_cap_lang(v) for v in al[:12]) if x and x != peer.cap_speak))[:6]
                    if data.get("remember") is True:  # the person chose: remember it for this site + name
                        cap_prefs_put(current_room.brand, peer.name, peer.cap_read, peer.cap_speak, list(peer.cap_also))
                    after = captions_state(current_room)
                    if after != before:
                        await broadcast(current_room, {"type": "captions_state", "captions": after})
                    else:
                        await send_json(ws, {"type": "captions_state", "captions": after})
                    schedule_cap_status(current_room)

            elif mtype == "cap_capturing":
                peer = current_room.peers.get(peer_id)
                on = data.get("on") is True
                if peer and peer.cap_capturing != on:
                    peer.cap_capturing = on
                    schedule_cap_status(current_room)

            elif mtype == "rsvp_list_get":
                if current_room.is_moderator(peer_id):
                    try:  # an unreadable rsvp.json must never drop the host's connection (re-check 35d1e8f)
                        lists = [rsvp_report(x, next_occurrence(x)) for x in load_db()["schedules"]
                                 if room_code_for(x.get("brand"), x.get("code")) == current_room.code  # BH: all in reunion-bh
                                 and x.get("brand") == current_room.brand]
                    except Exception:
                        lists = []
                    await send_json(ws, {"type": "rsvp_list", "lists": lists})

            elif mtype == "cap_status_get":
                if current_room.is_moderator(peer_id):
                    await send_cap_status(current_room, only=ws)

            elif mtype == "rename":
                target_id = str(data.get("peerId") or peer_id)
                new_name = str(data.get("name") or "").strip()[:50]
                if not new_name:
                    continue
                if target_id == peer_id or (current_room.is_moderator(peer_id) and _may_moderate(current_room, peer_id, target_id)):
                    target = current_room.peers.get(target_id)
                    if target:
                        target.name = new_name
                        await broadcast(current_room, {"type": "peer_state", "peer": target.public_info(current_room)})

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
                media_in = data.get("media")
                media_clean = None
                if isinstance(media_in, dict):
                    kind = str(media_in.get("kind") or "")
                    durl = str(media_in.get("dataUrl") or "")
                    # Strict data-URL allowlist & size cap (John 29 Nov: Pamela's phone note never arrived: phones
                    # record above the asked bitrate, so a few seconds passed the old 220 KB cap)
                    if kind in ("audio", "video") and len(durl) <= MEDIA_NOTE_MAX_CHARS and re.fullmatch(
                        r"data:(?:audio|video)/(?:webm|ogg|mp4)(?:;[A-Za-z0-9.=,\-\s]+)?;base64,[A-Za-z0-9+/=]+",
                        durl,
                    ):
                        media_clean = {"kind": kind, "dataUrl": durl}
                if isinstance(media_in, dict) and not media_clean:
                    # never fall back to a bare '🎙️ Audio' text: say the note was not sent
                    await send_json(ws, {"type": "chat_blocked", "reason": "media_rejected"})
                    continue
                if media_clean and not media_bucket.take():
                    await send_json(ws, {"type": "chat_blocked", "reason": "media_rate_limited"})
                    continue
                if not text and not media_clean:
                    continue
                to_id = str(data.get("to") or "").strip()
                target = current_room.peers.get(to_id) if to_id else None
                if to_id and target is None:
                    # A private message to someone who just left must never fall through to the public chat.
                    await send_json(ws, {"type": "chat_blocked", "reason": "recipient_left"})
                    continue
                is_mod = current_room.is_moderator(peer_id)
                if not is_mod:
                    pol = current_room.chat_policy
                    if pol == "disabled":
                        await send_json(ws, {"type": "chat_blocked", "reason": "disabled"})
                        continue
                    if pol == "hosts_only" and not (target and current_room.is_moderator(target.peer_id)):
                        await send_json(ws, {"type": "chat_blocked", "reason": "hosts_only"})
                        continue
                    if pol == "public_only" and target and not current_room.is_moderator(target.peer_id):
                        await send_json(ws, {"type": "chat_blocked", "reason": "public_only"})
                        continue
                entry: dict[str, Any] = {
                    "id": secrets.token_hex(4),
                    "from": peer.peer_id,
                    "name": peer.name,
                    "to": target.peer_id if target else None,
                    "toName": target.name if target else None,
                    "text": text,
                    "ts": int(time.time() * 1000),
                }
                if media_clean:
                    entry["media"] = media_clean
                if target:
                    await send_json(peer.ws, {"type": "chat", "message": entry})
                    if target.peer_id != peer.peer_id:
                        await send_json(target.ws, {"type": "chat", "message": entry})
                else:
                    # History (replayed to every joiner) keeps text only: a note is delivered live, not stored,
                    # so a join never replays megabytes of clips.
                    hist = {k: v for k, v in entry.items() if k != "media"}
                    if media_clean:
                        hist["mediaKind"] = media_clean["kind"]
                    current_room.chat.append(hist)
                    if len(current_room.chat) > 200:
                        current_room.chat = current_room.chat[-200:]
                    await broadcast(current_room, {"type": "chat", "message": entry})

            # --- Role management: Host & Co-Host designation -----------------
            elif mtype == "make_cohost" and current_room.is_moderator(peer_id):
                tid = str(data.get("peerId") or "")
                target = current_room.peers.get(tid)
                if target and tid != current_room.host_id:
                    current_room.cohost_ids.add(tid)
                    await send_json(target.ws, {
                        "type": "role_changed", "isHost": False, "isCoHost": True, "canPresent": True,
                        "presenterToken": current_room.presenter_token, "slides": current_room.slides,
                        "modToken": current_room.mod_token,
                        "by": current_room.peers[peer_id].name,
                    })
                    await broadcast(current_room, {"type": "peer_state", "peer": target.public_info(current_room)})
                    await broadcast(current_room, {"type": "room_updated", "room": current_room.summary()})
                    await notify_host_waiting(current_room)

            elif mtype == "grant_presenter" and current_room.is_moderator(peer_id):
                tid = str(data.get("peerId") or "")
                target = current_room.peers.get(tid)
                if target:
                    current_room.presenter_ids.add(tid)
                    target.wants_present = False  # answered: the badge does not come back after a later revoke
                    await send_json(target.ws, {
                        "type": "presenter_role", "canPresent": True,
                        "presenterToken": current_room.presenter_token, "slides": current_room.slides,
                        "by": current_room.peers[peer_id].name,
                    })
                    await broadcast(current_room, {"type": "peer_state", "peer": target.public_info(current_room)})

            elif mtype == "revoke_presenter" and current_room.is_moderator(peer_id):
                tid = str(data.get("peerId") or "")
                target = current_room.peers.get(tid)
                if target and not current_room.is_moderator(tid):
                    current_room.presenter_ids.discard(tid)
                    await send_json(target.ws, {"type": "presenter_role", "canPresent": False, "by": current_room.peers[peer_id].name})
                    await _rotate_presenter_token(current_room)
                    await broadcast(current_room, {"type": "peer_state", "peer": target.public_info(current_room)})

            elif mtype == "present_slide" and current_room.can_present(peer_id):
                slide = data.get("slide")
                if slide is None:
                    current_room.active_slide = None
                elif isinstance(slide, dict):
                    kind = str(slide.get("kind") or "image")
                    url = str(slide.get("url") or "")[:240]
                    if kind == "image" and _room_media_url_ok(current_room, url):
                        current_room.active_slide = {"id": str(slide.get("id") or "")[:24], "kind": "image", "title": str(slide.get("title") or "")[:100], "url": url}
                    elif kind == "text":
                        current_room.active_slide = {
                            "id": str(slide.get("id") or secrets.token_hex(4))[:24],
                            "kind": "text",
                            "title": str(slide.get("title") or "")[:140],
                            "body": str(slide.get("body") or "")[:3000],
                            "footer": str(slide.get("footer") or "")[:200],
                        }
                        if slide.get("style") in ("song", "bible", "greek", "text"):
                            current_room.active_slide["style"] = slide["style"]
                    if current_room.wb_open:
                        current_room.wb_open = False
                        await broadcast(current_room, {"type": "wb_state", "whiteboard": current_room.wb_state()})
                await broadcast(current_room, {"type": "present_slide", "slide": current_room.active_slide})

            elif mtype == "stage_overlay" and current_room.can_present(peer_id):
                mode = str(data.get("mode") or "off")
                if mode == "off":
                    current_room.text_overlay = None
                elif mode in ("lower_third", "fullscreen"):
                    current_room.text_overlay = {
                        "mode": mode,
                        "title": str(data.get("title") or "")[:160],
                        "body": str(data.get("body") or "")[:2500],
                    }
                await broadcast(current_room, {"type": "stage_overlay", "overlay": current_room.text_overlay})

            elif mtype == "stage_audio" and current_room.can_present(peer_id):
                act = str(data.get("action") or "stop")
                if act == "stop":
                    current_room.audio_state = None
                    await broadcast(current_room, {"type": "stage_audio", "audio": None})
                elif act == "play":
                    mode = str(data.get("mode") or "synth")
                    if mode == "file":
                        url = str(data.get("url") or "")[:240]
                        if not _room_media_url_ok(current_room, url):
                            continue
                        current_room.audio_state = {"action": "play", "mode": "file", "url": url, "title": str(data.get("title") or "")[:120], "ts": int(time.time() * 1000)}
                    else:
                        inst = "piano" if str(data.get("instrument") or "") == "piano" else "organ"
                        current_room.audio_state = {
                            "action": "play", "mode": "synth", "instrument": inst,
                            "tuneId": str(data.get("tuneId") or "")[:40],
                            "notes": str(data.get("notes") or "")[:2500],
                            "bpm": max(40, min(180, int(data.get("bpm")) if (str(data.get("bpm") or "").isascii() and str(data.get("bpm") or "").isdigit()) else 92)),
                            "title": str(data.get("title") or "")[:120],
                            "ts": int(time.time() * 1000),
                        }
                    await broadcast(current_room, {"type": "stage_audio", "audio": current_room.audio_state})

            elif mtype == "remove_cohost" and current_room.is_moderator(peer_id):
                tid = str(data.get("peerId") or "")
                target = current_room.peers.get(tid)
                if target and tid in current_room.cohost_ids and tid != peer_id:
                    current_room.host_capable.discard(tid)  # a removed co-host never inherits
                    current_room.cohost_ids.discard(tid)
                    current_room.presenter_ids.discard(tid)
                    await send_json(target.ws, {"type": "role_changed", "isHost": False, "isCoHost": False, "by": current_room.peers[peer_id].name})
                    await _rotate_presenter_token(current_room)
                    await _rotate_mod_token(current_room)
                    await send_json(target.ws, {"type": "waiting_queue", "queue": []})
                    await broadcast(current_room, {"type": "peer_state", "peer": target.public_info(current_room)})
                    await broadcast(current_room, {"type": "room_updated", "room": current_room.summary()})

            elif mtype == "make_host" and peer_id == current_room.host_id:
                tid = str(data.get("peerId") or "")
                target = current_room.peers.get(tid)
                me = current_room.peers.get(peer_id)
                if target and me and tid != peer_id:
                    current_room.cohost_ids.discard(tid)
                    current_room.host_id = tid
                    current_room.cohost_ids.add(peer_id)  # former host keeps Co-Host controls like Zoom
                    # New token per transfer: a later-demoted holder cannot rejoin as host with an old one.
                    # (A logged-in host can always take the room back with reclaim_host.)
                    current_room.host_token = secrets.token_urlsafe(18)
                    await send_json(target.ws, {"type": "role_changed", "isHost": True, "isCoHost": False, "hostToken": current_room.host_token,
                                                "modToken": current_room.mod_token, "canPresent": True,
                                                "presenterToken": current_room.presenter_token, "slides": current_room.slides, "by": me.name})
                    await send_json(me.ws, {"type": "role_changed", "isHost": False, "isCoHost": True, "modToken": current_room.mod_token, "by": me.name})
                    await broadcast(current_room, {"type": "peer_state", "peer": target.public_info(current_room)})
                    await broadcast(current_room, {"type": "peer_state", "peer": me.public_info(current_room)})
                    await broadcast(current_room, {"type": "room_updated", "room": current_room.summary()})
                    await notify_host_waiting(current_room)

            elif mtype == "reclaim_host" and ws_host_now():
                me = current_room.peers.get(peer_id)
                if me and current_room.host_id != peer_id:
                    old_id = current_room.host_id
                    current_room.cohost_ids.discard(peer_id)
                    current_room.host_id = peer_id
                    current_room.host_token = secrets.token_urlsafe(18)  # the previous holder's token stops working
                    if old_id and old_id in current_room.peers:
                        current_room.cohost_ids.add(old_id)
                        await send_json(current_room.peers[old_id].ws, {"type": "role_changed", "isHost": False, "isCoHost": True,
                                                                        "modToken": current_room.mod_token, "by": me.name})
                        await broadcast(current_room, {"type": "peer_state", "peer": current_room.peers[old_id].public_info(current_room)})
                    await send_json(me.ws, {"type": "role_changed", "isHost": True, "isCoHost": False, "hostToken": current_room.host_token,
                                            "modToken": current_room.mod_token, "canPresent": True,
                                            "presenterToken": current_room.presenter_token, "slides": current_room.slides, "by": me.name})
                    await broadcast(current_room, {"type": "peer_state", "peer": me.public_info(current_room)})
                    await broadcast(current_room, {"type": "room_updated", "room": current_room.summary()})
                    await notify_host_waiting(current_room)

            # --- Moderator controls (Host AND Co-Host) -----------------------
            elif mtype == "admit" and current_room.is_moderator(peer_id):
                if len(current_room.peers) >= MAX_PEERS_PER_ROOM:
                    await send_json(ws, {"type": "admit_blocked", "reason": "room_full"})
                    continue
                wp = current_room.waiting.pop(str(data.get("peerId") or ""), None)
                if wp:
                    await admit_peer_to_room(current_room, wp, make_host=False)
                await notify_host_waiting(current_room)

            elif mtype == "admit_all" and current_room.is_moderator(peer_id):
                batch: list[Peer] = []
                for wp in list(current_room.waiting.values()):
                    if len(current_room.peers) + len(batch) >= MAX_PEERS_PER_ROOM:
                        await send_json(ws, {"type": "admit_blocked", "reason": "room_full"})
                        break
                    current_room.waiting.pop(wp.peer_id, None)
                    batch.append(wp)
                # credentials are made side by side (not one 3 s wait per guest); admissions stay one at a time, in order
                ices = await asyncio.gather(*(ice_servers_for(wp) for wp in batch))
                for wp, ice in zip(batch, ices):
                    await admit_peer_to_room(current_room, wp, make_host=False, ice=ice)
                await notify_host_waiting(current_room)

            elif mtype == "deny" and current_room.is_moderator(peer_id):
                wp = current_room.waiting.pop(str(data.get("peerId") or ""), None)
                if wp:
                    await send_json(wp.ws, {"type": "denied"})
                await notify_host_waiting(current_room)

            elif mtype == "host_mute_all" and current_room.is_moderator(peer_id):
                by = current_room.peers[peer_id].name
                await asyncio.gather(*[send_json(p.ws, {"type": "force_mute", "by": by})
                                       for pid, p in list(current_room.peers.items())
                                       if pid != peer_id and not current_room.is_moderator(pid)], return_exceptions=True)

            elif mtype == "host_mute" and current_room.is_moderator(peer_id):
                target = current_room.peers.get(str(data.get("peerId") or ""))
                if target and _may_moderate(current_room, peer_id, target.peer_id):
                    await send_json(target.ws, {"type": "force_mute", "by": current_room.peers[peer_id].name})

            elif mtype == "host_unmute" and current_room.is_moderator(peer_id):
                target = current_room.peers.get(str(data.get("peerId") or ""))
                if target and _may_moderate(current_room, peer_id, target.peer_id):
                    # Never switch someone's microphone ON remotely: ask, and they accept or not (each time).
                    await send_json(target.ws, {"type": "ask_unmute", "by": current_room.peers[peer_id].name})

            elif mtype == "host_ask_unmute" and current_room.is_moderator(peer_id):
                target = current_room.peers.get(str(data.get("peerId") or ""))
                if target and _may_moderate(current_room, peer_id, target.peer_id):
                    await send_json(target.ws, {"type": "ask_unmute", "by": current_room.peers[peer_id].name})

            elif mtype == "host_stop_video" and current_room.is_moderator(peer_id):
                target = current_room.peers.get(str(data.get("peerId") or ""))
                if target and _may_moderate(current_room, peer_id, target.peer_id):
                    await send_json(target.ws, {"type": "force_stop_video", "by": current_room.peers[peer_id].name})

            elif mtype == "host_start_video" and current_room.is_moderator(peer_id):
                target = current_room.peers.get(str(data.get("peerId") or ""))
                if target and _may_moderate(current_room, peer_id, target.peer_id):
                    # Never switch someone's camera ON remotely: ask, and they accept or not (each time).
                    await send_json(target.ws, {"type": "ask_start_video", "by": current_room.peers[peer_id].name})

            elif mtype == "rec_status" and current_room.is_moderator(peer_id):
                active = bool(data.get("active"))
                dests = [str(x).strip()[:80] for x in (data.get("destinations") or []) if str(x).strip()][:10]
                if active:
                    current_room.recording_destinations = dests or ["Local Disk"]
                    await broadcast(current_room, {"type": "room_updated", "room": current_room.summary()})
                    await broadcast(current_room, {"type": "broadcast_notice", "action": "started", "destinations": current_room.recording_destinations})
                else:
                    prev_rec = list(current_room.recording_destinations)
                    current_room.recording_destinations = []
                    await broadcast(current_room, {"type": "room_updated", "room": current_room.summary()})
                    if prev_rec:
                        await broadcast(current_room, {"type": "broadcast_notice", "action": "stopped", "destinations": prev_rec})

            elif mtype == "host_lower_hand" and current_room.is_moderator(peer_id):
                target = current_room.peers.get(str(data.get("peerId") or ""))
                if target and target.hand_raised:
                    target.hand_raised = False
                    await broadcast(current_room, {"type": "peer_state", "peer": target.public_info(current_room)})

            elif mtype == "host_lower_all_hands" and current_room.is_moderator(peer_id):
                for p in list(current_room.peers.values()):
                    if p.hand_raised:
                        p.hand_raised = False
                        await broadcast(current_room, {"type": "peer_state", "peer": p.public_info(current_room)})

            elif mtype == "host_stop_share" and current_room.is_moderator(peer_id):
                sid = str(data.get("peerId") or current_room.screen_sharer_id or "")
                target = current_room.peers.get(sid)
                if target and target.sharing and (target.peer_id != current_room.host_id or peer_id == current_room.host_id):
                    target.sharing = False
                    target.screen_stream_id = ""
                    if current_room.screen_sharer_id == sid:
                        current_room.screen_sharer_id = None
                    await send_json(target.ws, {"type": "force_stop_share", "by": current_room.peers[peer_id].name})
                    await broadcast(current_room, {"type": "screen_share", "peerId": sid, "active": False, "streamId": "", "room": current_room.summary()})
                    await broadcast(current_room, {"type": "peer_state", "peer": target.public_info(current_room)})

            elif mtype == "host_spotlight" and current_room.is_moderator(peer_id):
                tid = str(data.get("peerId") or "").strip()
                current_room.spotlight_id = tid if (tid and tid in current_room.peers) else None
                await broadcast(current_room, {"type": "room_updated", "room": current_room.summary()})

            elif mtype == "host_kick" and current_room.is_moderator(peer_id):
                target = current_room.peers.get(str(data.get("peerId") or ""))
                # Nobody (including a Co-Host) can kick the Primary Host
                if target and target.peer_id != peer_id and target.peer_id != current_room.host_id:
                    stt = _STREAM_TOKENS.get(current_room.code)
                    if stt and len(stt) > 2 and stt[2] == target.peer_id:  # a removed person's live stream stops too
                        _stream_close(current_room.code, b"removed from the meeting")
                    gone = target.name.casefold()  # removed: every pass under that name is cancelled (other devices too)
                    for k in [k for k, v in current_room.readmit.items() if k == target.rejoin_token or v[1] == gone]:
                        current_room.readmit.pop(k, None)
                    await send_json(target.ws, {"type": "kicked"})
                    await target.ws.close()

            elif mtype == "host_settings" and current_room.is_moderator(peer_id):
                if "locked" in data:
                    current_room.locked = bool(data["locked"])
                if "waitingRoom" in data:
                    current_room.waiting_room = bool(data["waitingRoom"])
                if "allowParticipantShare" in data:
                    current_room.allow_participant_share = bool(data["allowParticipantShare"])
                if "muteOnEntry" in data:
                    current_room.mute_on_entry = bool(data["muteOnEntry"])
                if "wbAllowAll" in data:
                    current_room.wb_allow_all = bool(data["wbAllowAll"])
                    await broadcast(current_room, {"type": "wb_state", "whiteboard": current_room.wb_state()})
                if "chatPolicy" in data and str(data["chatPolicy"]) in VALID_CHAT_POLICIES:
                    current_room.chat_policy = str(data["chatPolicy"])
                # Brand decides which guest entry password applies: only the logged-in host (cookie) may change it.
                if "brand" in data and str(data["brand"]) in VALID_BRANDS and ws_host_now():
                    current_room.brand = str(data["brand"])
                if "title" in data:
                    t = str(data["title"]).strip()[:80]
                    if t:
                        current_room.title = t
                await broadcast(current_room, {"type": "room_updated", "room": current_room.summary()})

            # --- Collaborative Whiteboard (real-time synced) -----------------
            elif mtype == "wb_open" and current_room.is_moderator(peer_id):
                current_room.wb_open = True
                current_room.wb_owner_id = peer_id
                await broadcast(current_room, {"type": "wb_state", "whiteboard": current_room.wb_state()})
                await broadcast(current_room, {"type": "room_updated", "room": current_room.summary()})

            elif mtype == "wb_close" and current_room.is_moderator(peer_id):
                current_room.wb_open = False
                await broadcast(current_room, {"type": "wb_state", "whiteboard": current_room.wb_state()})
                await broadcast(current_room, {"type": "room_updated", "room": current_room.summary()})

            elif mtype == "wb_settings" and current_room.is_moderator(peer_id):
                if "allowAll" in data:
                    current_room.wb_allow_all = bool(data["allowAll"])
                if "theme" in data and str(data["theme"]) in ("light", "dark"):
                    current_room.wb_theme = str(data["theme"])
                await broadcast(current_room, {"type": "wb_state", "whiteboard": current_room.wb_state()})
                await broadcast(current_room, {"type": "room_updated", "room": current_room.summary()})

            elif mtype == "wb_stroke":
                if not (current_room.wb_open or current_room.screen_sharer_id):
                    continue
                if not (current_room.wb_allow_all or current_room.is_moderator(peer_id)):
                    continue
                stroke = data.get("stroke")
                if isinstance(stroke, dict):
                    try:  # NaN/inf would be stored and re-sent as bare NaN, breaking JSON.parse for every joiner
                        width = float(stroke.get("width") or 3)
                        if not math.isfinite(width):
                            raise ValueError("non-finite")
                        clean = {
                            "id": str(stroke.get("id") or secrets.token_hex(5))[:24],
                            "author": peer_id,
                            "tool": str(stroke.get("tool") or "pen")[:16],
                            "color": str(stroke.get("color") or "#111827")[:24],
                            "width": max(1, min(32, width)),
                        }
                        if "points" in stroke and isinstance(stroke["points"], list):
                            clean["points"] = [[_finite01(pt[0]), _finite01(pt[1])] for pt in stroke["points"][:800] if isinstance(pt, (list, tuple)) and len(pt) == 2]
                        for k in ("x1", "y1", "x2", "y2"):
                            if k in stroke:
                                clean[k] = _finite01(stroke[k])
                    except (TypeError, ValueError, OverflowError):
                        continue
                    if "text" in stroke:
                        clean["text"] = str(stroke["text"])[:400]
                    current_room.wb_strokes.append(clean)
                    if len(current_room.wb_strokes) > MAX_WB_STROKES:
                        current_room.wb_strokes = current_room.wb_strokes[-MAX_WB_STROKES:]
                    total_pts = sum(len(s.get("points") or ()) for s in current_room.wb_strokes)
                    while total_pts > MAX_WB_POINTS and len(current_room.wb_strokes) > 1:
                        total_pts -= len(current_room.wb_strokes.pop(0).get("points") or ())
                    await broadcast(current_room, {"type": "wb_stroke", "stroke": clean}, exclude=peer_id)

            elif mtype == "wb_erase":
                sid = str(data.get("id") or "")
                if sid and (current_room.wb_allow_all or current_room.is_moderator(peer_id)):
                    before = len(current_room.wb_strokes)
                    current_room.wb_strokes = [
                        s for s in current_room.wb_strokes
                        if not (s["id"] == sid and (current_room.is_moderator(peer_id) or s.get("author") == peer_id))
                    ]
                    if len(current_room.wb_strokes) != before:
                        await broadcast(current_room, {"type": "wb_state", "whiteboard": current_room.wb_state()})

            elif mtype == "wb_undo":
                if current_room.wb_allow_all or current_room.is_moderator(peer_id):
                    for i in range(len(current_room.wb_strokes) - 1, -1, -1):
                        if current_room.wb_strokes[i].get("author") == peer_id:
                            current_room.wb_strokes.pop(i)
                            await broadcast(current_room, {"type": "wb_state", "whiteboard": current_room.wb_state()})
                            break

            elif mtype == "wb_clear":
                scope = str(data.get("scope") or "mine")
                if scope == "all" and current_room.is_moderator(peer_id):
                    current_room.wb_strokes.clear()
                    await broadcast(current_room, {"type": "wb_state", "whiteboard": current_room.wb_state()})
                elif scope == "mine" and (current_room.wb_allow_all or current_room.is_moderator(peer_id)):
                    current_room.wb_strokes = [s for s in current_room.wb_strokes if s.get("author") != peer_id]
                    await broadcast(current_room, {"type": "wb_state", "whiteboard": current_room.wb_state()})

            elif mtype == "wb_laser":
                if (current_room.wb_open or current_room.screen_sharer_id) and (current_room.wb_allow_all or current_room.is_moderator(peer_id)):
                    peer = current_room.peers.get(peer_id)
                    try:
                        lx, ly = _finite01(data.get("x") or 0), _finite01(data.get("y") or 0)
                    except (TypeError, ValueError, OverflowError):
                        continue
                    if peer:
                        await broadcast(current_room, {
                            "type": "wb_laser",
                            "peerId": peer_id,
                            "name": peer.name,
                            "x": lx,
                            "y": ly,
                        }, exclude=peer_id)

            elif mtype == "host_end" and current_room.is_moderator(peer_id):
                _stream_close(current_room.code, b"meeting ended")  # review 36c87fb: ending the meeting ends the stream
                ROOMS.pop(current_room.code, None)  # first: nobody can join or be admitted into a room that is ending
                _retire_mod_tokens(current_room.code, current_room.mod_token, current_room.host_token)  # recordings still upload
                for p in list(current_room.peers.values()) + list(current_room.waiting.values()):
                    turn_release(p)
                await broadcast(current_room, {"type": "meeting_ended", "by": current_room.peers[peer_id].name})
                for p in list(current_room.waiting.values()):
                    await send_json(p.ws, {"type": "meeting_ended"})
                current_room.waiting.clear()
                current_room.chat.clear()
                current_room.wb_strokes.clear()
                current_room.recording_destinations.clear()
                _cleanup_room_media(current_room.code)
                for p in list(current_room.peers.values()):
                    if p.peer_id != peer_id:
                        await p.ws.close()
                current_room = None
                break

            elif mtype == "leave":
                break
    finally:
        if my_peer is not None:
            my_peer.gone = True
        turn_release(my_peer)
        _HOST_SOCKETS.discard(ws)
        _WS_OPEN[ip] -= 1
        if _WS_OPEN[ip] <= 0:
            _WS_OPEN.pop(ip, None)
        if current_room is not None:
            current_room.waiting.pop(peer_id, None)
            had_present = current_room.can_present(peer_id) and peer_id in current_room.peers
            was_mod = current_room.is_moderator(peer_id) and peer_id in current_room.peers
            current_room.cohost_ids.discard(peer_id)
            current_room.presenter_ids.discard(peer_id)
            removed = current_room.peers.pop(peer_id, None)
            turn_release(removed)
            if had_present:
                await _rotate_presenter_token(current_room)  # a departed presenter's token stops working
            if removed:
                current_room.host_capable.discard(peer_id)
                if current_room.host_id == peer_id:
                    # Do NOT auto-promote unauthenticated guests to host; a LOGGED-IN co-host (the other pastor, or the
                    # same pastor reconnected on a new socket) takes the seat back automatically.
                    current_room.host_id = None
                    heir = next((pid for pid in current_room.peers if pid in current_room.host_capable), None)
                    if not heir:  # John 30 Nov: if the host drops, the first co-host takes the seat
                        heir = next((pid for pid in current_room.peers if pid in current_room.cohost_ids), None)
                    if heir:
                        current_room.cohost_ids.discard(heir)
                        current_room.host_id = heir
                        current_room.host_token = secrets.token_urlsafe(18)
                        await send_json(current_room.peers[heir].ws, {"type": "role_changed", "isHost": True, "isCoHost": False,
                                                                     "hostToken": current_room.host_token, "canPresent": True,
                                                                     "presenterToken": current_room.presenter_token,
                                                                     "slides": current_room.slides, "by": ""})
                        await broadcast(current_room, {"type": "peer_state", "peer": current_room.peers[heir].public_info(current_room)})
                        await notify_host_waiting(current_room)
                if was_mod:
                    await _rotate_mod_token(current_room)  # the leaver's token: recording upload only, for 15 min
                if current_room.screen_sharer_id == peer_id:
                    current_room.screen_sharer_id = None
                if current_room.spotlight_id == peer_id:
                    current_room.spotlight_id = None
                if not current_room.peers and not current_room.waiting:
                    current_room.empty_since = time.time()
                    # John 1 Dec: a tunnel blip empties the room for a few seconds; passes stay valid 15 min, then go
                    current_room.readmit_until = time.time() + 15 * 60
                    # Drop in-memory chat and whiteboard immediately when the room empties
                    current_room.chat.clear()
                    current_room.wb_strokes.clear()
                    current_room.recording_destinations.clear()
                    current_room.slides.clear()
                    current_room.active_slide = None
                    current_room.text_overlay = None
                    current_room.audio_state = None
                    _cleanup_room_media(current_room.code)
                    current_room.wb_open = False
                await broadcast(current_room, {
                    "type": "peer_left", "peerId": peer_id,
                    "hostId": current_room.host_id, "room": current_room.summary(),
                })
                if removed.cap_read and current_room.peers:
                    await broadcast(current_room, {"type": "captions_state", "captions": captions_state(current_room)})
            else:
                await notify_host_waiting(current_room)
    return ws


@web.middleware
async def security_and_cache_middleware(request: web.Request, handler):
    # State-changing requests from another site's page (even a sibling *.alertnessai.com page, which SameSite=Lax
    # treats as same-site) are refused. Browsers send Origin on every cross-origin POST/DELETE.
    if request.method not in ("GET", "HEAD", "OPTIONS") and not _origin_ok(request):
        raise web.HTTPForbidden(text="cross-site request refused")
    try:
        resp = await handler(request)
    except web.HTTPException as exc:  # 401/404/413 answers get the same headers, then propagate
        if request.path.startswith(("/api/", "/recordings/")):
            exc.headers["Cache-Control"] = "private, no-store, max-age=0"
        exc.headers.setdefault("X-Content-Type-Options", "nosniff")
        raise
    resp.headers.setdefault("X-Content-Type-Options", "nosniff")
    resp.headers.setdefault("Referrer-Policy", "no-referrer")
    resp.headers.setdefault("X-Frame-Options", "SAMEORIGIN")
    p = request.path
    if p in ("/", "/sw.js", "/manifest.webmanifest") or p.startswith("/static/"):
        if not p.endswith((".png", ".jpg", ".jpeg", ".webp", ".svg")):  # icons may be cached (review 9832513)
            resp.headers["Cache-Control"] = "no-store, no-cache, must-revalidate, max-age=0"
            resp.headers["Pragma"] = "no-cache"
            resp.headers["Expires"] = "0"
    if p.startswith(("/api/", "/recordings/")):
        # Cloudflare caches .mp4/.mp3 by extension even with a cookie: host-only files must never become a public HIT.
        resp.headers["Cache-Control"] = "private, no-store, max-age=0"
    # FileResponse sets its content type only when sent, so decide by path as well as by type.
    if p == "/" or p.endswith(".html") or (resp.content_type or "").startswith("text/html"):
        resp.headers.setdefault("Content-Security-Policy", _csp(request))
    return resp


def _csp(request: web.Request) -> str:
    """No inline or injected scripts (the page has none); MediaPipe for virtual backgrounds comes from jsDelivr and
    needs WebAssembly; media and images may be data:/blob: (voice notes, recordings, canvas)."""
    host = (request.host or "").strip()
    ws_src = f" wss://{host} ws://{host}" if re.fullmatch(r"[A-Za-z0-9.\-]+(:\d{1,5})?", host) else ""
    return "; ".join([
        "default-src 'self'",
        "script-src 'self' https://cdn.jsdelivr.net/npm/@mediapipe/selfie_segmentation@0.1.1675465747/"
        " https://cdn.jsdelivr.net/npm/@mediapipe/tasks-vision@0.10.14/ 'wasm-unsafe-eval'",
        "style-src 'self' 'unsafe-inline'",
        "img-src 'self' data: blob:",
        "media-src 'self' data: blob:",
        "font-src 'self' data:",
        "connect-src 'self' https://cdn.jsdelivr.net/npm/@mediapipe/selfie_segmentation@0.1.1675465747/"
        " https://cdn.jsdelivr.net/npm/@mediapipe/tasks-vision@0.10.14/"
        f" https://storage.googleapis.com/mediapipe-models/image_segmenter/selfie_segmenter/{ws_src}",
        "worker-src 'self' blob:",
        "manifest-src 'self'",
        "object-src 'none'",
        "base-uri 'self'",
        "form-action 'self'",
        "frame-ancestors 'self'",
    ])


def create_app() -> web.Application:
    # 2 MB for JSON bodies; recording uploads stream through request.multipart() and are not bound by this cap.
    app = web.Application(client_max_size=2 * 1024 * 1024, middlewares=[security_and_cache_middleware])
    app.on_startup.append(_ai_check_start)
    app.on_cleanup.append(_ai_check_stop)
    app.on_shutdown.append(_turn_shutdown)
    app.router.add_get("/", handle_index)
    app.router.add_get("/sw.js", handle_sw)
    app.router.add_get("/manifest.webmanifest", handle_manifest)
    app.router.add_get("/bh", handle_brand_redirect("bh"))
    app.router.add_get("/reuniones", handle_brand_redirect("bh"))
    app.router.add_get("/alertness", handle_brand_redirect("alertness"))
    app.router.add_get("/ab", handle_brand_redirect("ab"))
    app.router.add_get("/api/site", handle_site)
    app.router.add_get("/room/{code}", handle_room_redirect)
    app.router.add_get("/download/{platform}", handle_download_client)
    app.router.add_get("/feed/ivoox.xml", handle_ivoox_rss)
    app.router.add_get("/proyector/griego.json", handle_proy_griego_json)
    app.router.add_get("/api/health", handle_health)
    app.router.add_get("/api/auth/status", handle_auth_status)
    app.router.add_post("/api/auth/login", handle_auth_login)
    app.router.add_post("/api/auth/logout", handle_auth_logout)
    app.router.add_post("/api/auth/change-password", handle_auth_change_password)
    app.router.add_get("/api/rooms", handle_list_rooms)
    app.router.add_post("/api/rooms", handle_create_room)
    app.router.add_post("/api/rooms/{code}/slides", handle_upload_room_slide)
    app.router.add_get("/api/rooms/{code}/media/{filename}", handle_get_room_media)
    app.router.add_get("/api/schedules", handle_get_schedules)
    app.router.add_post("/api/schedules", handle_save_schedule)
    app.router.add_delete("/api/schedules/{sid}", handle_delete_schedule)
    app.router.add_get("/api/schedules/{sid}/ics", handle_schedule_ics)
    app.router.add_get("/api/schedules/{sid}/rsvp", handle_rsvp_get)
    app.router.add_post("/api/schedules/{sid}/rsvp", handle_rsvp_post)
    app.router.add_get("/api/schedules/{sid}/rsvps", handle_rsvp_list)
    app.router.add_get("/api/rooms/{code}/live_view", handle_room_live_view)
    app.router.add_post("/api/rooms/{code}/caption", handle_caption_audio)
    app.router.add_get("/api/proyector/bible", handle_proy_bible)
    app.router.add_get("/api/cameras", handle_cameras_list)
    app.router.add_post("/api/cameras", handle_cameras_add)
    app.router.add_delete("/api/cameras/{cam}", handle_cameras_delete)
    app.router.add_post("/api/cameras/{cam}/ticket", handle_camera_ticket)
    app.router.add_get("/api/cameras/{cam}/mjpeg", handle_camera_mjpeg)
    app.router.add_get("/api/cameras/{cam}/snapshot", handle_camera_snapshot)
    app.router.add_get("/api/proyector/library", handle_proy_library)
    app.router.add_post("/api/proyector/library", handle_proy_library_put)
    app.router.add_delete("/api/proyector/library/{item}", handle_proy_library_delete)
    app.router.add_post("/api/proyector/import", handle_proy_import)
    app.router.add_get("/api/proyector/agenda/{code}", handle_proy_agenda)
    app.router.add_put("/api/proyector/agenda/{code}", handle_proy_agenda)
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
    await _turn_startup_sweep()  # only now: this process owns the port (a second copy failed to bind above)
    print(f"[meetings v2.3] HTTP  -> http://{BIND_HOST}:{HTTP_PORT}  (auth={ADMIN_PASSWORD_SOURCE}, ffmpeg={MP.find_ffmpeg() or 'missing'})", flush=True)
    print(f"                BH    -> http://localhost:{HTTP_PORT}/?brand=bh", flush=True)
    print(f"                Alert -> http://localhost:{HTTP_PORT}/?brand=alertness", flush=True)

    if ENABLE_LAN_HTTPS:
        cert_pair = ensure_self_signed_cert(LAN_IP)
        if cert_pair:
            ctx = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
            ctx.load_cert_chain(str(cert_pair[0]), str(cert_pair[1]))
            await web.TCPSite(runner, BIND_HOST, HTTPS_PORT, ssl_context=ctx).start()
            print(f"[meetings v2.2] HTTPS -> https://{LAN_IP}:{HTTPS_PORT}", flush=True)

    try:
        await asyncio.Event().wait()
    finally:
        await runner.cleanup()  # runs on_shutdown: credentials still out are revoked


if __name__ == "__main__":
    try:
        asyncio.run(serve())
    except KeyboardInterrupt:
        pass
