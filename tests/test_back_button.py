# -*- coding: utf-8 -*-
"""29 Nov 2026 live test: Pamela pressed her phone's Back button to close a menu covering the screen and left the
meeting. During a call, Back must close the top menu/panel first; with nothing open it asks before leaving."""
import os as _os, sys as _sys
_sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__)))
import _guard  # noqa: E402,F401
import tempfile

from playwright.sync_api import sync_playwright

from test_page_load import start_server

PW = "ci-page-load-secret-password-2026"


def back(pg, until=None, secs=6.0):
    """Press Back, then wait for a condition (not a fixed time: the test flaked on a busy machine)."""
    pg.evaluate("history.back()")
    for _ in range(int(secs / 0.1)):
        pg.wait_for_timeout(100)
        if until is None or until():
            return
    raise AssertionError("condition not reached after Back")


def main() -> None:
    with tempfile.TemporaryDirectory(prefix="meetings_back_") as tmp:
        proc, base, _ = start_server(tmp)
        try:
            with sync_playwright() as p:
                b = p.chromium.launch(args=["--use-fake-ui-for-media-stream", "--use-fake-device-for-media-stream"])
                ctx = b.new_context(**p.devices["Pixel 7"], permissions=["camera", "microphone"])
                pg = ctx.new_page()
                errs: list[str] = []
                pg.on("pageerror", lambda e: errs.append(str(e)[:200]))
                pg.goto(base + "/?brand=bh", wait_until="load")
                st = pg.evaluate("""async (pw) => (await fetch('/api/auth/login', {method: 'POST',
                    headers: {'Content-Type': 'application/json'}, body: JSON.stringify({password: pw})})).status""", PW)
                assert st == 200, st
                pg.reload(wait_until="load"); pg.wait_for_timeout(2500)
                pg.fill("#inpName", "Pastor Prueba")
                pg.click("#btnCreateStart")
                pg.wait_for_selector("#callView:not(.hidden)", timeout=15000)
                pg.wait_for_timeout(800)

                dialogs: list[str] = []
                answer = {"accept": False}
                pg.on("dialog", lambda d: (dialogs.append(d.message), d.accept() if answer["accept"] else d.dismiss()))

                pg.click("#btnPeople")
                assert pg.locator("#sidePanel").is_visible()
                back(pg, lambda: not pg.locator("#sidePanel").is_visible())
                pg.wait_for_timeout(500)
                assert pg.locator("#callView").is_visible() and not dialogs, "Back with a panel open must not leave"
                print("[PASS] Back closes the open panel and stays in the meeting")

                back(pg, lambda: bool(dialogs))
                pg.wait_for_timeout(300)
                assert dialogs and "Salir" in dialogs[-1], dialogs
                assert pg.locator("#callView").is_visible(), "answering No keeps the meeting"
                print("[PASS] Back with nothing open asks '¿Salir de la reunión?'; No keeps the meeting")

                answer["accept"] = True
                back(pg, lambda: not pg.locator("#callView").is_visible())
                print("[PASS] answering Yes leaves the meeting")
                assert not errs, errs
                b.close()
        finally:
            proc.terminate()
    print("BACK_BUTTON_OK")


if __name__ == "__main__":
    main()
