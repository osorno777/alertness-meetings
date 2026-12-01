# -*- coding: utf-8 -*-
"""
Media pipeline for Reuniones Bautistas Históricos / Alertness Meetings:
- Auto-discovers ffmpeg on Deputy (WinGet Gyan.FFmpeg / PATH / imageio_ffmpeg)
- Live RTMP / RTMPS streaming to YouTube Live, Facebook Live, and Custom RTMP (simultaneous tee!)
- Post-recording WebM -> MP4 (H.264/AAC) + MP3 (192 kbps / 44.1 kHz for iVoox)
- iVoox-compatible Podcast RSS 2.0 XML feed builder
- Real upload workers for Facebook Graph API & YouTube Data API v3 (when credentials are configured)
"""
from __future__ import annotations

import asyncio
import datetime
import email.utils
import json
import os
import shutil
import subprocess
import time
import urllib.parse
from pathlib import Path
from typing import Any
from xml.sax.saxutils import escape as xml_esc

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = Path(os.environ.get("MEETINGS_DATA_DIR", "").strip() or str(BASE_DIR))
DATA_DIR.mkdir(parents=True, exist_ok=True)
RECORDINGS_DIR = BASE_DIR / "recordings"
RECORDINGS_DIR.mkdir(parents=True, exist_ok=True)
INTEGRATIONS_FILE = DATA_DIR / "integrations.json"


def find_ffmpeg() -> str | None:
    env_ff = os.environ.get("FFMPEG_PATH", "").strip()
    if env_ff and Path(env_ff).is_file():
        return env_ff
    p = shutil.which("ffmpeg")
    if p:
        return p
    wg = Path.home() / "AppData" / "Local" / "Microsoft" / "WinGet" / "Packages"
    if wg.exists():
        for folder in sorted(wg.glob("*FFmpeg*"), reverse=True):
            for exe in folder.rglob("ffmpeg.exe"):
                return str(exe)
    for c in (Path(r"C:\ffmpeg\bin\ffmpeg.exe"), Path("/usr/bin/ffmpeg"), Path("/usr/local/bin/ffmpeg")):
        if c.is_file():
            return str(c)
    try:
        import imageio_ffmpeg  # type: ignore
        exe = imageio_ffmpeg.get_ffmpeg_exe()
        if exe and Path(exe).is_file():
            return exe
    except Exception:
        pass
    return None


def _env_candidate_paths() -> list[Path]:
    out: list[Path] = []
    explicit = os.environ.get("MEETINGS_ENV_FILE", "").strip()
    if explicit:
        out.append(Path(explicit))
    out.append(BASE_DIR / ".env")
    # Optional fallback to workspace root .env when running inside a larger workspace
    parent_env = BASE_DIR.parent.parent / ".env"
    if parent_env != BASE_DIR / ".env":
        out.append(parent_env)
    return out


def read_dotenv_val(key: str) -> str:
    direct = os.environ.get(key)
    if direct is not None and direct != "":
        return direct.strip()
    for env_p in _env_candidate_paths():
        if not env_p.is_file():
            continue
        for line in env_p.read_text(encoding="utf-8", errors="ignore").splitlines():
            s = line.strip()
            if not s or s.startswith("#") or "=" not in s:
                continue
            k, v = s.split("=", 1)
            if k.strip() == key:
                return v.strip().strip('"').strip("'")
    return ""


# Platforms selectable in the 3 manual Go Live slots. All but YouTube/Facebook/Twitch need the Server URL pasted
# from the platform's live dashboard (Odysee, BitChute, Rumble, X, Vimeo, Kick and LinkedIn give per-account ingests).
LIVE_PLATFORMS = ("youtube", "facebook", "ivoox", "rtmp", "odysee", "bitchute", "rumble", "twitch", "x", "vimeo", "kick", "linkedin")

PRESET_DESTINATIONS: list[dict[str, Any]] = [
    {
        "id": "local_disk",
        "kind": "local",
        "name_es": "Guardar en disco local (Grabación MP4 + MP3)",
        "name_en": "Save to Local Disk (MP4 + MP3 Recording)",
        "url": "",
        "rtmp_url": "",
        "default_brands": ["bh"],
    },
    {
        "id": "bh_youtube",
        "kind": "youtube",
        "name_es": "Bautistas Históricos — YouTube",
        "name_en": "Bautistas Históricos — YouTube",
        "url": "https://www.youtube.com/@bautistashistoricos2692",
        "rtmp_url": "rtmp://a.rtmp.youtube.com/live2",
        "key_field": "bh_youtube_stream_key",
        "fallback_key_field": "youtube_stream_key",
        "default_brands": ["bh"],
    },
    {
        "id": "bh_ivoox",
        "kind": "ivoox",
        "name_es": "Bautistas Históricos — iVoox (Podcast RSS)",
        "name_en": "Bautistas Históricos — iVoox (Podcast RSS)",
        "url": "https://www.ivoox.com/podcast-bautistas-historicos_sq_f1809080_1.html",
        "rtmp_url": "",
        # John 29 Nov: in BH, iVoox + YouTube + local recording start ticked ("so go live is easy");
        # the host can untick per meeting; other brands start unticked.
        "default_brands": ["bh"],
    },
    {
        "id": "ab_facebook",
        "kind": "facebook",
        "name_es": "Alertness Books — Facebook",
        "name_en": "Alertness Books — Facebook",
        "url": "https://www.facebook.com/profile.php?id=61588611983402",
        "rtmp_url": "rtmps://live-api-s.facebook.com:443/rtmp/",
        "key_field": "ab_facebook_stream_key",
        "fallback_key_field": "facebook_stream_key",
        "default_brands": ["alertness"],
    },
    {
        "id": "ean_facebook",
        "kind": "facebook",
        "name_es": "EscapeAmericaNow — Facebook",
        "name_en": "EscapeAmericaNow — Facebook",
        "url": "https://www.facebook.com/Escapeamerica2",
        "rtmp_url": "rtmps://live-api-s.facebook.com:443/rtmp/",
        "key_field": "ean_facebook_stream_key",
        "default_brands": [],
    },
    {
        "id": "pistolero_youtube",
        "kind": "youtube",
        "name_es": "El Mundo del Pistolero de Reñaca — YouTube",
        "name_en": "El Mundo del Pistolero de Reñaca — YouTube",
        "url": "https://www.youtube.com/@DrJohnCobin",
        "rtmp_url": "rtmp://a.rtmp.youtube.com/live2",
        "key_field": "pistolero_youtube_stream_key",
        "default_brands": [],
    },
]

DEFAULT_CUSTOM_SLOTS: list[dict[str, Any]] = [
    {"id": "custom_1", "platform": "youtube", "name": "", "url": "", "rtmp_url": "", "stream_key": ""},
    {"id": "custom_2", "platform": "facebook", "name": "", "url": "", "rtmp_url": "", "stream_key": ""},
    {"id": "custom_3", "platform": "ivoox", "name": "", "url": "", "rtmp_url": "", "stream_key": ""},
]

DEFAULT_INTEGRATIONS: dict[str, Any] = {
    "youtube_rtmp_url": "rtmp://a.rtmp.youtube.com/live2",
    "youtube_stream_key": "",
    "bh_youtube_stream_key": "",
    "pistolero_youtube_stream_key": "",
    "youtube_client_secret_path": "",
    "youtube_token_path": str(BASE_DIR / "youtube_token.json"),
    "youtube_privacy": "unlisted",
    "youtube_auto_upload": False,
    "facebook_rtmp_url": "rtmps://live-api-s.facebook.com:443/rtmp/",
    "facebook_stream_key": "",
    "ab_facebook_stream_key": "",
    "ean_facebook_stream_key": "",
    "facebook_page_id": "1048749331646945",
    "facebook_access_token": "",
    "facebook_auto_upload": False,
    "custom_rtmp_url": "",
    "custom_rtmp_key": "",
    "custom_destinations": [dict(x) for x in DEFAULT_CUSTOM_SLOTS],
    "ivoox_podcast_title": "Reuniones Bautistas Históricos",
    "ivoox_podcast_author": "Alertness Meetings",
    "ivoox_podcast_email": "",
    "ivoox_podcast_description": "Predicaciones, estudios bíblicos y reuniones.",
    "ivoox_public_base_url": "",
    "ivoox_auto_feed": False,  # privacy-first: host opts in
    "auto_convert_mp4_mp3": True,
}


def _normalize_custom_slots(raw: Any, existing: list[dict[str, Any]] | None = None) -> list[dict[str, Any]]:
    ex_map = {str(x.get("id")): x for x in (existing or []) if isinstance(x, dict)}
    out: list[dict[str, Any]] = []
    src_list = raw if isinstance(raw, list) else []
    for i in range(3):
        cid = f"custom_{i + 1}"
        item = src_list[i] if i < len(src_list) and isinstance(src_list[i], dict) else {}
        prev = ex_map.get(cid, DEFAULT_CUSTOM_SLOTS[i])
        plat = str(item.get("platform") or prev.get("platform") or "youtube").lower()
        if plat not in LIVE_PLATFORMS:
            plat = "youtube"
        new_key = str(item.get("stream_key") if "stream_key" in item else prev.get("stream_key") or "").strip()
        if new_key.startswith("••••"):
            new_key = str(prev.get("stream_key") or "").strip()
        out.append({
            "id": cid,
            "platform": plat,
            "name": str(item.get("name") if "name" in item else prev.get("name") or "").strip()[:80],
            "url": str(item.get("url") if "url" in item else prev.get("url") or "").strip()[:240],
            "rtmp_url": str(item.get("rtmp_url") if "rtmp_url" in item else prev.get("rtmp_url") or "").strip()[:240],
            "stream_key": new_key[:256],
        })
    return out


def load_integrations() -> dict[str, Any]:
    cfg = dict(DEFAULT_INTEGRATIONS)
    cfg["custom_destinations"] = [dict(x) for x in DEFAULT_CUSTOM_SLOTS]
    if INTEGRATIONS_FILE.is_file():
        try:
            saved = json.loads(INTEGRATIONS_FILE.read_text(encoding="utf-8"))
            if isinstance(saved, dict):
                cfg.update(saved)
        except Exception:
            pass
    cfg["custom_destinations"] = _normalize_custom_slots(cfg.get("custom_destinations"))
    if not cfg.get("facebook_access_token"):
        tok = read_dotenv_val("FB_ACCESS_TOKEN")
        if tok:
            cfg["facebook_access_token_from_env"] = True
    return cfg


def save_integrations(patch: dict[str, Any]) -> dict[str, Any]:
    cur = load_integrations()
    cur.pop("facebook_access_token_from_env", None)
    if "youtube_oauth_token_path" in patch and "youtube_token_path" not in patch:
        patch = dict(patch, youtube_token_path=patch["youtube_oauth_token_path"])
    for k in DEFAULT_INTEGRATIONS:
        if k not in patch:
            continue
        if k == "custom_destinations":
            cur["custom_destinations"] = _normalize_custom_slots(patch[k], cur.get("custom_destinations"))
            continue
        if isinstance(patch[k], str) and patch[k].startswith("••••"):
            continue
        cur[k] = patch[k]
    INTEGRATIONS_FILE.write_text(json.dumps(cur, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return load_integrations()


_SECRET_KEYS = (
    "youtube_stream_key",
    "bh_youtube_stream_key",
    "pistolero_youtube_stream_key",
    "facebook_stream_key",
    "ab_facebook_stream_key",
    "ean_facebook_stream_key",
    "facebook_access_token",
    "custom_rtmp_key",
)


def public_integrations_view() -> dict[str, Any]:
    """Strip & mask secret stream keys/tokens when returning settings to browser."""
    cfg = load_integrations()
    out = dict(cfg)
    fb_env = bool(read_dotenv_val("FB_ACCESS_TOKEN"))
    for secret_k in _SECRET_KEYS:
        val = str(out.pop(secret_k, "") or "")
        is_set = bool(val) or (secret_k == "facebook_access_token" and fb_env)
        out[secret_k + "_set"] = is_set
        out[secret_k + "_masked"] = ("••••" + val[-4:]) if len(val) >= 4 else ("••••" if is_set else "")
    masked_custom = []
    for c in cfg.get("custom_destinations", []):
        kval = str(c.get("stream_key") or "")
        masked_custom.append({
            "id": c["id"],
            "platform": c["platform"],
            "name": c["name"],
            "url": c["url"],
            "rtmp_url": c["rtmp_url"],
            "stream_key_set": bool(kval),
            "stream_key_masked": ("••••" + kval[-4:]) if len(kval) >= 4 else ("••••" if kval else ""),
        })
    out["custom_destinations"] = masked_custom
    presets_pub = []
    for p in PRESET_DESTINATIONS:
        item = dict(p)
        kf = p.get("key_field")
        fkf = p.get("fallback_key_field")
        if kf:
            item["key_set"] = bool(out.get(kf + "_set") or (fkf and out.get(fkf + "_set")))
        else:
            item["key_set"] = True
        presets_pub.append(item)
    out["presets"] = presets_pub
    out["youtube_oauth_token_path"] = out.get("youtube_token_path", "")
    out["ffmpeg_path"] = find_ffmpeg() or ""
    out["ffmpeg_ready"] = bool(out["ffmpeg_path"])
    out["facebook_env_token_present"] = fb_env
    return out


class LiveRtmpBridge:
    """Pipes browser MediaRecorder WebM chunks into ffmpeg for simultaneous RTMP/RTMPS broadcast."""

    def __init__(self, targets: list[tuple[str, str]]):
        # targets: [(name, full_rtmp_url), ...]
        self.targets = targets
        self.proc: asyncio.subprocess.Process | None = None
        self.started_at = time.time()
        self.bytes_in = 0
        self.last_err = ""
        self._stderr_task: asyncio.Task | None = None

    async def start(self) -> None:
        ff = find_ffmpeg()
        if not ff:
            raise RuntimeError("ffmpeg not found on Deputy")
        if not self.targets:
            raise RuntimeError("No RTMP destination selected")

        cmd = [
            ff, "-hide_banner", "-loglevel", "warning",
            "-fflags", "+genpts",
            "-i", "pipe:0",
            "-c:v", "libx264", "-preset", "veryfast", "-tune", "zerolatency",
            "-pix_fmt", "yuv420p", "-b:v", "2500k", "-maxrate", "2800k", "-bufsize", "5000k",
            "-g", "60",
            "-c:a", "aac", "-b:a", "128k", "-ar", "44100",
        ]
        if len(self.targets) == 1:
            cmd += ["-f", "flv", self.targets[0][1]]
        else:
            tee_spec = "|".join(f"[f=flv:onfail=ignore]{url}" for _, url in self.targets)
            cmd += ["-map", "0:v?", "-map", "0:a?", "-f", "tee", tee_spec]

        self.proc = await asyncio.create_subprocess_exec(
            *cmd,
            stdin=asyncio.subprocess.PIPE,
            stdout=asyncio.subprocess.DEVNULL,
            stderr=asyncio.subprocess.PIPE,
        )
        self._stderr_task = asyncio.create_task(self._drain_stderr())

    async def _drain_stderr(self) -> None:
        assert self.proc and self.proc.stderr
        while True:
            line = await self.proc.stderr.readline()
            if not line:
                break
            txt = line.decode("utf-8", errors="replace").strip()
            for _n, url in self.targets:  # remove every key/URL BEFORE cutting the line (review 36c87fb)
                key = url.rsplit("/", 1)[-1]
                txt = txt.replace(url, "<rtmp>")
                if len(key) >= 6:
                    txt = txt.replace(key, "<key>")
            if txt:
                self.last_err = txt[-240:]

    async def write(self, chunk: bytes) -> bool:
        if not self.proc or not self.proc.stdin or self.proc.returncode is not None:
            return False
        try:
            self.proc.stdin.write(chunk)
            await self.proc.stdin.drain()
            self.bytes_in += len(chunk)
            return True
        except Exception as exc:
            self.last_err = str(exc)
            return False

    async def stop(self) -> None:
        if self.proc:
            try:
                if self.proc.stdin and not self.proc.stdin.is_closing():
                    self.proc.stdin.close()
                await asyncio.wait_for(self.proc.wait(), timeout=5.0)
            except Exception:
                try:
                    self.proc.kill()
                except Exception:
                    pass
            self.proc = None
        if self._stderr_task:
            self._stderr_task.cancel()


def convert_recording_sync(webm_path: Path) -> dict[str, Any]:
    """Transcode uploaded .webm into YouTube/Facebook .mp4 AND iVoox 192 kbps .mp3."""
    ff = find_ffmpeg()
    res: dict[str, Any] = {"mp4": None, "mp3": None, "error": None}
    if not ff:
        res["error"] = "ffmpeg not found"
        return res
    mp4 = webm_path.with_suffix(".mp4")
    mp3 = webm_path.with_suffix(".mp3")
    try:
        r1 = subprocess.run(
            [
                ff, "-y", "-hide_banner", "-loglevel", "error",
                "-i", str(webm_path),
                "-c:v", "libx264", "-preset", "fast", "-crf", "22", "-pix_fmt", "yuv420p",
                "-c:a", "aac", "-b:a", "192k", "-ar", "44100",
                "-movflags", "+faststart",
                str(mp4),
            ],
            capture_output=True, text=True, timeout=600,
        )
        if r1.returncode == 0 and mp4.is_file() and mp4.stat().st_size > 0:
            res["mp4"] = mp4.name
        else:
            res["error"] = f"mp4: {(r1.stderr or '')[:200]}"

        r2 = subprocess.run(
            [
                ff, "-y", "-hide_banner", "-loglevel", "error",
                "-i", str(webm_path),
                "-vn", "-c:a", "libmp3lame", "-b:a", "192k", "-ar", "44100", "-ac", "1",
                str(mp3),
            ],
            capture_output=True, text=True, timeout=300,
        )
        if r2.returncode == 0 and mp3.is_file() and mp3.stat().st_size > 0:
            res["mp3"] = mp3.name
    except Exception as exc:
        res["error"] = str(exc)
    return res


def upload_to_facebook_sync(video_path: Path, title: str, description: str, cfg: dict[str, Any]) -> dict[str, Any]:
    """Upload MP4 video to Facebook Page via Graph API."""
    import urllib.request
    page_id = str(cfg.get("facebook_page_id") or "").strip()
    token = str(cfg.get("facebook_access_token") or "").strip() or read_dotenv_val("FB_ACCESS_TOKEN")
    if not page_id or not token:
        return {
            "status": "needs_setup",
            "message": "Set Facebook Page ID (and Page Access Token if not in .env) in Settings -> Streaming & Uploads.",
        }
    try:
        import requests
        url = f"https://graph-video.facebook.com/v21.0/{page_id}/videos"
        with video_path.open("rb") as fh:
            resp = requests.post(
                url,
                data={"title": title, "description": description, "access_token": token},
                files={"source": (video_path.name, fh, "video/mp4")},
                timeout=300,
            )
        if resp.status_code == 200:
            vid_id = resp.json().get("id", "")
            return {"status": "uploaded", "id": vid_id, "url": f"https://www.facebook.com/{page_id}/videos/{vid_id}/"}
        return {"status": "error", "message": f"Facebook HTTP {resp.status_code}: {resp.text[:220]}"}
    except Exception as exc:
        return {"status": "error", "message": str(exc)}


def upload_to_youtube_sync(video_path: Path, title: str, description: str, cfg: dict[str, Any]) -> dict[str, Any]:
    """Upload MP4 video to YouTube via YouTube Data API v3 OAuth token if configured."""
    tok_path = Path(str(cfg.get("youtube_token_path") or (BASE_DIR / "youtube_token.json")))
    sec_path = Path(str(cfg.get("youtube_client_secret_path") or ""))
    if not tok_path.is_file():
        return {
            "status": "needs_setup",
            "message": f"YouTube OAuth token not authorized yet. Save Google OAuth client_secret.json path in Settings and run YouTube auth (or use YouTube Studio with the ready MP4: {video_path.name}).",
        }
    try:
        from google.oauth2.credentials import Credentials
        from googleapiclient.discovery import build
        from googleapiclient.http import MediaFileUpload

        creds = Credentials.from_authorized_user_file(str(tok_path), ["https://www.googleapis.com/auth/youtube.upload"])
        yt = build("youtube", "v3", credentials=creds)
        body = {
            "snippet": {"title": title[:100], "description": description[:4800], "categoryId": "22"},
            "status": {"privacyStatus": cfg.get("youtube_privacy", "unlisted")},
        }
        media = MediaFileUpload(str(video_path), mimetype="video/mp4", resumable=True)
        req = yt.videos().insert(part="snippet,status", body=body, media_body=media)
        resp = req.execute()
        vid = resp.get("id", "")
        return {"status": "uploaded", "id": vid, "url": f"https://youtu.be/{vid}"}
    except ImportError:
        return {
            "status": "needs_setup",
            "message": "Install google-api-python-client & google-auth-oauthlib, or upload the ready MP4 directly to YouTube Studio.",
        }
    except Exception as exc:
        return {"status": "error", "message": str(exc)}


def build_ivoox_rss(recordings: list[dict[str, Any]], base_url: str, cfg: dict[str, Any]) -> str:
    """Generate a valid iVoox-compatible RSS 2.0 + iTunes podcast feed of all published MP3 recordings."""
    pub_base = (cfg.get("ivoox_podcast_public_url") or cfg.get("ivoox_public_base_url") or base_url).rstrip("/")
    title = xml_esc(cfg.get("ivoox_podcast_title") or "Reuniones Bautistas Históricos")
    author = xml_esc(cfg.get("ivoox_podcast_author") or "Dr. John M. Cobin")
    email_addr = xml_esc(cfg.get("ivoox_podcast_email") or read_dotenv_val("MEETINGS_PODCAST_EMAIL") or "contact@example.com")
    desc = xml_esc(cfg.get("ivoox_podcast_description") or "Reuniones y predicaciones.")
    items_xml = []
    for rec in recordings:
        mp3_name = rec.get("mp3")
        if not mp3_name or not rec.get("ivooxPublished", True):
            continue
        mp3_file = RECORDINGS_DIR / mp3_name
        if not mp3_file.is_file():
            continue
        size = mp3_file.stat().st_size
        ts = rec.get("createdAt", int(time.time() * 1000)) / 1000.0
        pub_date = email.utils.formatdate(ts, usegmt=True)
        enc_url = xml_esc(f"{pub_base}/recordings/{urllib.parse.quote(mp3_name)}")
        ep_title = xml_esc(rec.get("title") or mp3_name)
        ep_desc = xml_esc(rec.get("description") or f"Grabación: {rec.get('title', '')} ({rec.get('roomCode', '')})")
        guid = xml_esc(rec.get("id") or mp3_name)
        items_xml.append(
            f"    <item>\n"
            f"      <title>{ep_title}</title>\n"
            f"      <description>{ep_desc}</description>\n"
            f"      <guid isPermaLink=\"false\">{guid}</guid>\n"
            f"      <pubDate>{pub_date}</pubDate>\n"
            f"      <enclosure url=\"{enc_url}\" length=\"{size}\" type=\"audio/mpeg\"/>\n"
            f"    </item>"
        )
    return (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<rss version="2.0" xmlns:itunes="http://www.itunes.com/dtds/podcast-1.0.dtd">\n'
        "  <channel>\n"
        f"    <title>{title}</title>\n"
        f"    <link>{xml_esc(pub_base)}/?brand=bh</link>\n"
        f"    <description>{desc}</description>\n"
        "    <language>es</language>\n"
        f"    <itunes:author>{author}</itunes:author>\n"
        f"    <itunes:owner><itunes:name>{author}</itunes:name><itunes:email>{email_addr}</itunes:email></itunes:owner>\n"
        + "\n".join(items_xml)
        + "\n  </channel>\n</rss>\n"
    )
