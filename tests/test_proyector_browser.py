# -*- coding: utf-8 -*-
"""v2.5 Proyector in a real (headless) browser, against a local FAKE bolls.life / getbible:
the host imports Valentín's glossary page, shows a Greek/Hebrew card, looks up Juan 3:16-17 (RVR1960), switches
verse 17 to RV1909, steps with the arrow key, adds the passage to the order of service, and stops."""
import os as _os, sys as _sys
_sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__)))
import _guard  # noqa: E402,F401
import asyncio
import os
import tempfile
import threading

from aiohttp import web
from playwright.sync_api import sync_playwright

PW = "ci-page-load-secret-password-2026"
GLOSARIO = """<html><head><title>Glosario griego y hebreo — Van primero: el sarcasmo profético</title></head><body>
<section class="slide active"><div class="tag"><span class="num">01</span> · Hebreo · Oseas 6:6</div><h1 class="word hebrew">חֶסֶד</h1>
<p class="translit">ḥesed</p><p class="gloss">“Misericordia / lealtad amorosa”</p><div class="ref">La clave de la serie</div><p class="note">Dios quiere misericordia.</p></section>
<section class="slide"><div class="tag"><span class="num">02</span> · Griego · Mateo 21:29</div><h1 class="word">μετάνοια</h1>
<p class="translit">metanoia</p><p class="gloss">“Arrepentimiento”</p><div class="ref">La palabra</div><p class="note">Cambio de mente.</p></section>
</body></html>"""
V60 = {16: "Porque de tal manera amó Dios al mundo, que ha dado a su Hijo unigénito.", 17: "Porque no envió Dios a su Hijo al mundo para condenar al mundo."}
V09 = {16: "Porque de tal manera amó Dios al mundo, que ha dado á su Hijo unigénito.", 17: "Porque no envió Dios á su Hijo al mundo para que condene al mundo."}


def fake_bible_thread() -> int:
    ready: dict = {}

    async def main() -> None:
        async def bolls(r: web.Request) -> web.Response:
            if r.match_info["book"] == "43" and r.match_info["ch"] == "3":
                return web.json_response([{"pk": v, "verse": v, "text": t} for v, t in V60.items()])
            return web.json_response([])

        async def getbible(r: web.Request) -> web.Response:
            return web.json_response({"verses": [{"verse": v, "text": t} for v, t in V09.items()]})
        a = web.Application()
        a.router.add_get("/get-text/{code}/{book}/{ch}/", bolls)
        a.router.add_get("/{code}/{book}/{ch}.json", getbible)
        rr = web.AppRunner(a); await rr.setup()
        s = web.TCPSite(rr, "127.0.0.1", 0); await s.start()
        ready["port"] = s._server.sockets[0].getsockname()[1]
        await asyncio.Event().wait()

    threading.Thread(target=lambda: asyncio.run(main()), daemon=True).start()
    for _ in range(100):
        if "port" in ready:
            return ready["port"]
        threading.Event().wait(0.05)
    raise RuntimeError("fake bible did not start")


def main() -> None:
    port = fake_bible_thread()
    os.environ["MEETINGS_BOLLS_BASE"] = f"http://127.0.0.1:{port}"
    os.environ["MEETINGS_GETBIBLE_BASE"] = f"http://127.0.0.1:{port}"
    from test_page_load import start_server
    with tempfile.TemporaryDirectory(prefix="meetings_proy_") as tmp:
        gl = os.path.join(tmp, "2026 11 08 Van primero - glosario.html")
        open(gl, "w", encoding="utf-8").write(GLOSARIO)
        proc, base, _ = start_server(tmp)
        try:
            with sync_playwright() as p:
                b = p.chromium.launch(args=["--use-fake-ui-for-media-stream", "--use-fake-device-for-media-stream"])
                ctx = b.new_context(viewport={"width": 1366, "height": 860}, permissions=["camera", "microphone"])
                pg = ctx.new_page()
                errs: list[str] = []
                pg.on("pageerror", lambda e: errs.append(str(e)[:200]))
                pg.goto(base + "/?brand=bh", wait_until="load")
                assert pg.evaluate("""async (pw) => (await fetch('/api/auth/login', {method: 'POST',
                    headers: {'Content-Type': 'application/json'}, body: JSON.stringify({password: pw})})).status""", PW) == 200
                pg.reload(wait_until="load"); pg.wait_for_timeout(1500)
                pg.fill("#inpName", "Pastor Prueba")
                pg.click("#btnCreateStart")
                pg.wait_for_selector("#callView:not(.hidden)", timeout=15000)
                pg.wait_for_timeout(800)
                pg.evaluate("() => { const p = document.getElementById('popCaptions'); if (p) p.classList.add('hidden'); }")
                assert pg.locator("#btnProy").is_visible(), "host sees the Proyector button"
                pg.click("#btnProy")
                pg.wait_for_selector("#modalProy:not(.hidden)")
                pg.click("#ptImport")
                pg.set_input_files("#proyFiles", gl)
                pg.click("#btnProyImport")
                pg.wait_for_function("() => document.getElementById('proyImportMsg').textContent.includes('2')", timeout=10000)
                print("[PASS] import: the glossary page becomes 2 cards in the BH library")
                pg.click("#ptLib")
                pg.click("#proyLibList [data-pitem] >> nth=0")
                pg.click("#btnProyShowFirst")
                pg.wait_for_selector("#activeSlideText:not(.hidden)", timeout=5000)
                assert pg.get_attribute("#activeSlideText", "data-style") == "greek"
                assert pg.inner_text("#activeSlideTitle") in ("חֶסֶד", "μετάνοια"), pg.inner_text("#activeSlideTitle")
                assert pg.locator("#proyCtl").is_visible()
                print(f"[PASS] show: a Greek/Hebrew card on the stage ({pg.inner_text('#activeSlideTitle')!r}), control bar visible")

                pg.click("#btnProyOpen")
                pg.click("#ptBible")
                pg.fill("#proyRef", "Juan 3:16-17")
                pg.press("#proyRef", "Enter")
                pg.wait_for_selector("#proyPreview [data-pslide='1']", timeout=10000)
                pg.click("#proyPreview [data-palt='17']")
                pg.wait_for_function("() => document.querySelector(\"#proyPreview [data-pslide='1'] .proy-slide-b\")?.textContent.includes('á su Hijo')", timeout=10000)
                print("[PASS] Bible: Juan 3:16-17 RVR1960; verse 17 switched to RV1909 alone")
                pg.click("#btnProyAddOrder")
                pg.wait_for_timeout(500)
                pg.click("#proyPreview [data-pshow='0']")
                pg.click("#btnProyClose")
                pg.wait_for_timeout(300)
                assert "16" in pg.inner_text("#activeSlideTitle") and "RVR1960" in pg.inner_text("#activeSlideTitle"), pg.inner_text("#activeSlideTitle")
                pg.mouse.click(5, 5)
                pg.keyboard.press("ArrowRight")
                pg.wait_for_timeout(500)
                t2 = pg.inner_text("#activeSlideTitle")
                assert "17" in t2 and "RV1909" in t2, t2
                assert "á su Hijo" in pg.inner_text("#activeSlideBody")
                print(f"[PASS] arrows: → shows the next verse ({t2!r})")
                pg.click("#btnProyOpen")
                pg.click("#ptOrder")
                assert "Juan 3:16-17" in pg.inner_text("#proyOrder") and "RV1909" in pg.inner_text("#proyOrder"), pg.inner_text("#proyOrder")
                pg.click("#btnProyClose")
                print("[PASS] order of service: the passage (with its RV1909 verse) is saved for this room")
                pg.mouse.click(5, 5)
                pg.keyboard.press("Escape")
                pg.wait_for_timeout(500)
                assert pg.locator("#activeSlideText").is_hidden() and pg.locator("#proyCtl").is_hidden()
                print("[PASS] Esc stops the projection")
                assert not errs, errs
                b.close()
        finally:
            proc.terminate()
    print("PROYECTOR_BROWSER_OK")


if __name__ == "__main__":
    main()
