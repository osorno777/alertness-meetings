"""Proyector (v2.5): Bible lookup, per-site library and order of service for the meetings app.

Our own module (John 30 Nov 2026). VideoPsalm is closed-source freeware: nothing of it is copied; its songbooks
are only IMPORTED (format confirmed from a real file). Projection itself goes through the existing
'present_slide' text message (about 1 KB per slide; each browser draws it), per Valentín's efficiency rule.

Bible text is fetched one chapter at a time on demand and cached on disk; no Bible is bundled in the repo.
  RVR1960, NKJV  -> bolls.life      (tags stripped, spaces collapsed)
  RV1909         -> getbible.net    ('valera', CrossWire)
BH (Spanish) defaults to RVR1960 with a per-verse RV1909 switch; the English sites default to NKJV (John, 30 Nov).
"""
from __future__ import annotations

import asyncio
import json
import re
import secrets
import time
import unicodedata
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Any

VERSIONS = {
    "RVR1960": {"src": "bolls", "code": "RV1960", "lang": "es", "label": "RVR1960"},
    "RV1909": {"src": "getbible", "code": "valera", "lang": "es", "label": "RV1909"},
    "NKJV": {"src": "bolls", "code": "NKJV", "lang": "en", "label": "NKJV"},
}
DEFAULT_VERSION = {"bh": "RVR1960", "alertness": "NKJV", "ab": "NKJV"}
BOLLS_BASE = "https://bolls.life"
GETBIBLE_BASE = "https://api.getbible.net/v2"
MAX_VERSES = 60  # one lookup projects at most this many verses

# (number, Spanish name (RVR1960), English name, extra aliases)
BOOKS: list[tuple[int, str, str, tuple[str, ...]]] = [
    (1, "Génesis", "Genesis", ("gn", "gen")), (2, "Éxodo", "Exodus", ("ex", "exo")),
    (3, "Levítico", "Leviticus", ("lv", "lev")), (4, "Números", "Numbers", ("nm", "num")),
    (5, "Deuteronomio", "Deuteronomy", ("dt", "deut")), (6, "Josué", "Joshua", ("jos", "josh")),
    (7, "Jueces", "Judges", ("jue", "jdg", "judg")), (8, "Rut", "Ruth", ("rt",)),
    (9, "1 Samuel", "1 Samuel", ("1s", "1sa", "1sam")), (10, "2 Samuel", "2 Samuel", ("2s", "2sa", "2sam")),
    (11, "1 Reyes", "1 Kings", ("1r", "1re", "1rey", "1k", "1ki", "1kgs")),
    (12, "2 Reyes", "2 Kings", ("2r", "2re", "2rey", "2k", "2ki", "2kgs")),
    (13, "1 Crónicas", "1 Chronicles", ("1cr", "1cro", "1ch", "1chr")),
    (14, "2 Crónicas", "2 Chronicles", ("2cr", "2cro", "2ch", "2chr")),
    (15, "Esdras", "Ezra", ("esd", "ezr")), (16, "Nehemías", "Nehemiah", ("neh",)),
    (17, "Ester", "Esther", ("est", "esth")), (18, "Job", "Job", ("job", "jb")),
    (19, "Salmos", "Psalms", ("sal", "sl", "ps", "psa", "psalm", "salmo")),
    (20, "Proverbios", "Proverbs", ("pr", "pro", "prov", "prv")),
    (21, "Eclesiastés", "Ecclesiastes", ("ec", "ecl", "ecc", "eccl")),
    (22, "Cantares", "Song of Solomon", ("cnt", "cant", "song", "sos", "cantar")),
    (23, "Isaías", "Isaiah", ("is", "isa")), (24, "Jeremías", "Jeremiah", ("jer", "jr")),
    (25, "Lamentaciones", "Lamentations", ("lm", "lam")), (26, "Ezequiel", "Ezekiel", ("ez", "eze", "ezk")),
    (27, "Daniel", "Daniel", ("dn", "dan")), (28, "Oseas", "Hosea", ("os", "hos")),
    (29, "Joel", "Joel", ("jl", "joel")), (30, "Amós", "Amos", ("am", "amos")),
    (31, "Abdías", "Obadiah", ("abd", "ob", "obad")), (32, "Jonás", "Jonah", ("jon", "jnh")),
    (33, "Miqueas", "Micah", ("mi", "miq", "mic")), (34, "Nahum", "Nahum", ("nah", "nahum")),
    (35, "Habacuc", "Habakkuk", ("hab",)), (36, "Sofonías", "Zephaniah", ("sof", "zep", "zeph")),
    (37, "Hageo", "Haggai", ("hag",)), (38, "Zacarías", "Zechariah", ("zac", "zec", "zech")),
    (39, "Malaquías", "Malachi", ("mal",)), (40, "Mateo", "Matthew", ("mt", "mat", "matt")),
    (41, "Marcos", "Mark", ("mr", "mc", "mk", "mar", "mrk")), (42, "Lucas", "Luke", ("lc", "lk", "luc", "luk")),
    (43, "Juan", "John", ("jn", "jua", "jhn", "john")), (44, "Hechos", "Acts", ("hch", "hech", "act", "hechos")),
    (45, "Romanos", "Romans", ("ro", "rom", "rm")),
    (46, "1 Corintios", "1 Corinthians", ("1co", "1cor")), (47, "2 Corintios", "2 Corinthians", ("2co", "2cor")),
    (48, "Gálatas", "Galatians", ("ga", "gal")), (49, "Efesios", "Ephesians", ("ef", "efe", "eph")),
    (50, "Filipenses", "Philippians", ("fil", "flp", "php", "phil")),
    (51, "Colosenses", "Colossians", ("col",)),
    (52, "1 Tesalonicenses", "1 Thessalonians", ("1ts", "1tes", "1th", "1thess")),
    (53, "2 Tesalonicenses", "2 Thessalonians", ("2ts", "2tes", "2th", "2thess")),
    (54, "1 Timoteo", "1 Timothy", ("1ti", "1tim")), (55, "2 Timoteo", "2 Timothy", ("2ti", "2tim")),
    (56, "Tito", "Titus", ("tit",)), (57, "Filemón", "Philemon", ("flm", "phm", "philem")),
    (58, "Hebreos", "Hebrews", ("he", "heb")), (59, "Santiago", "James", ("stg", "sant", "jas", "jm")),
    (60, "1 Pedro", "1 Peter", ("1p", "1pe", "1ped", "1pet")), (61, "2 Pedro", "2 Peter", ("2p", "2pe", "2ped", "2pet")),
    (62, "1 Juan", "1 John", ("1jn", "1jua", "1jhn")), (63, "2 Juan", "2 John", ("2jn", "2jua", "2jhn")),
    (64, "3 Juan", "3 John", ("3jn", "3jua", "3jhn")), (65, "Judas", "Jude", ("jud", "jds")),
    (66, "Apocalipsis", "Revelation", ("ap", "apoc", "rev", "rv", "revelation")),
]
CHAPTERS = [50, 40, 27, 36, 34, 24, 21, 4, 31, 24, 22, 25, 29, 36, 10, 13, 10, 42, 150, 31, 12, 8, 66, 52, 5, 48, 12,
            14, 3, 9, 1, 4, 7, 3, 3, 3, 2, 14, 4, 28, 16, 24, 21, 28, 16, 16, 13, 6, 6, 4, 4, 5, 3, 6, 4, 3, 1, 13, 5,
            5, 3, 5, 1, 1, 1, 22]


def _norm(s: str) -> str:
    s = unicodedata.normalize("NFKD", s or "")
    s = "".join(c for c in s if not unicodedata.combining(c)).lower()
    s = re.sub(r"\b(primera|primer|1ra|1a|i)\s+", "1", s) if re.match(r"^(primera|primer|1ra|1a|i)\s", s) else s
    s = re.sub(r"^(segunda|segundo|2da|2a|ii)\s+", "2", s)
    s = re.sub(r"^(tercera|tercer|3ra|3a|iii)\s+", "3", s)
    return re.sub(r"[\s.]+", "", s)


_ALIAS: dict[str, int] = {}
_FULL: list[tuple[str, int]] = []
for _n, _es, _en, _al in BOOKS:
    for _a in _al:
        _ALIAS[_norm(_a)] = _n
    for _name in (_es, _en):
        _ALIAS.setdefault(_norm(_name), _n)
        _FULL.append((_norm(_name), _n))


def find_book(raw: str) -> int | None:
    """Book number from a Spanish/English name or abbreviation; None if unknown or ambiguous."""
    k = _norm(raw)
    if not k:
        return None
    if k in _ALIAS:
        return _ALIAS[k]
    hits = {n for name, n in _FULL if name.startswith(k)}
    return hits.pop() if len(hits) == 1 else None


def book_name(num: int, lang: str) -> str:
    b = BOOKS[num - 1]
    return b[1] if lang == "es" else b[2]


_REF_RE = re.compile(r"^\s*((?:[123]|i{1,3}|primera|primer|segunda|segundo|tercera|tercer)?\s*\.?\s*[^\d\s:.,;-][^\d:]*?)\s*"
                     r"(\d{1,3})(?:\s*[:.]\s*(\d{1,3})(?:\s*[-–]\s*(\d{1,3}))?)?\s*$", re.I)


def parse_ref(text: str) -> dict[str, Any] | None:
    """'Juan 3:16-18', 'Jn 3.16', '1 Co 1:18-25', 'Salmo 23', 'John 3:16' -> {book, chapter, start, end} (end None = to
    the chapter's end; start None = whole chapter). None when it cannot be read."""
    m = _REF_RE.match(text or "")
    if not m:
        return None
    book = find_book(m.group(1))
    if not book:
        return None
    ch = int(m.group(2))
    if not 1 <= ch <= CHAPTERS[book - 1]:
        return None
    start = int(m.group(3)) if m.group(3) else None
    end = int(m.group(4)) if m.group(4) else start
    if start is not None and (start < 1 or (end or start) < start):
        return None
    return {"book": book, "chapter": ch, "start": start, "end": end}


def format_ref(ref: dict[str, Any], lang: str) -> str:
    s = f"{book_name(ref['book'], lang)} {ref['chapter']}"
    if ref.get("start"):
        s += f":{ref['start']}"
        if ref.get("end") and ref["end"] != ref["start"]:
            s += f"-{ref['end']}"
    return s


def _clean_verse(t: str) -> str:
    t = re.sub(r"<S>.*?</S>", "", t or "", flags=re.S)          # Strong's numbers
    t = re.sub(r"<sup>.*?</sup>", "", t, flags=re.S)            # footnote markers
    t = re.sub(r"<br\s*/?>", " ", t, flags=re.I)
    t = re.sub(r"<[^>]{0,40}>", "", t)                          # any other tag (i, b, J, pb ...)
    t = re.sub(r"\s+", " ", t).strip()
    return re.sub(r"\s+([,;:.!?»)])", r"\1", t)


class Bible:
    """Chapter fetcher with a disk cache under DATA_DIR/bible_cache/<VERSION>/<book>_<chapter>.json."""

    def __init__(self, cache_dir: Path, user_agent: str = "alertness-meetings/2.5", bolls_base: str = BOLLS_BASE,
                 getbible_base: str = GETBIBLE_BASE) -> None:
        self.cache_dir = cache_dir
        self.ua = user_agent
        self.bolls = bolls_base.rstrip("/")
        self.getbible = getbible_base.rstrip("/")
        self.sem = asyncio.Semaphore(2)
        self.mem: dict[tuple[str, int, int], dict[int, str]] = {}

    def _path(self, ver: str, book: int, ch: int) -> Path:
        return self.cache_dir / ver / f"{book:02d}_{ch:03d}.json"

    async def chapter(self, ver: str, book: int, ch: int) -> dict[int, str]:
        if ver not in VERSIONS or not (1 <= book <= 66) or not (1 <= ch <= CHAPTERS[book - 1]):
            raise ValueError("bad_reference")
        key = (ver, book, ch)
        if key in self.mem:
            return self.mem[key]
        p = self._path(ver, book, ch)
        if p.exists():
            try:
                data = {int(k): v for k, v in json.loads(p.read_text(encoding="utf-8")).items()}
                if data:
                    self.mem[key] = data
                    return data
            except Exception:
                pass
        async with self.sem:
            data = await self._fetch(ver, book, ch)
        if not data:
            raise RuntimeError("bible_unavailable")
        p.parent.mkdir(parents=True, exist_ok=True)
        tmp = p.with_suffix(f".{secrets.token_hex(4)}.tmp")
        tmp.write_text(json.dumps({str(k): v for k, v in sorted(data.items())}, ensure_ascii=False), encoding="utf-8")
        tmp.replace(p)
        if len(self.mem) > 400:
            self.mem.clear()
        self.mem[key] = data
        return data

    async def _fetch(self, ver: str, book: int, ch: int) -> dict[int, str]:
        import aiohttp
        v = VERSIONS[ver]
        if v["src"] == "bolls":
            url = f"{self.bolls}/get-text/{v['code']}/{book}/{ch}/"
        else:
            url = f"{self.getbible}/{v['code']}/{book}/{ch}.json"
        async with aiohttp.ClientSession(timeout=aiohttp.ClientTimeout(total=15)) as s:
            async with s.get(url, headers={"User-Agent": self.ua, "Accept": "application/json"}) as r:
                if r.status != 200:
                    return {}
                if int(r.headers.get("Content-Length") or 0) > 2_000_000:
                    return {}
                body = b""
                async for chunk in r.content.iter_chunked(65536):  # read() of a stream may return a partial body
                    body += chunk
                    if len(body) > 2_000_000:
                        return {}
        try:
            js = json.loads(body.decode("utf-8", "replace"))
        except ValueError:
            return {}
        rows = js if isinstance(js, list) else (js.get("verses") if isinstance(js, dict) else None)
        out: dict[int, str] = {}
        for row in rows or []:
            if not isinstance(row, dict):
                continue
            try:
                n = int(row.get("verse"))
            except (TypeError, ValueError):
                continue
            t = _clean_verse(str(row.get("text") or ""))
            if 1 <= n <= 200 and t:
                out[n] = t[:1200]
        return out

    async def passage(self, ref: dict[str, Any], ver: str, alt: dict[int, str] | None = None) -> list[dict[str, Any]]:
        """Verses of a reference; alt = {verse: other version} swaps chosen verses (BH: RV1909 on some verses)."""
        base = await self.chapter(ver, ref["book"], ref["chapter"])
        nums = sorted(base)
        if ref.get("start"):
            lo, hi = ref["start"], ref.get("end") or ref["start"]
            nums = [n for n in nums if lo <= n <= hi]
        nums = nums[:MAX_VERSES]
        out = []
        for n in nums:
            v2 = (alt or {}).get(n)
            if v2 and v2 in VERSIONS and v2 != ver:
                other = await self.chapter(v2, ref["book"], ref["chapter"])
                if n in other:
                    out.append({"v": n, "text": other[n], "version": v2})
                    continue
            out.append({"v": n, "text": base[n], "version": ver})
        return out


# ---------------------------------------------------------------- library + order of service (per site / brand)
LIB_KINDS = {"song", "text", "greek"}
LIB_MAX_ITEMS = 2000
AGENDA_MAX = 80
AGENDA_KINDS = {"item", "bible", "text"}


def _s(v: Any, n: int) -> str:
    return str(v if v is not None else "").replace("\x00", "").strip()[:n]


def clean_item(raw: dict[str, Any]) -> dict[str, Any] | None:
    kind = _s(raw.get("kind"), 10)
    if kind not in LIB_KINDS:
        return None
    it: dict[str, Any] = {"id": _s(raw.get("id"), 24) or "it_" + secrets.token_hex(6), "kind": kind,
                          "title": _s(raw.get("title"), 140)}
    if not it["title"]:
        return None
    if not re.fullmatch(r"[A-Za-z0-9_-]{1,24}", it["id"]):
        it["id"] = "it_" + secrets.token_hex(6)
    if kind == "song":
        it["author"] = _s(raw.get("author"), 100)
        it["number"] = _s(raw.get("number"), 20)
        secs = []
        for sec in (raw.get("sections") if isinstance(raw.get("sections"), list) else [])[:40]:
            if isinstance(sec, dict) and _s(sec.get("text"), 1500):
                secs.append({"label": _s(sec.get("label"), 20), "text": _s(sec.get("text"), 1500)})
        if not secs:
            return None
        it["sections"] = secs
    elif kind == "text":
        it["body"] = _s(raw.get("body"), 6000)
    else:  # greek / hebrew card
        it["orig"] = _s(raw.get("orig"), 600)
        it["translit"] = _s(raw.get("translit"), 300)
        it["meaning"] = _s(raw.get("meaning"), 1500)
        it["ref"] = _s(raw.get("ref"), 60)
        it["heading"] = _s(raw.get("heading"), 140)
        it["note"] = _s(raw.get("note"), 1500)
        it["script"] = _s(raw.get("script"), 10) if raw.get("script") in ("he", "grc") else ""
        if not (it["orig"] or it["meaning"]):
            return None
    tags = raw.get("tags") or []
    it["tags"] = [_s(t, 30) for t in tags[:10] if _s(t, 30)] if isinstance(tags, list) else []
    return it


def clean_agenda(entries: Any, lib_ids: set[str]) -> list[dict[str, Any]]:
    out = []
    for e in (entries if isinstance(entries, list) else [])[:AGENDA_MAX]:
        if not isinstance(e, dict):
            continue
        k = _s(e.get("kind"), 8)
        if k == "item" and _s(e.get("id"), 24) in lib_ids:
            out.append({"kind": "item", "id": _s(e.get("id"), 24)})
        elif k == "bible":
            ref = parse_ref(_s(e.get("ref"), 60))
            ver = _s(e.get("version"), 10)
            if ref and ver in VERSIONS:
                alt = {}
                for vn, vv in (e.get("alt") or {}).items() if isinstance(e.get("alt"), dict) else []:
                    if re.fullmatch(r"[0-9]{1,3}", str(vn)) and isinstance(vv, str) and vv in VERSIONS and len(alt) < MAX_VERSES:
                        alt[str(int(vn))] = vv
                out.append({"kind": "bible", "ref": _s(e.get("ref"), 60), "version": ver, "alt": alt})
        elif k == "text" and _s(e.get("title"), 140):
            out.append({"kind": "text", "title": _s(e.get("title"), 140), "body": _s(e.get("body"), 3000)})
    return out


def _dup_key(it: dict[str, Any]) -> tuple:
    first = (it.get("sections") or [{}])[0].get("text", "") if it.get("kind") == "song" else (it.get("body") or it.get("orig") or "")
    return (it.get("kind"), str(it.get("title", "")).strip().lower(), str(first)[:80])


class Library:
    """DATA_DIR/library/<brand>/library.json (items) and agendas.json ({room code: entries})."""

    def __init__(self, root: Path) -> None:
        self.root = root
        self.lock = asyncio.Lock()

    def _f(self, brand: str, name: str) -> Path:
        return self.root / brand / name

    def _read(self, brand: str, name: str, default: Any) -> Any:
        p = self._f(brand, name)
        try:
            return json.loads(p.read_text(encoding="utf-8")) if p.exists() else default
        except Exception:
            return default

    def _write(self, brand: str, name: str, data: Any) -> None:
        p = self._f(brand, name)
        p.parent.mkdir(parents=True, exist_ok=True)
        tmp = p.with_suffix(".tmp")
        tmp.write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")
        tmp.replace(p)

    def items(self, brand: str) -> list[dict[str, Any]]:
        d = self._read(brand, "library.json", {"items": []})
        return d.get("items", []) if isinstance(d, dict) else []

    async def upsert(self, brand: str, raw: dict[str, Any], by: str) -> dict[str, Any] | str:
        it = clean_item(raw)
        if not it:
            return "bad_item"
        async with self.lock:
            items = self.items(brand)
            idx = next((i for i, x in enumerate(items) if x.get("id") == it["id"]), None)
            it["updated"] = int(time.time())
            it["by"] = _s(by, 60)
            if idx is None:
                if len(items) >= LIB_MAX_ITEMS:
                    return "library_full"
                items.append(it)
            else:
                items[idx] = it
            self._write(brand, "library.json", {"items": items})
        return it

    async def add_many(self, brand: str, raws: list[dict[str, Any]], by: str) -> tuple[int, int]:
        ok = bad = 0
        async with self.lock:
            items = self.items(brand)
            seen = {_dup_key(x) for x in items}
            for raw in raws:
                it = clean_item(raw)
                if not it or len(items) >= LIB_MAX_ITEMS:
                    bad += 1
                    continue
                if _dup_key(it) in seen:
                    continue  # the same song/card imported twice (double click, same file again)
                seen.add(_dup_key(it))
                it["id"] = "it_" + secrets.token_hex(6)
                it["updated"] = int(time.time())
                it["by"] = _s(by, 60)
                items.append(it)
                ok += 1
            self._write(brand, "library.json", {"items": items})
        return ok, bad

    async def delete(self, brand: str, item_id: str) -> bool:
        async with self.lock:
            items = self.items(brand)
            keep = [x for x in items if x.get("id") != item_id]
            if len(keep) == len(items):
                return False
            self._write(brand, "library.json", {"items": keep})
        return True

    def agenda(self, brand: str, code: str) -> list[dict[str, Any]]:
        d = self._read(brand, "agendas.json", {})
        e = d.get(code) if isinstance(d, dict) else None
        return e.get("entries", []) if isinstance(e, dict) else []

    async def set_agenda(self, brand: str, code: str, entries: Any, by: str) -> list[dict[str, Any]]:
        async with self.lock:
            ids = {x.get("id") for x in self.items(brand)}
            clean = clean_agenda(entries, ids)
            d = self._read(brand, "agendas.json", {})
            if not isinstance(d, dict):
                d = {}
            d[code] = {"entries": clean, "updated": int(time.time()), "by": _s(by, 60)}
            if len(d) > 300:  # keep the 300 most recently edited agendas
                for k in sorted(d, key=lambda k: d[k].get("updated", 0))[:len(d) - 300]:
                    d.pop(k, None)
            self._write(brand, "agendas.json", d)
        return clean


# ---------------------------------------------------------------- song importers (plain text, OpenLyrics, OpenSong)
_LABEL_RE = re.compile(r"^\s*\[?\s*((?:coro|estribillo|chorus|refrain|estrofa|verso|verse|puente|bridge|v|c|b)\s*\d*)\s*\]?\s*:?\s*$", re.I)


def song_from_text(title: str, text: str) -> dict[str, Any] | None:
    """Blank line = new section; a line 'Coro:', 'Estrofa 2', '[V1]' names the next section."""
    secs: list[dict[str, str]] = []
    label, buf = "", []
    for line in (text or "").replace("\r\n", "\n").split("\n") + [""]:
        m = _LABEL_RE.match(line)
        if m and not buf:
            label = m.group(1).strip()
            continue
        if not line.strip():
            if buf:
                secs.append({"label": label or f"{len(secs) + 1}", "text": "\n".join(buf)})
                label, buf = "", []
            continue
        buf.append(line.rstrip())
    return clean_item({"kind": "song", "title": title, "sections": secs})


def _safe_xml(raw: bytes) -> ET.Element:
    if b"\x00" in raw or raw[:2] in (b"\xff\xfe", b"\xfe\xff"):
        raise ValueError("xml_must_be_utf8")
    decl = raw[:200].decode("ascii", "replace").lower()
    if "encoding=" in decl and not re.search(r'encoding=["\'](utf-8|utf8)["\']', decl):
        raise ValueError("xml_must_be_utf8")
    head = raw[:4096].decode("utf-8", "replace").upper()
    if "<!DOCTYPE" in head or "<!ENTITY" in raw.decode("utf-8", "replace").upper():
        raise ValueError("xml_doctype_not_allowed")
    return ET.fromstring(raw)


def _local(tag: str) -> str:
    return tag.rsplit("}", 1)[-1]


def song_from_openlyrics(raw: bytes) -> dict[str, Any] | None:
    root = _safe_xml(raw)
    title = next((t.text for t in root.iter() if _local(t.tag) == "title" and t.text), "") or ""
    author = next((t.text for t in root.iter() if _local(t.tag) == "author" and t.text), "") or ""
    secs = []
    for v in root.iter():
        if _local(v.tag) != "verse":
            continue
        lines = []
        for ln in v.iter():
            if _local(ln.tag) == "lines":
                parts = [ln.text or ""]
                for ch in ln:
                    if _local(ch.tag) == "br":
                        parts.append("\n")
                    elif _local(ch.tag) == "chord":
                        pass
                    else:
                        parts.append("".join(ch.itertext()))
                    parts.append(ch.tail or "")
                lines.append("".join(parts).strip())
        txt = "\n".join(x for x in lines if x)
        if txt:
            secs.append({"label": v.get("name") or str(len(secs) + 1), "text": txt})
    return clean_item({"kind": "song", "title": title, "author": author, "sections": secs})


def song_from_opensong(raw: bytes) -> dict[str, Any] | None:
    root = _safe_xml(raw)
    title = (root.findtext("title") or "").strip()
    author = (root.findtext("author") or "").strip()
    lyrics = root.findtext("lyrics") or ""
    secs, label, buf = [], "", []
    for line in lyrics.replace("\r\n", "\n").split("\n") + ["[__end]"]:
        if line.startswith("["):
            if buf:
                secs.append({"label": label or str(len(secs) + 1), "text": "\n".join(buf)})
            label, buf = line.strip("[] ").strip(), []
            continue
        if line.startswith(".") or line.startswith(";"):
            continue  # chord / comment lines
        t = line.lstrip(" 0123456789").replace("|", " ").replace("_", "").rstrip()
        if t.strip():
            buf.append(t.strip())
    return clean_item({"kind": "song", "title": title, "author": author, "sections": secs})


# ---------------------------------------------------------------- sermon files (Valentin's house format, 30 Nov 2026)
def _strip(h: str) -> str:
    import html as _h
    t = re.sub(r"<(script|style)[^>]*>.*?</\1>", "", h or "", flags=re.S | re.I)
    t = re.sub(r"<[^>]+>", "", t)
    return re.sub(r"\s+", " ", _h.unescape(t)).strip()


def glossary_cards_from_html(raw: bytes) -> list[dict[str, Any]]:
    """'Glosario griego y hebreo' page: one <section class="slide"> per word with .tag ('01 · Griego · Mateo 21:28'),
    h1.word, p.translit, p.gloss, div.ref (heading), p.note. Read as TEXT only; the page's script never runs."""
    h = raw[:1_000_000].decode("utf-8", "replace")
    a, b = h.lower().find("<title>"), h.lower().find("</title>")
    deck = _strip(h[a + 7:b]) if 0 <= a < b < a + 2000 else ""
    deck = re.sub(r"^Glosario griego y hebreo\s*[—-]\s*", "", deck)[:80]
    cards = []
    # split on the tags (linear), never one regex across the whole page (review: quadratic backtracking)
    chunks = h.split("<section")[1:201]
    for ch in chunks:
        head_end = ch.find(">")
        if head_end < 0 or head_end > 300 or not re.search(r'class="[^"]*\bslide\b', ch[:head_end]):
            continue
        end = ch.find("</section>")
        sec = ch[head_end + 1:end if end >= 0 else min(len(ch), 20000)][:20000]

        def f(pat: str) -> str:
            mm = re.search(pat, sec, re.S | re.I)
            return _strip(mm.group(1)) if mm else ""
        tag = f(r'<div class="tag">(.*?)</div>')
        parts = [p.strip() for p in tag.split("·")]
        lang = parts[1].lower() if len(parts) > 1 else ""
        ref = parts[2] if len(parts) > 2 else ""
        word = f(r'<h1[^>]*class="[^"]*\bword\b[^"]*"[^>]*>(.*?)</h1>')
        it = clean_item({"kind": "greek", "title": f"{word} — {deck}" if deck else word, "orig": word,
                         "translit": f(r'<p class="translit">(.*?)</p>'), "meaning": f(r'<p class="gloss">(.*?)</p>'),
                         "heading": f(r'<div class="ref">(.*?)</div>'), "note": f(r'<p class="note">(.*?)</p>'), "ref": ref,
                         "script": "he" if lang.startswith("hebr") else ("grc" if lang.startswith("grieg") or lang.startswith("greek") else ""),
                         "tags": [deck] if deck else []})
        if it:
            cards.append(it)
    return cards


def greek_cards_from_json(raw: bytes) -> list[dict[str, Any]]:
    """Greek/Hebrew glossary JSON: list of word objects or {"items"|"words"|"cards": [...]}.
    Accepts either our native library schema (orig/translit/meaning/ref/heading/note/script) or glossary aliases
    (word/term, gloss/translation, lang)."""
    if len(raw) > VP_MAX_JSON:
        raise ValueError("griego_json_too_large")
    data = json.loads(raw.decode("utf-8-sig", "replace"))
    if isinstance(data, dict):
        seq = data.get("items") or data.get("words") or data.get("cards") or []
    elif isinstance(data, list):
        seq = data
    else:
        return []
    if not isinstance(seq, list):
        return []
    out: list[dict[str, Any]] = []
    for entry in seq[:LIB_MAX_ITEMS]:
        if not isinstance(entry, dict):
            continue
        if entry.get("kind") and entry.get("kind") != "greek":
            continue
        orig = _s(entry.get("orig") or entry.get("word") or entry.get("term"), 600)
        meaning = _s(entry.get("meaning") or entry.get("gloss") or entry.get("translation"), 1500)
        title = _s(entry.get("title") or orig or meaning, 140)
        lang = _s(entry.get("script") or entry.get("lang") or "", 20).lower()
        script = "he" if lang in ("he", "heb", "hebrew", "hebreo") else ("grc" if lang in ("grc", "el", "greek", "griego") else "")
        it = clean_item({
            "kind": "greek",
            "title": title,
            "orig": orig,
            "translit": _s(entry.get("translit") or entry.get("transliteration"), 300),
            "meaning": meaning,
            "heading": _s(entry.get("heading"), 140),
            "note": _s(entry.get("note"), 1500),
            "ref": _s(entry.get("ref") or entry.get("verse"), 60),
            "script": script,
            "tags": entry.get("tags") if isinstance(entry.get("tags"), list) else [],
        })
        if it:
            out.append(it)
    return out


# Unrolled string loop (linear even on '"\\"\\"...' floods; an unterminated string runs to the end), keys only at a
# word start (review: the old pattern went quadratic on escaped-quote floods and retried \w from every letter).
_VP_TOKEN = re.compile(r'"[^"\\]*(?:\\[\s\S][^"\\]*)*"?|(?<!\w)([A-Za-z_]\w{0,40})(\s*:)')
VP_MAX_JSON = 3 * 1024 * 1024
VP_MAX_SONGS = 1500


def _vp_json(text: str) -> Any:
    """VideoPsalm writes JavaScript object text (bare keys: {Songs:[{ID:1,Text:"..."}]}); quote the keys, then parse."""
    def q(m: re.Match) -> str:
        return f'"{m.group(1)}"{m.group(2)}' if m.group(1) else m.group(0)
    return json.loads(_VP_TOKEN.sub(q, text), strict=False)


def items_from_videopsalm(raw: bytes) -> list[dict[str, Any]]:
    """A VideoPsalm songbook (.vpc = zip holding one .json, or the .json itself) as song items, one slide per verse.
    A songbook VideoPsalm locked with a password raises ValueError('videopsalm_locked'): we never open those."""
    import io
    import zipfile
    texts: list[str] = []
    if raw[:2] == b"PK":
        z = zipfile.ZipFile(io.BytesIO(raw))
        infos = [i for i in z.infolist() if not i.is_dir()][:5]
        if any(i.flag_bits & 0x1 for i in infos):
            raise ValueError("videopsalm_locked")
        books = [i for i in infos if i.filename.lower().endswith(".json") and "__MACOSX/" not in i.filename
                 and not i.filename.rsplit("/", 1)[-1].startswith("._")][:1]  # one book per file; skip macOS junk
        for i in books:
            if i.compress_type not in (zipfile.ZIP_STORED, zipfile.ZIP_DEFLATED):
                raise ValueError("videopsalm_compression")
            with z.open(i) as f:
                data = f.read(VP_MAX_JSON + 1)
            if len(data) > VP_MAX_JSON:
                raise ValueError("videopsalm_too_large")
            texts.append(data.decode("utf-8-sig", "replace"))
    else:
        texts.append(raw.decode("utf-8-sig", "replace"))
    out: list[dict[str, Any]] = []
    for t in texts:
        book = _vp_json(t)
        if not isinstance(book, dict) or not isinstance(book.get("Songs"), list):
            continue
        name = _s(book.get("Text"), 30)
        for s in book["Songs"][:VP_MAX_SONGS]:
            if not isinstance(s, dict):
                continue
            verses = [v for v in (s.get("Verses") if isinstance(s.get("Verses"), list) else []) if isinstance(v, dict)]
            secs = [{"label": _s(v.get("Tag"), 20) or str(n + 1), "text": _s(v.get("Text"), 1500).replace("\r\n", "\n")}
                    for n, v in enumerate(verses[:40])]
            it = clean_item({"kind": "song", "title": _s(s.get("Text"), 140), "number": _s(s.get("Reference"), 20),
                             "author": _s(s.get("Author") or s.get("Copyright"), 100), "sections": secs,
                             "tags": [name, "VideoPsalm"] if name else ["VideoPsalm"]})
            if it:
                out.append(it)
    return out


def outline_cards_from_docx(raw: bytes, max_xml: int = 1_500_000) -> list[dict[str, Any]]:
    """Sermon .docx (house format): text cards for the title, the central question, the five points and the texts."""
    import html as _h
    import io
    import zipfile
    z = zipfile.ZipFile(io.BytesIO(raw))
    info = z.getinfo("word/document.xml")
    if info.file_size > max_xml:
        raise ValueError("docx_too_large")
    x = z.read(info).decode("utf-8", "replace")
    paras = [_h.unescape(re.sub(r"<[^>]{0,2000}>", "", p)).strip() for p in x.split("</w:p>")[:5000]]
    paras = [p for p in paras if p]
    if len(paras) < 3:
        return []
    title = paras[1] if paras[0].upper().startswith("BAUTISTAS") and len(paras) > 1 else paras[0]
    deck = title.title()[:80] if title.isupper() else title[:80]
    cards: list[dict[str, Any]] = []

    def add(t: str, body: str) -> None:
        it = clean_item({"kind": "text", "title": t, "body": body, "tags": [deck]})
        if it:
            cards.append(it)
    sub = paras[2] if len(paras) > 2 and not paras[2].lower().startswith("basado") else ""
    based = next((p for p in paras[:8] if p.lower().startswith("basado en")), "")
    add(deck, "\n".join(x for x in (sub, based) if x))
    for i, p in enumerate(paras):
        if p.upper().startswith("PREGUNTA CENTRAL"):
            add(f"{deck} — Pregunta central", p.split(":", 1)[1].strip() if ":" in p else p)
        if p.upper().startswith("LOS CINCO PUNTOS"):
            pts = [q for q in paras[i + 1:i + 6] if re.match(r"^[A-E]\.\s", q)]
            if pts:
                add(f"{deck} — Puntos del sermón", "\n".join(pts))
        if p.startswith("Texto Base:") or p.startswith("Textos de Apoyo:"):
            add(f"{deck} — {p.split(':', 1)[0]}", p.split(":", 1)[1].strip())
    return cards
