// Composite broadcast canvas renderer, shared dynamic audio mixer, and Worker-backed frame pump.
// Used by static/app.js for Go Live (RTMP) and Local/iVoox Recording; also exported for Node unit tests.
(function (root, factory) {
  const api = factory();
  if (typeof module === "object" && module.exports) module.exports = api;
  if (root) root.BroadcastComp = api;
})(typeof window !== "undefined" ? window : globalThis, function () {
  "use strict";

  const HEBREW_RE = /[\u0590-\u05FF]/;

  function isSameOriginUrl(url, pageOrigin) {
    const u = String(url || "").trim();
    if (!u) return false;
    if (u.startsWith("/") && !u.startsWith("//")) return true;
    if (u.startsWith("data:") || u.startsWith("blob:")) return true;
    const orig = pageOrigin || (typeof location !== "undefined" && location.origin) || "";
    if (!orig) return false;
    try {
      return new URL(u, orig).origin === orig;
    } catch (_) {
      return false;
    }
  }

  function drawRoundedRect(ctx, x, y, w, h, r) {
    const rad = Math.max(0, Math.min(r, w / 2, h / 2));
    ctx.beginPath();
    if (typeof ctx.roundRect === "function") {
      ctx.roundRect(x, y, w, h, rad);
    } else {
      ctx.moveTo(x + rad, y);
      ctx.lineTo(x + w - rad, y);
      ctx.quadraticCurveTo(x + w, y, x + w, y + rad);
      ctx.lineTo(x + w, y + h - rad);
      ctx.quadraticCurveTo(x + w, y + h, x + w - rad, y + h);
      ctx.lineTo(x + rad, y + h);
      ctx.quadraticCurveTo(x, y + h, x, y + h - rad);
      ctx.lineTo(x, y + rad);
      ctx.quadraticCurveTo(x, y, x + rad, y);
      ctx.closePath();
    }
  }

  function wrapLines(ctx, text, maxWidth) {
    const raw = String(text || "").replace(/\r\n/g, "\n");
    if (!raw.trim()) return [];
    const out = [];
    const paras = raw.split("\n");
    for (const para of paras) {
      if (!para.trim()) {
        out.push("");
        continue;
      }
      const words = para.trim().split(/\s+/);
      let line = "";
      for (const word of words) {
        const test = line ? `${line} ${word}` : word;
        if (ctx.measureText(test).width <= maxWidth || !line) {
          line = test;
        } else {
          out.push(line);
          line = word;
        }
      }
      if (line) out.push(line);
    }
    return out;
  }

  function drawAspectFit(ctx, img, srcW, srcH, boxX, boxY, boxW, boxH) {
    const vr = srcW / Math.max(1, srcH);
    const cr = boxW / Math.max(1, boxH);
    let dw = boxW, dh = boxH, dx = boxX, dy = boxY;
    if (vr > cr) {
      dh = boxW / vr;
      dy = boxY + (boxH - dh) / 2;
    } else {
      dw = boxH * vr;
      dx = boxX + (boxW - dw) / 2;
    }
    ctx.drawImage(img, dx, dy, dw, dh);
    return { dx, dy, dw, dh };
  }

  function drawTopSpeakerStrip(ctx, canvasWidth, vids) {
    if (!vids || !vids.length) return 0;
    const show = vids.slice(0, 4);
    const tw = 216, th = 120, gap = 8;
    const totalW = show.length * tw + (show.length - 1) * gap;
    let sx = Math.max(8, (canvasWidth - totalW) / 2);
    for (const v of show) {
      ctx.drawImage(v, sx, 6, tw, th);
      sx += tw + gap;
    }
    return 132;
  }

  function drawCameraStage(ctx, w, h, vids, fallbackTitle) {
    if (!vids || vids.length === 0) {
      ctx.save();
      ctx.fillStyle = "#f3f6fb";
      ctx.font = "bold 38px Segoe UI, sans-serif";
      ctx.textAlign = "center";
      ctx.textBaseline = "middle";
      ctx.fillText(fallbackTitle || "", w / 2, h / 2);
      ctx.restore();
      return;
    }
    const cols = Math.ceil(Math.sqrt(vids.length));
    const rows = Math.ceil(vids.length / cols);
    const cw = w / cols;
    const ch = h / rows;
    vids.forEach((v, idx) => {
      const c = idx % cols, r = Math.floor(idx / cols);
      ctx.drawImage(v, c * cw + 4, r * ch + 4, cw - 8, ch - 8);
    });
  }

  function isLowerThirdSlide(slide) {
    if (!slide || slide.kind === "image") return false;
    const style = String(slide.style || "");
    if (style !== "bible" && style !== "song") return false;
    const title = String(slide.title || "").trim();
    const body = String(slide.body || "").trim();
    const footer = String(slide.footer || "").trim();
    return Boolean(title || body || footer);
  }

  // Lower-third broadcast bar for Bible verses & song lyrics (keeps live speaker visible above per PROYECTOR_SPEC)
  function drawLowerThirdSlide(ctx, slide, canvasW, canvasH) {
    const title = String(slide.title || "").trim();
    const body = String(slide.body || "").trim();
    const footer = String(slide.footer || "").trim();
    const style = String(slide.style || "");

    ctx.save();
    const boxW = Math.min(1180, Math.round(canvasW * 0.92));
    const padX = 34;
    const padY = 18;
    const innerW = boxW - padX * 2;
    const maxBoxH = Math.round(canvasH * 0.42);

    let titleSize = style === "song" ? 20 : 26;
    let bodySize = style === "song" ? 31 : 27;
    const footerSize = 16;
    const footerH = footer ? 24 : 0;
    const titleFam = 'Segoe UI, "Noto Sans", sans-serif';
    const bodyFam = style === "song" ? 'Segoe UI, "Noto Sans", sans-serif' : 'Georgia, "Noto Serif", serif';

    let tLines = [], bLines = [], tLH = 0, bLH = 0, gap = 0, boxH = 0;
    for (let scale = 1.0; scale >= 0.55; scale -= 0.08) {
      const ts = Math.max(15, Math.round(titleSize * scale));
      const bs = Math.max(16, Math.round(bodySize * scale));
      tLH = Math.round(ts * 1.24);
      bLH = Math.round(bs * 1.38);
      gap = (title && body) ? 8 : 0;
      ctx.font = `800 ${ts}px ${titleFam}`;
      tLines = title ? wrapLines(ctx, title, innerW) : [];
      ctx.font = `${style === "song" ? "700 " : ""}${bs}px ${bodyFam}`;
      bLines = body ? wrapLines(ctx, body, innerW) : [];
      const needed = padY * 2 + tLines.length * tLH + gap + bLines.length * bLH + (footer ? footerH + 8 : 0);
      if (needed <= maxBoxH || scale <= 0.6) {
        titleSize = ts;
        bodySize = bs;
        boxH = Math.min(maxBoxH, Math.max(108, needed));
        break;
      }
    }

    const boxX = Math.round((canvasW - boxW) / 2);
    const boxY = Math.max(12, canvasH - boxH - 16);

    ctx.fillStyle = "rgba(12, 12, 16, 0.90)";
    drawRoundedRect(ctx, boxX, boxY, boxW, boxH, 12);
    ctx.fill();
    ctx.strokeStyle = "rgba(253, 224, 71, 0.65)";
    ctx.lineWidth = 2;
    ctx.stroke();

    ctx.beginPath();
    ctx.rect(boxX + 6, boxY + 6, boxW - 12, boxH - 12);
    ctx.clip();

    const align = style === "song" ? "center" : "left";
    const textX = align === "center" ? boxX + boxW / 2 : boxX + padX;
    let curY = boxY + padY;
    ctx.textAlign = align;
    ctx.textBaseline = "top";

    if (tLines.length) {
      ctx.font = `800 ${titleSize}px ${titleFam}`;
      ctx.fillStyle = style === "song" ? "rgba(253, 224, 71, 0.85)" : "#fde047";
      for (const ln of tLines) {
        if ("direction" in ctx) ctx.direction = HEBREW_RE.test(ln) ? "rtl" : "ltr";
        ctx.fillText(ln, textX, curY);
        curY += tLH;
      }
      curY += gap;
    }

    const bodyBottomLimit = boxY + boxH - padY - (footer ? footerH + 4 : 0);
    if (bLines.length) {
      ctx.font = `${style === "song" ? "700 " : ""}${bodySize}px ${bodyFam}`;
      ctx.fillStyle = style === "song" ? "#ffffff" : "#fef08a";
      for (const ln of bLines) {
        if (curY + bLH > bodyBottomLimit) break;
        if (ln) {
          if ("direction" in ctx) ctx.direction = HEBREW_RE.test(ln) ? "rtl" : "ltr";
          ctx.fillText(ln, textX, curY);
        }
        curY += bLH;
      }
    }

    if (footer) {
      ctx.font = `700 ${footerSize}px ${titleFam}`;
      ctx.fillStyle = "rgba(255, 255, 255, 0.80)";
      ctx.textAlign = "right";
      ctx.textBaseline = "bottom";
      if ("direction" in ctx) ctx.direction = "ltr";
      ctx.fillText(footer.slice(0, 100), boxX + boxW - padX, boxY + boxH - 10);
    }

    ctx.restore();
    return { boxY, boxH };
  }

  function drawActiveSlide(ctx, slide, slideImgEl, boxX, boxY, boxW, boxH, pageOrigin) {
    if (!slide) return;
    ctx.save();
    ctx.beginPath();
    ctx.rect(boxX, boxY, boxW, boxH);
    ctx.clip();

    if (slide.kind === "image") {
      ctx.fillStyle = "#0c0c0e";
      ctx.fillRect(boxX, boxY, boxW, boxH);
      const natW = slideImgEl && (slideImgEl.naturalWidth || slideImgEl.width || 0);
      const natH = slideImgEl && (slideImgEl.naturalHeight || slideImgEl.height || 0);
      const imgUrl = (slideImgEl && (slideImgEl.currentSrc || slideImgEl.src)) || slide.url || "";
      const safeOrigin = isSameOriginUrl(imgUrl, pageOrigin);
      const loaded = Boolean(slideImgEl && (slideImgEl.complete !== false) && natW > 0 && natH > 0 && safeOrigin);
      if (loaded) {
        drawAspectFit(ctx, slideImgEl, natW, natH, boxX + 10, boxY + 10, boxW - 20, boxH - 20);
      } else if (slide.title) {
        ctx.fillStyle = "#fde047";
        ctx.font = "bold 28px Segoe UI, sans-serif";
        ctx.textAlign = "center";
        ctx.textBaseline = "middle";
        ctx.fillText(String(slide.title).slice(0, 80), boxX + boxW / 2, boxY + boxH / 2);
      }
      ctx.restore();
      return;
    }

    const title = String(slide.title || "").trim();
    const body = String(slide.body || "").trim();
    const footer = String(slide.footer || "").trim();

    // Intentional black screen (B key in Proyector sends empty text slide)
    if (!title && !body && !footer) {
      ctx.fillStyle = "#000000";
      ctx.fillRect(boxX, boxY, boxW, boxH);
      ctx.restore();
      return;
    }

    // Full-frame card background matching .slide-text-card
    const padOuter = 12;
    const cardX = boxX + padOuter;
    const cardY = boxY + padOuter;
    const cardW = Math.max(40, boxW - padOuter * 2);
    const cardH = Math.max(40, boxH - padOuter * 2);

    let bgStyle = "#141210";
    if (typeof ctx.createRadialGradient === "function") {
      const g = ctx.createRadialGradient(cardX + cardW / 2, cardY, 20, cardX + cardW / 2, cardY + cardH * 0.6, Math.max(cardW, cardH));
      g.addColorStop(0, "#1f1b15");
      g.addColorStop(1, "#0a0a0c");
      bgStyle = g;
    }
    ctx.fillStyle = bgStyle;
    drawRoundedRect(ctx, cardX, cardY, cardW, cardH, 10);
    ctx.fill();

    const style = String(slide.style || "");
    const padX = 48;
    const padY = 26;
    const contentW = Math.max(120, cardW - padX * 2);
    const footerH = footer ? 42 : 0;
    const availH = Math.max(60, cardH - padY * 2 - (footer ? footerH + 16 : 0));

    let titleSize = style === "greek" ? 52 : 34;
    let bodySize = style === "greek" ? 24 : 26;
    const titleColor = "#fde047";
    const bodyColor = "#fef08a";
    const titleFontFam = style === "greek" ? '"Noto Serif", "SBL Greek", "Ezra SIL", Georgia, serif' : 'Segoe UI, "Noto Sans", sans-serif';
    const bodyFontFam = 'Georgia, "Noto Serif", serif';
    const align = style === "greek" ? "center" : "left";

    let titleLines = [], bodyLines = [], tLH = 0, bLH = 0, gapTB = 0;
    for (let scale = 1.0; scale >= 0.5; scale -= 0.08) {
      const ts = Math.max(16, Math.round(titleSize * scale));
      const bs = Math.max(15, Math.round(bodySize * scale));
      tLH = Math.round(ts * 1.24);
      bLH = Math.round(bs * 1.48);
      gapTB = (title && body) ? Math.round(16 * scale) : 0;
      if (title) {
        ctx.font = `800 ${ts}px ${titleFontFam}`;
        titleLines = wrapLines(ctx, title, contentW);
      } else {
        titleLines = [];
      }
      if (body) {
        ctx.font = `${bs}px ${bodyFontFam}`;
        bodyLines = wrapLines(ctx, body, contentW);
      } else {
        bodyLines = [];
      }
      if (titleLines.length * tLH + gapTB + bodyLines.length * bLH <= availH || scale <= 0.54) {
        titleSize = ts;
        bodySize = bs;
        break;
      }
    }

    const totalTextH = titleLines.length * tLH + gapTB + bodyLines.length * bLH;
    let curY = cardY + padY + Math.max(0, (availH - totalTextH) / 2);
    const textX = align === "center" ? cardX + cardW / 2 : cardX + padX;
    ctx.textAlign = align;
    ctx.textBaseline = "top";

    if (titleLines.length) {
      ctx.font = `800 ${titleSize}px ${titleFontFam}`;
      ctx.fillStyle = titleColor;
      for (const ln of titleLines) {
        if ("direction" in ctx) ctx.direction = HEBREW_RE.test(ln) ? "rtl" : "ltr";
        ctx.fillText(ln, textX, curY);
        curY += tLH;
      }
      curY += gapTB;
    }

    if (bodyLines.length) {
      ctx.font = `${bodySize}px ${bodyFontFam}`;
      ctx.fillStyle = bodyColor;
      for (const ln of bodyLines) {
        if (curY + bLH > cardY + cardH - padY - (footer ? footerH + 8 : 0)) break;
        if (ln) {
          if ("direction" in ctx) ctx.direction = HEBREW_RE.test(ln) ? "rtl" : "ltr";
          ctx.fillText(ln, textX, curY);
        }
        curY += bLH;
      }
    }

    if (footer) {
      const fY = cardY + cardH - padY - footerH;
      ctx.fillStyle = "rgba(0, 0, 0, 0.75)";
      drawRoundedRect(ctx, cardX + padX, fY, contentW, footerH, 8);
      ctx.fill();
      ctx.fillStyle = "#ffffff";
      ctx.font = "700 18px Segoe UI, sans-serif";
      ctx.textAlign = "center";
      ctx.textBaseline = "middle";
      if ("direction" in ctx) ctx.direction = "ltr";
      ctx.fillText(footer.slice(0, 120), cardX + cardW / 2, fY + footerH / 2);
    }

    ctx.restore();
  }

  function drawTextOverlay(ctx, ov, canvasW, canvasH, bottomOffset) {
    if (!ov || ov.mode === "off") return;
    const title = String(ov.title || "").trim();
    const body = String(ov.body || "").trim();
    if (!title && !body) return;

    ctx.save();
    const isFull = ov.mode === "fullscreen";
    const boxW = Math.min(isFull ? 1080 : 1120, Math.round(canvasW * 0.88));
    const padX = isFull ? 36 : 26;
    const padY = isFull ? 26 : 14;
    const innerW = boxW - padX * 2;

    const tSize = isFull ? 32 : 26;
    const bSize = isFull ? 24 : 20;
    const tLH = Math.round(tSize * 1.25);
    const bLH = Math.round(bSize * 1.38);

    ctx.font = `800 ${tSize}px Segoe UI, sans-serif`;
    const tLines = title ? wrapLines(ctx, title, innerW) : [];
    ctx.font = `400 ${bSize}px Segoe UI, sans-serif`;
    const bLines = body ? wrapLines(ctx, body, innerW) : [];

    const gap = (tLines.length && bLines.length) ? 8 : 0;
    const maxBoxH = Math.round(canvasH * (isFull ? 0.75 : 0.34));
    const neededH = padY * 2 + tLines.length * tLH + gap + bLines.length * bLH;
    const boxH = Math.min(maxBoxH, neededH);
    const boxX = Math.round((canvasW - boxW) / 2);
    const extraBottom = bottomOffset ? bottomOffset + 10 : 0;
    const boxY = isFull ? Math.round((canvasH - boxH) / 2) : Math.max(12, canvasH - boxH - 18 - extraBottom);

    ctx.fillStyle = "rgba(0, 0, 0, 0.85)";
    drawRoundedRect(ctx, boxX, boxY, boxW, boxH, 10);
    ctx.fill();
    ctx.strokeStyle = "rgba(253, 224, 71, 0.55)";
    ctx.lineWidth = 1.5;
    ctx.stroke();

    ctx.beginPath();
    ctx.rect(boxX + 4, boxY + 4, boxW - 8, boxH - 8);
    ctx.clip();

    let curY = boxY + padY;
    const cx = boxX + boxW / 2;
    ctx.textAlign = "center";
    ctx.textBaseline = "top";

    if (tLines.length) {
      ctx.font = `800 ${tSize}px Segoe UI, sans-serif`;
      ctx.fillStyle = "#fde047";
      for (const ln of tLines) {
        if (curY + tLH > boxY + boxH - 6) break;
        ctx.fillText(ln, cx, curY);
        curY += tLH;
      }
      curY += gap;
    }

    if (bLines.length) {
      ctx.font = `400 ${bSize}px Segoe UI, sans-serif`;
      ctx.fillStyle = "#fef9c3";
      for (const ln of bLines) {
        if (curY + bLH > boxY + boxH - 6) break;
        if (ln) ctx.fillText(ln, cx, curY);
        curY += bLH;
      }
    }

    ctx.restore();
  }

  function drawCompositeFrame(ctx, canvas, env) {
    const w = canvas.width;
    const h = canvas.height;
    ctx.fillStyle = "#0d0d0f";
    ctx.fillRect(0, 0, w, h);

    const vids = env.vids || [];
    const scrVid = env.scrVid || null;
    const scrStageVisible = Boolean(env.scrStageVisible && scrVid && scrVid.videoWidth > 0);
    const wbCanvas = env.wbOpen ? env.wbCanvas : null;
    const slide = env.activeSlide || null;
    const slideLowerThird = Boolean(slide && !scrStageVisible && !wbCanvas && isLowerThirdSlide(slide));
    const slideFullFrame = Boolean(slide && !scrStageVisible && !wbCanvas && !slideLowerThird);

    let lowerThirdUsedH = 0;

    if (scrStageVisible || wbCanvas || slideFullFrame) {
      const topH = drawTopSpeakerStrip(ctx, w, vids);
      const mainY = topH;
      const mainH = h - mainY;
      if (scrStageVisible) {
        const fit = drawAspectFit(ctx, scrVid, scrVid.videoWidth, scrVid.videoHeight, 0, mainY, w, mainH);
        if (env.wbOverlayActive && env.wbOverlayCanvas) {
          ctx.drawImage(env.wbOverlayCanvas, fit.dx, fit.dy, fit.dw, fit.dh);
        }
      } else if (wbCanvas) {
        ctx.drawImage(wbCanvas, 0, mainY, w, mainH);
      } else {
        drawActiveSlide(ctx, slide, env.slideImgEl, 0, mainY, w, mainH, env.pageOrigin);
      }
    } else {
      // Live cameras (or room title fallback), with bible/song lower-third drawn cleanly on top
      drawCameraStage(ctx, w, h, vids, env.fallbackTitle);
      if (slideLowerThird) {
        const res = drawLowerThirdSlide(ctx, slide, w, h);
        lowerThirdUsedH = res.boxH + 16;
      }
    }

    // Draw stage text overlay (lower_third / fullscreen) on top of whichever stage is active
    if (env.textOverlay && env.textOverlay.mode !== "off") {
      drawTextOverlay(ctx, env.textOverlay, w, h, lowerThirdUsedH);
    }
  }

  function createAudioMixer(AudioCtxCtor, MediaStreamCtor) {
    const Ctor = AudioCtxCtor || (typeof window !== "undefined" && (window.AudioContext || window.webkitAudioContext));
    const MSCtor = MediaStreamCtor || (typeof MediaStream !== "undefined" ? MediaStream : null);
    if (!Ctor || !MSCtor) return null;

    const actx = new Ctor();
    const dest = actx.createMediaStreamDestination();
    const mixed = new Map(); // trackId -> { track, source }
    let osc = null;
    let closed = false;

    try {
      // Subtle silent oscillator so the output audio track is always alive for ffmpeg AAC/MP3
      osc = actx.createOscillator();
      const gain = actx.createGain();
      gain.gain.value = 0.00001;
      osc.connect(gain);
      gain.connect(dest);
      osc.start();
    } catch (_) {
      osc = null;
    }

    function detach(tid) {
      const entry = mixed.get(tid);
      if (!entry) return;
      try { entry.source.disconnect(); } catch (_) {}
      mixed.delete(tid);
    }

    function syncStreams(streams) {
      if (closed) return 0;
      if (actx.state === "suspended" && typeof actx.resume === "function") {
        try { const p = actx.resume(); if (p && typeof p.catch === "function") p.catch(() => {}); } catch (_) {}
      }
      const activeIds = new Set();
      for (const ms of (streams || [])) {
        if (!ms || typeof ms.getAudioTracks !== "function") continue;
        const tracks = ms.getAudioTracks();
        for (const t of tracks) {
          if (!t || t.readyState === "ended") continue;
          const tid = t.id || `anon_${mixed.size}`;
          activeIds.add(tid);
          if (!mixed.has(tid)) {
            try {
              const src = actx.createMediaStreamSource(new MSCtor([t]));
              src.connect(dest);
              mixed.set(tid, { track: t, source: src });
              if (typeof t.addEventListener === "function") {
                t.addEventListener("ended", () => detach(tid), { once: true });
              }
            } catch (_) {}
          }
        }
      }
      for (const [tid, entry] of [...mixed.entries()]) {
        if (!activeIds.has(tid) || (entry.track && entry.track.readyState === "ended")) {
          detach(tid);
        }
      }
      return mixed.size;
    }

    function close() {
      if (closed) return;
      closed = true;
      for (const tid of [...mixed.keys()]) detach(tid);
      if (osc) { try { osc.stop(); osc.disconnect(); } catch (_) {} osc = null; }
      if (typeof actx.close === "function") {
        try { const p = actx.close(); if (p && typeof p.catch === "function") p.catch(() => {}); } catch (_) {}
      }
    }

    return {
      actx,
      dest,
      getStream: () => dest.stream,
      getMixedTrackIds: () => [...mixed.keys()],
      isClosed: () => closed,
      syncStreams,
      close,
    };
  }

  function createBlobTickerWorker(intervalMs, onTick, WorkerCtor, BlobCtor, UrlObj) {
    const W = WorkerCtor || (typeof Worker !== "undefined" ? Worker : null);
    const B = BlobCtor || (typeof Blob !== "undefined" ? Blob : null);
    const U = UrlObj || (typeof URL !== "undefined" ? URL : null);
    if (!W || !B || !U || typeof U.createObjectURL !== "function") return null;
    const ms = Math.max(16, Math.round(intervalMs || 40));
    const code = `let t=setInterval(()=>postMessage(0),${ms});onmessage=()=>{clearInterval(t);close();};`;
    let url = null;
    try {
      url = U.createObjectURL(new B([code], { type: "application/javascript" }));
      const worker = new W(url);
      worker.onmessage = () => onTick();
      return {
        stop() {
          try { worker.postMessage("stop"); } catch (_) {}
          try { worker.terminate(); } catch (_) {}
          if (url && typeof U.revokeObjectURL === "function") {
            try { U.revokeObjectURL(url); } catch (_) {}
          }
          url = null;
        },
      };
    } catch (_) {
      if (url && typeof U.revokeObjectURL === "function") {
        try { U.revokeObjectURL(url); } catch (_) {}
      }
      return null;
    }
  }

  function createBroadcastPump(opts) {
    const isActive = opts.isActive;
    const drawFrame = opts.drawFrame;
    const onAudioSync = opts.onAudioSync || null;
    const intervalMs = opts.intervalMs || 40;
    const minDrawGapMs = opts.minDrawGapMs != null ? opts.minDrawGapMs : 25;
    const audioSyncGapMs = opts.audioSyncGapMs || 500;
    const setInt = opts.setIntervalFn || setInterval;
    const clrInt = opts.clearIntervalFn || clearInterval;
    const raf = opts.rafFn || (typeof requestAnimationFrame === "function" ? requestAnimationFrame : null);
    const cRaf = opts.cancelRafFn || (typeof cancelAnimationFrame === "function" ? cancelAnimationFrame : null);
    const nowFn = opts.nowFn || Date.now;
    const createWorker = opts.createWorkerFn !== undefined ? opts.createWorkerFn : createBlobTickerWorker;

    let workerHandle = null;
    let timerId = null;
    let rafId = null;
    let lastDraw = -Infinity;
    let lastAudioSync = -Infinity;

    function stop() {
      if (workerHandle) { workerHandle.stop(); workerHandle = null; }
      if (timerId != null) { clrInt(timerId); timerId = null; }
      if (rafId != null && cRaf) { cRaf(rafId); rafId = null; }
    }

    function tick(force) {
      if (!isActive()) {
        stop();
        return;
      }
      const now = nowFn();
      if (onAudioSync && (force || now - lastAudioSync >= audioSyncGapMs)) {
        lastAudioSync = now;
        try { onAudioSync(); } catch (_) {}
      }
      if (force || now - lastDraw >= minDrawGapMs) {
        lastDraw = now;
        drawFrame();
      }
    }

    function rafStep() {
      rafId = null;
      if (!isActive()) {
        stop();
        return;
      }
      tick(false);
      if (isActive() && raf) {
        rafId = raf(rafStep);
      }
    }

    function ensureStarted() {
      if (!isActive()) return;
      if (!workerHandle && timerId == null) {
        tick(true);
        if (createWorker) {
          workerHandle = createWorker(intervalMs, () => tick(false));
        }
        if (!workerHandle) {
          timerId = setInt(() => tick(false), intervalMs);
        }
      }
      if (rafId == null && raf) {
        rafId = raf(rafStep);
      }
    }

    return {
      ensureStarted,
      stop,
      isRunning: () => Boolean(workerHandle) || timerId != null || rafId != null,
      hasWorker: () => Boolean(workerHandle),
      hasInterval: () => timerId != null,
    };
  }

  return {
    isSameOriginUrl,
    isLowerThirdSlide,
    wrapLines,
    drawLowerThirdSlide,
    drawActiveSlide,
    drawTextOverlay,
    drawCompositeFrame,
    createAudioMixer,
    createBlobTickerWorker,
    createBroadcastPump,
  };
});
