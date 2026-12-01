# -*- coding: utf-8 -*-
"""v2.4 (John 30 Nov 2026, during the BH test):
1. Co-hosts get the host powers: go live (saved channels; keys never shown), upload recordings, make/remove co-hosts,
   end the meeting for all. A co-host never acts on the main host.
2. A host who drops hands the seat to the first co-host; a leaving host may hand it to ANY participant first.
3. Live subtitles: each person picks a language; phrases are transcribed (Whisper) and translated (m2m100) by
   Cloudflare Workers AI. Runs against a local FAKE Cloudflare (no network, no real token). The token never appears in
   any message or log; only people who read subtitles receive them; a daily ceiling bounds the cost."""
import os as _os, sys as _sys
_sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__)))
import _guard  # noqa: E402,F401
import asyncio
import contextlib
import io
import math
import os
import struct
import sys
import tempfile
import wave
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
PW = "ci-v24-secret-password-2026"
os.environ["MEETINGS_ADMIN_PASSWORD"] = PW
os.environ["MEETINGS_HOST"] = "127.0.0.1"
os.environ["MEETINGS_TRUST_PROXY"] = "0"

import aiohttp  # noqa: E402
from aiohttp import web  # noqa: E402


async def _ok_models(request):  # the server's start-up token check (read-only)
    return web.json_response({"success": True, "result": []})

import media_pipeline as MP  # noqa: E402
import server  # noqa: E402

BH = {"Host": "meet.bautistashistoricos.com"}
GPW = "placeholder-bh-entry"
AI_TOKEN = "fake-AI-token-DO-NOT-LEAK-5e1d"
AI_ACC = "fakeacct0001"
YT_KEY = "yt-SECRET-stream-key-0042"
CUSTOM_KEY = "custom-SECRET-key-7781"


class FakeWorkersAI:
    def __init__(self) -> None:
        self.calls: list[dict] = []
        self.stt_text = "Hola hermanos, bienvenidos"
        self.stt_lang = "es"
        self.mt_pairs: list = []

    def app(self) -> web.Application:
        a = web.Application(client_max_size=8 * 1024 * 1024)
        a.router.add_get("/accounts/{acc}/ai/models/search", _ok_models)
        a.router.add_post("/accounts/{acc}/ai/run/{model:.+}", self.run)
        return a

    async def run(self, request: web.Request) -> web.Response:
        model = request.match_info["model"]
        if "nova" in model:  # raw WAV body, options in the query
            raw = await request.read()
            self.calls.append({"acc": request.match_info["acc"], "model": model, "auth": request.headers.get("Authorization"),
                               "body": {"bytes": len(raw), "ctype": request.headers.get("Content-Type"), "query": dict(request.query)}})
            words = [{"word": w, "punctuated_word": w, "language": self.stt_lang} for w in self.stt_text.split()]
            return web.json_response({"success": True, "result": {"results": {"channels": [{"alternatives": [
                {"transcript": self.stt_text, "languages": [self.stt_lang], "words": words}]}]}, "usage": {"neurons": 61.0}}})
        body = await request.json()
        self.calls.append({"acc": request.match_info["acc"], "model": model, "auth": request.headers.get("Authorization"), "body": body})
        if "whisper" in model:
            assert body.get("audio") and body.get("task") == "transcribe"
            return web.json_response({"success": True, "result": {
                "text": self.stt_text, "transcription_info": {"language": self.stt_lang, "language_probability": 0.98}}})
        if "m2m100" in model:
            return web.json_response({"success": True, "result": {"translated_text": f"[{body['target_lang']}] {body['text']}"}})
        if "messages" in body:  # instruction model: the target language is named in the system prompt
            sysmsg, user = body["messages"][0]["content"], body["messages"][1]["content"]
            tgt = sysmsg.split(" into ", 1)[1].split(".", 1)[0]
            src = sysmsg.split(" from ", 1)[1].split(" into ", 1)[0]
            self.mt_pairs.append((src, tgt))
            return web.json_response({"success": True, "result": {"response": f"[{tgt}] {user}", "usage": {"neurons": 5.0}}})
        return web.json_response({"success": False}, status=404)


def wav_tone(secs=1.5) -> bytes:
    buf = io.BytesIO()
    with wave.open(buf, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(16000)
        w.writeframes(b"".join(struct.pack("<h", int(8000 * math.sin(i * 2 * math.pi * 220 / 16000))) for i in range(int(16000 * secs))))
    return buf.getvalue()


async def recv_until(ws, want, limit=80, raw_log=None):
    for _ in range(limit):
        msg = await asyncio.wait_for(ws.receive(), timeout=4.0)
        if raw_log is not None:
            raw_log.append(msg.data)
        m = msg.json()
        if m.get("type") == want:
            return m
    raise AssertionError(f"did not receive {want}")


async def no_message_of(ws, mtype, wait=0.8):
    try:
        while True:
            m = await asyncio.wait_for(ws.receive_json(), timeout=wait)
            if m.get("type") == mtype:
                return False
    except asyncio.TimeoutError:
        return True


async def join_guest(sess, wsb, code, name, host_ws, raw):
    g = await sess.ws_connect(f"{wsb}/ws", headers=BH)
    await g.send_json({"type": "join", "room": code, "name": name, "sitePassword": GPW})
    w = (await asyncio.wait_for(g.receive(), 4)).json()
    if w["type"] == "waiting":
        await host_ws.send_json({"type": "admit", "peerId": w["peerId"]})
    j = await recv_until(g, "joined", raw_log=raw)
    return g, j


async def stream_try(sess, wsb, code, token):
    async with sess.ws_connect(f"{wsb}/ws/stream", headers=BH) as s:
        await s.send_json({"room": code, "hostToken": token, "destinations": ["bh_youtube"]})
        return (await asyncio.wait_for(s.receive(), 6)).json()


async def run() -> None:
    n = 0
    log = io.StringIO()
    fake = FakeWorkersAI()
    with tempfile.TemporaryDirectory(prefix="meetings_v24_") as tmpdir, contextlib.redirect_stdout(log):
        tmp = Path(tmpdir)
        server.DB_FILE = tmp / "meetings_db.json"
        MP.RECORDINGS_DIR = tmp / "recordings"; MP.RECORDINGS_DIR.mkdir(parents=True, exist_ok=True)
        MP.INTEGRATIONS_FILE = tmp / "integrations.json"
        server.ROOM_MEDIA_DIR = tmp / "room_media"
        server.ROOMS.clear()
        server.GUEST_PASSWORDS.update({"bh": GPW, "ab": "", "alertness": ""})
        server.TURN_KEY_ID = server.TURN_KEY_TOKEN = ""
        ai_runner = web.AppRunner(fake.app()); await ai_runner.setup()
        ai_site = web.TCPSite(ai_runner, "127.0.0.1", 0); await ai_site.start()
        server.AI_API_BASE = f"http://127.0.0.1:{ai_site._server.sockets[0].getsockname()[1]}"
        server.AI_ACCOUNT_ID, server.AI_TOKEN = AI_ACC, AI_TOKEN
        server._CAP_FAIL["until"] = 0.0
        server.AI_STT_MODEL = "@cf/openai/whisper-large-v3-turbo"  # the Whisper path; Nova-3 is checked further down
        runner = web.AppRunner(server.create_app()); await runner.setup()
        site = web.TCPSite(runner, "127.0.0.1", 0); await site.start()
        port = site._server.sockets[0].getsockname()[1]
        base, wsb = f"http://127.0.0.1:{port}", f"ws://127.0.0.1:{port}"
        raw: list[str] = []
        jar = lambda: aiohttp.CookieJar(unsafe=True)  # noqa: E731
        async with aiohttp.ClientSession(cookie_jar=jar()) as john, aiohttp.ClientSession() as anon:
            assert (await john.post(f"{base}/api/auth/login", json={"password": PW})).status == 200
            assert (await john.post(f"{base}/api/integrations", json={"bh_youtube_stream_key": YT_KEY,
                    "custom_rtmp_url": "rtmp://saved.example.org/app", "custom_rtmp_key": CUSTOM_KEY}, headers=BH)).status == 200
            for _ in range(40):  # the start-up check verifies the token against the (fake) account
                if server._AI_STATE["ok"]:
                    break
                await asyncio.sleep(0.05)
            h = await (await anon.get(f"{base}/api/health", headers=BH)).json()
            assert h["captions"] is True, h
            r1 = await (await john.post(f"{base}/api/rooms", json={"title": "Culto"}, headers=BH)).json()
            code = r1["room"]["code"]
            j = await john.ws_connect(f"{wsb}/ws", headers=BH)
            await j.send_json({"type": "join", "room": code, "name": "Pastor John", "hostToken": r1["hostToken"]})
            jj = await recv_until(j, "joined", raw_log=raw)
            assert jj["modToken"] and jj["capTicket"] and jj["captions"] == {"available": True, "active": False, "langs": [], "limit": False}, jj.get("captions")
            room = server.ROOMS[code]

            v, vj = await join_guest(anon, wsb, code, "Valentin", j, raw)
            p, pj = await join_guest(anon, wsb, code, "Pamela", j, raw)
            ph, phj = await join_guest(anon, wsb, code, "Philip", j, raw)
            assert vj["modToken"] is None and pj["modToken"] is None
            print("[PASS] tokens: the host gets a moderator token; guests do not; everyone gets a subtitle ticket"); n += 1

            # --- 1. co-host powers -------------------------------------------------------------------------------
            await j.send_json({"type": "make_cohost", "peerId": vj["peerId"]})
            rc = await recv_until(v, "role_changed")
            assert rc["isCoHost"] is True and rc["modToken"] == room.mod_token
            vtok = rc["modToken"]
            await v.send_json({"type": "make_cohost", "peerId": pj["peerId"]})  # a co-host makes another co-host
            prc = await recv_until(p, "role_changed")
            assert prc["isCoHost"] is True and pj["peerId"] in room.cohost_ids
            print("[PASS] co-host: a co-host makes another co-host"); n += 1

            await ph.send_json({"type": "make_cohost", "peerId": phj["peerId"]})
            await ph.send_json({"type": "host_end"})
            assert await no_message_of(ph, "role_changed") and phj["peerId"] not in room.cohost_ids and code in server.ROOMS
            await v.send_json({"type": "remove_cohost", "peerId": jj["peerId"]})  # never on the host
            assert room.host_id == jj["peerId"]
            print("[PASS] co-host: a plain guest can neither promote itself nor end; nobody demotes the host"); n += 1

            lv = await anon.get(f"{base}/api/rooms/{code}/live_view", headers={**BH, "X-Mod-Token": vtok})
            body = await lv.text()
            assert lv.status == 200 and YT_KEY not in body and YT_KEY[-4:] not in body, (lv.status, body[:200])
            bhy = next(x for x in (await lv.json())["presets"] if x["id"] == "bh_youtube")
            assert bhy["key_set"] is True
            assert (await anon.get(f"{base}/api/rooms/{code}/live_view", headers={**BH, "X-Mod-Token": "nope"})).status == 403
            print("[PASS] go live: a co-host sees the saved channels ('key saved'), never the key; others get 403"); n += 1

            bad = await stream_try(anon, wsb, code, "nope")
            assert bad["type"] == "stream_error" and "co-host" in bad["message"], bad
            # a co-host token passes the check and reaches the saved key (the RTMP host check then decides)
            server._public_rtmp_host_orig = server._public_rtmp_host
            seen: list[str] = []
            server._public_rtmp_host = lambda url: (seen.append(url), False)[1]
            got = await stream_try(anon, wsb, code, vtok)
            server._public_rtmp_host = server._public_rtmp_host_orig
            assert got["type"] == "stream_error" and seen and seen[0].endswith("/" + YT_KEY), (got, seen)
            seen.clear()
            server._public_rtmp_host = lambda url: (seen.append(url), False)[1]
            async with anon.ws_connect(f"{wsb}/ws/stream", headers=BH) as s:
                await s.send_json({"room": code, "hostToken": vtok, "custom": True, "customUrl": "rtmp://their.example.net/x"})
                await asyncio.wait_for(s.receive(), 6)
            server._public_rtmp_host = server._public_rtmp_host_orig
            assert seen and all(CUSTOM_KEY not in u for u in seen), seen
            print("[PASS] go live: a SAVED custom key never goes to an address typed by the co-host (review HIGH)"); n += 1
            print("[PASS] go live: a co-host's token streams with the SAVED channel key; a wrong token is refused"); n += 1

            form = aiohttp.FormData(); form.add_field("title", "Culto"); form.add_field("roomCode", code)
            form.add_field("file", b"\x1aE\xdf\xa3" + b"0" * 2000, filename="r.webm", content_type="video/webm")
            up = await anon.post(f"{base}/api/recordings", data=form, headers={**BH, "X-Room-Code": code, "X-Mod-Token": vtok})
            assert up.status == 200, (up.status, await up.text())
            form2 = aiohttp.FormData(); form2.add_field("file", b"x" * 100, filename="r.webm", content_type="video/webm")
            assert (await anon.post(f"{base}/api/recordings", data=form2, headers={**BH, "X-Room-Code": code, "X-Mod-Token": "nope"})).status == 401
            print("[PASS] recordings: a co-host uploads with the room token; a wrong token gets 401"); n += 1

            await v.send_json({"type": "remove_cohost", "peerId": pj["peerId"]})
            assert (await recv_until(p, "role_changed"))["isCoHost"] is False
            newtok = (await recv_until(v, "mod_token"))["modToken"]
            assert newtok != vtok and (await stream_try(anon, wsb, code, vtok))["message"].startswith("Only the meeting host")
            print("[PASS] co-host: removing a co-host rotates the moderator token (the old one stops working)"); n += 1
            vtok = newtok

            # --- 3. subtitles -----------------------------------------------------------------------------------
            tone = wav_tone()
            cap_url = f"{base}/api/rooms/{code}/caption"
            r = await anon.post(cap_url, data=tone, headers={**BH, "X-Peer-Id": jj["peerId"], "X-Cap-Ticket": jj["capTicket"]})
            assert r.status == 409 and (await r.json())["error"] == "captions_off", r.status
            await ph.send_json({"type": "caption_prefs", "read": "bn", "speak": ""})
            cs = await recv_until(j, "captions_state")
            assert cs["captions"] == {"available": True, "active": True, "langs": ["bn"], "limit": False}, cs
            await p.send_json({"type": "caption_prefs", "read": "it"})
            await recv_until(j, "captions_state")
            print("[PASS] subtitles: turn on when someone picks a language; everyone is told (notice)"); n += 1

            r = await anon.post(cap_url, data=tone, headers={**BH, "X-Peer-Id": jj["peerId"], "X-Cap-Ticket": vj["capTicket"]})
            assert r.status == 403
            r = await anon.post(cap_url, data=tone, headers={**BH, "X-Peer-Id": jj["peerId"], "X-Cap-Ticket": jj["capTicket"]})
            assert r.status == 200 and (await r.json())["status"] == "ok", (r.status, await r.text())
            c_bn = await recv_until(ph, "caption", raw_log=raw)
            c_it = await recv_until(p, "caption", raw_log=raw)
            assert c_bn["text"] == "Hola hermanos, bienvenidos" and c_bn["lang"] == "es" and c_bn["name"] == "Pastor John"
            assert c_bn["tr"] == {"bn": "[Bengali] Hola hermanos, bienvenidos", "it": "[Italian] Hola hermanos, bienvenidos"}, c_bn["tr"]
            assert c_it == c_bn
            assert await no_message_of(j, "caption"), "someone who does not read subtitles gets none"
            stt = [c for c in fake.calls if "whisper" in c["model"]]
            import base64 as _b64
            wav_secs = (len(_b64.b64decode(stt[0]["body"]["audio"])) - 44) / 32000.0
            assert abs(wav_secs - 1.5) < 0.1, wav_secs
            mt = [c for c in fake.calls if "whisper" not in c["model"]]
            assert len(stt) == 1 and len(mt) == 2 and all(c["auth"] == f"Bearer {AI_TOKEN}" and c["acc"] == AI_ACC for c in fake.calls)
            assert "language" not in stt[0]["body"], "no language given = Whisper detects ES/EN/IT itself"
            assert set(fake.mt_pairs) == {("Spanish", "Bengali"), ("Spanish", "Italian")}, fake.mt_pairs
            print("[PASS] subtitles: one phrase -> Whisper once -> translator once per language read -> only the readers"); n += 1

            await j.send_json({"type": "caption_prefs", "speak": "it"})
            await asyncio.sleep(0.2)
            fake.stt_lang = "it"; fake.stt_text = "Fratelli"
            r = await anon.post(cap_url, data=tone, headers={**BH, "X-Peer-Id": jj["peerId"], "X-Cap-Ticket": jj["capTicket"]})
            assert r.status == 200
            c2 = await recv_until(ph, "caption")
            assert [c for c in fake.calls if "whisper" in c["model"]][-1]["body"].get("language") == "it"
            assert c2["lang"] == "it" and set(c2["tr"]) == {"bn"}, c2  # Pamela reads Italian: no translation needed
            print("[PASS] subtitles: 'I speak' is passed on; a reader of the spoken language gets the original"); n += 1

            fake.stt_text = "Subtítulos realizados por la comunidad de Amara.org"
            calls_before = len(fake.calls)
            await asyncio.sleep(2.1)
            r = await anon.post(cap_url, data=tone, headers={**BH, "X-Peer-Id": jj["peerId"], "X-Cap-Ticket": jj["capTicket"]})
            assert (await r.json())["status"] == "silence" and len(fake.calls) == calls_before + 1
            assert await no_message_of(ph, "caption")
            print("[PASS] subtitles: Whisper's inventions on silence ('...Amara.org') are never shown or translated"); n += 1

            await asyncio.sleep(2.1)
            fake.stt_text = "Fratelli"
            long_tone = wav_tone(9.5)  # ~300 KB: the WHOLE phrase must reach Whisper (review HIGH: truncated reads)
            r = await anon.post(cap_url, data=long_tone, headers={**BH, "X-Peer-Id": jj["peerId"], "X-Cap-Ticket": jj["capTicket"]})
            assert r.status == 200, (r.status, await r.text())
            last = [c for c in fake.calls if "whisper" in c["model"]][-1]
            got_secs = (len(_b64.b64decode(last["body"]["audio"])) - 44) / 32000.0
            assert abs(got_secs - 9.5) < 0.15, got_secs
            await recv_until(ph, "caption")
            print(f"[PASS] subtitles: a {len(long_tone) // 1024} KB phrase reaches Whisper whole ({got_secs:.2f} s)"); n += 1

            await j.send_json({"type": "state", "muted": True})
            await asyncio.sleep(0.2)
            r = await anon.post(cap_url, data=tone, headers={**BH, "X-Peer-Id": jj["peerId"], "X-Cap-Ticket": jj["capTicket"]})
            assert r.status == 409 and (await r.json())["error"] == "muted"
            await j.send_json({"type": "state", "muted": False})
            await asyncio.sleep(0.2)
            r = await anon.post(cap_url, data=b"x" * (server.CAPTION_MAX_BYTES + 10), headers={**BH, "X-Peer-Id": jj["peerId"], "X-Cap-Ticket": jj["capTicket"]})
            assert r.status in (413, 429), r.status
            print("[PASS] subtitles: nothing is taken from a muted microphone; oversize audio refused"); n += 1

            # --- John 30 Nov 19:0x: the fastest engine (Nova-3), Whisper only for languages Nova does not know ---------
            server.AI_STT_MODEL = "@cf/deepgram/nova-3"
            await j.send_json({"type": "caption_prefs", "speak": ""})
            await asyncio.sleep(2.2)
            fake.stt_lang = "es"; fake.stt_text = "Abramos la Biblia"
            r = await anon.post(cap_url, data=tone, headers={**BH, "X-Peer-Id": jj["peerId"], "X-Cap-Ticket": jj["capTicket"]})
            assert r.status == 200 and (await r.json())["status"] == "ok", (r.status, await r.text())
            cn = await recv_until(ph, "caption")
            nova = [c for c in fake.calls if "nova" in c["model"]]
            assert len(nova) == 1 and nova[0]["body"]["ctype"] == "audio/wav" and nova[0]["body"]["query"].get("language") == "multi", nova
            assert nova[0]["body"]["bytes"] > 40000 and cn["lang"] == "es" and cn["text"] == "Abramos la Biblia" and "bn" in cn["tr"], cn
            assert isinstance(cn.get("ms"), int) and isinstance(cn.get("sttMs"), int), cn
            print(f"[PASS] fast subtitles: Nova-3 gets the WAV (language=multi), detects ES, translation follows; time sent ({cn['ms']} ms)"); n += 1
            await j.send_json({"type": "caption_prefs", "speak": "zh"})
            await asyncio.sleep(2.2)
            fake.stt_lang = "zh"; fake.stt_text = "弟兄们好"
            whisper_before = len([c for c in fake.calls if "whisper" in c["model"]])
            r = await anon.post(cap_url, data=tone, headers={**BH, "X-Peer-Id": jj["peerId"], "X-Cap-Ticket": jj["capTicket"]})
            assert r.status == 200, (r.status, await r.text())
            cz = await recv_until(ph, "caption")
            w = [c for c in fake.calls if "whisper" in c["model"]]
            assert len(w) == whisper_before + 1 and w[-1]["body"].get("language") == "zh" and len([c for c in fake.calls if "nova" in c["model"]]) == 1
            assert cz["lang"] == "zh", cz
            print("[PASS] fast subtitles: a Mandarin speaker goes to Whisper (Nova-3 'multi' has no Chinese)"); n += 1

            # --- John 30 Nov 19:2x: native + other languages; every reader gets HIS language -----------------------------
            await j.send_json({"type": "caption_prefs", "speak": "es", "also": ["en", "it", "xx", "es", "en"]})
            await p.send_json({"type": "caption_prefs", "read": "es"})
            await asyncio.sleep(2.3)
            assert server.ROOMS[code].peers[jj["peerId"]].cap_also == ("en", "it"), server.ROOMS[code].peers[jj["peerId"]].cap_also
            fake.stt_lang = "pt"; fake.stt_text = "Bem-vindos irmaos"  # a wrong detection outside his languages
            fake.mt_pairs.clear()
            r = await anon.post(cap_url, data=tone, headers={**BH, "X-Peer-Id": jj["peerId"], "X-Cap-Ticket": jj["capTicket"]})
            assert r.status == 200, (r.status, await r.text())
            cm = await recv_until(ph, "caption")
            nv = [c for c in fake.calls if "nova" in c["model"]][-1]
            assert nv["body"]["query"].get("language") == "multi", nv
            assert cm["lang"] == "es" and set(cm["tr"]) == {"bn", "es"}, cm
            assert {t for _, t in fake.mt_pairs} == {"Bengali", "Spanish"} and all(s.startswith("Spanish / English / Italian") for s, _ in fake.mt_pairs), fake.mt_pairs
            print("[PASS] languages: native ES + EN/IT ticked -> Nova 'multi'; a wrong 'PT' guess falls back to ES; the Spanish reader gets a Spanish line too"); n += 1
            server.AI_STT_MODEL = "@cf/openai/whisper-large-v3-turbo"
            server.AI_STT_MODEL = "@cf/openai/whisper-large-v3-turbo"

            server._cap_day_load()
            server._CAP_DAY["n"] = float(server.CAPTION_DAILY_NEURONS)
            calls_before = len(fake.calls)
            await asyncio.sleep(2.1)
            r = await anon.post(cap_url, data=tone, headers={**BH, "X-Peer-Id": phj["peerId"], "X-Cap-Ticket": phj["capTicket"]})
            assert r.status == 429 and (await r.json())["status"] == "daily_cap" and len(fake.calls) == calls_before
            server._CAP_DAY["n"] = 0.0
            server._CAP_DAY["rooms"] = {}
            usage = server._cap_usage_file()
            assert usage.is_file() and usage.parent == server.DB_FILE.parent, usage  # survives a restart
            print("[PASS] subtitles: past the daily ceiling nothing goes to Cloudflare (cost bounded)"); n += 1

            # --- 2. host leaves: first co-host takes the seat ---------------------------------------------------
            await j.close()
            rc = await recv_until(v, "role_changed")
            assert rc["isHost"] is True and room.host_id == vj["peerId"] and rc["hostToken"], rc
            tok_after = (await recv_until(v, "mod_token"))["modToken"]
            assert tok_after != vtok
            print("[PASS] host drops: the first co-host becomes host; the moderator token rotates"); n += 1

            # a host hands the seat to a plain guest, then leaves
            await v.send_json({"type": "make_host", "peerId": pj["peerId"]})
            await v.send_json({"type": "leave"})
            prc = await recv_until(p, "role_changed")
            assert prc["isHost"] is True and room.host_id == pj["peerId"] and prc["modToken"], prc
            print("[PASS] leaving host hands the seat to ANY participant (not a co-host) before leaving"); n += 1

            # co-host may end for all
            await p.send_json({"type": "make_cohost", "peerId": phj["peerId"]})
            await recv_until(ph, "role_changed")
            ph_tok = server.ROOMS[code].mod_token
            await ph.send_json({"type": "host_end"})
            await recv_until(p, "meeting_ended")
            assert code not in server.ROOMS
            form3 = aiohttp.FormData(); form3.add_field("title", "Culto"); form3.add_field("roomCode", "other-room")
            form3.add_field("file", bytes([0x1A, 0x45, 0xDF, 0xA3]) + b"0" * 2000, filename="r.webm", content_type="video/webm")
            up3 = await anon.post(f"{base}/api/recordings", data=form3, headers={**BH, "X-Room-Code": code, "X-Mod-Token": ph_tok})
            assert up3.status == 200 and (await up3.json())["recording"]["roomCode"] == code, (up3.status, await up3.text())
            print("[PASS] recordings: the recording still uploads after 'end for all' (token kept 15 min, room from the token)"); n += 1
            print("[PASS] co-host ends the meeting for all"); n += 1
            for w in (v, p, ph):
                await w.close()

        await runner.cleanup(); await ai_runner.cleanup()
    out = log.getvalue()
    blob = "\n".join(raw) + out
    assert AI_TOKEN not in blob and YT_KEY not in "\n".join(raw), "a secret leaked into a message or the log"
    sys.stdout.write(out)
    print("[PASS] no Workers AI token in any message or log line; no stream key in any message")
    print(f"ALL {n + 1} V2.4 CHECKS PASSED")


if __name__ == "__main__":
    asyncio.run(run())
