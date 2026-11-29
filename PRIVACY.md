# Privacy

Alertness Meetings / Reuniones Bautistas Históricos is **self-hosted** software. Whoever runs a server controls its data. The authors (John M. Cobin / Alertness AI Consulting Services) receive nothing from it: no telemetry, no analytics, no accounts.

## The meetings server
- **Video, audio and screen sharing** go directly between participants' browsers (WebRTC, encrypted with DTLS-SRTP). They pass through the server only when the host records or goes live, as described below. Browsers use Google's public STUN servers only to discover their network address.
- **Names and chat** are kept in the server's memory during a meeting and discarded when the room closes. No e-mail addresses are collected from participants.
- **Schedules** (title, time, room code, optional passcode, notes) are stored on the host's server in `meetings_db.json`.
- **Recordings** exist only when the host presses Record. They are stored on the host's server until the host deletes them. They are sent to YouTube, Facebook or a podcast feed only when the host chooses to publish them, under those services' own terms.
- **Virtual backgrounds** download a segmentation model from the jsDelivr CDN in the participant's browser; the video itself is not sent there.
- Participants' browsers remember their own display name and chosen background in local storage.

## The Claude plugin (`claude-plugin/`)
- The plugin's MCP server runs on the user's own computer and talks **only** to the meetings server the user names in its settings (`MEETINGS_URL`), using the host password the user provides (stored by Claude as a sensitive setting).
- It reads live room counts, schedules and the recordings list, and can create rooms and create or delete schedules. It never starts a live stream, publishes a recording or changes streaming settings.
- What Claude sees from these tools is handled under Anthropic's own terms and privacy policy.

## Children
Hosts who invite minors (for example, to a church service) are responsible for obtaining any parental consent their law requires. The software has no accounts and collects no ages.

Questions: https://github.com/osorno777/alertness-meetings/issues
