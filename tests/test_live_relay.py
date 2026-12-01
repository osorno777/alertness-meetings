# -*- coding: utf-8 -*-
"""v2.6m (John 30 Nov 2026: the YouTube stream stopped after 50 s): the live relay must keep going when a co-host
leaves (leaving rotates the moderator token, which used to cut the stream with code 1008).
A local ffmpeg RTMP listener stands in for YouTube; a WebM (VP8+Opus, like Chrome's MediaRecorder) is fed in real time
over /ws/stream as the room's host. Reports how long the relay ran and why it stopped."""
import os as _os, sys as _sys
_sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__)))
import _guard  # noqa: E402,F401
import asyncio
import os
import subprocess
import sys
import tempfile
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
os.environ["MEETINGS_ADMIN_PASSWORD"] = "local-stream-test-2026"
os.environ["MEETINGS_HOST"] = "127.0.0.1"
os.environ["MEETINGS_TRUST_PROXY"] = "0"
import aiohttp  # noqa: E402
from aiohttp import web  # noqa: E402
import media_pipeline as MP  # noqa: E402
import server  # noqa: E402

SECS = 45
BH = {"Host": "meet.bautistashistoricos.com", "Origin": "http://meet.bautistashistoricos.com"}


async def main() -> None:
    ff = MP.find_ffmpeg()
    tmp = Path(tempfile.mkdtemp(prefix="relay_"))
    src = tmp / "in.webm"
    subprocess.run([ff, "-hide_banner", "-loglevel", "error", "-f", "lavfi", "-i", f"testsrc=size=640x360:rate=30",
                    "-f", "lavfi", "-i", "sine=frequency=440:sample_rate=48000", "-t", str(SECS),
                    "-c:v", "libvpx", "-b:v", "1M", "-deadline", "realtime", "-cpu-used", "8",
                    "-c:a", "libopus", "-b:a", "96k", str(src)], check=True)
    data = src.read_bytes()
    print(f"input webm {len(data) // 1024} KB for {SECS} s")
    out = tmp / "out.flv"
    lst = subprocess.Popen([ff, "-hide_banner", "-loglevel", "error", "-listen", "1", "-i", "rtmp://127.0.0.1:19350/live/testkey",
                            "-c", "copy", "-f", "flv", str(out)], stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)
    await asyncio.sleep(1.5)
    server._public_rtmp_host = lambda u: True  # the local listener stands in for YouTube
    server.DB_FILE = tmp / "meetings_db.json"
    MP.RECORDINGS_DIR = tmp / "recordings"; MP.RECORDINGS_DIR.mkdir()
    MP.INTEGRATIONS_FILE = tmp / "integrations.json"
    server.ROOM_MEDIA_DIR = tmp / "room_media"
    server.ROOMS.clear()
    server.GUEST_PASSWORDS.update({"bh": "", "ab": "", "alertness": ""})
    server.TURN_KEY_ID = server.TURN_KEY_TOKEN = ""
    runner = web.AppRunner(server.create_app()); await runner.setup()
    site = web.TCPSite(runner, "127.0.0.1", 0); await site.start()
    port = site._server.sockets[0].getsockname()[1]
    base, wsb = f"http://127.0.0.1:{port}", f"ws://127.0.0.1:{port}"
    async with aiohttp.ClientSession(cookie_jar=aiohttp.CookieJar(unsafe=True)) as s:
        assert (await s.post(f"{base}/api/auth/login", json={"password": "local-stream-test-2026"}, headers=BH)).status == 200
        r = await (await s.post(f"{base}/api/rooms", json={"title": "Culto", "waitingRoom": False}, headers=BH)).json()
        j = await s.ws_connect(f"{wsb}/ws", headers=BH)
        await j.send_json({"type": "join", "room": r["room"]["code"], "name": "Pastor John", "hostToken": r["hostToken"]})
        mod, me = None, None
        for _ in range(40):
            m = (await asyncio.wait_for(j.receive(), 4)).json()
            if m.get("type") == "joined":
                mod, me = m.get("modToken"), m.get("capTicket")
                break
        async def drain(w):  # a real browser answers pings and reads everything
            async for _m in w:
                pass
        asyncio.create_task(drain(j))
        anon = aiohttp.ClientSession()
        g = await anon.ws_connect(f"{wsb}/ws", headers=BH)
        await g.send_json({"type": "join", "room": r["room"]["code"], "name": "Valentin"})
        for _ in range(40):
            m = (await asyncio.wait_for(g.receive(), 4)).json()
            if m.get("type") == "joined":
                gid = m["peerId"]
                break
        await j.send_json({"type": "make_cohost", "peerId": gid})
        asyncio.create_task(drain(g))
        async def cohost_leaves():
            await asyncio.sleep(10)
            await g.close()
            print("  at  ~10 s the co-host LEFT the meeting (this cut the stream before the fix)")
        asyncio.create_task(cohost_leaves())
        st = await s.ws_connect(f"{wsb}/ws/stream", headers=BH)
        await st.send_json({"room": r["room"]["code"], "hostToken": mod, "capTicket": me, "custom": True,
                            "customUrl": "rtmp://127.0.0.1:19350/live", "customKey": "testkey"})
        m = await asyncio.wait_for(st.receive(), 10)
        print("server:", m.data[:160])
        t0 = time.time()
        step = max(1, len(data) // SECS // 4)  # ~4 chunks a second, like MediaRecorder(timeslice=250)
        sent, err = 0, ""
        async def reader():
            nonlocal err
            async for m in st:  # a real reader: pings answered, nothing cancelled
                if m.type == aiohttp.WSMsgType.TEXT:
                    err = m.data[:200]
                    print(f"  at {time.time() - t0:5.1f} s server says: {err}")
            err = err or f"socket closed by server (code {st.close_code})"
        rt = asyncio.create_task(reader())
        for i in range(0, len(data), step):
            if err or st.closed:
                break
            await st.send_bytes(data[i:i + step])
            sent += 1
            target = t0 + (i + step) / len(data) * SECS
            await asyncio.sleep(max(0, target - time.time()))
        ran = time.time() - t0
        await st.send_json({"type": "stop"}) if not st.closed else None
        await asyncio.sleep(3)
        print(f"relay ran {ran:.0f} s of {SECS} s; chunks sent {sent}; error: {err or 'none'}")
        await st.close(); await j.close(); await anon.close()
    await runner.cleanup()
    try:
        lst.wait(timeout=15)
    except Exception:
        lst.kill()
    size = out.stat().st_size if out.exists() else 0
    dur = subprocess.run([str(Path(ff).with_name(Path(ff).name.replace("ffmpeg", "ffprobe"))), "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(out)],
                         capture_output=True, text=True).stdout.strip() if size else "0"
    print(f"'YouTube' (local listener) received {size // 1024} KB, {dur} s of video")
    assert ran >= SECS - 2 and not err.startswith("socket closed by server (code 1008"), (ran, err)
    assert float(dur or 0) >= SECS - 5, dur
    print("[PASS] the live relay keeps going for the whole stream after a co-host leaves")
    print("ALL 1 LIVE-RELAY CHECKS PASSED")


asyncio.run(main())
