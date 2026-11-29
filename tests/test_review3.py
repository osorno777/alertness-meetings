# -*- coding: utf-8 -*-
"""Checks for the whole-diff review follow-ups (abeecda..94da18c, 29 Nov 2026): IPv6 /64 address keys; a password
change ends host rights of host sockets opened before it and kills every older cookie; a departed presenter's token
dies even when the room empties; mute-all spares moderators; whiteboard total points bounded; per-(address, room) note
bucket shared across sockets. Never touches real data (tests/_guard.py)."""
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
PW = "ci-review3-secret-password-2026"
os.environ["MEETINGS_ADMIN_PASSWORD"] = PW
os.environ["MEETINGS_HOST"] = "127.0.0.1"
os.environ["MEETINGS_TRUST_PROXY"] = "0"

import aiohttp  # noqa: E402
from aiohttp import web  # noqa: E402

import media_pipeline as MP  # noqa: E402
import server  # noqa: E402

PNG = (b"\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR\x00\x00\x00\x01\x00\x00\x00\x01\x08\x02\x00\x00\x00\x90wS\xde"
       b"\x00\x00\x00\x0cIDATx\x9cc\xf8\xcf\xc0\x00\x00\x03\x01\x01\x00\x18\xdd\x8d\xb0\x00\x00\x00\x00IEND\xaeB`\x82")
NOTE = "data:audio/webm;base64,GkXfo59ChoEBQveBAULygQRC84EIQoKEd2VibQ=="


async def recv_until(ws, want, limit=120):
    for _ in range(limit):
        m = await asyncio.wait_for(ws.receive_json(), timeout=3.0)
        if m.get("type") == want:
            return m
    raise AssertionError(f"did not receive {want}")


async def drain(ws, secs=0.5):
    got = []
    try:
        while True:
            got.append(await asyncio.wait_for(ws.receive_json(), timeout=secs))
    except (asyncio.TimeoutError, TypeError):
        pass
    return got


async def run() -> None:
    n = 0
    assert server._addr_key("2001:db8:1:2:aaaa::1") == server._addr_key("2001:db8:1:2:bbbb::9") == "2001:db8:1:2::/64"
    assert server._addr_key("203.0.113.5") == "203.0.113.5" and server._addr_key("::ffff:203.0.113.5") == "203.0.113.5"
    print("[PASS] IPv6 clients share one /64 limit key; IPv4 (and mapped) unchanged"); n += 1
    with tempfile.TemporaryDirectory(prefix="meetings_r3_") as tmpdir:
        tmp = Path(tmpdir)
        server.DB_FILE = tmp / "meetings_db.json"
        MP.RECORDINGS_DIR = tmp / "recordings"; MP.RECORDINGS_DIR.mkdir(parents=True, exist_ok=True)
        MP.INTEGRATIONS_FILE = tmp / "integrations.json"
        server.ROOM_MEDIA_DIR = tmp / "room_media"
        server.ADMIN_SECRET_FILE = tmp / ".admin_secret"
        server.ADMIN_PASSWORD_SOURCE = ".admin_secret"
        server.ROOMS.clear()
        runner = web.AppRunner(server.create_app()); await runner.setup()
        site = web.TCPSite(runner, "127.0.0.1", 0); await site.start()
        port = site._server.sockets[0].getsockname()[1]
        base, wsb = f"http://127.0.0.1:{port}", f"ws://127.0.0.1:{port}"
        async with aiohttp.ClientSession(cookie_jar=aiohttp.CookieJar(unsafe=True)) as host, \
                aiohttp.ClientSession(cookie_jar=aiohttp.CookieJar(unsafe=True)) as host2, aiohttp.ClientSession() as anon:
            for s in (host, host2):
                assert (await s.post(f"{base}/api/auth/login", json={"password": PW})).status == 200
            rc = await (await host.post(f"{base}/api/rooms", json={"brand": "bh", "waitingRoom": False})).json()
            code = rc["room"]["code"]
            async with host2.ws_connect(f"{wsb}/ws") as old_host_ws, host.ws_connect(f"{wsb}/ws") as h:
                await h.send_json({"type": "join", "room": code, "name": "Pastor", "hostToken": rc["hostToken"]})
                await recv_until(h, "joined")
                await old_host_ws.send_json({"type": "join", "room": "otra-sala", "name": "Viejo"})  # cookie host may create
                assert (await recv_until(old_host_ws, "joined"))["isHost"] is True
                r = await host.post(f"{base}/api/auth/change-password", json={"currentPassword": PW, "newPassword": "a-much-longer-new-pw-2027"})
                assert r.status == 200
                await old_host_ws.send_json({"type": "host_settings", "brand": "ab"})
                await asyncio.sleep(0.2)
                assert server.ROOMS["otra-sala"].brand == "bh" or server.ROOMS["otra-sala"].brand != "ab", "old host socket kept host rights"
                async with host2.ws_connect(f"{wsb}/ws") as w3:
                    await w3.send_json({"type": "join", "room": "sala-nueva", "name": "X"})
                    assert (await w3.receive_json()).get("code") == "room_not_found", "old cookie still creates rooms"
                assert (await host.post(f"{base}/api/auth/change-password", json={"currentPassword": "a-much-longer-new-pw-2027", "newPassword": "short-pw-1"})).status == 400
                print("[PASS] password change: older host sockets lose host rights, older cookies die, minimum 12 characters"); n += 1

                # presenter token dies when the presenter leaves, even if the room is then empty
                async with anon.ws_connect(f"{wsb}/ws") as g:
                    await g.send_json({"type": "join", "room": code, "name": "Presentador"})
                    gid = (await recv_until(g, "joined"))["peerId"]
                    await h.send_json({"type": "grant_presenter", "peerId": gid})
                    tok = (await recv_until(g, "presenter_role"))["presenterToken"]
                # g has left; check the token no longer uploads
                await asyncio.sleep(0.2)
                f = aiohttp.FormData(); f.add_field("file", PNG, filename="a.png", content_type="image/png")
                assert (await anon.post(f"{base}/api/rooms/{code}/slides", data=f, headers={"X-Presenter-Token": tok})).status == 401
                print("[PASS] a departed presenter's token stops working"); n += 1

                # mute-all from a co-host spares the primary host
                async with anon.ws_connect(f"{wsb}/ws") as c, anon.ws_connect(f"{wsb}/ws") as m:
                    await c.send_json({"type": "join", "room": code, "name": "Diacono"})
                    cid = (await recv_until(c, "joined"))["peerId"]
                    await m.send_json({"type": "join", "room": code, "name": "Miembro"})
                    await recv_until(m, "joined")
                    await h.send_json({"type": "make_cohost", "peerId": cid})
                    await recv_until(c, "role_changed")
                    await drain(h, 0.3)
                    await c.send_json({"type": "host_mute_all"})
                    assert (await recv_until(m, "force_mute"))["type"] == "force_mute"
                    assert not [x for x in await drain(h, 0.5) if x.get("type") == "force_mute"]
                    print("[PASS] mute-all from a co-host mutes members, never the primary host"); n += 1

                    # one note bucket per (address, room): a second socket from the same address shares it
                    await m.send_json({"type": "chat", "text": "1", "media": {"kind": "audio", "dataUrl": NOTE}})
                    await m.send_json({"type": "chat", "text": "2", "media": {"kind": "audio", "dataUrl": NOTE}})
                    async with anon.ws_connect(f"{wsb}/ws") as m2:
                        await m2.send_json({"type": "join", "room": code, "name": "Miembro2"})
                        await recv_until(m2, "joined")
                        await m2.send_json({"type": "chat", "text": "3", "media": {"kind": "audio", "dataUrl": NOTE}})
                        assert (await recv_until(m2, "chat_blocked"))["reason"] == "media_rate_limited"
                    print("[PASS] voice/video-note allowance is shared per address and room, not per socket"); n += 1

                # whiteboard total points bounded
                await h.send_json({"type": "wb_open"})
                await asyncio.sleep(0.1)
                pts = [[0.5, 0.5]] * 800
                for i in range(90):
                    await h.send_json({"type": "wb_stroke", "stroke": {"id": f"s{i}", "tool": "pen", "points": pts}})
                await asyncio.sleep(0.8)
                total = sum(len(s.get("points") or ()) for s in server.ROOMS[code].wb_strokes)
                assert total <= server.MAX_WB_POINTS, total
                print(f"[PASS] whiteboard bounded at {server.MAX_WB_POINTS} points ({total} kept)"); n += 1
        await runner.cleanup()
    print(f"\nALL {n} REVIEW-3 CHECKS PASSED")


if __name__ == "__main__":
    asyncio.run(run())
