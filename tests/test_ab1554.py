# -*- coding: utf-8 -*-
"""A-B1554 (Audit, 29 Nov 2026) conditions before the hymnal-helper / photo / TURN roll:
1. TURN: credentials only for ADMITTED participants (never in the waiting room), one per participant, 24 h TTL,
   revoked when the participant is kicked, leaves or the meeting ends; the TURN key and its token never appear in any
   message, API answer or log line. Runs against a local FAKE Cloudflare (no network, no real key).
2. Presenter request grants nothing; a guest cannot grant itself; a host can revoke (the old token stops working).
3. Photo upload: EXIF/GPS and PNG text removed (orientation applied); per-address upload rate limit; magic bytes,
   presenter-only, server-made file name, Content-Type + nosniff on the way out."""
import os as _os, sys as _sys
_sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__)))
import _guard  # noqa: E402,F401
import asyncio
import contextlib
import io
import os
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
PW = "ci-ab1554-secret-password-2026"
os.environ["MEETINGS_ADMIN_PASSWORD"] = PW
os.environ["MEETINGS_HOST"] = "127.0.0.1"
os.environ["MEETINGS_TRUST_PROXY"] = "0"

import aiohttp  # noqa: E402
from aiohttp import web  # noqa: E402
from PIL import Image  # noqa: E402

import media_pipeline as MP  # noqa: E402
import server  # noqa: E402

BH = {"Host": "meet.bautistashistoricos.com"}
GPW = "placeholder-bh-entry"
KEY_ID = "fake-key-id-7f3a"
KEY_TOKEN = "fake-TURN-token-DO-NOT-LEAK-91c2"
SECRETS = (KEY_TOKEN, KEY_ID)


class FakeCloudflare:
    def __init__(self) -> None:
        self.generated: list[dict] = []
        self.revoked: list[str] = []
        self.fail = False
        self.n = 0
        self.delays: list[float] = []   # per generate call, in order (slow Cloudflare)
        self.revoke_fail = 0            # next N revoke calls answer 500
        self.revoke_404 = 0             # next N revoke calls answer 404 (a brand-new credential, seen live)
        self.user_agents: list[str] = []

    def app(self) -> web.Application:
        a = web.Application()
        a.router.add_post("/v1/turn/keys/{kid}/credentials/generate-ice-servers", self.generate)
        a.router.add_post("/v1/turn/keys/{kid}/credentials/{user}/revoke", self.revoke)
        return a

    async def generate(self, request: web.Request) -> web.Response:
        body = await request.json()
        self.generated.append({"kid": request.match_info["kid"], "auth": request.headers.get("Authorization"), "body": body})
        if self.fail:
            return web.json_response({"error": "boom"}, status=500)
        self.n += 1
        if self.delays:
            await asyncio.sleep(self.delays.pop(0))
        return web.json_response({"iceServers": [
            {"urls": ["stun:stun.cloudflare.com:3478"]},
            {"urls": ["turn:turn.cloudflare.com:3478?transport=udp"], "username": f"user{self.n:03d}", "credential": f"cred{self.n:03d}"},
        ]}, status=201)

    async def revoke(self, request: web.Request) -> web.Response:
        assert request.headers.get("Authorization") == f"Bearer {KEY_TOKEN}"
        assert request.match_info["kid"] == KEY_ID
        self.user_agents.append(request.headers.get("User-Agent", ""))
        if self.revoke_fail > 0:
            self.revoke_fail -= 1
            return web.Response(status=500)
        if self.revoke_404 > 0:
            self.revoke_404 -= 1
            return web.json_response({"error": "cannot find specified username"}, status=404)
        self.revoked.append(request.match_info["user"])
        return web.Response(status=204)


async def recv_until(ws, want, limit=60, raw_log=None):
    for _ in range(limit):
        msg = await asyncio.wait_for(ws.receive(), timeout=3.0)
        if raw_log is not None:
            raw_log.append(msg.data)
        m = msg.json()
        if m.get("type") == want:
            return m
    raise AssertionError(f"did not receive {want}")


async def no_message_of(ws, mtype, wait=0.6):
    try:
        while True:
            m = await asyncio.wait_for(ws.receive_json(), timeout=wait)
            if m.get("type") == mtype:
                return False
    except asyncio.TimeoutError:
        return True


async def until_closed(ws, limit=20):
    for _ in range(limit):
        m = await asyncio.wait_for(ws.receive(), timeout=3.0)
        if m.type in (aiohttp.WSMsgType.CLOSE, aiohttp.WSMsgType.CLOSED, aiohttp.WSMsgType.CLOSING):
            return
    raise AssertionError("socket was not closed")


async def until_true(fn, secs=3.0):
    for _ in range(int(secs / 0.05)):
        if fn():
            return True
        await asyncio.sleep(0.05)
    return fn()


async def collect(ws, secs):
    out, end = [], asyncio.get_running_loop().time() + secs
    while True:
        left = end - asyncio.get_running_loop().time()
        if left <= 0:
            return out
        try:
            out.append(await asyncio.wait_for(ws.receive_json(), timeout=left))
        except asyncio.TimeoutError:
            return out


def jpeg_with_gps(w=40, h=20) -> bytes:
    im = Image.new("RGB", (w, h), (200, 30, 30))
    ex = Image.Exif()
    ex[0x010E] = "SECRET-LOCATION-MARKER Iglesia"  # ImageDescription
    ex[0x010F] = "PhoneMaker"                       # Make
    ex[0x0112] = 6                                  # Orientation: rotate 90 to show upright
    ex[0x8825] = {1: "S", 2: (33.0, 2.0, 30.0), 3: "W", 4: (71.0, 37.0, 10.0)}  # GPS IFD
    buf = io.BytesIO(); im.save(buf, "JPEG", exif=ex.tobytes()); return buf.getvalue()


def png_with_text() -> bytes:
    from PIL import PngImagePlugin
    info = PngImagePlugin.PngInfo(); info.add_text("Comment", "SECRET-LOCATION-MARKER png")
    buf = io.BytesIO(); Image.new("RGBA", (16, 16), (0, 0, 255, 128)).save(buf, "PNG", pnginfo=info); return buf.getvalue()


async def upload(sess, base, code, name, data, ctype, token=None):
    form = aiohttp.FormData(); form.add_field("file", data, filename=name, content_type=ctype)
    hdr = {**BH, **({"X-Presenter-Token": token} if token else {})}
    return await sess.post(f"{base}/api/rooms/{code}/slides", data=form, headers=hdr)


async def run() -> None:
    n = 0
    log = io.StringIO()
    fake = FakeCloudflare()
    with tempfile.TemporaryDirectory(prefix="meetings_ab1554_") as tmpdir, contextlib.redirect_stdout(log):
        tmp = Path(tmpdir)
        server.DB_FILE = tmp / "meetings_db.json"
        MP.RECORDINGS_DIR = tmp / "recordings"; MP.RECORDINGS_DIR.mkdir(parents=True, exist_ok=True)
        MP.INTEGRATIONS_FILE = tmp / "integrations.json"
        server.ROOM_MEDIA_DIR = tmp / "room_media"
        server.ROOMS.clear()
        server.GUEST_PASSWORDS.update({"bh": GPW, "ab": "", "alertness": ""})
        cf_runner = web.AppRunner(fake.app()); await cf_runner.setup()
        cf_site = web.TCPSite(cf_runner, "127.0.0.1", 0); await cf_site.start()
        server.TURN_API_BASE = f"http://127.0.0.1:{cf_site._server.sockets[0].getsockname()[1]}"
        server.TURN_KEY_ID, server.TURN_KEY_TOKEN = KEY_ID, KEY_TOKEN
        server._TURN_STATE["fail_until"] = 0.0
        runner = web.AppRunner(server.create_app()); await runner.setup()
        site = web.TCPSite(runner, "127.0.0.1", 0); await site.start()
        port = site._server.sockets[0].getsockname()[1]
        base, wsb = f"http://127.0.0.1:{port}", f"ws://127.0.0.1:{port}"
        raw: list[str] = []
        jar = lambda: aiohttp.CookieJar(unsafe=True)  # noqa: E731
        async with aiohttp.ClientSession(cookie_jar=jar()) as john, aiohttp.ClientSession() as guest:
            assert (await john.post(f"{base}/api/auth/login", json={"password": PW})).status == 200
            r1 = await (await john.post(f"{base}/api/rooms", json={"title": "Culto"}, headers=BH)).json()
            code = r1["room"]["code"]
            async with john.ws_connect(f"{wsb}/ws", headers=BH) as j:
                await j.send_json({"type": "join", "room": code, "name": "Pastor John", "hostToken": r1["hostToken"]})
                jj = await recv_until(j, "joined", raw_log=raw)
                turn = [s for s in jj["iceServers"] if s.get("username")]
                assert turn and turn[0]["username"] == "user001", jj["iceServers"]
                g0 = fake.generated[0]
                assert g0["body"] == {"ttl": 86400} and g0["auth"] == f"Bearer {KEY_TOKEN}" and g0["kid"] == KEY_ID, g0
                print("[PASS] TURN: the host gets its own credential (ttl 86400 = 24 h, Bearer key, server side only)"); n += 1

                # voice notes (Pamela 29 Nov): a refused note says so and never turns into a bare text message
                await j.send_json({"type": "chat", "text": "🎙️ Audio", "media": {"kind": "audio", "dataUrl": "data:text/html;base64,PGI+"}})
                assert (await recv_until(j, "chat_blocked"))["reason"] == "media_rejected"
                big = "data:audio/mp4;base64," + "A" * (server.MEDIA_NOTE_MAX_CHARS + 10)
                await j.send_json({"type": "chat", "text": "x", "media": {"kind": "audio", "dataUrl": big}})
                assert (await recv_until(j, "chat_blocked"))["reason"] == "media_rejected"
                ok_note = "data:audio/mp4;base64," + "A" * 600_000  # a phone-sized note fits (and the socket stays open)
                await j.send_json({"type": "chat", "text": "🎙️ Audio", "media": {"kind": "audio", "dataUrl": ok_note}})
                got = await recv_until(j, "chat")
                assert got["message"]["media"]["dataUrl"].startswith("data:audio/mp4"), got["message"].keys()
                print("[PASS] voice notes: a 600 KB phone note is delivered; a wrong type or oversize says 'not sent'"); n += 1

                # a guest in the WAITING ROOM gets no credential and no Cloudflare call is made for them
                async with guest.ws_connect(f"{wsb}/ws", headers=BH) as g:
                    await g.send_json({"type": "join", "room": code, "name": "Pamela", "sitePassword": GPW, "wantsPresent": True})
                    gw = await asyncio.wait_for(g.receive(), 3); raw.append(gw.data); gw = gw.json()
                    assert gw["type"] == "waiting" and "iceServers" not in gw, gw
                    assert len(fake.generated) == 1, "no credential may be made for a waiting guest"
                    print("[PASS] TURN: nothing for a guest in the waiting room"); n += 1

                    await j.send_json({"type": "admit", "peerId": gw["peerId"]})
                    gj = await recv_until(g, "joined", raw_log=raw)
                    gt = [s for s in gj["iceServers"] if s.get("username")]
                    assert gt and gt[0]["username"] == "user002" and gt[0]["credential"] == "cred002", gj["iceServers"]
                    print("[PASS] TURN: an admitted guest gets a DIFFERENT credential of its own"); n += 1

                    # --- presenter request: asking grants nothing; no self-grant; host grant + revoke --------------
                    assert gj["canPresent"] is False and gj.get("presenterToken") is None
                    await recv_until(j, "present_request")
                    room = server.ROOMS[code]
                    await g.send_json({"type": "grant_presenter", "peerId": gw["peerId"]})
                    await g.send_json({"type": "make_cohost", "peerId": gw["peerId"]})
                    assert await no_message_of(g, "presenter_role"), "a guest granted itself"
                    assert not room.can_present(gw["peerId"])
                    r = await upload(guest, base, code, "p.jpg", jpeg_with_gps(), "image/jpeg", token=r1["hostToken"])
                    assert r.status == 401, r.status  # the host token is not a presenter token
                    print("[PASS] presenter: the request and a self-grant give nothing (no rights, upload 401)"); n += 1

                    await j.send_json({"type": "grant_presenter", "peerId": gw["peerId"]})
                    pr = await recv_until(g, "presenter_role")
                    assert pr["canPresent"] is True and pr["presenterToken"]
                    ptok = pr["presenterToken"]

                    # --- photo upload: metadata stripped -----------------------------------------------------------
                    src = jpeg_with_gps()
                    with Image.open(io.BytesIO(src)) as chk:
                        assert chk.getexif().get_ifd(0x8825), "test image must carry GPS"
                    r = await upload(guest, base, code, "himnario.jpg", src, "image/jpeg", token=ptok)
                    assert r.status == 200, (r.status, await r.text())
                    added = (await r.json())["added"][0]
                    stored = server.ROOM_MEDIA_DIR / code / added["url"].rsplit("/", 1)[-1]
                    assert stored.name.startswith("sl_") and stored.suffix == ".jpg", stored.name
                    blob = stored.read_bytes()
                    assert b"SECRET-LOCATION-MARKER" not in blob and b"PhoneMaker" not in blob and b"Exif" not in blob
                    with Image.open(stored) as im:
                        assert not im.getexif() and not im.getexif().get_ifd(0x8825), dict(im.getexif())
                        assert im.size == (20, 40), im.size  # orientation applied before the EXIF was dropped
                    got = await guest.get(base + added["url"], headers=BH)
                    assert got.status == 200 and got.headers["Content-Type"] == "image/jpeg"
                    assert got.headers.get("X-Content-Type-Options") == "nosniff"
                    assert b"SECRET-LOCATION-MARKER" not in await got.read()
                    r = await upload(guest, base, code, "p.png", png_with_text(), "image/png", token=ptok)
                    assert r.status == 200
                    pstored = server.ROOM_MEDIA_DIR / code / (await r.json())["added"][0]["url"].rsplit("/", 1)[-1]
                    assert b"SECRET-LOCATION-MARKER" not in pstored.read_bytes()
                    print("[PASS] upload: EXIF/GPS and PNG text removed, photo kept upright, image/jpeg + nosniff"); n += 1

                    r = await upload(guest, base, code, "fake.jpg", b"<svg onload=alert(1)>", "image/jpeg", token=ptok)
                    assert r.status == 400 and (await r.json())["error"] == "file_content_does_not_match_type"
                    r = await upload(guest, base, code, "../../evil.jpg", src, "image/jpeg", token=ptok)
                    assert r.status in (200, 429)
                    assert not (server.ROOM_MEDIA_DIR / "evil.jpg").exists() and not (tmp / "evil.jpg").exists()
                    assert (await guest.get(f"{base}/api/rooms/{code}/media/..%2F..%2Fmeetings_db.json", headers=BH)).status == 404
                    print("[PASS] upload: magic bytes checked; a ../ name cannot escape; media path traversal 404"); n += 1

                    # rate limit per address and room (burst then 429 with retryAfter)
                    statuses = []
                    for _ in range(20):  # the limit must bite within 20 quick requests (burst is 12)
                        rr = await upload(guest, base, code, "x.png", png_with_text(), "image/png", token=ptok)
                        statuses.append(rr.status)
                        if rr.status == 429:
                            assert (await rr.json()).get("retryAfter"), "429 must say when to retry"
                            break
                    assert statuses[-1] == 429, statuses
                    print(f"[PASS] upload: rate limited per address and room ({len(statuses)} requests -> 429)"); n += 1

                    # host revokes: rights gone and the old token no longer uploads
                    await j.send_json({"type": "revoke_presenter", "peerId": gw["peerId"]})
                    assert (await recv_until(g, "presenter_role"))["canPresent"] is False
                    assert not room.can_present(gw["peerId"])
                    server._SHARED_BUCKETS.pop(("upload", "127.0.0.1", code), None)
                    r = await upload(guest, base, code, "after.png", png_with_text(), "image/png", token=ptok)
                    assert r.status == 401, r.status
                    print("[PASS] presenter: a host revokes; the old token stops working (401)"); n += 1

                    # kick -> that guest's credential is revoked at Cloudflare
                    await j.send_json({"type": "host_kick", "peerId": gw["peerId"]})
                    assert await until_true(lambda: "user002" in fake.revoked), fake.revoked
                    assert "user001" not in fake.revoked
                print("[PASS] TURN: a kicked guest's credential is revoked (the host's stays valid)"); n += 1

                # a guest who simply closes the page: revoked too
                async with guest.ws_connect(f"{wsb}/ws", headers=BH) as g2:
                    await g2.send_json({"type": "join", "room": code, "name": "Hermano", "sitePassword": GPW})
                    w2 = await g2.receive_json()
                    await j.send_json({"type": "admit", "peerId": w2["peerId"]})
                    await recv_until(g2, "joined", raw_log=raw)
                assert await until_true(lambda: "user003" in fake.revoked), fake.revoked
                print("[PASS] TURN: a guest who leaves is revoked"); n += 1

                # nothing secret in any API answer
                for path in ("/api/site", "/api/health", f"/api/rooms/{code}", "/api/schedules"):
                    for sess in (guest, john):
                        body = await (await sess.get(base + path, headers=BH)).text()
                        assert not any(sec in body for sec in SECRETS), path
                await j.send_json({"type": "host_end"})
                await asyncio.sleep(0.3)
            assert await until_true(lambda: "user001" in fake.revoked), fake.revoked
            print("[PASS] TURN: ending the meeting revokes the host's own credential too"); n += 1

            # Cloudflare down: STUN only, one log line without secrets, then no more calls for 60 s
            fake.fail = True
            before = len(fake.generated)
            r5 = await (await john.post(f"{base}/api/rooms", json={"title": "Culto"}, headers=BH)).json()
            async with john.ws_connect(f"{wsb}/ws", headers=BH) as j5:
                await j5.send_json({"type": "join", "room": r5["room"]["code"], "name": "Pastor John", "hostToken": r5["hostToken"]})
                j5j = await recv_until(j5, "joined", raw_log=raw)
                assert j5j["iceServers"] == server.STUN_ONLY
                peer = server.Peer(peer_id="x", name="x", ws=None)  # type: ignore[arg-type]
                assert await server.ice_servers_for(peer) == server.STUN_ONLY and not peer.turn_username
                assert len(fake.generated) == before + 1, "inside the failure window no new Cloudflare call"
                await j5.send_json({"type": "host_end"})
            print("[PASS] TURN: Cloudflare failing -> STUN only, then a 60 s pause (no join storm)"); n += 1

            # daily ceiling (John 29 Nov): past it, STUN only and no Cloudflare call
            fake.fail = False; server._TURN_STATE["fail_until"] = 0.0
            calls = len(fake.generated)
            server._TURN_DAY.update(day=__import__("time").strftime("%Y-%m-%d", __import__("time").gmtime()), n=server.TURN_DAILY_MAX)
            p2 = server.Peer(peer_id="y", name="y", ws=None)  # type: ignore[arg-type]
            assert await server.ice_servers_for(p2) == server.STUN_ONLY and len(fake.generated) == calls
            server._TURN_DAY.update(n=0, warned=False)
            assert server.TURN_DAILY_MAX == 150
            print("[PASS] TURN: past the daily ceiling (150) joins get STUN only, no Cloudflare call"); n += 1

            # review of 71e9b17..3909e6b SF2: one address cannot spend the whole day's ceiling
            calls = len(fake.generated)
            server._TURN_ADDR_COUNT["203.0.113.9"] = server.TURN_ADDR_DAILY_MAX
            p3 = server.Peer(peer_id="z", name="z", ws=None, addr="203.0.113.9")  # type: ignore[arg-type]
            assert await server.ice_servers_for(p3) == server.STUN_ONLY and len(fake.generated) == calls
            p4 = server.Peer(peer_id="w", name="w", ws=None, addr="203.0.113.10")  # type: ignore[arg-type]
            assert await server.ice_servers_for(p4) != server.STUN_ONLY and p4.turn_username
            server.turn_release(p4); server._TURN_ADDR_COUNT.clear()
            print("[PASS] TURN: per-address daily allowance (40) stops one address; others still get the relay"); n += 1

            # review HIGH: frame sizes. Before admission 8 KB; admitted 64 KB except a chat (voice note) message
            async with guest.ws_connect(f"{wsb}/ws", headers=BH) as pj:
                await pj.send_str('{"type":"join","name":"' + "x" * 9000 + '"}')
                await until_closed(pj)
                assert pj.close_code == 1009, pj.close_code
            rft = await (await john.post(f"{base}/api/rooms", json={"code": "frames-test", "title": "t"}, headers=BH)).json()
            async with john.ws_connect(f"{wsb}/ws", headers=BH) as fh:
                await fh.send_json({"type": "join", "room": "frames-test", "name": "Host", "hostToken": rft["hostToken"]})
                await recv_until(fh, "joined")
                await fh.send_json({"type": "ice", "to": "nobody", "candidate": {"candidate": "a" * 100_000}})
                await until_closed(fh)
                assert fh.close_code == 1009, fh.close_code
            async with john.ws_connect(f"{wsb}/ws", headers=BH) as fh2:  # a repeated "type" key cannot borrow the chat exemption
                await fh2.send_json({"type": "join", "room": "frames-test", "name": "Host", "hostToken": rft["hostToken"]})
                await recv_until(fh2, "joined")
                await fh2.send_str('{"type":"chat","x":"' + "a" * 100_000 + '","type":"wb_stroke"}')
                await until_closed(fh2)
                assert fh2.close_code == 1009, fh2.close_code
            print("[PASS] review HIGH: 9 KB before admission and a 100 KB signalling frame close the socket (1009)"); n += 1

            # review (b) caveat: the main room's brand comes from its code, so its entry password always applies
            server.ROOMS.pop("reunion-aai", None)
            await john.post(f"{base}/api/rooms", json={"code": "reunion-aai", "brand": "bh"}, headers=BH)
            assert server.ROOMS["reunion-aai"].brand == "alertness", server.ROOMS["reunion-aai"].brand
            server.ROOMS.pop("reunion-aai", None)
            assert server._main_room_brand("reunion-bh") == "bh" and server._main_room_brand("privada") == ""
            print("[PASS] a main room always keeps its own brand (reunion-bh is BH: BH2027 always applies)"); n += 1

            # cold review of cf0da24, HIGH: a slow credential must never let a peer be seen before its own 'joined'
            fake.fail = False; server._TURN_STATE["fail_until"] = 0.0
            server.ROOMS.clear()
            r6 = await (await john.post(f"{base}/api/rooms", json={"title": "Abierta", "waitingRoom": False}, headers=BH)).json()
            c6 = r6["room"]["code"]
            async with john.ws_connect(f"{wsb}/ws", headers=BH) as h6:
                await h6.send_json({"type": "join", "room": c6, "name": "Pastor John", "hostToken": r6["hostToken"]})
                await recv_until(h6, "joined")
                async with guest.ws_connect(f"{wsb}/ws", headers=BH) as x, guest.ws_connect(f"{wsb}/ws", headers=BH) as y:
                    fake.delays = [1.0]  # X's credential takes 1 s, Y's is instant
                    await x.send_json({"type": "join", "room": c6, "name": "X", "sitePassword": GPW})
                    await asyncio.sleep(0.15)
                    await y.send_json({"type": "join", "room": c6, "name": "Y", "sitePassword": GPW})
                    xs, ys = await asyncio.gather(collect(x, 2.5), collect(y, 2.5))
                for me, other, msgs in (("X", "Y", xs), ("Y", "X", ys)):
                    types = [m["type"] for m in msgs]
                    assert "joined" in types, (me, types)
                    i = types.index("joined")
                    assert not [m for m in msgs[:i] if m["type"] == "peer_joined"], (me, "peer_joined before its own joined", types)
                    knows = sum(1 for p in msgs[i]["peers"] if p["name"] == other) +                         sum(1 for m in msgs[i + 1:] if m["type"] == "peer_joined" and m["peer"]["name"] == other)
                    assert knows == 1, (me, "must learn of", other, "exactly once", knows)
                await h6.send_json({"type": "host_end"})
            print("[PASS] review HIGH: with a slow credential nobody is seen before their own 'joined'; each learns of the other once"); n += 1

            # ... and two pastors pressing Iniciar together with a slow credential: one host, one co-host
            server.ROOMS.clear()
            async with aiohttp.ClientSession(cookie_jar=jar()) as val:
                assert (await val.post(f"{base}/api/auth/login", json={"password": PW})).status == 200
                r7 = await (await john.post(f"{base}/api/rooms", json={"title": "Culto"}, headers=BH)).json()
                fake.delays = [1.0]
                async with john.ws_connect(f"{wsb}/ws", headers=BH) as a, val.ws_connect(f"{wsb}/ws", headers=BH) as b:
                    await a.send_json({"type": "join", "room": r7["room"]["code"], "name": "Pastor John", "hostToken": r7["hostToken"]})
                    await asyncio.sleep(0.15)
                    await b.send_json({"type": "join", "room": r7["room"]["code"], "name": "Pastor Valentin"})
                    ja, jb = await recv_until(a, "joined"), await recv_until(b, "joined")
                    room7 = server.ROOMS[r7["room"]["code"]]
                    assert [ja["isHost"], jb["isHost"]].count(True) == 1, (ja["isHost"], jb["isHost"])
                    assert (ja["isCoHost"] or jb["isCoHost"]) and len(room7.peers) == 2
                    assert room7.host_id in (ja["peerId"], jb["peerId"]) and room7.cohost_ids == {ja["peerId"], jb["peerId"]} - {room7.host_id}
                    await (a if ja["isHost"] else b).send_json({"type": "host_end"})
                    await asyncio.sleep(0.2)
            print("[PASS] two pastors together with a slow credential: exactly one host and one co-host"); n += 1

            # revoke: retried, and a credential that could not be revoked is swept at the next start
            server.TURN_REVOKE_DELAYS = (0, 0.05, 0.05, 0.05)
            # a brand-new credential answers 404 for a moment: keep trying, do not call it gone
            server._TURN_ISSUED.add("fresh-404"); server._TURN_ISSUED_AT["fresh-404"] = __import__("time").time()
            fake.revoke_404 = 2
            assert await server._turn_revoke("fresh-404") and fake.revoked.count("fresh-404") == 1, fake.revoked
            assert all(ua.startswith("alertness-meetings/") for ua in fake.user_agents), set(fake.user_agents)
            fake.revoke_fail = 2
            server._TURN_ISSUED.add("retry-me"); server._turn_issued_save()
            assert await server._turn_revoke("retry-me") and "retry-me" in fake.revoked
            fake.revoke_fail = 4
            server._TURN_ISSUED.add("stuck-one"); server._turn_issued_save()
            assert not await server._turn_revoke("stuck-one")
            import json as _json
            issued_file = server._turn_issued_file()
            assert "stuck-one" in _json.loads(issued_file.read_text(encoding="utf-8"))[str(os.getpid())]
            # as if: 'stuck-one' was issued by a server that was killed (process gone), 'other-live' by a second copy
            # that is still running (its credentials must never be revoked by this one)
            server._TURN_ISSUED.clear()
            issued_file.write_text(_json.dumps({"999999": ["stuck-one"], str(os.getppid()): ["other-live"]}), encoding="utf-8")
            assert server._pid_alive(os.getppid()) and not server._pid_alive(999999)
            await server._turn_startup_sweep()
            assert await until_true(lambda: "stuck-one" in fake.revoked), fake.revoked
            await asyncio.sleep(0.3)
            d = _json.loads(issued_file.read_text(encoding="utf-8"))
            assert "other-live" not in fake.revoked and d.get(str(os.getppid())) == ["other-live"], d
            assert "999999" not in d and "stuck-one" not in d.get(str(os.getpid()), []), d
            # a server app's setup alone (before it owns the port) sweeps nothing
            issued_file.write_text(_json.dumps({"999998": ["not-before-bind"]}), encoding="utf-8")
            runner2 = web.AppRunner(server.create_app()); await runner2.setup(); await asyncio.sleep(0.3); await runner2.cleanup()
            assert "not-before-bind" not in fake.revoked
            print("[PASS] TURN revoke: retried; a dead server's leftovers revoked after the bind, a live copy's kept"); n += 1

        await runner.cleanup(); await cf_runner.cleanup()
    out = log.getvalue()
    print(out, end="")
    assert "TURN credentials unavailable (500)" in out, out
    every = out + "\n".join(raw)
    assert KEY_TOKEN not in every and KEY_ID not in every, "the TURN key or token leaked into a message or log line"
    for ws_text in raw:
        assert KEY_TOKEN not in ws_text
    print("[PASS] TURN: neither the key id nor its token appears in any WebSocket message or log line"); n += 1
    print(f"\nALL {n} A-B1554 CHECKS PASSED")


if __name__ == "__main__":
    asyncio.run(run())
