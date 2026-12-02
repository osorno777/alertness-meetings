# -*- coding: utf-8 -*-
"""29 Nov 2026 first live test: two hosts got two random rooms and guests could not find either. Now:
an empty room box = the site's main room for hosts; a second host joins the SAME room as co-host; a guest with an empty
box lands in the running room (main room, or the one schedule room that is live); before any host opens it the guest
gets room_not_found (the page then retries)."""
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
PW = "ci-one-room-secret-password-2026"
os.environ["MEETINGS_ADMIN_PASSWORD"] = PW
os.environ["MEETINGS_HOST"] = "127.0.0.1"
os.environ["MEETINGS_TRUST_PROXY"] = "0"

import aiohttp  # noqa: E402
from aiohttp import web  # noqa: E402

import media_pipeline as MP  # noqa: E402
import server  # noqa: E402

BH = {"Host": "meet.bautistashistoricos.com"}
GPW = "placeholder-bh-entry"


async def recv_until(ws, want, limit=60):
    for _ in range(limit):
        m = await asyncio.wait_for(ws.receive_json(), timeout=3.0)
        if m.get("type") == want:
            return m
    raise AssertionError(f"did not receive {want}")


async def run() -> None:
    n = 0
    with tempfile.TemporaryDirectory(prefix="meetings_one_") as tmpdir:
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
        jar = lambda: aiohttp.CookieJar(unsafe=True)  # noqa: E731
        async with aiohttp.ClientSession(cookie_jar=jar()) as john, aiohttp.ClientSession(cookie_jar=jar()) as valentin, \
                aiohttp.ClientSession() as guest:
            for s in (john, valentin):
                assert (await s.post(f"{base}/api/auth/login", json={"password": PW})).status == 200

            # guest first, nothing running: room_not_found (the page keeps retrying)
            async with guest.ws_connect(f"{wsb}/ws", headers=BH) as g0:
                await g0.send_json({"type": "join", "room": "", "name": "Pamela", "sitePassword": GPW})
                assert (await g0.receive_json()).get("code") == "room_not_found"
            print("[PASS] guest before any host: room_not_found (page retries), no host prompt"); n += 1

            # both pastors press Iniciar with an EMPTY box -> the same main room
            # an auto-filled passcode box must never lock the main room (29 Nov 22:5x)
            r1 = await (await john.post(f"{base}/api/rooms", json={"title": "Culto", "passcode": "autofilled"}, headers=BH)).json()
            assert r1["room"]["code"] == "reunion-bh", r1
            assert server.ROOMS["reunion-bh"].passcode == "", "the main room must not take a passcode"
            async with john.ws_connect(f"{wsb}/ws", headers=BH) as j:
                await j.send_json({"type": "join", "room": r1["room"]["code"], "name": "Pastor John", "hostToken": r1["hostToken"]})
                jj = await recv_until(j, "joined"); assert jj["isHost"] is True
                # TURN: without a key only STUN is handed out; the key itself is never in any message
                assert jj["iceServers"] == server.STUN_ONLY, jj["iceServers"]
                # (per-participant TURN credentials and their revocation: tests/test_ab1554.py)
                r2 = await (await valentin.post(f"{base}/api/rooms", json={"title": "Culto"}, headers=BH)).json()
                assert r2["room"]["code"] == "reunion-bh" and r2["existing"] is True, r2
                async with valentin.ws_connect(f"{wsb}/ws", headers=BH) as v:
                    await v.send_json({"type": "join", "room": r2["room"]["code"], "name": "Pastor Valentín", "hostToken": r2["hostToken"]})
                    vj = await recv_until(v, "joined")
                    assert vj["isHost"] is False and vj["isCoHost"] is True, vj
                    assert server.ROOMS["reunion-bh"].host_id == jj["peerId"], "the first pastor keeps the host seat"
                    print("[PASS] two hosts, empty box: SAME room 'reunion-bh'; the second joins as co-host"); n += 1

                    # a guest with an EMPTY box and BH2027-style password lands in that room
                    async with guest.ws_connect(f"{wsb}/ws", headers=BH) as g:
                        await g.send_json({"type": "join", "room": "", "name": "Pamela", "sitePassword": GPW})
                        m = await g.receive_json()
                        assert m["type"] in ("waiting", "joined") and m["room"]["code"] == "reunion-bh", m
                    print("[PASS] guest with an empty box + entry password reaches 'reunion-bh'"); n += 1

                    # A-B1552 (3): the ENTRY password never makes anyone host or co-host, by any route
                    room = server.ROOMS["reunion-bh"]
                    async with guest.ws_connect(f"{wsb}/ws", headers=BH) as x:
                        await x.send_json({"type": "join", "room": "", "name": "Intruso", "sitePassword": GPW, "hostToken": GPW})
                        xw = await x.receive_json()
                        assert xw["type"] == "waiting", xw  # not admitted as host: waits like any guest
                        xid = xw["peerId"]
                        await j.send_json({"type": "admit", "peerId": xid})
                        xj = await recv_until(x, "joined")
                        assert xj["isHost"] is False and xj["isCoHost"] is False and xj.get("hostToken") is None, xj
                        for msg in ({"type": "make_cohost", "peerId": xid}, {"type": "make_host", "peerId": xid},
                                    {"type": "reclaim_host"}, {"type": "host_settings", "brand": "ab", "locked": True},
                                    {"type": "admit_all"}, {"type": "host_end"}):
                            await x.send_json(msg)
                        await asyncio.sleep(0.5)
                        assert xid not in room.cohost_ids and room.host_id == jj["peerId"] and not room.locked and room.brand == "bh"
                    for pw in (GPW,):
                        assert (await guest.post(f"{base}/api/auth/login", json={"password": pw})).status == 401
                        assert (await guest.post(f"{base}/api/rooms", json={"title": "x"}, headers={**BH, "Authorization": f"Bearer {pw}"})).status == 401
                    print("[PASS] entry password: no host/co-host by join token, WS message, login or Bearer"); n += 1

                    # hymnal helper: asks at login, hosts are told, nothing is granted until a host clicks
                    async with guest.ws_connect(f"{wsb}/ws", headers=BH) as hp:
                        await hp.send_json({"type": "join", "room": "", "name": "Hermana Himnario", "sitePassword": GPW, "wantsPresent": True})
                        hw = await hp.receive_json()
                        await j.send_json({"type": "admit", "peerId": hw["peerId"]})
                        hj = await recv_until(hp, "joined")
                        assert hj["canPresent"] is False and hj.get("presenterToken") is None, "asking must not grant"
                        req = await recv_until(j, "present_request")
                        assert req["peerId"] == hw["peerId"] and req["name"] == "Hermana Himnario"
                        await j.send_json({"type": "grant_presenter", "peerId": hw["peerId"]})
                        assert (await recv_until(hp, "presenter_role"))["canPresent"] is True
                    print("[PASS] hymnal helper: request reaches the hosts; rights only after a host grants"); n += 1
            await asyncio.sleep(0.3)

            # a meeting started from the schedule ('culto-adoracion'): a guest with an empty box finds it
            server.ROOMS.clear()
            r3 = await (await john.post(f"{base}/api/rooms", json={"code": "culto-adoracion"}, headers=BH)).json()
            async with john.ws_connect(f"{wsb}/ws", headers=BH) as j2:
                await j2.send_json({"type": "join", "room": "culto-adoracion", "name": "Pastor John", "hostToken": r3["hostToken"]})
                await recv_until(j2, "joined")
                async with guest.ws_connect(f"{wsb}/ws", headers=BH) as g2:
                    await g2.send_json({"type": "join", "room": "", "name": "Hermano", "sitePassword": GPW})
                    m = await g2.receive_json()
                    assert m["room"]["code"] == "reunion-bh", m  # John 2 Dec: one room in BH, whatever the box says
            print("[PASS] a BH meeting started from the schedule is reunion-bh; an empty box finds it"); n += 1

            # review 5f51527 SF1: a lone PRIVATE room (passcode) is never revealed to an empty-box guest
            server.ROOMS.clear()
            # (AAI: since 2 Dec every BH meeting is reunion-bh, so a private room exists only on the other sites)
            r4 = await (await john.post(f"{base}/api/rooms", json={"code": "privada", "passcode": "9876", "brand": "alertness"}, headers=BH)).json()
            async with john.ws_connect(f"{wsb}/ws", headers=BH) as j3:
                await j3.send_json({"type": "join", "room": "privada", "brand": "alertness", "name": "Pastor John", "hostToken": r4["hostToken"]})
                await recv_until(j3, "joined")
                async with guest.ws_connect(f"{wsb}/ws", headers=BH) as g3:
                    await g3.send_json({"type": "join", "room": "", "brand": "alertness", "name": "X"})
                    assert (await g3.receive_json()).get("code") == "room_not_found"
                print("[PASS] a lone passcode room is not revealed to an empty-box guest"); n += 1

                # SF2: Iniciar again while guests wait does not replace the room (guests are not orphaned)
                await j3.send_json({"type": "host_settings", "waitingRoom": True})
            server.ROOMS.clear()
            r5 = await (await john.post(f"{base}/api/rooms", json={"title": "Culto"}, headers=BH)).json()
            async with guest.ws_connect(f"{wsb}/ws", headers=BH) as gw:
                await gw.send_json({"type": "join", "room": "reunion-bh", "name": "Pamela", "sitePassword": GPW})
                assert (await gw.receive_json())["type"] == "waiting"
                r6 = await (await john.post(f"{base}/api/rooms", json={"title": "Culto"}, headers=BH)).json()
                assert r6["existing"] is True and "Pamela" in [p.name for p in server.ROOMS["reunion-bh"].waiting.values()]
            print("[PASS] pressing Iniciar again keeps the waiting guests in the same room"); n += 1

            # SF3: the pastor reconnects on a new socket while the old one is still open -> takes the seat back
            server.ROOMS.clear()
            r7 = await (await john.post(f"{base}/api/rooms", json={"title": "Culto"}, headers=BH)).json()
            old = await john.ws_connect(f"{wsb}/ws", headers=BH)
            await old.send_json({"type": "join", "room": "reunion-bh", "name": "Pastor John"})
            assert (await recv_until(old, "joined"))["isHost"] is True
            async with john.ws_connect(f"{wsb}/ws", headers=BH) as new:
                await new.send_json({"type": "join", "room": "reunion-bh", "name": "Pastor John"})
                nj = await recv_until(new, "joined")
                assert nj["isCoHost"] is True
                await old.close()
                rc_ = await recv_until(new, "role_changed")
                assert rc_["isHost"] is True and server.ROOMS["reunion-bh"].host_id == nj["peerId"]
                # HIGH 1 (b9de3d9 review): a valid host TOKEN without the host login, while a host is online, is a guest
                tok = server.ROOMS["reunion-bh"].host_token
                async with guest.ws_connect(f"{wsb}/ws", headers=BH) as t:
                    await t.send_json({"type": "join", "room": "reunion-bh", "name": "Token", "hostToken": tok})
                    m = await t.receive_json()
                    assert m.get("code") == "site_password_required", m  # treated as a guest: entry password first
                    await t.send_json({"type": "join", "room": "reunion-bh", "name": "Token", "hostToken": tok, "sitePassword": GPW})
                    m = await t.receive_json()
                    assert m["type"] == "waiting", m
                assert server.ROOMS["reunion-bh"].host_id == nj["peerId"], "token holder must not take the seat"
                print("[PASS] a host token without the login cannot take the seat while a host is online (guest path)"); n += 1
            print("[PASS] a reconnected pastor takes the host seat back when the old connection drops"); n += 1


        await runner.cleanup()
    print(f"\nALL {n} ONE-ROOM CHECKS PASSED")


if __name__ == "__main__":
    asyncio.run(run())
