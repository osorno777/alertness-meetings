# -*- coding: utf-8 -*-
"""Three public sites (John, 29 Nov 2026): the Host header picks the brand (aai / ab / bh); a guest entry password per
ROOM brand is checked on the server at join (values from .env only; placeholders here); hosts skip it; only a
logged-in host may change a room's brand; /api/site never reveals a password."""
import os as _os, sys as _sys
_sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__)))
import _guard  # noqa: E402,F401  (refuses to run against live data)
import asyncio
import os
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
TEST_ADMIN_PW = "ci-brands-secret-password-2026"
os.environ["MEETINGS_ADMIN_PASSWORD"] = TEST_ADMIN_PW
os.environ["MEETINGS_HOST"] = "127.0.0.1"
os.environ["MEETINGS_TRUST_PROXY"] = "0"

import aiohttp  # noqa: E402
from aiohttp import web  # noqa: E402

import media_pipeline as MP  # noqa: E402
import server  # noqa: E402

PW_BH, PW_AB = "placeholder-bh-entry", "placeholder-ab-entry"  # NOT the real values; those live only in .env


async def recv_until(ws, want, limit=80):
    for _ in range(limit):
        m = await asyncio.wait_for(ws.receive_json(), timeout=3.0)
        if m.get("type") == want or (want == "error" and m.get("type") == "error"):
            return m
    raise AssertionError(f"did not receive {want}")


async def run() -> None:
    n = 0
    with tempfile.TemporaryDirectory(prefix="meetings_brands_") as tmpdir:
        tmp = Path(tmpdir)
        server.DB_FILE = tmp / "meetings_db.json"
        MP.RECORDINGS_DIR = tmp / "recordings"; MP.RECORDINGS_DIR.mkdir(parents=True, exist_ok=True)
        MP.INTEGRATIONS_FILE = tmp / "integrations.json"
        server.ROOMS.clear()
        server.GUEST_PASSWORDS.update({"bh": PW_BH, "ab": PW_AB, "alertness": PW_AB})
        runner = web.AppRunner(server.create_app()); await runner.setup()
        site = web.TCPSite(runner, "127.0.0.1", 0); await site.start()
        port = site._server.sockets[0].getsockname()[1]
        base, wsb = f"http://127.0.0.1:{port}", f"ws://127.0.0.1:{port}"
        jar = aiohttp.CookieJar(unsafe=True)
        async with aiohttp.ClientSession(cookie_jar=jar) as host, aiohttp.ClientSession() as anon:
            # 1. Host header -> brand; /api/site never carries a password
            for h, want in [("meet.bautistashistoricos.com", "bh"), ("meet.alertnessbooks.com", "ab"),
                            ("meet.alertnessai.com", "alertness"), ("MEET.BautistasHistoricos.com", "bh"),
                            ("evil.example", "alertness"), (f"127.0.0.1:{port}", "alertness")]:
                r = await anon.get(f"{base}/api/site", headers={"Host": h})
                d = await r.json(); raw = await r.text()
                assert d["siteBrand"] == want, (h, d)
                assert PW_BH not in raw and PW_AB not in raw, "password leaked by /api/site"
                assert d["guestPasswordRequired"] == {"bh": True, "ab": True, "alertness": True}
            r = await anon.get(f"{base}/api/site", headers={"Host": "meet.alertnessai.com", "X-Forwarded-Host": "meet.bautistashistoricos.com"})
            assert (await r.json())["siteBrand"] == "alertness", "X-Forwarded-Host must not pick the brand"
            print("[PASS] Host header picks aai/ab/bh (case-insensitive, port ignored); X-Forwarded-Host ignored; no password in /api/site"); n += 1

            # 2. manifest follows the site; ?brand= overrides
            m = await (await anon.get(f"{base}/manifest.webmanifest", headers={"Host": "meet.bautistashistoricos.com"})).json()
            assert m["short_name"] == "Reuniones BH" and m["start_url"] == "/"
            m = await (await anon.get(f"{base}/manifest.webmanifest", headers={"Host": "meet.alertnessbooks.com"})).json()
            assert m["short_name"] == "AB Meetings" and m["start_url"] == "/"
            m = await (await anon.get(f"{base}/manifest.webmanifest?brand=bh", headers={"Host": "meet.alertnessai.com"})).json()
            assert m["short_name"] == "Reuniones BH" and m["start_url"] == "/?brand=bh"
            print("[PASS] manifest per site, ?brand= override kept for old links"); n += 1

            # 3. guest entry password per ROOM brand; host skips it
            assert (await host.post(f"{base}/api/auth/login", json={"password": TEST_ADMIN_PW})).status == 200
            rb = await (await host.post(f"{base}/api/rooms", json={"brand": "bh", "title": "Culto"})).json()
            ra = await (await host.post(f"{base}/api/rooms", json={"brand": "ab", "title": "Book talk"})).json()
            assert rb["room"]["brand"] == "bh" and ra["room"]["brand"] == "ab"
            cases = [(rb, None, "site_password_required"), (rb, "wrong", "bad_site_password"), (rb, PW_AB, "bad_site_password"),
                     (rb, PW_BH, "waiting"), (ra, PW_BH, "bad_site_password"), (ra, PW_AB.capitalize(), "waiting"), (ra, PW_AB, "waiting")]
            for room, pw, want in cases:
                async with anon.ws_connect(f"{wsb}/ws") as g:
                    msg = {"type": "join", "room": room["room"]["code"], "name": "Visitante"}
                    if pw is not None:
                        msg["sitePassword"] = pw
                    await g.send_json(msg)
                    got = await asyncio.wait_for(g.receive_json(), timeout=3)
                    assert (got.get("code") or got.get("type")) == want, (room["room"]["brand"], pw, got)
            async with host.ws_connect(f"{wsb}/ws") as h:
                await h.send_json({"type": "join", "room": rb["room"]["code"], "name": "Pastor", "hostToken": rb["hostToken"]})
                assert (await recv_until(h, "joined"))["isHost"] is True
            print("[PASS] guest entry password per room brand (BH vs AB), hosts skip it"); n += 1

            # 3b. a guest entry password NEVER grants host rights (login, Bearer, or join)
            for pw in (PW_BH, PW_AB):
                assert (await anon.post(f"{base}/api/auth/login", json={"password": pw})).status == 401
                assert (await (await anon.get(f"{base}/api/rooms", headers={"Authorization": f"Bearer {pw}"})).json())["rooms"] == []
                assert (await anon.get(f"{base}/api/recordings", headers={"Authorization": f"Bearer {pw}"})).status == 401
                async with anon.ws_connect(f"{wsb}/ws") as g:
                    await g.send_json({"type": "join", "room": "brand-new-room", "name": "X", "sitePassword": pw, "hostToken": pw})
                    assert (await g.receive_json()).get("code") == "room_not_found"  # cannot create a room either
            server._LOGIN_FAILS.clear()
            print("[PASS] entry passwords never grant host rights (login 401, Bearer refused, no room creation)"); n += 1

            # 4. gentle limit (John: people must get to church): 10 wrong tries in 60 s -> a ~60 s wait, then normal
            server._LOGIN_FAILS.clear()
            code_bh = rb["room"]["code"]
            async with anon.ws_connect(f"{wsb}/ws") as g:
                codes = []
                for i in range(12):
                    await g.send_json({"type": "join", "room": code_bh, "name": "B", "sitePassword": f"guess{i}"})
                    codes.append(await g.receive_json())
                assert [c["code"] for c in codes[:10]] == ["bad_site_password"] * 10, codes
                assert all(c["code"] == "site_password_wait" and 1 <= c["retryAfter"] <= 61 for c in codes[10:]), codes
                # the AB brand is a separate bucket: the same person can still enter an AB room
                await g.send_json({"type": "join", "room": ra["room"]["code"], "name": "B", "sitePassword": PW_AB})
                assert (await g.receive_json())["type"] == "waiting"
            # one minute later (simulated by ageing the recorded tries) the right password works again: no ban
            key = next(k for k in server._LOGIN_FAILS if k.startswith("guestpw:") and k.endswith(":bh"))
            server._LOGIN_FAILS[key] = [t - 61 for t in server._LOGIN_FAILS[key]]
            async with anon.ws_connect(f"{wsb}/ws") as g:
                await g.send_json({"type": "join", "room": code_bh, "name": "B", "sitePassword": PW_BH})
                assert (await g.receive_json())["type"] == "waiting"
            # and the host password keeps its stricter limit (10 wrong -> 429)
            server._LOGIN_FAILS.clear()
            st = [ (await anon.post(f"{base}/api/auth/login", json={"password": f"x{i}"})).status for i in range(11)]
            assert st[:10] == [401] * 10 and st[10] == 429, st
            server._LOGIN_FAILS.clear()
            print("[PASS] gentle guest limit: 10 wrong in 60 s -> short wait (retryAfter), then normal; host login stays strict"); n += 1

            # 5. only a logged-in host (cookie) may change a room's brand; a host-token holder may not
            async with anon.ws_connect(f"{wsb}/ws") as t, host.ws_connect(f"{wsb}/ws") as c:
                await t.send_json({"type": "join", "room": ra["room"]["code"], "name": "TokenHost", "hostToken": ra["hostToken"]})
                await recv_until(t, "joined")
                await t.send_json({"type": "host_settings", "brand": "alertness"})
                await asyncio.sleep(0.3)
                assert server.ROOMS[ra["room"]["code"]].brand == "ab", "host-token holder changed the brand"
                await c.send_json({"type": "join", "room": ra["room"]["code"], "name": "Owner"})
                cj = await recv_until(c, "joined")  # a second (logged-in) host joins as co-host, nobody's seat is taken
                assert cj["isCoHost"] is True and cj["isHost"] is False, cj
                await c.send_json({"type": "host_settings", "brand": "alertness"})
                await asyncio.sleep(0.3)
                assert server.ROOMS[ra["room"]["code"]].brand == "alertness", "logged-in host could not change the brand"
            print("[PASS] room brand changeable only by the logged-in host"); n += 1

            # 6. /ab redirect and download page title
            r = await anon.get(f"{base}/ab", allow_redirects=False)
            assert r.status == 302 and r.headers["Location"].startswith("/?brand=ab")
            t = await (await anon.get(f"{base}/download/windows", headers={"Host": "meet.alertnessbooks.com"})).text()
            assert "Alertness-Books-Meetings" in t or "Alertness Books Meetings" in t, t[:200]
            print("[PASS] /ab redirect; download page follows the site brand"); n += 1
        await runner.cleanup()
    print(f"\nALL {n} BRAND CHECKS PASSED")


if __name__ == "__main__":
    asyncio.run(run())
