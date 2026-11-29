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
  let customDataUrl = localStorage.getItem("meetings_vbg_custom") || "";
  let srcVideo = null;
  let canvas = null;
  let ctx = null;
  let maskCanvas = null;
  let maskCtx = null;
  let bgCache = null;
  let bgImg = null;
  let timerId = null;
  let outStream = null;
  let seg = null;
  let segBusy = false;
  let segReady = false;
  let segLoading = false;

  function loadImage(src) {
    return new Promise((resolve) => {
      const im = new Image();
      im.crossOrigin = "anonymous";
      im.onload = () => resolve(im);
      im.onerror = () => resolve(null);
      im.src = src;
    });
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

  function drawBackground(c, w, h, preset) {
    if (preset.kind === "blur") {
      c.save();
      c.filter = `blur(${preset.px || 12}px)`;
      c.drawImage(srcVideo, -12, -12, w + 24, h + 24);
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

  function onSegResults(results) {
    if (!ctx || !canvas || mode === "none") return;
    const w = canvas.width, h = canvas.height;
    const preset = PRESETS.find((p) => p.id === mode) || PRESETS[0];
    // 1. Cut out the FULL-RES crisp live camera frame (srcVideo, not downscaled results.image)
    //    using a lightly feathered segmentation mask so edges are smooth while face & text stay HD sharp.
    maskCtx.clearRect(0, 0, w, h);
    maskCtx.save();
    maskCtx.imageSmoothingEnabled = true;
    maskCtx.imageSmoothingQuality = "high";
    maskCtx.filter = "blur(1.5px)";
    maskCtx.drawImage(results.segmentationMask, 0, 0, w, h);
    maskCtx.filter = "none";
    maskCtx.globalCompositeOperation = "source-in";
    maskCtx.drawImage(srcVideo && srcVideo.readyState >= 2 ? srcVideo : results.image, 0, 0, w, h);
    maskCtx.restore();
    // 2. Paint sharp HD background on main canvas, then overlay crisp HD foreground
    ctx.clearRect(0, 0, w, h);
    ctx.imageSmoothingEnabled = true;
    ctx.imageSmoothingQuality = "high";
    drawBackground(ctx, w, h, preset);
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

  async function tick() {
    if (mode === "none" || !srcVideo) return;
    if (srcVideo.readyState >= 2) {
      if (segReady && seg && !segBusy) {
        segBusy = true;
        try { await seg.send({ image: srcVideo }); } catch (_) { fallbackFrame(); }
        segBusy = false;
      } else if (!segReady) {
        fallbackFrame();
      }
    }
  }

  function stop() {
    if (timerId) { clearInterval(timerId); timerId = null; }
    if (outStream) { outStream.getTracks().forEach((t) => t.stop()); outStream = null; }
    if (srcVideo) { srcVideo.srcObject = null; }
  }

  async function apply(rawStream, presetId) {
    mode = presetId || "none";
    stop();
    if (mode === "none" || !rawStream || !rawStream.getVideoTracks().length) {
      return rawStream ? rawStream.getVideoTracks()[0] || null : null;
    }
    ensureMediaPipe();
    const preset = PRESETS.find((p) => p.id === mode) || PRESETS[0];
    if (preset.kind === "image") {
      bgImg = await loadImage(preset.src);
    } else if (preset.kind === "custom" && customDataUrl) {
      bgImg = await loadImage(customDataUrl);
    } else {
      bgImg = null;
    }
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
  };
})();
