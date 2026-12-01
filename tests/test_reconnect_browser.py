# -*- coding: utf-8 -*-
"""v2.9d (John 1 Dec 2026): when a participant's connection drops by itself (internet blip, tunnel reconnect, server
restart) the page says 'Reconectando...' and puts them back in the SAME meeting, without the waiting room. Leaving on
purpose still leaves. Phone-sized screens."""
import os as _os, sys as _sys
_sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__)))
import _guard  # noqa: E402,F401
import tempfile

from playwright.sync_api import sync_playwright

from test_page_load import start_server

PW = "ci-page-load-secret-password-2026"
# keep every WebSocket the page opens, so the test can cut the current one as a network drop would
SPY_WS = """(() => { const W = window.WebSocket; window.__wss = [];
  window.WebSocket = function (...a) { const w = new W(...a); window.__wss.push(w); return w; };
  window.WebSocket.prototype = W.prototype; Object.assign(window.WebSocket, { OPEN: 1, CLOSED: 3, CONNECTING: 0, CLOSING: 2 }); })()"""


def main() -> None:
    with tempfile.TemporaryDirectory(prefix="meetings_reconnect_") as tmp:
        proc, base, _ = start_server(tmp)
        try:
            with sync_playwright() as p:
                b = p.chromium.launch(args=["--use-fake-ui-for-media-stream", "--use-fake-device-for-media-stream"])
                hctx = b.new_context(**p.devices["Pixel 7"], permissions=["camera", "microphone"])
                hctx.add_init_script(SPY_WS)
                host = hctx.new_page()
                host.goto(base + "/?brand=bh", wait_until="load")
                assert host.evaluate("""async (pw) => (await fetch('/api/auth/login', {method: 'POST',
                    headers: {'Content-Type': 'application/json'}, body: JSON.stringify({password: pw})})).status""", PW) == 200
                host.reload(wait_until="load"); host.wait_for_timeout(1500)
                host.fill("#inpName", "Pastor Prueba")
                host.click("#btnCreateStart")
                host.wait_for_selector("#callView:not(.hidden)", timeout=15000)
                code = host.inner_text("#btnCopyTopInvite").replace("ID:", "").replace("📋", "").strip()

                gctx = b.new_context(**p.devices["Pixel 7"], permissions=["camera", "microphone"])
                gctx.add_init_script(SPY_WS)
                g = gctx.new_page()
                errs: list[str] = []
                g.on("pageerror", lambda e: errs.append(str(e)[:200]))
                g.goto(f"{base}/?room={code}&brand=bh", wait_until="load"); g.wait_for_timeout(1200)
                g.fill("#inpName", "Pamela Prueba")
                if not g.locator("#inpRoomCode").input_value():
                    g.fill("#inpRoomCode", code)
                g.click("#btnJoinRoom")
                g.wait_for_selector("#callView:not(.hidden)", timeout=20000)
                host.wait_for_function("() => document.querySelector('#badgePeople').textContent.trim() === '2'", timeout=15000)

                # 1. the connection drops by itself -> back in the same meeting, no waiting room
                n_before = g.evaluate("() => window.__wss.length")
                g.evaluate("() => window.__wss[window.__wss.length - 1].close()")
                g.wait_for_selector("#callView:not(.hidden)", state="attached", timeout=3000)
                g.wait_for_function("() => window.__wss.length > %d" % n_before, timeout=15000)
                g.wait_for_selector("#callView:not(.hidden)", timeout=20000)
                assert g.locator("#waitingView").is_hidden(), "a dropped participant must not land in the waiting room"
                host.wait_for_function("() => document.querySelector('#badgePeople').textContent.trim() === '2'", timeout=15000)
                print("[PASS] a dropped connection reconnects by itself to the same meeting (no waiting room)")

                # 2. two drops in a row also recover
                for _ in range(2):
                    n = g.evaluate("() => window.__wss.length")
                    g.evaluate("() => window.__wss[window.__wss.length - 1].close()")
                    g.wait_for_function("() => window.__wss.length > %d" % n, timeout=15000)
                    g.wait_for_selector("#callView:not(.hidden)", timeout=20000)
                print("[PASS] repeated drops recover too")

                # 3. leaving on purpose leaves (no reconnect)
                g.click("#btnLeave")
                g.wait_for_selector("#homeView:not(.hidden)", timeout=8000)
                n = g.evaluate("() => window.__wss.length")
                g.wait_for_timeout(5000)
                assert g.evaluate("() => window.__wss.length") == n and g.locator("#callView").is_hidden(), "leaving must not reconnect"
                host.wait_for_function("() => document.querySelector('#badgePeople').textContent.trim() === '1'", timeout=15000)
                print("[PASS] leaving on purpose stays out")

                # 4. the HOST's connection drops: the host comes back as host
                n = host.evaluate("() => window.__wss.length")
                host.evaluate("() => window.__wss[window.__wss.length - 1].close()")
                host.wait_for_function("() => window.__wss.length > %d" % n, timeout=15000)
                host.wait_for_selector("#callView:not(.hidden)", timeout=20000)
                host.wait_for_function("() => (document.querySelector('.video-tile.local .tile-label') || {}).textContent.includes('\u2605')", timeout=15000)
                print("[PASS] the host reconnects and is still the host")

                # 5. review 738d1ff: the host drops while the server cannot be reached (tunnel still down): the
                #    re-open request fails a few times, the retries keep going, and the host gets back
                host.route("**/api/rooms", lambda route: route.abort())
                n = host.evaluate("() => window.__wss.length")
                host.evaluate("() => window.__wss[window.__wss.length - 1].close()")
                host.wait_for_selector("#homeView:not(.hidden)", timeout=8000)
                host.wait_for_timeout(5000)  # attempts 1-3 fail while the 'server' is unreachable
                assert host.locator("#callView").is_hidden()
                assert "Reconect" in host.inner_text("#lobbyError"), host.inner_text("#lobbyError")
                host.unroute("**/api/rooms")
                host.wait_for_selector("#callView:not(.hidden)", timeout=30000)
                host.wait_for_function("() => (document.querySelector('.video-tile.local .tile-label') || {}).textContent.includes('\\u2605')", timeout=15000)
                print("[PASS] a host whose first retries fail (server unreachable) keeps retrying and gets back as host")
                assert not errs, errs
                b.close()
        finally:
            proc.terminate()
    print("RECONNECT_BROWSER_OK")


if __name__ == "__main__":
    main()
