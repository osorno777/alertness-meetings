# -*- coding: utf-8 -*-
"""v2.6l (John 30 Nov 2026: 'It should remember the languages selected for each user'): the server remembers each
person's subtitle languages per site + name when they choose, and hands them back on any device; a join that only
reports the device's state (no choice made) never overwrites them."""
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
PW = "ci-capprefs-secret-password-2026"
os.environ["MEETINGS_ADMIN_PASSWORD"] = PW
os.environ["MEETINGS_HOST"] = "127.0.0.1"
os.environ["MEETINGS_TRUST_PROXY"] = "0"

import aiohttp  # noqa: E402
from aiohttp import web  # noqa: E402
import media_pipeline as MP  # noqa: E402
import server  # noqa: E402

BH = {"Host": "meet.bautistashistoricos.com"}
AAI = {"Host": "meet.alertnessai.com"}


async def recv_until(ws, wants, limit=80):
    for _ in range(limit):
        m = (await asyncio.wait_for(ws.receive(), timeout=4.0)).json()
        if m.get("type") in wants:
            return m
    raise AssertionError(f"did not receive {wants}")


async def run() -> None:
    n = 0
    with tempfile.TemporaryDirectory(prefix="meetings_capprefs_") as tmpdir:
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
            rooms = {}
            for hdr in (BH, AAI):
                r = await (await john.post(f"{base}/api/rooms", json={"title": "Culto", "waitingRoom": False}, headers=hdr)).json()
                j = await john.ws_connect(f"{wsb}/ws", headers=hdr)
                await j.send_json({"type": "join", "room": r["room"]["code"], "name": "Pastor John", "hostToken": r["hostToken"]})
                await recv_until(j, {"joined"})
                rooms[hdr["Host"]] = (r["room"]["code"], j)

            async def enter(hdr, name="Pamela"):
                g = await anon.ws_connect(f"{wsb}/ws", headers=hdr)
                await g.send_json({"type": "join", "room": rooms[hdr["Host"]][0], "name": name})
                return g, await recv_until(g, {"joined"})

            g, m = await enter(BH)
            assert m.get("capPrefs") is None, m.get("capPrefs")
            await g.send_json({"type": "caption_prefs", "read": "en", "speak": "es", "also": ["it", "es"], "remember": True})
            await recv_until(g, {"captions_state"})
            await g.close(); await asyncio.sleep(0.3)
            g, m = await enter(BH, "  pamela ")
            assert m.get("capPrefs") == {"read": "en", "speak": "es", "also": ["it"]}, m.get("capPrefs")
            print("[PASS] chosen languages come back on another device (same site, same name; case and spaces ignored)"); n += 1

            await g.send_json({"type": "caption_prefs", "read": "", "speak": "", "also": []})  # a join-time report, no choice
            await recv_until(g, {"captions_state"})
            await g.close(); await asyncio.sleep(0.3)
            g, m = await enter(BH)
            assert m.get("capPrefs") == {"read": "en", "speak": "es", "also": ["it"]}, m.get("capPrefs")
            print("[PASS] a device that reports nothing chosen does not erase the remembered languages"); n += 1

            g2, m2 = await enter(AAI)
            assert m2.get("capPrefs") is None, m2.get("capPrefs")
            server._CAP_PREFS.update(loaded=False, data={})  # as after a server restart: read back from disk
            assert server.cap_prefs_get("bh", "Pamela") == {"read": "en", "speak": "es", "also": ["it"]}
            print("[PASS] each site remembers separately; the choice survives a server restart (caption_prefs.json)"); n += 1
            for w in (g, g2, *[x[1] for x in rooms.values()]):
                await w.close()
        await runner.cleanup()
    print(f"ALL {n} CAPTION-PREFS CHECKS PASSED")


if __name__ == "__main__":
    asyncio.run(run())
