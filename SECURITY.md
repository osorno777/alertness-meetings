# Security Policy & Deployment Notes

## Authentication Model
- **Host Admin Login:** Creating rooms (`POST /api/rooms`), modifying or deleting schedules (`POST`/`DELETE /api/schedules`), accessing or publishing recordings (`/api/recordings`, `/recordings/*`), and viewing or editing streaming/upload credentials (`/api/integrations`) require an authenticated **Host session** (`POST /api/auth/login` using `MEETINGS_ADMIN_PASSWORD`, verified via `secrets.compare_digest` and persisted in an `HttpOnly; SameSite=Lax` HMAC-signed cookie, or via `Authorization: Bearer <password>` for API callers).
- **Meeting Guests:** Guests joining a live meeting via shared room link (`/?room=...`) do not need an account. Hosts can require a room passcode, enable the **Waiting Room**, lock the room, mute or remove attendees, and end the meeting for all.
- **Public Podcast Feed:** Only recordings marked `ivooxPublished=true` have their `.mp3` files served publicly for `/feed/ivoox.xml`. A recording is marked when the host publishes it to the feed, or automatically if the host turns on *auto-feed* (`ivoox_auto_feed`, **off by default**). Raw `.webm` and `.mp4` files always require Host authentication.

## Safe Defaults
- `MEETINGS_HOST` defaults to `127.0.0.1` (localhost only). Set `MEETINGS_HOST=0.0.0.0` only on a trusted LAN or behind a TLS-terminating reverse proxy (Caddy, Nginx, Cloudflare Tunnel) with a strong `MEETINGS_ADMIN_PASSWORD` in `.env`.
- `MEETINGS_TRUST_PROXY` defaults to `0`: `X-Forwarded-For`, `X-Forwarded-Host` and `X-Forwarded-Proto` are ignored unless you set it to `1` behind your own reverse proxy. Wrong passwords (login form or `Bearer`) are limited to 10 a minute per address.
- If `MEETINGS_ADMIN_PASSWORD` is omitted, or still set to the `.env.example` placeholder, the server generates a cryptographically random password on first boot, stores it in gitignored `.admin_secret`, and logs the path once on startup.
- Never commit `.env`, `.admin_secret`, `certs/`, `integrations.json`, `youtube_token.json`, or `meetings_db.json`.

## Production Deployment Checklist
1. Deploy behind real HTTPS (Caddy, Nginx + Let's Encrypt, or Cloudflare Tunnel) — never expose plain HTTP to the internet.
2. Configure a TURN relay (e.g., coturn) for participants behind strict symmetric corporate/mobile NATs.
3. Store recordings on object storage (e.g., Cloudflare R2) rather than limited shared hosting.
4. Before admitting minors or publishing publicly, publish a Privacy Policy covering family/minor participation and recording consent.

## Reporting Issues
Do not open public issues containing live credentials, stream keys, or private room links. Report security issues privately through GitHub's **Report a vulnerability** button on this repository's Security tab (https://github.com/osorno777/alertness-meetings/security/advisories/new).
