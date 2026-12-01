# -*- coding: utf-8 -*-
"""v2.6n stream ownership (cold review of 36c87fb): the live stream belongs to the person who started it, proven by
their private ticket. It goes on when others leave; it stops when its starter is demoted, removed or leaves, and when
the meeting ends; a made-up ticket cannot start a stream; another person's peer id proves nothing."""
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
os.environ["MEETINGS_ADMIN_PASSWORD"] = "ci-stream-owner-2026"
os.environ["MEETINGS_HOST"] = "127.0.0.1"
os.environ["MEETINGS_TRUST_PROXY"] = "0"
import aiohttp  # noqa: E402
from aiohttp import web  # noqa: E402
import media_pipeline as MP  # noqa: E402
import server  # noqa: E402

BH = {"Host": "meet.bautistashistoricos.com", "Origin": "http://meet.bautistashistoricos.com"}
PORT = 19351


async def recv_until(ws, wants, limit=80):
    for _ in range(limit):
        m = (await asyncio.wait_for(ws.receive(), timeout=4.0)).json()
        if m.get("type") in wants:
            return m
    raise AssertionError(f"did not receive {wants}")


async def main() -> None:
    n = 0
    ff = MP.find_ffmpeg()
    assert ff, "ffmpeg is needed"
    tmp = Path(tempfile.mkdtemp(prefix="owner_"))
    src = tmp / "in.webm"
    subprocess.run([ff, "-hide_banner", "-loglevel", "error", "-f", "lavfi", "-i", "testsrc=size=320x240:rate=15",
                    "-f", "lavfi", "-i", "sine=frequency=440:sample_rate=48000", "-t", "4", "-c:v", "libvpx", "-b:v", "300k",
                    "-deadline", "realtime", "-cpu-used", "8", "-c:a", "libopus", str(src)], check=True)
    data = src.read_bytes()
    server._public_rtmp_host = lambda u: True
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
    listeners = []

    def listener():
        p = subprocess.Popen([ff, "-hide_banner", "-loglevel", "error", "-listen", "1", "-i", f"rtmp://127.0.0.1:{PORT}/live/k",
                              "-c", "copy", "-f", "null", "-"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        listeners.append(p)

    async with aiohttp.ClientSession(cookie_jar=aiohttp.CookieJar(unsafe=True)) as s, aiohttp.ClientSession() as anon:
        assert (await s.post(f"{base}/api/auth/login", json={"password": "ci-stream-owner-2026"}, headers=BH)).status == 200
        r = await (await s.post(f"{base}/api/rooms", json={"title": "Culto", "waitingRoom": False}, headers=BH)).json()
        code = r["room"]["code"]
        j = await s.ws_connect(f"{wsb}/ws", headers=BH)
        await j.send_json({"type": "join", "room": code, "name": "Pastor John", "hostToken": r["hostToken"]})
        jj = await recv_until(j, {"joined"})

        async def person(name):
            g = await anon.ws_connect(f"{wsb}/ws", headers=BH)
            await g.send_json({"type": "join", "room": code, "name": name})
            gj = await recv_until(g, {"joined"})
            await j.send_json({"type": "make_cohost", "peerId": gj["peerId"]})
            rc = await recv_until(g, {"role_changed"})
            return g, gj, rc["modToken"]

        async def stream(mod, ticket):
            listener(); await asyncio.sleep(1.0)
            st = await anon.ws_connect(f"{wsb}/ws/stream", headers=BH)
            await st.send_json({"room": code, "hostToken": mod, "capTicket": ticket, "custom": True,
                                "customUrl": f"rtmp://127.0.0.1:{PORT}/live", "customKey": "k"})
            first = (await asyncio.wait_for(st.receive(), 10)).json()
            if first.get("type") == "stream_started":
                await st.send_bytes(data[:len(data) // 2])
            return st, first

        async def closed_within(st, secs):
            try:
                while True:
                    m = await asyncio.wait_for(st.receive(), secs)
                    if m.type in (aiohttp.WSMsgType.CLOSE, aiohttp.WSMsgType.CLOSED, aiohttp.WSMsgType.ERROR):
                        return True
            except asyncio.TimeoutError:
                return False

        # 1. a co-host streams; ANOTHER co-host leaves: the stream goes on
        c, cj, cmod = await person("Valentin")
        d, dj, _dmod = await person("Pamela")
        st, first = await stream(cmod, cj["capTicket"])
        assert first.get("type") == "stream_started", first
        await d.close()
        assert not await closed_within(st, 2.5)
        print("[PASS] another co-host leaving does not stop the stream"); n += 1
        # 2. the host demotes the streaming co-host: the stream stops
        await j.send_json({"type": "remove_cohost", "peerId": cj["peerId"]})
        assert await closed_within(st, 5)
        print("[PASS] the starter loses co-host rights -> the stream stops"); n += 1
        # 3. a made-up ticket, or the HOST's peer id as a 'ticket', cannot start a stream
        await j.send_json({"type": "make_cohost", "peerId": cj["peerId"]})
        for _ in range(10):  # skip the earlier "demoted" message
            rc = await recv_until(c, {"role_changed"})
            if rc.get("modToken"):
                cmod = rc["modToken"]
                break
        for bad in ("made-up-ticket-123", jj["peerId"]):
            st, first = await stream(cmod, bad)
            assert first.get("type") == "stream_error", first
        print("[PASS] a made-up ticket or another person's id cannot start a stream"); n += 1
        # 4. the host removes the streaming co-host: the stream stops
        st, first = await stream(cmod, cj["capTicket"])
        assert first.get("type") == "stream_started", first
        await j.send_json({"type": "host_kick", "peerId": cj["peerId"]})
        assert await closed_within(st, 5)
        print("[PASS] the starter is removed -> the stream stops"); n += 1
        # 5. the starter leaves: the stream stops (nobody could stop it otherwise)
        e, ej, emod = await person("Diacono")
        st, first = await stream(emod, ej["capTicket"])
        assert first.get("type") == "stream_started", first
        await e.close()
        assert await closed_within(st, 5)
        print("[PASS] the starter leaves -> the stream stops"); n += 1
        # 6. the host's own stream stops when the meeting ends
        jmod = server.ROOMS[code].mod_token
        st, first = await stream(jmod, jj["capTicket"])
        assert first.get("type") == "stream_started", first
        await j.send_json({"type": "host_end"})
        assert await closed_within(st, 5)
        print("[PASS] ending the meeting stops the stream"); n += 1
        for w in (j, c):
            await w.close()
    await runner.cleanup()
    for p in listeners:
        try:
            p.kill()
        except Exception:
            pass
    print(f"ALL {n} STREAM-OWNER CHECKS PASSED")


if __name__ == "__main__":
    asyncio.run(main())
