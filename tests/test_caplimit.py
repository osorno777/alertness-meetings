# -*- coding: utf-8 -*-
"""v2.6g: Cloudflare Workers FREE plan answers 429 code 4006 ('used up your daily free allocation') -> subtitles pause
until 00:00 UTC without calling Cloudflare again, and the room is told (captions_state.limit). John 30 Nov 2026."""
import os as _os, sys as _sys
_sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__)))
import _guard  # noqa: E402,F401
import asyncio
import os
import sys
import tempfile
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
os.environ["MEETINGS_ADMIN_PASSWORD"] = "ci-caplimit-secret-2026"
import server as S  # noqa: E402


async def main() -> None:
    n = 0
    S.DB_FILE = Path(tempfile.mkdtemp(prefix="caplimit_")) / "meetings_db.json"
    S._CF_OUT["until"] = 0.0
    S._cf_limit_hit(429, '{"errors":[{"message":"rate limited, try later","code":3040}]}')
    S._cf_limit_hit(500, "daily free allocation")
    assert S._CF_OUT["until"] == 0.0
    print("[PASS] other errors (a short rate limit, a 500) do not pause subtitles for the day"); n += 1
    S._cf_limit_hit(429, '{"errors":[{"message":"AiError: you have used up your daily free allocation of 10,000 neurons","code":4006}]}')
    nxt = (int(time.time()) // 86400 + 1) * 86400
    assert S._CF_OUT["until"] == nxt, (S._CF_OUT, nxt)
    assert await S.caption_phrase(None, None, b"x" * 2000) == "daily_cap"  # returns before any audio work or call
    print("[PASS] code 4006 pauses subtitles until 00:00 UTC; no further Cloudflare calls"); n += 1
    print(f"ALL {n} CAPTION-LIMIT CHECKS PASSED")


if __name__ == "__main__":
    asyncio.run(main())
