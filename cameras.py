"""IP cameras (v2.6, John 30 Nov 2026): "add and monitor (by the host) selected remote cameras" - option 2, fixed IP /
security cameras (Tapo, Hikvision, Dahua ...) through their RTSP (or HTTP) stream.

- The HOST adds a camera: name + stream address (rtsp://user:pass@192.168.1.20:554/stream1). The address (with its
  password) stays on the server in DATA_DIR/cameras.json; browsers never receive it.
- Host and co-hosts watch: the server runs ONE ffmpeg per camera only while someone is watching (stopped after a short
  idle time) and fans its JPEG frames out as an MJPEG stream (low frame rate, 640 px: light for the tunnel).
- A browser reaches a stream with a short-lived ticket (an <img> cannot send headers).
"""
from __future__ import annotations

import asyncio
import json
import re
import secrets
import time
from pathlib import Path
from typing import Any
from urllib.parse import urlsplit

MAX_CAMERAS = 12
MAX_RUNNING = 4            # cameras decoded at the same time (each ffmpeg uses CPU)
MAX_VIEWERS = 12           # viewers per camera
TICKET_SEC = 120.0
IDLE_STOP_SEC = 15.0       # ffmpeg stops this long after the last viewer left
STREAM_MAX_SEC = 4 * 3600  # one MJPEG response lasts at most this long (a removed co-host's view ends too)
MAX_TICKETS = 400
FPS = 8
WIDTH = 640
SCHEMES = {"rtsp", "rtsps", "http", "https"}
PROTOCOLS = "tcp,udp,rtp,rtsp,tls,http,https,httpproxy,crypto"  # never file:, pipe:, concat: ...


def _s(v: Any, n: int) -> str:
    return str(v if v is not None else "").replace("\x00", "").strip()[:n]


def check_url(url: str) -> str | None:
    """None if the address is acceptable; else a short error code."""
    if not url or len(url) > 400 or any(c in url for c in "\r\n\t "):
        return "bad_url"
    try:
        u = urlsplit(url)
    except ValueError:
        return "bad_url"
    if u.scheme.lower() not in SCHEMES or not u.hostname:
        return "bad_scheme"
    return None


def mask_url(url: str) -> str:
    """rtsp://user:pass@192.168.1.20:554/stream1 -> rtsp://192.168.1.20:554/… (no credentials, no path)."""
    try:
        u = urlsplit(url)
        host = u.hostname or "?"
        port = f":{u.port}" if u.port else ""
        return f"{u.scheme}://{host}{port}/…"
    except ValueError:
        return "…"


class CameraStore:
    def __init__(self, path: Path) -> None:
        self.path = path
        self.lock = asyncio.Lock()

    def all(self) -> list[dict[str, Any]]:
        try:
            d = json.loads(self.path.read_text(encoding="utf-8")) if self.path.exists() else {}
        except Exception:
            d = {}
        cams = d.get("cameras") if isinstance(d, dict) else None
        return [c for c in (cams or []) if isinstance(c, dict) and c.get("id") and c.get("url")]

    def get(self, cam_id: str) -> dict[str, Any] | None:
        return next((c for c in self.all() if c["id"] == cam_id), None)

    def public(self, brand: str | None = None, with_mask: bool = False) -> list[dict[str, Any]]:
        out = []
        for c in self.all():
            if brand and c.get("brand") != brand:
                continue
            row = {"id": c["id"], "name": c.get("name", ""), "brand": c.get("brand", "")}
            if with_mask:
                row["where"] = mask_url(c["url"])
            out.append(row)
        return out

    def _save(self, cams: list[dict[str, Any]]) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        tmp = self.path.with_suffix(".tmp")
        tmp.write_text(json.dumps({"cameras": cams}, ensure_ascii=False, indent=1), encoding="utf-8")
        tmp.replace(self.path)

    async def add(self, name: str, url: str, brand: str) -> dict[str, Any] | str:
        name = _s(name, 60)
        url = _s(url, 400)
        if not name:
            return "name_required"
        err = check_url(url)
        if err:
            return err
        async with self.lock:
            cams = self.all()
            if len(cams) >= MAX_CAMERAS:
                return "too_many_cameras"
            cam = {"id": "cam_" + secrets.token_hex(5), "name": name, "url": url, "brand": brand, "added": int(time.time())}
            cams.append(cam)
            self._save(cams)
        return {"id": cam["id"], "name": name, "brand": brand, "where": mask_url(url)}

    async def delete(self, cam_id: str) -> bool:
        async with self.lock:
            cams = self.all()
            keep = [c for c in cams if c["id"] != cam_id]
            if len(keep) == len(cams):
                return False
            self._save(keep)
        return True


class Tickets:
    def __init__(self) -> None:
        self.t: dict[str, tuple[str, float]] = {}

    def issue(self, cam_id: str) -> str:
        now = time.time()
        for k in [k for k, (_, exp) in self.t.items() if exp < now]:
            self.t.pop(k, None)
        if len(self.t) >= MAX_TICKETS:
            for k in sorted(self.t, key=lambda k: self.t[k][1])[:len(self.t) - MAX_TICKETS + 1]:
                self.t.pop(k, None)
        tok = secrets.token_urlsafe(18)
        self.t[tok] = (cam_id, now + TICKET_SEC)
        return tok

    def ok(self, tok: str, cam_id: str) -> bool:
        v = self.t.get(tok or "")
        return bool(v) and v[0] == cam_id and v[1] > time.time()


class Hub:
    """One running ffmpeg per watched camera; the newest JPEG frame is shared by every viewer."""

    def __init__(self, ffmpeg: str, url: str, idle_sec: float | None = None) -> None:
        self.ffmpeg = ffmpeg
        self.url = url
        self.idle_sec = IDLE_STOP_SEC if idle_sec is None else idle_sec
        self.proc: asyncio.subprocess.Process | None = None
        self.frame: bytes = b""
        self.seq = 0
        self.cond = asyncio.Condition()
        self.viewers = 0
        self.last_viewer = time.time()
        self.task: asyncio.Task | None = None
        self.error = ""

    def args(self) -> list[str]:
        a = [self.ffmpeg, "-hide_banner", "-loglevel", "error", "-protocol_whitelist", PROTOCOLS]
        if self.url.lower().startswith("rtsp"):
            a += ["-rtsp_transport", "tcp", "-timeout", "8000000"]
        else:
            a += ["-rw_timeout", "8000000"]
        a += ["-i", self.url, "-an", "-vf", f"fps={FPS},scale={WIDTH}:-2", "-q:v", "7", "-f", "mjpeg", "pipe:1"]
        return a

    async def start(self) -> None:
        if self.task and not self.task.done():
            return
        self.error = ""
        self.task = asyncio.create_task(self._run())

    async def _run(self) -> None:
        import subprocess
        try:
            self.proc = await asyncio.create_subprocess_exec(
                *self.args(), stdin=asyncio.subprocess.DEVNULL, stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.DEVNULL, creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
            buf = b""
            assert self.proc.stdout is not None
            while True:
                chunk = await self.proc.stdout.read(65536)
                if not chunk:
                    break
                buf += chunk
                while True:
                    s = buf.find(b"\xff\xd8")
                    e = buf.find(b"\xff\xd9", s + 2) if s >= 0 else -1
                    if s < 0 or e < 0:
                        if len(buf) > 4_000_000:
                            buf = b""
                        break
                    jpg, buf = buf[s:e + 2], buf[e + 2:]
                    async with self.cond:
                        self.frame, self.seq = jpg, self.seq + 1
                        self.cond.notify_all()
                if self.viewers == 0 and time.time() - self.last_viewer > self.idle_sec:
                    break
        except Exception as exc:  # never the URL (it carries the camera password)
            self.error = type(exc).__name__
        finally:
            await self.stop_proc()
            async with self.cond:
                self.cond.notify_all()

    async def stop_proc(self) -> None:
        p, self.proc = self.proc, None
        if p and p.returncode is None:
            try:
                p.kill()
                await asyncio.wait_for(p.wait(), 5)
            except Exception:
                pass

    def running(self) -> bool:
        return bool(self.task and not self.task.done())

    async def next_frame(self, last_seq: int, timeout: float) -> tuple[bytes, int]:
        async with self.cond:
            if self.seq == last_seq:
                try:
                    await asyncio.wait_for(self.cond.wait(), timeout)
                except asyncio.TimeoutError:
                    pass
            return self.frame, self.seq
