/**
 * Real-Time Virtual Background Processor (Canvas + MediaPipe SelfieSegmentation with graceful offline fallback).
 * Replaces outgoing WebRTC video track live so remote participants, recordings, and RTMP streams see the chosen background.
 */
window.VirtualBgEngine = (() => {
  const PRESETS = [
    { id: "none", label_es: "Ninguno", label_en: "None", kind: "none" },
    { id: "blur-soft", label_es: "Desenfoque Suave", label_en: "Soft Blur", kind: "blur", px: 8 },
    { id: "blur-strong", label_es: "Desenfoque Fuerte", label_en: "Strong Blur", kind: "blur", px: 18 },
    { id: "sanctuary", label_es: "Bautistas Históricos", label_en: "Bautistas Históricos", kind: "image", src: "/static/bg-sanctuary.jpg" },
    { id: "study", label_es: "Estudio Alertness", label_en: "Alertness Study", kind: "image", src: "/static/bg-study.jpg" },
    { id: "navy", label_es: "Azul Marino", label_en: "Deep Navy", kind: "color", color: "#0d1f36" },
    { id: "custom", label_es: "Imagen Propia", label_en: "Custom Image", kind: "custom" },
  ];

  let mode = "none";
  let customDataUrl = (() => { try { return localStorage.getItem("meetings_vbg_custom") || ""; } catch (_) { return ""; } })();
  let srcVideo = null;
  let canvas = null;
  let ctx = null;
  let maskCanvas = null;
  let maskCtx = null;
  let bgCache = null;
  let bgImg = null;
  let timerId = null;
  let outStream = null;
  let seg = null;            // legacy SelfieSegmentation (fallback)
  let segBusy = false;
  let segReady = false;
  let segLoading = false;
  let tasksSeg = null;       // MediaPipe Tasks ImageSegmenter (preferred: cleaner edges)
  let tasksLoading = false;
  let tasksFailed = false;
  let lastSegAt = 0;
  const TASKS_VER = "0.10.14";
  const TASKS_BASE = `https://cdn.jsdelivr.net/npm/@mediapipe/tasks-vision@${TASKS_VER}`;
  const TASKS_MODEL = "https://storage.googleapis.com/mediapipe-models/image_segmenter/selfie_segmenter/float16/1/selfie_segmenter.tflite";
  // John 1 Dec ('like Zoom'): run the model on the graphics chip when there is a real one (fast enough to pair every
  // frame with its own mask); software-rendered browsers (SwiftShader etc.) and a GPU that proves slow use the CPU.
  let tasksDelegate = "";   // decided lazily on first use (review 696e9fe: no WebGL probe for every visitor)
  const gpuProbe = { n: 0, sum: 0, masks: 0 };

  function hasRealGpu() {
    try {
      const cv = document.createElement("canvas");
      const gl = cv.getContext("webgl2") || cv.getContext("webgl");
      if (!gl) return false;
      const ext = gl.getExtension("WEBGL_debug_renderer_info");
      const r = ext ? String(gl.getParameter(ext.UNMASKED_RENDERER_WEBGL) || "") : "";
      const lose = gl.getExtension("WEBGL_lose_context");
      if (lose) lose.loseContext();
      if (!ext) return false;  // no renderer info (privacy browsers): assume software, use the CPU
      return !/swiftshader|software|llvmpipe|basic render|microsoft basic/i.test(r);
    } catch (_) { return false; }
  }

  function pickDelegate() {
    if (tasksDelegate) return tasksDelegate;
    let d = "";
    try { d = localStorage.getItem("meetings_vbg_delegate") || ""; } catch (_) {}
    tasksDelegate = d === "CPU" || d === "GPU" ? d : (hasRealGpu() ? "GPU" : "CPU");
    return tasksDelegate;
  }

  function rememberDelegate(d) { tasksDelegate = d; try { localStorage.setItem("meetings_vbg_delegate", d); } catch (_) {} }

  function switchToCpu(remember) {  // the GPU path failed or is slow: rebuild on the CPU (remembered only if it is the GPU's fault)
    if (remember) rememberDelegate("CPU"); else tasksDelegate = "CPU";
    try { tasksSeg && tasksSeg.close(); } catch (_) {}
    tasksSeg = null;
    tasksLoading = false;
    segCostMs = 0; segInterval = 66; lastPairFrame = null; pairOn = false; fastModel = false;
    ensureTasksSegmenter();
  }

  function loadImage(src) {
    return new Promise((resolve) => {
      const im = new Image();
      im.crossOrigin = "anonymous";
      im.onload = () => resolve(im);
      im.onerror = () => resolve(null);
      im.src = src;
    });
  }

  async function ensureTasksSegmenter() {
    if (tasksSeg || tasksLoading || tasksFailed) return;
    tasksLoading = true;
    pickDelegate();
    const load = (async () => {
      const vision = await import(`${TASKS_BASE}/vision_bundle.mjs`);
      const fileset = await vision.FilesetResolver.forVisionTasks(`${TASKS_BASE}/wasm`);
      // CPU (WebAssembly SIMD): does not depend on the graphics driver (the GPU path stalled for seconds on
      // software-rendered browsers). Fed a small 320x180 frame (the model works at 256x256 anyway).
      return vision.ImageSegmenter.createFromOptions(fileset, {
        baseOptions: { modelAssetPath: TASKS_MODEL, delegate: tasksDelegate },
        runningMode: "VIDEO", outputConfidenceMasks: true, outputCategoryMask: false,
      });
    })();
    // A CDN or model download that hangs must not leave the oval cut-out forever: 20 s, then the legacy model.
    const timeout = new Promise((_, rej) => setTimeout(() => rej(new Error("tasks load timeout")), 20000));
    try {
      tasksSeg = await Promise.race([load, timeout]);
    } catch (_) {
      load.then((s) => { try { s && s.close(); } catch (_) {} }).catch(() => {});  // a late arrival is closed
      if (tasksDelegate === "GPU") { tasksLoading = false; switchToCpu(false); return; }  // load failed (network?): CPU this time only
      tasksFailed = true;     // fall back to the legacy model
      ensureMediaPipe();
    }
    tasksLoading = false;
    gpuProbe.n = 0; gpuProbe.sum = 0; gpuProbe.masks = 0;
  }

  function dropTasksSegmenter() {
    try { tasksSeg && tasksSeg.close(); } catch (_) {}  // free its WASM instance (a failed graph never recovers)
    tasksSeg = null;
    tasksFailed = true;
    ensureMediaPipe();
  }

  function ensureMediaPipe() {
    if (segReady || segLoading) return;
    segLoading = true;
    const MP_VER = "0.1.1675465747";
    const script = document.createElement("script");
    script.src = `https://cdn.jsdelivr.net/npm/@mediapipe/selfie_segmentation@${MP_VER}/selfie_segmentation.js`;
    script.crossOrigin = "anonymous";
    script.async = true;
    script.onload = () => {
      try {
        if (typeof window.SelfieSegmentation === "function") {
          seg = new window.SelfieSegmentation({
            locateFile: (file) => `https://cdn.jsdelivr.net/npm/@mediapipe/selfie_segmentation@${MP_VER}/${file}`,
          });
          // 1 = landscape model, built for video calls and fast enough for a smooth picture on an ordinary PC
          seg.setOptions({ modelSelection: 1 });
          seg.onResults(onSegResults);
          segReady = true;
        }
      } catch (_) {}
      segLoading = false;
    };
    script.onerror = () => { segLoading = false; };
    document.head.appendChild(script);
  }

  function rebuildBgCache(w, h) {
    if (!bgImg) { bgCache = null; return; }
    bgCache = document.createElement("canvas");
    bgCache.width = w;
    bgCache.height = h;
    const bc = bgCache.getContext("2d");
    bc.imageSmoothingEnabled = true;
    bc.imageSmoothingQuality = "high";
    const ir = bgImg.width / Math.max(1, bgImg.height);
    const cr = w / h;
    let dw = w, dh = h, dx = 0, dy = 0;
    if (ir > cr) { dw = h * ir; dx = (w - dw) / 2; }
    else { dh = w / ir; dy = (h - dh) / 2; }
    bc.drawImage(bgImg, dx, dy, dw, dh);
  }

  function drawBackground(c, w, h, preset, frame = null) {
    if (preset.kind === "blur") {
      c.save();
      c.filter = `blur(${preset.px || 12}px)`;
      c.drawImage(frame || srcVideo, -12, -12, w + 24, h + 24);
      c.restore();
    } else if (preset.kind === "color") {
      c.fillStyle = preset.color || "#0d1f36";
      c.fillRect(0, 0, w, h);
    } else if (bgCache) {
      c.drawImage(bgCache, 0, 0);
    } else {
      c.fillStyle = "#0e223a";
      c.fillRect(0, 0, w, h);
    }
  }

  // The model's mask is a soft CONFIDENCE map: drawn as-is, every unsure pixel of the person (shirt, hair, dim
  // light) becomes partly transparent and the background shows through ("ghost", John 29 Nov). Harden it at the
  // mask's own small size (cheap): below LO -> background, above HI -> solid person, a short smooth ramp between.
  const MASK_LO = 0.35, MASK_HI = 0.62;
  const SMOOTH_NEW = 0.6;  // temporal smoothing on CALM pixels: 60 % new mask, 40 % previous (stops edge flicker)
  const MOVE_JUMP = 0.25;  // John 1 Dec: a pixel whose confidence jumped this much is moving: take the new mask (no trail)
  let maskChannel = null;  // 3 = alpha, 0 = red; chosen from the first informative mask
  let hardCanvas = null, hardCtx = null;
  let prevConf = null;     // previous smoothed confidence (Float32Array), same size as the mask
  let hardImg = null;      // reused ImageData for the hardened mask

  // Confidence (0..1 per mask pixel) -> temporally smoothed -> hardened alpha mask on hardCanvas.
  function maskFromConfidence(conf, mw, mh) {
    if (!hardCanvas) {
      hardCanvas = document.createElement("canvas");
      hardCtx = hardCanvas.getContext("2d", { willReadFrequently: true });
    }
    if (hardCanvas.width !== mw || hardCanvas.height !== mh) { hardCanvas.width = mw; hardCanvas.height = mh; prevConf = null; }
    if (!prevConf || prevConf.length !== conf.length) prevConf = new Float32Array(conf);
    if (!hardImg || hardImg.width !== mw || hardImg.height !== mh) hardImg = hardCtx.createImageData(mw, mh);
    const img = hardImg;
    const d = img.data;
    const span = MASK_HI - MASK_LO;
    for (let i = 0, j = 0; i < conf.length; i++, j += 4) {
      const nw = conf[i], pv = prevConf[i];
      const c = (nw - pv > MOVE_JUMP || pv - nw > MOVE_JUMP) ? nw : SMOOTH_NEW * nw + (1 - SMOOTH_NEW) * pv;
      prevConf[i] = c;
      let t = (c - MASK_LO) / span;
      t = t <= 0 ? 0 : t >= 1 ? 1 : t * t * (3 - 2 * t);
      d[j] = d[j + 1] = d[j + 2] = 255;
      d[j + 3] = Math.round(t * 255);
    }
    hardCtx.putImageData(img, 0, 0);
    return hardCanvas;
  }

  function hardenedMask(mask) {
    const mw = mask.width || 256, mh = mask.height || 256;
    if (!hardCanvas) {
      hardCanvas = document.createElement("canvas");
      hardCtx = hardCanvas.getContext("2d", { willReadFrequently: true });
    }
    if (hardCanvas.width !== mw || hardCanvas.height !== mh) { hardCanvas.width = mw; hardCanvas.height = mh; prevConf = null; }
    hardCtx.clearRect(0, 0, mw, mh);
    hardCtx.drawImage(mask, 0, 0, mw, mh);
    const img = hardCtx.getImageData(0, 0, mw, mh);
    const d = img.data;
    // Confidence lives in alpha; some builds put it in red with alpha 255. Decide ONCE (alpha unless alpha is flat
    // and red varies) and keep it, so the choice cannot flip from frame to frame.
    if (maskChannel === null) {
      let alphaFlat = true, redVaries = false;
      for (let i = 0; i < d.length; i += 4 * 61) {
        if (d[i + 3] !== d[3]) alphaFlat = false;
        if (d[i] !== d[0]) redVaries = true;
      }
      if (!alphaFlat) maskChannel = 3; else if (redVaries) maskChannel = 0;
    }
    const ch = maskChannel === 0 ? 0 : 3;
    const conf = new Float32Array(mw * mh);
    for (let i = 0, j = ch; i < conf.length; i++, j += 4) conf[i] = d[j] / 255;
    return maskFromConfidence(conf, mw, mh);
  }

  // Smooth video (John 29 Nov: "slow motion"): the picture is drawn on EVERY tick from the live camera frame, cut
  // out with the most recent hardened mask. The model updates the mask in the background as fast as it can; the
  // video no longer waits for it. The mask is solid inside (no see-through ghost); only the outline is soft.
  let lastMask = null;
  let lastMaskAt = 0;
  let segSentAt = 0;
  // John 1 Dec 'like Zoom': the frame the mask was computed from, so frame and mask always match (no ghost)
  let pairFront = null, pairBack = null, pairBackCtx = null, lastPairFrame = null;
  // pair only when the model runs on every drawing tick (review 696e9fe: pairing must never lower the frame rate);
  // hysteresis stops flapping; masks must be fresh or the live video is shown (never a frozen picture)
  const PAIR_ON_MS = 45, PAIR_OFF_MS = 52;  // re-check bd8b01e: leave as soon as the model skips a tick
  let pairOn = false;
  function pairedMode() {
    if (!tasksSeg || !lastPairFrame) return false;
    pairOn = pairOn ? segInterval <= PAIR_OFF_MS : segInterval <= PAIR_ON_MS;
    return pairOn && performance.now() - lastMaskAt < 250;
  }

  function onSegResults(results) {
    if (mode === "none") return;
    lastMask = hardenedMask(results.segmentationMask);
    lastMaskAt = performance.now();
  }

  function renderFrame() {
    if (!ctx || !canvas || !srcVideo || srcVideo.readyState < 2) return;
    const w = canvas.width, h = canvas.height;
    const preset = PRESETS.find((p) => p.id === mode) || PRESETS[0];
    const paired = pairedMode();  // decided once per frame: person and background from the same picture
    maskCtx.clearRect(0, 0, w, h);
    maskCtx.save();
    maskCtx.imageSmoothingEnabled = true;
    maskCtx.imageSmoothingQuality = "high";
    maskCtx.drawImage(lastMask, 0, 0, w, h);
    maskCtx.globalCompositeOperation = "source-in";
    maskCtx.drawImage(paired ? lastPairFrame : srcVideo, 0, 0, w, h);
    maskCtx.restore();
    ctx.clearRect(0, 0, w, h);
    ctx.imageSmoothingEnabled = true;
    ctx.imageSmoothingQuality = "high";
    drawBackground(ctx, w, h, preset, paired ? lastPairFrame : null);
    ctx.drawImage(maskCanvas, 0, 0, w, h);
  }

  function fallbackFrame() {
    if (!ctx || !canvas || !srcVideo || srcVideo.readyState < 2) return;
    const w = canvas.width, h = canvas.height;
    const preset = PRESETS.find((p) => p.id === mode) || PRESETS[0];
    ctx.clearRect(0, 0, w, h);
    if (preset.kind === "blur") {
      // Soft radial-focus portrait blur fallback when offline
      ctx.save();
      ctx.filter = `blur(${preset.px || 10}px)`;
      ctx.drawImage(srcVideo, -10, -10, w + 20, h + 20);
      ctx.restore();
      ctx.save();
      ctx.beginPath();
      ctx.ellipse(w / 2, h * 0.54, w * 0.28, h * 0.44, 0, 0, Math.PI * 2);
      ctx.clip();
      ctx.drawImage(srcVideo, 0, 0, w, h);
      ctx.restore();
    } else {
      drawBackground(ctx, w, h, preset);
      ctx.save();
      ctx.beginPath();
      ctx.ellipse(w / 2, h * 0.56, w * 0.27, h * 0.43, 0, 0, Math.PI * 2);
      ctx.clip();
      ctx.drawImage(srcVideo, 0, 0, w, h);
      ctx.restore();
    }
  }

  let segCostMs = 0;          // smoothed cost of one model run on THIS machine
  let fastModel = false;      // the model is fast enough to run on every drawing tick
  let segInterval = 66;       // ms between model runs; adapts so drawing keeps camera speed

  let smallCanvas = null, smallCtx = null;

  function smallFrame() {
    if (!smallCanvas) {
      smallCanvas = document.createElement("canvas");
      smallCanvas.width = 320; smallCanvas.height = 180;
      smallCtx = smallCanvas.getContext("2d", { willReadFrequently: true });
    }
    smallCtx.drawImage(srcVideo, 0, 0, smallCanvas.width, smallCanvas.height);
    return smallCanvas;
  }

  function runTasksSegmenter(now) {
    // segmentForVideo is synchronous with a callback; masks are only valid inside it, so copy the numbers out.
    // It runs on the page's own thread, so a slow machine (no GPU) must run it less often or the video stutters:
    // spend at most ~1/3 of the time in the model (fast GPU: ~15 runs/s; software-only: ~2-4 runs/s, video still smooth).
    const t0 = performance.now();
    // keep a full-size copy of THIS frame: if the mask comes back, they are shown together (no ghost)
    if (!pairBack || pairBack.width !== canvas.width || pairBack.height !== canvas.height) {
      pairBack = document.createElement("canvas"); pairBack.width = canvas.width; pairBack.height = canvas.height;
      pairFront = document.createElement("canvas"); pairFront.width = canvas.width; pairFront.height = canvas.height;
      pairBackCtx = pairBack.getContext("2d"); lastPairFrame = null;
    }
    pairBackCtx.drawImage(srcVideo, 0, 0, pairBack.width, pairBack.height);
    tasksSeg.segmentForVideo(smallFrame(), now, (result) => {
      const m = result && result.confidenceMasks && result.confidenceMasks[0];
      if (!m) return;
      lastMask = maskFromConfidence(m.getAsFloat32Array(), m.width, m.height);
      lastMaskAt = performance.now();
      gpuProbe.masks += 1;
      const t = pairFront; pairFront = pairBack; pairBack = t; pairBackCtx = pairBack.getContext("2d");
      lastPairFrame = pairFront;
    });
    const cost = performance.now() - t0;
    segCostMs = segCostMs ? 0.8 * segCostMs + 0.2 * cost : cost;
    // a fast model runs on every drawing tick (24/s) so the paired picture stays fluid; a slow one backs off
    fastModel = fastModel ? segCostMs <= 16 : segCostMs <= 12;  // hysteresis on the cost, not only on pairing
    segInterval = Math.min(1000, Math.max(fastModel ? 40 : 66, segCostMs * 3));
    if (tasksDelegate === "GPU" && gpuProbe.n < 12) {  // judge the GPU on its 3rd-12th runs (the first ones warm up)
      gpuProbe.n += 1;
      if (gpuProbe.n > 2) gpuProbe.sum += cost;
      if (gpuProbe.n === 12 && (gpuProbe.masks < 6 || gpuProbe.sum / 10 > 45)) switchToCpu(true);  // silent or slow GPU
      else if (gpuProbe.n === 12) rememberDelegate("GPU");
    }
  }

  function tick() {
    if (mode === "none" || !srcVideo || srcVideo.readyState < 2) return;
    const now = performance.now();
    if (lastMask && now - lastMaskAt > Math.max(1500, segInterval * 3)) lastMask = null;  // model stalled: oval
    if (segBusy && now - segSentAt > 3000) segBusy = false;         // a request that never settled
    // 1. draw now, at camera speed (fallback oval until the model has produced a recent mask)
    if (lastMask) renderFrame(); else fallbackFrame();
    // 2a. preferred model, at most ~15 times a second
    if (tasksSeg) {
      if (now - lastSegAt >= segInterval) {
        lastSegAt = now;
        try { runTasksSegmenter(now); } catch (_) { if (tasksDelegate === "GPU") switchToCpu(false); else dropTasksSegmenter(); }
      }
      return;
    }
    // 2b. legacy model in the background, never more than one request at a time
    if (segReady && seg && !segBusy) {
      segBusy = true;
      segSentAt = now;
      Promise.resolve().then(() => seg.send({ image: srcVideo })).catch(() => {}).finally(() => { segBusy = false; });
    }
  }

  function stop() {
    if (timerId) { clearInterval(timerId); timerId = null; }
    pairFront = pairBack = pairBackCtx = lastPairFrame = null; pairOn = false;  // free ~7 MB of frame copies
    if (outStream) { outStream.getTracks().forEach((t) => t.stop()); outStream = null; }
    if (srcVideo) { srcVideo.srcObject = null; }
  }

  async function apply(rawStream, presetId) {
    mode = presetId || "none";
    stop();
    if (mode === "none" || !rawStream || !rawStream.getVideoTracks().length) {
      return rawStream ? rawStream.getVideoTracks()[0] || null : null;
    }
    if (tasksFailed) ensureMediaPipe(); else ensureTasksSegmenter();
    const preset = PRESETS.find((p) => p.id === mode) || PRESETS[0];
    if (preset.kind === "image") {
      bgImg = await loadImage(preset.src);
    } else if (preset.kind === "custom" && customDataUrl) {
      bgImg = await loadImage(customDataUrl);
    } else {
      bgImg = null;
    }
    lastMask = null;  // a new camera or background starts clean
    lastPairFrame = null;
    maskChannel = null;
    prevConf = null;
    if (!srcVideo) {
      srcVideo = document.createElement("video");
      srcVideo.muted = true;
      srcVideo.playsInline = true;
    }
    const settings = rawStream.getVideoTracks()[0].getSettings();
    // Keep full native HD sharpness (up to 1280x720) so face and background text never look fuzzy
    const w = Math.min(1280, Math.max(640, settings.width || 1280));
    const h = Math.min(720, Math.max(360, settings.height || 720));
    if (!canvas) {
      canvas = document.createElement("canvas");
      ctx = canvas.getContext("2d");
      maskCanvas = document.createElement("canvas");
      maskCtx = maskCanvas.getContext("2d");
    }
    canvas.width = maskCanvas.width = w;
    canvas.height = maskCanvas.height = h;
    rebuildBgCache(w, h);
    srcVideo.srcObject = new MediaStream([rawStream.getVideoTracks()[0]]);
    try { await srcVideo.play(); } catch (_) {}
    outStream = canvas.captureStream(24);
    tick();
    timerId = setInterval(tick, 42);
    return outStream.getVideoTracks()[0] || null;
  }

  function setCustomImage(dataUrl) {
    customDataUrl = dataUrl;
    try { localStorage.setItem("meetings_vbg_custom", dataUrl); } catch (_) {}
  }

  return {
    PRESETS,
    apply,
    stop,
    setCustomImage,
    getMode: () => mode,
    hasCustom: () => Boolean(customDataUrl),
    _hardenedMaskForTest: hardenedMask,
    status: () => ({ engine: tasksSeg ? "tasks" : segReady ? "legacy" : tasksLoading || segLoading ? "loading" : "none",
                     tasksFailed, haveMask: Boolean(lastMask), maskAgeMs: lastMask ? Math.round(performance.now() - lastMaskAt) : null,
                     segCostMs: Math.round(segCostMs), segIntervalMs: Math.round(segInterval),
                     delegate: tasksDelegate, paired: pairedMode(),
                     videoReady: srcVideo ? srcVideo.readyState : -1, ticking: Boolean(timerId), lastSegAt: Math.round(lastSegAt) }),
  };
})();
