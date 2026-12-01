# -*- coding: utf-8 -*-
"""v2.6h re-entry (John 30 Nov 2026: Pamela dropped out and was stuck in the waiting room): someone admitted once comes
back into the same meeting without waiting; a removed person waits again; a made-up pass waits."""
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
PW = "ci-rejoin-secret-password-2026"
os.environ["MEETINGS_ADMIN_PASSWORD"] = PW
os.environ["MEETINGS_HOST"] = "127.0.0.1"
os.environ["MEETINGS_TRUST_PROXY"] = "0"

import aiohttp  # noqa: E402
from aiohttp import web  # noqa: E402
import media_pipeline as MP  # noqa: E402
import server  # noqa: E402

BH = {"Host": "meet.bautistashistoricos.com"}
GPW = "placeholder-bh-entry"


async def recv_until(ws, wants, limit=80):
    for _ in range(limit):
        m = (await asyncio.wait_for(ws.receive(), timeout=4.0)).json()
        if m.get("type") in wants:
            return m
    raise AssertionError(f"did not receive {wants}")


async def run() -> None:
    n = 0
    with tempfile.TemporaryDirectory(prefix="meetings_rejoin_") as tmpdir:
        tmp = Path(tmpdir)
        server.DB_FILE = tmp / "meetings_db.json"
        MP.RECORDINGS_DIR = tmp / "recordings"; MP.RECORDINGS_DIR.mkdir(parents=True, exist_ok=True)
        MP.INTEGRATIONS_FILE = tmp / "integrations.json"
        server.ROOM_MEDIA_DIR = tmp / "room_media"
        server.ROOMS.clear()
        server.GUEST_PASSWORDS.update({"bh": GPW, "ab": "", "alertness": ""})
        server.TURN_KEY_ID = server.TURN_KEY_TOKEN = ""
        runner = web.AppRunner(server.create_app()); await runner.setup()
        site = web.TCPSite(runner, "127.0.0.1", 0); await site.start()
        port = site._server.sockets[0].getsockname()[1]
        base, wsb = f"http://127.0.0.1:{port}", f"ws://127.0.0.1:{port}"
        async with aiohttp.ClientSession(cookie_jar=aiohttp.CookieJar(unsafe=True)) as john, aiohttp.ClientSession() as anon:
            assert (await john.post(f"{base}/api/auth/login", json={"password": PW})).status == 200
            r1 = await (await john.post(f"{base}/api/rooms", json={"title": "Culto", "waitingRoom": True}, headers=BH)).json()
            code = r1["room"]["code"]
            j = await john.ws_connect(f"{wsb}/ws", headers=BH)
            await j.send_json({"type": "join", "room": code, "name": "Pastor John", "hostToken": r1["hostToken"]})
            await recv_until(j, {"joined"})

            async def guest(token=""):
                g = await anon.ws_connect(f"{wsb}/ws", headers=BH)
                await g.send_json({"type": "join", "room": code, "name": "Pamela", "sitePassword": GPW, "rejoinToken": token})
                return g, await recv_until(g, {"waiting", "joined"})

            g, m = await guest()
            assert m["type"] == "waiting", m
            await j.send_json({"type": "admit", "peerId": m["peerId"]})
            gj = await recv_until(g, {"joined"})
            tok = gj.get("rejoinToken")
            assert tok and len(tok) >= 20, gj.get("rejoinToken")
            print("[PASS] first entry waits; once admitted, the guest gets a re-entry pass"); n += 1

            await g.close()
            await asyncio.sleep(0.3)
            g, m = await guest(tok)
            assert m["type"] == "joined" and m.get("rejoinToken") == tok, m.get("type")
            print("[PASS] she drops out and comes back with the pass: straight in, no waiting room"); n += 1

            g2, m2 = await guest("made-up-pass-1234567890")
            assert m2["type"] == "waiting", m2["type"]
            await j.send_json({"type": "deny", "peerId": m2["peerId"]})
            await g2.close()
            print("[PASS] a made-up pass still waits"); n += 1

            await j.send_json({"type": "host_kick", "peerId": m["peerId"]})
            await recv_until(g, {"kicked"})
            await asyncio.sleep(0.3)
            g3, m3 = await guest(tok)
            assert m3["type"] == "waiting", m3["type"]
            print("[PASS] a removed person's pass is cancelled: the waiting room applies again"); n += 1
            for w in (j, g3):
                await w.close()
        await runner.cleanup()
    print(f"ALL {n} REJOIN CHECKS PASSED")


if __name__ == "__main__":
    asyncio.run(run())
