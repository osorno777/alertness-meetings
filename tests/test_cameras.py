# -*- coding: utf-8 -*-
"""v2.6 IP cameras (John 30 Nov 2026, option 2): the host adds fixed cameras; host and co-hosts watch them as MJPEG
through short-lived tickets; the stream address (with its password) never reaches a browser. A local test video served
over HTTP stands in for a real RTSP camera (same ffmpeg path)."""
import os as _os, sys as _sys
_sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__)))
import _guard  # noqa: E402,F401
import asyncio
import os
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
PW = "ci-cameras-secret-password-2026"
os.environ["MEETINGS_ADMIN_PASSWORD"] = PW
os.environ["MEETINGS_HOST"] = "127.0.0.1"
os.environ["MEETINGS_TRUST_PROXY"] = "0"

import aiohttp  # noqa: E402
from aiohttp import web  # noqa: E402
import media_pipeline as MP  # noqa: E402
import cameras as CAM  # noqa: E402
import server  # noqa: E402

BH = {"Host": "meet.bautistashistoricos.com"}
SITE = {"Host": "meet.alertnessai.com"}  # John 30 Nov: cameras only in the AlertnessAI.com version, never BH
OTHER = {"Host": "meet.alertnessbooks.com"}
GPW = "placeholder-bh-entry"
SECRET = "camPASS-9f31"


async def recv_until(ws, want, limit=80):
    for _ in range(limit):
        m = (await asyncio.wait_for(ws.receive(), timeout=4.0)).json()
        if m.get("type") == want:
            return m
    raise AssertionError(f"did not receive {want}")


async def read_jpegs(resp, n, limit=3_000_000):
    buf, got = b"", 0
    async for chunk in resp.content.iter_chunked(65536):
        buf += chunk
        got = buf.count(b"\xff\xd8\xff")
        if got >= n or len(buf) > limit:
            break
    return got, buf


async def run() -> None:
    n = 0
    ff = MP.find_ffmpeg()
    assert ff, "ffmpeg is needed for the camera test"
    CAM.IDLE_STOP_SEC = 1.0
    with tempfile.TemporaryDirectory(prefix="meetings_cams_") as tmpdir:
        tmp = Path(tmpdir)
        vid = tmp / "cam.mp4"
        subprocess.run([ff, "-hide_banner", "-loglevel", "error", "-f", "lavfi", "-i", "testsrc=size=320x240:rate=10",
                        "-t", "6", "-pix_fmt", "yuv420p", str(vid)], check=True)
        va = web.Application(); va.router.add_static("/", str(tmp))
        vr = web.AppRunner(va); await vr.setup()
        vs = web.TCPSite(vr, "127.0.0.1", 0); await vs.start()
        vport = vs._server.sockets[0].getsockname()[1]
        cam_url = f"http://viewer:{SECRET}@127.0.0.1:{vport}/cam.mp4"

        server.DB_FILE = tmp / "meetings_db.json"
        MP.RECORDINGS_DIR = tmp / "recordings"; MP.RECORDINGS_DIR.mkdir(parents=True, exist_ok=True)
        MP.INTEGRATIONS_FILE = tmp / "integrations.json"
        server.ROOM_MEDIA_DIR = tmp / "room_media"
        server.ROOMS.clear()
        server.GUEST_PASSWORDS.update({"bh": GPW, "ab": "", "alertness": GPW})
        server.CAM_BRANDS = {"alertness", "ab"}  # a second enabled brand for the cross-site checks
        server.TURN_KEY_ID = server.TURN_KEY_TOKEN = ""
        server.CAM_STORE = CAM.CameraStore(tmp / "cameras.json")
        server.CAM_HUBS.clear()
        runner = web.AppRunner(server.create_app()); await runner.setup()
        site = web.TCPSite(runner, "127.0.0.1", 0); await site.start()
        port = site._server.sockets[0].getsockname()[1]
        base, wsb = f"http://127.0.0.1:{port}", f"ws://127.0.0.1:{port}"
        seen: list[str] = []
        async with aiohttp.ClientSession(cookie_jar=aiohttp.CookieJar(unsafe=True)) as john, aiohttp.ClientSession() as anon:
            assert (await anon.get(f"{base}/api/cameras", headers=SITE)).status == 401
            assert (await anon.post(f"{base}/api/cameras", json={"name": "x", "url": cam_url}, headers=SITE)).status == 401
            print("[PASS] access: no login, no cameras"); n += 1
            assert (await john.post(f"{base}/api/auth/login", json={"password": PW})).status == 200
            for bad in ("file:///etc/passwd", "concat:a|b", "rtsp://", "javascript:alert(1)", "rtsp://cam/s\r\nX: y"):
                r = await john.post(f"{base}/api/cameras", json={"name": "Malo", "url": bad, "brand": "alertness"}, headers=SITE)
                assert r.status == 400, (bad, r.status)
            a1 = await john.post(f"{base}/api/cameras", json={"name": "Púlpito", "url": cam_url, "brand": "alertness"}, headers=SITE)
            t1 = await a1.text(); seen.append(t1)
            assert a1.status == 200 and SECRET not in t1, t1
            cam = (await a1.json())["camera"]
            a2 = await (await john.post(f"{base}/api/cameras", json={"name": "Oficina", "url": "rtsp://u:p@10.9.9.9:554/s1", "brand": "ab"}, headers=OTHER)).json()
            lst = await john.get(f"{base}/api/cameras", headers=SITE); lt = await lst.text(); seen.append(lt)
            lj = await lst.json()
            assert [c["name"] for c in lj["cameras"]] == ["Púlpito"] and lj["cameras"][0]["where"] == f"http://127.0.0.1:{vport}/…", lj
            print("[PASS] host adds cameras per site; file:/concat:/bad addresses refused; the password is never sent back"); n += 1
            assert "-protocol_whitelist" in CAM.Hub(ff, "rtsp://x/y").args() and "file" not in CAM.PROTOCOLS.split(",")
            print("[PASS] ffmpeg runs with a protocol whitelist (no file:, pipe:, concat:)"); n += 1
            rb = await john.post(f"{base}/api/cameras", json={"name": "Púlpito", "url": cam_url, "brand": "bh"}, headers=BH)
            assert rb.status == 400 and (await rb.json())["error"] == "camera_brand_off"
            lb = await (await john.get(f"{base}/api/cameras", headers=BH)).json()
            assert lb["enabled"] is False and lb["cameras"] == [] and lb["canEdit"] is False, lb
            st = await (await anon.get(f"{base}/api/site", headers=BH)).json()
            assert "bh" not in st["cameraBrands"] and "alertness" in st["cameraBrands"], st
            print("[PASS] no cameras on BH: adding refused, list empty, the page is told to hide them"); n += 1

            # co-host of a BH room
            r1 = await (await john.post(f"{base}/api/rooms", json={"title": "Culto"}, headers=SITE)).json()
            code = r1["room"]["code"]
            j = await john.ws_connect(f"{wsb}/ws", headers=SITE)
            await j.send_json({"type": "join", "room": code, "name": "Pastor John", "hostToken": r1["hostToken"]})
            await recv_until(j, "joined")
            g = await anon.ws_connect(f"{wsb}/ws", headers=SITE)
            await g.send_json({"type": "join", "room": code, "name": "Valentin", "sitePassword": GPW})
            w = (await asyncio.wait_for(g.receive(), 4)).json()
            if w["type"] == "waiting":
                await j.send_json({"type": "admit", "peerId": w["peerId"]})
            gj = await recv_until(g, "joined")
            await j.send_json({"type": "make_cohost", "peerId": gj["peerId"]})
            vtok = (await recv_until(g, "role_changed"))["modToken"]
            VH = {**SITE, "X-Room-Code": code, "X-Mod-Token": vtok}
            lv = await anon.get(f"{base}/api/cameras", headers=VH); lvt = await lv.text(); seen.append(lvt)
            assert lv.status == 200 and [c["name"] for c in (await lv.json())["cameras"]] == ["Púlpito"] and "where" not in lvt
            assert (await anon.post(f"{base}/api/cameras", json={"name": "x", "url": cam_url}, headers=VH)).status == 401
            assert (await anon.post(f"{base}/api/cameras/{a2['camera']['id']}/ticket", headers=VH)).status == 404
            print("[PASS] co-host sees this site's cameras (no address at all), cannot add, cannot open another site's camera"); n += 1

            assert (await anon.get(f"{base}/api/cameras/{cam['id']}/mjpeg", headers=SITE)).status == 401
            tk = await (await anon.post(f"{base}/api/cameras/{cam['id']}/ticket", headers=VH)).json()
            seen.append(str(tk))
            assert (await anon.get(f"{base}/api/cameras/{a2['camera']['id']}/mjpeg?t={tk['ticket']}")).status == 401
            r = await anon.get(base + tk["stream"])
            assert r.status == 200 and r.headers["Content-Type"].startswith("multipart/x-mixed-replace"), r.headers
            got, _ = await read_jpegs(r, 3)
            assert got >= 3, got
            r.close()
            print(f"[PASS] watching: ticket -> MJPEG stream ({got} JPEG frames); a ticket opens only its own camera"); n += 1
            snap = await anon.get(base + tk["snapshot"])
            body = await snap.read()
            assert snap.status == 200 and body[:3] == b"\xff\xd8\xff", (snap.status, body[:20])
            print("[PASS] snapshot: one JPEG"); n += 1
            for _ in range(40):
                await asyncio.sleep(0.1)
                if cam["id"] not in server.CAM_HUBS:
                    break
            assert cam["id"] not in server.CAM_HUBS, "ffmpeg must stop when nobody watches"
            print("[PASS] the camera reader stops when nobody is watching"); n += 1
            d = await john.delete(f"{base}/api/cameras/{cam['id']}", headers=SITE)
            assert d.status == 200 and (await (await john.get(f"{base}/api/cameras", headers=SITE)).json())["cameras"] == []
            assert (await anon.post(f"{base}/api/cameras/{cam['id']}/ticket", headers=VH)).status == 404
            print("[PASS] host deletes a camera; no more tickets for it"); n += 1
            assert all(SECRET not in s for s in seen)
            for w_ in (j, g):
                await w_.close()
        await runner.cleanup(); await vr.cleanup()
    print(f"ALL {n} CAMERA CHECKS PASSED")


if __name__ == "__main__":
    asyncio.run(run())
