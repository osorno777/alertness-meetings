# -*- coding: utf-8 -*-
"""v2.6d VideoPsalm songbook import (Valentin, 30 Nov 2026): unlocked .vpc/.json -> song items; a songbook VideoPsalm
locked with a password is named and never opened; hostile input stays fast. The songbook below is made up."""
import os as _os, sys as _sys
_sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__)))
import _guard  # noqa: E402,F401
import io
import sys
import time
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import proyector as PJ  # noqa: E402

BOOK = ('{Songs:[{ID:1,Reference:"12",Guid:"abc",Author:"Autor de prueba",Verses:[{ID:1,\nText:"Primera estrofa,\r\nsegunda linea"},'
        '{ID:2,Tag:"Coro",\nText:"Dijo: \\"Venid\\" y vinieron"}],Style:{Body:{Bold:1}},\nText:"Himno de prueba"},'
        '{ID:2,Guid:"def",Verses:[],Text:"Sin estrofas"}],Guid:"x",VersionDate:"20251213113748",\nText:"Cancionero"}')


def vpc(text: str, locked: bool = False) -> bytes:
    b = io.BytesIO()
    with zipfile.ZipFile(b, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("Cancionero.json", text.encode("utf-8"))
    raw = bytearray(b.getvalue())
    if locked:  # set the 'encrypted' bit in the local and central headers, as VideoPsalm's locked books have
        raw[6] |= 1
        c = raw.find(b"PK\x01\x02")
        raw[c + 8] |= 1
    return bytes(raw)


def main() -> None:
    n = 0
    for raw in (BOOK.encode("utf-8"), vpc(BOOK)):
        items = PJ.items_from_videopsalm(raw)
        assert len(items) == 1, items
        it = items[0]
        assert it["title"] == "Himno de prueba" and it["number"] == "12" and it["author"] == "Autor de prueba", it
        assert it["sections"] == [{"label": "1", "text": "Primera estrofa,\nsegunda linea"},
                                  {"label": "Coro", "text": 'Dijo: "Venid" y vinieron'}], it["sections"]
        assert it["tags"] == ["Cancionero", "VideoPsalm"]
    print("[PASS] .json and .vpc: bare keys, escaped quotes, line breaks, number, author, chorus tag; empty song skipped"); n += 1
    try:
        PJ.items_from_videopsalm(vpc(BOOK, locked=True))
        raise AssertionError("a locked songbook must be refused")
    except ValueError as e:
        assert str(e) == "videopsalm_locked", e
    print("[PASS] a songbook locked by VideoPsalm is refused, never opened"); n += 1
    for bad in (b'{Songs:[{Text:"' + b"a" * 1_500_000, b"{" * 200_000, b"\"" * 1_000_000, b"Songs:" * 300_000,
                b'"' + b'\\"' * 700_000, b"a" * 2_000_000, vpc("a" * 2_900_000), b"a:" * 1_000_000):
        t0 = time.time()
        try:
            PJ.items_from_videopsalm(bad)
        except Exception:
            pass
        assert time.time() - t0 < 3, (bad[:20], time.time() - t0)
    print("[PASS] hostile input (unterminated string, deep nesting, quote and escaped-quote floods, letter runs) ends fast"); n += 1
    b = io.BytesIO()
    with zipfile.ZipFile(b, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("__MACOSX/._Cancionero.json", b"\x00\x05\x16\x07junk")
        z.writestr("Cancionero.json", BOOK.encode("utf-8"))
    assert [i["title"] for i in PJ.items_from_videopsalm(b.getvalue())] == ["Himno de prueba"]
    b = io.BytesIO()
    with zipfile.ZipFile(b, "w", zipfile.ZIP_LZMA) as z:
        z.writestr("Cancionero.json", BOOK.encode("utf-8"))
    try:
        PJ.items_from_videopsalm(b.getvalue())
        raise AssertionError("LZMA entries must be refused")
    except ValueError as e:
        assert str(e) == "videopsalm_compression", e
    print("[PASS] macOS junk entries skipped; only stored/deflated entries are read"); n += 1
    real = Path(_os.environ.get("VP_SAMPLE_DIR", ""))
    if _os.environ.get("VP_SAMPLE_DIR") and real.is_dir():  # local only: Valentin's own files are not in the repo
        for f in sorted(real.glob("*.vpc")):
            try:
                its = PJ.items_from_videopsalm(f.read_bytes())
                print(f"   local {f.name}: {len(its)} items, first '{its[0]['title'][:40] if its else '-'}'")
            except ValueError as e:
                print(f"   local {f.name}: {e}")
    print(f"ALL {n} VIDEOPSALM CHECKS PASSED")


if __name__ == "__main__":
    main()
