# -*- coding: utf-8 -*-
"""Self-contained CI smoke test for Reuniones Bautistas Históricos / Alertness Meetings v2.1."""
import asyncio
import os
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

# Configure isolated test environment BEFORE importing server/media_pipeline
TEST_ADMIN_PW = "ci-smoke-secret-password-2026"
os.environ["MEETINGS_ADMIN_PASSWORD"] = TEST_ADMIN_PW
os.environ["MEETINGS_HOST"] = "127.0.0.1"

import aiohttp
from aiohttp import web

import media_pipeline as MP
import server


async def run_tests() -> None:
    with tempfile.TemporaryDirectory(prefix="meetings_ci_") as tmpdir:
        tmp = Path(tmpdir)
        orig_db, orig_rec_dir, orig_int = server.DB_FILE, MP.RECORDINGS_DIR, MP.INTEGRATIONS_FILE
        server.DB_FILE = tmp / "meetings_db.json"
        MP.RECORDINGS_DIR = tmp / "recordings"
        MP.RECORDINGS_DIR.mkdir(parents=True, exist_ok=True)
        MP.INTEGRATIONS_FILE = tmp / "integrations.json"
        server.ROOMS.clear()

        app = server.create_app()
        runner = web.AppRunner(app)
        await runner.setup()
        site = web.TCPSite(runner, "127.0.0.1", 0)
        await site.start()
        port = site._server.sockets[0].getsockname()[1]
        base = f"http://127.0.0.1:{port}"
        ws_base = f"ws://127.0.0.1:{port}"

        try:
            # --- 1. Unauthenticated security checks ---
            async with aiohttp.ClientSession() as anon:
                r = await anon.get(f"{base}/api/health")
                h = await r.json()
                assert r.status == 200 and h["ok"] and h["version"] == "2.1" and h["authRequired"] is True
                assert r.headers.get("X-Content-Type-Options") == "nosniff"
                assert r.headers.get("X-Frame-Options") == "SAMEORIGIN"

                # Every host-only route must reject unauthenticated callers with 401
                assert (await anon.post(f"{base}/api/rooms", json={"code": "culto-dominical"})).status == 401
                assert (await anon.post(f"{base}/api/schedules", json={"title": "Rogue"})).status == 401
                assert (await anon.delete(f"{base}/api/schedules/bh-domingo")).status == 401
                assert (await anon.get(f"{base}/api/recordings")).status == 401
                assert (await anon.get(f"{base}/api/integrations")).status == 401
                assert (await anon.post(f"{base}/api/integrations", json={"youtube_privacy": "public"})).status == 401

                # Unauthenticated /ws MUST NOT be able to squat/create a non-existent room
                async with anon.ws_connect(f"{ws_base}/ws") as ws_squat:
                    await ws_squat.send_json({"type": "join", "room": "culto-dominical", "brand": "bh", "name": "Squatter"})
                    err = await ws_squat.receive_json()
                    assert err == {"type": "error", "code": "room_not_found"}, f"Expected room_not_found, got {err}"

                # Public routes still work for guests
                assert (await anon.get(f"{base}/?brand=bh")).status == 200
                assert (await anon.get(f"{base}/manifest.webmanifest?brand=bh")).status == 200
                assert (await anon.get(f"{base}/download/windows?brand=bh&room=culto-dominical")).status == 200
                print("[PASS] Unauthenticated 401 locks + anti-squat + public guest routes")

            # --- 2. Host Auth Login + Protected Routes + Passcode Stripping ---
            jar = aiohttp.CookieJar(unsafe=True)
            async with aiohttp.ClientSession(cookie_jar=jar) as host, aiohttp.ClientSession() as guest:
                # Wrong password -> 401
                assert (await host.post(f"{base}/api/auth/login", json={"password": "wrong"})).status == 401
                # Correct password -> 200 + HttpOnly cookie
                lr = await host.post(f"{base}/api/auth/login", json={"password": TEST_ADMIN_PW})
                assert lr.status == 200 and (await lr.json())["authenticated"] is True
                assert (await (await host.get(f"{base}/api/auth/status")).json())["authenticated"] is True

                # Create recurring schedule with passcode; verify guest does NOT see passcode
                cr = await host.post(f"{base}/api/schedules", json={
                    "brand": "bh", "title": "Estudio Privado", "code": "priv-room",
                    "recurrence": "weekly", "days": [0, 3], "time": "19:00",
                    "waitingRoom": True, "passcode": "TOPSECRET",
                })
                assert cr.status == 200
                sid = (await cr.json())["schedule"]["id"]

                guest_schs = (await (await guest.get(f"{base}/api/schedules?brand=bh")).json())["schedules"]
                gs = next(x for x in guest_schs if x["id"] == sid)
                assert gs["hasPasscode"] is True and gs["passcode"] == "", f"Passcode leaked to guest: {gs}"
                ics_guest = await (await guest.get(f"{base}/api/schedules/{sid}/ics")).text()
                assert "BEGIN:VCALENDAR" in ics_guest and "TOPSECRET" not in ics_guest
                ics_host = await (await host.get(f"{base}/api/schedules/{sid}/ics")).text()
                assert "TOPSECRET" in ics_host

                assert (await host.delete(f"{base}/api/schedules/{sid}")).status == 200
                print("[PASS] Host login cookie + schedule CRUD + guest passcode redaction")

                # --- 3. Integrations masking ---
                integ = await (await host.get(f"{base}/api/integrations")).json()
                assert "youtube_stream_key" not in integ and "facebook_access_token" not in integ
                print("[PASS] Authenticated /api/integrations masked cleanly")

                # --- 4. Real ffmpeg recording + MP4 protected vs published MP3 public ---
                ff = MP.find_ffmpeg()
                if ff:
                    sample_webm = tmp / "sample.webm"
                    subprocess.run([
                        ff, "-y", "-f", "lavfi", "-i", "color=c=navy:s=320x240:d=1",
                        "-f", "lavfi", "-i", "sine=frequency=440:duration=1",
                        "-c:v", "libvpx", "-c:a", "libopus", str(sample_webm),
                    ], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
                    form = aiohttp.FormData()
                    form.add_field("title", "CI Sermon Test")
                    form.add_field("roomCode", "ci-rec")
                    form.add_field("brand", "bh")
                    form.add_field("file", sample_webm.read_bytes(), filename="sample.webm", content_type="video/webm")
                    up = await (await host.post(f"{base}/api/recordings", data=form)).json()
                    rec_id = up["recording"]["id"]
                    ready = None
                    for _ in range(30):
                        await asyncio.sleep(0.4)
                        recs = (await (await host.get(f"{base}/api/recordings")).json())["recordings"]
                        found = next((x for x in recs if x["id"] == rec_id), None)
                        if found and found["status"] == "ready":
                            ready = found
                            break
                    assert ready and ready["mp4"] and ready["mp3"], f"Conversion failed: {ready}"
                    # Guest CANNOT download MP4/WebM (401), CAN download iVoox-published MP3 (200)
                    assert (await guest.get(f"{base}/recordings/{ready['mp4']}")).status == 401
                    assert (await guest.get(f"{base}/recordings/{ready['webm']}")).status == 401
                    assert (await host.get(f"{base}/recordings/{ready['mp4']}")).status == 200
                    # auto-feed is OFF by default: the MP3 stays private until the host publishes it to the feed
                    assert ready.get("ivooxPublished") is not True
                    assert (await guest.get(f"{base}/recordings/{ready['mp3']}")).status != 200
                    pub = await host.post(f"{base}/api/recordings/{rec_id}/publish", json={"target": "ivoox", "enabled": True})
                    assert pub.status == 200
                    assert (await guest.get(f"{base}/recordings/{ready['mp3']}")).status == 200
                    rss = await (await guest.get(f"{base}/feed/ivoox.xml")).text()
                    root = ET.fromstring(rss)
                    assert any(ready["mp3"] in e.attrib.get("url", "") for e in root.findall(".//enclosure"))
                    print("[PASS] ffmpeg WebM -> MP4 (host-only) + MP3 private by default, public only after host publishes to iVoox RSS")

                # --- 5. 2-client WebSocket signaling ---
                rc = await (await host.post(f"{base}/api/rooms", json={
                    "brand": "bh", "title": "Culto Prueba", "waitingRoom": True,
                })).json()
                code, htok = rc["room"]["code"], rc["hostToken"]

                async with host.ws_connect(f"{ws_base}/ws") as wsh, guest.ws_connect(f"{ws_base}/ws") as wsg:
                    await wsh.send_json({"type": "join", "room": code, "brand": "bh", "name": "Pastor", "hostToken": htok})
                    hj = await wsh.receive_json()
                    assert hj["type"] == "joined" and hj["isHost"] is True
                    _ = await wsh.receive_json()  # initial waiting_queue

                    await wsg.send_json({"type": "join", "room": code, "brand": "bh", "name": "Invitado"})
                    gw = await wsg.receive_json()
                    assert gw["type"] == "waiting"
                    gid = gw["peerId"]
                    wq = await wsh.receive_json()
                    assert wq["type"] == "waiting_queue" and len(wq["queue"]) == 1

                    await wsh.send_json({"type": "admit_all"})
                    gj = await wsg.receive_json()
                    assert gj["type"] == "joined" and gj["isHost"] is False
                    for _ in range(2):
                        await wsh.receive_json()

                    # Rename by host + DM chat + Reaction + End for All
                    await wsh.send_json({"type": "rename", "peerId": gid, "name": "Hermano Luis"})
                    assert (await wsh.receive_json())["peer"]["name"] == "Hermano Luis"
                    assert (await wsg.receive_json())["peer"]["name"] == "Hermano Luis"

                    await wsh.send_json({"type": "chat", "to": gid, "text": "Bienvenido"})
                    assert (await wsh.receive_json())["message"]["to"] == gid
                    assert (await wsg.receive_json())["message"]["text"] == "Bienvenido"

                    await wsg.send_json({"type": "reaction", "emoji": "🙏"})
                    assert (await wsh.receive_json())["emoji"] == "🙏"
                    assert (await wsg.receive_json())["emoji"] == "🙏"

                    await wsh.send_json({"type": "host_end"})
                    assert (await wsg.receive_json())["type"] == "meeting_ended"
                print("[PASS] 2-client WebSocket: Waiting Room -> Admit All -> Rename -> DM -> Reaction -> End")
        finally:
            await runner.cleanup()
            server.DB_FILE, MP.RECORDINGS_DIR, MP.INTEGRATIONS_FILE = orig_db, orig_rec_dir, orig_int

    print("\nALL_SMOKE_TESTS_PASSED")


if __name__ == "__main__":
    asyncio.run(run_tests())
