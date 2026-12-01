# Reuniones Bautistas Históricos / Alertness Meetings

Self-hosted, dual-brand WebRTC video-conferencing and live broadcast studio built with Python 3.12 (`aiohttp`) and vanilla HTML/CSS/JavaScript.

Two selectable brands in one server:
1. **`Reuniones Bautistas Históricos` (Spanish):** `http://localhost:8765/?brand=bh` (or `/bh`)
2. **`Alertness Meetings` (English):** `http://localhost:8765/?brand=alertness` (or `/alertness`)

## Features
- **Zoom-style Workplace & In-Call UI:** 4-tile home launcher, pre-join camera/mic/background preview, live clock, active rooms, Gallery vs. Speaker/Spotlight view, Push-to-Talk (`Space`), Reactions & Raise Hand, Everyone & Member-to-Member Direct-Message Chat (with Host/Co-Host chat policies and Save Chat `.txt`), and live **Rename Participant** (self-rename and Host/Co-Host rename).
- **Zoom Screen Sharing with Top-Scrolling Video Strip:** Dual-stream WebRTC screen sharing keeps the presenter's webcam live alongside participants scrolling horizontally along the **top** while the shared screen fills the main stage below, with Host/Co-Host screen-share permissions and remote Stop Share.
- **Real-Time Collaborative Whiteboard:** Opens on the main stage beneath the top scrolling video strip with Pen, Highlighter, Line, Arrow, Rectangle, Circle, Text, Eraser, Laser Pointer, colors, widths, Undo, Clear Mine / Clear All, Light/Dark board, PNG export, Host/Co-Host drawing permissions, and live capture into recordings & broadcasts.
- **Host & Co-Host Designation + Full Zoom Controls:** Built-in **Host Admin Login** (`MEETINGS_ADMIN_PASSWORD`), Make/Remove Co-Host, Transfer Host (retaining Co-Host), Reclaim Host, per-meeting **Admit Directly** vs. **Waiting Room** (Admit / Admit All / Deny for Host & Co-Hosts), Lock Room, Passcode, Mute / Ask to Unmute / Mute All / Mute Upon Entry, Stop Participant Video, Spotlight for Everyone, Lower Hands, Kick, and End for All.
- **Real-Time Virtual Backgrounds:** None, Soft Blur, Strong Blur, BH Sanctuary, Alertness Study, Deep Navy, and custom image upload applied live to the outgoing WebRTC track (`canvas.captureStream` + `replaceTrack`).
- **One-Time & Fixed Recurring Scheduler:** Weekly (chosen weekdays), daily, monthly, and one-time schedules persisted in `meetings_db.json` with permanent room codes, copyable ES/EN invites, and `.ics` calendar export.
- **Recording & Multi-Platform Publishing (`ffmpeg`):**
  - Start / Pause / Resume / Stop recording → automatic server-side conversion to **HD MP4 (H.264/AAC)** and **192 kbps MP3**.
  - **Live RTMP/RTMPS Simulcast (`Go Live`):** stream simultaneously to **YouTube Live**, **Facebook Live**, and/or Custom RTMP.
  - **iVoox Podcast Auto-Feed:** live RSS 2.0 + iTunes XML feed at `/feed/ivoox.xml`.
  - **YouTube & Facebook Auto-Upload:** post-recording upload workers for Facebook Graph API v21.0 and YouTube Data API v3 (OAuth).
- **Live Subtitles with Translation (v2.4):** each person picks a reading language (19: EN ES IT PT FR BN HI UR ML KO YO SW LN AM AF ID VI AR FA) in the lobby or the in-call Subtitles menu; the speaker's language is detected automatically. Speech goes to Cloudflare Workers AI (Whisper large-v3-turbo, then Llama 4 Scout for translation) only while subtitles are on and the mic is open; a daily neuron ceiling keeps cost at or near the free allowance. Shown only when `MEETINGS_AI_TOKEN` is verified.
- **Co-Hosts with Full Host Powers (v2.4):** co-hosts can Go Live with the saved channels, upload recordings, make/remove co-hosts and end the meeting for all. A leaving host can hand the meeting to any participant; if the host drops, the first co-host takes over.
- **IP Cameras (v2.6):** the host adds fixed cameras (RTSP/HTTP: Tapo, Hikvision, Dahua ...) under Live & Uploads; host and co-hosts watch them live in the meeting (Cameras button) and can show one to everyone through the screen-share path. The stream address and its password stay on the server (`cameras.json` in the data folder); browsers get short-lived tickets. One ffmpeg per watched camera, stopped when nobody watches. Cameras are on only for the brands in `MEETINGS_CAMERA_BRANDS` (default `alertness`; never on the BH site).
- **Installable Phone & Desktop App:** Brand-aware PWA (`/manifest.webmanifest` + `/sw.js`) for Android/iOS/Desktop plus downloadable Windows, macOS, and Linux app launchers (`/download/{windows|mac|linux}`).

## Quick Start

```bash
pip install -r requirements.txt
cp .env.example .env
# Edit .env and set MEETINGS_ADMIN_PASSWORD
python server.py
```

Open:
- Spanish (Bautistas Históricos): `http://localhost:8765/?brand=bh`
- English (Alertness Meetings): `http://localhost:8765/?brand=alertness`

On Windows, you can also double-click `Start_Reuniones_BH.cmd` or `Start_Alertness_Meetings.cmd`. For external HTTPS access during testing (only **after** setting a strong `MEETINGS_ADMIN_PASSWORD` in `.env`), run `Start_Public_Tunnel.cmd` (requires `cloudflared`).

## Docker / VPS Deployment

```bash
cp .env.example .env
# Set a strong MEETINGS_ADMIN_PASSWORD in .env
docker compose up -d --build
```

Put Caddy, Nginx, or Cloudflare Tunnel in front of port `8765` for HTTPS. For large meetings (more than ~6–8 simultaneous cameras) or strict corporate/mobile NATs, add a TURN relay and offload recordings/MP3s to object storage (such as Cloudflare R2).

## Configuration (Environment Variables)
See `.env.example` for all supported variables:
- `MEETINGS_HOST` (default `127.0.0.1`)
- `MEETINGS_HTTP_PORT` (default `8765`)
- `MEETINGS_HTTPS_PORT` (default `8766`, started automatically when bound to a non-loopback address or when `MEETINGS_ENABLE_LAN_HTTPS=1`)
- `MEETINGS_ADMIN_PASSWORD` (required for Host Login; auto-generated into `.admin_secret` if unset)
- `MEETINGS_SESSION_SECRET` (optional stable cookie signing secret)
- `MEETINGS_TRUST_PROXY` (`1` only behind your own reverse proxy; default `0`)
- `FFMPEG_PATH` (optional explicit path to `ffmpeg`)
- `MEETINGS_PODCAST_EMAIL` (contact email for `/feed/ivoox.xml`)
- `FB_ACCESS_TOKEN` (optional fallback token for Facebook Page video uploads)
- `MEETINGS_HOST_BRANDS` (domain -> brand map, e.g. `meet.example.com:alertness`)
- `MEETINGS_TURN_KEY_ID` / `MEETINGS_TURN_KEY_TOKEN` (Cloudflare Realtime TURN for phones on mobile data)
- `MEETINGS_AI_ACCOUNT_ID` / `MEETINGS_AI_TOKEN` (Cloudflare Workers AI for live subtitles; token needs Account > Workers AI > Edit)
- `MEETINGS_CAPTION_DAILY_NEURONS` (subtitle cost ceiling per day, default 20000; 10,000/day are free)

## Running a copy for another company

See [docs/NEW_COMPANY_SETUP.md](docs/NEW_COMPANY_SETUP.md): own domain, own Cloudflare tunnel, rebranded `alertness` brand, separate data folder and keys.

## Use it from Claude

This repository also contains a Claude plugin (`claude-plugin/`) that lets Claude open rooms, schedule meetings and write invitations on your own server:

```
/plugin marketplace add osorno777/alertness-meetings
/plugin install alertness-meetings@alertness-meetings
```

See [claude-plugin/README.md](claude-plugin/README.md) and [PRIVACY.md](PRIVACY.md).

## Tests

```bash
python tests/test_smoke.py
```

## License
MIT License — see `LICENSE` and `THIRD_PARTY_NOTICES.md`.
