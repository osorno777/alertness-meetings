# -*- coding: utf-8 -*-
"""v2.8a (John 1 Dec 2026, route A): Bengali speech is heard by ElevenLabs Scribe; any translation from or into
Bengali goes to Google Translate; everything else stays on Cloudflare (Nova-3 + Llama). Each new engine falls back to
the Cloudflare one when it fails, has no key, or passes its daily ceiling. No network: the engines are faked."""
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
PW = "ci-route-a-password-2026"
os.environ["MEETINGS_ADMIN_PASSWORD"] = PW
os.environ["MEETINGS_HOST"] = "127.0.0.1"
os.environ["MEETINGS_TRUST_PROXY"] = "0"

import aiohttp  # noqa: E402
from aiohttp import web  # noqa: E402
import media_pipeline as MP  # noqa: E402
import server  # noqa: E402

BH = {"Host": "meet.bautistashistoricos.com"}
CALLS: list = []
FAIL = {"scribe": False, "google": set()}


async def fake_scribe(wav, lang):
    CALLS.append(("scribe", lang))
    return None if FAIL["scribe"] else ("স্বাগতম ভাইয়েরা", "bn")


async def fake_google(text, src, tgt):
    CALLS.append(("google", src, tgt))
    return None if tgt in FAIL["google"] else f"G[{src}>{tgt}] {text}"


async def fake_raw(model, query, body, ctype, timeout):  # Nova-3
    CALLS.append(("nova", query))
    return {"results": {"channels": [{"alternatives": [{"transcript": "welcome brothers",
            "words": [{"language": "en"}, {"language": "en"}]}]}]}}


async def fake_run(model, payload, timeout):
    if "audio" in payload:  # Whisper
        CALLS.append(("whisper", payload.get("language")))
        return {"text": "স্বাগতম (whisper)", "transcription_info": {"language": "bn"}}
    sysmsg = payload["messages"][0]["content"]
    tgt = sysmsg.split(" into ")[1].split(".")[0]
    CALLS.append(("llama", tgt))
    return {"response": f"L[{tgt}] {payload['messages'][1]['content']}"}


async def recv_until(ws, wants, limit=80):
    for _ in range(limit):
        m = (await asyncio.wait_for(ws.receive(), timeout=4.0)).json()
        if m.get("type") in wants:
            return m
    raise AssertionError(f"did not receive {wants}")


async def run() -> None:
    n = 0
    with tempfile.TemporaryDirectory(prefix="meetings_routea_") as tmpdir:
        tmp = Path(tmpdir)
        server.DB_FILE = tmp / "meetings_db.json"
        server._CAP_PREFS.update(loaded=False, data={})
        MP.RECORDINGS_DIR = tmp / "recordings"; MP.RECORDINGS_DIR.mkdir(parents=True, exist_ok=True)
        MP.INTEGRATIONS_FILE = tmp / "integrations.json"
        server.ROOM_MEDIA_DIR = tmp / "room_media"
        server.ROOMS.clear()
        server.GUEST_PASSWORDS.update({"bh": "", "ab": "", "alertness": ""})
        server.TURN_KEY_ID = server.TURN_KEY_TOKEN = ""
        server.AI_TOKEN, server.AI_ACCOUNT_ID = "ci-token", "ci-account"
        server._AI_STATE["ok"] = True

        async def _no_net_check():  # the token check loop must not reach Cloudflare (and turn subtitles off)
            return True
        server._ai_check_once = _no_net_check
        server.SCRIBE_KEY, server.GT_KEY = "ci-scribe", "ci-google"
        server.SCRIBE_LANGS, server.GT_LANGS = {"bn"}, {"bn"}
        server._to_wav16k = lambda raw: b"\0" * 44 + b"\1\0" * 16000  # 1 s of 'audio'
        server._scribe_stt, server._google_mt = fake_scribe, fake_google
        server._ai_run_raw, server._ai_run = fake_raw, fake_run
        runner = web.AppRunner(server.create_app()); await runner.setup()
        site = web.TCPSite(runner, "127.0.0.1", 0); await site.start()
        port = site._server.sockets[0].getsockname()[1]
        base, wsb = f"http://127.0.0.1:{port}", f"ws://127.0.0.1:{port}"
        async with aiohttp.ClientSession(cookie_jar=aiohttp.CookieJar(unsafe=True)) as john, aiohttp.ClientSession() as anon:
            assert (await john.post(f"{base}/api/auth/login", json={"password": PW})).status == 200
            r = await (await john.post(f"{base}/api/rooms", json={"title": "Prueba", "waitingRoom": False}, headers=BH)).json()
            code = r["room"]["code"]
            j = await john.ws_connect(f"{wsb}/ws", headers=BH)
            await j.send_json({"type": "join", "room": code, "name": "Pastor John", "hostToken": r["hostToken"]})
            await recv_until(j, {"joined"})

            async def enter(name):
                g = await anon.ws_connect(f"{wsb}/ws", headers=BH)
                await g.send_json({"type": "join", "room": code, "name": name})
                return g, await recv_until(g, {"joined"})

            ph, pm = await enter("Philip")      # Bengali speaker and reader
            va, vm = await enter("Valentin")    # Spanish reader
            await j.send_json({"type": "caption_prefs", "read": "en", "speak": "en"})
            await ph.send_json({"type": "caption_prefs", "read": "bn", "speak": "bn"})
            await va.send_json({"type": "caption_prefs", "read": "es", "speak": "es"})
            await asyncio.sleep(0.6)

            async def drain(ws):  # drop captions left over from earlier checks
                try:
                    while True:
                        await asyncio.wait_for(ws.receive(), timeout=0.3)
                except asyncio.TimeoutError:
                    pass

            async def say(who_m, reader_ws):
                await drain(reader_ws)
                pr = server.ROOMS[code].peers[who_m["peerId"]]
                pr.cap_bucket = pr.cap_audio = None  # the per-person rate limit is tested elsewhere
                CALLS.clear()
                hdr = {**BH, "X-Peer-Id": who_m["peerId"], "X-Cap-Ticket": who_m["capTicket"]}
                rr = await anon.post(f"{base}/api/rooms/{code}/caption", data=b"x" * 2000, headers=hdr)
                jr = await rr.json()
                st = jr.get("status") or jr
                assert st == "ok", st
                return await recv_until(reader_ws, {"caption"})

            # 1. a Bengali speaker: Scribe hears, Google translates into EN and ES, no Cloudflare call at all
            cap = await say(pm, j)
            assert ("scribe", "bn") in CALLS and not any(c[0] in ("nova", "whisper", "llama") for c in CALLS), CALLS
            assert cap["lang"] == "bn" and cap["tr"].get("en", "").startswith("G[bn>en]") and cap["tr"].get("es", "").startswith("G[bn>es]"), cap
            print("[PASS] Bengali speech -> Scribe; BN->EN and BN->ES by Google; no Cloudflare call"); n += 1

            # 2. an English speaker: Nova hears; into Bengali by Google, into Spanish by Llama
            cap = await say(r and {"peerId": server.ROOMS[code].host_id, "capTicket": server.ROOMS[code].peers[server.ROOMS[code].host_id].cap_ticket}, ph)
            assert any(c[0] == "nova" for c in CALLS) and ("google", "en", "bn") in CALLS and ("llama", "Spanish") in CALLS, CALLS
            assert not any(c[0] == "scribe" for c in CALLS), CALLS
            assert cap["tr"]["bn"].startswith("G[en>bn]") and cap["tr"]["es"].startswith("L[Spanish]"), cap
            print("[PASS] English speech -> Nova; EN->BN by Google, EN->ES stays on Llama"); n += 1

            # 3. Google fails for one language: Llama takes over for that language only
            FAIL["google"] = {"es"}
            cap = await say(pm, va)
            assert cap["tr"]["es"].startswith("L[Spanish]") and ("llama", "Spanish") in CALLS and ("llama", "English") not in CALLS, (cap, CALLS)
            FAIL["google"] = set()
            print("[PASS] a Google failure falls back to Llama for that language only"); n += 1

            # 4. Scribe fails: Cloudflare Whisper hears the phrase (as before route A)
            FAIL["scribe"] = True
            cap = await say(pm, j)
            assert ("whisper", "bn") in CALLS and cap["text"].endswith("(whisper)"), (CALLS, cap)
            FAIL["scribe"] = False
            print("[PASS] a Scribe failure falls back to Cloudflare Whisper"); n += 1

            # 5. the daily ceilings: over them, the Cloudflare engines are used
            server._EXT_DAY.update(day=server.time.strftime("%Y-%m-%d", server.time.gmtime()), scribe_sec=server.SCRIBE_DAILY_SEC, gt_chars=server.GT_DAILY_CHARS)
            cap = await say(pm, j)
            assert not any(c[0] in ("scribe", "google") for c in CALLS) and ("whisper", "bn") in CALLS and ("llama", "English") in CALLS, CALLS
            server._EXT_DAY.update(scribe_sec=0.0, gt_chars=0)
            print("[PASS] past the daily ceilings the Cloudflare engines take over"); n += 1

            # 6. no keys: exactly the old behaviour
            server.SCRIBE_KEY = server.GT_KEY = ""
            cap = await say(pm, j)
            assert not any(c[0] in ("scribe", "google") for c in CALLS) and ("whisper", "bn") in CALLS, CALLS
            print("[PASS] without the keys nothing changes (Whisper + Llama)"); n += 1
            for w in (ph, va, j):
                await w.close()
        await runner.cleanup()
    print(f"ALL {n} ROUTE-A CHECKS PASSED")


if __name__ == "__main__":
    asyncio.run(run())
