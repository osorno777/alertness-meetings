# -*- coding: utf-8 -*-
"""v2.7a (John 1 Dec 2026: 'hosts can see on each participant's screen if they have subtitles turned on and when ones
are active for speaking and listening'): hosts and co-hosts receive every participant's subtitle settings and the live
phrase lights; ordinary participants never do."""
import os as _os, sys as _sys
_sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__)))
import _guard  # noqa: E402,F401
import asyncio
import os
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
PW = "ci-cap-host-view-password-2026"
os.environ["MEETINGS_ADMIN_PASSWORD"] = PW
os.environ["MEETINGS_HOST"] = "127.0.0.1"
os.environ["MEETINGS_TRUST_PROXY"] = "0"

import aiohttp  # noqa: E402
from aiohttp import web  # noqa: E402
import media_pipeline as MP  # noqa: E402
import server  # noqa: E402

BH = {"Host": "meet.bautistashistoricos.com"}


async def recv_until(ws, wants, limit=80, timeout=4.0):
    for _ in range(limit):
        m = (await asyncio.wait_for(ws.receive(), timeout=timeout)).json()
        if m.get("type") in wants:
            return m
    raise AssertionError(f"did not receive {wants}")


async def never(ws, wants, secs=1.0):
    """True if none of `wants` arrives within `secs`."""
    try:
        while True:
            m = (await asyncio.wait_for(ws.receive(), timeout=secs)).json()
            if m.get("type") in wants:
                return False
    except asyncio.TimeoutError:
        return True


async def run() -> None:
    n = 0
    with tempfile.TemporaryDirectory(prefix="meetings_caphost_") as tmpdir:
        tmp = Path(tmpdir)
        server.DB_FILE = tmp / "meetings_db.json"
        server._CAP_PREFS.update(loaded=False, data={})
        MP.RECORDINGS_DIR = tmp / "recordings"; MP.RECORDINGS_DIR.mkdir(parents=True, exist_ok=True)
        MP.INTEGRATIONS_FILE = tmp / "integrations.json"
        server.ROOM_MEDIA_DIR = tmp / "room_media"
        server.ROOMS.clear()
        server.GUEST_PASSWORDS.update({"bh": "", "ab": "", "alertness": ""})
        server.TURN_KEY_ID = server.TURN_KEY_TOKEN = ""
        runner = web.AppRunner(server.create_app()); await runner.setup()
        site = web.TCPSite(runner, "127.0.0.1", 0); await site.start()
        port = site._server.sockets[0].getsockname()[1]
        base, wsb = f"http://127.0.0.1:{port}", f"ws://127.0.0.1:{port}"
        async with aiohttp.ClientSession(cookie_jar=aiohttp.CookieJar(unsafe=True)) as john, aiohttp.ClientSession() as anon:
            assert (await john.post(f"{base}/api/auth/login", json={"password": PW})).status == 200
            r = await (await john.post(f"{base}/api/rooms", json={"title": "Prueba", "waitingRoom": False}, headers=BH)).json()
            code = r["room"]["code"]
            j = await john.ws_connect(f"{wsb}/ws", headers=BH)
            await j.send_json({"type": "join", "room": code, "name": "Pastor John", "hostToken": r["hostToken"]})
            await recv_until(j, {"joined"})

            async def enter(name):
                g = await anon.ws_connect(f"{wsb}/ws", headers=BH)
                await g.send_json({"type": "join", "room": code, "name": name})
                return g, await recv_until(g, {"joined"})

            a, am = await enter("Philip")
            b, bm = await enter("Valentin")
            # 1. a participant's choice reaches the host, with every participant listed
            await a.send_json({"type": "caption_prefs", "read": "es", "speak": "bn", "also": ["en"]})
            st = await recv_until(j, {"cap_status"})
            pa = st["peers"][am["peerId"]]
            assert pa == {"read": "es", "speak": "bn", "also": ["en"], "capturing": False}, pa
            assert bm["peerId"] in st["peers"] and st["peers"][bm["peerId"]]["read"] == "", st["peers"]
            print("[PASS] the host sees each participant's read/speak languages"); n += 1
            # 2. an ordinary participant never receives it, and cannot ask for it
            assert await never(b, {"cap_status", "cap_live"}, 1.0)
            await b.send_json({"type": "cap_status_get"})
            assert await never(b, {"cap_status"}, 1.0)
            print("[PASS] ordinary participants never receive the subtitle view, even when they ask"); n += 1
            # 3. the microphone-transcribed flag
            await a.send_json({"type": "cap_capturing", "on": True})
            st = await recv_until(j, {"cap_status"})
            assert st["peers"][am["peerId"]]["capturing"] is True
            await a.send_json({"type": "cap_capturing", "on": "yes"})  # only a real true counts
            st = await recv_until(j, {"cap_status"})
            assert st["peers"][am["peerId"]]["capturing"] is False
            print("[PASS] the host sees whether a microphone is being transcribed"); n += 1
            # 4. a host asking gets the snapshot; a new co-host can ask too
            await j.send_json({"type": "cap_status_get"})
            st = await recv_until(j, {"cap_status"})
            assert am["peerId"] in st["peers"]
            await j.send_json({"type": "make_cohost", "peerId": bm["peerId"]})
            await recv_until(b, {"role_changed"})
            await b.send_json({"type": "cap_status_get"})
            st = await recv_until(b, {"cap_status"})
            assert st["peers"][am["peerId"]]["read"] == "es"
            print("[PASS] hosts and new co-hosts get the full view on request"); n += 1
            # 5. live lights: a phrase goes to the moderators only, with its readers and failed languages
            c, cm = await enter("Pamela")
            room = server.ROOMS[code]
            room.peers[am["peerId"]].cap_missing = ("es",)
            await server.send_cap_live(room, room.peers[am["peerId"]], "ok")
            lv = await recv_until(j, {"cap_live"})
            assert lv["peerId"] == am["peerId"] and lv["status"] == "ok" and lv["readers"] == [am["peerId"]] and lv["missing"] == ["es"], lv
            lv2 = await recv_until(b, {"cap_live"})
            assert lv2["peerId"] == am["peerId"]
            assert await never(c, {"cap_live", "cap_status"}, 1.0)
            await server.send_cap_live(room, room.peers[am["peerId"]], "unavailable")
            lv = await recv_until(j, {"cap_live"})
            assert lv["status"] == "unavailable" and lv["readers"] == [] and lv["missing"] == [], lv
            print("[PASS] live phrase lights reach hosts/co-hosts only, with readers and untranslated languages"); n += 1
            for w in (a, b, c, j):
                await w.close()
        await runner.cleanup()
    print(f"ALL {n} CAPTION-HOST-VIEW CHECKS PASSED")


if __name__ == "__main__":
    asyncio.run(run())
