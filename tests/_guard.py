# -*- coding: utf-8 -*-
"""Imported FIRST by every test: the suite must never run against live data.
29 Nov 2026: v2.3's smoke test rewrote <folder>/.admin_secret with a test password published in this public repo.
The live server runs from tools\\meetings_live with its data (the real .admin_secret, meetings_db.json) in
tools\\meetings via MEETINGS_DATA_DIR. So the tests refuse to start when:
  - this checkout is the live deployment (folder named meetings_live, or a .live_deployment marker file), or
  - this checkout holds a real .admin_secret / meetings_db.json (it is a data folder), or
  - MEETINGS_DATA_DIR is set (it points at real data).
Run the tests from a clean clone or worktree (CI does)."""
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
_reasons = []
if ROOT.name.lower() == "meetings_live" or (ROOT / ".live_deployment").exists():
    _reasons.append(f"{ROOT} is the LIVE deployment")
for f in (".admin_secret", "meetings_db.json"):
    if (ROOT / f).exists():
        _reasons.append(f"{ROOT / f} exists (this folder holds real data)")
if os.environ.get("MEETINGS_DATA_DIR", "").strip():
    _reasons.append("MEETINGS_DATA_DIR is set (it points at real data)")
if os.environ.get("MEETINGS_ENV_FILE", "").strip():
    _reasons.append("MEETINGS_ENV_FILE is set (it points at a real configuration)")
if _reasons:
    sys.stderr.write("REFUSING TO RUN TESTS:\n  - " + "\n  - ".join(_reasons) +
                     "\nRun them from a clean clone or git worktree (see tests/_guard.py).\n")
    raise SystemExit(3)

# The server also reads the workspace .env (C:\Alertness AI\.env), where the REAL Cloudflare TURN key lives once John
# adds it: tests must never mint or revoke real credentials. Every TURN call goes to a closed local port instead
# (tests that exercise TURN point server.TURN_API_BASE at their own fake Cloudflare).
os.environ["MEETINGS_TURN_API_BASE"] = "http://127.0.0.1:9"
# Same for live subtitles (v2.4, 30 Nov): the real Workers AI token will live in the workspace .env; no test may spend it.
os.environ["MEETINGS_AI_API_BASE"] = "http://127.0.0.1:9"
# And the paid Bengali engines (v2.8a, 1 Dec): ElevenLabs Scribe and Google Translate keys are in the workspace .env.
os.environ["MEETINGS_SCRIBE_API_BASE"] = "http://127.0.0.1:9"
os.environ["MEETINGS_GOOGLE_MT_API_BASE"] = "http://127.0.0.1:9"
# ... and route A is off unless a test turns it on itself (tests/test_route_a.py): local runs behave like CI
os.environ["MEETINGS_SCRIBE_LANGS"] = "off"
os.environ["MEETINGS_GOOGLE_MT_LANGS"] = "off"
# dummy keys win over the workspace .env (read_dotenv_val reads os.environ first): no real key is even loaded
os.environ["MEETINGS_ELEVENLABS_KEY"] = "test-dummy-elevenlabs"
os.environ["MEETINGS_GOOGLE_TRANSLATE_KEY"] = "test-dummy-google"
