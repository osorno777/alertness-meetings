# -*- coding: utf-8 -*-
"""2 Dec 2026 (John, after the Bengali test meeting):
v2.12 a Bengali keyboard types the entry password's digits as Bengali digits: accepted;
v2.13 'We only need one room in BH': every BH code is reunion-bh; a pasted stream address is never a room;
v2.14 BH Room 1/2/3 (reunion-bh, reunion-bh-2, reunion-bh-3): fixed rooms, brand BH, no passcode, BH entry password."""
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
PW = "ci-v214-secret-password-2026"
os.environ["MEETINGS_ADMIN_PASSWORD"] = PW
os.environ["MEETINGS_HOST"] = "127.0.0.1"
os.environ["MEETINGS_TRUST_PROXY"] = "0"

import aiohttp  # noqa: E402
from aiohttp import web  # noqa: E402

import media_pipeline as MP  # noqa: E402
import server  # noqa: E402

BH = {"Host": "meet.bautistashistoricos.com"}
GPW = "Prueba2027"


async def recv_until(ws, want, limit=60):
    for _ in range(limit):
        m = await asyncio.wait_for(ws.receive_json(), timeout=3.0)
        if m.get("type") == want:
            return m
    raise AssertionError(f"did not receive {want}")


async def run() -> None:
    n = 0
    # --- pure functions ---
    N = server._norm_pw
    for typed in ("prueba২০২৭", "PRUEBA2027", " prueba 2027 ", "ｐｒｕｅｂａ２０２７", "prueba​٢٠٢٧", "prueba२०२७"):
        assert N(typed) == N(GPW), (typed, N(typed))
    assert N("prueba2028") != N(GPW)
    print("[PASS] entry password: Bengali/Arabic/Devanagari/full-width digits, spaces, invisible marks, case"); n += 1

    rc = server.room_code_for
    assert rc("bh", "") == "reunion-bh" and rc("bh", "culto-adoracion") == "reunion-bh"
    assert rc("bh", "rtmps://live-api-s.facebook.com:443/rtmp/") == "reunion-bh"
    assert rc("bh", "reunion-bh-2") == "reunion-bh-2" and rc("bh", "reunion-bh-3") == "reunion-bh-3"
    assert rc("alertness", "reunion-bh-2") == "reunion-bh-2"  # a fixed room keeps its code from any site
    assert rc("alertness", "rtmps://a.rtmp.youtube.com/live2") == ""
    assert rc("alertness", "rtmpsartmpyoutubecomlive2abcd-efgh") == "", "the client's punctuation-free form"
    assert rc("alertness", "rtmpslive-api-sfacebookcom443rtmp") == ""
    assert rc("alertness", "abc-defg-hij") == "abc-defg-hij"
    assert server._main_room_brand("reunion-bh-2") == "bh" and server._main_room_brand("reunion-aai") == "alertness"
    print("[PASS] room_code_for: BH always one of its three rooms; stream addresses never a room"); n += 1

    with tempfile.TemporaryDirectory(prefix="meetings_v214_") as tmpdir:
        tmp = Path(tmpdir)
        server.DB_FILE = tmp / "meetings_db.json"
        MP.RECORDINGS_DIR = tmp / "recordings"; MP.RECORDINGS_DIR.mkdir(parents=True, exist_ok=True)
        MP.INTEGRATIONS_FILE = tmp / "integrations.json"
        server.ROOM_MEDIA_DIR = tmp / "room_media"
        server.ROOMS.clear()
        server.GUEST_PASSWORDS.update({"bh": GPW, "ab": "", "alertness": ""})
        runner = web.AppRunner(server.create_app()); await runner.setup()
        site = web.TCPSite(runner, "127.0.0.1", 0); await site.start()
        port = site._server.sockets[0].getsockname()[1]
        base, wsb = f"http://127.0.0.1:{port}", f"ws://127.0.0.1:{port}"
        async with aiohttp.ClientSession(cookie_jar=aiohttp.CookieJar(unsafe=True)) as john, aiohttp.ClientSession() as guest:
            assert (await john.post(f"{base}/api/auth/login", json={"password": PW})).status == 200
            # the host opens BH Room 2 (a passcode box autofilled must not stick); a pasted stream URL from AAI is ignored
            r2 = await (await john.post(f"{base}/api/rooms", json={"code": "reunion-bh-2", "passcode": "1234", "brand": "alertness"}, headers=BH)).json()
            assert r2["room"]["code"] == "reunion-bh-2" and server.ROOMS["reunion-bh-2"].brand == "bh", r2
            assert server.ROOMS["reunion-bh-2"].passcode == ""
            async with john.ws_connect(f"{wsb}/ws", headers=BH) as j:
                await j.send_json({"type": "join", "room": "reunion-bh-2", "name": "Pastor John", "hostToken": r2["hostToken"]})
                await recv_until(j, "joined")
                async with guest.ws_connect(f"{wsb}/ws", headers=BH) as g:
                    # the BH entry password still applies in Room 2, even if the guest claims another brand
                    await g.send_json({"type": "join", "room": "reunion-bh-2", "brand": "alertness", "name": "Philip"})
                    assert (await g.receive_json()).get("code") == "site_password_required"
                    # typed with Bengali digits: accepted, then the waiting room
                    await g.send_json({"type": "join", "room": "reunion-bh-2", "name": "Philip", "sitePassword": "prueba২০২৭"})
                    m = await g.receive_json()
                    assert m["type"] == "waiting" and m["room"]["code"] == "reunion-bh-2", m
            print("[PASS] BH Room 2: brand BH, no passcode, BH entry password (Bengali digits accepted), waiting room"); n += 1
        await runner.cleanup()
    print(f"\nALL {n} V2.14 CHECKS PASSED")


if __name__ == "__main__":
    asyncio.run(run())
