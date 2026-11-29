# -*- coding: utf-8 -*-
"""Manual check (needs internet: jsDelivr + Google model storage): the virtual background engine loads the MediaPipe
Tasks segmenter UNDER the real CSP and produces masks from a (fake) camera, with 0 console errors.
usage: python tests/vbg_live_check.py            (starts a throwaway local server)
       python tests/vbg_live_check.py --url https://meet.alertnessai.com"""
import os as _os, sys as _sys
_sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__)))
import _guard  # noqa: E402,F401
import sys, time
from test_page_load import start_server, free_port  # noqa: F401
import tempfile, subprocess
from playwright.sync_api import sync_playwright


def run(base: str) -> bool:
    with sync_playwright() as p:
        b = p.chromium.launch(args=["--use-fake-ui-for-media-stream", "--use-fake-device-for-media-stream", "--enable-unsafe-swiftshader"])
        ctx = b.new_context(permissions=["camera", "microphone"])
        pg = ctx.new_page(); errs = []
        pg.on("pageerror", lambda e: errs.append("pageerror: " + str(e)[:300]))
        pg.on("console", lambda m: errs.append(f"console.error: {m.text[:300]}")
              if m.type == "error" and "static.cloudflareinsights.com" not in m.text
              and not m.text.startswith("INFO:") else None)  # MediaPipe logs "INFO: Created ... delegate" as an error
        pg.goto(base + "/?brand=bh", wait_until="load", timeout=60000)
        time.sleep(6)  # let the page finish its own camera start-up first (it resets the engine once)
        pg.evaluate("""async () => { const s = await navigator.mediaDevices.getUserMedia({video: {width: 1280, height: 720}});
                       window.__vbgTrack = await window.VirtualBgEngine.apply(s, 'sanctuary'); }""")
        st = None
        for _ in range(60):
            time.sleep(1)
            st = pg.evaluate("() => window.VirtualBgEngine.status()")
            if st["engine"] in ("tasks", "legacy") and st["haveMask"] and (st.get("maskAgeMs") or 9e9) < 3000:
                break
        frames = pg.evaluate("""() => new Promise(r => { const t = window.__vbgTrack; const v = document.createElement('video');
            v.srcObject = new MediaStream([t]); v.muted = true; v.play(); let n = 0; const t0 = performance.now();
            const cb = () => { n++; if (performance.now() - t0 < 3000) v.requestVideoFrameCallback(cb); else r(n / 3); };
            v.requestVideoFrameCallback(cb); setTimeout(() => r(n / 3), 6000); })""")
        b.close()
    ok = st and st["engine"] == "tasks" and st["haveMask"] and st.get("ticking") and (st.get("maskAgeMs") or 9e9) < 3000         and frames >= 10 and not errs
    print(f"[{'PASS' if ok else 'FAIL'}] {base}: engine={st and st['engine']} mask={st and st['haveMask']} model_ms={st and st.get('segCostMs')} every={st and st.get('segIntervalMs')}ms "
          f"age={st and st['maskAgeMs']}ms output_fps={frames:.1f} errors={len(errs)}")
    for e in errs[:8]:
        print("   ", e)
    return bool(ok)


if __name__ == "__main__":
    if "--url" in sys.argv:
        good = run(sys.argv[sys.argv.index("--url") + 1].rstrip("/"))
    else:
        with tempfile.TemporaryDirectory(prefix="vbg_check_") as tmp:
            proc, base, port = start_server(tmp)
            try:
                good = run(base)
            finally:
                proc.terminate()
    sys.exit(0 if good else 1)
