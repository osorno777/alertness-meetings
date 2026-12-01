# -*- coding: utf-8 -*-
"""v2.9f (review of 738d1ff): when EVERYONE drops at once (the Cloudflare tunnel blips, 1 Dec 2026) the room empties
for a few seconds; re-entry passes stay valid for 15 minutes so people come back without the waiting room, and a
locked room still takes back a person with a valid pass. After the grace period the next meeting waits again."""
import os as _os, sys as _sys
_sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__)))
import _guard  # noqa: E402,F401
import asyncio
import os
import sys
import tempfile
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
PW = "ci-reconnect-server-password-2026"
os.environ["MEETINGS_ADMIN_PASSWORD"] = PW
os.environ["MEETINGS_HOST"] = "127.0.0.1"
os.environ["MEETINGS_TRUST_PROXY"] = "0"

import aiohttp  # noqa: E402
from aiohttp import web  # noqa: E402
import media_pipeline as MP  # noqa: E402
import server  # noqa: E402

BH = {"Host": "meet.bautistashistoricos.com", "Origin": "http://meet.bautistashistoricos.com"}


async def recv_until(ws, wants, limit=80):
    for _ in range(limit):
        m = (await asyncio.wait_for(ws.receive(), timeout=4.0)).json()
        if m.get("type") in wants:
            return m
    raise AssertionError(f"did not receive {wants}")


async def run() -> None:
    n = 0
    with tempfile.TemporaryDirectory(prefix="meetings_reconsrv_") as tmpdir:
        tmp = Path(tmpdir)
        server.DB_FILE = tmp / "meetings_db.json"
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
            assert (await john.post(f"{base}/api/auth/login", json={"password": PW}, headers=BH)).status == 200
            r = await (await john.post(f"{base}/api/rooms", json={"title": "Culto", "waitingRoom": True}, headers=BH)).json()
            code, htok = r["room"]["code"], r["hostToken"]

            async def host():
                j = await john.ws_connect(f"{wsb}/ws", headers=BH)
                await j.send_json({"type": "join", "room": code, "name": "Pastor John", "hostToken": htok})
                await recv_until(j, {"joined"})
                return j

            async def guest(token=""):
                g = await anon.ws_connect(f"{wsb}/ws", headers=BH)
                await g.send_json({"type": "join", "room": code, "name": "Pamela", "rejoinToken": token})
                return g, await recv_until(g, {"waiting", "joined", "error"})

            j = await host()
            g, m = await guest()
            assert m["type"] == "waiting", m
            await j.send_json({"type": "admit", "peerId": m["peerId"]})
            tok = (await recv_until(g, {"joined"}))["rejoinToken"]

            # 1. everyone drops at once: the room is empty for a moment
            await g.close(); await j.close(); await asyncio.sleep(0.4)
            room = server.ROOMS[code]
            assert not room.peers and room.readmit_until > time.time(), "passes kept for the grace period"
            # the host's browser re-opens the room first (POST /api/rooms), as the real client does
            rr = await (await john.post(f"{base}/api/rooms", json={"title": "Culto", "code": code, "waitingRoom": True}, headers=BH)).json()
            htok = rr["hostToken"]
            room = server.ROOMS[code]
            assert room.readmit and room.readmit_until > time.time(), "the re-opened room keeps the passes"
            j = await host()
            g, m = await guest(tok)
            assert m["type"] == "joined", m
            print("[PASS] after a whole-room drop the guest comes back with her pass: no waiting room"); n += 1

            # 2. a locked room still takes her back; a newcomer is refused
            room.locked = True
            await g.close(); await asyncio.sleep(0.3)
            g, m = await guest(tok)
            assert m["type"] == "joined", m
            g2, m2 = await guest("")
            assert m2.get("code") == "room_locked", m2
            await g2.close()
            room.locked = False
            print("[PASS] a locked room takes back a dropped participant with a pass, and refuses newcomers"); n += 1

            # 3. after the grace period the next meeting starts with the waiting room again
            await g.close(); await j.close(); await asyncio.sleep(0.4)
            room.readmit_until = time.time() - 1
            j = await host()
            g, m = await guest(tok)
            assert m["type"] == "waiting", m
            print("[PASS] 15 minutes after the room emptied, old passes no longer skip the waiting room"); n += 1
            for w in (g, j):
                await w.close()
        await runner.cleanup()
    print(f"ALL {n} RECONNECT-SERVER CHECKS PASSED")


if __name__ == "__main__":
    asyncio.run(run())
