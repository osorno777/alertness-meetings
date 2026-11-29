# -*- coding: utf-8 -*-
"""Headless browser load of the meetings page: 0 page errors, 0 console errors, every element app.js looks up by id
exists, and the lobby buttons respond. Catches the class of failure the server tests cannot see (29 Nov 2026: app.js
referenced DOM ids that index.html did not have, so bindEvents() threw on load).

usage:  python tests/test_page_load.py                 # starts a throwaway server on a free local port
        python tests/test_page_load.py --url https://meet.alertnessai.com   # checks a running deployment
Needs: pip install playwright && python -m playwright install chromium"""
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


def free_port() -> int:
    s = socket.socket(); s.bind(("127.0.0.1", 0)); p = s.getsockname()[1]; s.close(); return p


def start_server(tmp: str) -> tuple[subprocess.Popen, str]:
    port = free_port()
    env = dict(os.environ, MEETINGS_DATA_DIR=tmp, MEETINGS_HTTP_PORT=str(port), MEETINGS_HOST="127.0.0.1",
               MEETINGS_ADMIN_PASSWORD="ci-page-load-secret-password-2026", MEETINGS_TRUST_PROXY="0")
    env.pop("ANTHROPIC_API_KEY", None)
    proc = subprocess.Popen([sys.executable, "-X", "utf8", "server.py"], cwd=str(ROOT), env=env,
                            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    base = f"http://127.0.0.1:{port}"
    for _ in range(60):
        try:
            urllib.request.urlopen(base + "/api/health", timeout=1).read(); return proc, base
        except Exception:
            time.sleep(0.5)
    proc.kill(); raise SystemExit("server did not start")


def check(base: str) -> int:
    fails = 0
    with sync_playwright() as p:
        b = p.chromium.launch(args=["--use-fake-ui-for-media-stream", "--use-fake-device-for-media-stream"])
        try:
            for brand in ("bh", "alertness"):
                ctx = b.new_context(permissions=["camera", "microphone"])
                pg = ctx.new_page(); errs: list[str] = []
                pg.on("pageerror", lambda e: errs.append("pageerror: " + str(e)[:300]))
                pg.on("console", lambda m: errs.append(f"console.error: {m.text[:300]}") if m.type == "error" else None)
                pg.goto(f"{base}/?brand={brand}", wait_until="load", timeout=60000)
                pg.wait_for_timeout(3000)
                missing = pg.evaluate("ids => ids.filter(i => !document.getElementById(i))", APP_IDS)
                # A DOM click proves bindEvents() attached its handlers (a throw on load leaves them unbound).
                toggled = pg.evaluate("""() => { const d = document.getElementById('btnModeDirect');
                    if (!d) return false; d.click(); const on = d.classList.contains('active');
                    document.getElementById('btnModeWaiting')?.click(); return on; }""")
                ok = not errs and not missing and toggled
                fails += not ok
                print(f"[{'PASS' if ok else 'FAIL'}] page ?brand={brand}: title={pg.title()!r}, "
                      f"{len(APP_IDS)} app.js ids, missing={missing[:10]}, errors={len(errs)}, buttons respond={toggled}")
                for e in errs[:10]:
                    print("      ", e)
                ctx.close()
        finally:
            b.close()
    return fails


def main() -> None:
    if "--url" in sys.argv:
        fails = check(sys.argv[sys.argv.index("--url") + 1].rstrip("/"))
    else:
        with tempfile.TemporaryDirectory(prefix="meetings_page_") as tmp:
            proc, base = start_server(tmp)
            try:
                fails = check(base)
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
