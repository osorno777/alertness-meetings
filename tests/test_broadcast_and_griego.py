# -*- coding: utf-8 -*-
"""Tests for Go-Live composite fixes (BUG #1 activeSlide + textOverlay on compCanvas, BUG #2 shared AudioContext +
late-joiner dynamic mixing, BUG #3 setInterval background-tab pump) and /proyector/griego.json (HTTP 200 + JSON import)."""
import os as _os, sys as _sys
_sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__)))
import _guard  # noqa: E402,F401
import asyncio
import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
PW = "ci-broadcast-griego-secret-2026"
os.environ["MEETINGS_ADMIN_PASSWORD"] = PW
os.environ["MEETINGS_HOST"] = "127.0.0.1"
os.environ["MEETINGS_TRUST_PROXY"] = "0"

import aiohttp  # noqa: E402
from aiohttp import web  # noqa: E402
import media_pipeline as MP  # noqa: E402
import proyector as PJ  # noqa: E402
import server  # noqa: E402

BH = {"Host": "meet.bautistashistoricos.com"}
AAI = {"Host": "meet.alertnessai.com"}

NODE_TEST_SCRIPT = r"""
const assert = require("assert");
const path = require("path");
const BC = require(path.resolve(process.argv[1]));

function makeMockCtx() {
  const ops = [];
  return {
    ops,
    fillStyle: "",
    strokeStyle: "",
    lineWidth: 1,
    font: "",
    textAlign: "left",
    textBaseline: "alphabetic",
    direction: "ltr",
    save() { ops.push(["save"]); },
    restore() { ops.push(["restore"]); },
    beginPath() { ops.push(["beginPath"]); },
    closePath() {},
    rect(x, y, w, h) { ops.push(["rect", x, y, w, h]); },
    roundRect(x, y, w, h, r) { ops.push(["roundRect", x, y, w, h, r]); },
    clip() { ops.push(["clip"]); },
    fill() { ops.push(["fill", this.fillStyle]); },
    stroke() { ops.push(["stroke", this.strokeStyle]); },
    fillRect(x, y, w, h) { ops.push(["fillRect", x, y, w, h, this.fillStyle]); },
    drawImage(img, x, y, w, h) { ops.push(["drawImage", img && img.id, Math.round(x), Math.round(y), Math.round(w), Math.round(h)]); },
    fillText(txt, x, y) { ops.push(["fillText", txt, Math.round(x), Math.round(y), this.fillStyle, this.direction]); },
    measureText(txt) { return { width: String(txt || "").length * 10 }; },
    createRadialGradient() { return { addColorStop() {} }; },
  };
}

const canvas = { width: 1280, height: 720 };

// --- BUG #1A: Bible text slide + top speaker strip + lower_third overlay ---
{
  const ctx = makeMockCtx();
  BC.drawCompositeFrame(ctx, canvas, {
    vids: [{ id: "cam1", videoWidth: 640, videoHeight: 360 }],
    scrStageVisible: false,
    wbOpen: false,
    activeSlide: {
      kind: "text",
      style: "bible",
      title: "Juan 3:16 (RVR1960)",
      body: "Porque de tal manera amó Dios al mundo, que ha dado a su Hijo unigénito.",
      footer: "RVR1960",
    },
    textOverlay: { mode: "lower_third", title: "Pastor John", body: "Sermón del domingo" },
    fallbackTitle: "BH",
  });
  const texts = ctx.ops.filter((o) => o[0] === "fillText").map((o) => o[1]);
  const imgs = ctx.ops.filter((o) => o[0] === "drawImage").map((o) => o[1]);
  assert(imgs.includes("cam1"), "speaker cam should be drawn in top strip");
  assert(texts.some((t) => t.includes("Juan 3:16")), "bible slide title must be drawn");
  assert(texts.some((t) => t.includes("amó Dios")), "bible slide body must be drawn");
  assert(texts.some((t) => t === "RVR1960"), "slide footer must be drawn");
  assert(texts.some((t) => t === "Pastor John"), "lower_third overlay title must be drawn");
  assert(texts.some((t) => t === "Sermón del domingo"), "lower_third overlay body must be drawn");
}

// --- BUG #1B: Greek/Hebrew RTL slide + fullscreen overlay ---
{
  const ctx = makeMockCtx();
  BC.drawCompositeFrame(ctx, canvas, {
    vids: [],
    scrStageVisible: false,
    wbOpen: false,
    activeSlide: {
      kind: "text",
      style: "greek",
      title: "חֶסֶד",
      body: "jesed\n\nmisericordia, amor fiel",
      footer: "Oseas 6:6",
    },
    textOverlay: { mode: "fullscreen", title: "Anuncio", body: "Culto de oración martes 21:05" },
  });
  const heOp = ctx.ops.find((o) => o[0] === "fillText" && o[1].includes("חֶסֶד"));
  assert(heOp && heOp[5] === "rtl", "Hebrew text should draw with rtl direction");
  assert(ctx.ops.some((o) => o[0] === "fillText" && o[1] === "Anuncio"), "fullscreen overlay title must draw");
}

// --- BUG #1C: Proyector Black Screen (empty text slide) ---
{
  const ctx = makeMockCtx();
  BC.drawCompositeFrame(ctx, canvas, {
    vids: [],
    scrStageVisible: false,
    wbOpen: false,
    activeSlide: { kind: "text", style: "text", title: "", body: "", footer: "" },
    textOverlay: { mode: "off", title: "Hidden", body: "Hidden" },
  });
  assert(ctx.ops.some((o) => o[0] === "fillRect" && o[5] === "#000000"), "black screen must fill pure black");
  assert(!ctx.ops.some((o) => o[0] === "fillText" && o[1] === "Hidden"), "mode=off overlay must not draw");
}

// --- BUG #1D: Image slide (same-origin allowed; cross-origin refused to avoid canvas taint) ---
{
  const ctx = makeMockCtx();
  BC.drawCompositeFrame(ctx, canvas, {
    vids: [{ id: "cam1", videoWidth: 640, videoHeight: 360 }],
    scrStageVisible: false,
    wbOpen: false,
    activeSlide: { kind: "image", title: "Himno 42", url: "/api/rooms/reunion-bh/media/slide.jpg" },
    slideImgEl: { id: "slideImg1", complete: true, naturalWidth: 800, naturalHeight: 1200, src: "https://meet.bautistashistoricos.com/api/rooms/reunion-bh/media/slide.jpg" },
    pageOrigin: "https://meet.bautistashistoricos.com",
    textOverlay: null,
  });
  assert(ctx.ops.some((o) => o[0] === "drawImage" && o[1] === "slideImg1"), "same-origin loaded image slide must be drawn");

  const ctx2 = makeMockCtx();
  BC.drawCompositeFrame(ctx2, canvas, {
    vids: [],
    scrStageVisible: false,
    wbOpen: false,
    activeSlide: { kind: "image", title: "Remote", url: "https://other.example/x.jpg" },
    slideImgEl: { id: "evilImg", complete: true, naturalWidth: 800, naturalHeight: 600, src: "https://other.example/x.jpg" },
    pageOrigin: "https://meet.bautistashistoricos.com",
    textOverlay: null,
  });
  assert(!ctx2.ops.some((o) => o[0] === "drawImage" && o[1] === "evilImg"), "cross-origin image must NOT be drawn (anti-taint)");
}

// --- BUG #1E: Bible/song lower-third keeps camera visible underneath; greek/text is full frame ---
{
  assert.strictEqual(BC.isLowerThirdSlide({ kind: "text", style: "bible", title: "Juan 3:16", body: "Porque..." }), true);
  assert.strictEqual(BC.isLowerThirdSlide({ kind: "text", style: "song", title: "Himno 1", body: "Santo..." }), true);
  assert.strictEqual(BC.isLowerThirdSlide({ kind: "text", style: "greek", title: "λόγος", body: "palabra" }), false);
  assert.strictEqual(BC.isLowerThirdSlide({ kind: "text", style: "text", title: "", body: "" }), false);
  assert.strictEqual(BC.isLowerThirdSlide({ kind: "image", title: "Img", url: "/x.jpg" }), false);
}

// --- BUG #2: Single shared AudioContext + dynamic mixing of late joiners & rejoining speakers ---
{
  let ctxCount = 0;
  let closedCount = 0;
  const connectedIds = [];
  const disconnectedIds = [];
  let oscStarted = 0;
  let oscStopped = 0;

  class FakeTrack {
    constructor(id) {
      this.id = id;
      this.kind = "audio";
      this.readyState = "live";
      this._listeners = {};
    }
    addEventListener(ev, fn) { (this._listeners[ev] = this._listeners[ev] || []).push(fn); }
    end() {
      this.readyState = "ended";
      (this._listeners.ended || []).forEach((fn) => fn());
    }
  }
  class FakeMediaStream {
    constructor(tracks) { this._tracks = tracks || []; }
    getAudioTracks() { return this._tracks.filter((t) => t.kind === "audio"); }
  }
  class FakeAudioContext {
    constructor() { ctxCount += 1; this.state = "running"; }
    createMediaStreamDestination() {
      return { stream: new FakeMediaStream([new FakeTrack("mixed_out")]) };
    }
    createMediaStreamSource(ms) {
      const tid = ms.getAudioTracks()[0].id;
      return {
        connect() { connectedIds.push(tid); },
        disconnect() { disconnectedIds.push(tid); },
      };
    }
    createOscillator() {
      return { connect() {}, start() { oscStarted += 1; }, stop() { oscStopped += 1; }, disconnect() {} };
    }
    createGain() { return { gain: { value: 0 }, connect() {} }; }
    close() { closedCount += 1; }
  }

  const mixer = BC.createAudioMixer(FakeAudioContext, FakeMediaStream);
  assert.strictEqual(ctxCount, 1, "must create exactly one AudioContext");
  assert.strictEqual(oscStarted, 1, "keepalive oscillator must start");

  const tLocal = new FakeTrack("local_a");
  const tPeer1 = new FakeTrack("peer1_a");
  const sLocal = new FakeMediaStream([tLocal]);
  const sPeer1 = new FakeMediaStream([tPeer1]);

  assert.strictEqual(mixer.syncStreams([sLocal, sPeer1]), 2);
  assert.deepStrictEqual(mixer.getMixedTrackIds().sort(), ["local_a", "peer1_a"]);

  // Re-syncing same tracks must NOT duplicate connections or AudioContexts
  assert.strictEqual(mixer.syncStreams([sLocal, sPeer1]), 2);
  assert.strictEqual(connectedIds.length, 2, "must not double-connect existing tracks");

  // Late joiner arrives while live/recording is already active
  const tPeer2 = new FakeTrack("peer2_late_a");
  const sPeer2 = new FakeMediaStream([tPeer2]);
  assert.strictEqual(mixer.syncStreams([sLocal, sPeer1, sPeer2]), 3);
  assert(mixer.getMixedTrackIds().includes("peer2_late_a"), "late joiner audio track must be mixed");
  assert.strictEqual(ctxCount, 1, "still only ONE AudioContext");

  // Peer 1 leaves (track ends) and rejoins with a brand-new track
  tPeer1.end();
  assert(disconnectedIds.includes("peer1_a"), "ended track must be disconnected immediately");
  const tPeer1Rejoin = new FakeTrack("peer1_rejoin_a");
  assert.strictEqual(mixer.syncStreams([sLocal, sPeer2, new FakeMediaStream([tPeer1Rejoin])]), 3);
  assert.deepStrictEqual(mixer.getMixedTrackIds().sort(), ["local_a", "peer1_rejoin_a", "peer2_late_a"]);

  mixer.close();
  assert.strictEqual(mixer.isClosed(), true);
  assert.strictEqual(oscStopped, 1);
  assert.strictEqual(closedCount, 1);
}

// --- BUG #3: Dedicated Worker tick (unthrottled in hidden tabs) + setInterval fallback ---
{
  let active = true;
  let now = 1000;
  let draws = 0;
  let audioSyncs = 0;
  let workerTickCb = null;
  let workerStopped = 0;
  let cancelledRafs = 0;
  let rafCb = null;

  const pumpW = BC.createBroadcastPump({
    isActive: () => active,
    drawFrame: () => { draws += 1; },
    onAudioSync: () => { audioSyncs += 1; },
    intervalMs: 40,
    minDrawGapMs: 25,
    audioSyncGapMs: 500,
    nowFn: () => now,
    createWorkerFn: (_ms, onTick) => {
      workerTickCb = onTick;
      return { stop() { workerStopped += 1; workerTickCb = null; } };
    },
    rafFn: (fn) => { rafCb = fn; return 88; },
    cancelRafFn: (id) => { if (id === 88) { cancelledRafs += 1; rafCb = null; } },
  });

  pumpW.ensureStarted();
  assert.strictEqual(draws, 1, "initial draw must happen immediately");
  assert.strictEqual(audioSyncs, 1, "initial audio sync must happen immediately");
  assert.strictEqual(pumpW.hasWorker(), true, "dedicated Worker ticker must be preferred");
  assert.strictEqual(pumpW.hasInterval(), false, "no redundant main-thread interval when Worker is active");

  // Simulate hidden tab: rAF NEVER fires, only Worker posts messages every 40 ms
  for (let i = 0; i < 15; i++) {
    now += 40;
    workerTickCb();
  }
  assert.strictEqual(draws, 16, "Worker ticks must keep drawing every 40 ms when tab is hidden");
  assert.strictEqual(audioSyncs, 2, "periodic audio sync must run (~500 ms)");

  // Simulate foreground tab: rAF fires 10 ms after Worker tick -> throttled by minDrawGapMs=25
  now += 10;
  rafCb();
  assert.strictEqual(draws, 16, "duplicate foreground rAF within 25 ms must not double-draw");

  // Both live & rec stop -> clean teardown of Worker + rAF
  active = false;
  now += 40;
  workerTickCb();
  assert.strictEqual(pumpW.isRunning(), false);
  assert.strictEqual(workerStopped, 1);
  assert.strictEqual(cancelledRafs, 1);

  // Also test fallback to setInterval when Worker is unavailable (createWorkerFn returns null)
  let fbActive = true, fbDraws = 0, fbIntCb = null, fbClr = 0;
  const pumpFb = BC.createBroadcastPump({
    isActive: () => fbActive,
    drawFrame: () => { fbDraws += 1; },
    nowFn: () => now,
    createWorkerFn: () => null,
    setIntervalFn: (fn) => { fbIntCb = fn; return 99; },
    clearIntervalFn: (id) => { if (id === 99) { fbClr += 1; fbIntCb = null; } },
    rafFn: null,
  });
  pumpFb.ensureStarted();
  assert.strictEqual(pumpFb.hasInterval(), true, "setInterval fallback must engage if Worker unavailable");
  now += 40;
  fbIntCb();
  assert.strictEqual(fbDraws, 2);
  fbActive = false;
  now += 40;
  fbIntCb();
  assert.strictEqual(fbClr, 1);
}

console.log("NODE_BROADCAST_COMP_OK");
"""


def test_js_syntax_and_unit_logic() -> None:
    node = shutil.which("node")
    assert node, "node is required to test static/broadcast_comp.js and static/app.js"

    for rel in ("static/broadcast_comp.js", "static/app.js"):
        r = subprocess.run([node, "--check", str(ROOT / rel)], capture_output=True, text=True)
        assert r.returncode == 0, f"JS syntax error in {rel}: {r.stderr}"
    print("[PASS] JS syntax: node --check static/broadcast_comp.js + static/app.js")

    r = subprocess.run([node, "-e", NODE_TEST_SCRIPT, str(ROOT / "static/broadcast_comp.js")], capture_output=True, text=True)
    assert r.returncode == 0 and "NODE_BROADCAST_COMP_OK" in r.stdout, f"Node unit tests failed:\n{r.stdout}\n{r.stderr}"
    print("[PASS] BroadcastComp Node unit tests: BUG #1 (slides+overlays), BUG #2 (1 AudioContext+late joiners), BUG #3 (setInterval pump)")

    # Verify wiring in static/app.js and static/index.html
    app_js = (ROOT / "static/app.js").read_text(encoding="utf-8")
    idx_html = (ROOT / "static/index.html").read_text(encoding="utf-8")
    assert "/static/broadcast_comp.js" in idx_html, "index.html must load broadcast_comp.js"
    assert "BC.drawCompositeFrame" in app_js and "activeSlide: state.activeSlide" in app_js and "textOverlay: state.textOverlay" in app_js
    assert "BC.createAudioMixer()" in app_js and "BC.createBroadcastPump(" in app_js
    assert 'if (e.track.kind === "audio") syncCompositeAudio();' in app_js
    assert app_js.count("maybeTeardownCompositeBroadcast()") >= 2
    print("[PASS] Wiring: index.html loads broadcast_comp.js; app.js wires BUG #1/#2/#3 and teardown cleanly")


async def test_griego_json_endpoint_and_import() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        d = Path(tmp)
        server.DB_FILE = d / "db.json"
        server.MEDIA_DIR = d / "media"
        MP.RECORDINGS_DIR = d / "rec"
        MP.INTEGRATIONS_FILE = d / "int.json"
        server.PROY_LIB = PJ.Library(d / "lib")
        server.PROY_BIBLE = PJ.Bible(d / "bible")
        server.ROOMS.clear()

        app = server.create_app()
        runner = web.AppRunner(app)
        await runner.setup()
        site = web.TCPSite(runner, "127.0.0.1", 0)
        await site.start()
        port = site._server.sockets[0].getsockname()[1]
        base = f"http://127.0.0.1:{port}"

        try:
            async with aiohttp.ClientSession(cookie_jar=aiohttp.CookieJar(unsafe=True)) as s:
                # 1. Public GET /proyector/griego.json must return HTTP 200 (never 404) even when empty
                r0 = await s.get(f"{base}/proyector/griego.json", headers=BH)
                assert r0.status == 200, f"expected 200, got {r0.status}"
                j0 = await r0.json()
                assert j0 == {"brand": "bh", "count": 0, "items": []}, j0

                # 2. Authenticate host, import griego.json + song + another brand's greek card
                r_auth = await s.post(f"{base}/api/auth/login", json={"password": PW}, headers=BH)
                assert r_auth.status == 200

                griego_payload = {
                    "items": [
                        {
                            "word": "μετάνοια",
                            "translit": "metánoia",
                            "gloss": "cambio de mente, arrepentimiento",
                            "ref": "Mateo 3:2",
                            "lang": "griego",
                            "note": "No es solo remordimiento.",
                        },
                        {
                            "orig": "חֶסֶד",
                            "translit": "jesed",
                            "meaning": "misericordia fiel del pacto",
                            "ref": "Oseas 6:6",
                            "script": "he",
                        },
                    ]
                }
                form = aiohttp.FormData()
                form.add_field("file", json.dumps(griego_payload).encode("utf-8"), filename="griego.json")
                form.add_field("file", "Coro:\nSanto, Santo, Santo\n".encode("utf-8"), filename="santo.txt")
                im = await (await s.post(f"{base}/api/proyector/import", data=form, headers=BH)).json()
                assert im["added"] == 3 and im["failed"] == [], im

                # Add a Greek card to AAI brand to verify strict per-brand isolation
                r_aai = await s.post(
                    f"{base}/api/proyector/library",
                    json={"kind": "greek", "title": "Logos", "orig": "λόγος", "meaning": "word", "script": "grc"},
                    headers=AAI,
                )
                assert r_aai.status == 200

                # 3. GET /proyector/griego.json on BH returns ONLY the 2 BH greek cards (no songs, no AAI cards, no 'by')
                r1 = await s.get(f"{base}/proyector/griego.json", headers=BH)
                assert r1.status == 200
                j1 = await r1.json()
                assert j1["brand"] == "bh" and j1["count"] == 2, j1
                origs = [it["orig"] for it in j1["items"]]
                assert origs == ["μετάνοια", "חֶסֶד"], origs
                assert all(it["kind"] == "greek" and "by" not in it for it in j1["items"]), j1["items"]

                # 4. GET /proyector/griego.json on AAI returns only AAI's 1 card
                r2 = await s.get(f"{base}/proyector/griego.json", headers=AAI)
                assert r2.status == 200
                j2 = await r2.json()
                assert j2["brand"] == "alertness" and j2["count"] == 1 and j2["items"][0]["orig"] == "λόγος", j2
                print("[PASS] /proyector/griego.json: HTTP 200, JSON import works, brand-isolated, no private metadata")
        finally:
            await runner.cleanup()


def main() -> None:
    test_js_syntax_and_unit_logic()
    asyncio.run(test_griego_json_endpoint_and_import())
    print("ALL BROADCAST + GRIEGO TESTS PASSED (4/4)")


if __name__ == "__main__":
    main()
