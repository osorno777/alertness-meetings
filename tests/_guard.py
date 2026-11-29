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
