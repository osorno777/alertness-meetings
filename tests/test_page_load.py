# -*- coding: utf-8 -*-
"""Headless browser load of the meetings page: 0 page errors, 0 console errors, every element app.js looks up by id
exists, and the lobby buttons respond. Catches the class of failure the server tests cannot see (29 Nov 2026: app.js
referenced DOM ids that index.html did not have, so bindEvents() threw on load).
Three sites: each public address must show its own brand, and a guest must not see the AAI | AB | BH switch.

usage:  python tests/test_page_load.py                 # starts a throwaway server; also checks the 3 site names
        python tests/test_page_load.py --url https://meet.alertnessai.com   # checks one running deployment
Needs: pip install playwright && python -m playwright install chromium"""
import os as _os, sys as _sys
_sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__)))
import _guard  # noqa: E402,F401  (refuses to run against live data)
import os
import re
import socket
import subprocess
import sys
import tempfile
import time
import urllib.request
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent
APP_IDS = sorted(set(re.findall(r'\$\("([A-Za-z0-9_-]+)"\)', (ROOT / "static" / "app.js").read_text(encoding="utf-8"))))
TITLES = {"bh": "Reuniones Bautistas Históricos", "alertness": "Alertness Meetings", "ab": "Alertness Books Meetings"}
SITES = {"meet.alertnessai.com": "alertness", "meet.alertnessbooks.com": "ab", "meet.bautistashistoricos.com": "bh"}


def free_port() -> int:
    s = socket.socket(); s.bind(("127.0.0.1", 0)); p = s.getsockname()[1]; s.close(); return p


def start_server(tmp: str) -> tuple[subprocess.Popen, str, int]:
    port = free_port()
    env = dict(os.environ, MEETINGS_DATA_DIR=tmp, MEETINGS_HTTP_PORT=str(port), MEETINGS_HOST="127.0.0.1",
               MEETINGS_ADMIN_PASSWORD="ci-page-load-secret-password-2026", MEETINGS_TRUST_PROXY="0")
    env.pop("ANTHROPIC_API_KEY", None)
    proc = subprocess.Popen([sys.executable, "-X", "utf8", "server.py"], cwd=str(ROOT), env=env,
                            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    base = f"http://127.0.0.1:{port}"
    for _ in range(60):
        try:
            urllib.request.urlopen(base + "/api/health", timeout=1).read(); return proc, base, port
        except Exception:
            time.sleep(0.5)
    proc.kill(); raise SystemExit("server did not start")


def load(b, url: str, want_brand: str | None) -> bool:
    ctx = b.new_context(permissions=["camera", "microphone"])
    pg = ctx.new_page(); errs: list[str] = []
    pg.on("pageerror", lambda e: errs.append("pageerror: " + str(e)[:300]))
    # Cloudflare injects its Web Analytics beacon into proxied pages; our CSP blocks it on purpose (no third-party
    # tracking, see PRIVACY.md), so that one violation is expected and not an app error.
    pg.on("console", lambda m: errs.append(f"console.error: {m.text[:300]}")
          if m.type == "error" and "static.cloudflareinsights.com" not in m.text else None)
    pg.goto(url, wait_until="load", timeout=60000)
    pg.wait_for_timeout(3000)
    missing = pg.evaluate("ids => ids.filter(i => !document.getElementById(i))", APP_IDS)
    # A DOM click proves bindEvents() attached its handlers (a throw on load leaves them unbound).
    toggled = pg.evaluate("""() => { const d = document.getElementById('btnModeDirect');
        if (!d) return false; d.click(); const on = d.classList.contains('active');
        document.getElementById('btnModeWaiting')?.click(); return on; }""")
    brand = pg.evaluate("() => document.documentElement.dataset.brand")
    # A-B1552: a guest pressing "Iniciar" must never reach the host login (it joins instead)
    pg.evaluate("() => document.getElementById('btnCreateStart')?.click()")
    pg.wait_for_timeout(1500)
    host_login_shown = pg.evaluate("() => { const m = document.getElementById('modalHostLogin'); return !!m && !m.classList.contains('hidden'); }")
    # Virtual background: the soft confidence mask is hardened (no see-through "ghost"): low -> 0, high -> 255, monotonic
    vb = pg.evaluate("""() => { const E = window.VirtualBgEngine;
        const f = E && E._hardenedMaskForTest; if (!f) return "missing";
        const c = document.createElement('canvas'); c.width = 256; c.height = 1; const x = c.getContext('2d');
        const im = x.createImageData(256, 1);
        for (let i = 0; i < 256; i++) { im.data[i*4] = 255; im.data[i*4+1] = 255; im.data[i*4+2] = 255; im.data[i*4+3] = i; }
        x.putImageData(im, 0, 0);
        const out = f(c).getContext('2d').getImageData(0, 0, 256, 1).data;
        const a = (v) => out[Math.round(v * 255) * 4 + 3];
        let mono = true; for (let i = 1; i < 256; i++) if (out[i*4+3] < out[(i-1)*4+3]) mono = false;
        return (a(0.2) === 0 && a(0.75) === 255 && a(0.95) === 255 && mono) ? "ok" : `bad ${a(0.2)} ${a(0.45)} ${a(0.75)} mono=${mono}`; }""")
    switch_hidden = pg.evaluate("() => { const s = document.querySelector('.brand-switch'); return !s || s.classList.contains('hidden') || s.offsetParent === null; }")
    title = pg.title()
    brand_ok = want_brand is None or (brand == want_brand and title == TITLES[want_brand])
    ok = not errs and not missing and toggled and brand_ok and switch_hidden and vb == "ok" and not host_login_shown
    print(f"[{'PASS' if ok else 'FAIL'}] {url}: brand={brand} title={title!r}, {len(APP_IDS)} ids, missing={missing[:10]}, "
          f"errors={len(errs)}, buttons respond={toggled}, guest sees brand switch={not switch_hidden}, vbg mask={vb}, guest got host login={host_login_shown}")
    for e in errs[:10]:
        print("      ", e)
    ctx.close()
    return ok


def main() -> None:
    fails = 0
    args = ["--use-fake-ui-for-media-stream", "--use-fake-device-for-media-stream"]
    if "--url" in sys.argv:
        url = sys.argv[sys.argv.index("--url") + 1].rstrip("/")
        host = re.sub(r"^https?://", "", url).split("/")[0].split(":")[0].lower()
        with sync_playwright() as p:
            b = p.chromium.launch(args=args)
            try:
                fails += not load(b, url + "/", SITES.get(host))
                for qb in ("bh", "alertness", "ab"):
                    fails += not load(b, f"{url}/?brand={qb}", qb)
            finally:
                b.close()
    else:
        with tempfile.TemporaryDirectory(prefix="meetings_page_") as tmp:
            proc, base, port = start_server(tmp)
            try:
                # map the three public names to the local server so the Host header is the real site name
                rules = ",".join(f"MAP {h} 127.0.0.1" for h in SITES)
                with sync_playwright() as p:
                    b = p.chromium.launch(args=args + [f"--host-resolver-rules={rules}"])
                    try:
                        for qb in ("bh", "alertness", "ab"):
                            fails += not load(b, f"{base}/?brand={qb}", qb)
                        for h, want in SITES.items():
                            fails += not load(b, f"http://{h}:{port}/", want)
                    finally:
                        b.close()
            finally:
                proc.terminate()
                try:
                    proc.wait(10)
                except subprocess.TimeoutExpired:
                    proc.kill()
    print("PAGE_LOAD_OK" if not fails else f"PAGE_LOAD_FAILED ({fails})")
    sys.exit(1 if fails else 0)


if __name__ == "__main__":
    main()
