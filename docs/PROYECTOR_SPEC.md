# Proyector (v2.5): a worship projector built into the meetings app

**Origin.** On 30 Nov 2026 John ordered: "clone [VideoPsalm] and make an integrated copy that will fit directly into
our BH meeting software."

**Finding.** VideoPsalm is free "mission-ware" (videopsalm.org, © 2011-2026). Its source code, license and file
format are not published; only Windows installers are offered. There is no code to copy. We therefore build OUR OWN
module, with:
- the same class of features: songs, Bible, order of service, images/PDF, one-tap projection;
- our own code, UI and name;
- importers for VideoPsalm's songbooks and the open formats (OpenLyrics, OpenSong, plain text). Valentín keeps
  his songs and his workflow.

**Design rule (Valentín, 30 Nov).** Small PCs and weak internet must keep working, including during Go Live.

## What it does

1. **Per-site library.** Lives in `DATA_DIR/library/<brand>/library.json` plus media files.
   - Host and co-hosts can add to it and edit it. Everyone in the room can see what is projected.
   - Item kinds:
     - `song`: title, author, number, and ordered sections. Each section has a label such as V1, C or B, and text.
     - `text`: a title and body (announcements, sermon points).
     - `greek`: Greek/Hebrew card with the original text, transliteration and translation. Per John, these are also
       published as a JSON on the BH site, `/proyector/griego.json`, and the library can import that URL.
     - `image`: an uploaded PNG/JPG/WEBP.
     - `pdf`: rendered to page images on upload.
     - `html`: rendered to page images on upload.
2. **Bible (John, 30 Nov 17:4x).**
   - Versions:
     - Default is **RVR1960**.
     - The host can switch any chosen verse to **RV1909**. The choice is per verse and saved in the agenda.
     - English is **NKJV** (John, 30 Nov).
     - BH is a Spanish ministry, so BH defaults to RVR1960 and the RV1909 per-verse switch is BH's. The English
       sites (AAI, AB) default to NKJV. Either version can still be picked by hand on any site.
   - Text is fetched one CHAPTER at a time, on demand, and cached on the server in `DATA_DIR/bible_cache`.
     - RVR1960 and NKJV come from bolls.life, with tags stripped and spaces collapsed. Both were checked on
       30 Nov (Juan 3:16 and John 3:16).
     - RV1909 comes from getbible.net ('valera', CrossWire).
     - No full Bible is bundled in the repo.
   - Lookup by reference, e.g. 'Juan 3:16-18', 'Jn 3.16', '1 Co 1:18-25' or 'John 3:16'.
   - A passage projects verse by verse or as a block.
3. **Order of service (agenda).**
   - Host and co-hosts prepare it before the meeting, for a scheduled meeting or the main room, or in the meeting.
   - It is an ordered list of library items and Bible references, saved with the meeting and loaded on entry.
4. **Projection.**
   - One tap shows an item (a song section, a verse, a card) to EVERYONE as TEXT over the room socket, about 1 KB.
     Each browser draws it (large type, dark background, BH colours).
   - Images and PDF pages are fetched once per viewer from the server.
   - No screen share and no extra video stream.
   - Keys: Next/Prev section (→ ←, PgDn/PgUp), Black screen (B), Clear (Esc).
5. **Go Live.** The projected item is drawn into the broadcast canvas as a lower third (lyrics) or a full frame
   (a card or image). It is drawn on the host's canvas with text only; no extra upload.
6. **Import.**
   - VideoPsalm songbook: format to be confirmed from Valentín's sample (due 30 Nov 21:00).
   - OpenLyrics XML, OpenSong XML.
   - Plain text: blank line = new section; a line like "Coro:" or "Estrofa 2" = label.

## Build order

1. Server: library store and API (list/get for room members; add/edit/delete for moderators), size caps, per-site
   isolation, tests.
2. Client: Proyector panel (Library | Bible | Agenda), the projection renderer, keyboard control, tests (headless
   phone + desktop).
3. Importers: plain text, OpenLyrics, OpenSong, then VideoPsalm once the sample arrives.
4. Bible data (RV1909 + KJV) after the source check.
5. Go Live drawing.
6. Cold review by a separate reviewer, CI green, then a roll in an empty-room window (rule: never within 30 min of a
   meeting).

## Where it shows (John, 30 Nov 17:4x)

We are an online church first. The projection appears on the HOST's meeting screen (the main stage), and everyone in
the meeting sees it during the sermon. A separate full-screen projector page for a physical room is OPTIONAL and can
come later.

## Not doing

- Copying VideoPsalm's code, name, look or files.
- Second-monitor output for a physical projector. That can come later: a `/proyector/<room>` page opened full screen
  on a second screen.
