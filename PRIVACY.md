# Privacy

Alertness Meetings / Reuniones Bautistas Históricos is **self-hosted** software. Whoever runs a server controls its data. The authors (John M. Cobin / Alertness AI Consulting Services) receive nothing from it: no telemetry, no analytics, no accounts.

## The meetings server
- **Video, audio and screen sharing** go directly between participants' browsers (WebRTC, encrypted with DTLS-SRTP). They pass through the server only when the host records or goes live, as described below. Browsers use Google's public STUN servers only to discover their network address.
- **Names, chat, and whiteboard strokes** are kept only in the server's memory, never written to disk, and are cleared immediately when the last participant leaves, the host ends the meeting for all, or the server restarts. No e-mail addresses are collected from participants.
- **Schedules** (title, time, room code, optional passcode, notes) are stored on the host's server in `meetings_db.json`.
- **Recordings** exist only when the host presses Record, or when the host has turned on *auto-record* for a scheduled meeting. They are stored on the host's server until the host deletes them, and only a signed-in host can download them. A recording's MP3 becomes public on the server's podcast feed (`/feed/ivoox.xml`) only when the host publishes it to the feed, or has turned on the *auto-feed* setting (off by default). Recordings go to YouTube or Facebook only when the host publishes them there, under those services' own terms.
- **Virtual backgrounds** download a segmentation library from the jsDelivr CDN (cdn.jsdelivr.net) and the model file from Google's model storage (storage.googleapis.com) in the participant's browser, so those services see the participant's IP address; the video itself is processed in the browser and is not sent to them.
- Participants' browsers keep their own display name, last brand and any custom background image in local storage on their device.

## The Claude plugin (`claude-plugin/`)
- The plugin's MCP server runs on the user's own computer and talks **only** to the meetings server the user names in its settings (`MEETINGS_URL`), using the host password the user provides (stored by Claude as a sensitive setting).
- It reads live room counts, schedules and the recordings list, and can create rooms and create or delete schedules. It never starts a live stream, publishes a recording or changes streaming settings.
- What Claude sees from these tools is handled under Anthropic's own terms and privacy policy.

## Children
Hosts who invite minors (for example, to a church service) are responsible for obtaining any parental consent their law requires. The software has no accounts and collects no ages.

Questions: https://github.com/osorno777/alertness-meetings/issues
