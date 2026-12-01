# -*- coding: utf-8 -*-
"""v2.4 in a real (headless) browser, against a local FAKE Workers AI:
1. A host on a phone picks 'বাংলা' in the in-call Subtitles menu; the microphone (Chrome's fake beeping device) is ON:
   the page cuts phrases, posts them, and shows the Bengali line in the caption bar.
2. The Go Live window can always be closed (sticky Close / ✕ in view after scrolling), on a phone too.
3. The language list holds all 17 languages John named."""
import os as _os, sys as _sys
_sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__)))
import _guard  # noqa: E402,F401
import asyncio
import math
import os
import struct
import wave
import tempfile
import threading

from aiohttp import web


async def _ok_models(request):  # the server's start-up token check (read-only)
    return web.json_response({"success": True, "result": []})
from playwright.sync_api import sync_playwright

PW = "ci-page-load-secret-password-2026"
CALLS: list[str] = []
CONSOLE: list[str] = []


def fake_ai_thread() -> int:
    """Fake Cloudflare Workers AI on a free port (its own thread + event loop)."""
    ready: dict = {}

    async def runner_main() -> None:
        async def run(request: web.Request) -> web.Response:
            model = request.match_info["model"]
            CALLS.append(model)
            body = {} if "nova" in model else await request.json()
            if "nova" in model:
                return web.json_response({"result": {"results": {"channels": [{"alternatives": [{"transcript": "Bienvenidos hermanos",
                                          "languages": ["es"], "words": [{"word": "bienvenidos", "language": "es"}]}]}]}}})
            if "whisper" in model:
                return web.json_response({"result": {"text": "Bienvenidos hermanos", "transcription_info": {"language": "es"}}})
            if "messages" in body:
                bn = "into Bengali" in body["messages"][0]["content"]
                return web.json_response({"result": {"response": "স্বাগতম ভাইয়েরা" if bn else body["messages"][1]["content"]}})
            return web.json_response({"result": {"translated_text": "স্বাগতম ভাইয়েরা" if body.get("target_lang") == "bn" else body["text"]}})
        a = web.Application(client_max_size=8 * 1024 * 1024)
        a.router.add_get("/accounts/{acc}/ai/models/search", _ok_models)
        a.router.add_post("/accounts/{acc}/ai/run/{model:.+}", run)
        r = web.AppRunner(a); await r.setup()
        s = web.TCPSite(r, "127.0.0.1", 0); await s.start()
        ready["port"] = s._server.sockets[0].getsockname()[1]
        await asyncio.Event().wait()

    t = threading.Thread(target=lambda: asyncio.run(runner_main()), daemon=True)
    t.start()
    for _ in range(100):
        if "port" in ready:
            return ready["port"]
        threading.Event().wait(0.05)
    raise RuntimeError("fake AI did not start")


def main() -> None:
    port = fake_ai_thread()
    os.environ["MEETINGS_AI_API_BASE"] = f"http://127.0.0.1:{port}"
    os.environ["MEETINGS_AI_TOKEN"] = "fake-browser-ai-token"
    os.environ["MEETINGS_AI_ACCOUNT_ID"] = "fakeacct"
    from test_page_load import start_server
    with tempfile.TemporaryDirectory(prefix="meetings_caps_") as tmp:
        proc, base, _ = start_server(tmp)
        try:
            with sync_playwright() as p:
                # a known 'voice' (tone bursts with pauses) instead of Chrome's built-in fake beep, which was silent on
                # GitHub's runners from 30 Nov (no phrase was ever cut there)
                wav = os.path.join(tmp, "voice.wav")
                with wave.open(wav, "wb") as w:
                    w.setnchannels(1); w.setsampwidth(2); w.setframerate(16000)
                    frames = b""
                    for _ in range(8):
                        frames += b"".join(struct.pack("<h", int(9000 * math.sin(i * 2 * math.pi * 310 / 16000))) for i in range(int(16000 * 1.4)))
                        frames += bytes(2 * int(16000 * 1.1))
                    w.writeframes(frames)
                b = p.chromium.launch(args=["--use-fake-ui-for-media-stream", "--use-fake-device-for-media-stream",
                                            f"--use-file-for-fake-audio-capture={wav}",
                                            "--autoplay-policy=no-user-gesture-required"])
                ctx = b.new_context(**p.devices["Pixel 7"], permissions=["camera", "microphone"])
                pg = ctx.new_page()
                errs: list[str] = []
                pg.on("pageerror", lambda e: errs.append(str(e)[:200]))
                pg.on("console", lambda m: CONSOLE.append(m.text[:200]))
                pg.on("requestfinished", lambda r: CONSOLE.append(f"REQ {r.method} {r.url.split('/', 3)[-1][:60]} -> {r.response().status if r.response() else '?'}") if "/caption" in r.url else None)
                pg.goto(base + "/?brand=bh", wait_until="load")
                assert pg.evaluate("""async (pw) => (await fetch('/api/auth/login', {method: 'POST',
                    headers: {'Content-Type': 'application/json'}, body: JSON.stringify({password: pw})})).status""", PW) == 200
                pg.reload(wait_until="load"); pg.wait_for_timeout(2500)
                n_opts = pg.evaluate("() => document.querySelectorAll('#selCapLobby option').length")
                assert n_opts == 22, n_opts  # "no subtitles" + 21 languages
                assert pg.locator("#fldCapLobby").is_visible(), "the lobby must offer the subtitle language"
                print(f"[PASS] lobby: subtitle language list visible with {n_opts - 1} languages")
                pg.fill("#inpName", "Pastor Prueba")
                pg.click("#btnCreateStart")
                pg.wait_for_selector("#callView:not(.hidden)", timeout=15000)
                pg.wait_for_timeout(2500)  # past the first-time subtitle question (opens 1.5 s after joining): no click race
                assert pg.locator("#btnCaptions").is_visible()
                # the menu opens by itself 1.5 s after joining the first time (capAskOnce): open it only if it is not open yet
                if pg.locator("#popCaptions").is_hidden():
                    pg.click("#btnCaptions")
                pg.select_option("#selCapRead", "bn")
                pg.wait_for_timeout(500)
                pg.click("#btnCaptions")  # close the menu
                try:
                    pg.wait_for_selector("#captionBar .caption-line", timeout=40000)
                except Exception:
                    print("DIAG calls:", CALLS)
                    print("DIAG health:", pg.evaluate("async () => (await (await fetch('/api/health')).json()).captions"))
                    print("DIAG console:", CONSOLE[-15:])
                    print("DIAG server log:", proc.stdout.read1(20000).decode('utf-8', 'replace')[-3000:] if proc.stdout else "")
                    raise
                line = pg.inner_text("#captionBar .caption-line")
                cc = pg.inner_text(".video-tile.local .tile-cc")  # John 1 Dec: the host sees subtitle status on the tile
                assert "lee BN" in cc and "habla" in cc, cc
                assert pg.evaluate("() => !document.querySelector('.video-tile.local .tile-cc .cc-speak').classList.contains('cc-idle')"), "mic should show as transcribed"
                print(f"[PASS] host tile shows the subtitle status: {cc!r}")
                pg.wait_for_selector(".video-tile.local .cc-speak.cc-live", timeout=20000)  # the green speaking light
                print("[PASS] host tile lights up while a phrase is transcribed")
                assert "স্বাগতম" in line and "Pastor Prueba" in line, line
                assert any(("whisper" in c or "nova" in c) for c in CALLS) and any("llama" in c for c in CALLS), CALLS
                print(f"[PASS] phone: fake mic -> phrase posted -> Whisper + translator -> Bengali caption shown ({line!r})")

                pg.click("#btnMic")  # muted: no more phrases go out
                pg.wait_for_timeout(2500)
                before = len(CALLS)
                pg.wait_for_timeout(4000)
                assert len(CALLS) == before, (before, len(CALLS))
                print("[PASS] muted: nothing more is sent for subtitles")

                # Go Live window: scroll to the bottom on a phone; the close button must still be on screen
                pg.evaluate("() => { document.getElementById('modalLive').classList.remove('hidden'); }")
                pg.evaluate("() => { const c = document.querySelector('#modalLive .modal-card'); c.scrollTop = c.scrollHeight; }")
                pg.wait_for_timeout(300)
                vis = pg.evaluate("""() => { const vh = window.innerHeight;
                    const r = el => { const b = document.querySelector(el).getBoundingClientRect(); return b.top >= 0 && b.bottom <= vh && b.height > 0; };
                    return {x: r('#modalLive .icon-close'), close: r('#btnCloseLiveModal')}; }""")
                assert vis["x"] and vis["close"], vis
                pg.click("#btnCloseLiveModal")
                assert pg.locator("#modalLive").is_hidden()
                print("[PASS] Go Live window: ✕ and Cerrar stay on screen after scrolling; Cerrar closes it")
                assert not errs, errs
                b.close()
        finally:
            proc.terminate()
    print("CAPTIONS_BROWSER_OK")


if __name__ == "__main__":
    main()
