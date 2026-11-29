/**
 * Collaborative Zoom-Class Whiteboard Engine (normalized 0..1 coordinates, synced over WebSocket).
 * Supports Pen, Highlighter, Line, Arrow, Rectangle, Ellipse, Text, Eraser, Laser Pointer,
 * Undo, Clear Mine / Clear All, Light/Dark Board, PNG export, and Host/Co-Host drawing permissions.
 */
window.WhiteboardEngine = (() => {
  let canvas = null;
  let ctx = null;
  let sendFn = null;
  let canDrawFn = () => false;
  let strokes = [];
  let tool = "pen";
  let color = "#111827";
  let width = 3;
  let theme = "light";
  let transparent = false;
  let open = false;
  let allowAll = false;
  let drawing = false;
  let activeStroke = null;
  let lasers = new Map(); // peerId -> {x, y, name, ts}
  let laserRaf = null;
  let extraCanvas = null;
  let extraCtx = null;

  function uid() {
    return Math.random().toString(36).slice(2, 10) + Date.now().toString(36).slice(-4);
  }

  function init(canvasEl, sendWs, canDraw) {
    canvas = canvasEl;
    ctx = canvas.getContext("2d");
    sendFn = sendWs;
    canDrawFn = canDraw;

    const resize = () => {
      if (!canvas || !canvas.parentElement) return;
      const r = canvas.parentElement.getBoundingClientRect();
      const dpr = Math.min(2, window.devicePixelRatio || 1);
      const w = Math.max(320, Math.floor(r.width));
      const h = Math.max(200, Math.floor(r.height));
      if (canvas.width !== Math.floor(w * dpr) || canvas.height !== Math.floor(h * dpr)) {
        canvas.width = Math.floor(w * dpr);
        canvas.height = Math.floor(h * dpr);
        ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
        redraw();
      }
    };
    window.addEventListener("resize", resize);
    canvas._wbResize = resize;

    const getPos = (e) => {
      const rect = canvas.getBoundingClientRect();
      const cx = e.touches ? e.touches[0].clientX : e.clientX;
      const cy = e.touches ? e.touches[0].clientY : e.clientY;
      return [
        Math.max(0, Math.min(1, (cx - rect.left) / Math.max(1, rect.width))),
        Math.max(0, Math.min(1, (cy - rect.top) / Math.max(1, rect.height))),
      ];
    };

    const onDown = (e) => {
      if ((!open && !transparent) || !canDrawFn()) return;
      e.preventDefault();
      const [x, y] = getPos(e);
      if (tool === "laser") {
        sendFn({ type: "wb_laser", x, y });
        showLaser("_local", "", x, y);
        drawing = true;
        return;
      }
      if (tool === "eraser") {
        const hit = hitTestStroke(x, y);
        if (hit) {
          strokes = strokes.filter((s) => s.id !== hit.id);
          redraw();
          sendFn({ type: "wb_erase", id: hit.id });
        }
        drawing = true;
        return;
      }
      if (tool === "text") {
        const txt = window.prompt("Text:");
        if (txt && txt.trim()) {
          const st = { id: uid(), tool: "text", color, width, x1: x, y1: y, text: txt.trim().slice(0, 400) };
          strokes.push(st);
          redraw();
          sendFn({ type: "wb_stroke", stroke: st });
        }
        return;
      }
      drawing = true;
      if (tool === "pen" || tool === "highlighter") {
        activeStroke = { id: uid(), tool, color, width: tool === "highlighter" ? Math.max(14, width * 4) : width, points: [[x, y]] };
      } else {
        activeStroke = { id: uid(), tool, color, width, x1: x, y1: y, x2: x, y2: y };
      }
      redraw();
    };

    const onMove = (e) => {
      if (!drawing || (!open && !transparent)) return;
      e.preventDefault();
      const [x, y] = getPos(e);
      if (tool === "laser") {
        const now = performance.now();
        if (!canvas._lastLaser || now - canvas._lastLaser > 45) {
          canvas._lastLaser = now;
          sendFn({ type: "wb_laser", x, y });
        }
        showLaser("_local", "", x, y);
        return;
      }
      if (tool === "eraser") {
        const hit = hitTestStroke(x, y);
        if (hit) {
          strokes = strokes.filter((s) => s.id !== hit.id);
          redraw();
          sendFn({ type: "wb_erase", id: hit.id });
        }
        return;
      }
      if (!activeStroke) return;
      if (activeStroke.points) {
        const last = activeStroke.points[activeStroke.points.length - 1];
        if (Math.hypot(x - last[0], y - last[1]) > 0.0025 && activeStroke.points.length < 780) {
          activeStroke.points.push([x, y]);
          redraw();
        }
      } else {
        activeStroke.x2 = x;
        activeStroke.y2 = y;
        redraw();
      }
    };

    const onUp = () => {
      if (!drawing) return;
      drawing = false;
      if (activeStroke) {
        const st = activeStroke;
        activeStroke = null;
        strokes.push(st);
        redraw();
        sendFn({ type: "wb_stroke", stroke: st });
      }
    };

    canvas.addEventListener("pointerdown", onDown);
    window.addEventListener("pointermove", onMove);
    window.addEventListener("pointerup", onUp);
  }

  function hitTestStroke(nx, ny) {
    const thr = 0.025;
    for (let i = strokes.length - 1; i >= 0; i--) {
      const s = strokes[i];
      if (s.points) {
        for (const pt of s.points) {
          if (Math.hypot(pt[0] - nx, pt[1] - ny) < thr) return s;
        }
      } else if (s.tool === "text") {
        if (Math.abs(nx - s.x1) < 0.08 && Math.abs(ny - s.y1) < 0.04) return s;
      } else {
        const minX = Math.min(s.x1, s.x2) - thr, maxX = Math.max(s.x1, s.x2) + thr;
        const minY = Math.min(s.y1, s.y2) - thr, maxY = Math.max(s.y1, s.y2) + thr;
        if (nx >= minX && nx <= maxX && ny >= minY && ny <= maxY) return s;
      }
    }
    return null;
  }

  function drawOne(s, W, H) {
    ctx.save();
    ctx.lineCap = "round";
    ctx.lineJoin = "round";
    ctx.strokeStyle = s.color || "#111827";
    ctx.fillStyle = s.color || "#111827";
    ctx.lineWidth = s.width || 3;
    if (s.tool === "highlighter") ctx.globalAlpha = 0.32;

    if (s.points && s.points.length) {
      ctx.beginPath();
      ctx.moveTo(s.points[0][0] * W, s.points[0][1] * H);
      for (let i = 1; i < s.points.length; i++) ctx.lineTo(s.points[i][0] * W, s.points[i][1] * H);
      if (s.points.length === 1) ctx.lineTo(s.points[0][0] * W + 0.5, s.points[0][1] * H + 0.5);
      ctx.stroke();
    } else if (s.tool === "line") {
      ctx.beginPath();
      ctx.moveTo(s.x1 * W, s.y1 * H);
      ctx.lineTo(s.x2 * W, s.y2 * H);
      ctx.stroke();
    } else if (s.tool === "arrow") {
      const x1 = s.x1 * W, y1 = s.y1 * H, x2 = s.x2 * W, y2 = s.y2 * H;
      ctx.beginPath();
      ctx.moveTo(x1, y1);
      ctx.lineTo(x2, y2);
      ctx.stroke();
      const ang = Math.atan2(y2 - y1, x2 - x1);
      const head = 12 + (s.width || 3) * 1.5;
      ctx.beginPath();
      ctx.moveTo(x2, y2);
      ctx.lineTo(x2 - head * Math.cos(ang - 0.45), y2 - head * Math.sin(ang - 0.45));
      ctx.lineTo(x2 - head * Math.cos(ang + 0.45), y2 - head * Math.sin(ang + 0.45));
      ctx.closePath();
      ctx.fill();
    } else if (s.tool === "rect") {
      ctx.strokeRect(s.x1 * W, s.y1 * H, (s.x2 - s.x1) * W, (s.y2 - s.y1) * H);
    } else if (s.tool === "ellipse") {
      const cx = ((s.x1 + s.x2) / 2) * W, cy = ((s.y1 + s.y2) / 2) * H;
      const rx = Math.abs(s.x2 - s.x1) * W / 2, ry = Math.abs(s.y2 - s.y1) * H / 2;
      ctx.beginPath();
      ctx.ellipse(cx, cy, Math.max(1, rx), Math.max(1, ry), 0, 0, Math.PI * 2);
      ctx.stroke();
    } else if (s.tool === "text" && s.text) {
      const sz = Math.max(18, (s.width || 3) * 6);
      ctx.font = `600 ${sz}px "Segoe UI", system-ui, sans-serif`;
      ctx.fillText(s.text, s.x1 * W, s.y1 * H);
    }
    ctx.restore();
  }

  function drawTo(targetCanvas, targetCtx, isTransparent) {
    if (!targetCanvas || !targetCtx) return;
    const dpr = Math.min(2, window.devicePixelRatio || 1);
    const W = targetCanvas.width / dpr, H = targetCanvas.height / dpr;
    if (isTransparent) {
      targetCtx.clearRect(0, 0, W, H);
    } else {
      targetCtx.fillStyle = theme === "dark" ? "#111827" : "#fafaf9";
      targetCtx.fillRect(0, 0, W, H);
      targetCtx.fillStyle = theme === "dark" ? "rgba(255,255,255,.08)" : "rgba(15,23,42,.08)";
      for (let gx = 28; gx < W; gx += 28) {
        for (let gy = 28; gy < H; gy += 28) targetCtx.fillRect(gx, gy, 1.5, 1.5);
      }
    }
    const prevCtx = ctx;
    ctx = targetCtx;
    for (const s of strokes) drawOne(s, W, H);
    if (activeStroke) drawOne(activeStroke, W, H);
    const now = performance.now();
    let anyLaser = false;
    for (const [k, l] of [...lasers.entries()]) {
      const age = now - l.ts;
      if (age > 900) { lasers.delete(k); continue; }
      anyLaser = true;
      const alpha = Math.max(0, 1 - age / 900);
      ctx.save();
      ctx.globalAlpha = alpha;
      ctx.fillStyle = "rgba(239,68,68,0.32)";
      ctx.beginPath(); ctx.arc(l.x * W, l.y * H, 15, 0, Math.PI * 2); ctx.fill();
      ctx.fillStyle = "#ef4444";
      ctx.beginPath(); ctx.arc(l.x * W, l.y * H, 6, 0, Math.PI * 2); ctx.fill();
      if (l.name) {
        ctx.font = "600 12px Segoe UI, sans-serif";
        ctx.fillText(l.name, l.x * W + 12, l.y * H - 8);
      }
      ctx.restore();
    }
    ctx = prevCtx;
    if (anyLaser && !laserRaf) {
      laserRaf = requestAnimationFrame(() => { laserRaf = null; redraw(); });
    }
  }

  function redraw() {
    drawTo(canvas, ctx, false);
    if (extraCanvas && extraCtx && transparent) drawTo(extraCanvas, extraCtx, true);
  }

  function attachOverlay(overlayEl) {
    extraCanvas = overlayEl;
    extraCtx = overlayEl.getContext("2d");
    const resizeOv = () => {
      if (!extraCanvas || !extraCanvas.parentElement) return;
      const r = extraCanvas.parentElement.getBoundingClientRect();
      const dpr = Math.min(2, window.devicePixelRatio || 1);
      const w = Math.max(320, Math.floor(r.width));
      const h = Math.max(200, Math.floor(r.height));
      if (extraCanvas.width !== Math.floor(w * dpr) || extraCanvas.height !== Math.floor(h * dpr)) {
        extraCanvas.width = Math.floor(w * dpr);
        extraCanvas.height = Math.floor(h * dpr);
        extraCtx.setTransform(dpr, 0, 0, dpr, 0, 0);
        redraw();
      }
    };
    window.addEventListener("resize", resizeOv);
    extraCanvas._ovResize = resizeOv;
    const getPos = (e) => {
      const rect = extraCanvas.getBoundingClientRect();
      return [
        Math.max(0, Math.min(1, (e.clientX - rect.left) / Math.max(1, rect.width))),
        Math.max(0, Math.min(1, (e.clientY - rect.top) / Math.max(1, rect.height))),
      ];
    };
    extraCanvas.addEventListener("pointerdown", (e) => {
      if (!transparent || !canDrawFn()) return;
      e.preventDefault();
      const [x, y] = getPos(e);
      if (tool === "laser") { sendFn({ type: "wb_laser", x, y }); showLaser("_local", "", x, y); drawing = true; return; }
      if (tool === "eraser") {
        const hit = hitTestStroke(x, y);
        if (hit) { strokes = strokes.filter((s) => s.id !== hit.id); redraw(); sendFn({ type: "wb_erase", id: hit.id }); }
        drawing = true; return;
      }
      if (tool === "text") {
        const txt = window.prompt("Text:");
        if (txt && txt.trim()) {
          const st = { id: uid(), tool: "text", color, width, x1: x, y1: y, text: txt.trim().slice(0, 400) };
          strokes.push(st); redraw(); sendFn({ type: "wb_stroke", stroke: st });
        }
        return;
      }
      drawing = true;
      activeStroke = (tool === "pen" || tool === "highlighter")
        ? { id: uid(), tool, color, width: tool === "highlighter" ? Math.max(14, width * 4) : width, points: [[x, y]] }
        : { id: uid(), tool, color, width, x1: x, y1: y, x2: x, y2: y };
      redraw();
    });
  }

  function showLaser(peerId, name, x, y) {
    lasers.set(peerId, { x, y, name, ts: performance.now() });
    redraw();
  }

  function applyState(st) {
    if (!st) return;
    open = Boolean(st.open);
    allowAll = Boolean(st.allowAll);
    theme = st.theme === "dark" ? "dark" : "light";
    if (Array.isArray(st.strokes)) strokes = st.strokes.slice();
    if (open && canvas?._wbResize) requestAnimationFrame(() => { canvas._wbResize(); redraw(); });
    else redraw();
  }

  function pushRemoteStroke(s) {
    if (!s || !s.id) return;
    if (!strokes.some((x) => x.id === s.id)) strokes.push(s);
    redraw();
  }

  function downloadPng() {
    if (!canvas) return;
    const a = document.createElement("a");
    a.href = canvas.toDataURL("image/png");
    a.download = `whiteboard-${Date.now()}.png`;
    a.click();
  }

  return {
    init,
    attachOverlay,
    applyState,
    pushRemoteStroke,
    showLaser,
    redraw,
    downloadPng,
    setOverlayActive: (on) => {
      transparent = Boolean(on);
      if (transparent && extraCanvas?._ovResize) requestAnimationFrame(() => { extraCanvas._ovResize(); redraw(); });
      else redraw();
    },
    isOverlayActive: () => transparent,
    resize: () => { canvas?._wbResize?.(); extraCanvas?._ovResize?.(); },
    setTool: (t) => { tool = t; },
    setColor: (c) => { color = c; },
    setWidth: (w) => { width = Number(w) || 3; },
    getCanvas: () => canvas,
    getOverlayCanvas: () => extraCanvas,
    isOpen: () => open,
    isAllowAll: () => allowAll,
    getTheme: () => theme,
  };
})();
