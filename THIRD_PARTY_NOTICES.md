# Third-Party Notices

This repository contains original Python, HTML, CSS, and JavaScript source code under the MIT License (`LICENSE`). It is **not** derived from Jitsi, LiveKit, mediasoup, Janus, or BigBlueButton.

## Python Runtime Dependencies (installed separately via `requirements.txt`)
- **aiohttp** — Apache License 2.0
- **cryptography** — Apache License 2.0 OR BSD-3-Clause
- **Pillow** — MIT-CMU License
- **requests** — Apache License 2.0
- *(Optional)* **google-api-python-client** / **google-auth-oauthlib** — Apache License 2.0

## Client-Side Optional CDN Component
- **@mediapipe/selfie_segmentation** — Apache License 2.0 (loaded dynamically from jsDelivr only when Virtual Backgrounds are enabled; offline canvas fallback included).

## External Subprocess Tools (NOT bundled in this repository)
- **FFmpeg** (`ffmpeg`) — invoked externally via subprocess for live RTMP/RTMPS broadcast and post-recording MP4/MP3 transcoding. Prebuilt FFmpeg binaries (e.g., Gyan full builds) may be licensed under **GPLv3** (`--enable-gpl --enable-version3`). Do not bundle a GPL FFmpeg binary inside a proprietary distribution without meeting GPLv3 terms (or use an LGPL build).
- **cloudflared** — Apache License 2.0 (optional external tunnel invoked by `Start_Public_Tunnel.cmd`).
