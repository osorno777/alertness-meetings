# -*- coding: utf-8 -*-
"""v2.9a (John 1 Dec 2026): any participant, not only the host, can send a notice of the meeting and how to join by
WhatsApp, Telegram or email from the 'Invitar' button. Phone-sized screen, a plain guest."""
import os as _os, sys as _sys
_sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__)))
import _guard  # noqa: E402,F401
import tempfile
import urllib.parse

from playwright.sync_api import sync_playwright

from test_page_load import start_server

PW = "ci-page-load-secret-password-2026"
SPY = """() => { window.__opened = []; window.open = (u) => { window.__opened.push(String(u)); return null; }; }"""


def main() -> None:
    with tempfile.TemporaryDirectory(prefix="meetings_invite_") as tmp:
        proc, base, _ = start_server(tmp)
        try:
            with sync_playwright() as p:
                b = p.chromium.launch(args=["--use-fake-ui-for-media-stream", "--use-fake-device-for-media-stream"])
                host = b.new_context(**p.devices["Pixel 7"], permissions=["camera", "microphone"]).new_page()
                host.goto(base + "/?brand=bh", wait_until="load")
                assert host.evaluate("""async (pw) => (await fetch('/api/auth/login', {method: 'POST',
                    headers: {'Content-Type': 'application/json'}, body: JSON.stringify({password: pw})})).status""", PW) == 200
                host.reload(wait_until="load"); host.wait_for_timeout(2000)
                host.fill("#inpName", "Pastor Prueba")
                host.click("#btnCreateStart")
                host.wait_for_selector("#callView:not(.hidden)", timeout=15000)
                code = host.evaluate("() => (window.location.search.match(/room=([^&]+)/) || [])[1] || ''") or \
                    host.inner_text("#btnCopyTopInvite").replace("ID:", "").replace("📋", "").strip()
                assert code, "no room code"

                g = b.new_context(**p.devices["Pixel 7"], permissions=["camera", "microphone"]).new_page()
                errs: list[str] = []
                g.on("pageerror", lambda e: errs.append(str(e)[:200]))
                g.goto(f"{base}/?room={code}&brand=bh", wait_until="load"); g.wait_for_timeout(1500)
                g.fill("#inpName", "Hermana Prueba")
                if not g.locator("#inpRoomCode").input_value():
                    g.fill("#inpRoomCode", code)
                g.click("#btnJoinRoom")
                g.wait_for_selector("#callView:not(.hidden)", timeout=20000)
                g.wait_for_timeout(2500)  # past the first-time subtitle question
                g.evaluate("() => document.querySelectorAll('.popover').forEach((p) => p.classList.add('hidden'))")
                assert not g.locator("#btnPanelMuteAll").is_visible(), "this check runs as a plain guest, not a host"
                btn = g.locator("#btnInvite")
                assert btn.is_visible(), "a plain guest must see the Invitar button"
                assert "Invitar" in btn.inner_text(), btn.inner_text()
                print("[PASS] a plain guest sees 'Invitar' in the toolbar (phone size)")

                btn.click()
                g.wait_for_selector("#popInvite:not(.hidden)", timeout=5000)
                txt = g.input_value("#invText")
                assert code in txt and "/?room=" in txt and "Clave" not in txt, txt
                print("[PASS] the panel shows the meeting link and room code, and no password")

                g.evaluate(SPY)
                g.fill("#invText", txt + "\nNos vemos a las 12:00.")
                g.click("#btnInvWa"); g.click("#btnInvTg")
                opened = g.evaluate("() => window.__opened")
                assert len(opened) == 2, opened
                wa, tgu = opened
                assert wa.startswith("https://wa.me/?text=") and "Nos vemos a las 12:00." in urllib.parse.unquote(wa), wa
                assert tgu.startswith("https://t.me/share/url?url=") and code in urllib.parse.unquote(tgu), tgu
                print("[PASS] WhatsApp and Telegram open with the (edited) invitation")
                assert not errs, errs
                b.close()
        finally:
            proc.terminate()
    print("INVITE_BROWSER_OK")


if __name__ == "__main__":
    main()
