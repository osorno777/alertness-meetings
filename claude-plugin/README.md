# Alertness Meetings: Claude plugin

Run your own self-hosted **Alertness Meetings / Reuniones Bautistas Históricos** server from Claude: open a room now, schedule one-time or recurring meetings (a Sunday service, a weekly Bible study, a class), list live rooms and schedules, and write invitations in English or Spanish.

## Requirements
- A running meetings server (see the [main README](../README.md): `python server.py` or `docker compose up -d`).
- Python 3.9+ available as `python3` on the computer where Claude runs. The plugin's MCP server uses the standard library only; there is nothing to install. On Windows, the Microsoft Store's Python provides `python3`.

## Install
```
/plugin marketplace add osorno777/alertness-meetings
/plugin install alertness-meetings@alertness-meetings
```
When you enable it, Claude asks for:
- **Meetings server URL**: default `http://127.0.0.1:8765`.
- **Host password**: your server's `MEETINGS_ADMIN_PASSWORD` (or the generated one in `.admin_secret`). Stored as a sensitive setting.

## Tools
| Tool | What it does |
|---|---|
| `meetings_status` | Server up? Version, live rooms, participants |
| `list_active_rooms` | Live rooms with join links |
| `create_meeting_room` | Open a room now; returns the join link |
| `list_schedules` | Scheduled meetings with join and `.ics` links |
| `schedule_meeting` | One-time, daily, weekly or monthly meeting |
| `delete_schedule` | Delete one schedule (asks first) |
| `list_recordings` | Recordings and podcast-feed status (read-only) |

The plugin never starts a live stream, publishes a recording, or changes YouTube, Facebook or podcast settings. Do those in the browser after Host Login.

## Privacy
See [PRIVACY.md](../PRIVACY.md). The MCP server talks only to the server URL you set.

License: MIT.
