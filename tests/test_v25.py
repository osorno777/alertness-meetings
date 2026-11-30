# -*- coding: utf-8 -*-
"""v2.5 Proyector (John 30 Nov 2026): Bible lookup (RVR1960 default on BH with a per-verse RV1909 switch, NKJV on the
English sites), per-site library (songs, text cards, Greek cards), song import (text, OpenLyrics, OpenSong), order of
service per room, and projection as a ~1 KB text slide with a style. Runs against a local FAKE bolls.life/getbible
(no network)."""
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
PW = "ci-v25-secret-password-2026"
os.environ["MEETINGS_ADMIN_PASSWORD"] = PW
os.environ["MEETINGS_HOST"] = "127.0.0.1"
os.environ["MEETINGS_TRUST_PROXY"] = "0"

import aiohttp  # noqa: E402
from aiohttp import web  # noqa: E402
import media_pipeline as MP  # noqa: E402
import proyector as PJ  # noqa: E402
import server  # noqa: E402

BH = {"Host": "meet.bautistashistoricos.com"}
AAI = {"Host": "meet.alertnessai.com"}
GPW = "placeholder-bh-entry"

CH = {
    "RV1960": {16: "Porque de tal manera amó Dios al mundo,  que ha dado a su Hijo <S>3439</S>unigénito,  para que todo aquel que en él cree,  no se pierda,  mas tenga vida eterna.",
               17: "Porque no envió Dios a su Hijo al mundo para condenar al mundo,  sino para que el mundo sea salvo por él."},
    "NKJV": {16: "For God so loved the world that He gave His only begotten  Son<sup>a</sup>, that whoever believes in Him should not perish but have everlasting life.",
             17: "For God did not send His Son into the world to condemn the world, but that the world through Him might be saved."},
    "valera": {16: "Porque de tal manera amó Dios al mundo, que ha dado á su Hijo unigénito, para que todo aquel que en él cree, no se pierda, mas tenga vida eterna. ",
               17: "Porque no envió Dios á su Hijo al mundo para que condene al mundo, mas para que el mundo sea salvo por él. "},
}


class FakeBible:
    def __init__(self) -> None:
        self.calls: list[str] = []
        self.down = False

    def app(self) -> web.Application:
        a = web.Application()
        a.router.add_get("/get-text/{code}/{book}/{ch}/", self.bolls)
        a.router.add_get("/{code}/{book}/{ch}.json", self.getbible)
        return a

    async def bolls(self, r: web.Request) -> web.Response:
        self.calls.append(r.path)
        if self.down:
            return web.Response(status=502)
        code, book, ch = r.match_info["code"], int(r.match_info["book"]), int(r.match_info["ch"])
        if book != 43 or ch != 3 or code not in CH:
            return web.json_response([])
        return web.json_response([{"pk": i, "verse": v, "text": t} for i, (v, t) in enumerate(CH[code].items())])

    async def getbible(self, r: web.Request) -> web.Response:
        self.calls.append(r.path)
        if self.down:
            return web.Response(status=502)
        if r.match_info["code"] != "valera" or r.match_info["book"] != "43" or r.match_info["ch"] != "3":
            return web.json_response({"verses": []})
        return web.json_response({"translation": "Reina Valera (1909)", "book_nr": 43, "chapter": 3,
                                  "verses": [{"chapter": 3, "verse": v, "name": f"Juan 3:{v}", "text": t} for v, t in CH["valera"].items()]})


async def recv_until(ws, want, limit=80):
    for _ in range(limit):
        m = (await asyncio.wait_for(ws.receive(), timeout=4.0)).json()
        if m.get("type") == want:
            return m
    raise AssertionError(f"did not receive {want}")


async def join_guest(sess, wsb, code, name, host_ws):
    g = await sess.ws_connect(f"{wsb}/ws", headers=BH)
    await g.send_json({"type": "join", "room": code, "name": name, "sitePassword": GPW})
    w = (await asyncio.wait_for(g.receive(), 4)).json()
    if w["type"] == "waiting":
        await host_ws.send_json({"type": "admit", "peerId": w["peerId"]})
    return g, await recv_until(g, "joined")


OPENLYRICS = """<?xml version="1.0" encoding="UTF-8"?>
<song xmlns="http://openlyrics.info/namespace/2009/song" version="0.8">
  <properties><titles><title>Castillo Fuerte</title></titles><authors><author>Martín Lutero</author></authors></properties>
  <lyrics>
    <verse name="v1"><lines>Castillo fuerte es nuestro Dios,<br/>defensa y buen escudo</lines></verse>
    <verse name="c"><lines><chord name="G"/>Con su poder<br/>nos librará</lines></verse>
  </lyrics>
</song>""".encode("utf-8")
OPENSONG = """<?xml version="1.0" encoding="UTF-8"?>
<song><title>Sublime Gracia</title><author>John Newton</author>
<lyrics>[V1]
.G       C
 Sublime gracia del Señor
 que a un infeliz salvó
[V2]
 Su gracia me enseñó a temer
</lyrics></song>""".encode("utf-8")
GLOSARIO = """<html><head><title>Glosario griego y hebreo — Van primero: el sarcasmo profético</title></head><body>
<section class="slide active"><div class="tag"><span class="num">01</span> · Hebreo · Oseas 6:6</div><h1 class="word hebrew">חֶסֶד</h1>
<p class="translit">ḥesed</p><p class="gloss">“Misericordia”</p><div class="ref">La clave</div><p class="note">Dios quiere <span class="hb">חֶסֶד</span>.</p></section>
<section class="slide"><div class="tag"><span class="num">02</span> · Griego · Mateo 21:29</div><h1 class="word">μετάνοια</h1>
<p class="translit">metanoia</p><p class="gloss">“Arrepentimiento”</p><div class="ref">La palabra</div><p class="note">Cambio de mente.</p></section>
<script>alert('never runs')</script></body></html>""".encode("utf-8")


def sermon_docx() -> bytes:
    import io, zipfile
    paras = ["BAUTISTAS HISTÓRICOS", "VAN PRIMERO: EL SARCASMO PROFÉTICO", "Los publicanos responden", "Basado en: Mateo 21:28-32 (RVR1960)",
             "PREGUNTA CENTRAL: ¿Es posible?", "LOS CINCO PUNTOS PRINCIPALES DEL SERMÓN", "A. Contexto", "B. Malas noticias", "C. Buenas noticias",
             "D. Aplicación", "E. Conclusión", "Texto Base: Mateo 21:28-32"]
    xml = "<w:document><w:body>" + "".join(f"<w:p><w:r><w:t>{p}</w:t></w:r></w:p>" for p in paras) + "</w:body></w:document>"
    b = io.BytesIO()
    with zipfile.ZipFile(b, "w") as z:
        z.writestr("word/document.xml", xml)
    return b.getvalue()


XXE = b'<?xml version="1.0"?><!DOCTYPE song [<!ENTITY x SYSTEM "file:///c:/windows/win.ini">]><song><title>&x;</title><lyrics>[V1]\n a</lyrics></song>'


async def run() -> None:
    n = 0
    fake = FakeBible()
    with tempfile.TemporaryDirectory(prefix="meetings_v25_") as tmpdir:
        tmp = Path(tmpdir)
        server.DB_FILE = tmp / "meetings_db.json"
        MP.RECORDINGS_DIR = tmp / "recordings"; MP.RECORDINGS_DIR.mkdir(parents=True, exist_ok=True)
        MP.INTEGRATIONS_FILE = tmp / "integrations.json"
        server.ROOM_MEDIA_DIR = tmp / "room_media"
        server.ROOMS.clear()
        server.GUEST_PASSWORDS.update({"bh": GPW, "ab": "", "alertness": ""})
        server.TURN_KEY_ID = server.TURN_KEY_TOKEN = ""
        fr = web.AppRunner(fake.app()); await fr.setup()
        fs = web.TCPSite(fr, "127.0.0.1", 0); await fs.start()
        fb = f"http://127.0.0.1:{fs._server.sockets[0].getsockname()[1]}"
        server.PROY_BIBLE = PJ.Bible(tmp / "bible_cache", bolls_base=fb, getbible_base=fb)
        server.PROY_LIB = PJ.Library(tmp / "library")
        runner = web.AppRunner(server.create_app()); await runner.setup()
        site = web.TCPSite(runner, "127.0.0.1", 0); await site.start()
        port = site._server.sockets[0].getsockname()[1]
        base, wsb = f"http://127.0.0.1:{port}", f"ws://127.0.0.1:{port}"
        async with aiohttp.ClientSession(cookie_jar=aiohttp.CookieJar(unsafe=True)) as john, aiohttp.ClientSession() as anon:
            # --- access --------------------------------------------------------------------------------------------
            for path in ("/api/proyector/library", "/api/proyector/bible?ref=Juan+3:16", "/api/proyector/agenda/x"):
                assert (await anon.get(base + path, headers=BH)).status == 401, path
            assert (await anon.post(base + "/api/proyector/library", json={"kind": "text", "title": "x"}, headers=BH)).status == 401
            print("[PASS] access: without host login or a host/co-host token every Proyector call is refused"); n += 1
            assert (await john.post(f"{base}/api/auth/login", json={"password": PW})).status == 200
            lb = await (await john.get(f"{base}/api/proyector/library", headers=BH)).json()
            la = await (await john.get(f"{base}/api/proyector/library", headers=AAI)).json()
            assert lb["brand"] == "bh" and lb["defaultVersion"] == "RVR1960" and lb["items"] == []
            assert la["brand"] == "alertness" and la["defaultVersion"] == "NKJV"
            print("[PASS] versions: BH defaults to RVR1960, the English site to NKJV"); n += 1

            # --- Bible ---------------------------------------------------------------------------------------------
            r = await (await john.get(f"{base}/api/proyector/bible", params={"ref": "Juan 3:16-17"}, headers=BH)).json()
            assert r["ref"] == "Juan 3:16-17" and r["version"] == "RVR1960" and [v["v"] for v in r["verses"]] == [16, 17], r
            t16 = r["verses"][0]["text"]
            assert "<" not in t16 and "  " not in t16 and "3439" not in t16 and t16.startswith("Porque de tal manera amó Dios al mundo, que ha dado a su Hijo unigénito"), t16
            print("[PASS] Bible: 'Juan 3:16-17' -> RVR1960, Strong's numbers and double spaces removed"); n += 1
            r2 = await (await john.get(f"{base}/api/proyector/bible", params={"ref": "Jn 3:16-17", "alt": "17:RV1909"}, headers=BH)).json()
            assert [(v["v"], v["version"]) for v in r2["verses"]] == [(16, "RVR1960"), (17, "RV1909")], r2
            assert r2["verses"][1]["text"] == "Porque no envió Dios á su Hijo al mundo para que condene al mundo, mas para que el mundo sea salvo por él."
            print("[PASS] Bible: verse 17 switched to RV1909, verse 16 stays RVR1960"); n += 1
            calls = len(fake.calls)
            await john.get(f"{base}/api/proyector/bible", params={"ref": "Juan 3:16", "alt": "16:RV1909"}, headers=BH)
            assert len(fake.calls) == calls, fake.calls
            assert (tmp / "bible_cache" / "RVR1960" / "43_003.json").exists()
            print("[PASS] Bible: chapters are cached (memory + disk); no second fetch"); n += 1
            r3 = await (await john.get(f"{base}/api/proyector/bible", params={"ref": "John 3:16"}, headers=AAI)).json()
            assert r3["ref"] == "John 3:16" and r3["version"] == "NKJV" and "<" not in r3["verses"][0]["text"] and "begotten Son," in r3["verses"][0]["text"], r3
            print("[PASS] Bible: English site -> NKJV, footnote marks removed"); n += 1
            assert (await john.get(f"{base}/api/proyector/bible", params={"ref": "Juan 99:1"}, headers=BH)).status == 400
            assert (await john.get(f"{base}/api/proyector/bible", params={"ref": "Juan 3:16", "v": "XYZ"}, headers=BH)).status == 400
            fake.down = True
            assert (await john.get(f"{base}/api/proyector/bible", params={"ref": "Romanos 8:28"}, headers=BH)).status == 503
            fake.down = False
            print("[PASS] Bible: bad reference / bad version -> 400; source down -> 503"); n += 1

            # --- library ---------------------------------------------------------------------------------------------
            song = {"kind": "song", "title": "Cuán Grande es Él", "number": "12",
                    "sections": [{"label": "V1", "text": "Señor mi Dios, al contemplar los cielos"}, {"label": "C", "text": "Mi corazón entona la canción"}]}
            s1 = await (await john.post(f"{base}/api/proyector/library", json=song, headers=BH)).json()
            g1 = await (await john.post(f"{base}/api/proyector/library", json={"kind": "greek", "title": "Agapē", "orig": "ἀγάπη",
                                         "translit": "agápē", "meaning": "amor", "ref": "1 Co 13:4"}, headers=BH)).json()
            assert s1["ok"] and g1["ok"]
            bad = await john.post(f"{base}/api/proyector/library", json={"kind": "song", "title": "sin letra", "sections": []}, headers=BH)
            bad2 = await john.post(f"{base}/api/proyector/library", json={"kind": "script", "title": "x"}, headers=BH)
            assert bad.status == 400 and bad2.status == 400
            assert [i["title"] for i in (await (await john.get(f"{base}/api/proyector/library", headers=AAI)).json())["items"]] == []
            print("[PASS] library: song + Greek card saved on BH; empty or unknown items refused; AAI library separate"); n += 1

            # --- import ----------------------------------------------------------------------------------------------
            form = aiohttp.FormData()
            form.add_field("file", "Coro:\nAleluya\n\nEstrofa 1\nGloria a Dios\n".encode("utf-8"), filename="Aleluya.txt")
            form.add_field("file", OPENLYRICS, filename="castillo.xml")
            form.add_field("file", OPENSONG, filename="Sublime Gracia")
            form.add_field("file", XXE, filename="malo.xml")
            im = await (await john.post(f"{base}/api/proyector/import", data=form, headers=BH)).json()
            assert im["added"] == 3 and im["failed"] == ["malo.xml"], im
            items = {i["title"]: i for i in (await (await john.get(f"{base}/api/proyector/library", headers=BH)).json())["items"]}
            assert items["Aleluya"]["sections"] == [{"label": "Coro", "text": "Aleluya"}, {"label": "Estrofa 1", "text": "Gloria a Dios"}], items["Aleluya"]
            assert items["Castillo Fuerte"]["author"] == "Martín Lutero" and items["Castillo Fuerte"]["sections"][1] == {"label": "c", "text": "Con su poder\nnos librará"}, items["Castillo Fuerte"]
            assert items["Sublime Gracia"]["sections"][0] == {"label": "V1", "text": "Sublime gracia del Señor\nque a un infeliz salvó"}, items["Sublime Gracia"]
            print("[PASS] import: text, OpenLyrics and OpenSong songs added (chords dropped); an XML with a DOCTYPE refused"); n += 1
            form2 = aiohttp.FormData()
            form2.add_field("file", GLOSARIO, filename="2026 11 08 Van primero - glosario.html")
            form2.add_field("file", sermon_docx(), filename="2026 11 08 Van primero.docx")
            im2 = await (await john.post(f"{base}/api/proyector/import", data=form2, headers=BH)).json()
            assert im2["added"] == 2 + 4 and im2["failed"] == [], im2
            its = (await (await john.get(f"{base}/api/proyector/library", headers=BH)).json())["items"]
            gk = [i for i in its if i["kind"] == "greek" and i["orig"] in ("חֶסֶד", "μετάνοια")]
            assert len(gk) == 2 and gk[0]["script"] == "he" and gk[1]["script"] == "grc" and gk[1]["ref"] == "Mateo 21:29", gk
            assert gk[0]["note"] == "Dios quiere חֶסֶד." and gk[0]["heading"] == "La clave" and "never runs" not in str(its)
            ot = [i["title"] for i in its if i["kind"] == "text" and i["title"].startswith("Van Primero")]
            assert ot == ["Van Primero: El Sarcasmo Profético", "Van Primero: El Sarcasmo Profético — Pregunta central",
                          "Van Primero: El Sarcasmo Profético — Puntos del sermón", "Van Primero: El Sarcasmo Profético — Texto Base"], ot
            print("[PASS] import: the sermon glossary page -> Greek/Hebrew cards (no script kept); the sermon .docx -> outline cards"); n += 1

            # --- co-host access, agenda, projection --------------------------------------------------------------------
            r1 = await (await john.post(f"{base}/api/rooms", json={"title": "Culto"}, headers=BH)).json()
            code = r1["room"]["code"]
            j = await john.ws_connect(f"{wsb}/ws", headers=BH)
            await j.send_json({"type": "join", "room": code, "name": "Pastor John", "hostToken": r1["hostToken"]})
            jj = await recv_until(j, "joined")
            v, vj = await join_guest(anon, wsb, code, "Valentin", j)
            p, pj = await join_guest(anon, wsb, code, "Pamela", j)
            assert (await anon.get(f"{base}/api/proyector/library", headers={**BH, "X-Room-Code": code, "X-Mod-Token": "nope"})).status == 401
            await j.send_json({"type": "make_cohost", "peerId": vj["peerId"]})
            vtok = (await recv_until(v, "role_changed"))["modToken"]
            VH = {**BH, "X-Room-Code": code, "X-Mod-Token": vtok}
            lv = await (await anon.get(f"{base}/api/proyector/library", headers=VH)).json()
            assert lv["brand"] == "bh" and len(lv["items"]) == 11
            print("[PASS] co-host: the room's moderator token opens the BH library; a wrong token does not"); n += 1
            agenda = {"entries": [{"kind": "item", "id": s1["item"]["id"]}, {"kind": "bible", "ref": "Juan 3:16-17", "version": "RVR1960", "alt": {"17": "RV1909", "x": "RV1909"}},
                                  {"kind": "text", "title": "Anuncios", "body": "Cena el viernes"}, {"kind": "item", "id": "it_doesnotexist"}, {"kind": "bible", "ref": "nada", "version": "RVR1960"}]}
            ag = await (await anon.put(f"{base}/api/proyector/agenda/{code}", json=agenda, headers=VH)).json()
            assert [e["kind"] for e in ag["entries"]] == ["item", "bible", "text"] and ag["entries"][1]["alt"] == {"17": "RV1909"}, ag
            got = await (await john.get(f"{base}/api/proyector/agenda/{code}", headers=BH)).json()
            assert got["entries"] == ag["entries"]
            assert (await anon.get(f"{base}/api/proyector/agenda/otra-sala", headers=VH)).status == 401
            print("[PASS] agenda: saved per room by a co-host (unknown items and bad refs dropped); read back by the host; other rooms closed"); n += 1

            await v.send_json({"type": "present_slide", "slide": {"kind": "text", "style": "song", "title": "Cuán Grande es Él — C", "body": "Mi corazón entona la canción", "footer": "1/2"}})
            sl = (await recv_until(p, "present_slide"))["slide"]
            assert sl["style"] == "song" and sl["body"] == "Mi corazón entona la canción", sl
            await v.send_json({"type": "present_slide", "slide": {"kind": "text", "style": "<script>", "title": "x", "body": "y"}})
            sl2 = (await recv_until(p, "present_slide"))["slide"]
            assert "style" not in sl2
            print("[PASS] projection: a co-host's song slide reaches everyone as text with its style; unknown styles dropped"); n += 1
            dl = await anon.delete(f"{base}/api/proyector/library/{g1['item']['id']}", headers=VH)
            assert dl.status == 200 and len((await (await john.get(f"{base}/api/proyector/library", headers=BH)).json())["items"]) == 10
            print("[PASS] library: a co-host deletes a card"); n += 1
            for w in (j, v, p):
                await w.close()
        await runner.cleanup(); await fr.cleanup()
    # review finding 2: importers are linear-time and capped (a hostile page must not freeze the server)
    import time as _t
    t0 = _t.time()
    PJ.glossary_cards_from_html(b'<section class="slide">' * 40000)
    PJ.outline_cards_from_docx(sermon_docx())
    bad16 = '<?xml version="1.0" encoding="UTF-16"?><song><title>x</title></song>'.encode("utf-16")
    try:
        PJ.song_from_opensong(bad16); raise AssertionError("UTF-16 XML must be refused")
    except ValueError:
        pass
    assert _t.time() - t0 < 3, _t.time() - t0
    print("[PASS] importers: a 900 KB hostile glossary parses in under 3 s; UTF-16 XML refused"); n += 1
    print(f"ALL {n} V2.5 CHECKS PASSED")


if __name__ == "__main__":
    asyncio.run(run())
