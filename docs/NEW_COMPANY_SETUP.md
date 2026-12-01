# Running your own copy for another company

This guide sets up a separate copy of the meetings app for another company on its own
Windows computer, starting from the **Alertness AI** brand (`alertness`). The two copies
share no data, passwords, keys or domain.

Approximate time: 1–2 hours. Cost: zero, apart from the company's own domain. Cloudflare
Tunnel, TURN within the free allowance and Workers AI within 10,000 neurons a day are all
free.

## 0. What you need

- Windows 10 or 11, Python 3.12, Git, and `ffmpeg` on PATH (`winget install Gyan.FFmpeg`).
- `cloudflared`: `winget install Cloudflare.cloudflared`.
- A domain the company controls, added to **its own** Cloudflare account, for example
  `meet.example.com`.
- The company's logo as a square PNG (512×512 and 192×192).

## 1. Get the code

```bat
cd C:\
git clone https://github.com/osorno777/alertness-meetings.git meetings_<company>
cd meetings_<company>
py -3.12 -m pip install -r requirements.txt
```

Keep the code folder and the data folder separate. Data such as `meetings_db.json`,
`.admin_secret` and recordings lives in `MEETINGS_DATA_DIR`, so you can update the code with
`git pull` without touching meetings.

## 2. Rebrand the `alertness` brand

Make all of these changes in one commit on a branch of your own (for example
`company-<name>`):

| File | What to change |
|---|---|
| `static/app.js`, `BRANDS.alertness` | `title`, `sub`, `defaultRoomTitle`, `schedulePlaceholder`, `codePlaceholder`, `crest`, `theme` (header colour), and `icon` / `crestImg` set to the new PNG paths |
| `static/icon-aai-192.png`, `static/icon-aai-512.png` | Replace with the company's logo, keeping the file names; or add new files and point `icon`/`crestImg` at them |
| `server.py`, `handle_manifest` (search `"short_name": "Alertness"`) | App name, short name and description shown when the app is installed on a phone or PC |
| `server.py`, `_DEFAULT_HOST_BRANDS` | Optional; the `.env` setting in step 3 already overrides it |
| `static/index.html` | Search for `Alertness` (about 12 places: page title, footer, download text) |

Afterwards, run `python tests/test_smoke.py` and `python tests/test_page_load.py`. Both must
print OK.

Leave the `bh` and `ab` brands in the code. Nobody reaches them unless a domain is mapped
to them in step 3.

## 3. `.env` (in the code folder; never commit it)

Copy `.env.example` to `.env`, then set:

```ini
MEETINGS_HOST=127.0.0.1
MEETINGS_HTTP_PORT=8765          # use another port (e.g. 8775) if this PC already runs a copy
MEETINGS_ADMIN_PASSWORD=<long, unique host password for this company>
MEETINGS_SESSION_SECRET=<64 random hex characters>
MEETINGS_TRUST_PROXY=1           # required behind Cloudflare Tunnel
MEETINGS_HOST_BRANDS=meet.example.com:alertness
MEETINGS_GUEST_PASSWORD_AAI=     # optional guest entry password
MEETINGS_PODCAST_EMAIL=<the company's podcast contact address>

# Phones on mobile data (Cloudflare Realtime TURN, from the company's Cloudflare account)
MEETINGS_TURN_KEY_ID=
MEETINGS_TURN_KEY_TOKEN=

# Live subtitles + translation (Cloudflare Workers AI, from the company's account)
MEETINGS_AI_ACCOUNT_ID=<Cloudflare account id>
MEETINGS_AI_TOKEN=<custom API token: Account > Workers AI > Edit; no zone permissions needed>
MEETINGS_CAPTION_DAILY_NEURONS=20000   # daily ceiling; 10,000/day are free
```

Generate the random values with
`python -c "import secrets;print(secrets.token_hex(32))"`. Never reuse another company's
passwords or tokens.

The server checks the Workers AI token every minute. Subtitles appear in the app only when
the token works: `/api/health` then shows `"captions": true`.

## 4. Run the server as a service

Create a `run_meetings.cmd` file:

```bat
@echo off
set ANTHROPIC_API_KEY=
set MEETINGS_DATA_DIR=C:\meetings_<company>_data
cd /d C:\meetings_<company>
"%LOCALAPPDATA%\Programs\Python\Python312\pythonw.exe" -X utf8 server.py >> C:\meetings_<company>_data\server.log 2>&1
```

Register it as a Scheduled Task that runs at log-on and restarts on failure. Then open
`http://127.0.0.1:<port>/api/health`; it must answer `"ok": true`.

## 5. Public HTTPS address (Cloudflare named tunnel)

```bat
cloudflared tunnel login                       (choose the company's domain)
cloudflared tunnel create <company>-meetings
cloudflared tunnel route dns <company>-meetings meet.example.com
```

Create a `cloudflared_<company>.yml` file:

```yaml
tunnel: <TUNNEL-ID>
credentials-file: C:\Users\<user>\.cloudflared\<TUNNEL-ID>.json
no-autoupdate: true
ingress:
  - hostname: meet.example.com
    service: http://127.0.0.1:<port>
  - service: http_status:404
```

Run it with
`cloudflared tunnel --config C:\path\cloudflared_<company>.yml run`, also registered as a
Scheduled Task.

**Always pass `--config`.** Without it, `cloudflared` reads `~/.cloudflared/config.yml`,
which may belong to a different tunnel on the same PC.

To stop public access, end that one cloudflared process. The site then answers with
Cloudflare error 1033.

## 6. First checks

1. Open `https://meet.example.com`. It should show the new name, logo and colour.
2. Log in as host and start a test room, for example `prueba-test`, rather than the main
   room.
3. From a phone on mobile data, join the test room. Audio and video must work through TURN.
4. Open the Subtitles menu, pick a language and speak. The translated line should appear.
5. Optional: under **En Vivo y Subidas**, paste the company's YouTube or Facebook stream
   key once, then Go Live from the test room.

## 6b. IP cameras (optional)

Cameras are on only for the brands listed in `MEETINGS_CAMERA_BRANDS` in `.env` (default `alertness`, which is
the brand your company's copy is built on, so nothing to change). They never show on the BH site.

Log in as host, open **Live & Uploads**, and in **IP Cameras** add each camera by name and RTSP address
(e.g. `rtsp://user:password@192.168.1.20:554/stream1`). The camera must be reachable from THIS computer (same
network). Never open a router port for it. The address stays in `cameras.json` in the data folder; back it up with
`meetings_db.json`.

## 7. Updating later

```bat
cd C:\meetings_<company>
git fetch origin
git merge origin/main        (keep the rebrand commit; resolve app.js/index.html conflicts by keeping your names)
python tests/test_smoke.py
```

Restart only when no meeting is running: `/api/health` should show `"activeRooms": 0`.
Before each update, back up `meetings_db.json` from the data folder.

## Never

- Commit `.env`, `.admin_secret`, tunnel credentials (`*.json` in `.cloudflared`) or
  stream keys.
- Point two copies at the same data folder or the same port.
- Run tests in the data folder.
