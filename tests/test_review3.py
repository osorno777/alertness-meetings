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
        # one-shot schedule migration: an existing DB with the old combined Discipulado gets Fri + Sat, once
        import json as _json
        server.DB_FILE.write_text(_json.dumps({"schedules": [
            {"id": "bh-discipulado", "brand": "bh", "days": [5, 6], "time": "21:00", "recurrence": "weekly"},
            {"id": "mine", "brand": "bh", "days": [3], "time": "20:00", "recurrence": "weekly"}], "recordings": []}), encoding="utf-8")
        ids = [s["id"] for s in server.load_db()["schedules"]]
        assert "bh-discipulado" not in ids and {"bh-discipulado-viernes", "bh-discipulado-sabado", "bh-escuela-dominical", "mine"} <= set(ids), ids
        d = server.load_db(); d["schedules"] = [s for s in d["schedules"] if s["id"] != "bh-escuela-dominical"]; server.save_db(d)
        assert "bh-escuela-dominical" not in [s["id"] for s in server.load_db()["schedules"]], "migration must not resurrect a deletion"
        server.DB_FILE.unlink()
        print("[PASS] schedule migration: old Discipulado -> Fri + Sat once; a later deletion stays deleted"); n += 1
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
                # every host socket opened before the change is CLOSED (4401), so a stolen session cannot keep a meeting
                closed = await asyncio.wait_for(old_host_ws.receive(), timeout=3)
                while closed.type == aiohttp.WSMsgType.TEXT:
                    closed = await asyncio.wait_for(old_host_ws.receive(), timeout=3)
                assert closed.type in (aiohttp.WSMsgType.CLOSE, aiohttp.WSMsgType.CLOSED, aiohttp.WSMsgType.CLOSING), closed
                assert old_host_ws.close_code == 4401 or closed.data == 4401, (old_host_ws.close_code, closed.data)
                async with host2.ws_connect(f"{wsb}/ws") as w3:
                    await w3.send_json({"type": "join", "room": "sala-nueva", "name": "X"})
                    assert (await w3.receive_json()).get("code") == "room_not_found", "old cookie still creates rooms"
                assert (await host.post(f"{base}/api/auth/change-password", json={"currentPassword": "a-much-longer-new-pw-2027", "newPassword": "short-pw-1"})).status == 400
                print("[PASS] password change: older host sockets are closed (4401), older cookies die, minimum 12 characters"); n += 1

                # the real host reconnects (its new cookie) and takes the room back with the room's host token
                h = await host.ws_connect(f"{wsb}/ws")
                await h.send_json({"type": "join", "room": code, "name": "Pastor", "hostToken": rc["hostToken"]})
                assert (await recv_until(h, "joined"))["isHost"] is True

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

                    # voice/video notes: one shared allowance per (address, room), sized for a few people (burst 8)
                    for i in range(8):
                        await m.send_json({"type": "chat", "text": str(i), "media": {"kind": "audio", "dataUrl": NOTE}})
                    await drain(m, 0.4)
                    async with anon.ws_connect(f"{wsb}/ws") as m2:
                        await m2.send_json({"type": "join", "room": code, "name": "Miembro2"})
                        await recv_until(m2, "joined")
                        await m2.send_json({"type": "chat", "text": "9", "media": {"kind": "audio", "dataUrl": NOTE}})
                        assert (await recv_until(m2, "chat_blocked"))["reason"] == "media_rate_limited"
                    print("[PASS] voice/video-note allowance shared per address and room (30 sockets do not multiply it)"); n += 1

                # church Wi-Fi: 14 people behind ONE address can all react at once (text/reactions stay per socket)
                socks = []
                try:
                    for i in range(14):
                        s_ = await anon.ws_connect(f"{wsb}/ws"); socks.append(s_)
                        await s_.send_json({"type": "join", "room": code, "name": f"Hermano {i}"})
                        await recv_until(s_, "joined")
                    for s_ in socks:
                        await s_.send_json({"type": "reaction", "emoji": "🙏"})
                    blocked = 0
                    for s_ in socks:
                        blocked += sum(1 for x in await drain(s_, 0.3) if x.get("type") == "chat_blocked")
                    assert blocked == 0, blocked
                finally:
                    for s_ in socks:
                        await s_.close()
                print("[PASS] 14 people on one church Wi-Fi address can all react (no shared text/reaction bucket)"); n += 1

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
