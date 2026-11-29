(() => {
  "use strict";

  const BRANDS = {
    bh: {
      id: "bh", lang: "es", crest: "BH",
      title: "Reuniones Bautistas Históricos",
      sub: "Videoconferencias, Cultos en Vivo y Estudios Bíblicos",
      defaultRoomTitle: "Reunión Bautista Histórica",
      icon: "/static/icon-bh-192.png",
      theme: "#0c1726",
    },
    alertness: {
      id: "alertness", lang: "en", crest: "A",
      title: "Alertness Meetings",
      sub: "HD Video Meetings, Recording & Live Broadcast Studio",
      defaultRoomTitle: "Alertness Meeting",
      icon: "/static/icon-alertness-192.png",
      theme: "#081320",
    },
  };

  const I18N = {
    es: {
      nav_home: "Inicio", nav_schedule: "Horarios y Reuniones", nav_recordings: "Grabaciones",
      nav_integrations: "En Vivo y Subidas", nav_download: "Descargar App",
      install_app_now: "Instalar App", phone_pc_apps: "Celular / PC",
      tile_new: "Nueva Reunión", tile_join: "Unirse", tile_schedule: "Programar", tile_golive: "Transmitir en Vivo",
      camera_off: "Cámara apagada", start_or_join: "Iniciar o Unirse a una Reunión",
      lbl_name: "Tu Nombre", lbl_room: "ID de Sala o Enlace (vacío = nueva)",
      lbl_title: "Tema de la Reunión", lbl_passcode: "Clave (opcional)",
      lbl_admission: "Ingreso de Invitados:", admit_direct: "Admitir Directo", admit_waiting: "Sala de Espera",
      btn_start_now: "Iniciar Reunión", btn_join_now: "Unirse",
      upcoming_fixed: "Horarios Fijos y Programados", btn_add_sched: "+ Programar",
      active_rooms_now: "Salas Activas Ahora",
      sched_form_title: "Programar Reunión o Horario Fijo Recurrente",
      sch_room_id: "Código Permanente de Sala", sch_recurrence: "Frecuencia",
      rec_weekly: "Horario Fijo Semanal", rec_daily: "Todos los Días", rec_monthly: "Mensual", rec_once: "Una Sola Fecha",
      sch_date: "Fecha", sch_days: "Días de la Semana", sch_time: "Hora", sch_duration: "Duración (min)",
      chk_waiting: "Activar Sala de Espera (desmarcado = Admitir Directo)",
      chk_autorec: "Grabar automáticamente al iniciar", sch_notes: "Notas / Descripción",
      btn_save_sched: "Guardar Horario", btn_clear: "Limpiar", saved_schedules: "Reuniones Programadas y Fijas",
      rec_heading: "Grabaciones y Publicación Automática",
      rec_sub: "Al detener una grabación se convierte automáticamente a MP4 HD (YouTube / Facebook) y MP3 192 kbps (iVoox).",
      ivoox_feed_lbl: "Feed RSS automático para iVoox:", copy_rss: "Copiar RSS",
      ivoox_help: "En iVoox -> Subir Podcast -> 'Importar desde RSS', pega esta URL una sola vez. Cada grabación MP3 aparecerá automáticamente en iVoox.",
      btn_save_settings: "Guardar Configuración",
      dl_heading: "Descargar Software de Reuniones — Celular y Computadora",
      dl_sub: "Cualquier persona que reciba tu enlace puede entrar en el navegador O instalar la app en Windows, Mac, Linux, Android o iPhone.",
      dl_phone_title: "App Android y iPhone / iPad", dl_phone_desc: "Instala directo en la pantalla de inicio como app de pantalla completa.",
      ios_tip: "iPhone / iPad Safari: toca Compartir (⬆️) → 'Agregar a inicio'.",
      dl_win_desc: "Crea un acceso directo en el Escritorio y abre la app sin pestañas de navegador.",
      dl_win_btn: "Descargar para Windows",
      dl_mac_desc: "Aplicación de escritorio en un clic para Mac.",
      dl_mac_btn: "Descargar para Mac",
      dl_linux_desc: "Lanzador de escritorio (.desktop) para Linux.",
      dl_linux_btn: "Descargar para Linux",
      waiting_title: "Sala de Espera", btn_leave: "Salir", rename_me: "Cambiar nombre",
      view_gallery: "Galería", view_speaker: "Orador",
      admit_all: "Admitir Todos", view_queue: "Ver", panel_people: "Participantes", panel_chat: "Chat",
      waiting_queue_title: "En Sala de Espera", copy_invite: "Copiar Invitación", mute_all: "Silenciar Todos",
      chat_to: "Para:", send: "Enviar",
      z_security: "Seguridad", z_people: "Participantes", z_chat: "Chat", z_share: "Compartir",
      z_wb: "Pizarra", z_record: "Grabar", z_pause: "Pausar", z_live: "En Vivo", z_vbg: "Fondo",
      z_react: "Reacciones", z_rename: "Renombrar", z_end: "Finalizar",
      stop_share_mod: "Detener Pantalla", wb_clear_mine: "Borrar Mío", wb_clear_all: "Borrar Todo",
      wb_save_png: "Guardar PNG", wb_close: "Cerrar", wb_readonly: "Solo lectura — Anfitrión y Coanfitriones pueden dibujar",
      reclaim_host: "Reclamar Anfitrión", save_chat: "Guardar Chat",
      lower_all_hands: "✋ Bajar Todas las Manos", clear_spotlight: "📌 Quitar Destacado para Todos",
      ask_unmute_title: "Solicitud de Micrófono", stay_muted: "Seguir Silenciado", unmute_now: "Activar Micrófono",
      cohost: "Coanfitrión",
      select_mic: "Seleccionar Micrófono", select_cam: "Seleccionar Cámara", choose_vbg: "Elegir Fondo Virtual…",
      raise_hand: "✋ Levantar Mano", end_for_all: "Finalizar para Todos", leave_meeting: "Salir de la Reunión",
      vbg_title: "Fondos Virtuales", vbg_upload: "+ Subir Imagen Propia", done: "Listo",
      live_modal_title: "Transmitir en Vivo — YouTube Live y Facebook Live",
      live_modal_sub: "Transmite en vivo simultáneamente por RTMP/RTMPS a YouTube, Facebook o servidor RTMP.",
      stop_live: "Detener Transmisión", start_live: "Iniciar Transmisión en Vivo",
      rename_title: "Cambiar Nombre de Participante", new_display_name: "Nuevo nombre visible",
      cancel: "Cancelar", save: "Guardar",
      mute: "Silenciar", unmute: "Activar Mic", stop_video: "Apagar Cám", start_video: "Abrir Cám",
      stop_share: "Dejar Comp.", stop_rec: "Detener Grab.", resume_rec: "Reanudar",
      everyone: "Todos", host: "Anfitrión", you: "Tú", no_rooms: "No hay salas activas ahora.",
      no_recs: "Todavía no hay grabaciones. Pulsa Grabar durante una reunión.",
      invite_banner: "Te invitaron a la reunión — únete aquí o instala la app en tu celular o computadora.",
      host_login_btn: "🔒 Anfitrión", host_logged_in: "✅ Anfitrión (Salir)",
      host_login_title: "Acceso de Anfitrión", host_login_pw: "Contraseña de Anfitrión",
      host_login_sub: "Ingresa la contraseña de anfitrión (MEETINGS_ADMIN_PASSWORD o .admin_secret) para iniciar salas, editar horarios, ver grabaciones o configurar transmisiones. Los invitados que entran con enlace no necesitan iniciar sesión.",
      sign_in: "Entrar",
      days_short: ["Dom", "Lun", "Mar", "Mié", "Jue", "Vie", "Sáb"],
    },
    en: {
      nav_home: "Home", nav_schedule: "Meetings", nav_recordings: "Recordings",
      nav_integrations: "Live & Uploads", nav_download: "Download App",
      install_app_now: "Install App", phone_pc_apps: "Phone / PC",
      tile_new: "New Meeting", tile_join: "Join", tile_schedule: "Schedule", tile_golive: "Go Live",
      camera_off: "Camera Off", start_or_join: "Start or Join a Meeting",
      lbl_name: "Your Name", lbl_room: "Meeting ID / Link (blank = new)",
      lbl_title: "Meeting Topic", lbl_passcode: "Passcode (optional)",
      lbl_admission: "Guest Admission:", admit_direct: "Admit Directly", admit_waiting: "Waiting Room",
      btn_start_now: "Start Meeting", btn_join_now: "Join",
      upcoming_fixed: "Upcoming & Fixed Schedule", btn_add_sched: "+ Schedule",
      active_rooms_now: "Active Rooms Right Now",
      sched_form_title: "Schedule a Meeting or Recurring Fixed Room",
      sch_room_id: "Permanent Room Code", sch_recurrence: "Schedule Type",
      rec_weekly: "Fixed Weekly Schedule", rec_daily: "Every Day", rec_monthly: "Monthly", rec_once: "One-Time Date",
      sch_date: "Date", sch_days: "Days of the Week", sch_time: "Start Time", sch_duration: "Duration (min)",
      chk_waiting: "Enable Waiting Room (unchecked = Admit Directly)",
      chk_autorec: "Auto-record meeting when host starts", sch_notes: "Notes / Description",
      btn_save_sched: "Save Schedule", btn_clear: "Clear", saved_schedules: "Saved & Recurring Schedules",
      rec_heading: "Meeting Recordings & Automatic Publishing",
      rec_sub: "Stopped recordings are converted automatically into HD MP4 (YouTube / Facebook) and 192 kbps MP3 (iVoox Podcast).",
      ivoox_feed_lbl: "Live iVoox Podcast RSS Feed:", copy_rss: "Copy RSS URL",
      ivoox_help: "In iVoox Creator Studio -> Upload Podcast -> 'Import via RSS', paste this URL once. Every MP3 recording appears automatically.",
      btn_save_settings: "Save Settings",
      dl_heading: "Download Meeting Software — Phone & Computer",
      dl_sub: "Anyone you send a meeting link to can join in their browser OR install the standalone app on Windows, Mac, Linux, Android, or iPhone.",
      dl_phone_title: "Android & iPhone / iPad App", dl_phone_desc: "Install directly to your home screen as a full-screen meeting app.",
      ios_tip: "iPhone / iPad Safari: tap Share (⬆️) → 'Add to Home Screen'.",
      dl_win_desc: "Creates a Desktop icon and opens a clean standalone app window.",
      dl_win_btn: "Download for Windows",
      dl_mac_desc: "One-click standalone desktop launcher for macOS.",
      dl_mac_btn: "Download for Mac",
      dl_linux_desc: "Desktop launcher (.desktop) for Linux desktops.",
      dl_linux_btn: "Download for Linux",
      waiting_title: "Waiting Room", btn_leave: "Leave", rename_me: "Rename",
      view_gallery: "Gallery", view_speaker: "Speaker",
      admit_all: "Admit All", view_queue: "View", panel_people: "Participants", panel_chat: "Chat",
      waiting_queue_title: "Waiting Room", copy_invite: "Copy Invite", mute_all: "Mute All",
      chat_to: "To:", send: "Send",
      z_security: "Security", z_people: "Participants", z_chat: "Chat", z_share: "Share Screen",
      z_wb: "Whiteboard", z_record: "Record", z_pause: "Pause", z_live: "Go Live", z_vbg: "Background",
      z_react: "Reactions", z_rename: "Rename", z_end: "End",
      stop_share_mod: "Stop Share", wb_clear_mine: "Clear Mine", wb_clear_all: "Clear All",
      wb_save_png: "Save PNG", wb_close: "Close", wb_readonly: "View only — Host & Co-Hosts can draw",
      reclaim_host: "Reclaim Host", save_chat: "Save Chat",
      lower_all_hands: "✋ Lower All Hands", clear_spotlight: "📌 Cancel Spotlight for Everyone",
      ask_unmute_title: "Unmute Request", stay_muted: "Stay Muted", unmute_now: "Unmute",
      cohost: "Co-Host",
      select_mic: "Select Microphone", select_cam: "Select Camera", choose_vbg: "Choose Virtual Background…",
      raise_hand: "✋ Raise Hand", end_for_all: "End Meeting for All", leave_meeting: "Leave Meeting",
      vbg_title: "Virtual Backgrounds", vbg_upload: "+ Upload Custom Image", done: "Done",
      live_modal_title: "Go Live — YouTube Live & Facebook Live",
      live_modal_sub: "Simulcast live via ffmpeg RTMP/RTMPS to YouTube Live, Facebook Live, or Custom RTMP.",
      stop_live: "Stop Live Stream", start_live: "Start Live Broadcast",
      rename_title: "Rename Participant", new_display_name: "New display name",
      cancel: "Cancel", save: "Save",
      mute: "Mute", unmute: "Unmute", stop_video: "Stop Video", start_video: "Start Video",
      stop_share: "Stop Share", stop_rec: "Stop Rec", resume_rec: "Resume",
      everyone: "Everyone", host: "Host", you: "You", no_rooms: "No active rooms right now.",
      no_recs: "No recordings yet. Click Record during a meeting.",
      invite_banner: "You were invited to this meeting — join right here or install the app on your phone or computer.",
      host_login_btn: "🔒 Host Login", host_logged_in: "✅ Host (Sign Out)",
      host_login_title: "Host Admin Sign-In", host_login_pw: "Host Admin Password",
      host_login_sub: "Enter the Host Admin password (MEETINGS_ADMIN_PASSWORD in .env or .admin_secret) to start meetings, edit schedules, view recordings, or change streaming settings. Guests joining a link do not need to sign in.",
      sign_in: "Sign In",
      days_short: ["Sun", "Mon", "Tue", "Wed", "Thu", "Fri", "Sat"],
    },
  };

  const ICE_CONFIG = {
    iceServers: [
      { urls: "stun:stun.l.google.com:19302" },
      { urls: "stun:stun1.l.google.com:19302" },
    ],
  };

  const $ = (id) => document.getElementById(id);

  const state = {
    brand: "alertness",
    tab: "home",
    waitingRoomMode: true,  // public internet: Waiting Room by default; the host can choose Admit Directly
    rawStream: null,       // raw getUserMedia camera+mic
    localStream: null,     // active outgoing stream (audio + possibly VBG-processed video)
    screenStream: null,
    selectedCamId: "",
    selectedMicId: "",
    vbgMode: "none",
    muted: false,
    videoOff: false,
    handRaised: false,
    sharing: false,
    viewMode: "gallery",
    spotlightId: null,
    ws: null,
    myPeerId: null,
    isHost: false,
    isCoHost: false,
    hostToken: null,
    room: null,
    peers: new Map(),      // peerId -> info
    pcs: new Map(),        // peerId -> RTCPeerConnection
    streams: new Map(),    // peerId -> camera+audio MediaStream
    remoteScreenStreams: new Map(), // peerId -> screen MediaStream
    screenSenders: new Map(),       // remoteId -> RTCRtpSender[]
    chatLog: [],
    waitingQueue: [],
    unreadChat: 0,
    panelOpen: false,
    panelTab: "people",
    callStartTs: 0,
    callTimerId: null,
    // Recording
    recActive: false,
    recPaused: false,
    recorder: null,
    recChunks: [],
    recStartTs: 0,
    recTimerId: null,
    // Live RTMP Streaming
    liveWs: null,
    liveRecorder: null,
    liveActive: false,
    // Composite canvas loop (shared by recording & live stream)
    compCanvas: null,
    compCtx: null,
    compRaf: null,
    compAudioCtx: null,
    compAudioDest: null,
    // Schedules & PWA
    schedules: [],
    deferredInstallPrompt: null,
    autoRecordNext: false,
    openLiveAfterJoin: false,
    hostAuthed: false,
    pendingHostAction: null,
  };

  function isModerator() {
    return Boolean(state.isHost || state.isCoHost);
  }

  function tr(key) {
    const lang = BRANDS[state.brand].lang;
    return (I18N[lang] && I18N[lang][key]) || I18N.en[key] || key;
  }

  function toast(msg, ms = 3200) {
    const el = $("toast");
    el.textContent = msg;
    el.classList.remove("hidden");
    clearTimeout(el._t);
    el._t = setTimeout(() => el.classList.add("hidden"), ms);
  }

  function initials(name) {
    const parts = (name || "?").trim().split(/\s+/).filter(Boolean);
    return (parts[0]?.[0] || "?").toUpperCase() + (parts[1]?.[0] || "").toUpperCase();
  }

  function fmtDuration(sec) {
    const m = String(Math.floor(sec / 60)).padStart(2, "0");
    const s = String(sec % 60).padStart(2, "0");
    return `${m}:${s}`;
  }

  function escapeHtml(s) {
    return String(s || "").replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
  }

  function parseRoomCode(raw) {
    const v = (raw || "").trim();
    if (!v) return "";
    try {
      if (v.includes("http://") || v.includes("https://")) {
        const u = new URL(v);
        return (u.searchParams.get("room") || u.pathname.replace(/^\/room\//, "").replace(/^\/+/, "")).trim();
      }
    } catch (_) {}
    return v.replace(/[^a-zA-Z0-9_-]/g, "").toLowerCase();
  }

  // ==================== BRANDING & NAVIGATION ====================

  function applyBrand(brandId, pushUrl = true) {
    state.brand = BRANDS[brandId] ? brandId : "alertness";
    const b = BRANDS[state.brand];
    document.documentElement.dataset.brand = b.id;
    document.documentElement.lang = b.lang;
    document.title = b.title;
    $("brandCrest").textContent = b.crest;
    $("callCrest").textContent = b.crest;
    $("brandTitle").textContent = b.title;
    $("brandSub").textContent = b.sub;
    $("callBrandLabel").textContent = b.title;
    $("manifestLink").href = `/manifest.webmanifest?brand=${b.id}`;
    $("iconLink").href = b.icon;
    $("appleIconLink").href = b.icon;
    document.querySelector('meta[name="theme-color"]').content = b.theme;

    $("btnBrandBH").classList.toggle("active", b.id === "bh");
    $("btnBrandAlert").classList.toggle("active", b.id === "alertness");

    document.querySelectorAll("[data-i18n]").forEach((el) => {
      const val = tr(el.dataset.i18n);
      if (val) el.textContent = val;
    });
    const days = tr("days_short");
    document.querySelectorAll("#schDayPills .day-pill").forEach((btn) => {
      const idx = Number(btn.dataset.day);
      if (days[idx]) btn.textContent = days[idx];
    });
    if (!$("inpTitle").value.trim() || $("inpTitle").value === BRANDS.bh.defaultRoomTitle || $("inpTitle").value === BRANDS.alertness.defaultRoomTitle) {
      $("inpTitle").value = b.defaultRoomTitle;
    }
    $("iibText").textContent = tr("invite_banner");
    updateDownloadLinks();
    renderVbgChoices();
    renderSchedules();
    updateCallLabels();
    updateHostAuthButton();
    try { localStorage.setItem("meetings_brand", b.id); } catch (_) {}
    if (pushUrl) {
      const u = new URL(window.location.href);
      u.searchParams.set("brand", b.id);
      history.replaceState(null, "", u.toString());
    }
  }

  function updateDownloadLinks() {
    const room = parseRoomCode($("inpRoomCode").value) || (state.room ? state.room.code : "");
    const qs = `?brand=${state.brand}` + (room ? `&room=${encodeURIComponent(room)}` : "");
    $("lnkDlWin").href = `/download/windows${qs}`;
    $("lnkDlMac").href = `/download/mac${qs}`;
    $("lnkDlLinux").href = `/download/linux${qs}`;
    $("lnkDlWinBar").href = `/download/windows${qs}`;
    $("lnkDlMacBar").href = `/download/mac${qs}`;
  }

  function updateHostAuthButton() {
    const btn = $("btnHostAuth");
    if (!btn) return;
    btn.textContent = state.hostAuthed ? tr("host_logged_in") : tr("host_login_btn");
    btn.classList.toggle("btn-secondary", state.hostAuthed);
    btn.classList.toggle("btn-ghost", !state.hostAuthed);
  }

  async function refreshAuthStatus() {
    try {
      const r = await fetch("/api/auth/status");
      const d = await r.json();
      state.hostAuthed = Boolean(d.authenticated);
    } catch (_) {
      state.hostAuthed = false;
    }
    updateHostAuthButton();
  }

  function promptHostLogin(afterAction = null) {
    state.pendingHostAction = afterAction;
    $("hostLoginErr").classList.add("hidden");
    $("inpHostPassword").value = "";
    openModal("modalHostLogin");
    setTimeout(() => $("inpHostPassword").focus(), 60);
  }

  async function submitHostLogin() {
    const pw = $("inpHostPassword").value;
    $("hostLoginErr").classList.add("hidden");
    const r = await fetch("/api/auth/login", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ password: pw }),
    });
    if (!r.ok) {
      $("hostLoginErr").textContent = r.status === 429
        ? (state.brand === "bh" ? "Demasiados intentos. Espera 1 minuto." : "Too many attempts. Wait 1 minute.")
        : (state.brand === "bh" ? "Contraseña incorrecta." : "Invalid host password.");
      $("hostLoginErr").classList.remove("hidden");
      return;
    }
    state.hostAuthed = true;
    updateHostAuthButton();
    closeModal("modalHostLogin");
    toast(state.brand === "bh" ? "✅ Sesión de anfitrión iniciada" : "✅ Signed in as Host");
    loadSchedules();
    const fn = state.pendingHostAction;
    state.pendingHostAction = null;
    if (typeof fn === "function") fn();
  }

  async function hostLogout() {
    await fetch("/api/auth/logout", { method: "POST" });
    state.hostAuthed = false;
    updateHostAuthButton();
    toast(state.brand === "bh" ? "Sesión de anfitrión cerrada" : "Signed out");
    loadSchedules();
  }

  function switchTab(tabId) {
    state.tab = tabId;
    document.querySelectorAll(".nav-tab").forEach((t) => t.classList.toggle("active", t.dataset.tab === tabId));
    document.querySelectorAll(".tab-pane").forEach((p) => p.classList.toggle("active", p.id === `tab-${tabId}`));
    if (tabId === "schedule") loadSchedules();
    if (tabId === "recordings") {
      if (!state.hostAuthed) promptHostLogin(() => loadRecordings());
      else loadRecordings();
    }
    if (tabId === "integrations") {
      if (!state.hostAuthed) promptHostLogin(() => loadIntegrations());
      else loadIntegrations();
    }
  }

  // ==================== MEDIA, DEVICES & VIRTUAL BACKGROUNDS ====================

  async function initPreviewMedia() {
    if (!navigator.mediaDevices || !navigator.mediaDevices.getUserMedia) {
      updatePreviewUI();
      return;
    }
    try {
      const constraints = {
        audio: state.selectedMicId ? { deviceId: { exact: state.selectedMicId } } : true,
        video: state.selectedCamId ? { deviceId: { exact: state.selectedCamId }, width: { ideal: 1280 }, height: { ideal: 720 } } : { width: { ideal: 1280 }, height: { ideal: 720 } },
      };
      const stream = await navigator.mediaDevices.getUserMedia(constraints);
      if (state.rawStream) state.rawStream.getTracks().forEach((t) => t.stop());
      state.rawStream = stream;
      await rebuildLocalOutgoingStream();
      await populateDevices();
    } catch (_) {
      try {
        const audioOnly = await navigator.mediaDevices.getUserMedia({ audio: true });
        state.rawStream = audioOnly;
        state.videoOff = true;
        await rebuildLocalOutgoingStream();
        await populateDevices();
      } catch (_) {
        state.rawStream = null;
        state.localStream = new MediaStream();
      }
    }
    updatePreviewUI();
  }

  async function rebuildLocalOutgoingStream() {
    const tracks = [];
    if (state.rawStream) {
      state.rawStream.getAudioTracks().forEach((t) => {
        t.enabled = !state.muted;
        tracks.push(t);
      });
    }
    let vidTrack = null;
    if (state.rawStream && state.rawStream.getVideoTracks().length) {
      if (state.vbgMode !== "none" && !state.videoOff) {
        vidTrack = await window.VirtualBgEngine.apply(state.rawStream, state.vbgMode);
      } else {
        window.VirtualBgEngine.stop();
        vidTrack = state.rawStream.getVideoTracks()[0];
      }
      if (vidTrack) vidTrack.enabled = !state.videoOff;
    }
    if (vidTrack) tracks.push(vidTrack);
    state.localStream = new MediaStream(tracks);

    // Update preview video & local call tile (webcam stays live even while sharing screen!)
    const pv = $("previewVideo");
    if (pv) pv.srcObject = state.localStream;
    const localTileVid = document.querySelector(`.video-tile[data-peer="${state.myPeerId}"] video`);
    if (localTileVid) localTileVid.srcObject = state.localStream;

    // Hot-swap outgoing camera/mic tracks without disturbing separate screen-share senders
    for (const [remoteId, pc] of state.pcs.entries()) {
      const scrSenders = state.screenSenders.get(remoteId) || [];
      for (const sender of pc.getSenders()) {
        if (scrSenders.includes(sender)) continue;
        if (sender.track && sender.track.kind === "video" && vidTrack) {
          sender.replaceTrack(vidTrack).catch(() => {});
        }
        if (sender.track && sender.track.kind === "audio" && state.rawStream?.getAudioTracks()[0]) {
          sender.replaceTrack(state.rawStream.getAudioTracks()[0]).catch(() => {});
        }
      }
    }
  }

  async function populateDevices() {
    if (!navigator.mediaDevices || !navigator.mediaDevices.enumerateDevices) return;
    const devs = await navigator.mediaDevices.enumerateDevices();
    const cams = devs.filter((d) => d.kind === "videoinput");
    const mics = devs.filter((d) => d.kind === "audioinput");

    const fillSel = (sel, list, cur, fallback) => {
      sel.innerHTML = list.length
        ? list.map((d, i) => `<option value="${escapeHtml(d.deviceId)}"${d.deviceId === cur ? " selected" : ""}>${escapeHtml(d.label || `${fallback} ${i + 1}`)}</option>`).join("")
        : `<option value="">${fallback}</option>`;
    };
    fillSel($("selPreCam"), cams, state.selectedCamId, "Camera");
    fillSel($("selPreMic"), mics, state.selectedMicId, "Microphone");

    $("popCamList").innerHTML = cams.map((d, i) =>
      `<button type="button" class="pop-item${d.deviceId === state.selectedCamId ? " selected" : ""}" data-cam="${escapeHtml(d.deviceId)}">${escapeHtml(d.label || `Camera ${i + 1}`)}</button>`
    ).join("") || `<div class="muted" style="padding:6px;">No camera</div>`;

    $("popMicList").innerHTML = mics.map((d, i) =>
      `<button type="button" class="pop-item${d.deviceId === state.selectedMicId ? " selected" : ""}" data-mic="${escapeHtml(d.deviceId)}">${escapeHtml(d.label || `Microphone ${i + 1}`)}</button>`
    ).join("") || `<div class="muted" style="padding:6px;">No microphone</div>`;
  }

  function updatePreviewUI() {
    const hasVid = Boolean(state.localStream && state.localStream.getVideoTracks().length && !state.videoOff);
    $("previewOff").classList.toggle("hidden", hasVid);
    $("previewVideo").closest(".preview-stage").classList.toggle("no-mirror", state.vbgMode !== "none");
    $("previewAvatar").textContent = initials($("inpName").value || "JC");
    $("btnPreMic").classList.toggle("off", state.muted);
    $("btnPreMic").textContent = state.muted ? "🔇" : "🎙️";
    $("btnPreCam").classList.toggle("off", state.videoOff);
    $("btnPreCam").textContent = state.videoOff ? "🚫" : "📷";
    $("btnPreVbg").classList.toggle("active", state.vbgMode !== "none");
  }

  function renderVbgChoices() {
    const lang = BRANDS[state.brand].lang;
    const strip = $("preVbgStrip");
    const grid = $("vbgGrid");
    const presets = window.VirtualBgEngine.PRESETS;

    strip.innerHTML = presets.filter((p) => p.id !== "custom" || window.VirtualBgEngine.hasCustom()).map((p) => {
      const lbl = lang === "es" ? p.label_es : p.label_en;
      return `<button type="button" class="vbg-chip${state.vbgMode === p.id ? " active" : ""}" data-vbg="${p.id}">${escapeHtml(lbl)}</button>`;
    }).join("");

    grid.innerHTML = presets.map((p) => {
      const lbl = lang === "es" ? p.label_es : p.label_en;
      let style = "background:#162235;";
      let icon = "🚫";
      if (p.kind === "blur") { style = "background:linear-gradient(135deg,#2a4166,#16253b);"; icon = "🌫️"; }
      else if (p.kind === "color") { style = `background:${p.color};`; icon = "🟦"; }
      else if (p.kind === "image") { style = `background-image:url('${p.src}');`; icon = ""; }
      else if (p.kind === "custom") { icon = "🖼️"; }
      return `<button type="button" class="vbg-tile${state.vbgMode === p.id ? " active" : ""}" data-vbg="${p.id}">
        <div class="vbg-thumb" style="${style}">${icon}</div>
        <div class="vbg-name">${escapeHtml(lbl)}</div>
      </button>`;
    }).join("");
  }

  async function selectVirtualBg(presetId) {
    if (presetId === "custom" && !window.VirtualBgEngine.hasCustom()) {
      $("inpVbgFile").click();
      return;
    }
    state.vbgMode = presetId;
    renderVbgChoices();
    await rebuildLocalOutgoingStream();
    updatePreviewUI();
    sendWs({ type: "state", vbg: presetId });
    toast(BRANDS[state.brand].lang === "es" ? `Fondo aplicado: ${presetId}` : `Background: ${presetId}`);
  }

  // ==================== SCHEDULES (FIXED RECURRING & ONE-TIME) ====================

  async function loadSchedules() {
    try {
      const r = await fetch(`/api/schedules?brand=${state.brand}`);
      const d = await r.json();
      state.schedules = d.schedules || [];
      renderSchedules();
    } catch (_) {}
  }

  function formatScheduleWhen(s) {
    const days = tr("days_short");
    if (s.recurrence === "daily") return `${tr("rec_daily")} • ${s.time}`;
    if (s.recurrence === "weekly") {
      const dnames = (s.days || []).map((i) => days[i] || "").filter(Boolean).join(", ");
      return `${dnames || tr("rec_weekly")} • ${s.time}`;
    }
    if (s.recurrence === "monthly") return `${tr("rec_monthly")} • ${s.time}`;
    return `${s.date || ""} ${s.time}`.trim();
  }

  function buildFullInviteText(title, code, passcode, brandId, whenStr = "") {
    const origin = window.location.origin;
    const joinUrl = `${origin}/?room=${encodeURIComponent(code)}&brand=${brandId}`;
    const dlUrl = `${origin}/?brand=${brandId}&room=${encodeURIComponent(code)}#download`;
    if (brandId === "bh") {
      return [
        `📌 ${BRANDS.bh.title}`,
        `Tema: ${title}`,
        whenStr ? `Horario: ${whenStr}` : "",
        `Unirse ahora: ${joinUrl}`,
        `Código de sala: ${code}`,
        passcode ? `Clave: ${passcode}` : "",
        `Descargar app (Celular/PC): ${dlUrl}`,
      ].filter(Boolean).join("\n");
    }
    return [
      `📌 ${BRANDS.alertness.title}`,
      `Topic: ${title}`,
      whenStr ? `Schedule: ${whenStr}` : "",
      `Join Meeting: ${joinUrl}`,
      `Meeting ID: ${code}`,
      passcode ? `Passcode: ${passcode}` : "",
      `Download App (Phone/PC): ${dlUrl}`,
    ].filter(Boolean).join("\n");
  }

  async function copyText(txt, okMsg) {
    try { await navigator.clipboard.writeText(txt); }
    catch (_) {
      const ta = document.createElement("textarea");
      ta.value = txt; document.body.appendChild(ta); ta.select(); document.execCommand("copy"); ta.remove();
    }
    toast(okMsg);
  }

  function renderSchedules() {
    const lang = BRANDS[state.brand].lang;
    const mini = $("homeScheduleList");
    const full = $("fullScheduleList");
    if (!state.schedules.length) {
      const empty = `<div class="muted">${lang === "es" ? "Sin horarios guardados todavía." : "No scheduled meetings yet."}</div>`;
      mini.innerHTML = empty;
      full.innerHTML = empty;
      return;
    }
    mini.innerHTML = state.schedules.slice(0, 4).map((s) => `
      <div class="sched-item">
        <div class="sched-meta">
          <div class="sched-title">${escapeHtml(s.title)}</div>
          <div class="sched-when">${escapeHtml(formatScheduleWhen(s))} · <code>${escapeHtml(s.code)}</code></div>
        </div>
        <div class="sched-actions">
          <button class="btn btn-primary btn-xs" data-sch-start="${escapeHtml(s.id)}">${lang === "es" ? "Iniciar" : "Start"}</button>
          <button class="btn btn-ghost btn-xs" data-sch-copy="${escapeHtml(s.id)}">${lang === "es" ? "Invitar" : "Invite"}</button>
        </div>
      </div>`).join("");

    full.innerHTML = state.schedules.map((s) => `
      <div class="sched-item">
        <div class="sched-meta">
          <div class="sched-title">${escapeHtml(s.title)}</div>
          <div class="sched-when">${escapeHtml(formatScheduleWhen(s))} · <code>${escapeHtml(s.code)}</code> ${s.waitingRoom ? "🛡️" : "⚡"} ${s.autoRecord ? "⏺️" : ""}</div>
          ${s.notes ? `<div class="muted">${escapeHtml(s.notes)}</div>` : ""}
        </div>
        <div class="sched-actions">
          <button class="btn btn-primary btn-xs" data-sch-start="${escapeHtml(s.id)}">${lang === "es" ? "Iniciar" : "Start"}</button>
          <button class="btn btn-secondary btn-xs" data-sch-copy="${escapeHtml(s.id)}">${lang === "es" ? "Copiar Invitación" : "Copy Invite"}</button>
          <a class="btn btn-ghost btn-xs" href="/api/schedules/${encodeURIComponent(s.id)}/ics">📅 .ics</a>
          <button class="btn btn-ghost btn-xs" data-sch-edit="${escapeHtml(s.id)}">✏️</button>
          <button class="btn btn-ghost btn-xs" data-sch-del="${escapeHtml(s.id)}">🗑️</button>
        </div>
      </div>`).join("");
  }

  function resetScheduleForm() {
    $("schId").value = "";
    $("schTitle").value = "";
    $("schCode").value = "";
    $("schPasscode").value = "";
    $("schRecurrence").value = "weekly";
    $("schDate").value = "";
    $("schTime").value = "11:00";
    $("schDuration").value = "60";
    $("schWaiting").checked = false;
    $("schAutoRec").checked = false;
    $("schNotes").value = "";
    document.querySelectorAll("#schDayPills .day-pill").forEach((p) => p.classList.toggle("active", p.dataset.day === "0"));
    updateRecurrenceVisibility();
  }

  function updateRecurrenceVisibility() {
    const rec = $("schRecurrence").value;
    $("schDaysWrap").classList.toggle("hidden", rec !== "weekly");
    $("schDateWrap").classList.toggle("hidden", rec !== "once");
  }

  async function saveSchedule() {
    const days = [...document.querySelectorAll("#schDayPills .day-pill.active")].map((b) => Number(b.dataset.day));
    const payload = {
      id: $("schId").value || undefined,
      brand: state.brand,
      title: $("schTitle").value.trim(),
      code: parseRoomCode($("schCode").value),
      passcode: $("schPasscode").value.trim(),
      recurrence: $("schRecurrence").value,
      days,
      date: $("schDate").value,
      time: $("schTime").value || "11:00",
      durationMin: Number($("schDuration").value || 60),
      waitingRoom: $("schWaiting").checked,
      autoRecord: $("schAutoRec").checked,
      notes: $("schNotes").value.trim(),
    };
    const r = await fetch("/api/schedules", {
      method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(payload),
    });
    if (r.status === 401) { promptHostLogin(() => saveSchedule()); return; }
    if (r.ok) {
      toast(BRANDS[state.brand].lang === "es" ? "Horario guardado" : "Schedule saved");
      resetScheduleForm();
      loadSchedules();
    }
  }

  // ==================== ACTIVE ROOMS, RECORDINGS & INTEGRATIONS ====================

  async function loadActiveRooms() {
    try {
      const r = await fetch(`/api/rooms?brand=${state.brand}`);
      const d = await r.json();
      const rooms = d.rooms || [];
      $("roomsList").innerHTML = rooms.length ? rooms.map((rm) => `
        <div class="room-item">
          <div class="sched-meta">
            <div class="sched-title">${escapeHtml(rm.title)}</div>
            <div class="muted"><code>${escapeHtml(rm.code)}</code> · ${rm.participants} 👥 ${rm.liveTargets?.length ? "· 🔴 LIVE" : ""}</div>
          </div>
          <button class="btn btn-primary btn-xs" data-join-code="${escapeHtml(rm.code)}">${tr("btn_join_now")}</button>
        </div>`).join("") : `<div class="muted">${tr("no_rooms")}</div>`;
    } catch (_) {}
  }

  async function loadRecordings() {
    try {
      const r = await fetch("/api/recordings");
      const d = await r.json();
      $("ivooxRssUrl").textContent = d.ivooxRssUrl || `${location.origin}/feed/ivoox.xml`;
      const recs = d.recordings || [];
      $("recordingsList").innerHTML = recs.length ? recs.map((rec) => {
        const dt = new Date(rec.createdAt).toLocaleString();
        const mb = (rec.bytes / (1024 * 1024)).toFixed(1);
        const yt = rec.uploads?.youtube;
        const fb = rec.uploads?.facebook;
        return `<div class="rec-item">
          <div class="rec-meta">
            <div class="sched-title">${escapeHtml(rec.title)} <span class="muted">(${mb} MB · ${escapeHtml(rec.status)})</span></div>
            <div class="muted">${dt} · <code>${escapeHtml(rec.roomCode || "call")}</code></div>
            <div class="muted" style="font-size:.78rem;">
              ${yt ? `YouTube: ${escapeHtml(yt.status)} ${yt.url ? `<a href="${escapeHtml(yt.url)}" target="_blank">Link</a>` : escapeHtml(yt.message || "")}` : ""}
              ${fb ? ` · Facebook: ${escapeHtml(fb.status)} ${escapeHtml(fb.message || "")}` : ""}
              ${rec.ivooxPublished ? " · 🎙️ Live on iVoox RSS" : ""}
            </div>
          </div>
          <div class="rec-actions">
            ${rec.mp4 ? `<a class="btn btn-secondary btn-xs" href="/recordings/${encodeURIComponent(rec.mp4)}" download>⬇ MP4</a>` : ""}
            ${rec.mp3 ? `<a class="btn btn-secondary btn-xs" href="/recordings/${encodeURIComponent(rec.mp3)}" download>⬇ MP3 (iVoox)</a>` : ""}
            <a class="btn btn-ghost btn-xs" href="/recordings/${encodeURIComponent(rec.webm)}" download>WebM</a>
            <button class="btn btn-primary btn-xs" data-pub-id="${escapeHtml(rec.id)}" data-pub-target="youtube">📺 YouTube</button>
            <button class="btn btn-primary btn-xs" data-pub-id="${escapeHtml(rec.id)}" data-pub-target="facebook">📘 Facebook</button>
            <button class="btn btn-secondary btn-xs" data-pub-id="${escapeHtml(rec.id)}" data-pub-target="ivoox">${rec.ivooxPublished ? "✅ iVoox RSS" : "🎙️ Add iVoox"}</button>
          </div>
        </div>`;
      }).join("") : `<div class="muted">${tr("no_recs")}</div>`;
    } catch (_) {}
  }

  async function loadIntegrations() {
    try {
      const r = await fetch("/api/integrations");
      const d = await r.json();
      $("intYtUrl").value = d.youtube_rtmp_url || "rtmp://a.rtmp.youtube.com/live2";
      $("intYtKeyStatus").textContent = d.youtube_stream_key_set ? `(${d.youtube_stream_key_masked})` : "(not set)";
      $("intYtOauth").value = d.youtube_oauth_token_path || "";
      $("intYtPrivacy").value = d.youtube_privacy || "unlisted";
      $("intYtAuto").checked = Boolean(d.youtube_auto_upload);
      $("intFbUrl").value = d.facebook_rtmp_url || "rtmps://live-api-s.facebook.com:443/rtmp/";
      $("intFbKeyStatus").textContent = d.facebook_stream_key_set ? `(${d.facebook_stream_key_masked})` : "(not set)";
      $("intFbPageId").value = d.facebook_page_id || "";
      $("intFbTokStatus").textContent = d.facebook_access_token_set ? "(configured)" : "(not set)";
      $("intFbAuto").checked = Boolean(d.facebook_auto_upload);
      $("intIvooxTitle").value = d.ivoox_podcast_title || "";
      $("intIvooxAuthor").value = d.ivoox_podcast_author || "";
      $("intIvooxDesc").value = d.ivoox_podcast_description || "";
      $("intIvooxAuto").checked = d.ivoox_auto_feed === true;
      $("intCustomUrl").value = d.custom_rtmp_url || "";
    } catch (_) {}
  }

  async function saveIntegrations() {
    const payload = {
      youtube_rtmp_url: $("intYtUrl").value.trim(),
      youtube_oauth_token_path: $("intYtOauth").value.trim(),
      youtube_privacy: $("intYtPrivacy").value,
      youtube_auto_upload: $("intYtAuto").checked,
      facebook_rtmp_url: $("intFbUrl").value.trim(),
      facebook_page_id: $("intFbPageId").value.trim(),
      facebook_auto_upload: $("intFbAuto").checked,
      ivoox_podcast_title: $("intIvooxTitle").value.trim(),
      ivoox_podcast_author: $("intIvooxAuthor").value.trim(),
      ivoox_podcast_description: $("intIvooxDesc").value.trim(),
      ivoox_auto_feed: $("intIvooxAuto").checked,
      custom_rtmp_url: $("intCustomUrl").value.trim(),
    };
    if ($("intYtKey").value.trim()) payload.youtube_stream_key = $("intYtKey").value.trim();
    if ($("intFbKey").value.trim()) payload.facebook_stream_key = $("intFbKey").value.trim();
    if ($("intFbToken").value.trim()) payload.facebook_access_token = $("intFbToken").value.trim();
    if ($("intCustomKey").value.trim()) payload.custom_rtmp_key = $("intCustomKey").value.trim();

    const r = await fetch("/api/integrations", {
      method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(payload),
    });
    if (r.status === 401) { promptHostLogin(() => saveIntegrations()); return; }
    if (r.ok) {
      $("intYtKey").value = ""; $("intFbKey").value = ""; $("intFbToken").value = ""; $("intCustomKey").value = "";
      $("intSaveMsg").textContent = "✓ Saved";
      setTimeout(() => ($("intSaveMsg").textContent = ""), 3000);
      loadIntegrations();
    }
  }

  // ==================== SIGNALING & WEBRTC CALL ====================

  function sendWs(obj) {
    if (state.ws && state.ws.readyState === WebSocket.OPEN) state.ws.send(JSON.stringify(obj));
  }

  async function startNewOrJoin(isCreate, overrideCfg = null) {
    $("lobbyError").classList.add("hidden");
    const name = ($("inpName").value || "").trim() || (state.brand === "bh" ? "Anfitrión" : "Host");
    try { localStorage.setItem("meetings_name", name); } catch (_) {}

    let code = parseRoomCode(overrideCfg?.code ?? $("inpRoomCode").value);
    const title = (overrideCfg?.title ?? $("inpTitle").value).trim() || BRANDS[state.brand].defaultRoomTitle;
    const passcode = (overrideCfg?.passcode ?? $("inpPasscode").value).trim();
    const waitingRoom = overrideCfg?.waitingRoom ?? state.waitingRoomMode;
    state.autoRecordNext = Boolean(overrideCfg?.autoRecord);

    let hostToken = null;
    if (isCreate) {
      const res = await fetch("/api/rooms", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ brand: state.brand, title, code, passcode, waitingRoom }),
      });
      if (res.status === 401) {
        promptHostLogin(() => startNewOrJoin(true, overrideCfg));
        return;
      }
      const data = await res.json();
      code = data.room.code;
      hostToken = data.hostToken || null;
      if (hostToken) sessionStorage.setItem(`htok_${code}`, hostToken);
    } else {
      if (!code) {
        $("lobbyError").textContent = state.brand === "bh" ? "Ingresa un código de sala." : "Enter a Meeting ID.";
        $("lobbyError").classList.remove("hidden");
        return;
      }
      hostToken = sessionStorage.getItem(`htok_${code}`) || null;
    }

    if (!state.localStream) await initPreviewMedia();
    connectRoomWs({ code, name, title, passcode, waitingRoom, hostToken });
  }

  function connectRoomWs(joinCfg) {
    const proto = location.protocol === "https:" ? "wss:" : "ws:";
    const ws = new WebSocket(`${proto}//${location.host}/ws`);
    state.ws = ws;

    ws.onopen = () => {
      sendWs({
        type: "join",
        room: joinCfg.code,
        brand: state.brand,
        name: joinCfg.name,
        title: joinCfg.title,
        passcode: joinCfg.passcode,
        waitingRoom: joinCfg.waitingRoom,
        hostToken: joinCfg.hostToken,
        muted: state.muted,
        videoOff: state.videoOff,
        vbg: state.vbgMode,
      });
    };

    ws.onmessage = async (ev) => {
      const msg = JSON.parse(ev.data);
      await handleWsMessage(msg);
    };

    ws.onclose = () => {
      if (!$("callView").classList.contains("hidden") || !$("waitingView").classList.contains("hidden")) {
        teardownCall(false);
      }
    };
  }

  async function handleWsMessage(msg) {
    switch (msg.type) {
      case "error":
        $("lobbyError").textContent = msg.code === "room_locked"
          ? (state.brand === "bh" ? "Esta reunión está bloqueada por el anfitrión." : "This meeting is locked by the host.")
          : msg.code === "room_not_found"
          ? (state.brand === "bh" ? "El anfitrión aún no ha iniciado esta sala." : "The host has not started this room yet.")
          : msg.code === "room_full"
          ? (state.brand === "bh" ? "La sala está llena." : "This meeting is full.")
          : msg.code === "too_many_attempts"
          ? (state.brand === "bh" ? "Demasiados intentos. Espera unos minutos." : "Too many attempts. Please wait a few minutes.")
          : (state.brand === "bh" ? "Clave incorrecta." : "Incorrect passcode.");
        $("lobbyError").classList.remove("hidden");
        if (state.ws) state.ws.close();
        break;

      case "waiting":
        state.myPeerId = msg.peerId;
        state.room = msg.room;
        $("homeView").classList.add("hidden");
        $("waitingView").classList.remove("hidden");
        $("waitingRoomInfo").textContent = `${msg.room.title} (${msg.room.code})`;
        break;

      case "denied":
        toast(state.brand === "bh" ? "El anfitrión no permitió el ingreso." : "The host denied entry.");
        teardownCall(false);
        break;

      case "joined":
        state.myPeerId = msg.peerId;
        state.room = msg.room;
        state.isHost = Boolean(msg.isHost);
        state.isCoHost = Boolean(msg.isCoHost);
        state.hostToken = msg.hostToken || null;
        if (msg.muteOnEntry && !state.muted) toggleMic(true);
        if (msg.room?.brand && BRANDS[msg.room.brand]) applyBrand(msg.room.brand, false);
        enterCallScreen(msg.peers || [], msg.chat || [], msg.whiteboard || null);
        if (state.autoRecordNext && isModerator()) {
          state.autoRecordNext = false;
          setTimeout(() => startRecording(), 800);
        }
        if (state.openLiveAfterJoin && state.isHost) {
          state.openLiveAfterJoin = false;
          setTimeout(() => openModal("modalLive"), 400);
        }
        break;

      case "peer_joined":
        state.room = msg.room;
        state.peers.set(msg.peer.peerId, msg.peer);
        ensureVideoTile(msg.peer);
        renderParticipants();
        await initiateOffer(msg.peer.peerId);
        break;

      case "peer_left":
        state.room = msg.room;
        state.peers.delete(msg.peerId);
        state.remoteScreenStreams.delete(msg.peerId);
        closePeerPc(msg.peerId);
        removeVideoTile(msg.peerId);
        renderParticipants();
        refreshStageLayout();
        break;

      case "peer_state":
        state.peers.set(msg.peer.peerId, msg.peer);
        if (msg.peer.peerId === state.myPeerId) {
          state.isHost = Boolean(msg.peer.isHost);
          state.isCoHost = Boolean(msg.peer.isCoHost);
          $("callMyNameLabel").textContent = msg.peer.name;
          $("inpName").value = msg.peer.name;
          updateHostUI();
        }
        updateTileMeta(msg.peer);
        renderParticipants();
        break;

      case "screen_share":
        state.room = msg.room;
        if (!msg.active) state.remoteScreenStreams.delete(msg.peerId);
        updateRoomBadges();
        refreshStageLayout();
        break;

      case "share_blocked":
        if (state.sharing) await toggleScreenShare(true);  // the server refused: stop the local capture too
        toast(state.brand === "bh"
          ? (msg.reason === "host_sharing" ? "El anfitrión está compartiendo pantalla." : msg.reason === "whiteboard_open" ? "La pizarra del anfitrión está abierta." : "Solo el anfitrión y coanfitriones pueden compartir pantalla.")
          : (msg.reason === "host_sharing" ? "The host is sharing the screen." : msg.reason === "whiteboard_open" ? "The host's whiteboard is open." : "Only Host & Co-Hosts can share screen."));
        break;

      case "admit_blocked":
        toast(state.brand === "bh" ? "La sala está llena (máximo 25 personas)." : "The meeting is full (25 people maximum).");
        break;

      case "force_stop_share":
        if (state.sharing) await toggleScreenShare(true);
        toast(state.brand === "bh" ? `Pantalla detenida por ${msg.by}` : `Screen share stopped by ${msg.by}`);
        break;

      case "wb_state":
        window.WhiteboardEngine.applyState(msg.whiteboard);
        updateWbUI();
        refreshStageLayout();
        break;

      case "wb_stroke":
        window.WhiteboardEngine.pushRemoteStroke(msg.stroke);
        break;

      case "wb_laser":
        window.WhiteboardEngine.showLaser(msg.peerId, msg.name, msg.x, msg.y);
        break;

      case "offer":
        await handleOffer(msg.from, msg.sdp);
        break;
      case "answer":
        await handleAnswer(msg.from, msg.sdp);
        break;
      case "ice":
        await handleIce(msg.from, msg.candidate);
        break;

      case "chat":
        appendChatMessage(msg.message);
        if (!state.panelOpen || state.panelTab !== "chat") {
          state.unreadChat++;
          updateChatBadges();
        }
        break;

      case "chat_blocked":
        if (msg.reason === "rate_limited" || msg.reason === "recipient_left") {
          toast(state.brand === "bh"
            ? (msg.reason === "rate_limited" ? "Vas muy rápido: espera un momento." : "Esa persona ya salió; el mensaje no se envió.")
            : (msg.reason === "rate_limited" ? "Slow down a little." : "That person has left; the message was not sent."));
          break;
        }
        toast(state.brand === "bh"
          ? (msg.reason === "disabled" ? "El chat está desactivado." : msg.reason === "hosts_only" ? "El chat solo permite mensajes al anfitrión o coanfitriones." : "Los mensajes privados entre miembros están desactivados.")
          : (msg.reason === "disabled" ? "Chat is disabled." : msg.reason === "hosts_only" ? "Chat is restricted to Host & Co-Hosts only." : "Private member-to-member DMs are disabled."));
        break;

      case "reaction":
        showTileReaction(msg.peerId, msg.emoji);
        break;

      case "waiting_queue":
        state.waitingQueue = msg.queue || [];
        renderWaitingQueue();
        break;

      case "room_updated":
        state.room = msg.room;
        updateRoomBadges();
        updateWbUI();
        refreshStageLayout();
        break;

      case "force_mute":
        if (!state.muted) toggleMic(true);
        toast(state.brand === "bh" ? `Silenciado por ${msg.by}` : `Muted by ${msg.by}`);
        break;

      case "ask_unmute":
        $("askUnmuteText").textContent = state.brand === "bh"
          ? `${msg.by} te pide activar tu micrófono.`
          : `${msg.by} is asking you to unmute your microphone.`;
        openModal("modalAskUnmute");
        break;

      case "force_stop_video":
        if (!state.videoOff) await toggleCamera(true);
        toast(state.brand === "bh" ? `Cámara apagada por ${msg.by}` : `Camera stopped by ${msg.by}`);
        break;

      case "role_changed":
        state.isHost = Boolean(msg.isHost);
        state.isCoHost = Boolean(msg.isCoHost);
        if (msg.hostToken) state.hostToken = msg.hostToken;
        updateHostUI();
        updateWbUI();
        renderParticipants();
        renderWaitingQueue();
        toast(state.brand === "bh"
          ? (state.isHost ? "👑 Ahora eres el Anfitrión." : state.isCoHost ? "☆ Ahora eres Coanfitrión." : "Rol de coanfitrión retirado.")
          : (state.isHost ? "👑 You are now the Host." : state.isCoHost ? "☆ You are now a Co-Host." : "Co-Host role removed."));
        break;

      case "host_promoted":
        state.isHost = true;
        state.isCoHost = false;
        state.hostToken = msg.hostToken;
        updateHostUI();
        toast(state.brand === "bh" ? "Ahora eres el anfitrión." : "You are now the host.");
        break;

      case "kicked":
        toast(state.brand === "bh" ? "Fuiste retirado de la reunión." : "You were removed from the meeting.");
        teardownCall(false);
        break;

      case "meeting_ended":
        toast(state.brand === "bh" ? "El anfitrión finalizó la reunión." : "Host ended the meeting.");
        teardownCall(false);
        break;
    }
  }

  function enterCallScreen(existingPeers, chatHistory, wbState = null) {
    $("homeView").classList.add("hidden");
    $("waitingView").classList.add("hidden");
    $("callView").classList.remove("hidden");

    const myName = ($("inpName").value || "").trim() || "Guest";
    state.peers.clear();
    state.remoteScreenStreams.clear();
    state.chatLog = [];
    const me = {
      peerId: state.myPeerId, name: myName, isHost: state.isHost, isCoHost: state.isCoHost,
      muted: state.muted, videoOff: state.videoOff, handRaised: false, sharing: false,
    };
    state.peers.set(state.myPeerId, me);
    existingPeers.forEach((p) => state.peers.set(p.peerId, p));

    $("videoGrid").innerHTML = "";
    $("spotlightArea").innerHTML = "";
    $("chatMessages").innerHTML = "";
    state.unreadChat = 0;

    for (const p of state.peers.values()) ensureVideoTile(p);
    chatHistory.forEach(appendChatMessage);
    if (wbState) window.WhiteboardEngine.applyState(wbState);

    $("callMyNameLabel").textContent = myName;
    updateRoomBadges();
    updateHostUI();
    updateWbUI();
    updateCallLabels();
    renderParticipants();
    updateChatBadges();
    refreshStageLayout();

    state.callStartTs = Date.now();
    clearInterval(state.callTimerId);
    state.callTimerId = setInterval(() => {
      $("callTimer").textContent = fmtDuration(Math.floor((Date.now() - state.callStartTs) / 1000));
    }, 1000);

    const u = new URL(window.location.href);
    u.searchParams.set("room", state.room.code);
    u.searchParams.set("brand", state.brand);
    history.replaceState(null, "", u.toString());
    updateDownloadLinks();
  }

  function createPc(remoteId) {
    closePeerPc(remoteId);
    const pc = new RTCPeerConnection(ICE_CONFIG);
    state.pcs.set(remoteId, pc);

    if (state.localStream) {
      for (const track of state.localStream.getTracks()) {
        pc.addTrack(track, state.localStream);
      }
    }
    // If we are currently sharing screen, attach screen stream as a separate track set
    if (state.sharing && state.screenStream) {
      const added = [];
      for (const t of state.screenStream.getTracks()) {
        added.push(pc.addTrack(t, state.screenStream));
      }
      state.screenSenders.set(remoteId, added);
    }
    pc.onicecandidate = (e) => {
      if (e.candidate) sendWs({ type: "ice", to: remoteId, candidate: e.candidate });
    };
    pc.ontrack = (e) => {
      const incoming = e.streams && e.streams[0] ? e.streams[0] : null;
      const peer = state.peers.get(remoteId);
      const existingCam = state.streams.get(remoteId);
      const isScreen = Boolean(
        (peer && peer.screenStreamId && incoming && incoming.id === peer.screenStreamId) ||
        (e.track.kind === "video" && existingCam && existingCam.getVideoTracks().length > 0 && (!incoming || incoming.id !== existingCam.id))
      );
      if (isScreen) {
        const ss = incoming || new MediaStream([e.track]);
        state.remoteScreenStreams.set(remoteId, ss);
        e.track.onended = () => {
          if (state.remoteScreenStreams.get(remoteId) === ss) {
            state.remoteScreenStreams.delete(remoteId);
            refreshStageLayout();
          }
        };
        refreshStageLayout();
        return;
      }
      let ms = existingCam;
      if (!ms) {
        ms = incoming || new MediaStream();
        state.streams.set(remoteId, ms);
      }
      if (!ms.getTrackById(e.track.id)) ms.addTrack(e.track);
      const vid = document.querySelector(`.video-tile[data-peer="${remoteId}"] video`);
      if (vid && vid.srcObject !== ms) vid.srcObject = ms;
    };
    return pc;
  }

  function closePeerPc(remoteId) {
    const pc = state.pcs.get(remoteId);
    if (pc) { try { pc.close(); } catch (_) {} state.pcs.delete(remoteId); }
    state.streams.delete(remoteId);
    state.screenSenders.delete(remoteId);
  }

  async function renegotiateAll() {
    for (const [remoteId, pc] of state.pcs.entries()) {
      try {
        const offer = await pc.createOffer();
        await pc.setLocalDescription(offer);
        sendWs({ type: "offer", to: remoteId, sdp: pc.localDescription });
      } catch (_) {}
    }
  }

  async function initiateOffer(remoteId) {
    const pc = createPc(remoteId);
    const offer = await pc.createOffer();
    await pc.setLocalDescription(offer);
    sendWs({ type: "offer", to: remoteId, sdp: pc.localDescription });
  }

  async function handleOffer(fromId, sdp) {
    const pc = state.pcs.get(fromId) || createPc(fromId);
    await pc.setRemoteDescription(new RTCSessionDescription(sdp));
    const answer = await pc.createAnswer();
    await pc.setLocalDescription(answer);
    sendWs({ type: "answer", to: fromId, sdp: pc.localDescription });
  }

  async function handleAnswer(fromId, sdp) {
    const pc = state.pcs.get(fromId);
    if (pc) await pc.setRemoteDescription(new RTCSessionDescription(sdp));
  }

  async function handleIce(fromId, cand) {
    const pc = state.pcs.get(fromId);
    if (pc && cand) { try { await pc.addIceCandidate(new RTCIceCandidate(cand)); } catch (_) {} }
  }

  // ==================== STAGE TILES, LAYOUT & PARTICIPANTS ====================

  function ensureVideoTile(peer) {
    let tile = document.querySelector(`.video-tile[data-peer="${peer.peerId}"]`);
    if (!tile) {
      tile = document.createElement("div");
      tile.className = "video-tile" + (peer.peerId === state.myPeerId ? " local" : "");
      tile.dataset.peer = peer.peerId;
    tile.innerHTML = `
        <video autoplay playsinline ${peer.peerId === state.myPeerId ? "muted" : ""}></video>
        <div class="tile-placeholder hidden">
          <div class="tile-off-name">${escapeHtml(peer.name)}</div>
        </div>
        <div class="tile-actions">
          <button class="tile-btn" data-act="pin" title="Spotlight">📌</button>
          <button class="tile-btn" data-act="rename" title="Rename">✏️</button>
        </div>
        <div class="tile-label"></div>`;
      tile.addEventListener("dblclick", () => toggleSpotlight(peer.peerId));
      tile.querySelector('[data-act="pin"]').addEventListener("click", (e) => { e.stopPropagation(); toggleSpotlight(peer.peerId); });
      tile.querySelector('[data-act="rename"]').addEventListener("click", (e) => {
        e.stopPropagation();
        if (peer.peerId === state.myPeerId || isModerator()) openRenameModal(peer.peerId);
      });
      $("videoGrid").appendChild(tile);
    }
    const vid = tile.querySelector("video");
    const stream = peer.peerId === state.myPeerId ? state.localStream : state.streams.get(peer.peerId);
    if (stream && vid.srcObject !== stream) vid.srcObject = stream;
    updateTileMeta(peer);
    refreshStageLayout();
  }

  function updateTileMeta(peer) {
    const tile = document.querySelector(`.video-tile[data-peer="${peer.peerId}"]`);
    if (!tile) return;
    tile.classList.toggle("sharing", Boolean(peer.sharing));
    tile.classList.toggle("speaking", Boolean(peer.speaking));
    tile.classList.toggle("has-vbg", Boolean(peer.vbg && peer.vbg !== "none") || (peer.peerId === state.myPeerId && state.vbgMode !== "none"));
    const showPlaceholder = Boolean(peer.videoOff);
    tile.querySelector(".tile-placeholder").classList.toggle("hidden", !showPlaceholder);
    const offNm = tile.querySelector(".tile-placeholder .tile-off-name");
    if (offNm) offNm.textContent = peer.name;
    const renameBtn = tile.querySelector('[data-act="rename"]');
    renameBtn.classList.toggle("hidden", peer.peerId !== state.myPeerId && !isModerator());

    const badges = [
      peer.muted ? `<span class="tile-mic-off">🔇</span>` : "",
      peer.handRaised ? "✋" : "",
      escapeHtml(peer.name),
      peer.peerId === state.myPeerId ? `(${tr("you")})` : "",
      peer.isHost ? `★` : (peer.isCoHost ? `☆` : ""),
    ].filter(Boolean).join(" ");
    tile.querySelector(".tile-label").innerHTML = badges;
  }

  function removeVideoTile(peerId) {
    const tile = document.querySelector(`.video-tile[data-peer="${peerId}"]`);
    if (tile) tile.remove();
    if (state.spotlightId === peerId) state.spotlightId = null;
    refreshStageLayout();
  }

  function toggleSpotlight(peerId) {
    state.spotlightId = state.spotlightId === peerId ? null : peerId;
    state.viewMode = state.spotlightId ? "speaker" : "gallery";
    refreshStageLayout();
  }

  function refreshStageLayout() {
    const wrap = $("stageWrap");
    const spot = $("spotlightArea");
    const grid = $("videoGrid");
    const scrStage = $("screenShareStage");
    const wbStage = $("whiteboardStage");
    const allTiles = [...document.querySelectorAll(".video-tile")];

    // Determine active shared screen stream (local or remote)
    let activeSharerId = null;
    let activeScrStream = null;
    if (state.sharing && state.screenStream) {
      activeSharerId = state.myPeerId;
      activeScrStream = state.screenStream;
    } else if (state.room?.screenSharerId && state.remoteScreenStreams.has(state.room.screenSharerId)) {
      activeSharerId = state.room.screenSharerId;
      activeScrStream = state.remoteScreenStreams.get(activeSharerId);
    } else if (state.remoteScreenStreams.size > 0) {
      const [firstId, firstStream] = state.remoteScreenStreams.entries().next().value;
      activeSharerId = firstId;
      activeScrStream = firstStream;
    }

    const wbOpen = window.WhiteboardEngine.isOpen();
    const globalSpot = state.room?.spotlightId && state.peers.has(state.room.spotlightId) ? state.room.spotlightId : null;
    const hasScreen = Boolean(activeSharerId && activeScrStream);
    const isSpeaker = !hasScreen && !wbOpen && (state.viewMode === "speaker" || Boolean(globalSpot)) && allTiles.length > 0;
    const useTopStrip = hasScreen || wbOpen || isSpeaker;

    $("btnViewGallery").classList.toggle("active", !isSpeaker && !hasScreen && !wbOpen);
    $("btnViewSpeaker").classList.toggle("active", isSpeaker);
    wrap.classList.toggle("top-strip-mode", useTopStrip);
    wrap.classList.toggle("gallery-mode", !useTopStrip);
    $("btnStripLeft").classList.toggle("hidden", !useTopStrip);
    $("btnStripRight").classList.toggle("hidden", !useTopStrip);
    $("stripResizer").classList.toggle("hidden", !useTopStrip);
    $("topSharePill").classList.toggle("hidden", !hasScreen);

    scrStage.classList.toggle("hidden", !hasScreen);
    wbStage.classList.toggle("hidden", !wbOpen || hasScreen);
    spot.classList.toggle("hidden", !isSpeaker);

    if (hasScreen) {
      const sharer = state.peers.get(activeSharerId);
      const sname = sharer ? sharer.name : "Presenter";
      $("screenShareBannerText").textContent = state.brand === "bh"
        ? `Pantalla de ${sname}`
        : `${sname}'s screen`;
      const sv = $("screenShareVideo");
      sv.muted = activeSharerId === state.myPeerId;
      if (sv.srcObject !== activeScrStream) sv.srcObject = activeScrStream;
      // Put ALL presenter & participant webcams in the centered TOP scrolling strip!
      allTiles.forEach((t) => grid.appendChild(t));
      if (window.WhiteboardEngine.isOverlayActive()) requestAnimationFrame(() => window.WhiteboardEngine.resize());
    } else if (wbOpen) {
      allTiles.forEach((t) => grid.appendChild(t));
      requestAnimationFrame(() => window.WhiteboardEngine.resize());
    } else if (isSpeaker) {
      const targetId = globalSpot || (state.spotlightId && state.peers.has(state.spotlightId)
        ? state.spotlightId
        : (allTiles.find((t) => t.dataset.peer !== state.myPeerId)?.dataset.peer || state.myPeerId));
      allTiles.forEach((t) => {
        if (t.dataset.peer === targetId) spot.appendChild(t);
        else grid.appendChild(t);
      });
    } else {
      allTiles.forEach((t) => grid.appendChild(t));
    }
  }

  function showTileReaction(peerId, emoji) {
    const tile = document.querySelector(`.video-tile[data-peer="${peerId}"]`);
    if (!tile) return;
    const el = document.createElement("div");
    el.className = "tile-reaction";
    el.textContent = emoji;
    tile.appendChild(el);
    setTimeout(() => el.remove(), 2700);
  }

  function renderParticipants() {
    const list = [...state.peers.values()];
    const mod = isModerator();
    const es = state.brand === "bh";
    $("badgePeople").textContent = String(list.length);
    $("tabPeopleCount").textContent = String(list.length);
    $("btnReclaimHost").classList.toggle("hidden", !(state.hostAuthed && !state.isHost));

    $("peopleList").innerHTML = list.map((p) => {
      const isMe = p.peerId === state.myPeerId;
      const canRename = isMe || mod;
      const isSpot = state.room?.spotlightId === p.peerId;
      return `<div class="person-row">
        <div>
          <strong>${escapeHtml(p.name)}</strong>
          ${isMe ? `<span class="muted">(${tr("you")})</span>` : ""}
          ${p.isHost ? `<span class="status-pill info">★ ${tr("host")}</span>` : ""}
          ${p.isCoHost ? `<span class="status-pill cohost">☆ ${tr("cohost")}</span>` : ""}
          ${p.muted ? "🔇" : "🎙️"} ${p.videoOff ? "🚫" : "📷"} ${p.handRaised ? "✋" : ""} ${p.sharing ? "🖥️" : ""}
        </div>
        <div class="person-actions">
          ${!isMe ? `<button class="btn btn-ghost btn-xs" data-p-dm="${escapeHtml(p.peerId)}" title="${es ? "Mensaje privado" : "Direct Message"}">💬</button>` : ""}
          ${mod ? `<button class="btn btn-ghost btn-xs" data-p-spot="${escapeHtml(p.peerId)}" title="${isSpot ? (es ? "Quitar destacado" : "Remove Spotlight") : (es ? "Destacar para todos" : "Spotlight for Everyone")}">${isSpot ? "📌✓" : "📌"}</button>` : ""}
          ${canRename ? `<button class="btn btn-ghost btn-xs" data-p-rename="${escapeHtml(p.peerId)}" title="${es ? "Renombrar" : "Rename"}">✏️</button>` : ""}
          ${mod && !isMe ? `<button class="btn btn-ghost btn-xs" data-p-mute="${escapeHtml(p.peerId)}" title="${p.muted ? (es ? "Pedir activar mic" : "Ask to Unmute") : (es ? "Silenciar" : "Mute")}">${p.muted ? "🎙️?" : "🔇"}</button>` : ""}
          ${mod && !isMe && !p.isHost ? `<button class="btn btn-ghost btn-xs" data-p-stopvid="${escapeHtml(p.peerId)}" title="${es ? "Apagar cámara" : "Stop Video"}">📷✕</button>` : ""}
          ${mod && p.handRaised ? `<button class="btn btn-ghost btn-xs" data-p-lower="${escapeHtml(p.peerId)}" title="${es ? "Bajar mano" : "Lower Hand"}">✋↓</button>` : ""}
          ${state.isHost && !isMe ? `<button class="btn btn-ghost btn-xs" data-p-cohost="${escapeHtml(p.peerId)}" data-cur-cohost="${p.isCoHost ? "1" : "0"}" title="${p.isCoHost ? (es ? "Quitar Coanfitrión" : "Remove Co-Host") : (es ? "Hacer Coanfitrión" : "Make Co-Host")}">${p.isCoHost ? "☆✕" : "☆+"}</button>` : ""}
          ${state.isHost && !isMe ? `<button class="btn btn-ghost btn-xs" data-p-makehost="${escapeHtml(p.peerId)}" title="${es ? "Transferir Anfitrión" : "Make Host"}">👑</button>` : ""}
          ${mod && !isMe && !p.isHost ? `<button class="btn btn-danger btn-xs" data-p-kick="${escapeHtml(p.peerId)}" title="${es ? "Retirar" : "Remove"}">✕</button>` : ""}
        </div>
      </div>`;
    }).join("");

    // Refresh DM chat dropdown
    const sel = $("selChatTarget");
    const prev = sel.value;
    sel.innerHTML = `<option value="">${tr("everyone")}</option>` + list
      .filter((p) => p.peerId !== state.myPeerId)
      .map((p) => `<option value="${escapeHtml(p.peerId)}">DM: ${escapeHtml(p.name)}${p.isHost ? " (★)" : p.isCoHost ? " (☆)" : ""}</option>`).join("");
    if ([...sel.options].some((o) => o.value === prev)) sel.value = prev;
  }

  function renderWaitingQueue() {
    const q = state.waitingQueue || [];
    const hasQ = isModerator() && q.length > 0;
    $("waitingBanner").classList.toggle("hidden", !hasQ);
    $("waitingQueueSection").classList.toggle("hidden", !hasQ);
    if (!hasQ) return;
    $("waitingBannerText").textContent = state.brand === "bh"
      ? `🛡️ ${q.length} persona(s) en Sala de Espera: ${q[0].name}`
      : `🛡️ ${q.length} person(s) in Waiting Room: ${q[0].name}`;
    $("waitingQueueList").innerHTML = q.map((w) => `
      <div class="person-row" style="margin-bottom:5px;">
        <span>${escapeHtml(w.name)}</span>
        <div class="person-actions">
          <button class="btn btn-primary btn-xs" data-w-admit="${escapeHtml(w.peerId)}">${state.brand === "bh" ? "Admitir" : "Admit"}</button>
          <button class="btn btn-ghost btn-xs" data-w-deny="${escapeHtml(w.peerId)}">✕</button>
        </div>
      </div>`).join("");
  }

  function appendChatMessage(m) {
    state.chatLog.push(m);
    const el = document.createElement("div");
    el.className = "chat-msg" + (m.to ? " dm" : "");
    const t = new Date(m.ts || Date.now()).toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" });
    const dmTag = m.to ? ` → ${escapeHtml(m.toName || "DM")} (${state.brand === "bh" ? "Privado" : "Private DM"})` : "";
    const replyPeer = m.from !== state.myPeerId ? m.from : (m.to || "");
    const senderHtml = replyPeer
      ? `<button type="button" class="chat-sender-btn" data-p-dm="${escapeHtml(replyPeer)}" title="Click to DM">${escapeHtml(m.name)}${dmTag}</button>`
      : `<strong>${escapeHtml(m.name)}${dmTag}</strong>`;
    el.innerHTML = `<div class="chat-msg-head">${senderHtml}<span>${t}</span></div><div>${escapeHtml(m.text)}</div>`;
    $("chatMessages").appendChild(el);
    $("chatMessages").scrollTop = $("chatMessages").scrollHeight;
  }

  function saveChatTranscript() {
    const lines = state.chatLog.map((m) => {
      const t = new Date(m.ts || Date.now()).toLocaleTimeString([], { hour: "2-digit", minute: "2-digit", second: "2-digit" });
      const to = m.to ? ` -> ${m.toName || m.to} [DM]` : " -> Everyone";
      return `[${t}] ${m.name}${to}: ${m.text}`;
    });
    const blob = new Blob([lines.join("\n") + "\n"], { type: "text/plain;charset=utf-8" });
    const a = document.createElement("a");
    a.href = URL.createObjectURL(blob);
    a.download = `chat-${state.room?.code || "meeting"}-${Date.now()}.txt`;
    a.click();
  }

  function updateChatBadges() {
    const b1 = $("badgeChat"), b2 = $("tabChatUnread");
    b1.textContent = String(state.unreadChat);
    b2.textContent = String(state.unreadChat);
    b1.classList.toggle("hidden", state.unreadChat === 0);
    b2.classList.toggle("hidden", state.unreadChat === 0);
  }

  function updateWbUI() {
    const open = window.WhiteboardEngine.isOpen();
    const allowAll = window.WhiteboardEngine.isAllowAll();
    const es = state.brand === "bh";
    $("btnWhiteboard").classList.toggle("active-on", open);
    $("wbReadOnlyBadge").classList.toggle("hidden", isModerator() || allowAll);
    const btnAllow = $("btnWbAllowAll");
    if (btnAllow) {
      btnAllow.textContent = allowAll
        ? (es ? "✏️ Todos dibujan" : "✏️ All Can Draw")
        : (es ? "🔒 Solo Anfitriones" : "🔒 Hosts Only");
    }
  }

  function updateRoomBadges() {
    if (!state.room) return;
    $("callTitle").textContent = state.room.title;
    $("btnCopyTopInvite").textContent = `ID: ${state.room.code} 📋`;
    $("badgeLocked").classList.toggle("hidden", !state.room.locked);
    $("badgeWaitingOn").classList.toggle("hidden", !state.room.waitingRoom);
    const live = state.room.liveTargets || [];
    $("badgeLive").classList.toggle("hidden", live.length === 0);
    $("liveTargetsLabel").textContent = live.join(" + ");

    const es = state.brand === "bh";
    $("secToggleWaiting").textContent = state.room.waitingRoom
      ? (es ? "✓ Sala de Espera ACTIVA (clic = Admitir Directo)" : "✓ Waiting Room ON (click = Admit Directly)")
      : (es ? "⚡ Admitir Directo ACTIVO (clic = Sala de Espera)" : "⚡ Admit Directly ON (click = Waiting Room)");
    $("secToggleLock").textContent = state.room.locked
      ? (es ? "🔓 Desbloquear Reunión" : "🔓 Unlock Meeting")
      : (es ? "🔒 Bloquear Reunión" : "🔒 Lock Meeting");
    $("secToggleMuteEntry").textContent = state.room.muteOnEntry
      ? (es ? "✓ Silenciar al entrar: SÍ" : "✓ Mute Upon Entry: ON")
      : (es ? "🎙️ Silenciar al entrar: NO" : "🎙️ Mute Upon Entry: OFF");
    $("secTogglePartShare").textContent = state.room.allowParticipantShare
      ? (es ? "🖥️ Compartir pantalla: Todos" : "🖥️ Share Screen: All Participants")
      : (es ? "🔒 Compartir pantalla: Solo Anfitrión/Coanfitrión" : "🔒 Share Screen: Host & Co-Hosts Only");
    $("secToggleWbAll").textContent = state.room.wbAllowAll
      ? (es ? "📝 Pizarra: Todos pueden dibujar" : "📝 Whiteboard: Everyone Can Draw")
      : (es ? "📝 Pizarra: Solo Anfitrión/Coanfitrión" : "📝 Whiteboard: Host & Co-Hosts Only");
    const pol = state.room.chatPolicy || "everyone";
    const polMap = es
      ? { everyone: "Todos y Privados (DM)", public_only: "Solo Público (sin DM)", hosts_only: "Solo Anfitrión/Coanfitrión", disabled: "Desactivado" }
      : { everyone: "Everyone & Member DMs", public_only: "Public Only (no DMs)", hosts_only: "Host & Co-Hosts Only", disabled: "Disabled" };
    $("secCycleChat").textContent = `💬 Chat: ${polMap[pol] || pol}`;
    $("chatPolicyNotice").textContent = `Chat: ${polMap[pol] || pol}`;
  }

  function updateHostUI() {
    const mod = isModerator();
    document.querySelectorAll(".host-only").forEach((el) => el.classList.toggle("hidden", !state.isHost));
    document.querySelectorAll(".mod-only").forEach((el) => el.classList.toggle("hidden", !mod));
    $("btnReclaimHost").classList.toggle("hidden", !(state.hostAuthed && !state.isHost));
  }

  const SVG_MIC_ON = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9"><rect x="9" y="2" width="6" height="12" rx="3"/><path d="M5 10a7 7 0 0 0 14 0M12 17v5M8 22h8"/></svg>';
  const SVG_MIC_OFF = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9"><rect x="9" y="2" width="6" height="12" rx="3"/><path d="M5 10a7 7 0 0 0 14 0M12 17v5M8 22h8M3 3l18 18"/></svg>';
  const SVG_CAM_ON = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9"><rect x="2" y="6" width="14" height="12" rx="2.5"/><path d="m16 10 6-3v10l-6-3Z"/></svg>';
  const SVG_CAM_OFF = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9"><rect x="2" y="6" width="14" height="12" rx="2.5"/><path d="m16 10 6-3v10l-6-3ZM2 2l20 20"/></svg>';

  function updateCallLabels() {
    $("btnMic").classList.toggle("off", state.muted);
    $("icoMic").innerHTML = state.muted ? SVG_MIC_OFF : SVG_MIC_ON;
    $("lblMic").textContent = state.muted ? tr("unmute") : tr("mute");

    $("btnCam").classList.toggle("off", state.videoOff);
    $("icoCam").innerHTML = state.videoOff ? SVG_CAM_OFF : SVG_CAM_ON;
    $("lblCam").textContent = state.videoOff ? tr("start_video") : tr("stop_video");

    $("btnShare").classList.toggle("active-on", state.sharing);
    $("lblShare").textContent = state.sharing ? tr("stop_share") : tr("z_share");

    $("btnRecord").classList.toggle("recording", state.recActive);
    $("lblRec").textContent = state.recActive ? tr("stop_rec") : tr("z_record");
    $("btnPauseRec").classList.toggle("hidden", !state.recActive);
    $("lblPauseRec").textContent = state.recPaused ? tr("resume_rec") : tr("z_pause");
    $("badgeRec").classList.toggle("hidden", !state.recActive);

    $("btnLive").classList.toggle("recording", state.liveActive);
    $("btnStopLiveStream").classList.toggle("hidden", !state.liveActive);
    $("btnStartLiveStream").classList.toggle("hidden", state.liveActive);
  }

  // ==================== IN-CALL CONTROLS ====================

  function toggleMic(forceMuted = null) {
    state.muted = forceMuted === null ? !state.muted : Boolean(forceMuted);
    if (state.rawStream) state.rawStream.getAudioTracks().forEach((t) => (t.enabled = !state.muted));
    if (state.localStream) state.localStream.getAudioTracks().forEach((t) => (t.enabled = !state.muted));
    updatePreviewUI();
    updateCallLabels();
    sendWs({ type: "state", muted: state.muted });
  }

  async function toggleCamera(forceOff = null) {
    state.videoOff = forceOff === null ? !state.videoOff : Boolean(forceOff);
    await rebuildLocalOutgoingStream();
    updatePreviewUI();
    updateCallLabels();
    const me = state.peers.get(state.myPeerId);
    if (me) { me.videoOff = state.videoOff; updateTileMeta(me); }
    sendWs({ type: "state", videoOff: state.videoOff });
  }

  async function toggleScreenShare(forceStop = false) {
    if (state.sharing || forceStop) {
      if (state.screenStream) state.screenStream.getTracks().forEach((t) => t.stop());
      for (const [remoteId, senders] of state.screenSenders.entries()) {
        const pc = state.pcs.get(remoteId);
        if (pc) {
          for (const s of senders) { try { pc.removeTrack(s); } catch (_) {} }
        }
      }
      state.screenSenders.clear();
      state.screenStream = null;
      state.sharing = false;
      updateCallLabels();
      sendWs({ type: "screen_share", active: false, streamId: "" });
      await renegotiateAll();
      refreshStageLayout();
      return;
    }
    if (state.room && !state.room.allowParticipantShare && !isModerator()) {
      toast(state.brand === "bh" ? "Solo el anfitrión y coanfitriones pueden compartir pantalla." : "Only Host & Co-Hosts can share screen.");
      return;
    }
    try {
      const ds = await navigator.mediaDevices.getDisplayMedia({ video: true, audio: true });
      state.screenStream = ds;
      state.sharing = true;
      ds.getVideoTracks()[0].onended = () => { if (state.sharing) toggleScreenShare(true); };
      sendWs({ type: "screen_share", active: true, streamId: ds.id });
      for (const [remoteId, pc] of state.pcs.entries()) {
        const added = [];
        for (const t of ds.getTracks()) added.push(pc.addTrack(t, ds));
        state.screenSenders.set(remoteId, added);
      }
      await renegotiateAll();
      updateCallLabels();
      refreshStageLayout();
    } catch (_) {}
  }

  function toggleWhiteboard() {
    if (!isModerator()) {
      toast(state.brand === "bh" ? "Solo el anfitrión o coanfitrión puede abrir/cerrar la pizarra." : "Only Host or Co-Host can open/close the Whiteboard.");
      return;
    }
    sendWs({ type: window.WhiteboardEngine.isOpen() ? "wb_close" : "wb_open" });
  }

  function openRenameModal(peerId) {
    const p = state.peers.get(peerId);
    $("renamePeerId").value = peerId;
    $("inpRename").value = p ? p.name : "";
    openModal("modalRename");
    setTimeout(() => $("inpRename").focus(), 60);
  }

  function confirmRename() {
    const peerId = $("renamePeerId").value;
    const newName = $("inpRename").value.trim();
    if (!newName) return;
    sendWs({ type: "rename", peerId, name: newName });
    closeModal("modalRename");
  }

  // ==================== COMPOSITE VIDEO+AUDIO STREAM (FOR RECORDING & LIVE STREAMING) ====================

  function buildCompositeBroadcastStream() {
    if (!state.compCanvas) {
      state.compCanvas = document.createElement("canvas");
      state.compCanvas.width = 1280;
      state.compCanvas.height = 720;
      state.compCtx = state.compCanvas.getContext("2d");
    }
    const canvas = state.compCanvas;
    const ctx = state.compCtx;

    if (!state.compRaf) {
      const draw = () => {
        ctx.fillStyle = "#0d0d0f";
        ctx.fillRect(0, 0, canvas.width, canvas.height);
        const scrVid = $("screenShareVideo");
        const scrStageVisible = !$("screenShareStage").classList.contains("hidden") && scrVid && scrVid.readyState >= 2 && scrVid.videoWidth > 0;
        const wbOpen = window.WhiteboardEngine.isOpen() && !$("whiteboardStage").classList.contains("hidden");
        const vids = [...document.querySelectorAll("#callView .video-tile video")].filter((v) => v.readyState >= 2 && v.videoWidth > 0);
        // Match Zoom BH.png broadcast layout: centered top strip of up to 4 active speakers + huge slide/whiteboard below
        if (scrStageVisible || (wbOpen && window.WhiteboardEngine.getCanvas())) {
          const topH = vids.length ? 132 : 0;
          if (vids.length) {
            const show = vids.slice(0, 4);
            const tw = 216, th = 120, gap = 8;
            const totalW = show.length * tw + (show.length - 1) * gap;
            let sx = Math.max(8, (canvas.width - totalW) / 2);
            for (const v of show) {
              ctx.drawImage(v, sx, 6, tw, th);
              sx += tw + gap;
            }
          }
          const mainY = topH;
          const mainH = canvas.height - mainY;
          if (scrStageVisible) {
            // Preserve aspect ratio centered on pure black
            const vr = scrVid.videoWidth / Math.max(1, scrVid.videoHeight);
            const cr = canvas.width / mainH;
            let dw = canvas.width, dh = mainH, dx = 0, dy = mainY;
            if (vr > cr) { dh = canvas.width / vr; dy = mainY + (mainH - dh) / 2; }
            else { dw = mainH * vr; dx = (canvas.width - dw) / 2; }
            ctx.drawImage(scrVid, dx, dy, dw, dh);
            const ov = window.WhiteboardEngine.getOverlayCanvas();
            if (window.WhiteboardEngine.isOverlayActive() && ov) ctx.drawImage(ov, dx, dy, dw, dh);
          } else {
            ctx.drawImage(window.WhiteboardEngine.getCanvas(), 0, mainY, canvas.width, mainH);
          }
        } else if (vids.length === 0) {
          ctx.fillStyle = "#f3f6fb";
          ctx.font = "bold 38px Segoe UI, sans-serif";
          ctx.textAlign = "center";
          ctx.fillText(state.room ? state.room.title : BRANDS[state.brand].title, canvas.width / 2, canvas.height / 2);
        } else {
          const cols = Math.ceil(Math.sqrt(vids.length));
          const rows = Math.ceil(vids.length / cols);
          const cw = canvas.width / cols;
          const ch = canvas.height / rows;
          vids.forEach((v, idx) => {
            const c = idx % cols, r = Math.floor(idx / cols);
            ctx.drawImage(v, c * cw + 4, r * ch + 4, cw - 8, ch - 8);
          });
        }
        if (state.recActive || state.liveActive) state.compRaf = requestAnimationFrame(draw);
        else state.compRaf = null;
      };
      state.compRaf = requestAnimationFrame(draw);
    }

    const out = canvas.captureStream(25);
    // Mix local + remote audio tracks using Web Audio API
    try {
      const actx = new (window.AudioContext || window.webkitAudioContext)();
      const dest = actx.createMediaStreamDestination();
      const mix = (ms) => {
        if (ms && ms.getAudioTracks().length) {
          try { actx.createMediaStreamSource(new MediaStream([ms.getAudioTracks()[0]])).connect(dest); } catch (_) {}
        }
      };
      mix(state.localStream);
      for (const rs of state.streams.values()) mix(rs);
      // Add subtle silent oscillator so audio track is always alive for ffmpeg AAC/MP3
      const osc = actx.createOscillator();
      const gain = actx.createGain();
      gain.gain.value = 0.00001;
      osc.connect(gain).connect(dest);
      osc.start();
      dest.stream.getAudioTracks().forEach((t) => out.addTrack(t));
      state.compAudioCtx = actx;
    } catch (_) {}
    return out;
  }

  // ==================== START / PAUSE / STOP RECORDING -> SERVER MP4 + MP3 (IVOOX / YT / FB) ====================

  function startRecording() {
    if (state.recActive) return;
    state.recActive = true;
    state.recPaused = false;
    state.recChunks = [];
    const stream = buildCompositeBroadcastStream();
    const mime = MediaRecorder.isTypeSupported("video/webm;codecs=vp8,opus") ? "video/webm;codecs=vp8,opus" : "video/webm";
    const mr = new MediaRecorder(stream, { mimeType: mime, videoBitsPerSecond: 1_800_000 });
    state.recorder = mr;
    mr.ondataavailable = (e) => { if (e.data && e.data.size > 0) state.recChunks.push(e.data); };
    mr.onstop = async () => {
      const blob = new Blob(state.recChunks, { type: "video/webm" });
      state.recChunks = [];
      if (blob.size > 1000) await uploadRecordingBlob(blob);
    };
    mr.start(1000);
    state.recStartTs = Date.now();
    clearInterval(state.recTimerId);
    state.recTimerId = setInterval(() => {
      if (!state.recPaused) $("recTimer").textContent = fmtDuration(Math.floor((Date.now() - state.recStartTs) / 1000));
    }, 1000);
    updateCallLabels();
    toast(state.brand === "bh" ? "⏺️ Grabación iniciada (MP4 + MP3 iVoox al detener)" : "⏺️ Recording started (MP4 + iVoox MP3 on stop)");
  }

  function pauseResumeRecording() {
    if (!state.recorder || !state.recActive) return;
    if (!state.recPaused) { state.recorder.pause(); state.recPaused = true; }
    else { state.recorder.resume(); state.recPaused = false; }
    updateCallLabels();
  }

  function stopRecording() {
    if (!state.recActive) return;
    state.recActive = false;
    state.recPaused = false;
    clearInterval(state.recTimerId);
    if (state.recorder && state.recorder.state !== "inactive") state.recorder.stop();
    updateCallLabels();
  }

  async function uploadRecordingBlob(blob) {
    toast(state.brand === "bh" ? "Guardando y convirtiendo a MP4 + MP3 (iVoox)…" : "Saving & converting to MP4 + iVoox MP3…", 5000);
    const fd = new FormData();
    fd.append("title", state.room ? state.room.title : BRANDS[state.brand].defaultRoomTitle);
    fd.append("roomCode", state.room ? state.room.code : "meeting");
    fd.append("brand", state.brand);
    fd.append("file", blob, "recording.webm");
    try {
      const r = await fetch("/api/recordings", { method: "POST", body: fd });
      if (r.ok) toast(state.brand === "bh" ? "✅ Grabación guardada en pestaña Grabaciones (MP4 + MP3 iVoox)." : "✅ Saved in Recordings tab (MP4 + iVoox MP3).", 4500);
    } catch (_) {
      // Fallback local download
      const a = document.createElement("a");
      a.href = URL.createObjectURL(blob);
      a.download = `recording-${Date.now()}.webm`;
      a.click();
    }
  }

  // ==================== GO LIVE (YOUTUBE LIVE / FACEBOOK LIVE / CUSTOM RTMP) ====================

  function startLiveBroadcast() {
    if (!state.isHost || !state.room) return;
    const yt = $("liveChkYt").checked;
    const fb = $("liveChkFb").checked;
    const custom = $("liveChkCustom").checked;
    if (!yt && !fb && !custom) {
      $("liveModalStatus").textContent = "Select at least one destination.";
      return;
    }
    const proto = location.protocol === "https:" ? "wss:" : "ws:";
    const lws = new WebSocket(`${proto}//${location.host}/ws/stream`);
    state.liveWs = lws;
    $("liveModalStatus").textContent = "Connecting to ffmpeg RTMP bridge…";

    lws.onopen = () => {
      lws.send(JSON.stringify({
        room: state.room.code,
        hostToken: state.hostToken,
        youtube: yt,
        youtubeKey: $("liveKeyYt").value.trim(),
        facebook: fb,
        facebookKey: $("liveKeyFb").value.trim(),
        custom,
        customUrl: $("liveUrlCustom").value.trim(),
      }));
    };

    lws.onmessage = (ev) => {
      const m = JSON.parse(ev.data);
      if (m.type === "stream_started") {
        state.liveActive = true;
        const stream = buildCompositeBroadcastStream();
        const mime = MediaRecorder.isTypeSupported("video/webm;codecs=vp8,opus") ? "video/webm;codecs=vp8,opus" : "video/webm";
        const mr = new MediaRecorder(stream, { mimeType: mime, videoBitsPerSecond: 2_200_000 });
        state.liveRecorder = mr;
        mr.ondataavailable = (e) => {
          if (e.data && e.data.size > 0 && lws.readyState === WebSocket.OPEN) {
            e.data.arrayBuffer().then((buf) => lws.send(buf));
          }
        };
        mr.start(500);
        updateCallLabels();
        closeModal("modalLive");
        toast(`🔴 LIVE: ${(m.targets || []).join(" + ")}`, 4500);
      } else if (m.type === "stream_error") {
        $("liveModalStatus").textContent = "⚠ " + (m.message || "Stream failed");
        stopLiveBroadcast();
      }
    };

    lws.onclose = () => {
      if (state.liveActive) stopLiveBroadcast();
    };
  }

  function stopLiveBroadcast() {
    state.liveActive = false;
    if (state.liveRecorder && state.liveRecorder.state !== "inactive") {
      try { state.liveRecorder.stop(); } catch (_) {}
    }
    state.liveRecorder = null;
    if (state.liveWs && state.liveWs.readyState === WebSocket.OPEN) {
      try { state.liveWs.send(JSON.stringify({ type: "stop" })); state.liveWs.close(); } catch (_) {}
    }
    state.liveWs = null;
    updateCallLabels();
  }

  // ==================== TEARDOWN, MODALS & POPOVERS ====================

  function teardownCall(sendLeave = true) {
    if (state.recActive) stopRecording();
    if (state.liveActive) stopLiveBroadcast();
    if (state.sharing && state.screenStream) {
      state.screenStream.getTracks().forEach((t) => t.stop());
      state.screenStream = null;
      state.sharing = false;
    }
    if (sendLeave) sendWs({ type: "leave" });
    if (state.ws) { try { state.ws.close(); } catch (_) {} state.ws = null; }
    for (const id of [...state.pcs.keys()]) closePeerPc(id);
    state.peers.clear();
    state.remoteScreenStreams.clear();
    state.screenSenders.clear();
    state.waitingQueue = [];
    state.isHost = false;
    state.isCoHost = false;
    window.WhiteboardEngine.applyState({ open: false, allowAll: false, strokes: [] });
    clearInterval(state.callTimerId);
    closeAllPopovers();
    $("callView").classList.add("hidden");
    $("waitingView").classList.add("hidden");
    $("homeView").classList.remove("hidden");
    loadActiveRooms();
  }

  function openModal(id) { $(id).classList.remove("hidden"); }
  function closeModal(id) { $(id).classList.add("hidden"); }
  function closeAllPopovers() {
    document.querySelectorAll(".popover").forEach((p) => p.classList.add("hidden"));
  }
  function togglePopover(id) {
    const el = $(id);
    const wasHidden = el.classList.contains("hidden");
    closeAllPopovers();
    if (wasHidden) el.classList.remove("hidden");
  }

  function openPanel(tab) {
    state.panelOpen = true;
    state.panelTab = tab;
    $("sidePanel").classList.remove("hidden");
    $("tabBtnPeople").classList.toggle("active", tab === "people");
    $("tabBtnChat").classList.toggle("active", tab === "chat");
    $("panePeople").classList.toggle("hidden", tab !== "people");
    $("paneChat").classList.toggle("hidden", tab !== "chat");
    if (tab === "chat") { state.unreadChat = 0; updateChatBadges(); $("inpChat").focus(); }
  }

  // ==================== PWA INSTALL & BOOTSTRAP ====================

  async function triggerPwaInstall() {
    if (state.deferredInstallPrompt) {
      state.deferredInstallPrompt.prompt();
      await state.deferredInstallPrompt.userChoice;
      state.deferredInstallPrompt = null;
    } else {
      switchTab("download");
      toast(state.brand === "bh"
        ? "En Chrome/Edge usa el ícono Instalar en la barra de dirección, o descarga el instalador Windows/Mac abajo."
        : "Use your browser's Install App icon or download the Windows/Mac app below.", 5000);
    }
  }

  function startClock() {
    const tick = () => {
      const now = new Date();
      const loc = state.brand === "bh" ? "es-CL" : "en-US";
      $("homeClockTime").textContent = now.toLocaleTimeString(loc, { hour: "2-digit", minute: "2-digit" });
      $("homeClockDate").textContent = now.toLocaleDateString(loc, { weekday: "long", year: "numeric", month: "long", day: "numeric" });
    };
    tick();
    setInterval(tick, 10000);
  }

  function bindEvents() {
    // Host Login / Logout
    $("btnHostAuth").addEventListener("click", () => state.hostAuthed ? hostLogout() : promptHostLogin());
    $("btnSubmitHostLogin").addEventListener("click", submitHostLogin);
    $("inpHostPassword").addEventListener("keydown", (e) => { if (e.key === "Enter") submitHostLogin(); });

    // Brand switcher & tabs
    document.querySelectorAll("[data-brand-pick]").forEach((b) => b.addEventListener("click", () => {
      applyBrand(b.dataset.brandPick, true);
      loadSchedules();
      loadActiveRooms();
    }));
    document.querySelectorAll(".nav-tab").forEach((t) => t.addEventListener("click", () => switchTab(t.dataset.tab)));

    // Zoom 4 Home Tiles
    $("tileNewMeeting").addEventListener("click", () => startNewOrJoin(true));
    $("tileJoinMeeting").addEventListener("click", () => { $("inpRoomCode").focus(); $("inpRoomCode").scrollIntoView({ behavior: "smooth" }); });
    $("tileSchedule").addEventListener("click", () => switchTab("schedule"));
    $("tileGoLive").addEventListener("click", () => { state.openLiveAfterJoin = true; startNewOrJoin(true); });

    // Pre-join controls
    $("btnPreMic").addEventListener("click", () => toggleMic());
    $("btnPreCam").addEventListener("click", () => toggleCamera());
    $("btnPreVbg").addEventListener("click", () => openModal("modalVbg"));
    $("selPreCam").addEventListener("change", (e) => { state.selectedCamId = e.target.value; initPreviewMedia(); });
    $("selPreMic").addEventListener("change", (e) => { state.selectedMicId = e.target.value; initPreviewMedia(); });
    $("inpName").addEventListener("input", updatePreviewUI);
    $("inpRoomCode").addEventListener("input", updateDownloadLinks);

    $("btnModeDirect").addEventListener("click", () => {
      state.waitingRoomMode = false;
      $("btnModeDirect").classList.add("active");
      $("btnModeWaiting").classList.remove("active");
    });
    $("btnModeWaiting").addEventListener("click", () => {
      state.waitingRoomMode = true;
      $("btnModeWaiting").classList.add("active");
      $("btnModeDirect").classList.remove("active");
    });

    $("btnCreateStart").addEventListener("click", () => startNewOrJoin(true));
    $("btnJoinRoom").addEventListener("click", () => startNewOrJoin(false));
    $("btnQuickNewSched").addEventListener("click", () => switchTab("schedule"));
    $("btnRefreshRooms").addEventListener("click", loadActiveRooms);
    $("btnRefreshRecs").addEventListener("click", loadRecordings);
    $("btnCopyIvoox").addEventListener("click", () => copyText($("ivooxRssUrl").textContent, "iVoox RSS URL copied!"));
    $("btnSaveIntegrations").addEventListener("click", saveIntegrations);

    // PWA Install & Download bar
    $("btnInstallPwaBar").addEventListener("click", triggerPwaInstall);
    $("btnInstallPwaCard").addEventListener("click", triggerPwaInstall);
    $("btnOpenDlTabBar").addEventListener("click", () => switchTab("download"));

    // Schedule form & delegation
    $("schRecurrence").addEventListener("change", updateRecurrenceVisibility);
    document.querySelectorAll("#schDayPills .day-pill").forEach((b) => b.addEventListener("click", () => b.classList.toggle("active")));
    $("btnSaveSchedule").addEventListener("click", saveSchedule);
    $("btnResetSchedule").addEventListener("click", resetScheduleForm);

    document.addEventListener("click", async (e) => {
      const t = e.target.closest("button");
      if (!t) return;

      if (t.dataset.vbg) { selectVirtualBg(t.dataset.vbg); return; }
      if (t.dataset.closeModal) { closeModal(t.dataset.closeModal); return; }
      if (t.dataset.joinCode) { $("inpRoomCode").value = t.dataset.joinCode; startNewOrJoin(false); return; }

      if (t.dataset.schStart) {
        const s = state.schedules.find((x) => x.id === t.dataset.schStart);
        if (s) startNewOrJoin(true, s);
        return;
      }
      if (t.dataset.schCopy) {
        const s = state.schedules.find((x) => x.id === t.dataset.schCopy);
        if (s) copyText(buildFullInviteText(s.title, s.code, s.passcode, s.brand, formatScheduleWhen(s)), tr("copy_invite") + " ✓");
        return;
      }
      if (t.dataset.schEdit) {
        const s = state.schedules.find((x) => x.id === t.dataset.schEdit);
        if (s) {
          switchTab("schedule");
          $("schId").value = s.id; $("schTitle").value = s.title; $("schCode").value = s.code;
          $("schPasscode").value = s.passcode || ""; $("schRecurrence").value = s.recurrence || "weekly";
          $("schDate").value = s.date || ""; $("schTime").value = s.time || "11:00";
          $("schDuration").value = s.durationMin || 60; $("schWaiting").checked = Boolean(s.waitingRoom);
          $("schAutoRec").checked = Boolean(s.autoRecord); $("schNotes").value = s.notes || "";
          document.querySelectorAll("#schDayPills .day-pill").forEach((p) => p.classList.toggle("active", (s.days || []).includes(Number(p.dataset.day))));
          updateRecurrenceVisibility();
        }
        return;
      }
      if (t.dataset.schDel) {
        const dr = await fetch(`/api/schedules/${encodeURIComponent(t.dataset.schDel)}`, { method: "DELETE" });
        if (dr.status === 401) { promptHostLogin(() => fetch(`/api/schedules/${encodeURIComponent(t.dataset.schDel)}`, { method: "DELETE" }).then(loadSchedules)); return; }
        loadSchedules();
        return;
      }
      if (t.dataset.pubId) {
        const res = await fetch(`/api/recordings/${encodeURIComponent(t.dataset.pubId)}/publish`, {
          method: "POST", headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ target: t.dataset.pubTarget, enabled: true }),
        });
        const d = await res.json();
        toast(d.result?.message || d.result?.url || d.rssUrl || "Updated!", 5000);
        loadRecordings();
        return;
      }
      if (t.dataset.cam) { state.selectedCamId = t.dataset.cam; closeAllPopovers(); initPreviewMedia(); return; }
      if (t.dataset.mic) { state.selectedMicId = t.dataset.mic; closeAllPopovers(); initPreviewMedia(); return; }
      if (t.dataset.pDm) {
        openPanel("chat");
        const sel = $("selChatTarget");
        if ([...sel.options].some((o) => o.value === t.dataset.pDm)) sel.value = t.dataset.pDm;
        $("inpChat").focus();
        return;
      }
      if (t.dataset.pSpot) {
        const cur = state.room?.spotlightId === t.dataset.pSpot ? "" : t.dataset.pSpot;
        sendWs({ type: "host_spotlight", peerId: cur });
        return;
      }
      if (t.dataset.pRename) { openRenameModal(t.dataset.pRename); return; }
      if (t.dataset.pMute) {
        const p = state.peers.get(t.dataset.pMute);
        sendWs({ type: (p && p.muted) ? "host_ask_unmute" : "host_mute", peerId: t.dataset.pMute });
        return;
      }
      if (t.dataset.pStopvid) { sendWs({ type: "host_stop_video", peerId: t.dataset.pStopvid }); return; }
      if (t.dataset.pLower) { sendWs({ type: "host_lower_hand", peerId: t.dataset.pLower }); return; }
      if (t.dataset.pCohost) {
        const isCur = t.dataset.curCohost === "1";
        sendWs({ type: isCur ? "remove_cohost" : "make_cohost", peerId: t.dataset.pCohost });
        return;
      }
      if (t.dataset.pMakehost) {
        const p = state.peers.get(t.dataset.pMakehost);
        const ok = window.confirm(state.brand === "bh"
          ? `¿Transferir el rol de Anfitrión a ${p?.name || ""}? Tú pasarás a Coanfitrión.`
          : `Transfer Host role to ${p?.name || ""}? You will remain Co-Host.`);
        if (ok) sendWs({ type: "make_host", peerId: t.dataset.pMakehost });
        return;
      }
      if (t.dataset.pKick) { sendWs({ type: "host_kick", peerId: t.dataset.pKick }); return; }
      if (t.dataset.wAdmit) { sendWs({ type: "admit", peerId: t.dataset.wAdmit }); return; }
      if (t.dataset.wDeny) { sendWs({ type: "deny", peerId: t.dataset.wDeny }); return; }
      if (t.dataset.emoji) { sendWs({ type: "reaction", emoji: t.dataset.emoji }); closeAllPopovers(); return; }
      if (t.dataset.wbTool) {
        document.querySelectorAll(".wb-tool").forEach((b) => b.classList.toggle("active", b === t));
        window.WhiteboardEngine.setTool(t.dataset.wbTool);
        return;
      }
      if (t.dataset.wbColor) {
        document.querySelectorAll(".wb-col").forEach((b) => b.classList.toggle("active", b === t));
        window.WhiteboardEngine.setColor(t.dataset.wbColor);
        return;
      }
      if (t.dataset.wbSize) {
        document.querySelectorAll(".wb-sz").forEach((b) => b.classList.toggle("active", b === t));
        window.WhiteboardEngine.setWidth(Number(t.dataset.wbSize));
        return;
      }
    });

    // Custom virtual background file upload
    $("inpVbgFile").addEventListener("change", (e) => {
      const f = e.target.files?.[0];
      if (!f) return;
      const reader = new FileReader();
      reader.onload = () => {
        window.VirtualBgEngine.setCustomImage(reader.result);
        selectVirtualBg("custom");
      };
      reader.readAsDataURL(f);
    });

    // Waiting Room cancel
    $("btnCancelWait").addEventListener("click", () => teardownCall(true));

    // In-Call Top Bar
    $("btnCopyTopInvite").addEventListener("click", () => {
      if (state.room) copyText(buildFullInviteText(state.room.title, state.room.code, "", state.brand), tr("copy_invite") + " ✓");
    });
    $("btnTopRenameMe").addEventListener("click", () => openRenameModal(state.myPeerId));
    $("btnViewGallery").addEventListener("click", () => { state.viewMode = "gallery"; state.spotlightId = null; refreshStageLayout(); });
    $("btnViewSpeaker").addEventListener("click", () => { state.viewMode = "speaker"; refreshStageLayout(); });
    $("btnFullscreen").addEventListener("click", () => {
      if (!document.fullscreenElement) $("callView").requestFullscreen?.();
      else document.exitFullscreen?.();
    });
    $("btnCallDownloadApp").addEventListener("click", triggerPwaInstall);

    // Waiting Room banner & panel buttons
    $("btnBannerAdmitAll").addEventListener("click", () => sendWs({ type: "admit_all" }));
    $("btnAdmitAllPanel").addEventListener("click", () => sendWs({ type: "admit_all" }));
    $("btnBannerView").addEventListener("click", () => openPanel("people"));

    // Side Panel
    $("tabBtnPeople").addEventListener("click", () => openPanel("people"));
    $("tabBtnChat").addEventListener("click", () => openPanel("chat"));
    $("btnClosePanel").addEventListener("click", () => { state.panelOpen = false; $("sidePanel").classList.add("hidden"); });
    $("btnPanelInvite").addEventListener("click", () => {
      if (state.room) copyText(buildFullInviteText(state.room.title, state.room.code, "", state.brand), tr("copy_invite") + " ✓");
    });
    $("btnPanelMuteAll").addEventListener("click", () => sendWs({ type: "host_mute_all" }));
    $("chatForm").addEventListener("submit", (e) => {
      e.preventDefault();
      const txt = $("inpChat").value.trim();
      if (!txt) return;
      sendWs({ type: "chat", text: txt, to: $("selChatTarget").value || "" });
      $("inpChat").value = "";
    });

    // Top filmstrip scroll arrows & horizontal mouse-wheel scrolling
    $("btnStripLeft").addEventListener("click", () => { $("videoGrid").scrollBy({ left: -240, behavior: "smooth" }); });
    $("btnStripRight").addEventListener("click", () => { $("videoGrid").scrollBy({ left: 240, behavior: "smooth" }); });
    $("videoGrid").addEventListener("wheel", (e) => {
      if ($("stageWrap").classList.contains("top-strip-mode") && Math.abs(e.deltaY) > 0) {
        e.preventDefault();
        $("videoGrid").scrollLeft += e.deltaY;
      }
    }, { passive: false });

    // Shared Screen controls + draggable top strip resizer + floating Annotate pen
    $("btnScreenFit").addEventListener("click", () => {
      $("screenShareVideo").closest(".screen-video-wrap").classList.toggle("fill-mode");
    });
    $("btnStopRemoteShare").addEventListener("click", () => sendWs({ type: "host_stop_share" }));

    // Drag to resize top filmstrip height (88px..240px) like Zoom
    (() => {
      const handle = $("stripResizer");
      let dragging = false;
      handle.addEventListener("pointerdown", (e) => { dragging = true; e.preventDefault(); });
      window.addEventListener("pointermove", (e) => {
        if (!dragging) return;
        const top = $("filmstripBar").getBoundingClientRect().top;
        const h = Math.max(88, Math.min(240, Math.round(e.clientY - top)));
        $("stageWrap").style.setProperty("--strip-h", `${h}px`);
        window.WhiteboardEngine.resize();
      });
      window.addEventListener("pointerup", () => { dragging = false; });
    })();

    // Whiteboard toolbar + Floating Annotate-on-Screen overlay
    window.WhiteboardEngine.init($("wbCanvas"), sendWs, () => isModerator() || window.WhiteboardEngine.isAllowAll());
    window.WhiteboardEngine.attachOverlay($("screenAnnotCanvas"));
    $("btnFloatAnnotate").addEventListener("click", () => {
      const next = !window.WhiteboardEngine.isOverlayActive();
      window.WhiteboardEngine.setOverlayActive(next);
      $("btnFloatAnnotate").classList.toggle("active", next);
      $("screenAnnotCanvas").classList.toggle("hidden", !next);
      $("screenAnnotBar").classList.toggle("hidden", !next);
      if (next) window.WhiteboardEngine.setColor("#fde047");
    });
    $("btnAnnotClear").addEventListener("click", () => sendWs({ type: "wb_clear", scope: isModerator() ? "all" : "mine" }));

    // Real-time Active Speaker green-border detection (local mic + remote peers every 180ms)
    let _spkAudioCtx = null;
    const _analysers = new Map();
    setInterval(() => {
      if ($("callView").classList.contains("hidden")) return;
      try {
        if (!_spkAudioCtx) _spkAudioCtx = new (window.AudioContext || window.webkitAudioContext)();
        const checkStream = (pid, stream, muted) => {
          const tile = document.querySelector(`.video-tile[data-peer="${pid}"]`);
          if (!tile) return;
          if (muted || !stream || !stream.getAudioTracks().length) { tile.classList.remove("speaking"); return; }
          const track = stream.getAudioTracks()[0];
          let entry = _analysers.get(pid);
          if (!entry || entry.trackId !== track.id) {
            const src = _spkAudioCtx.createMediaStreamSource(new MediaStream([track]));
            const an = _spkAudioCtx.createAnalyser();
            an.fftSize = 256;
            src.connect(an);
            entry = { trackId: track.id, an, buf: new Uint8Array(an.fftSize) };
            _analysers.set(pid, entry);
          }
          entry.an.getByteTimeDomainData(entry.buf);
          let sum = 0;
          for (let i = 0; i < entry.buf.length; i++) { const d = (entry.buf[i] - 128) / 128; sum += d * d; }
          const rms = Math.sqrt(sum / entry.buf.length);
          tile.classList.toggle("speaking", rms > 0.035);
        };
        if (state.myPeerId) checkStream(state.myPeerId, state.localStream, state.muted);
        for (const [pid, ms] of state.streams.entries()) {
          const p = state.peers.get(pid);
          checkStream(pid, ms, Boolean(p && p.muted));
        }
      } catch (_) {}
    }, 180);
    $("btnWhiteboard").addEventListener("click", toggleWhiteboard);
    $("btnWbUndo").addEventListener("click", () => sendWs({ type: "wb_undo" }));
    $("btnWbClearMine").addEventListener("click", () => sendWs({ type: "wb_clear", scope: "mine" }));
    $("btnWbClearAll").addEventListener("click", () => sendWs({ type: "wb_clear", scope: "all" }));
    $("btnWbAllowAll").addEventListener("click", () => sendWs({ type: "wb_settings", allowAll: !window.WhiteboardEngine.isAllowAll() }));
    $("btnWbTheme").addEventListener("click", () => sendWs({ type: "wb_settings", theme: window.WhiteboardEngine.getTheme() === "dark" ? "light" : "dark" }));
    $("btnWbSave").addEventListener("click", () => window.WhiteboardEngine.downloadPng());
    $("btnWbClose").addEventListener("click", () => sendWs({ type: "wb_close" }));

    // Reclaim Host, Save Chat, Ask-to-Unmute
    $("btnReclaimHost").addEventListener("click", () => sendWs({ type: "reclaim_host" }));
    $("btnSaveChat").addEventListener("click", saveChatTranscript);
    $("btnAcceptUnmute").addEventListener("click", () => {
      closeModal("modalAskUnmute");
      if (state.muted) toggleMic(false);
    });

    // Zoom Bottom Bar
    $("btnMic").addEventListener("click", () => toggleMic());
    $("btnMicMenu").addEventListener("click", () => { populateDevices(); togglePopover("popAudio"); });
    $("btnCam").addEventListener("click", () => toggleCamera());
    $("btnCamMenu").addEventListener("click", () => { populateDevices(); togglePopover("popVideo"); });
    $("btnPopOpenVbg").addEventListener("click", () => { closeAllPopovers(); openModal("modalVbg"); });
    $("btnSecurity").addEventListener("click", () => togglePopover("popSecurity"));
    $("secToggleWaiting").addEventListener("click", () => {
      sendWs({ type: "host_settings", waitingRoom: !state.room?.waitingRoom });
      closeAllPopovers();
    });
    $("secToggleLock").addEventListener("click", () => {
      sendWs({ type: "host_settings", locked: !state.room?.locked });
      closeAllPopovers();
    });
    $("secToggleMuteEntry").addEventListener("click", () => {
      sendWs({ type: "host_settings", muteOnEntry: !state.room?.muteOnEntry });
      closeAllPopovers();
    });
    $("secTogglePartShare").addEventListener("click", () => {
      sendWs({ type: "host_settings", allowParticipantShare: !state.room?.allowParticipantShare });
      closeAllPopovers();
    });
    $("secToggleWbAll").addEventListener("click", () => {
      sendWs({ type: "host_settings", wbAllowAll: !state.room?.wbAllowAll });
      closeAllPopovers();
    });
    $("secCycleChat").addEventListener("click", () => {
      const order = ["everyone", "public_only", "hosts_only", "disabled"];
      const cur = state.room?.chatPolicy || "everyone";
      const nxt = order[(order.indexOf(cur) + 1) % order.length];
      sendWs({ type: "host_settings", chatPolicy: nxt });
    });
    $("secMuteAll").addEventListener("click", () => { sendWs({ type: "host_mute_all" }); closeAllPopovers(); });
    $("secLowerHands").addEventListener("click", () => { sendWs({ type: "host_lower_all_hands" }); closeAllPopovers(); });
    $("secClearSpot").addEventListener("click", () => { sendWs({ type: "host_spotlight", peerId: "" }); closeAllPopovers(); });
    $("secCopyInvite").addEventListener("click", () => {
      if (state.room) copyText(buildFullInviteText(state.room.title, state.room.code, "", state.brand), tr("copy_invite") + " ✓");
      closeAllPopovers();
    });

    $("btnPeople").addEventListener("click", () => {
      if (state.panelOpen && state.panelTab === "people") { state.panelOpen = false; $("sidePanel").classList.add("hidden"); }
      else openPanel("people");
    });
    $("btnChat").addEventListener("click", () => {
      if (state.panelOpen && state.panelTab === "chat") { state.panelOpen = false; $("sidePanel").classList.add("hidden"); }
      else openPanel("chat");
    });
    $("btnShare").addEventListener("click", () => toggleScreenShare(false));
    $("btnRecord").addEventListener("click", () => state.recActive ? stopRecording() : startRecording());
    $("btnPauseRec").addEventListener("click", pauseResumeRecording);
    $("btnLive").addEventListener("click", () => openModal("modalLive"));
    $("btnStartLiveStream").addEventListener("click", startLiveBroadcast);
    $("btnStopLiveStream").addEventListener("click", () => { stopLiveBroadcast(); closeModal("modalLive"); });
    $("btnVbg").addEventListener("click", () => openModal("modalVbg"));
    $("btnReact").addEventListener("click", () => togglePopover("popReactions"));
    $("btnToggleHand").addEventListener("click", () => {
      state.handRaised = !state.handRaised;
      sendWs({ type: "state", handRaised: state.handRaised });
      closeAllPopovers();
    });
    $("btnRenameBar").addEventListener("click", () => openRenameModal(state.myPeerId));
    $("btnConfirmRename").addEventListener("click", confirmRename);
    $("inpRename").addEventListener("keydown", (e) => { if (e.key === "Enter") confirmRename(); });

    $("btnLeave").addEventListener("click", () => {
      if (state.isHost) togglePopover("popLeave");
      else teardownCall(true);
    });
    $("btnLeaveOnly").addEventListener("click", () => teardownCall(true));
    $("btnEndForAll").addEventListener("click", () => { sendWs({ type: "host_end" }); teardownCall(false); });

    // Push-to-talk (hold Space while muted outside inputs)
    window.addEventListener("keydown", (e) => {
      if (e.code === "Space" && !$("callView").classList.contains("hidden") && !/INPUT|TEXTAREA|SELECT/.test(document.activeElement.tagName)) {
        if (state.muted && !e.repeat) { state._ptt = true; toggleMic(false); }
      }
    });
    window.addEventListener("keyup", (e) => {
      if (e.code === "Space" && state._ptt) { state._ptt = false; toggleMic(true); }
    });
  }

  async function boot() {
    if ("serviceWorker" in navigator) {
      navigator.serviceWorker.register("/sw.js").catch(() => {});
    }
    window.addEventListener("beforeinstallprompt", (e) => {
      e.preventDefault();
      state.deferredInstallPrompt = e;
      $("inviteInstallBar").classList.remove("hidden");
    });

    const params = new URLSearchParams(window.location.search);
    const savedBrand = (() => { try { return localStorage.getItem("meetings_brand"); } catch (_) { return null; } })();
    const initBrand = params.get("brand") || savedBrand || "alertness";
    const initRoom = params.get("room") || "";
    const savedName = (() => { try { return localStorage.getItem("meetings_name"); } catch (_) { return ""; } })();
    if (savedName) $("inpName").value = savedName;
    if (initRoom) {
      $("inpRoomCode").value = initRoom;
      $("inviteInstallBar").classList.remove("hidden");
    }
    if (window.location.hash === "#download") switchTab("download");

    applyBrand(initBrand, false);
    resetScheduleForm();
    bindEvents();
    startClock();
    await refreshAuthStatus();
    initPreviewMedia();
    loadSchedules();
    loadActiveRooms();

    try {
      const h = await (await fetch("/api/health")).json();
      const lanPart = h.httpsUrl ? `LAN HTTPS: ${h.httpsUrl}` : `Local: ${h.httpUrl}`;
      $("lanNotice").textContent = `${lanPart}  •  ffmpeg: ${h.ffmpegReady ? "OK" : "missing"}`;
    } catch (_) {}
  }

  boot();
})();
