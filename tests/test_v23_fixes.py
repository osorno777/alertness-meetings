# -*- coding: utf-8 -*-
"""One or more checks per fix of the 29 Nov 2026 v2.3 cold review (abeecda..092a3ab):
B1 password change needs the current password, is rate limited, signs out every other session, refuses .env passwords;
B2 voice/video notes: own rate limit, not replayed to joiners, a stuck peer cannot stall sends;
SF3 presenter token rotates when presenter rights end; SF4 uploads: real type by magic bytes, parts cap, PDF render bounds;
SF5 Content-Security-Policy on the page; SF6 no remote mic/camera activation, co-host cannot act on the primary host;
SF7 slide/audio URLs must name an existing file of this room; BH defaults (iVoox ticked for BH only) + recording notice;
NIT non-numeric bpm does not kill the socket. Never touches the real .admin_secret (temp dir only)."""
import os as _os, sys as _sys
_sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__)))
import _guard  # noqa: E402,F401  (refuses to run against live data)
import asyncio
import io
import os
import sys
import tempfile
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
PW = "ci-v23-secret-password-2026"
os.environ["MEETINGS_ADMIN_PASSWORD"] = PW
os.environ["MEETINGS_HOST"] = "127.0.0.1"
os.environ["MEETINGS_TRUST_PROXY"] = "0"

import aiohttp  # noqa: E402
from aiohttp import web  # noqa: E402

import media_pipeline as MP  # noqa: E402
import server  # noqa: E402

PNG = (b"\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR\x00\x00\x00\x01\x00\x00\x00\x01\x08\x02\x00\x00\x00\x90wS\xde"
       b"\x00\x00\x00\x0cIDATx\x9cc\xf8\xcf\xc0\x00\x00\x03\x01\x01\x00\x18\xdd\x8d\xb0\x00\x00\x00\x00IEND\xaeB`\x82")
SVG = b'<svg xmlns="http://www.w3.org/2000/svg"><script>alert(1)</script></svg>'
NOTE = "data:audio/webm;base64,GkXfo59ChoEBQveBAULygQRC84EIQoKEd2VibQ=="


async def recv_until(ws, want, limit=120, timeout=3.0):
    for _ in range(limit):
        m = await asyncio.wait_for(ws.receive_json(), timeout=timeout)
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


def form(*files):
    f = aiohttp.FormData()
    for name, data in files:
        f.add_field("file", data, filename=name, content_type="application/octet-stream")
    return f


async def run() -> None:
    n = 0
    with tempfile.TemporaryDirectory(prefix="meetings_v23_") as tmpdir:
        tmp = Path(tmpdir)
        server.DB_FILE = tmp / "meetings_db.json"
        MP.RECORDINGS_DIR = tmp / "recordings"; MP.RECORDINGS_DIR.mkdir(parents=True, exist_ok=True)
        MP.INTEGRATIONS_FILE = tmp / "integrations.json"
        server.ROOM_MEDIA_DIR = tmp / "room_media"
        server.ADMIN_SECRET_FILE = tmp / ".admin_secret"
        server.ROOMS.clear()
        runner = web.AppRunner(server.create_app()); await runner.setup()
        site = web.TCPSite(runner, "127.0.0.1", 0); await site.start()
        port = site._server.sockets[0].getsockname()[1]
        base, wsb = f"http://127.0.0.1:{port}", f"ws://127.0.0.1:{port}"
        jar1, jar2 = aiohttp.CookieJar(unsafe=True), aiohttp.CookieJar(unsafe=True)
        async with aiohttp.ClientSession(cookie_jar=jar1) as host, aiohttp.ClientSession(cookie_jar=jar2) as host2, \
                aiohttp.ClientSession() as anon:
            for s in (host, host2):
                assert (await s.post(f"{base}/api/auth/login", json={"password": PW})).status == 200

            # ---- B1 --------------------------------------------------------------------------------------------
            server.ADMIN_PASSWORD_SOURCE = "env"
            assert (await host.post(f"{base}/api/auth/change-password", json={"currentPassword": PW, "newPassword": "another-strong-pw-1"})).status == 409
            server.ADMIN_PASSWORD_SOURCE = ".admin_secret"
            assert (await host.post(f"{base}/api/auth/change-password", json={"newPassword": "another-strong-pw-1"})).status == 401
            assert (await host.post(f"{base}/api/auth/change-password", json={"currentPassword": "", "newPassword": "another-strong-pw-1"})).status == 401
            server._LOGIN_FAILS.clear()
            st = [(await host.post(f"{base}/api/auth/change-password", json={"currentPassword": f"wrong{i}", "newPassword": "another-strong-pw-1"})).status for i in range(6)]
            assert st == [401] * 5 + [429], st
            server._LOGIN_FAILS.clear()
            r = await host.post(f"{base}/api/auth/change-password", json={"currentPassword": PW, "newPassword": "another-strong-pw-1"})
            assert r.status == 200
            assert (await (await host.get(f"{base}/api/auth/status")).json())["authenticated"] is True, "caller keeps a session"
            assert (await (await host2.get(f"{base}/api/auth/status")).json())["authenticated"] is False, "other sessions must end"
            assert (await host.post(f"{base}/api/auth/change-password", json={"currentPassword": "another-strong-pw-1", "newPassword": PW})).status == 200
            assert (await host2.post(f"{base}/api/auth/login", json={"password": PW})).status == 200
            print("[PASS] B1 current password required (empty/missing 401), 5 wrong -> 429, all other sessions signed out, .env password -> 409"); n += 1

            rc = await (await host.post(f"{base}/api/rooms", json={"brand": "bh", "title": "Culto", "waitingRoom": False})).json()
            code, htok = rc["room"]["code"], rc["hostToken"]
            async with host.ws_connect(f"{wsb}/ws") as h, anon.ws_connect(f"{wsb}/ws") as g, anon.ws_connect(f"{wsb}/ws") as g2:
                await h.send_json({"type": "join", "room": code, "name": "Pastor", "hostToken": htok})
                hid = (await recv_until(h, "joined"))["peerId"]
                await g.send_json({"type": "join", "room": code, "name": "Hermano"})
                gid = (await recv_until(g, "joined"))["peerId"]

                # ---- B2 ----------------------------------------------------------------------------------------
                codes = []
                # one shared allowance per (address, room): burst 8 (a few people on one Wi-Fi), then 1 per 5 s
                for i in range(9):
                    await g.send_json({"type": "chat", "text": f"nota {i}", "media": {"kind": "audio", "dataUrl": NOTE}})
                got = await drain(g, 0.6)
                notes = [m for m in got if m.get("type") == "chat" and m["message"].get("media")]
                blocked = [m for m in got if m.get("type") == "chat_blocked" and m.get("reason") == "media_rate_limited"]
                assert len(notes) == 8 and len(blocked) == 1, (len(notes), len(blocked))
                await g2.send_json({"type": "join", "room": code, "name": "Nuevo"})
                j = await recv_until(g2, "joined")
                assert all("media" not in m for m in j["chat"]) and any(m.get("mediaKind") == "audio" for m in j["chat"]), j["chat"]
                class Stuck:
                    closed = False
                    async def send_json(self, payload):
                        await asyncio.sleep(30)
                    async def close(self, **kw):
                        self.closed = True
                server.SEND_TIMEOUT_SEC, old_t = 0.3, server.SEND_TIMEOUT_SEC
                t0 = time.monotonic(); await server.send_json(Stuck(), {"type": "x"}); dt = time.monotonic() - t0
                server.SEND_TIMEOUT_SEC = old_t
                assert dt < 1.5, dt
                print("[PASS] B2 notes: shared per address+room (burst 8), joiners get no clip bytes, a stuck peer times out instead of stalling"); n += 1

                # ---- SF6 consent + primary-host guard -----------------------------------------------------------
                await h.send_json({"type": "host_unmute", "peerId": gid})
                assert (await recv_until(g, "ask_unmute"))["type"] == "ask_unmute"
                await h.send_json({"type": "host_start_video", "peerId": gid})
                assert (await recv_until(g, "ask_start_video"))["type"] == "ask_start_video"
                await h.send_json({"type": "make_cohost", "peerId": gid})
                await recv_until(g, "role_changed")
                await drain(h, 0.4)
                for t in ("host_mute", "host_unmute", "host_stop_video", "host_start_video", "host_ask_unmute"):
                    await g.send_json({"type": t, "peerId": hid})
                await g.send_json({"type": "rename", "peerId": hid, "name": "Hackeado"})
                got_h = await drain(h, 0.6)
                assert not [m for m in got_h if m.get("type") in ("force_mute", "ask_unmute", "force_stop_video", "ask_start_video", "force_unmute", "force_start_video")], got_h
                assert server.ROOMS[code].peers[hid].name == "Pastor"
                print("[PASS] SF6 unmute/camera-on are requests only; a co-host cannot mute, stop, ask or rename the primary host"); n += 1

                # ---- SF3 presenter token rotation --------------------------------------------------------------
                await h.send_json({"type": "grant_presenter", "peerId": (await recv_until(g2, "presenter_role", limit=1) if False else None) or j["peerId"]})
                ptok = (await recv_until(g2, "presenter_role"))["presenterToken"]
                r = await anon.post(f"{base}/api/rooms/{code}/slides", data=form(("a.png", PNG)), headers={"X-Presenter-Token": ptok})
                assert r.status == 200
                await h.send_json({"type": "revoke_presenter", "peerId": j["peerId"]})
                await recv_until(g2, "presenter_role")
                await asyncio.sleep(0.2)
                r = await anon.post(f"{base}/api/rooms/{code}/slides", data=form(("b.png", PNG)), headers={"X-Presenter-Token": ptok})
                assert r.status == 401, r.status
                print("[PASS] SF3 a revoked presenter's token stops working"); n += 1

                # ---- SF4 uploads --------------------------------------------------------------------------------
                r = await host.post(f"{base}/api/rooms/{code}/slides", data=form(("evil.pdf", SVG)))
                assert r.status == 400 and (await r.json())["error"] == "file_content_does_not_match_type"
                r = await host.post(f"{base}/api/rooms/{code}/slides", data=form(("evil.png", b"<html><script>x</script>")))
                assert r.status == 400
                r = await host.post(f"{base}/api/rooms/{code}/slides", data=form(*[(f"p{i}.png", PNG) for i in range(11)]))
                assert r.status == 400 and (await r.json())["error"] == "too_many_files"
                import pymupdf
                doc = pymupdf.open(); doc.new_page(width=14400, height=14400); pdf = doc.tobytes(); doc.close()
                r = await host.post(f"{base}/api/rooms/{code}/slides", data=form(("huge.pdf", pdf)))
                assert r.status == 200, await r.text()
                newest = sorted((server.ROOM_MEDIA_DIR / code).glob("*_p01.png"))[-1]
                pix = pymupdf.Pixmap(str(newest))
                assert max(pix.width, pix.height) <= server.PDF_MAX_PIXELS, (pix.width, pix.height)
                print(f"[PASS] SF4 SVG/HTML renamed .pdf/.png refused, >10 files refused, 14400pt PDF page rendered at {pix.width}px"); n += 1

                # ---- SF7 slide / audio URLs --------------------------------------------------------------------
                good = f"/api/rooms/{code}/media/{newest.name}"
                for bad in (f"/api/rooms/{code}/media/../../recordings/x.mp3", f"/api/rooms/{code}/media/nope.png",
                            f"/api/rooms/{code}/media/" + "a" * 200):
                    await h.send_json({"type": "present_slide", "slide": {"kind": "image", "url": bad, "id": "x" * 100000}})
                    await asyncio.sleep(0.1)
                    assert server.ROOMS[code].active_slide is None or server.ROOMS[code].active_slide.get("url") == good, bad
                await h.send_json({"type": "present_slide", "slide": {"kind": "image", "url": good, "id": "x" * 100000}})
                await asyncio.sleep(0.2)
                sl = server.ROOMS[code].active_slide
                assert sl and sl["url"] == good and len(sl["id"]) <= 24, sl
                await h.send_json({"type": "stage_audio", "action": "play", "mode": "file", "url": f"/api/rooms/{code}/media/../../x.mp3"})
                await h.send_json({"type": "stage_audio", "action": "play", "mode": "synth", "bpm": "abc", "instrument": "organ"})
                await asyncio.sleep(0.3)
                assert not h.closed, "non-numeric bpm killed the socket"
                assert (server.ROOMS[code].audio_state or {}).get("mode") != "file"
                print("[PASS] SF7 only existing files of this room can be shown/played; ids capped; bpm 'abc' harmless"); n += 1

                # ---- BH defaults + recording notice -------------------------------------------------------------
                await h.send_json({"type": "rec_status", "active": True, "destinations": ["Bautistas Históricos — iVoox", "Disco local"]})
                ru = await recv_until(g2 if not g2.closed else g, "room_updated")
                assert ru["room"].get("recordingDestinations"), ru["room"]
            presets = {p["id"]: p for p in MP.PRESET_DESTINATIONS}
            assert "bh" in presets["bh_ivoox"]["default_brands"] and "bh" in presets["bh_youtube"]["default_brands"]
            assert "bh" in presets["local_disk"]["default_brands"]
            assert all(b not in presets["bh_ivoox"]["default_brands"] for b in ("alertness", "ab"))
            print("[PASS] BH: iVoox + YouTube + local ticked by default (BH only); everyone gets the recording state"); n += 1

            # ---- SF5 CSP ------------------------------------------------------------------------------------------
            r = await anon.get(f"{base}/?brand=bh")
            csp = r.headers.get("Content-Security-Policy", "")
            assert "script-src 'self'" in csp and "'unsafe-inline'" not in csp.split("script-src", 1)[1].split(";")[0], csp
            assert "object-src 'none'" in csp and "frame-ancestors 'self'" in csp
            print("[PASS] SF5 Content-Security-Policy on the page (no inline scripts)"); n += 1
        await runner.cleanup()
    print(f"\nALL {n} V2.3 FIX CHECKS PASSED")


if __name__ == "__main__":
    asyncio.run(run())
