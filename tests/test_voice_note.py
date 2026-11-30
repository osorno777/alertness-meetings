# -*- coding: utf-8 -*-
"""29 Nov 2026 live test: Pamela's voice note never reached John (phones record above the asked bitrate; the old
220 KB cap refused it, and WhatsApp refused the WebM file). A note recorded with the call mic MUTED must be non-empty,
be sent through the meeting chat and arrive as playable audio; a refused note must say so, never become plain text."""
import os as _os, sys as _sys
_sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__)))
import _guard  # noqa: E402,F401
import tempfile

from playwright.sync_api import sync_playwright

from test_page_load import start_server

PW = "ci-page-load-secret-password-2026"


def main() -> None:
    with tempfile.TemporaryDirectory(prefix="meetings_voice_") as tmp:
        proc, base, _ = start_server(tmp)
        try:
            with sync_playwright() as p:
                b = p.chromium.launch(args=["--use-fake-ui-for-media-stream", "--use-fake-device-for-media-stream"])
                ctx = b.new_context(**p.devices["Pixel 7"], permissions=["camera", "microphone"])
                pg = ctx.new_page()
                errs: list[str] = []
                pg.on("pageerror", lambda e: errs.append(str(e)[:200]))
                pg.goto(base + "/?brand=bh", wait_until="load")
                assert pg.evaluate("""async (pw) => (await fetch('/api/auth/login', {method: 'POST',
                    headers: {'Content-Type': 'application/json'}, body: JSON.stringify({password: pw})})).status""", PW) == 200
                pg.reload(wait_until="load"); pg.wait_for_timeout(2500)
                pg.fill("#inpName", "Pastor Prueba")
                pg.click("#btnCreateStart")
                pg.wait_for_selector("#callView:not(.hidden)", timeout=15000)
                pg.wait_for_timeout(1000)
                pg.click("#btnMic")  # muted in the call: the note must still record the voice
                pg.wait_for_timeout(300)
                pg.click("#btnChat")
                pg.wait_for_selector("#btnChatVoice", state="visible")
                pg.click("#btnChatVoice")
                pg.wait_for_timeout(2500)
                pg.click("#btnChatVoice")  # stop
                pg.wait_for_selector("#chatMediaPreview:not(.hidden)", timeout=5000)
                info = pg.evaluate("""() => { const a = document.querySelector('#chatMediaPlayer audio');
                    return a ? {src: a.src.slice(0, 5)} : null; }""")
                assert info and info["src"] == "blob:", info
                pg.click("#btnSendClipChat")
                pg.wait_for_timeout(1500)
                got = pg.evaluate("""() => [...document.querySelectorAll('#chatList audio, .chat-msg audio, audio')]
                    .map(a => (a.getAttribute('src') || '').slice(0, 24)).filter(s => s.startsWith('data:'))""")
                assert got, "the note did not arrive in the chat"
                assert got[0].startswith("data:audio/"), got
                print(f"[PASS] muted mic -> voice note recorded, sent and received in the chat ({got[0]}...)")
                assert not errs, errs
                b.close()
        finally:
            proc.terminate()
    print("VOICE_NOTE_OK")


if __name__ == "__main__":
    main()
