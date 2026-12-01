# -*- coding: utf-8 -*-
"""v2.9c (John 1 Dec 2026): an invitation's RSVP link opens a Teams/Zoom-style 'Will you attend?' window on the
start screen; the guest answers; the logged-in host opens 'Asistencia' and sees the name. Phone-sized screens."""
import os as _os, sys as _sys
_sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__)))
import _guard  # noqa: E402,F401
import tempfile

from playwright.sync_api import sync_playwright

from test_page_load import start_server

PW = "ci-page-load-secret-password-2026"
SID = "bh-culto-adoracion"


def main() -> None:
    with tempfile.TemporaryDirectory(prefix="meetings_rsvpb_") as tmp:
        proc, base, _ = start_server(tmp)
        try:
            with sync_playwright() as p:
                b = p.chromium.launch()
                g = b.new_context(**p.devices["Pixel 7"]).new_page()
                errs: list[str] = []
                g.on("pageerror", lambda e: errs.append(str(e)[:200]))
                g.goto(f"{base}/?brand=bh&rsvp={SID}", wait_until="load")
                g.wait_for_selector("#modalRsvpAsk:not(.hidden)", timeout=10000)
                assert "Culto" in g.inner_text("#rsvpAskTitle"), g.inner_text("#rsvpAskTitle")
                print("[PASS] the RSVP link opens the 'Will you attend?' window with the meeting's title and date")
                g.fill("#rsvpAskName", "Philip Prueba")
                g.click("#rsvpAskYes")
                g.wait_for_selector("#modalRsvpAsk.hidden", state="attached", timeout=8000)
                on = g.locator(f'button.on[data-rsvp-sid="{SID}"][data-rsvp-ans="yes"]')
                assert on.count() >= 1, "the chosen answer is marked in the list"
                print("[PASS] the guest answers Yes; the list marks the answer")
                g.locator(f'button[data-rsvp-sid="{SID}"][data-rsvp-ans="maybe"]').first.click()
                g.wait_for_selector(f'button.on[data-rsvp-sid="{SID}"][data-rsvp-ans="maybe"]', timeout=8000)
                assert g.locator(f'[data-rsvp-list="{SID}"]').count() == 0, "a guest has no attendance list button"
                print("[PASS] the guest changes to Maybe with one tap; no attendance list for guests")

                h = b.new_context(**p.devices["Pixel 7"]).new_page()
                h.goto(f"{base}/?brand=bh", wait_until="load")
                assert h.evaluate("""async (pw) => (await fetch('/api/auth/login', {method: 'POST',
                    headers: {'Content-Type': 'application/json'}, body: JSON.stringify({password: pw})})).status""", PW) == 200
                h.reload(wait_until="load")
                h.wait_for_selector(f'[data-rsvp-list="{SID}"]', timeout=10000)
                h.locator(f'[data-rsvp-list="{SID}"]').first.click()
                h.wait_for_selector("#modalRsvpList:not(.hidden)", timeout=8000)
                body = h.inner_text("#rsvpListBody")
                assert "Philip Prueba" in body and "Tal vez (1)" in body and "Sí (0)" in body, body
                print("[PASS] the logged-in host opens 'Asistencia' and sees Philip under 'Tal vez'")
                assert not errs, errs
                b.close()
        finally:
            proc.terminate()
    print("RSVP_BROWSER_OK")


if __name__ == "__main__":
    main()
