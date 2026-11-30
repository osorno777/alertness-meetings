# -*- coding: utf-8 -*-
"""v2.4h (Bob, 30 Nov): a guest with an empty room box who opened ANOTHER site (meet.alertnessbooks.com) while John's
reunion-aai was the only meeting got 'waiting for the host'. Now one open meeting anywhere is found; a private room
(passcode / locked) never is; with two or more candidates the site's own main room stays the answer."""
import os as _os, sys as _sys
_sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__)))
import _guard  # noqa: E402,F401
import os
import sys
from pathlib import Path
from types import SimpleNamespace as NS

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
os.environ.setdefault("MEETINGS_ADMIN_PASSWORD", "ci-empty-box-password-2026")
import server  # noqa: E402


def room(code, brand, waiting=False, passcode="", locked=False, host=True):
    return NS(code=code, brand=brand, host_id="h" if host else None, peers={"h": 1} if host else {},
              passcode=passcode, locked=locked, waiting_room=waiting)


def main() -> None:
    R = server.ROOMS
    R.clear()
    R["reunion-aai"] = room("reunion-aai", "alertness")
    assert server.room_for_empty_box("ab") == "reunion-aai"
    assert server.room_for_empty_box("alertness") == "reunion-aai"
    print("[PASS] John's reunion-aai is the only meeting: a guest on the AB site finds it")
    R.clear(); R["abc-defg-hjk"] = room("abc-defg-hjk", "alertness", waiting=True)
    assert server.room_for_empty_box("bh") == "abc-defg-hjk"
    print("[PASS] the only open meeting (with a waiting room) is found from another site")
    R.clear(); R["priv"] = room("priv", "alertness", waiting=True, passcode="1234")
    assert server.room_for_empty_box("ab") == "reunion-ab"
    R.clear(); R["lck"] = room("lck", "alertness", waiting=True, locked=True)
    assert server.room_for_empty_box("ab") == "reunion-ab"
    R.clear(); R["nowr"] = room("nowr", "alertness", waiting=False)
    assert server.room_for_empty_box("ab") == "reunion-ab"
    print("[PASS] a passcode, locked, or admit-directly side room is never revealed this way")
    R.clear(); R["reunion-aai"] = room("reunion-aai", "alertness"); R["reunion-bh"] = room("reunion-bh", "bh")
    assert server.room_for_empty_box("ab") == "reunion-ab"
    assert server.room_for_empty_box("bh") == "reunion-bh"
    print("[PASS] two meetings running: each site keeps its own main room (no guessing)")
    R.clear(); R["reunion-ab"] = room("reunion-ab", "ab", host=False)
    assert server.room_for_empty_box("ab") == "reunion-ab"
    R.clear()
    print("ALL 4 EMPTY-BOX CHECKS PASSED")


if __name__ == "__main__":
    main()
