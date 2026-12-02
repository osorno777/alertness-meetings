# -*- coding: utf-8 -*-
"""v2.9b (John 1 Dec 2026): invitees answer Yes / No / Maybe for a scheduled meeting's next date; the host (logged
in, start screen) and hosts / co-hosts inside that meeting see who will come; nobody else sees names."""
import os as _os, sys as _sys
_sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__)))
import _guard  # noqa: E402,F401
import asyncio
import datetime
import os
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
PW = "ci-rsvp-password-2026"
os.environ["MEETINGS_ADMIN_PASSWORD"] = PW
os.environ["MEETINGS_HOST"] = "127.0.0.1"
os.environ["MEETINGS_TRUST_PROXY"] = "0"

import aiohttp  # noqa: E402
from aiohttp import web  # noqa: E402
import media_pipeline as MP  # noqa: E402
import server  # noqa: E402

BH = {"Host": "meet.bautistashistoricos.com", "Origin": "http://meet.bautistashistoricos.com"}
SID = "bh-culto-adoracion"   # default BH schedule: Sunday 18:30


async def recv_until(ws, wants, limit=80):
    for _ in range(limit):
        m = (await asyncio.wait_for(ws.receive(), timeout=4.0)).json()
        if m.get("type") in wants:
            return m
    raise AssertionError(f"did not receive {wants}")


async def never(ws, wants, secs=1.0):
    try:
        while True:
            m = (await asyncio.wait_for(ws.receive(), timeout=secs)).json()
            if m.get("type") in wants:
                return False
    except asyncio.TimeoutError:
        return True


def dates() -> int:
    n = 0
    D = datetime.datetime
    sun = {"recurrence": "weekly", "days": [0], "time": "18:30", "durationMin": 90}
    # Tuesday 1 Dec 2026 15:00 -> Sunday 6 Dec; Sunday 6 Dec 19:00 (meeting running) -> same day; 20:30 -> 13 Dec
    assert server.next_occurrence(sun, D(2026, 12, 1, 15, 0)) == "2026-12-06"
    assert server.next_occurrence(sun, D(2026, 12, 6, 19, 0)) == "2026-12-06"
    assert server.next_occurrence(sun, D(2026, 12, 6, 20, 30)) == "2026-12-13"
    assert server.next_occurrence({"recurrence": "once", "date": "2026-12-24", "time": "20:00"}) == "2026-12-24"
    assert server.next_occurrence({"recurrence": "daily", "time": "12:00", "durationMin": 60}, D(2026, 12, 1, 13, 30)) == "2026-12-02"
    assert server.next_occurrence({"recurrence": "weekly", "days": [], "time": "10:00"}, D(2026, 12, 1)) == ""
    # review e80b3ba: bad values never raise; a past one-time meeting takes no answers; midnight-crossing keeps today
    for bad in ({"recurrence": "weekly", "days": [0], "time": "25:00"}, {"recurrence": "weekly", "days": [0], "time": "10:60"},
                {"recurrence": "weekly", "days": [0], "time": "10:00", "durationMin": "abc"}, {"recurrence": "weekly", "days": 5},
                {"recurrence": "weekly", "days": ["\u00b2"], "time": "10:00"}, {"recurrence": "once", "date": "05/12/2026"}):
        assert isinstance(server.next_occurrence(bad, D(2026, 12, 1)), str)
    assert server.next_occurrence({"recurrence": "once", "date": "2026-11-20", "time": "20:00"}, D(2026, 12, 1)) == ""
    late = {"recurrence": "weekly", "days": [2], "time": "23:30", "durationMin": 90}  # Tuesday 23:30-01:00
    assert server.next_occurrence(late, D(2026, 12, 2, 0, 30)) == "2026-12-01"
    print("[PASS] next meeting date: weekly (before, during, after), once (and expired), daily, bad values, midnight"); n += 1
    return n


async def run() -> None:
    n = dates()
    with tempfile.TemporaryDirectory(prefix="meetings_rsvp_") as tmpdir:
        tmp = Path(tmpdir)
        server.DB_FILE = tmp / "meetings_db.json"
        server._RSVP.update(loaded=False, data={})
        server._SHARED_BUCKETS.clear()
        MP.RECORDINGS_DIR = tmp / "recordings"; MP.RECORDINGS_DIR.mkdir(parents=True, exist_ok=True)
        MP.INTEGRATIONS_FILE = tmp / "integrations.json"
        server.ROOM_MEDIA_DIR = tmp / "room_media"
        server.ROOMS.clear()
        server.GUEST_PASSWORDS.update({"bh": "", "ab": "", "alertness": ""})
        server.TURN_KEY_ID = server.TURN_KEY_TOKEN = ""
        runner = web.AppRunner(server.create_app()); await runner.setup()
        site = web.TCPSite(runner, "127.0.0.1", 0); await site.start()
        port = site._server.sockets[0].getsockname()[1]
        base, wsb = f"http://127.0.0.1:{port}", f"ws://127.0.0.1:{port}"
        async with aiohttp.ClientSession(cookie_jar=aiohttp.CookieJar(unsafe=True)) as john, aiohttp.ClientSession() as anon:
            # 1. the schedule list carries the next date
            sch = await (await anon.get(f"{base}/api/schedules?brand=bh", headers=BH)).json()
            s = next(x for x in sch["schedules"] if x["id"] == SID)
            assert s["nextOcc"] and s["nextOcc"] == server.next_occurrence(s), s
            print("[PASS] the schedule list shows each meeting's next date"); n += 1
            # 2. anyone answers; the token lets them change it (one entry, not two)
            r = await (await anon.post(f"{base}/api/schedules/{SID}/rsvp", json={"name": "Philip", "answer": "yes"}, headers=BH)).json()
            tok = r["token"]
            assert r["answer"] == "yes" and r["occurrence"] == s["nextOcc"], r
            r2 = await (await anon.post(f"{base}/api/schedules/{SID}/rsvp", json={"name": "Philip", "answer": "maybe", "token": tok}, headers=BH)).json()
            assert r2["token"] == tok and r2["answer"] == "maybe"
            await anon.post(f"{base}/api/schedules/{SID}/rsvp", json={"name": "Pamela", "answer": "no"}, headers=BH)
            await anon.post(f"{base}/api/schedules/{SID}/rsvp", json={"name": "Valentín", "answer": "yes"}, headers=BH)
            mine = await (await anon.get(f"{base}/api/schedules/{SID}/rsvp?token={tok}", headers=BH)).json()
            assert mine["mine"] == {"name": "Philip", "answer": "maybe"} and "yes" not in mine, mine
            print("[PASS] anyone can answer and change their answer; a guest sees only their own answer"); n += 1
            # 3. bad input
            for bad in ({"name": "", "answer": "yes"}, {"name": "X", "answer": "si"}, {"name": "X"}):
                rr = await anon.post(f"{base}/api/schedules/{SID}/rsvp", json=bad, headers=BH)
                assert rr.status == 400, (bad, rr.status)
            assert (await anon.post(f"{base}/api/schedules/nope/rsvp", json={"name": "X", "answer": "yes"}, headers=BH)).status == 404
            # review e80b3ba BLOCKER: a lone surrogate must not break saving for everyone; odd types are refused
            server._SHARED_BUCKETS.clear()  # the burst was used by the checks above
            rr = await anon.post(f"{base}/api/schedules/{SID}/rsvp", data='{"name":"\\ud800Bob","answer":"yes"}',
                                 headers={**BH, "Content-Type": "application/json"})
            assert rr.status == 200, rr.status
            ok2 = await anon.post(f"{base}/api/schedules/{SID}/rsvp", json={"name": "Inocente", "answer": "yes"}, headers=BH)
            assert ok2.status == 200, "a later answer must still save"
            assert (await anon.post(f"{base}/api/schedules/{SID}/rsvp", json={"name": ["a", "b"], "answer": "yes"}, headers=BH)).status == 400
            assert server._rsvp_file().read_bytes().isascii(), "rsvp.json is written ASCII-escaped"
            print("[PASS] a missing name, an unknown answer, an unknown meeting or a list as name is refused; a bad character cannot break saving"); n += 1
            # 4. the list: host only
            assert (await anon.get(f"{base}/api/schedules/{SID}/rsvps", headers=BH)).status == 401
            assert (await john.post(f"{base}/api/auth/login", json={"password": PW}, headers=BH)).status == 200
            L = await (await john.get(f"{base}/api/schedules/{SID}/rsvps", headers=BH)).json()
            names = {k: sorted(e["name"] for e in L[k]) for k in ("yes", "no", "maybe")}
            assert names["no"] == ["Pamela"] and names["maybe"] == ["Philip"] and "Valentín" in names["yes"], names
            assert all("a" not in e and "token" not in e for k in ("yes", "no", "maybe") for e in L[k]), "no address or token in the report"
            print("[PASS] the logged-in host sees Yes / No / Maybe with names; a guest gets 401"); n += 1
            # 5. inside the meeting: host / co-hosts get the list, a guest does not
            rr = await (await john.post(f"{base}/api/rooms", json={"title": "Culto", "code": s["code"], "waitingRoom": False}, headers=BH)).json()
            code = rr["room"]["code"]
            j = await john.ws_connect(f"{wsb}/ws", headers=BH)
            await j.send_json({"type": "join", "room": code, "name": "Pastor John", "hostToken": rr["hostToken"]})
            await recv_until(j, {"joined"})
            g = await anon.ws_connect(f"{wsb}/ws", headers=BH)
            await g.send_json({"type": "join", "room": code, "name": "Hermano"})
            await recv_until(g, {"joined"})
            await g.send_json({"type": "rsvp_list_get"})
            assert await never(g, {"rsvp_list"}, 1.0)
            await j.send_json({"type": "rsvp_list_get"})
            m = await recv_until(j, {"rsvp_list"})
            assert code == server.room_code_for(s["brand"], s["code"]), (code, s["code"])  # BH: reunion-bh
            mine = [x for x in m["lists"] if x["id"] == SID]  # BH: every BH schedule's list is in reunion-bh
            assert mine and len(mine[0]["yes"]) >= 1, m
            print(f"[PASS] in the meeting the host gets the list (room {code}), a guest asking gets nothing"); n += 1
            for w in (g, j):
                await w.close()
            # 6. the rate limit per address
            server._SHARED_BUCKETS.clear()
            codes = [(await anon.post(f"{base}/api/schedules/{SID}/rsvp", json={"name": f"Bot {i}", "answer": "yes"}, headers=BH)).status for i in range(12)]
            assert codes.count(429) >= 3 and codes[0] == 200, codes
            print(f"[PASS] one address cannot flood the list: {codes.count(429)} of 12 refused"); n += 1
            # per-address cap per date
            server._SHARED_BUCKETS.clear(); server.RSVP_PER_ADDR = 5
            sts = []
            for i in range(9):
                server._SHARED_BUCKETS.clear()
                sts.append((await anon.post(f"{base}/api/schedules/{SID}/rsvp", json={"name": f"Wifi {i}", "answer": "yes"}, headers=BH)).status)
            assert 429 in sts, sts
            server.RSVP_PER_ADDR = 40
            print("[PASS] one address cannot fill a meeting date (per-address cap)"); n += 1
            # 7. answers survive a restart (rsvp.json); deleting the schedule removes them
            server._RSVP.update(loaded=False, data={})
            L2 = await (await john.get(f"{base}/api/schedules/{SID}/rsvps", headers=BH)).json()
            assert "Pamela" in [e["name"] for e in L2["no"]]
            assert (await john.delete(f"{base}/api/schedules/{SID}", headers=BH)).status == 200
            assert not any(k.startswith(SID + "|") for k in server._rsvp_load())
            print("[PASS] answers survive a restart and go away with their meeting"); n += 1
        await runner.cleanup()
    print(f"ALL {n} RSVP CHECKS PASSED")


if __name__ == "__main__":
    asyncio.run(run())
