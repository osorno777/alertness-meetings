# -*- coding: utf-8 -*-
"""One test per fix from the 29 Nov 2026 cold security review (before public exposure at meet.alertnessai.com).
B1 room list hidden from guests; B2 waiting room holds guests with no host online; B3 no stage takeover;
B4 room cap, per-address socket cap, chat rate limit, 2 MB body cap; S1 whiteboard NaN + waiting-peer drawing;
S2 passcode brute force; S3 cross-site WebSocket; S4 DM to a departed peer; S5 no caching of /api and /recordings;
S6 stream URL validation; NIT non-ASCII password -> 401 not 500."""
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
TEST_ADMIN_PW = "ci-security-secret-password-2026"
os.environ["MEETINGS_ADMIN_PASSWORD"] = TEST_ADMIN_PW
os.environ["MEETINGS_HOST"] = "127.0.0.1"

import aiohttp  # noqa: E402
from aiohttp import web  # noqa: E402

import media_pipeline as MP  # noqa: E402
import server  # noqa: E402


async def recv_until(ws, want, limit=80):
    for _ in range(limit):
        m = await asyncio.wait_for(ws.receive_json(), timeout=3.0)
        if m.get("type") == want:
            return m
    raise AssertionError(f"did not receive {want}")


async def quiet(ws, secs=0.6):
    """Collect everything a socket receives for a short while."""
    got = []
    try:
        while True:
            got.append(await asyncio.wait_for(ws.receive_json(), timeout=secs))
    except (asyncio.TimeoutError, TypeError):
        pass
    return got


async def run() -> None:
    with tempfile.TemporaryDirectory(prefix="meetings_sec_") as tmpdir:
        tmp = Path(tmpdir)
        server.DB_FILE = tmp / "meetings_db.json"
        MP.RECORDINGS_DIR = tmp / "recordings"; MP.RECORDINGS_DIR.mkdir(parents=True, exist_ok=True)
        MP.INTEGRATIONS_FILE = tmp / "integrations.json"
        server.ROOMS.clear()
        runner = web.AppRunner(server.create_app()); await runner.setup()
        site = web.TCPSite(runner, "127.0.0.1", 0); await site.start()
        port = site._server.sockets[0].getsockname()[1]
        base, wsb = f"http://127.0.0.1:{port}", f"ws://127.0.0.1:{port}"
        n = 0
        jar = aiohttp.CookieJar(unsafe=True)
        async with aiohttp.ClientSession(cookie_jar=jar) as host, aiohttp.ClientSession() as anon:
            assert (await host.post(f"{base}/api/auth/login", json={"password": TEST_ADMIN_PW})).status == 200

            # NIT: a non-ASCII password is a plain 401, not a 500
            r = await anon.post(f"{base}/api/auth/login", json={"password": "contraseña-€"})
            assert r.status == 401, r.status; n += 1
            r = await anon.get(f"{base}/api/rooms", headers={"Authorization": "Bearer contraseña"})
            assert r.status == 200; n += 1
            # re-review NIT 7: a lone surrogate is a plain 401 too
            r = await anon.post(f"{base}/api/auth/login", data=b'{"password": "\\ud800"}', headers={"Content-Type": "application/json"})
            assert r.status == 401, r.status; n += 1
            # re-review SF1: a state-changing request from another site's page is refused even with the host cookie
            r = await host.post(f"{base}/api/integrations", json={"youtube_privacy": "public"}, headers={"Origin": "https://gold.alertnessai.com"})
            assert r.status == 403, r.status
            r = await host.post(f"{base}/api/integrations", json={"youtube_privacy": "unlisted"}, headers={"Origin": f"http://127.0.0.1:{port}"})
            assert r.status == 200, r.status
            print("[PASS] cross-site POST refused (403), same-site POST accepted; surrogate password 401"); n += 1

            # B1: a live room exists; guests see no codes, the host does
            rc = await (await host.post(f"{base}/api/rooms", json={"brand": "bh", "title": "Culto"})).json()
            code, htok = rc["room"]["code"], rc["hostToken"]
            assert rc["room"]["waitingRoom"] is True, "rooms must default to the waiting room"
            assert (await (await anon.get(f"{base}/api/rooms")).json())["rooms"] == []
            assert any(x["code"] == code for x in (await (await host.get(f"{base}/api/rooms")).json())["rooms"])
            print("[PASS] B1 live room codes hidden from guests; waiting room on by default"); n += 1

            # B2: no host online -> the guest waits, is not admitted
            async with anon.ws_connect(f"{wsb}/ws") as g:
                await g.send_json({"type": "join", "room": code, "brand": "bh", "name": "Invitado"})
                m = await g.receive_json()
                assert m["type"] == "waiting", m
                # S1 (second half): a waiting peer cannot draw or chat
                await g.send_json({"type": "chat", "text": "hola"})
                await g.send_json({"type": "wb_clear", "scope": "all"})
                assert await quiet(g, 0.4) == []
            print("[PASS] B2 waiting room holds guests when no host is online; waiting peers can do nothing"); n += 1

            # Host + guest in a room with participant sharing allowed
            async with host.ws_connect(f"{wsb}/ws") as h, anon.ws_connect(f"{wsb}/ws") as g, anon.ws_connect(f"{wsb}/ws") as g2:
                await h.send_json({"type": "join", "room": code, "brand": "bh", "name": "Pastor", "hostToken": htok})
                hj = await recv_until(h, "joined")
                await g.send_json({"type": "join", "room": code, "brand": "bh", "name": "Invitado"})
                gid = (await recv_until(g, "waiting"))["peerId"]
                await h.send_json({"type": "admit", "peerId": gid})
                await recv_until(g, "joined")
                await h.send_json({"type": "host_settings", "allowParticipantShare": True})
                await recv_until(g, "room_updated")

                # B3: the host shares; a guest can neither displace it nor claim it through "state"
                await h.send_json({"type": "screen_share", "active": True, "streamId": "s1"})
                await recv_until(g, "screen_share")
                await g.send_json({"type": "screen_share", "active": True, "streamId": "evil"})
                assert (await recv_until(g, "share_blocked"))["reason"] == "host_sharing"
                await g.send_json({"type": "state", "sharing": True})
                await recv_until(g, "peer_state")
                assert server.ROOMS[code].screen_sharer_id == hj["peerId"]
                print("[PASS] B3 a guest cannot take the stage from the host (screen_share or state)"); n += 1

                # S1: NaN / inf strokes are refused; a finite stroke is kept
                await h.send_json({"type": "screen_share", "active": False})
                await h.send_json({"type": "wb_open"})
                await recv_until(g, "wb_state")
                await h.send_json({"type": "wb_stroke", "stroke": {"tool": "line", "x1": float("nan"), "y1": 0, "x2": 1, "y2": 1}})
                await h.send_json({"type": "wb_stroke", "stroke": {"tool": "pen", "points": [["inf", 1]]}})
                await h.send_json({"type": "wb_laser", "x": float("nan"), "y": 0})
                await h.send_json({"type": "wb_stroke", "stroke": {"tool": "line", "x1": 0.1, "y1": 0.2, "x2": 9e9, "y2": 0.5}})
                st = await recv_until(g, "wb_stroke")
                assert st["stroke"]["x2"] == 2.0 and len(server.ROOMS[code].wb_strokes) == 1
                print("[PASS] S1 non-finite whiteboard values refused, wild values clamped"); n += 1

                # S4: a DM to a peer who left never becomes a public message
                await g2.send_json({"type": "join", "room": code, "brand": "bh", "name": "Otro"})
                g2id = (await recv_until(g2, "waiting"))["peerId"]
                await h.send_json({"type": "admit", "peerId": g2id})
                await recv_until(g2, "joined")
                await g2.send_json({"type": "leave"})
                await recv_until(g, "peer_left")
                await g.send_json({"type": "chat", "to": g2id, "text": "secreto"})
                assert (await recv_until(g, "chat_blocked"))["reason"] == "recipient_left"
                assert all(c["text"] != "secreto" for c in server.ROOMS[code].chat)
                print("[PASS] S4 DM to a departed peer is refused, not broadcast"); n += 1

                # B4: chat flood is rate limited
                for i in range(25):
                    await g.send_json({"type": "chat", "text": f"spam {i}"})
                got = await quiet(g, 0.8)
                assert any(m.get("type") == "chat_blocked" and m.get("reason") == "rate_limited" for m in got)
                assert sum(1 for m in got if m.get("type") == "chat") <= 12
                print("[PASS] B4 chat flood rate limited"); n += 1

            # B4: room cap and per-address socket cap
            server.MAX_PEERS_PER_ROOM, server.MAX_WAITING_PER_ROOM = 1, 1
            rc2 = await (await host.post(f"{base}/api/rooms", json={"brand": "bh", "waitingRoom": False})).json()
            async with host.ws_connect(f"{wsb}/ws") as h2, anon.ws_connect(f"{wsb}/ws") as gx:
                await h2.send_json({"type": "join", "room": rc2["room"]["code"], "brand": "bh", "name": "P", "hostToken": rc2["hostToken"]})
                await recv_until(h2, "joined")
                await gx.send_json({"type": "join", "room": rc2["room"]["code"], "brand": "bh", "name": "X"})
                assert (await gx.receive_json()) == {"type": "error", "code": "room_full"}
            server.MAX_PEERS_PER_ROOM, server.MAX_WAITING_PER_ROOM = 25, 50
            server.MAX_WS_PER_IP = 2
            async with anon.ws_connect(f"{wsb}/ws"), anon.ws_connect(f"{wsb}/ws"):
                try:
                    async with anon.ws_connect(f"{wsb}/ws"):
                        raise AssertionError("third socket from one address was accepted")
                except aiohttp.WSServerHandshakeError as e:
                    assert e.status == 429, e.status
            server.MAX_WS_PER_IP = 30
            # /api/auth/login swallows the parse error (answers 401 without reading 3 MB); a route that does not
            # catch it shows the cap itself.
            big = await anon.post(f"{base}/api/auth/login", data=b"x" * (3 * 1024 * 1024), headers={"Content-Type": "application/json"})
            assert big.status == 401, big.status
            big = await host.post(f"{base}/api/schedules", data=b"x" * (3 * 1024 * 1024), headers={"Content-Type": "application/json"})
            assert big.status == 413, big.status
            print("[PASS] B4 room full, per-address socket cap (429), 2 MB body cap (413)"); n += 1

            # S2: passcode brute force stops after 10 tries per address and room
            rc3 = await (await host.post(f"{base}/api/rooms", json={"brand": "alertness", "code": "privada-s2", "passcode": "4321"})).json()  # a private room (AAI: every BH meeting is reunion-bh since 2 Dec)
            async with host.ws_connect(f"{wsb}/ws") as h3:
                await h3.send_json({"type": "join", "room": rc3["room"]["code"], "brand": "alertness", "name": "P", "hostToken": rc3["hostToken"]})
                await recv_until(h3, "joined")
                async with anon.ws_connect(f"{wsb}/ws") as gb:
                    codes = []
                    for i in range(22):
                        await gb.send_json({"type": "join", "room": rc3["room"]["code"], "brand": "alertness", "name": "B", "passcode": f"{i:04d}"})
                        codes.append((await gb.receive_json())["code"])
                    assert codes[:20] == ["bad_passcode"] * 20 and codes[20:] == ["too_many_attempts"] * 2, codes
                    await gb.send_json({"type": "join", "room": rc3["room"]["code"], "brand": "alertness", "name": "B", "passcode": "4321"})
                    assert (await gb.receive_json())["code"] == "too_many_attempts"
            print("[PASS] S2 passcode guessing locked after 20 tries per address+room (even the right code waits)"); n += 1

            # S3: a WebSocket opened by a page on another site is refused
            try:
                async with anon.ws_connect(f"{wsb}/ws", headers={"Origin": "https://evil.example"}):
                    raise AssertionError("cross-site WebSocket accepted")
            except aiohttp.WSServerHandshakeError as e:
                assert e.status == 403
            async with anon.ws_connect(f"{wsb}/ws", headers={"Origin": f"http://127.0.0.1:{port}"}):
                pass
            print("[PASS] S3 cross-site WebSocket refused, same-site accepted"); n += 1

            # S5: /api and /recordings answers are never cacheable
            r = await anon.get(f"{base}/api/health")
            assert "no-store" in r.headers.get("Cache-Control", "") and "private" in r.headers["Cache-Control"]
            r = await anon.get(f"{base}/recordings/nope.mp4")
            assert "no-store" in r.headers.get("Cache-Control", ""), dict(r.headers)
            print("[PASS] S5 no-store on /api and /recordings"); n += 1

            # re-review SF2: a wrong-token /ws/stream attempt must not reset a running stream's guard
            rc5 = await (await host.post(f"{base}/api/rooms", json={"brand": "bh"})).json()
            c5 = rc5["room"]["code"]
            server._STREAMING_ROOMS.add(c5); server.ROOMS[c5].live_targets = ["YouTube Live"]
            async with anon.ws_connect(f"{wsb}/ws/stream") as s1:
                await s1.send_json({"room": c5, "hostToken": "wrong", "youtube": True})
                assert (await s1.receive_json())["type"] == "stream_error"
            await asyncio.sleep(0.2)
            assert c5 in server._STREAMING_ROOMS and server.ROOMS[c5].live_targets == ["YouTube Live"]
            server._STREAMING_ROOMS.discard(c5)
            # SF3: an oversized first stream message is dropped
            async with anon.ws_connect(f"{wsb}/ws/stream") as s2:
                await s2.send_str("x" * 5000)
                m = await s2.receive()
                assert m.type in (aiohttp.WSMsgType.CLOSE, aiohttp.WSMsgType.CLOSED, aiohttp.WSMsgType.CLOSING), m
            print("[PASS] failed stream attempts leave a running stream alone; oversized first frame dropped"); n += 1

            # NIT 11 + admit cap: transfer rotates the host token; admit stops at the room cap
            rc6 = await (await host.post(f"{base}/api/rooms", json={"brand": "bh"})).json()
            c6, t6 = rc6["room"]["code"], rc6["hostToken"]
            async with host.ws_connect(f"{wsb}/ws") as h6, anon.ws_connect(f"{wsb}/ws") as g6, anon.ws_connect(f"{wsb}/ws") as g7:
                await h6.send_json({"type": "join", "room": c6, "brand": "bh", "name": "P", "hostToken": t6})
                await recv_until(h6, "joined")
                await g6.send_json({"type": "join", "room": c6, "brand": "bh", "name": "G"})
                g6id = (await recv_until(g6, "waiting"))["peerId"]
                await h6.send_json({"type": "admit", "peerId": g6id}); await recv_until(g6, "joined")
                await g7.send_json({"type": "join", "room": c6, "brand": "bh", "name": "H"})
                await recv_until(g7, "waiting")
                server.MAX_PEERS_PER_ROOM = 2  # the room fills while g7 waits
                await h6.send_json({"type": "admit_all"})
                assert (await recv_until(h6, "admit_blocked"))["reason"] == "room_full"
                server.MAX_PEERS_PER_ROOM = 25
                await h6.send_json({"type": "make_host", "peerId": g6id})
                newtok = (await recv_until(g6, "role_changed"))["hostToken"]
                assert newtok and newtok != t6 and server.ROOMS[c6].host_token == newtok
            print("[PASS] host transfer rotates the token; admit respects the room cap"); n += 1

        # re-review SF5: private / loopback / link-local stream hosts refused
        for u in ["rtmp://127.0.0.1:6379/x", "rtmp://localhost/x", "rtmp://169.254.169.254/x", "rtmp://192.168.0.3/x", "rtmp://10.1.2.3/x"]:
            assert not server._public_rtmp_host(u), u
        assert server._public_rtmp_host("rtmp://8.8.8.8/live")
        print("[PASS] stream targets on private, loopback or link-local addresses refused"); n += 1

        # S6: only rtmp(s) network targets reach ffmpeg
        ok = ["rtmp://a.rtmp.youtube.com/live2/abcd-efgh-ijkl", "rtmps://live-api-s.facebook.com:443/rtmp/FB-1-0-AbC"]
        bad = ["file:///C:/x/.admin_secret", "C:\\x\\meetings_db.json", "tcp://127.0.0.1:22", "http://10.0.0.1/x",
               "-y", "rtmp://host/a|b", "rtmp://host/a b", "rtmp://host/../../x", "pipe:1"]
        assert all(server._safe_rtmp_url(u) for u in ok), ok
        assert not any(server._safe_rtmp_url(u) for u in bad), [u for u in bad if server._safe_rtmp_url(u)]
        assert not server._safe_stream_key("-f null") and server._safe_stream_key("abcd-1234")
        print("[PASS] S6 stream targets limited to rtmp(s) addresses"); n += 1
        await runner.cleanup()
        print(f"\nALL {n} SECURITY CHECKS PASSED")


if __name__ == "__main__":
    asyncio.run(run())
