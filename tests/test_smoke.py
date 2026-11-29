# -*- coding: utf-8 -*-
"""Self-contained CI smoke test for Reuniones Bautistas Históricos / Alertness Meetings v2.1."""
import os as _os, sys as _sys
_sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__)))
import _guard  # noqa: E402,F401  (refuses to run against live data)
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
        orig_sec, orig_rm = server.ADMIN_SECRET_FILE, server.ROOM_MEDIA_DIR
        server.DB_FILE = tmp / "meetings_db.json"
        server.ADMIN_SECRET_FILE = tmp / ".admin_secret"
        server.ROOM_MEDIA_DIR = tmp / "room_media"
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
                assert r.status == 200 and h["ok"] and h["version"] == "2.3" and h["authRequired"] is True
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

                # --- 6. 3-client Host + Co-Host + Member: Roles, Screen Share, Whiteboard, Chat Policies ---
                async def recv_until(ws, want_type, limit=60):
                    for _ in range(limit):
                        m = await asyncio.wait_for(ws.receive_json(), timeout=3.0)
                        if m.get("type") == want_type:
                            return m
                    raise AssertionError(f"Did not receive {want_type}")

                rc2 = await (await host.post(f"{base}/api/rooms", json={
                    "brand": "bh", "title": "Culto Completo", "waitingRoom": True,
                })).json()
                c2, htok2 = rc2["room"]["code"], rc2["hostToken"]

                async with (
                    host.ws_connect(f"{ws_base}/ws") as wsh,
                    guest.ws_connect(f"{ws_base}/ws") as ws1,
                    guest.ws_connect(f"{ws_base}/ws") as ws2,
                ):
                    await wsh.send_json({"type": "join", "room": c2, "brand": "bh", "name": "Pastor", "hostToken": htok2})
                    hj2 = await recv_until(wsh, "joined")
                    host_id = hj2["peerId"]

                    # Guest 1 joins -> Waiting Room -> Host admits -> Host designates Guest 1 as Co-Host
                    await ws1.send_json({"type": "join", "room": c2, "brand": "bh", "name": "Diacono"})
                    gw1 = await recv_until(ws1, "waiting")
                    g1_id = gw1["peerId"]
                    await wsh.send_json({"type": "admit", "peerId": g1_id})
                    await recv_until(ws1, "joined")

                    await wsh.send_json({"type": "make_cohost", "peerId": g1_id})
                    rc_msg = await recv_until(ws1, "role_changed")
                    assert rc_msg["isCoHost"] is True and rc_msg["isHost"] is False

                    # Guest 2 arrives -> Waiting Room -> CO-HOST receives waiting_queue and admits Guest 2!
                    await ws2.send_json({"type": "join", "room": c2, "brand": "bh", "name": "Miembro"})
                    gw2 = await recv_until(ws2, "waiting")
                    g2_id = gw2["peerId"]
                    wq_co = await recv_until(ws1, "waiting_queue")
                    assert any(x["peerId"] == g2_id for x in wq_co["queue"])
                    await ws1.send_json({"type": "admit", "peerId": g2_id})
                    await recv_until(ws2, "joined")

                    # Co-Host moderator controls: mute, unmute, stop_video, start_video, spotlight, broadcast_notice
                    await ws1.send_json({"type": "host_ask_unmute", "peerId": g2_id})
                    assert (await recv_until(ws2, "ask_unmute"))["by"] == "Diacono"
                    # Unmute is a REQUEST the person accepts (no remote microphone activation)
                    await ws1.send_json({"type": "host_unmute", "peerId": g2_id})
                    assert (await recv_until(ws2, "ask_unmute"))["by"] == "Diacono"
                    await ws1.send_json({"type": "host_stop_video", "peerId": g2_id})
                    assert (await recv_until(ws2, "force_stop_video"))["by"] == "Diacono"
                    # Start video is a REQUEST the person accepts (no remote camera activation)
                    await ws1.send_json({"type": "host_start_video", "peerId": g2_id})
                    assert (await recv_until(ws2, "ask_start_video"))["by"] == "Diacono"
                    await ws1.send_json({"type": "host_spotlight", "peerId": host_id})
                    ru_spot = await recv_until(ws2, "room_updated")
                    assert ru_spot["room"]["spotlightId"] == host_id

                    # Voice announcement broadcast_notice on recording start/stop
                    await ws1.send_json({"type": "rec_status", "active": True, "destinations": ["Bautistas Históricos — YouTube", "iVoox", "Disco local"]})
                    bn = await recv_until(ws2, "broadcast_notice")
                    assert bn["action"] == "started" and "iVoox" in bn["destinations"]

                    # Presenter tools: grant_presenter -> upload slide + present_slide + stage_overlay + stage_audio
                    await ws1.send_json({"type": "grant_presenter", "peerId": g2_id})
                    pr_msg = await recv_until(ws2, "presenter_role")
                    assert pr_msg["canPresent"] is True and pr_msg.get("presenterToken")
                    # Unauthenticated slide upload must 401
                    png_1x1 = (b"\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR\x00\x00\x00\x01\x00\x00\x00\x01\x08\x02\x00\x00\x00\x90wS\xde"
                               b"\x00\x00\x00\x0cIDATx\x9cc\xf8\xcf\xc0\x00\x00\x03\x01\x01\x00\x18\xdd\x8d\xb0\x00\x00\x00\x00IEND\xaeB`\x82")
                    f_bad = aiohttp.FormData(); f_bad.add_field("file", png_1x1, filename="hymn.png", content_type="image/png")
                    assert (await guest.post(f"{base}/api/rooms/{c2}/slides", data=f_bad)).status == 401
                    f_ok = aiohttp.FormData(); f_ok.add_field("file", png_1x1, filename="hymn.png", content_type="image/png")
                    up_sl = await guest.post(f"{base}/api/rooms/{c2}/slides", data=f_ok, headers={"X-Presenter-Token": pr_msg["presenterToken"]})
                    assert up_sl.status == 200
                    sl_obj = (await up_sl.json())["added"][0]
                    assert (await guest.get(f"{base}{sl_obj['url']}")).status == 200
                    await ws2.send_json({"type": "present_slide", "slide": sl_obj})
                    assert (await recv_until(ws1, "present_slide"))["slide"]["id"] == sl_obj["id"]
                    await ws2.send_json({"type": "stage_overlay", "mode": "lower_third", "title": "Castillo Fuerte", "body": "Estrofa 1"})
                    assert (await recv_until(ws1, "stage_overlay"))["overlay"]["title"] == "Castillo Fuerte"
                    await ws2.send_json({"type": "stage_audio", "action": "play", "mode": "synth", "instrument": "organ", "tuneId": "doxology", "bpm": 92})
                    assert (await recv_until(ws1, "stage_audio"))["audio"]["instrument"] == "organ"

                    # Inline voice note in chat (safe audio dataUrl accepted; unsafe text/html rejected)
                    await ws2.send_json({"type": "chat", "text": "", "media": {"kind": "audio", "dataUrl": "data:text/html;base64,PHNjcmlwdD4="}})
                    await ws2.send_json({"type": "chat", "text": "Pregunta", "media": {"kind": "audio", "dataUrl": "data:audio/webm;base64,GkXfo59ChoEBQveBAULygQRC84EIQoKEd2VibQ=="}})
                    cm_aud = await recv_until(ws1, "chat")
                    assert cm_aud["message"]["media"]["kind"] == "audio" and cm_aud["message"]["text"] == "Pregunta"

                    # Member-to-member DM under 'everyone' -> succeeds; under 'public_only' -> blocked!
                    await ws2.send_json({"type": "chat", "to": g1_id, "text": "Hola diacono"})
                    assert (await recv_until(ws1, "chat"))["message"]["text"] == "Hola diacono"
                    await ws1.send_json({"type": "host_settings", "chatPolicy": "hosts_only"})
                    await recv_until(ws2, "room_updated")
                    await ws2.send_json({"type": "chat", "text": "Publico bloqueado"})
                    assert (await recv_until(ws2, "chat_blocked"))["reason"] == "hosts_only"
                    # Member can still DM Co-Host under hosts_only
                    await ws2.send_json({"type": "chat", "to": g1_id, "text": "Solo a coanfitrion"})
                    assert (await recv_until(ws1, "chat"))["message"]["text"] == "Solo a coanfitrion"

                    # Screen share permission: hosts-only blocks Member, allows Co-Host
                    await ws1.send_json({"type": "host_settings", "allowParticipantShare": False})
                    await recv_until(ws2, "room_updated")
                    await ws2.send_json({"type": "screen_share", "active": True, "streamId": "scr-bad"})
                    assert (await recv_until(ws2, "share_blocked"))["reason"] == "hosts_only"
                    await ws1.send_json({"type": "screen_share", "active": True, "streamId": "scr-cohost"})
                    ss_evt = await recv_until(ws2, "screen_share")
                    assert ss_evt["active"] is True and ss_evt["streamId"] == "scr-cohost" and ss_evt["room"]["screenSharerId"] == g1_id

                    # Collaborative Whiteboard: Co-Host opens, draws stroke, toggles allowAll, Member draws, Clear All
                    await ws1.send_json({"type": "wb_open"})
                    wb1 = await recv_until(ws2, "wb_state")
                    assert wb1["whiteboard"]["open"] is True and wb1["whiteboard"]["allowAll"] is False
                    await ws1.send_json({"type": "wb_stroke", "stroke": {"id": "s1", "tool": "pen", "color": "#2563eb", "width": 3, "points": [[0.1, 0.1], [0.5, 0.5]]}})
                    st_evt = await recv_until(ws2, "wb_stroke")
                    assert st_evt["stroke"]["id"] == "s1"
                    await ws1.send_json({"type": "wb_settings", "allowAll": True})
                    wb2 = await recv_until(ws2, "wb_state")
                    assert wb2["whiteboard"]["allowAll"] is True
                    await ws2.send_json({"type": "wb_stroke", "stroke": {"id": "s2", "tool": "rect", "color": "#ef4444", "width": 4, "x1": 0.2, "y1": 0.2, "x2": 0.6, "y2": 0.6}})
                    assert (await recv_until(ws1, "wb_stroke"))["stroke"]["id"] == "s2"
                    await ws1.send_json({"type": "wb_clear", "scope": "all"})
                    wb3 = await recv_until(ws2, "wb_state")
                    assert wb3["whiteboard"]["strokes"] == []

                    # Transfer Host -> Guest 1 becomes Host, Pastor becomes Co-Host; then Pastor reclaims Host
                    await wsh.send_json({"type": "make_host", "peerId": g1_id})
                    r_g1 = await recv_until(ws1, "role_changed")
                    r_p = await recv_until(wsh, "role_changed")
                    assert r_g1["isHost"] is True and r_p["isCoHost"] is True and r_p["isHost"] is False
                    await wsh.send_json({"type": "reclaim_host"})
                    r_back = await recv_until(wsh, "role_changed")
                    assert r_back["isHost"] is True

                    # Change password endpoint. NEVER touch the real .admin_secret: point it at the temp dir first.
                    server.ADMIN_SECRET_FILE = tmp / ".admin_secret"
                    server.ADMIN_PASSWORD_SOURCE = ".admin_secret"
                    # the current password is REQUIRED (a session alone cannot change it)
                    assert (await host.post(f"{base}/api/auth/change-password", json={"newPassword": "new-strong-password-2027"})).status == 401
                    assert (await host.post(f"{base}/api/auth/change-password", json={"currentPassword": TEST_ADMIN_PW, "newPassword": "change-me-bad"})).status == 400
                    assert (await host.post(f"{base}/api/auth/change-password", json={"currentPassword": TEST_ADMIN_PW, "newPassword": "short"})).status == 400
                    assert (await host.post(f"{base}/api/auth/change-password", json={"currentPassword": TEST_ADMIN_PW, "newPassword": "new-strong-password-2027"})).status == 200
                    assert (await host.post(f"{base}/api/auth/change-password", json={"currentPassword": "new-strong-password-2027", "newPassword": TEST_ADMIN_PW})).status == 200
                    # (after a password change, host sockets opened before it no longer carry host rights)

                    # Disconnect all -> verify room chat & whiteboard cleared immediately
                    await wsh.close()
                    await ws1.close()
                    await ws2.close()
                await asyncio.sleep(0.15)
                assert server.ROOMS[c2].chat == [] and server.ROOMS[c2].wb_strokes == [] and server.ROOMS[c2].wb_open is False
                print("[PASS] 3-client Zoom controls: Co-Host, Transfer/Reclaim Host, Screen Share, Whiteboard, Chat Policies, Immediate Empty Wipe")
        finally:
            await runner.cleanup()
            server.DB_FILE, MP.RECORDINGS_DIR, MP.INTEGRATIONS_FILE = orig_db, orig_rec_dir, orig_int
            server.ADMIN_SECRET_FILE, server.ROOM_MEDIA_DIR = orig_sec, orig_rm

    print("\nALL_SMOKE_TESTS_PASSED")


if __name__ == "__main__":
    asyncio.run(run_tests())
