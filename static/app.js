(() => {
  "use strict";

  const BRANDS = {
    bh: {
      id: "bh", lang: "es", crest: "BH",
      title: "Reuniones Bautistas Históricos",
      sub: "Videoconferencias, Cultos en Vivo y Estudios Bíblicos",
      defaultRoomTitle: "Reunión Bautistas Históricos",
      schedulePlaceholder: "Culto Dominical / Estudio Bíblico", codePlaceholder: "culto-dominical",
      icon: "/static/icon-bh-192.png?v=2",
      theme: "#0c1726",
    },
    alertness: {
      id: "alertness", lang: "en", crest: "A",
      title: "Alertness Meetings",
      sub: "HD Video Meetings, Recording & Live Broadcast Studio",
      defaultRoomTitle: "Avance de Asesoría",
      schedulePlaceholder: "Avance de Asesoría / Consulting Progress Review", codePlaceholder: "avance-asesoria",
      icon: "/static/icon-aai-192.png?v=1",
      crestImg: "/static/icon-aai-192.png?v=1",
      theme: "#081320",
    },
    ab: {
      id: "ab", lang: "en", crest: "AB",
      title: "Alertness Books Meetings",
      sub: "Author Talks, Readings & Book Studies",
      defaultRoomTitle: "Alertness Books Meeting",
      schedulePlaceholder: "Author Q&A / Book Study", codePlaceholder: "club-de-lectura",
      icon: "/static/icon-alertness-192.png",
      theme: "#1a1208",
    },
  };

  const I18N = {
    es: {
      nav_home: "Inicio", nav_schedule: "Horarios y Reuniones", nav_recordings: "Grabaciones",
      nav_integrations: "En Vivo y Subidas", nav_download: "Descargar App",
      install_app_now: "Instalar App", phone_pc_apps: "Celular / PC",
      tile_new: "Nueva Reunión", tile_join: "Unirse", tile_schedule: "Programar", tile_golive: "Transmitir en Vivo",
      camera_off: "Cámara apagada", start_or_join: "Iniciar o Unirse a una Reunión",
      lbl_name: "Tu Nombre", lbl_room: "ID de Sala o Enlace (vacío = reunión principal)",
      lbl_title: "Tema de la Reunión", lbl_passcode: "Clave (opcional)",
      lbl_admission: "Ingreso de Invitados:", admit_direct: "Admitir Directo", admit_waiting: "Sala de Espera",
      btn_start_now: "Iniciar Reunión", btn_join_now: "Unirse", btn_enter_guest: "Unirse ahora",
      need_name: "Escribe tu nombre para entrar.", other_room: "¿Te dieron otro código de sala?",
      cap_history: "Historial", cap_history_title: "Subtítulos de esta reunión", cap_history_empty: "Todavía no hay subtítulos.", close: "Cerrar",
      lbl_bh_room: "Sala", bh_room_1: "Sala BH 1", bh_room_2: "Sala BH 2", bh_room_3: "Sala BH 3",
      wants_present: "Quiero compartir páginas del himnario (pedir permiso al anfitrión)",
      pres_photo: "📷 Fotografiar página", wants_present_badge: "pide presentar",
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
      z_wb: "Pizarra", z_present: "Slides / Sonido", z_hand: "Mano", z_hand_down: "Bajar Mano",
      stop_present: "Cerrar Diapositiva",
      pres_modal_title: "Diapositivas, Himnario, Texto en Pantalla y Música",
      pres_tab_slides: "📊 Diapositivas / Archivos", pres_tab_text: "📜 Texto / Himno", pres_tab_audio: "🎹 Órgano / Piano / Audio",
      pres_slides_sub: "Sube PDFs, imágenes, páginas del himnario, láminas de griego/hebreo o audios MP3/WAV y haz clic para proyectarlos.",
      pres_upload_files: "+ Subir Diapositivas / PDF / Himnario / Audio",
      pres_text_mode: "Modo en Pantalla", pres_text_title: "Título / Himno / Cita Bíblica",
      pres_text_body: "Letra, Puntos del Sermón o Texto en Griego / Hebreo",
      pres_show_screen: "Mostrar en Pantalla", pres_hide_screen: "Quitar Texto",
      pres_audio_sub: "Reproduce acompañamiento de Órgano o Piano desde himnos clásicos, archivos MusicXML, notas o pistas MP3/WAV.",
      pres_instrument: "Instrumento", pres_bpm: "Tempo (BPM)", pres_hymn_tune: "Himno Clásico",
      pres_notes_lbl: "Notas (de MusicXML o escritas, ej. G4:2 A4:1 B4:1 C5:2)",
      pres_play_music: "▶ Reproducir para Todos", pres_stop_music: "⏹ Detener Música",
      chat_voice_btn: "🎙️ Nota de Voz", chat_video_btn: "🎥 Nota de Video",
      clip_send_chat: "Enviar al Chat", clip_save: "⬇ Guardar",
      z_record: "Grabar", z_pause: "Pausar", z_live: "En Vivo", z_vbg: "Fondo",
      z_react: "Reacciones", z_rename: "Renombrar", z_end: "Finalizar",
      show_pw: "Mostrar contraseña",
      int_channels_sub: "Pega una sola vez la clave de transmisión (Stream Key) de cada canal. BH marca por defecto BH YouTube + BH iVoox + Disco Local; Alertness marca Alertness Books Facebook.",
      chg_pw_sub: "Cambia la contraseña de anfitrión en vivo (se aplica al instante; también usable desde adminBH.php y alertnessai.com).",
      cur_pw_lbl: "Contraseña Actual", new_pw_lbl: "Nueva Contraseña (mín. 12 caracteres)", btn_change_pw: "Cambiar Contraseña",
      live_extra_sites: "✍️ Ingresar a mano hasta 3 destinos más (YouTube, Facebook, iVoox o RTMP)",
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
      lbl_site_pw: "Contraseña de ingreso",
      site_pw_needed: "Escribe la contraseña de ingreso de la reunión.",
      site_pw_bad: "Contraseña de ingreso incorrecta.",
      site_pw_wait: "Demasiados intentos. Espera un minuto y vuelve a intentar.",
      days_short: ["Dom", "Lun", "Mar", "Mié", "Jue", "Vie", "Sáb"],
    },
    en: {
      nav_home: "Home", nav_schedule: "Meetings", nav_recordings: "Recordings",
      nav_integrations: "Live & Uploads", nav_download: "Download App",
      install_app_now: "Install App", phone_pc_apps: "Phone / PC",
      tile_new: "New Meeting", tile_join: "Join", tile_schedule: "Schedule", tile_golive: "Go Live",
      camera_off: "Camera Off", start_or_join: "Start or Join a Meeting",
      lbl_name: "Your Name", lbl_room: "Meeting ID / Link (blank = main meeting)",
      lbl_title: "Meeting Topic", lbl_passcode: "Passcode (optional)",
      lbl_admission: "Guest Admission:", admit_direct: "Admit Directly", admit_waiting: "Waiting Room",
      btn_start_now: "Start Meeting", btn_join_now: "Join", btn_enter_guest: "Join now",
      need_name: "Type your name to enter.", other_room: "Were you given another meeting code?",
      cap_history: "History", cap_history_title: "Subtitles of this meeting", cap_history_empty: "No subtitles yet.", close: "Close",
      lbl_bh_room: "Room", bh_room_1: "BH Room 1", bh_room_2: "BH Room 2", bh_room_3: "BH Room 3",
      wants_present: "I want to share hymnal pages (ask the host for permission)",
      pres_photo: "📷 Photograph a page", wants_present_badge: "asks to present",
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
      z_security: "Host tools", z_people: "Participants", z_chat: "Chat", z_share: "Share",
      z_wb: "Whiteboard", z_present: "Slides / Sound", z_hand: "Raise Hand", z_hand_down: "Lower Hand",
      stop_present: "Stop Slide",
      pres_modal_title: "Slides, Hymnal, On-Screen Text & Worship Sound",
      pres_tab_slides: "📊 Slides / Files", pres_tab_text: "📜 Text / Hymn", pres_tab_audio: "🎹 Organ / Piano / Sound",
      pres_slides_sub: "Upload PDFs, images, hymnal pages, Greek/Hebrew slides, or MP3/WAV tracks, then click any slide to show it on screen.",
      pres_upload_files: "+ Upload Slides / PDF / Hymnal / Audio",
      pres_text_mode: "Display Mode", pres_text_title: "Title / Hymn Name / Verse Reference",
      pres_text_body: "Lyrics, Sermon Points, or Greek / Hebrew Text",
      pres_show_screen: "Show on Screen", pres_hide_screen: "Clear Text",
      pres_audio_sub: "Play church Pipe Organ or Grand Piano accompaniment from classic hymn tunes, uploaded MusicXML, notes, or MP3/WAV tracks.",
      pres_instrument: "Instrument", pres_bpm: "Tempo (BPM)", pres_hymn_tune: "Classic Hymn Tune",
      pres_notes_lbl: "Notes (from MusicXML or typed, e.g. G4:2 A4:1 B4:1 C5:2)",
      pres_play_music: "▶ Play for Everyone", pres_stop_music: "⏹ Stop Music",
      chat_voice_btn: "🎙️ Voice Note", chat_video_btn: "🎥 Video Note",
      clip_send_chat: "Send to Chat", clip_save: "⬇ Save",
      z_record: "Record", z_pause: "Pause", z_live: "Go Live", z_vbg: "Background",
      z_react: "React", z_rename: "Rename", z_end: "Leave",
      show_pw: "Show password",
      int_channels_sub: "Paste each channel's Stream Key once. BH defaults to BH YouTube + BH iVoox + Local Disk; Alertness defaults to Alertness Books Facebook.",
      chg_pw_sub: "Change the Host Admin password live (takes effect immediately; also callable by adminBH.php & alertnessai.com).",
      cur_pw_lbl: "Current Password", new_pw_lbl: "New Password (min 8 chars)", btn_change_pw: "Change Host Password",
      live_extra_sites: "✍️ Enter up to 3 more destinations by hand (YouTube, Facebook, iVoox or RTMP)",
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
      lbl_site_pw: "Entry password",
      site_pw_needed: "Enter the meeting's entry password.",
      site_pw_bad: "Wrong entry password.",
      site_pw_wait: "Too many tries. Please wait a minute and try again.",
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
    nsOn: true,  // background-noise filter (RNNoise); per device, remembered
    waitingRoomMode: false,  // John 30 Nov: Admit Directly by default; the host can choose the Waiting Room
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
    canPresent: false,
    hostToken: null,
    presenterToken: null,
    slides: [],
    activeSlide: null,
    textOverlay: null,
    audioState: null,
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
    recPublishIvoox: false,
    recActiveLabels: [],
    // Live RTMP Streaming & Integrations cache
    liveWs: null,
    liveRecorder: null,
    liveActive: false,
    modToken: null,        // host + co-hosts: go live / upload recordings without the host login
    capTicket: null,       // authorises this person's own subtitle audio
    captions: { available: false, active: false, langs: [] },
    capRead: "",           // subtitle language I read ("" = off)
    capSpeak: "",          // native language ("" = detect)
    capAlso: [],           // other languages I may speak (John 30 Nov)
    capLines: [],
    capHist: [],
    reconnect: { on: false, tries: 0, asHost: false },  // John 1 Dec: auto-reconnect after a dropped connection
    capStat: new Map(),    // hosts only: every participant's subtitle settings (John 1 Dec)
    capLive: new Map(),    // hosts only: last transcribed phrase per speaker {at, status, missing}
    capHeard: new Map(),   // hosts only: when each reader last received a subtitle
    capCapSent: null, capStatAsked: false, ccFrame: 0,
    integrationsCache: null,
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
    recPublishIvoox: false,
    recDestLabels: [],
    integrations: null,
    clipRecorder: null,
    clipKind: null,
    clipStream: null,
    clipChunks: [],
    clipBlob: null,
    clipTimerId: null,
    clipStartTs: 0,
  };

  function saveDisplayName(nm) {
    const clean = (nm || "").trim().slice(0, 50);
    if (!clean) return;
    try {
      localStorage.setItem("meetings_name", clean);
      localStorage.setItem(`meetings_name_${state.brand}`, clean);
    } catch (_) {}
  }

  function loadSavedDisplayName(brandId) {
    try {
      return localStorage.getItem(`meetings_name_${brandId}`) || localStorage.getItem("meetings_name") || "";
    } catch (_) {
      return "";
    }
  }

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
    if (/^rtmps?:|live-api|facebook\.com|youtube\.com|youtu\.be|ivoox/i.test(v)) return "";  // a stream address is not a room
    try {
      if (v.includes("http://") || v.includes("https://")) {
        const u = new URL(v);
        return (u.searchParams.get("room") || u.pathname.replace(/^\/room\//, "").replace(/^\/+/, "")).trim();
      }
    } catch (_) {}
    return v.replace(/[^a-zA-Z0-9_-]/g, "").toLowerCase();
  }

  // ==================== BRANDING & NAVIGATION ====================

  // John 2 Dec 2026: BH has three fixed rooms (dropdown). The room box stays the single source of the code:
  // on BH it always holds one of the three; leaving BH clears a BH room from it.
  const BH_ROOMS = ["reunion-bh", "reunion-bh-2", "reunion-bh-3"];
  function syncBhRoom() {
    const box = $("inpRoomCode"), sel = $("selBhRoom");
    if (!box || !sel) return;
    const cur = parseRoomCode(box.value);
    if (state.brand === "bh") {
      const code = BH_ROOMS.includes(cur) ? cur : "reunion-bh";
      box.value = code; sel.value = code;
    } else if (BH_ROOMS.includes(cur)) {
      box.value = "";
    }
  }

  function applyBrand(brandId, pushUrl = true) {
    state.brand = BRANDS[brandId] ? brandId : (state.siteBrand || "alertness");
    const b = BRANDS[state.brand];
    document.documentElement.dataset.brand = b.id;
    document.documentElement.lang = b.lang;
    document.title = b.title;
    for (const id of ["brandCrest", "callCrest"]) {
      const el = $(id);
      el.textContent = "";
      if (b.id === "bh" || b.crestImg) {
        const im = document.createElement("img");
        im.src = b.crestImg || "/static/icon-bh-192.png?v=2"; im.alt = b.crest;
        el.appendChild(im);
      } else {
        el.textContent = b.crest;
      }
    }
    $("brandTitle").textContent = b.title;
    $("brandSub").textContent = b.sub;
    $("callBrandLabel").textContent = b.title;
    $("manifestLink").href = `/manifest.webmanifest?brand=${b.id}`;
    $("iconLink").href = b.icon;
    $("appleIconLink").href = b.icon;
    document.querySelector('meta[name="theme-color"]').content = b.theme;

    syncBhRoom();
    $("btnBrandBH").classList.toggle("active", b.id === "bh");
    $("btnBrandAlert").classList.toggle("active", b.id === "alertness");
    $("btnBrandAB").classList.toggle("active", b.id === "ab");
    updateSitePwField();

    document.querySelectorAll("[data-i18n]").forEach((el) => {
      const val = tr(el.dataset.i18n);
      if (val) el.textContent = val;
    });
    const days = tr("days_short");
    document.querySelectorAll("#schDayPills .day-pill").forEach((btn) => {
      const idx = Number(btn.dataset.day);
      if (days[idx]) btn.textContent = days[idx];
    });
    if ($("schTitle")) $("schTitle").placeholder = b.schedulePlaceholder || "";
    for (const id of ["inpRoomCode", "schCode"]) if ($(id)) $(id).placeholder = b.codePlaceholder || "";
    if (!$("inpTitle").value.trim() || Object.values(BRANDS).some((x) => $("inpTitle").value === x.defaultRoomTitle)) {
      $("inpTitle").value = b.defaultRoomTitle;
    }
    const rememberedName = loadSavedDisplayName(b.id);
    if (rememberedName && (!$("inpName").value.trim() || $("callView").classList.contains("hidden"))) {
      $("inpName").value = rememberedName;
    }
    $("iibText").textContent = tr("invite_banner");
    updateDownloadLinks();
    renderVbgChoices();
    renderSchedules();
    updateCallLabels();
    updateHostAuthButton();
    if (pushUrl) {
      // On its own site a brand needs no ?brand= (meet.bautistashistoricos.com/ is already BH).
      const u = new URL(window.location.href);
      if (b.id === state.siteBrand) u.searchParams.delete("brand"); else u.searchParams.set("brand", b.id);
      history.replaceState(null, "", u.toString());
    }
  }

  // Guest entry password (per room brand, checked on the server; John 29 Nov 2026). Hosts never see the field.
  function updateGuestLobby() {
    document.body.classList.toggle("guest-lobby", !state.hostAuthed);
    // Bob (30 Nov) read 'No active rooms right now' while John's room was open: the list is for hosts only
    $("cardActiveRooms")?.classList.toggle("hidden", !state.hostAuthed);
    const jb = $("btnJoinRoom");
    if (jb) jb.textContent = state.hostAuthed ? tr("btn_join_now") : tr("btn_enter_guest");
    // an invitation link with ?room= keeps its code visible for guests too
    if (($("inpRoomCode").value || "").trim()) $("fldRoomCode")?.classList.add("shown-for-guest");
  }

  function updateSitePwField() {
    updateGuestLobby();
    const fld = $("fldSitePw");
    if (!fld) return;
    const need = !state.hostAuthed && Boolean(state.guestPwRequired && state.guestPwRequired[state.brand]);
    fld.classList.toggle("hidden", !need && !state.sitePwAsked);
    $("rowShowSitePw")?.classList.toggle("hidden", !need && !state.sitePwAsked);
    const sw = document.querySelector(".brand-switch");
    if (sw) sw.classList.toggle("hidden", !state.hostAuthed);  // only a logged-in host switches AAI | AB | BH
  }

  function currentSitePw() {
    const v = ($("inpSitePw") && $("inpSitePw").value || "").trim();
    try { if (v) sessionStorage.setItem("meetings_site_pw", v); } catch (_) {}
    return v;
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
    updateSitePwField();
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

  function saveRememberedName(nm) {
    const clean = (nm || "").trim();
    if (!clean) return;
    try {
      localStorage.setItem("meetings_name", clean);
      localStorage.setItem(`meetings_name_${state.brand}`, clean);
    } catch (_) {}
  }

  function loadRememberedName(brandId) {
    try {
      return localStorage.getItem(`meetings_name_${brandId}`) || localStorage.getItem("meetings_name") || "";
    } catch (_) {
      return "";
    }
  }

  function speakBroadcastNotice(action, destinations) {
    const list = (destinations || []).filter(Boolean);
    if (!list.length) return;
    const es = state.brand === "bh";
    const joined = list.length > 1
      ? list.slice(0, -1).join(", ") + (es ? " y " : " and ") + list[list.length - 1]
      : list[0];
    const msg = action === "started"
      ? (es ? `Atención: esta reunión ahora se está grabando o transmitiendo en ${joined}.` : `Attention: this meeting is now being recorded or streamed on ${joined}.`)
      : (es ? `La grabación o transmisión en ${joined} ha finalizado.` : `Recording or streaming on ${joined} has stopped.`);
    toast((action === "started" ? "🔊 " : "⏹️ ") + msg, 5500);
    try {
      if ("speechSynthesis" in window) {
        window.speechSynthesis.cancel();
        const u = new SpeechSynthesisUtterance(msg);
        u.lang = es ? "es-ES" : "en-US";
        u.rate = 0.98;
        const voices = window.speechSynthesis.getVoices() || [];
        const match = voices.find((v) => v.lang && v.lang.toLowerCase().startsWith(es ? "es" : "en"));
        if (match) u.voice = match;
        window.speechSynthesis.speak(u);
      }
    } catch (_) {}
  }

  // John 1 Dec: the 'Invitar' panel for every participant (text is editable before sending)
  function invOpen() {
    if (!state.room) return;
    const es = state.brand === "bh";
    $("invPopTitle").textContent = es ? "Invitar a la reunión" : "Invite people to this meeting";
    $("btnInvCopy").textContent = es ? "Copiar" : "Copy";
    $("btnInvShare").textContent = es ? "Compartir…" : "Share…";
    $("invPopNote").textContent = es
      ? "Puedes editar el texto antes de enviarlo. No incluye ninguna clave."
      : "You can edit the text before sending. No password is included.";
    $("btnInvShare").classList.toggle("hidden", !navigator.share);
    if (!$("invText").dataset.room || $("invText").dataset.room !== state.room.code) {
      $("invText").value = buildFullInviteText(state.room.title, state.room.code, "", state.brand);
      $("invText").dataset.room = state.room.code;
    }
    togglePopover("popInvite");
  }

  function invSend(kind) {
    if (!state.room) return;
    const text = $("invText").value.trim() || buildFullInviteText(state.room.title, state.room.code, "", state.brand);
    const joinUrl = `${window.location.origin}/?room=${encodeURIComponent(state.room.code)}&brand=${state.brand}`;
    if (kind === "email") {
      const subj = encodeURIComponent(`${(BRANDS[state.brand] || BRANDS.alertness).title}: ${state.room.title}`);
      window.location.href = `mailto:?subject=${subj}&body=${encodeURIComponent(text)}`;
    } else if (kind === "wa") {
      window.open(`https://wa.me/?text=${encodeURIComponent(text)}`, "_blank", "noopener");
    } else if (kind === "tg") {
      window.open(`https://t.me/share/url?url=${encodeURIComponent(joinUrl)}&text=${encodeURIComponent(text)}`, "_blank", "noopener");
    } else if (kind === "copy") {
      copyText(text, tr("copy_invite") + " ✓");
    } else if (kind === "share" && navigator.share) {
      navigator.share({ title: state.room.title, text }).catch(() => {});
    }
  }

  function shareInviteChannel(kind, title, code, passcode, brandId, whenStr = "", sid = "") {
    const text = buildFullInviteText(title, code, passcode, brandId, whenStr, sid);
    const joinUrl = `${window.location.origin}/?room=${encodeURIComponent(code)}&brand=${brandId}`;
    if (kind === "email") {
      const subj = encodeURIComponent(`${BRANDS[brandId]?.title || "Meetings"}: ${title}`);
      window.open(`mailto:?subject=${subj}&body=${encodeURIComponent(text)}`, "_blank");
    } else if (kind === "wa") {
      window.open(`https://wa.me/?text=${encodeURIComponent(text)}`, "_blank", "noopener");
    } else if (kind === "tg") {
      window.open(`https://t.me/share/url?url=${encodeURIComponent(joinUrl)}&text=${encodeURIComponent(text)}`, "_blank", "noopener");
    }
  }

  function promptHostLogin(afterAction = null) {
    state.pendingHostAction = afterAction;
    $("hostLoginErr").classList.add("hidden");
    // The host password is never kept by this page (an XSS would yield the permanent credential); the 12-hour
    // session cookie covers repeat visits, and the browser's own password manager may offer to save it.
    try { localStorage.removeItem("meetings_remember_pw"); } catch (_) {}
    $("inpHostPassword").value = "";
    $("inpHostPassword").type = $("chkShowHostPw").checked ? "text" : "password";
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
    $("inpHostPassword").value = "";
    state.hostAuthed = true;
    updateHostAuthButton();
    closeModal("modalHostLogin");
    toast(state.brand === "bh" ? "✅ Sesión de anfitrión iniciada" : "✅ Signed in as Host");
    loadSchedules();
    loadIntegrations();
    const fn = state.pendingHostAction;
    state.pendingHostAction = null;
    if (typeof fn === "function") fn();
  }

  async function changeHostPassword() {
    const cur = $("inpCurHostPw").value;
    const nw = $("inpNewHostPw").value.trim();
    const msg = $("chgPwMsg");
    if (nw.length < 12) {
      msg.textContent = state.brand === "bh" ? "Mínimo 12 caracteres." : "Minimum 12 characters.";
      return;
    }
    const r = await fetch("/api/auth/change-password", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ currentPassword: cur, newPassword: nw }),
    });
    const d = await r.json().catch(() => ({}));
    if (!r.ok) {
      msg.textContent = "⚠ " + (d.message || d.error || "Failed");
      return;
    }
    $("inpCurHostPw").value = "";
    $("inpNewHostPw").value = "";
    msg.textContent = state.brand === "bh" ? "✓ Contraseña actualizada" : "✓ Password updated";
    setTimeout(() => (msg.textContent = ""), 4000);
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
        audio: { ...(state.selectedMicId ? { deviceId: { exact: state.selectedMicId } } : {}),
                 echoCancellation: true, noiseSuppression: true, autoGainControl: true, voiceIsolation: true },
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

  let rebuildChain = Promise.resolve();
  function rebuildLocalOutgoingStream() {  // one rebuild at a time (review: concurrent noise-filter builds leaked)
    const run = rebuildChain.then(() => rebuildLocalOutgoingStreamNow());
    rebuildChain = run.catch(() => {});
    return run;
  }

  async function rebuildLocalOutgoingStreamNow() {
    const tracks = [];
    if (state.rawStream) {
      state.rawStream.getAudioTracks().forEach((t) => { t.enabled = !state.muted; });
      const rawA = state.rawStream.getAudioTracks()[0];
      const outA = rawA ? await nsTrack(rawA) : null;  // background noise removed (RNNoise) when the switch is on
      if (outA) { outA.enabled = !state.muted; tracks.push(outA); }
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
        if (sender.track && sender.track.kind === "audio" && state.localStream.getAudioTracks()[0]) {
          sender.replaceTrack(state.localStream.getAudioTracks()[0]).catch(() => {});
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

    $("popMicList").innerHTML = (mics.map((d, i) =>
      `<button type="button" class="pop-item${d.deviceId === state.selectedMicId ? " selected" : ""}" data-mic="${escapeHtml(d.deviceId)}">${escapeHtml(d.label || `Microphone ${i + 1}`)}</button>`
    ).join("") || `<div class="muted" style="padding:6px;">No microphone</div>`)
      + `<button type="button" class="pop-item" id="popMicNs" data-ns="1"></button>`;
    nsRenderItem();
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

  // ==================== NOISE SUPPRESSION (v2.6i, John 30 Nov: fan noise from a notebook) ====================
  const NS = { ctx: null, node: null, src: null, track: null, rawId: "", wasm: null, waitGesture: false, gestures: 0,
               failed: false, watch: null };
  function nsLoadPref() { try { return localStorage.getItem("meetings_ns") !== "0"; } catch (_) { return true; } }
  function nsStop() {
    clearTimeout(NS.watch); NS.watch = null;
    try { NS.node && NS.node.port.postMessage("destroy"); } catch (_) {}
    try { NS.src && NS.src.disconnect(); } catch (_) {}
    try { NS.track && NS.track.stop(); } catch (_) {}
    try { NS.ctx && NS.ctx.close(); } catch (_) {}
    NS.ctx = NS.node = NS.src = NS.track = null; NS.rawId = "";
  }
  function nsFail() {  // this device cannot run the filter: plain microphone for the rest of the session
    NS.failed = true;
    nsStop();
    rebuildLocalOutgoingStream();
  }
  function nsArmGesture() {  // the first tap/click/key unlocks audio; at most 3 tries (review: no rebuild on every tap)
    if (NS.waitGesture || NS.gestures >= 3) return;
    NS.waitGesture = true;
    NS.gestures += 1;
    const go = () => {
      ["pointerup", "touchend", "keydown"].forEach((ev) => document.removeEventListener(ev, go, true));
      NS.waitGesture = false;
      rebuildLocalOutgoingStream();
    };
    ["pointerup", "touchend", "keydown"].forEach((ev) => document.addEventListener(ev, go, { capture: true }));
  }
  async function nsTrack(raw) {
    if (!state.nsOn || NS.failed || typeof AudioWorkletNode === "undefined") { nsStop(); return raw; }
    if (NS.track && NS.rawId === raw.id && NS.track.readyState === "live" && NS.ctx && NS.ctx.state === "running") return NS.track;
    nsStop();
    let ctx = null;
    try {
      ctx = new (window.AudioContext || window.webkitAudioContext)({ sampleRate: 48000 });
      if (ctx.state !== "running") { try { await Promise.race([ctx.resume(), new Promise((r) => setTimeout(r, 400))]); } catch (_) {} }
      if (ctx.state !== "running") {  // no click yet on this page: plain microphone now, filter after the first click
        ctx.close().catch(() => {});
        nsArmGesture();
        return raw;
      }
      if (!NS.wasm) {
        const simd = WebAssembly.validate(new Uint8Array([0, 97, 115, 109, 1, 0, 0, 0, 1, 5, 1, 96, 0, 1, 123, 3, 2, 1, 0, 10, 10, 1, 8, 0, 65, 0, 253, 15, 253, 98, 11]));
        const r = await fetch(`/static/vendor/rnnoise/${simd ? "rnnoise_simd" : "rnnoise"}.wasm?v=042`);
        if (!r.ok) throw new Error("wasm");
        NS.wasm = await r.arrayBuffer();
      }
      await ctx.audioWorklet.addModule("/static/vendor/rnnoise/rnnoiseWorklet.js?v=042");
      const src = ctx.createMediaStreamSource(new MediaStream([raw]));
      const node = new AudioWorkletNode(ctx, "@sapphi-red/web-noise-suppressor/rnnoise",
        { channelCount: 1, channelCountMode: "explicit", outputChannelCount: [1],
          processorOptions: { maxChannels: 1, wasmBinary: NS.wasm.slice(0) } });
      const dest = ctx.createMediaStreamDestination();
      src.connect(node).connect(dest);
      Object.assign(NS, { ctx, node, src, rawId: raw.id, track: dest.stream.getAudioTracks()[0] });
      ctx.onstatechange = () => {  // a phone call or the OS took the audio: resume, else the plain microphone
        if (ctx !== NS.ctx || ctx.state === "running" || ctx.state === "closed") return;
        ctx.resume().catch(() => {}).then(() => { if (ctx === NS.ctx && ctx.state !== "running") nsFail(); });
      };
      // Silence guard: if the microphone has sound but the filter gives none after 4 s, use the plain microphone.
      const aIn = ctx.createAnalyser(), aOut = ctx.createAnalyser();
      src.connect(aIn); node.connect(aOut);
      const level = (an) => { const b = new Float32Array(an.fftSize); an.getFloatTimeDomainData(b); let t = 0; for (const x of b) t += x * x; return Math.sqrt(t / b.length); };
      let heard = 0, out = 0;
      const check = (n) => {
        if (ctx !== NS.ctx) return;
        heard = Math.max(heard, level(aIn)); out = Math.max(out, level(aOut));
        if (n > 0) { NS.watch = setTimeout(() => check(n - 1), 400); return; }
        if (heard > 0.003 && out < 1e-6) nsFail();
      };
      NS.watch = setTimeout(() => check(10), 400);
      return NS.track || raw;
    } catch (_) {
      if (ctx && ctx !== NS.ctx) { try { ctx.close(); } catch (_) {} }  // review: the failed context was left running
      NS.failed = true;  // do not retry (and leak) on every later rebuild
      nsStop();
      return raw;  // never silence: the plain microphone
    }
  }
  async function nsSet(on) {
    if (state.recActive) {  // review: switching mid-recording would end the recorded voice track
      toast(state.brand === "bh" ? "Cambia el filtro de ruido cuando termine la grabación." : "Change the noise filter after the recording ends.");
      if ($("chkNoise")) $("chkNoise").checked = state.nsOn;
      return;
    }
    state.nsOn = Boolean(on);
    NS.failed = false;
    try { localStorage.setItem("meetings_ns", state.nsOn ? "1" : "0"); } catch (_) {}
    if ($("chkNoise")) $("chkNoise").checked = state.nsOn;
    await rebuildLocalOutgoingStream();
    nsRenderItem();
    const es = state.brand === "bh";
    toast(state.nsOn ? (es ? "🔇 Ruido de fondo: se quita" : "🔇 Background noise: removed")
                     : (es ? "Ruido de fondo: sin filtro" : "Background noise: not filtered"));
  }
  function nsRenderItem() {
    const es = state.brand === "bh";
    const b = document.getElementById("popMicNs");  // created when the microphone menu opens
    if (b) b.textContent = `${state.nsOn ? "✓" : "○"} ${es ? "Quitar ruido de fondo (ventilador, teclado)" : "Remove background noise (fan, keyboard)"}`;
    if ($("lblNoise")) $("lblNoise").textContent = es ? "Quitar ruido de fondo" : "Remove background noise";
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
    try { localStorage.setItem("meetings_vbg", presetId); } catch (_) {}  // John 30 Nov: remember each person's background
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
      state.schedules = sortSchedules(d.schedules || []);
      renderSchedules();
      if (state.rsvpPending) {
        const sid = state.rsvpPending; state.rsvpPending = "";  // one try: a link for another site is dropped
        if (state.schedules.some((x) => x.id === sid && x.nextOcc)) rsvpAskOpen(sid);
      }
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

  function buildFullInviteText(title, code, passcode, brandId, whenStr = "", sid = "") {
    const origin = window.location.origin;
    const joinUrl = `${origin}/?room=${encodeURIComponent(code)}&brand=${brandId}`;
    const dlUrl = `${origin}/?brand=${brandId}&room=${encodeURIComponent(code)}#download`;
    if (!sid) {  // a room that belongs to a saved schedule gets its RSVP link too (John 1 Dec)
      const m = (state.schedules || []).find((x) => x.code === code && x.brand === brandId);
      sid = m ? m.id : "";
    }
    const rsvpUrl = sid ? `${origin}/?brand=${brandId}&rsvp=${encodeURIComponent(sid)}` : "";
    if (brandId === "bh") {
      return [
        `📌 ${BRANDS.bh.title}`,
        `Tema: ${title}`,
        whenStr ? `Horario: ${whenStr}` : "",
        rsvpUrl ? `Confirma tu asistencia (Sí / No / Tal vez): ${rsvpUrl}` : "",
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
      rsvpUrl ? `RSVP (Yes / No / Maybe): ${rsvpUrl}` : "",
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

  // John 29 Nov: list by weekday, Sunday first (Escuela Dominical, Culto), then Tuesday, then Friday and Saturday;
  // same day by time. One-date meetings follow, by date.
  function sortSchedules(list) {
    const dayKey = (s) => {
      if (s.recurrence === "once") return 100;
      if (s.recurrence === "daily") return -1;
      const days = (s.days || []).map(Number).filter((d) => d >= 0 && d <= 6);
      return days.length ? Math.min(...days) : 50;
    };
    return [...list].sort((a, b) =>
      (dayKey(a) - dayKey(b)) ||
      String(a.date || "").localeCompare(String(b.date || "")) ||
      String(a.time || "").localeCompare(String(b.time || "")) ||
      String(a.title || "").localeCompare(String(b.title || "")));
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
    mini.innerHTML = state.schedules.slice(0, 8).map((s) => `
      <div class="sched-item">
        <div class="sched-meta">
          <div class="sched-title">${escapeHtml(s.title)}</div>
          <div class="sched-when">${escapeHtml(formatScheduleWhen(s))} · <code>${escapeHtml(s.code)}</code></div>
          ${rsvpRowHtml(s)}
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
          ${rsvpRowHtml(s)}
        </div>
        <div class="sched-actions">
          <button class="btn btn-primary btn-xs" data-sch-start="${escapeHtml(s.id)}">${lang === "es" ? "Iniciar" : "Start"}</button>
          <button class="btn btn-secondary btn-xs" data-sch-copy="${escapeHtml(s.id)}">${lang === "es" ? "Copiar" : "Copy"}</button>
          <button class="btn btn-ghost btn-xs" data-sch-share="email:${escapeHtml(s.id)}" title="Email"><img class="ico-brand" src="/static/icons/email.svg" alt="" /></button>
          <button class="btn btn-ghost btn-xs" data-sch-share="wa:${escapeHtml(s.id)}" title="WhatsApp"><img class="ico-brand" src="/static/icons/whatsapp.svg" alt="" /></button>
          <button class="btn btn-ghost btn-xs" data-sch-share="tg:${escapeHtml(s.id)}" title="Telegram"><img class="ico-brand" src="/static/icons/telegram.svg" alt="" /></button>
          <a class="btn btn-ghost btn-xs" href="/api/schedules/${encodeURIComponent(s.id)}/ics">📅 .ics</a>
          <button class="btn btn-ghost btn-xs" data-sch-edit="${escapeHtml(s.id)}">✏️</button>
          <button class="btn btn-ghost btn-xs" data-sch-del="${escapeHtml(s.id)}">🗑️</button>
        </div>
      </div>`).join("");
  }

  // ---- RSVP (John 1 Dec): Yes / No / Maybe for the next date of each scheduled meeting ----
  const rsvpMem = {};  // review e80b3ba: without localStorage the token still lives for this page
  const rsvpBusy = new Set();
  function rsvpLoad(key) { try { return localStorage.getItem(key) || rsvpMem[key] || ""; } catch (_) { return rsvpMem[key] || ""; } }
  function rsvpStore(key, v) { rsvpMem[key] = v; try { localStorage.setItem(key, v); } catch (_) {} }
  function rsvpMine(s) {  // this device's answer for the meeting's NEXT date
    const v = rsvpLoad(`meetings_rsvp_ans_${s.id}`);
    const [occ, ans] = v.split("|");
    return occ && occ === s.nextOcc ? ans : "";
  }
  function rsvpDate(occ) {
    if (!occ) return "";
    const es = BRANDS[state.brand].lang === "es";
    try { return new Date(occ + "T12:00:00").toLocaleDateString(es ? "es-CL" : "en-US", { weekday: "long", day: "numeric", month: "long" }); }
    catch (_) { return occ; }
  }
  function rsvpRowHtml(s) {
    if (!s.nextOcc) return "";
    const es = BRANDS[state.brand].lang === "es";
    const mine = rsvpMine(s);
    const b = (ans, label) => `<button class="btn btn-ghost btn-xs${mine === ans ? " on" : ""}" data-rsvp-sid="${escapeHtml(s.id)}" data-rsvp-ans="${ans}">${label}</button>`;
    return `<div class="rsvp-row"><span class="muted">${es ? "¿Asistirás?" : "Attending?"}</span>
      ${b("yes", es ? "✅ Sí" : "✅ Yes")}${b("maybe", es ? "❔ Tal vez" : "❔ Maybe")}${b("no", "❌ No")}
      ${state.hostAuthed ? `<button class="btn btn-secondary btn-xs" data-rsvp-list="${escapeHtml(s.id)}">👥 ${es ? "Asistencia" : "Attendance"}</button>` : ""}</div>`;
  }
  async function rsvpAnswer(sid, ans, nameIn = "") {
    const s = state.schedules.find((x) => x.id === sid);
    if (!s) return false;
    const es = BRANDS[state.brand].lang === "es";
    let name = (nameIn || $("inpName").value || "").trim();
    if (!name) {
      rsvpAskOpen(sid);  // the answer window asks for the name
      return false;
    }
    if (rsvpBusy.has(sid)) {  // a double tap must not create two answers (review e80b3ba)
      toast(es ? "Guardando tu respuesta… inténtalo de nuevo en un segundo." : "Saving your answer… try again in a second.", 2500);
      return false;
    }
    rsvpBusy.add(sid);
    let r = null, d = {};
    try {
      r = await fetch(`/api/schedules/${encodeURIComponent(sid)}/rsvp`, {
        method: "POST", headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ name, answer: ans, token: rsvpLoad(`meetings_rsvp_tok_${sid}`) }),
      }).catch(() => null);
      d = r ? await r.json().catch(() => ({})) : {};
    } finally {
      rsvpBusy.delete(sid);
    }
    if (!r || !r.ok || !d.token) {
      toast(es ? "No se pudo guardar tu respuesta. Intenta de nuevo en un momento." : "Your answer could not be saved. Please try again shortly.", 5000);
      return false;
    }
    rsvpStore(`meetings_rsvp_tok_${sid}`, d.token);
    rsvpStore(`meetings_rsvp_ans_${sid}`, `${d.occurrence}|${d.answer}`);
    if (!$("inpName").value.trim()) { $("inpName").value = name; try { localStorage.setItem("meetings_name", name); } catch (_) {} }
    const lbl = { yes: es ? "Sí" : "Yes", no: "No", maybe: es ? "Tal vez" : "Maybe" }[ans];
    toast(`${es ? "Respuesta guardada" : "Answer saved"}: ${lbl} · ${s.title} (${rsvpDate(d.occurrence)})`, 4500);
    renderSchedules();
    return true;
  }
  function rsvpAskOpen(sid) {
    const s = state.schedules.find((x) => x.id === sid);
    if (!s) return;
    const es = BRANDS[state.brand].lang === "es";
    $("modalRsvpAsk").dataset.sid = sid;
    $("rsvpAskHead").textContent = es ? "¿Asistirás?" : "Will you attend?";
    $("rsvpAskTitle").textContent = s.title;
    $("rsvpAskWhen").textContent = `${rsvpDate(s.nextOcc)} · ${formatScheduleWhen(s)}`;
    $("rsvpAskNameLbl").textContent = es ? "Tu nombre" : "Your name";
    $("rsvpAskName").value = $("inpName").value || "";
    $("rsvpAskYes").textContent = es ? "✅ Sí" : "✅ Yes";
    $("rsvpAskMaybe").textContent = es ? "❔ Tal vez" : "❔ Maybe";
    const mine = rsvpMine(s);
    $("rsvpAskMine").textContent = mine ? (es ? "Tu respuesta actual: " : "Your current answer: ") + ({ yes: es ? "Sí" : "Yes", no: "No", maybe: es ? "Tal vez" : "Maybe" }[mine]) : "";
    openModal("modalRsvpAsk");
  }
  function rsvpRenderList(lists) {
    const es = BRANDS[state.brand].lang === "es";
    const col = (title, arr) => `<div class="rsvp-col"><h4>${title} (${arr.length})</h4>${arr.length ? `<ul>${arr.map((e) =>
      `<li>${escapeHtml(e.name)}${e.note ? ` <small>— ${escapeHtml(e.note)}</small>` : ""}</li>`).join("")}</ul>` : `<div class="muted">—</div>`}</div>`;
    $("rsvpListHead").textContent = es ? "Asistencia confirmada" : "Attendance";
    $("rsvpListBody").innerHTML = (lists || []).length ? lists.map((L) => `
      <div style="margin-bottom:14px;"><div class="rsvp-ask-title">${escapeHtml(L.title)}</div>
      <div class="muted" style="margin-bottom:8px;">${escapeHtml(rsvpDate(L.occurrence))}</div>
      <div class="rsvp-cols">${col(es ? "✅ Sí" : "✅ Yes", L.yes)}${col(es ? "❔ Tal vez" : "❔ Maybe", L.maybe)}${col("❌ No", L.no)}</div></div>`).join("")
      : `<div class="muted">${es ? "Esta sala no tiene una reunión programada con lista de asistencia." : "This room has no scheduled meeting with an attendance list."}</div>`;
    openModal("modalRsvpList");
  }
  async function rsvpShowList(sid) {
    const r = await fetch(`/api/schedules/${encodeURIComponent(sid)}/rsvps`).catch(() => null);
    if (r && r.status === 401) { promptHostLogin(() => rsvpShowList(sid)); return; }
    if (!r || !r.ok) { toast("Error"); return; }
    rsvpRenderList([await r.json()]);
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

  function renderCustomSlotInputs(containerId, slots) {
    const el = $(containerId);
    if (!el) return;
    const list = (slots && slots.length ? slots : [
      { id: "custom_1", platform: "youtube", name: "", url: "", rtmp_url: "", stream_key_set: false, stream_key_masked: "" },
      { id: "custom_2", platform: "facebook", name: "", url: "", rtmp_url: "", stream_key_set: false, stream_key_masked: "" },
      { id: "custom_3", platform: "ivoox", name: "", url: "", rtmp_url: "", stream_key_set: false, stream_key_masked: "" },
    ]).slice(0, 3);
    el.innerHTML = list.map((s, idx) => `
      <div class="custom-slot-card" data-cslot="${escapeHtml(s.id)}">
        <div class="custom-slot-grid">
          <select data-cfld="platform">
            <option value="youtube"${s.platform === "youtube" ? " selected" : ""}>YouTube</option>
            <option value="facebook"${s.platform === "facebook" ? " selected" : ""}>Facebook</option>
            <option value="ivoox"${s.platform === "ivoox" ? " selected" : ""}>iVoox</option>
            <option value="rtmp"${s.platform === "rtmp" ? " selected" : ""}>${state.brand === "bh" ? "RTMP (otro)" : "RTMP (other)"}</option>
            <option value="odysee"${s.platform === "odysee" ? " selected" : ""}>Odysee</option>
            <option value="bitchute"${s.platform === "bitchute" ? " selected" : ""}>BitChute</option>
            <option value="rumble"${s.platform === "rumble" ? " selected" : ""}>Rumble</option>
            <option value="twitch"${s.platform === "twitch" ? " selected" : ""}>Twitch</option>
            <option value="x"${s.platform === "x" ? " selected" : ""}>X (Twitter)</option>
            <option value="vimeo"${s.platform === "vimeo" ? " selected" : ""}>Vimeo</option>
            <option value="kick"${s.platform === "kick" ? " selected" : ""}>Kick</option>
            <option value="linkedin"${s.platform === "linkedin" ? " selected" : ""}>LinkedIn Live</option>
          </select>
          <input data-cfld="name" type="text" value="${escapeHtml(s.name || "")}" placeholder="Extra Site #${idx + 1} Name (e.g. Church Channel 2)" />
        </div>
        <input data-cfld="url" type="text" value="${escapeHtml(s.url || "")}" placeholder="Public Channel / Page URL (https://...)" />
        <div class="field-2col">
          <input data-cfld="rtmp_url" type="text" value="${escapeHtml(s.rtmp_url || "")}" placeholder="${state.brand === "bh" ? "URL del servidor (del panel En Vivo de la plataforma; opcional en YouTube/Facebook/Twitch)" : "Server URL (from the platform's Go Live page; optional for YouTube/Facebook/Twitch)"}" />
          <input data-cfld="stream_key" type="password" value="" placeholder="${s.stream_key_set ? `Saved (${escapeHtml(s.stream_key_masked)})` : "Stream Key"}" autocomplete="off" />
        </div>
      </div>`).join("");
  }

  function readCustomSlotInputs(containerId) {
    const el = $(containerId);
    if (!el) return [];
    return [...el.querySelectorAll(".custom-slot-card")].map((card) => {
      const get = (k) => card.querySelector(`[data-cfld="${k}"]`)?.value?.trim() || "";
      const obj = { id: card.dataset.cslot, platform: get("platform"), name: get("name"), url: get("url"), rtmp_url: get("rtmp_url") };
      const sk = get("stream_key");
      if (sk) obj.stream_key = sk;
      return obj;
    });
  }

  async function loadIntegrations() {
    loadCameraSettings();
    try {
      const r = await fetch("/api/integrations");
      if (!r.ok) return null;
      const d = await r.json();
      state.integrationsCache = d;
      $("intYtUrl").value = d.youtube_rtmp_url || "rtmp://a.rtmp.youtube.com/live2";
      $("intYtKeyStatus").textContent = d.youtube_stream_key_set ? `(${d.youtube_stream_key_masked})` : "(not set)";
      $("intBhYtStatus").textContent = d.bh_youtube_stream_key_set ? `(${d.bh_youtube_stream_key_masked})` : "(not set — uses fallback YT key if set)";
      $("intPistYtStatus").textContent = d.pistolero_youtube_stream_key_set ? `(${d.pistolero_youtube_stream_key_masked})` : "(not set)";
      $("intAbFbStatus").textContent = d.ab_facebook_stream_key_set ? `(${d.ab_facebook_stream_key_masked})` : "(not set — uses fallback FB key if set)";
      $("intEanFbStatus").textContent = d.ean_facebook_stream_key_set ? `(${d.ean_facebook_stream_key_masked})` : "(not set)";
      $("intYtOauth").value = d.youtube_oauth_token_path || "";
      $("intYtPrivacy").value = d.youtube_privacy || "unlisted";
      $("intYtAuto").checked = Boolean(d.youtube_auto_upload);
      $("intFbUrl").value = d.facebook_rtmp_url || "rtmps://live-api-s.facebook.com:443/rtmp/";
      $("intFbKeyStatus").textContent = d.facebook_stream_key_set ? `(${d.facebook_stream_key_masked})` : "(not set)";
      $("intFbPageId").value = d.facebook_page_id || "1048749331646945";
      $("intFbTokStatus").textContent = d.facebook_access_token_set ? "(configured)" : "(not set)";
      $("intFbAuto").checked = Boolean(d.facebook_auto_upload);
      $("intIvooxTitle").value = d.ivoox_podcast_title || "";
      $("intIvooxAuthor").value = d.ivoox_podcast_author || "";
      $("intIvooxDesc").value = d.ivoox_podcast_description || "";
      $("intIvooxAuto").checked = d.ivoox_auto_feed === true;
      $("intCustomUrl").value = d.custom_rtmp_url || "";
      renderCustomSlotInputs("customDestEditor", d.custom_destinations);
      renderCustomSlotInputs("liveExtraSlots", d.custom_destinations);
      return d;
    } catch (_) {
      return null;
    }
  }

  async function saveIntegrations(fromModalSlots = false) {
    const payload = fromModalSlots ? {
      custom_destinations: readCustomSlotInputs("liveExtraSlots"),
    } : {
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
      custom_destinations: readCustomSlotInputs("customDestEditor"),
    };
    if (!fromModalSlots) {
      if ($("intYtKey").value.trim()) payload.youtube_stream_key = $("intYtKey").value.trim();
      if ($("intBhYtKey").value.trim()) payload.bh_youtube_stream_key = $("intBhYtKey").value.trim();
      if ($("intPistYtKey").value.trim()) payload.pistolero_youtube_stream_key = $("intPistYtKey").value.trim();
      if ($("intFbKey").value.trim()) payload.facebook_stream_key = $("intFbKey").value.trim();
      if ($("intAbFbKey").value.trim()) payload.ab_facebook_stream_key = $("intAbFbKey").value.trim();
      if ($("intEanFbKey").value.trim()) payload.ean_facebook_stream_key = $("intEanFbKey").value.trim();
      if ($("intFbToken").value.trim()) payload.facebook_access_token = $("intFbToken").value.trim();
      if ($("intCustomKey").value.trim()) payload.custom_rtmp_key = $("intCustomKey").value.trim();
    }

    const r = await fetch("/api/integrations", {
      method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(payload),
    });
    if (r.status === 401) { promptHostLogin(() => saveIntegrations(fromModalSlots)); return; }
    if (r.ok) {
      if (!fromModalSlots) {
        for (const id of ["intYtKey", "intBhYtKey", "intPistYtKey", "intFbKey", "intAbFbKey", "intEanFbKey", "intFbToken", "intCustomKey"]) $(id).value = "";
        $("intSaveMsg").textContent = "✓ Saved";
        setTimeout(() => ($("intSaveMsg").textContent = ""), 3000);
      } else {
        toast(state.brand === "bh" ? "✓ Sitios extra guardados" : "✓ Extra sites saved");
      }
      await loadIntegrations();
      if (!$("modalLive").classList.contains("hidden")) renderLiveModalDestinations();
    }
  }

  // ==================== SIGNALING & WEBRTC CALL ====================

  function sendWs(obj) {
    if (state.ws && state.ws.readyState === WebSocket.OPEN) state.ws.send(JSON.stringify(obj));
  }

  const MAIN_ROOMS = { bh: "reunion-bh", alertness: "reunion-aai", ab: "reunion-ab" };
  let waitRetryTimer = null;

  // Guest waiting for the host: try again every ~8 s (with jitter) for about 30 min, while still in the lobby.
  function scheduleWaitRetry() {
    clearTimeout(waitRetryTimer);
    if (!state.waitingForHost || !state.lastJoin || state.hostAuthed || (state.waitTries || 0) >= 225) {
      if ((state.waitTries || 0) >= 225) $("lobbyError").classList.add("hidden");
      return;
    }
    waitRetryTimer = setTimeout(() => {
      if ($("homeView").classList.contains("hidden")) return;  // the guest left the lobby (in a call / elsewhere)
      startNewOrJoin(false, { ...state.lastJoin, _retry: true });
    }, 7000 + Math.random() * 2000);
  }

  // ---- Auto-reconnect (John 1 Dec): an internet blip or a server restart no longer ends the meeting ----
  const RECONNECT_DELAYS = [1000, 2000, 3000, 5000, 8000, 10000, 15000, 15000, 20000, 20000, 25000];
  let reconnectTimer = null;
  function reconnectSoon(firstDrop) {
    const es = state.brand === "bh";
    if (!firstDrop && !state.reconnect.on) return;  // the person left meanwhile: nothing to do
    if (firstDrop) {
      const now = Date.now();
      state.reconnectDrops = (state.reconnectDrops || []).filter((t) => now - t < 60000).concat(now);
      const lost = { rec: Boolean(state.recActive), live: Boolean(state.liveActive), share: Boolean(state.sharing) };
      state.reconnect = { on: true, tries: 0, asHost: Boolean(state.isHost && state.hostAuthed), lost };
      teardownCall(false, true);  // the local camera/microphone stay on; the call screen comes back when joined again
      if (state.reconnectDrops.length > 5) {  // flapping: stop and let the person decide (review 738d1ff)
        reconnectStop();
        $("lobbyError").textContent = es ? "La conexión se corta repetidamente. Revisa tu internet y toca Unirse." : "The connection keeps dropping. Check your internet and tap Join.";
        $("lobbyError").classList.remove("hidden");
        return;
      }
      toast(es ? "Se perdió la conexión. Reconectando…" : "Connection lost. Reconnecting…", 5000);
    }
    const r = state.reconnect;
    if (r.tries >= RECONNECT_DELAYS.length) {
      state.reconnect = { on: false, tries: 0, asHost: false };
      $("lobbyError").textContent = es ? "No se pudo reconectar. Toca Unirse para volver a entrar." : "Could not reconnect. Tap Join to enter again.";
      $("lobbyError").classList.remove("hidden");
      return;
    }
    const wait = RECONNECT_DELAYS[r.tries];
    r.tries += 1;
    $("lobbyError").textContent = (es ? "Reconectando a la reunión… (intento " : "Reconnecting to the meeting… (attempt ") + r.tries + ")";
    $("lobbyError").classList.remove("hidden");
    clearTimeout(reconnectTimer);
    reconnectTimer = setTimeout(() => {
      if (!state.reconnect.on || !$("callView").classList.contains("hidden")) return;
      if (state.ws && state.ws.readyState !== WebSocket.CLOSED) return;  // one attempt at a time
      startNewOrJoin(state.reconnect.asHost, { ...state.lastJoin, _retry: true }).catch(() => reconnectSoon(false));
    }, wait);
  }
  function reconnectStop() {
    clearTimeout(reconnectTimer);
    if (state.reconnect.on) $("lobbyError").classList.add("hidden");
    state.reconnect = { on: false, tries: 0, asHost: false, lost: null };
  }

  async function startNewOrJoin(isCreate, overrideCfg = null) {
    clearTimeout(waitRetryTimer);
    $("lobbyError").classList.add("hidden");
    const typed = ($("inpName").value || "").trim();
    if (!typed && !state.hostAuthed) {
      // Pamela joined as 'Anfitrion' with no name (29 Nov): a guest must say who they are.
      $("lobbyError").textContent = tr("need_name");
      $("lobbyError").classList.remove("hidden");
      $("inpName").focus();
      return;
    }
    const name = typed || (state.brand === "bh" ? "Anfitrión" : "Host");
    saveDisplayName(name);
    if (!overrideCfg || !overrideCfg._retry) state.waitTries = 0;  // a new attempt starts a fresh retry budget

    let code = parseRoomCode(overrideCfg?.code ?? $("inpRoomCode").value);
    if (!code && !overrideCfg?.code && state.brand === "bh" && $("selBhRoom")) code = $("selBhRoom").value;  // empty box on BH: the dropdown's room
    const title = (overrideCfg?.title ?? $("inpTitle").value).trim() || BRANDS[state.brand].defaultRoomTitle;
    const passcode = (overrideCfg?.passcode ?? $("inpPasscode").value).trim();
    const waitingRoom = overrideCfg?.waitingRoom ?? state.waitingRoomMode;
    state.autoRecordNext = Boolean(overrideCfg?.autoRecord);

    // Guests never see the host login: "Iniciar" from a guest simply joins (the main room if the box is empty).
    if (isCreate && !state.hostAuthed) isCreate = false;
    // Empty box: hosts open the site's main room; guests send it empty and the server picks the running room.
    if (!code && isCreate) code = MAIN_ROOMS[state.brand] || "reunion-aai";
    state.lastJoin = { code, title, passcode, waitingRoom };

    let hostToken = null;
    if (isCreate) {
      let res = null, data = null;
      try {
        res = await fetch("/api/rooms", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ brand: state.brand, title, code, passcode, waitingRoom }),
        });
        if (res.status !== 401) data = await res.json();
      } catch (_) { data = null; }
      if (res && res.status === 401) {
        reconnectStop();
        promptHostLogin(() => startNewOrJoin(true, overrideCfg));
        return;
      }
      if (!data || !data.room) {  // the internet / tunnel is still down (review 738d1ff: the host stayed stuck)
        if (state.reconnect.on) reconnectSoon(false);
        else toast(state.brand === "bh" ? "No se pudo abrir la reunión. Revisa tu conexión." : "Could not open the meeting. Check your connection.", 5000);
        return;
      }
      code = data.room.code;
      hostToken = data.hostToken || null;
      if (hostToken) sessionStorage.setItem(`htok_${code}`, hostToken);
    } else {
      hostToken = sessionStorage.getItem(`htok_${code}`) || null;
    }

    if (!state.localStream) { try { await initPreviewMedia(); } catch (_) {} }
    connectRoomWs({ code, name, title, passcode, waitingRoom, hostToken });
  }

  function connectRoomWs(joinCfg) {
    const proto = location.protocol === "https:" ? "wss:" : "ws:";
    const old = state.ws;  // never two sockets at once (review 738d1ff: ghost duplicate participant)
    if (old) { state.ws = null; old.onclose = null; old.onmessage = null; try { old.close(); } catch (_) {} }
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
        sitePassword: currentSitePw(),
        wantsPresent: state.brand === "bh" && Boolean($("chkWantsPresent")?.checked) && !state.hostAuthed,
        waitingRoom: joinCfg.waitingRoom,
        hostToken: joinCfg.hostToken,
        rejoinToken: (() => { try { return localStorage.getItem(`meetings_rejoin_${joinCfg.code}`) || localStorage.getItem("meetings_rejoin_last") || ""; } catch (_) { return ""; } })(),
        muted: state.muted,
        videoOff: state.videoOff,
        vbg: state.vbgMode,
      });
    };

    ws.onmessage = async (ev) => {
      if (state.ws !== ws) return;  // a replaced socket says nothing any more
      const msg = JSON.parse(ev.data);
      await handleWsMessage(msg);
    };

    ws.onclose = (ev) => {
      const inCall = !$("callView").classList.contains("hidden");
      if (ev && ev.code === 1008 && state.ws === ws) reconnectStop();  // a policy close (flooding): do not come back
      // John 1 Dec: an UNEXPECTED drop (this socket is still the current one: leave/kick/end clear state.ws first)
      // reconnects by itself instead of throwing everyone out
      if (state.ws === ws && !(ev && ev.code === 1008) && (inCall || state.reconnect.on) && state.lastJoin) {
        reconnectSoon(inCall);
        return;
      }
      if (inCall || !$("waitingView").classList.contains("hidden")) {
        teardownCall(false);
      } else if (state.waitingForHost && !state.hostAuthed) {
        scheduleWaitRetry();  // still waiting for the host: a dropped socket (429, restart, blip) keeps the retry going
      }
    };
  }

  async function handleWsMessage(msg) {
    // any answer other than "room not found" (waiting, denied, wrong password, locked...) ends waiting-for-host
    if (msg.type !== "error" || msg.code !== "room_not_found") state.waitingForHost = false;
    switch (msg.type) {
      case "error":
        if (state.reconnect.on && ["room_full", "too_many_attempts", "room_not_found"].includes(msg.code)) {
          // transient after a drop (the old peer is still being reaped, the room is re-opening): keep reconnecting
          if (state.ws) { try { state.ws.close(); } catch (_) {} }
          break;
        }
        if (msg.code !== "room_not_found") { state.waitingForHost = false; if (state.reconnect.on) reconnectStop(); }
        if (msg.code === "room_not_found" && !state.hostAuthed && state.lastJoin) {
          state.waitingForHost = true;
          // The host has not opened the room yet: keep the guest here and try again every 8 s (up to ~30 min).
          state.waitTries = (state.waitTries || 0) + 1;
          $("lobbyError").textContent = state.brand === "bh"
            ? "Esperando que el anfitrión abra la reunión… (se reintenta solo)"
            : "Waiting for the host to open the meeting… (retrying automatically)";
          $("lobbyError").classList.remove("hidden");
          if (state.ws) state.ws.close();
          scheduleWaitRetry();
          break;
        }
        if (msg.code === "site_password_required" || msg.code === "bad_site_password" || msg.code === "site_password_wait") {
          state.sitePwAsked = true;
          updateSitePwField();
          $("lobbyError").textContent = tr(msg.code === "site_password_wait" ? "site_pw_wait" : msg.code === "bad_site_password" ? "site_pw_bad" : "site_pw_needed");
          $("lobbyError").classList.remove("hidden");
          if (state.ws) state.ws.close();
          $("inpSitePw")?.focus();
          break;
        }
        $("lobbyError").textContent = msg.code === "room_locked"
          ? (state.brand === "bh" ? "Esta reunión está bloqueada por el anfitrión." : "This meeting is locked by the host.")
          : msg.code === "room_not_found"
          ? (state.brand === "bh" ? "El anfitrión aún no ha iniciado esta sala." : "The host has not started this room yet.")
          : msg.code === "room_full"
          ? (state.brand === "bh" ? "La sala está llena." : "This meeting is full.")
          : msg.code === "too_many_attempts"
          ? (state.brand === "bh" ? "Demasiados intentos. Espera unos minutos." : "Too many attempts. Please wait a few minutes.")
          : (state.brand === "bh" ? "Clave incorrecta." : "Incorrect passcode.");
        if (msg.code === "bad_passcode") $("fldPasscode")?.classList.add("shown-for-guest");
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
        if (Array.isArray(msg.iceServers) && msg.iceServers.length) state.iceConfig = { iceServers: msg.iceServers };
        state.waitTries = 0;
        state.waitingForHost = false;
        state.myPeerId = msg.peerId;
        state.room = msg.room;
        try { if (msg.rejoinToken) { localStorage.setItem(`meetings_rejoin_${msg.room.code}`, msg.rejoinToken); localStorage.setItem("meetings_rejoin_last", msg.rejoinToken); } } catch (_) {}
        state.isHost = Boolean(msg.isHost);
        state.isCoHost = Boolean(msg.isCoHost);
        state.canPresent = Boolean(msg.canPresent || msg.isHost || msg.isCoHost);
        state.hostToken = msg.hostToken || null;
        state.presenterToken = msg.presenterToken || null;
        state.modToken = msg.modToken || null;
        state.capTicket = msg.capTicket || null;
        state.capCapSent = null; state.capStatAsked = false; state.capStat = new Map(); state.capLive = new Map(); state.capHeard = new Map();
        if (state.reconnect.on) {
          const lost = state.reconnect.lost || {};
          reconnectStop();
          const es = state.brand === "bh";
          const what = [lost.rec ? (es ? "la grabación" : "the recording") : "", lost.live ? (es ? "la transmisión en vivo" : "the live stream") : "",
                        lost.share ? (es ? "la pantalla compartida" : "screen sharing") : ""].filter(Boolean).join(", ");
          toast(what ? (es ? `✅ Reconectado. Se detuvo ${what}: vuelve a iniciarla.` : `✅ Reconnected. ${what} stopped: start it again.`)
                     : (es ? "✅ Reconectado" : "✅ Reconnected"), what ? 12000 : 3000);
        }
        if (msg.captions) state.captions = msg.captions;
        state.slides = Array.isArray(msg.slides) ? msg.slides : [];
        state.activeSlide = msg.activeSlide || null;
        state.textOverlay = msg.textOverlay || null;
        state.audioState = msg.audioState || null;
        if (msg.muteOnEntry && !state.muted) toggleMic(true);
        if (msg.room?.brand && BRANDS[msg.room.brand]) applyBrand(msg.room.brand, false);
        enterCallScreen(msg.peers || [], msg.chat || [], msg.whiteboard || null);
        // Announce aloud if joining a meeting that is already recording or streaming live
        const alreadyActive = [...(msg.room?.liveTargets || []), ...(msg.room?.recordingDestinations || [])];
        if (alreadyActive.length) setTimeout(() => speakBroadcastNotice("started", alreadyActive), 500);
        if (state.autoRecordNext && isModerator()) {
          state.autoRecordNext = false;
          // BH (John 29 Nov): iVoox + local recording on by default, like the Go Live modal's BH defaults.
          // John 30 Nov: publish to iVoox ONLY when it is ticked in the Go Live window; the automatic recording keeps
          // the MP4 + MP3 in Grabaciones (a host can still publish it there)
          const recDefaults = state.brand === "bh" ? ["Disco local"] : ["Local Disk"];
          setTimeout(() => startRecording({ publishIvoox: false, destLabels: recDefaults }), 800);
        }
        if (msg.capPrefs && typeof msg.capPrefs === "object" && !capLoad("capChosen")
            && !capLoad("capRead") && !capLoad("capSpeak") && !capLoad("capAlso")) {
          // John 30 Nov: this device has no choice yet: use the languages this person chose before (any device)
          const ok = (c) => CAP_LANGS.some(([x]) => x === c);
          state.capRead = ok(msg.capPrefs.read) ? msg.capPrefs.read : "";
          state.capSpeak = ok(msg.capPrefs.speak) ? msg.capPrefs.speak : "";
          state.capAlso = (Array.isArray(msg.capPrefs.also) ? msg.capPrefs.also : []).filter((c) => ok(c) && c !== state.capSpeak).slice(0, 6);
          capStore("capRead", state.capRead); capStore("capSpeak", state.capSpeak);
          capStore("capAlso", state.capAlso.join(",")); capStore("capAsked", "1");
          capFillSelects();
        }
        // a choice made in the lobby (before joining) is remembered on the server too (review 36c87fb)
        sendWs({ type: "caption_prefs", read: state.capRead, speak: state.capSpeak, also: state.capAlso,
                 remember: capLoad("capChosen") === "1" });
        capUpdateUI();
        // John 30 Nov: ask every person (the host too: 'New Meeting' skips the lobby) once per device
        if (state.captions && state.captions.available && !capLoad("capAsked")) setTimeout(capAskOnce, 1500);
        if (state.captions && state.captions.active) {
          setTimeout(() => toast(state.brand === "bh" || state.capRead === "es"
            ? "💬 Subtítulos automáticos activos: lo que se dice se transcribe (Cloudflare)."
            : "💬 Live subtitles are on: what is said is transcribed automatically (Cloudflare).", 6000), 1500);
        }
        if (state.openLiveAfterJoin && isModerator()) {
          state.openLiveAfterJoin = false;
          setTimeout(() => openLiveDestinationsModal(), 400);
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
        state.capLive.delete(msg.peerId); state.capHeard.delete(msg.peerId); state.capStat.delete(msg.peerId);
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
          state.handRaised = Boolean(msg.peer.handRaised);
          $("callMyNameLabel").textContent = msg.peer.name;
          $("inpName").value = msg.peer.name;
          // Persist renamed display name so Host & Co-Host never have to retype it next meeting
          saveDisplayName(msg.peer.name);
          updateHostUI();
          updateCallLabels();
          ccClearIfNotHost();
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
        if (msg.reason === "media_rejected") {
          toast(state.brand === "bh" ? "La nota no se pudo enviar (formato o tamaño). Prueba una más corta, o envíala por WhatsApp." : "The note could not be sent (format or size). Try a shorter one, or send it by WhatsApp.", 6000);
        } else if (msg.reason === "rate_limited" || msg.reason === "recipient_left" || msg.reason === "media_rate_limited") {
          toast(state.brand === "bh"
            ? (msg.reason === "rate_limited" ? "Vas muy rápido: espera un momento."
              : msg.reason === "media_rate_limited" ? "Una nota de voz o video cada 20 segundos." : "Esa persona ya salió; el mensaje no se envió.")
            : (msg.reason === "rate_limited" ? "Slow down a little."
              : msg.reason === "media_rate_limited" ? "One voice or video note every 20 seconds." : "That person has left; the message was not sent."));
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

      // Microphone and camera are only ever turned ON by the person themselves, after a prompt (each time).
      case "force_unmute":
      case "ask_unmute":
        state.askKind = "mic";
        $("askUnmuteText").textContent = state.brand === "bh"
          ? `${msg.by} te pide activar tu micrófono.`
          : `${msg.by} is asking you to unmute your microphone.`;
        $("btnAcceptUnmute").textContent = tr("unmute_now");
        openModal("modalAskUnmute");
        break;

      case "force_stop_video":
        if (!state.videoOff) await toggleCamera(true);
        toast(state.brand === "bh" ? `Cámara apagada por ${msg.by}` : `Camera stopped by ${msg.by}`);
        break;

      case "force_start_video":
      case "ask_start_video":
        state.askKind = "cam";
        $("askUnmuteText").textContent = state.brand === "bh"
          ? `${msg.by} te pide encender tu cámara.`
          : `${msg.by} is asking you to turn on your camera.`;
        $("btnAcceptUnmute").textContent = state.brand === "bh" ? "Encender Cámara" : "Turn Camera On";
        openModal("modalAskUnmute");
        break;

      case "broadcast_notice":
        speakBroadcastNotice(msg.action, msg.destinations || []);
        break;

      case "present_request":
        toast(state.brand === "bh"
          ? `🎞️ ${msg.name} pide permiso para compartir páginas del himnario (botón 🎞️ junto a su nombre en Participantes).`
          : `🎞️ ${msg.name} asks to share hymnal pages (🎞️ next to their name in Participants).`, 7000);
        renderParticipants();
        break;

      case "presenter_token":
        if (msg.presenterToken) state.presenterToken = msg.presenterToken;
        break;

      case "presenter_role":
        state.canPresent = Boolean(msg.canPresent || isModerator());
        if (msg.presenterToken) state.presenterToken = msg.presenterToken;
        if (Array.isArray(msg.slides)) state.slides = msg.slides;
        updateHostUI();
        renderSlideDeck();
        toast(state.brand === "bh"
          ? (state.canPresent ? "🎞️ Ahora tienes permiso para presentar texto/sonido/diapositivas." : "Permiso de presentación retirado.")
          : (state.canPresent ? "🎞️ You are now an Authorized Presenter (slides/text/sound)." : "Presenter permission removed."));
        break;

      case "deck_updated":
        state.slides = Array.isArray(msg.slides) ? msg.slides : [];
        renderSlideDeck();
        break;

      case "present_slide":
        // someone else changed the screen: our arrow keys stop driving it
        if (proy.idx >= 0 && !(msg.slide && !msg.slide.body && Date.now() - (proy.blackAt || 0) < 5000)
            && (!msg.slide || msg.slide.body !== (proy.slides[proy.idx] || {}).body)) { proy.idx = -1; $("proyCtl").classList.add("hidden"); }
        state.activeSlide = msg.slide || null;
        renderActiveSlide();
        refreshStageLayout();
        break;

      case "stage_overlay":
        state.textOverlay = msg.overlay || null;
        renderStageOverlay();
        break;

      case "stage_audio":
        state.audioState = msg.audio || null;
        applyStageAudio(state.audioState);
        break;

      case "role_changed":
        state.isHost = Boolean(msg.isHost);
        state.isCoHost = Boolean(msg.isCoHost);
        if (msg.canPresent !== undefined) state.canPresent = Boolean(msg.canPresent || isModerator());
        if (msg.hostToken) state.hostToken = msg.hostToken;
        if (msg.modToken) state.modToken = msg.modToken;
        if (!msg.isHost && !msg.isCoHost) state.modToken = null;
        if (!msg.isHost) state.hostToken = null;  // a handed-over or reclaimed seat: that token is dead
        if (msg.presenterToken) state.presenterToken = msg.presenterToken;
        if (Array.isArray(msg.slides)) { state.slides = msg.slides; renderSlideDeck(); }
        updateHostUI();
        updateWbUI();
        ccClearIfNotHost();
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

      case "mod_token":
        state.modToken = msg.modToken || null;
        break;

      case "captions_state": {
        const was = Boolean(state.captions && state.captions.active);
        state.captions = msg.captions || { available: false, active: false, langs: [] };
        if (!state.captions.limit) state.capLimitShown = false;  // next time (or next day) it is shown again
        if (state.captions.limit && !state.capLimitShown) {
          state.capLimitShown = true;
          toast(state.brand === "bh" || state.capRead === "es"
            ? "⚠ Subtítulos en pausa: se acabó la cuota gratuita diaria de Cloudflare. Vuelven a las 00:00 UTC (21:00 en Chile)."
            : "⚠ Subtitles paused: Cloudflare's free daily allowance is used up. They return at 00:00 UTC.", 12000);
        }
        if (!was && state.captions.active) {
          toast(state.brand === "bh" || state.capRead === "es"
            ? "💬 Subtítulos automáticos activos: lo que se dice se transcribe (Cloudflare)."
            : "💬 Live subtitles are on: what is said is transcribed automatically (Cloudflare).", 6000);
        }
        capUpdateUI();
        break;
      }

      case "caption":
        capShow(msg);
        break;

      case "rsvp_list":  // hosts / co-hosts: who said Yes / No / Maybe for this meeting (John 1 Dec)
        if (isModerator()) rsvpRenderList(msg.lists || []);
        break;

      case "cap_status": {  // hosts only (John 1 Dec): every participant's subtitle settings
        if (!isModerator()) break;
        state.capStat = new Map(Object.entries(msg.peers || {}));
        for (const m of [state.capLive, state.capHeard]) for (const k of [...m.keys()]) if (!state.capStat.has(k)) m.delete(k);
        ccRefreshAll();
        break;
      }

      case "cap_live": {  // hosts only: a phrase was transcribed (or failed); who received it
        if (!isModerator() || !state.peers.has(msg.peerId)) break;
        const now = Date.now();
        state.capLive.set(msg.peerId, { at: now, status: String(msg.status || ""), missing: Array.isArray(msg.missing) ? msg.missing : [] });
        (Array.isArray(msg.readers) ? msg.readers : []).forEach((r) => state.capHeard.set(r, now));
        ccRefreshAll();
        setTimeout(ccRefreshAll, CC_LIVE_MS + 100);  // each light goes out on its own time (review a9f61d1)
        break;
      }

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
    armBackGuard();  // Back closes menus instead of leaving (Pamela, 29 Nov)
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
    renderSlideDeck();
    renderActiveSlide();
    renderStageOverlay();
    if (state.audioState) applyStageAudio(state.audioState);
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
    history.replaceState(state.backGuard ? { meetingGuard: true } : null, "", u.toString());
    state.callUrl = u.toString();
    updateDownloadLinks();
  }

  function createPc(remoteId) {
    closePeerPc(remoteId);
    const pc = new RTCPeerConnection(state.iceConfig || ICE_CONFIG);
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
    pc.addEventListener("connectionstatechange", () => { if (pc.connectionState === "connected") capIfRelayed(pc); });
    return pc;
  }

  // Video through the Cloudflare relay (TURN) is paid beyond the free 1,000 GB a month, and in a mesh one relayed phone
  // carries every stream in and out (John 29 Nov: "a limit that makes sense"). A relayed connection sends its video at
  // most 300 kbps: still clear for a face or a hymnal page, about a third of the usual traffic. Both ends see the same
  // relayed pair, so both directions are capped. Re-checked every 15 s (screen share added later, ICE restarts).
  const RELAY_VIDEO_MAX_BPS = 300_000;
  async function capIfRelayed(pc) {
    try {
      if (pc.connectionState !== "connected") return;
      const stats = await pc.getStats();
      const byId = new Map();
      let pairId = null;
      stats.forEach((r) => {
        byId.set(r.id, r);
        if (r.type === "transport" && r.selectedCandidatePairId) pairId = r.selectedCandidatePairId;
      });
      if (!pairId) stats.forEach((r) => { if (!pairId && r.type === "candidate-pair" && r.nominated && r.state === "succeeded") pairId = r.id; });
      const pair = pairId && byId.get(pairId);
      if (!pair) return;
      const loc = byId.get(pair.localCandidateId), rem = byId.get(pair.remoteCandidateId);
      if (!((loc && loc.candidateType === "relay") || (rem && rem.candidateType === "relay"))) return;
      for (const s of pc.getSenders()) {
        if (!s.track || s.track.kind !== "video") continue;
        const p = s.getParameters();
        if (!p.encodings || !p.encodings.length) p.encodings = [{}];
        if (p.encodings.every((e) => e.maxBitrate && e.maxBitrate <= RELAY_VIDEO_MAX_BPS)) continue;
        p.encodings.forEach((e) => { e.maxBitrate = RELAY_VIDEO_MAX_BPS; });
        await s.setParameters(p);
      }
    } catch (_) {}
  }
  setInterval(() => { for (const pc of state.pcs.values()) capIfRelayed(pc); }, 15000);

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
        <div class="tile-label"></div>
        <div class="tile-cc"></div>`;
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
    const cc = tile.querySelector(".tile-cc");
    if (cc) cc.innerHTML = ccBadgeHtml(peer.peerId);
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
    const hasSlide = Boolean(state.activeSlide);
    const globalSpot = state.room?.spotlightId && state.peers.has(state.room.spotlightId) ? state.room.spotlightId : null;
    const hasScreen = Boolean(activeSharerId && activeScrStream);
    const isSpeaker = !hasScreen && !wbOpen && !hasSlide && (state.viewMode === "speaker" || Boolean(globalSpot)) && allTiles.length > 0;
    const useTopStrip = hasScreen || wbOpen || hasSlide || isSpeaker;

    $("btnViewGallery").classList.toggle("active", !isSpeaker && !hasScreen && !wbOpen && !hasSlide);
    $("btnViewSpeaker").classList.toggle("active", isSpeaker);
    wrap.classList.toggle("top-strip-mode", useTopStrip);
    wrap.classList.toggle("gallery-mode", !useTopStrip);
    $("btnStripLeft").classList.toggle("hidden", !useTopStrip);
    $("btnStripRight").classList.toggle("hidden", !useTopStrip);
    $("stripResizer").classList.toggle("hidden", !useTopStrip);
    $("topSharePill").classList.toggle("hidden", !hasScreen);

    scrStage.classList.toggle("hidden", !hasScreen);
    wbStage.classList.toggle("hidden", !wbOpen || hasScreen);
    $("slideDeckStage").classList.toggle("hidden", !hasSlide || hasScreen || wbOpen);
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
    } else if (wbOpen || hasSlide) {
      allTiles.forEach((t) => grid.appendChild(t));
      if (wbOpen) requestAnimationFrame(() => window.WhiteboardEngine.resize());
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

  // Reactions with words (John 29 Nov: church and business meetings), shown under the emoji on the tile
  const REACTION_LABELS = {
    "👍": ["Me gusta", "Like"],
    "👏": ["Aplausos", "Applause"],
    "❤️": ["Con cariño", "Love it"],
    "😂": ["Risa", "Laughing"],
    "🙏": ["Orando", "Praying"],
    "🎉": ["¡Celebremos!", "Celebrate"],
    "🙌": ["¡Amén!", "Amen!"],
    "😔": ["Convicto de pecado", "Convicted of sin"],
    "😢": ["Triste", "Sad"],
    "😍": ["Enamorado", "In love"],
    "😃": ["Encantado", "Delighted"],
    "📖": ["Estudioso", "Studious"],
    "🤨": ["Dudoso", "Questionable"],
    "❓": ["Tengo una pregunta", "I have a question"],
    "🙋": ["Quiero hablar", "I'd like to speak"],
    "🤔": ["Pensativo", "Thinking"],
    "✅": ["De acuerdo", "Agree"],
    "❌": ["En desacuerdo", "Disagree"],
    "💡": ["¡Buena idea!", "Good idea"],
    "😴": ["Aburrido", "Bored"],
    "☕": ["Necesito una pausa", "Need a break"],
    "🔇": ["No se escucha", "Can't hear you"]
  };

  function showTileReaction(peerId, emoji) {
    const tile = document.querySelector(`.video-tile[data-peer="${peerId}"]`);
    if (!tile) return;
    const el = document.createElement("div");
    el.className = "tile-reaction";
    el.textContent = emoji;
    const lbl = REACTION_LABELS[emoji];
    if (lbl) {
      const t = document.createElement("span");
      t.className = "tile-reaction-label";
      t.textContent = state.brand === "bh" ? lbl[0] : lbl[1];
      el.appendChild(t);
    }
    tile.appendChild(el);
    setTimeout(() => el.remove(), lbl ? 3400 : 2700);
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
          ${mod && p.wantsPresent ? `<span class="badge-warn" title="${escapeHtml(tr("wants_present_badge"))}">🎞️❓ ${escapeHtml(tr("wants_present_badge"))}</span>` : ""}
          ${mod ? `<div class="cc-row" data-cc-peer="${escapeHtml(p.peerId)}">${ccBadgeHtml(p.peerId)}</div>` : ""}
        </div>
        <div class="person-actions">
          ${!isMe ? `<button class="btn btn-ghost btn-xs" data-p-dm="${escapeHtml(p.peerId)}" title="${es ? "Mensaje privado" : "Direct Message"}">💬</button>` : ""}
          ${mod ? `<button class="btn btn-ghost btn-xs" data-p-spot="${escapeHtml(p.peerId)}" title="${isSpot ? (es ? "Quitar destacado" : "Remove Spotlight") : (es ? "Destacar para todos" : "Spotlight for Everyone")}">${isSpot ? "📌✓" : "📌"}</button>` : ""}
          ${canRename ? `<button class="btn btn-ghost btn-xs" data-p-rename="${escapeHtml(p.peerId)}" title="${es ? "Renombrar" : "Rename"}">✏️</button>` : ""}
          ${mod && !isMe ? `<button class="btn btn-ghost btn-xs" data-p-mute="${escapeHtml(p.peerId)}" title="${p.muted ? (es ? "Activar micrófono" : "Unmute") : (es ? "Silenciar" : "Mute")}">${p.muted ? "🎙️✓" : "🔇"}</button>` : ""}
          ${mod && !isMe ? `<button class="btn btn-ghost btn-xs" data-p-vid="${escapeHtml(p.peerId)}" title="${p.videoOff ? (es ? "Activar cámara" : "Start Video") : (es ? "Apagar cámara" : "Stop Video")}">${p.videoOff ? "📷✓" : "📷✕"}</button>` : ""}
          ${mod && !isMe && !p.isHost && !p.isCoHost ? `<button class="btn ${p.wantsPresent && !p.canPresent ? "btn-primary" : "btn-ghost"} btn-xs" data-p-pres="${escapeHtml(p.peerId)}" data-cur-pres="${p.canPresent ? "1" : "0"}" title="${p.canPresent ? (es ? "Quitar permiso de presentador" : "Revoke Presenter") : (es ? "Autorizar para presentar slides/sonido" : "Allow Slides/Sound")}">${p.canPresent ? (es ? "🎞️ Quitar himnario" : "🎞️ Stop presenting") : (es ? "🎞️ Permitir himnario" : "🎞️ Allow presenting")}</button>` : ""}
          ${mod && p.handRaised ? `<button class="btn btn-ghost btn-xs" data-p-lower="${escapeHtml(p.peerId)}" title="${es ? "Bajar mano" : "Lower Hand"}">✋↓</button>` : ""}
          ${mod && !isMe && !p.isHost ? `<button class="btn btn-ghost btn-xs" data-p-cohost="${escapeHtml(p.peerId)}" data-cur-cohost="${p.isCoHost ? "1" : "0"}" title="${p.isCoHost ? (es ? "Quitar Coanfitrión" : "Remove Co-Host") : (es ? "Hacer Coanfitrión" : "Make Co-Host")}">${p.isCoHost ? "☆✕" : "☆+"}</button>` : ""}
          ${state.isHost && !isMe ? `<button class="btn btn-ghost btn-xs" data-p-makehost="${escapeHtml(p.peerId)}" title="${es ? "Transferir Anfitrión" : "Make Host"}">👑 ${es ? "Hacer anfitrión" : "Make host"}</button>` : ""}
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
    let mediaHtml = "";
    if (m.media && m.media.dataUrl) {
      if (m.media.kind === "audio") mediaHtml = `<audio controls src="${escapeHtml(m.media.dataUrl)}"></audio>`;
      else if (m.media.kind === "video") mediaHtml = `<video controls playsinline src="${escapeHtml(m.media.dataUrl)}"></video>`;
    } else if (m.mediaKind) {
      const es = state.brand === "bh";
      const what = m.mediaKind === "video" ? (es ? "nota de video" : "video note") : (es ? "nota de voz" : "voice note");
      mediaHtml = `<div class="muted" style="font-size:.8rem;font-style:italic;">${escapeHtml(es ? `(${what} enviada antes de que entraras)` : `(${what} sent before you joined)`)}</div>`;
    }
    el.innerHTML = `<div class="chat-msg-head">${senderHtml}<span>${t}</span></div>${m.text ? `<div>${escapeHtml(m.text)}</div>` : ""}${mediaHtml}`;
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
    // Everyone (not only the recorder) sees a standing notice while the meeting is recorded or broadcast.
    const recOn = (state.room.recordingDestinations || []).length > 0;
    const anyOn = recOn || live.length > 0;
    $("badgeRecNotice").classList.toggle("hidden", !anyOn);
    $("badgeRecNotice").textContent = state.brand === "bh"
      ? (live.length && recOn ? "● Esta reunión se graba y se transmite" : live.length ? "● Esta reunión se transmite en vivo" : "● Esta reunión se graba")
      : (live.length && recOn ? "● This meeting is recorded and broadcast" : live.length ? "● This meeting is broadcast live" : "● This meeting is being recorded");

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
    const canPres = Boolean(mod || state.canPresent);
    document.querySelectorAll(".host-only").forEach((el) => el.classList.toggle("hidden", !state.isHost));
    document.querySelectorAll(".mod-only").forEach((el) => el.classList.toggle("hidden", !mod));
    $("btnCameras").classList.toggle("hidden", !mod || !(state.camBrands || []).includes(state.brand));  // never on BH
    document.querySelectorAll(".presenter-only").forEach((el) => el.classList.toggle("hidden", !canPres));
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
    $("lblLive").textContent = state.liveActive ? (state.brand === "bh" ? "Detener En Vivo" : "Stop Live") : tr("z_live");
    $("btnStopLiveStream").classList.toggle("hidden", !(state.liveActive || state.recActive));
    $("btnStartLiveStream").classList.toggle("hidden", state.liveActive && state.recActive);
    if ($("btnHandBar")) {
      $("btnHandBar").classList.toggle("hand-up", state.handRaised);
      $("lblHandBar").textContent = state.handRaised ? tr("z_hand_down") : tr("z_hand");
    }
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

  // John 29 Nov: after the browser's own "Stop sharing" bar (shown on the SHARED tab) he was left on that page and
  // thought he had left the meeting. A page may not switch or close tabs by itself, so: try to focus the meeting;
  // if it is hidden, mark its tab title and offer a notification whose click brings the meeting back.
  let returnTitleTimer = null;
  function guideBackToMeeting() {
    try { window.focus(); } catch (_) {}
    if (!document.hidden) return;
    const es = state.brand === "bh";
    const original = document.title;
    const mark = es ? "🔴 Volver a la reunión" : "🔴 Back to the meeting";
    let on = false;
    clearInterval(returnTitleTimer);
    returnTitleTimer = setInterval(() => { on = !on; document.title = on ? mark : original; }, 1000);
    const restore = () => {
      if (document.hidden) return;
      clearInterval(returnTitleTimer); returnTitleTimer = null;
      document.title = original;
      document.removeEventListener("visibilitychange", restore);
    };
    document.addEventListener("visibilitychange", restore);
    try {
      if ("Notification" in window && Notification.permission === "granted") {
        const n = new Notification(es ? "Dejaste de compartir pantalla" : "You stopped sharing", {
          body: es ? "Toca aquí para volver a la reunión." : "Click here to return to the meeting.",
          icon: BRANDS[state.brand]?.icon, tag: "meetings-return", requireInteraction: true,
        });
        n.onclick = () => { try { window.focus(); } catch (_) {} n.close(); };
      }
    } catch (_) {}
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
      const ds = await navigator.mediaDevices.getDisplayMedia({
        video: true, audio: true,
        selfBrowserSurface: "exclude",  // never offer the meeting tab itself (a mirror tunnel)
        surfaceSwitching: "include",
      });
      await beginShare(ds);
    } catch (_) {}
  }

  // v2.6: the screen-share path for any stream (a screen, or an IP camera drawn on a canvas)
  async function beginShare(ds, fromCamera = false) {
    {
      state.screenStream = ds;
      state.sharing = true;
      // The browser's own "Stop sharing" bar ends the track: stop cleanly AND guide the person back to the meeting.
      ds.getVideoTracks()[0].onended = () => { if (state.sharing) { toggleScreenShare(true); if (!fromCamera) guideBackToMeeting(); } };
      try {
        if ("Notification" in window && Notification.permission === "default") Notification.requestPermission().catch(() => {});
      } catch (_) {}
      sendWs({ type: "screen_share", active: true, streamId: ds.id });
      for (const [remoteId, pc] of state.pcs.entries()) {
        const added = [];
        for (const t of ds.getTracks()) added.push(pc.addTrack(t, ds));
        state.screenSenders.set(remoteId, added);
      }
      await renegotiateAll();
      updateCallLabels();
      refreshStageLayout();
    }
  }

  // ==================== PROYECTOR (v2.5, John 30 Nov 2026) ====================
  // Our own worship projector: library (songs, cards, Greek/Hebrew), Bible (RVR1960 + per-verse RV1909 on BH; NKJV in
  // English), order of service. Everyone receives a ~1 KB text slide and draws it (Valentín: small PCs, weak internet).
  const proy = { tab: "lib", items: [], agenda: [], versions: [], defVer: "", slides: [], idx: -1, cur: null, bible: null, alt: {} };

  function proyEs() { return state.brand === "bh" || navigator.language.startsWith("es"); }
  function proyH(json) { const h = camModHeaders(); if (json) h["Content-Type"] = "application/json"; return h; }

  async function proyOpen() {
    const es = proyEs();
    $("ptLib").textContent = es ? "Biblioteca" : "Library";
    $("ptBible").textContent = es ? "Biblia" : "Bible";
    $("ptOrder").textContent = es ? "Orden del culto" : "Order of service";
    $("ptImport").textContent = es ? "Importar" : "Import";
    $("proySearch").placeholder = es ? "Buscar himno, tarjeta o palabra…" : "Search song, card or word…";
    $("btnProyFind").textContent = es ? "Buscar" : "Find";
    $("btnProyImport").textContent = es ? "Importar" : "Import";
    $("btnProyNewCard").textContent = es ? "Guardar tarjeta" : "Save card";
    $("proyNewTitle").placeholder = es ? "Título de la tarjeta" : "Card title";
    $("proyNewBody").placeholder = es ? "Texto (anuncios, puntos del sermón…)" : "Text (announcements, sermon points…)";
    $("btnProyShowFirst").textContent = es ? "▶ Mostrar" : "▶ Show";
    $("btnProyAddOrder").textContent = es ? "+ Orden" : "+ Order";
    $("proyImportHelp").textContent = es
      ? "Glosario del sermón (.html), sermón (.docx), himnos en texto (.txt: línea en blanco = nueva estrofa; «Coro:» nombra la estrofa), OpenLyrics/OpenSong (.xml) o cancioneros de VideoPsalm (.vpc sin candado)."
      : "Sermon glossary (.html), sermon (.docx), songs as text (.txt: blank line = new verse; 'Chorus:' names it), OpenLyrics/OpenSong (.xml) or unlocked VideoPsalm songbooks (.vpc).";
    $("proyOrderNote").textContent = es ? "Toca un elemento para verlo; ▲▼ para ordenar. Se guarda solo." : "Tap an item to preview; ▲▼ to reorder. Saved automatically.";
    openModal("modalProy");
    await proyLoad();
    proyTab(proy.tab);
  }

  async function proyLoad() {
    try {
      const d = await (await fetch("/api/proyector/library", { headers: proyH() })).json();
      proy.items = d.items || [];
      proy.versions = d.versions || [];
      proy.defVer = proy.defVer || d.defaultVersion || "RVR1960";
      $("proyVer").innerHTML = proy.versions.map((v) => `<option value="${v}">${v}</option>`).join("");
      $("proyVer").value = proy.defVer;
    } catch (_) { proy.items = []; }
    try {
      const a = await (await fetch(`/api/proyector/agenda/${encodeURIComponent(state.room.code)}`, { headers: proyH() })).json();
      proy.agenda = a.entries || [];
    } catch (_) { proy.agenda = []; }
    proyRenderLib();
    proyRenderOrder();
  }

  function proyTab(t) {
    proy.tab = t;
    document.querySelectorAll("#modalProy [data-ptab]").forEach((b) => b.classList.toggle("active", b.dataset.ptab === t));
    for (const [k, id] of [["lib", "pLib"], ["bible", "pBible"], ["order", "pOrder"], ["import", "pImport"]]) $(id).classList.toggle("hidden", k !== t);
  }

  const PROY_ICON = { song: "🎵", text: "📝", greek: "Ω" };
  function proyRenderLib() {
    const q = ($("proySearch").value || "").trim().toLowerCase();
    const list = proy.items.filter((it) => !q || JSON.stringify(it).toLowerCase().includes(q)).slice(0, 300);
    $("proyLibList").innerHTML = list.length ? list.map((it) => `<button type="button" class="proy-item" data-pitem="${escapeHtml(it.id)}">
        <span>${PROY_ICON[it.kind] || "•"}</span> ${it.number ? `<b>${escapeHtml(it.number)}</b> ` : ""}${escapeHtml(it.title)}</button>`).join("")
      : `<div class="muted">${proyEs() ? "La biblioteca está vacía: usa «Importar»." : "The library is empty: use 'Import'."}</div>`;
  }

  function proySlidesForItem(it) {
    if (it.kind === "song") {
      const n = it.sections.length;
      return it.sections.map((s, i) => ({ style: "song", title: (it.number ? it.number + " · " : "") + it.title, body: s.text, footer: `${s.label} · ${i + 1}/${n}` }));
    }
    if (it.kind === "greek") {
      const body = [it.translit, it.meaning, it.heading ? `${it.heading}: ${it.note || ""}` : it.note].filter(Boolean).join("\n\n");
      return [{ style: "greek", title: it.orig || it.title, body, footer: it.ref || "" }];
    }
    return [{ style: "text", title: it.title, body: it.body || "", footer: "" }];
  }

  function proySetPreview(title, slides, cur) {
    proy.cur = cur;
    proy.prevSlides = slides;
    $("proyPrevTitle").textContent = title || "";
    $("btnProyShowFirst").classList.toggle("hidden", !slides.length);
    $("btnProyAddOrder").classList.toggle("hidden", !cur);
    $("proyPreview").innerHTML = slides.map((s, i) => `<div class="proy-slide" data-pslide="${i}" dir="auto">
        <div class="proy-slide-t">${escapeHtml(s.footer || s.title)}</div><div class="proy-slide-b">${escapeHtml(s.body.slice(0, 260))}</div>
        <button type="button" class="btn btn-primary btn-xs" data-pshow="${i}">${proyEs() ? "Mostrar" : "Show"}</button></div>`).join("");
  }

  function proyShowFrom(slides, i) {
    proy.slides = slides;
    proyShow(i);
  }

  function proyShow(i) {
    if (!proy.slides.length) return;
    proy.idx = Math.max(0, Math.min(proy.slides.length - 1, i));
    const s = proy.slides[proy.idx];
    sendWs({ type: "present_slide", slide: { kind: "text", style: s.style, title: s.title.slice(0, 140), body: s.body.slice(0, 3000), footer: (s.footer || "").slice(0, 200) } });
    $("proyCtl").classList.remove("hidden");
    $("proyCtlLbl").textContent = `${s.title.slice(0, 40)} · ${proy.idx + 1}/${proy.slides.length}`;
    document.querySelectorAll("#proyPreview .proy-slide").forEach((el) => el.classList.toggle("on", proy.prevSlides === proy.slides && Number(el.dataset.pslide) === proy.idx));
  }

  function proyBlack() { proy.blackAt = Date.now(); sendWs({ type: "present_slide", slide: { kind: "text", style: "text", title: "", body: "", footer: "" } }); }
  function proyStop() {
    sendWs({ type: "present_slide", slide: null });
    proy.idx = -1;
    $("proyCtl").classList.add("hidden");
  }

  async function proyFindBible(refOverride, verOverride, altOverride) {
    const es = proyEs();
    const ref = (refOverride ?? $("proyRef").value).trim();
    const ver = verOverride || $("proyVer").value || proy.defVer;
    if (altOverride) proy.alt = { ...altOverride };
    if (!ref) return null;
    $("proyBibleMsg").textContent = es ? "Buscando…" : "Looking up…";
    const alt = Object.entries(proy.alt).map(([v, x]) => `${v}:${x}`).join(",");
    const r = await fetch(`/api/proyector/bible?ref=${encodeURIComponent(ref)}&v=${encodeURIComponent(ver)}&alt=${encodeURIComponent(alt)}`, { headers: proyH() });
    const d = await r.json().catch(() => ({}));
    if (!r.ok) {
      $("proyBibleMsg").textContent = "⚠ " + ({ bad_reference: es ? "Referencia no reconocida (ej. Juan 3:16-18)" : "Reference not recognised (e.g. John 3:16-18)",
        bible_unavailable: es ? "La fuente bíblica no responde; intenta de nuevo" : "The Bible source is not answering; try again" }[d.error] || d.error || r.status);
      return null;
    }
    $("proyBibleMsg").textContent = d.verses.length >= 60 ? (es ? "Se muestran los primeros 60 versículos; pide un rango más corto." : "First 60 verses shown; ask for a shorter range.") : "";
    proy.bible = { ref, ver, data: d };
    const slides = d.verses.map((v) => ({ style: "bible", title: `${d.ref.split(":")[0]}:${v.v} (${v.version})`, body: v.text, footer: "", v: v.v, version: v.version }));
    proySetPreview(`${d.ref} (${ver})`, slides, { kind: "bible", ref, version: ver, alt: { ...proy.alt } });
    // per-verse version switch (RVR1960 <-> RV1909) for the Spanish versions
    if (ver === "RVR1960" || ver === "RV1909") {
      const other = ver === "RVR1960" ? "RV1909" : "RVR1960";
      document.querySelectorAll("#proyPreview .proy-slide").forEach((el) => {
        const s = slides[Number(el.dataset.pslide)];
        const b = document.createElement("button");
        b.type = "button"; b.className = "btn btn-ghost btn-xs"; b.dataset.palt = String(s.v);
        b.textContent = s.version === ver ? other : ver;
        el.appendChild(b);
      });
    }
    return slides;
  }

  let proySaving = Promise.resolve();
  function proySaveAgenda() {
    proySaving = proySaving.then(proySaveAgendaNow, proySaveAgendaNow);
    return proySaving;
  }

  async function proySaveAgendaNow() {
    try {
      const r = await fetch(`/api/proyector/agenda/${encodeURIComponent(state.room.code)}`, { method: "PUT", headers: proyH(true), body: JSON.stringify({ entries: proy.agenda }) });
      const d = await r.json();
      if (d.entries) proy.agenda = d.entries;
    } catch (_) {}
    proyRenderOrder();
  }

  function proyEntryLabel(e) {
    if (e.kind === "item") { const it = proy.items.find((x) => x.id === e.id); return it ? `${PROY_ICON[it.kind] || ""} ${it.title}` : "?"; }
    if (e.kind === "bible") return `📖 ${e.ref} (${e.version}${Object.keys(e.alt || {}).length ? " + RV1909" : ""})`;
    return `📝 ${e.title}`;
  }

  function proyRenderOrder() {
    $("proyOrder").innerHTML = proy.agenda.length ? proy.agenda.map((e, i) => `<div class="proy-ord">
        <button type="button" class="proy-item" data-pord="${i}">${i + 1}. ${escapeHtml(proyEntryLabel(e))}</button>
        <button type="button" class="btn btn-ghost btn-xs" data-pup="${i}">▲</button><button type="button" class="btn btn-ghost btn-xs" data-pdown="${i}">▼</button>
        <button type="button" class="btn btn-ghost btn-xs" data-prm="${i}">✕</button></div>`).join("")
      : `<div class="muted">${proyEs() ? "Vacío. Agrega con «+ Orden» desde la Biblioteca o la Biblia." : "Empty. Add with '+ Order' from the Library or the Bible."}</div>`;
  }

  async function proyOpenEntry(e) {
    if (e.kind === "item") {
      const it = proy.items.find((x) => x.id === e.id);
      if (it) proySetPreview(it.title, proySlidesForItem(it), { kind: "item", id: it.id });
    } else if (e.kind === "bible") {
      await proyFindBible(e.ref, e.version, e.alt || {});
    } else {
      proySetPreview(e.title, [{ style: "text", title: e.title, body: e.body || "", footer: "" }], null);
    }
  }

  async function proyImport() {
    const es = proyEs();
    const files = $("proyFiles").files;
    if (!files || !files.length) return;
    const fd = new FormData();
    for (const f of files) fd.append("file", f, f.name);
    $("proyImportMsg").textContent = es ? "Importando…" : "Importing…";
    $("btnProyImport").disabled = true;
    try {
      const r = await fetch("/api/proyector/import", { method: "POST", headers: proyH(), body: fd });
      const d = await r.json();
      $("proyImportMsg").textContent = r.ok ? `✓ ${d.added} ${es ? "agregados" : "added"}${d.failed && d.failed.length ? " · ⚠ " + d.failed.join(", ") : ""}` : "⚠ " + (d.error || r.status);
      $("proyFiles").value = "";
      await proyLoad();
    } catch (err) { $("proyImportMsg").textContent = "⚠ " + err.message; }
    finally { $("btnProyImport").disabled = false; }
  }

  async function proyNewCard() {
    const title = $("proyNewTitle").value.trim(), body = $("proyNewBody").value.trim();
    if (!title) return;
    const r = await fetch("/api/proyector/library", { method: "POST", headers: proyH(true), body: JSON.stringify({ kind: "text", title, body }) });
    if (r.ok) { $("proyNewTitle").value = ""; $("proyNewBody").value = ""; await proyLoad(); proyTab("lib"); }
  }

  function proyKeys(e) {
    if (proy.idx < 0 || !proy.slides.length || !state.room) return;
    if (e.ctrlKey || e.altKey || e.metaKey) return;
    const t = e.target;
    if (t && (t.isContentEditable || ["INPUT", "TEXTAREA", "SELECT"].includes(t.tagName))) return;
    if (document.querySelector(".modal:not(.hidden)")) return;
    if (e.key === "ArrowRight" || e.key === "PageDown") { e.preventDefault(); proyShow(proy.idx + 1); }
    else if (e.key === "ArrowLeft" || e.key === "PageUp") { e.preventDefault(); proyShow(proy.idx - 1); }
    else if (e.key === "b" || e.key === "B") { e.preventDefault(); proyBlack(); }
    else if (e.key === "Escape") { proyStop(); }
  }

  function proyWire() {
    $("btnProy").addEventListener("click", proyOpen);
    $("btnProyOpen").addEventListener("click", proyOpen);
    $("btnProyClose").addEventListener("click", () => closeModal("modalProy"));
    document.querySelectorAll("#modalProy [data-ptab]").forEach((b) => b.addEventListener("click", () => proyTab(b.dataset.ptab)));
    $("proySearch").addEventListener("input", proyRenderLib);
    $("proyLibList").addEventListener("click", (e) => {
      const b = e.target.closest("[data-pitem]");
      const it = b && proy.items.find((x) => x.id === b.dataset.pitem);
      if (it) proySetPreview(it.title, proySlidesForItem(it), { kind: "item", id: it.id });
    });
    $("btnProyFind").addEventListener("click", () => { proy.alt = {}; proyFindBible(); });
    $("proyRef").addEventListener("keydown", (e) => { if (e.key === "Enter") { proy.alt = {}; proyFindBible(); } });
    $("proyPreview").addEventListener("click", async (e) => {
      const sh = e.target.closest("[data-pshow]");
      if (sh) { proyShowFrom(proy.prevSlides, Number(sh.dataset.pshow)); return; }
      const al = e.target.closest("[data-palt]");
      if (al && proy.bible) {
        const v = al.dataset.palt;
        const base = proy.bible.ver;
        if (proy.alt[v]) delete proy.alt[v]; else proy.alt[v] = base === "RVR1960" ? "RV1909" : "RVR1960";
        await proyFindBible(proy.bible.ref, base);
      }
    });
    $("btnProyShowFirst").addEventListener("click", () => { proyShowFrom(proy.prevSlides || [], 0); closeModal("modalProy"); });
    $("btnProyAddOrder").addEventListener("click", async () => {
      if (!proy.cur) return;
      proy.agenda.push(proy.cur.kind === "bible" ? { kind: "bible", ref: proy.cur.ref, version: proy.cur.version, alt: proy.cur.alt || {} } : proy.cur);
      await proySaveAgenda();
      toast(proyEs() ? "Agregado al orden del culto" : "Added to the order of service");
    });
    $("proyOrder").addEventListener("click", async (e) => {
      const o = e.target.closest("[data-pord]"), up = e.target.closest("[data-pup]"), dn = e.target.closest("[data-pdown]"), rm = e.target.closest("[data-prm]");
      if (o) { await proyOpenEntry(proy.agenda[Number(o.dataset.pord)]); return; }
      const i = Number((up || dn || rm || {}).dataset?.pup ?? (up || dn || rm || {}).dataset?.pdown ?? (up || dn || rm || {}).dataset?.prm);
      if (Number.isNaN(i)) return;
      if (rm) proy.agenda.splice(i, 1);
      else if (up && i > 0) [proy.agenda[i - 1], proy.agenda[i]] = [proy.agenda[i], proy.agenda[i - 1]];
      else if (dn && i < proy.agenda.length - 1) [proy.agenda[i + 1], proy.agenda[i]] = [proy.agenda[i], proy.agenda[i + 1]];
      await proySaveAgenda();
    });
    $("btnProyImport").addEventListener("click", proyImport);
    $("btnProyNewCard").addEventListener("click", proyNewCard);
    $("btnProyPrev").addEventListener("click", () => proyShow(proy.idx - 1));
    $("btnProyNext").addEventListener("click", () => proyShow(proy.idx + 1));
    $("btnProyBlack").addEventListener("click", proyBlack);
    $("btnProyStop").addEventListener("click", proyStop);
    document.addEventListener("keydown", proyKeys);
  }

  // ==================== IP CAMERAS (v2.6, John 30 Nov 2026) ====================
  const camState = { list: [], showing: null, timer: null };

  function camModHeaders() {
    const h = {};
    if (state.room && (state.modToken || state.hostToken)) { h["X-Room-Code"] = state.room.code; h["X-Mod-Token"] = state.modToken || state.hostToken; }
    return h;
  }

  function camEs() { return state.brand === "bh" || navigator.language.startsWith("es"); }

  async function openCamerasModal() {
    const es = camEs();
    $("camModalTitle").textContent = es ? "Cámaras" : "Cameras";
    $("btnCamClose2").textContent = es ? "Cerrar" : "Close";
    $("btnCamStopShow").textContent = es ? "Dejar de mostrar" : "Stop showing";
    $("camModalNote").textContent = es
      ? "Solo tú y los coanfitriones ven estas cámaras, hasta que eliges «Mostrar a todos»."
      : "Only you and the co-hosts see these cameras until you choose 'Show to everyone'.";
    $("camGrid").innerHTML = `<div class="muted">${es ? "Cargando…" : "Loading…"}</div>`;
    openModal("modalCameras");
    try {
      const r = await fetch("/api/cameras", { headers: camModHeaders() });
      const d = await r.json();
      camState.list = d.cameras || [];
    } catch (_) { camState.list = []; }
    if (!camState.list.length) {
      $("camGrid").innerHTML = `<div class="muted">${es ? "No hay cámaras. El anfitrión las agrega en «En Vivo y Subidas» → Cámaras IP." : "No cameras yet. The host adds them under 'Live & Uploads' → IP Cameras."}</div>`;
      return;
    }
    $("camGrid").innerHTML = camState.list.map((c) => `
      <div class="cam-tile" data-cam="${escapeHtml(c.id)}">
        <img alt="" data-cam-img="${escapeHtml(c.id)}" />
        <div class="cam-bar"><b>${escapeHtml(c.name)}</b>
          <button class="btn btn-primary btn-xs" type="button" data-cam-show="${escapeHtml(c.id)}">${es ? "Mostrar a todos" : "Show to everyone"}</button></div>
      </div>`).join("");
    for (const c of camState.list) {
      try {
        const t = await (await fetch(`/api/cameras/${encodeURIComponent(c.id)}/ticket`, { method: "POST", headers: camModHeaders() })).json();
        const img = document.querySelector(`[data-cam-img="${CSS.escape(c.id)}"]`);
        if (img) img.onerror = () => { img.removeAttribute("src"); img.alt = camEs() ? "No disponible" : "Unavailable"; img.closest(".cam-tile")?.classList.add("cam-off"); };
        if (img && t.stream) img.src = t.stream;
      } catch (_) {}
    }
    $("btnCamStopShow").classList.toggle("hidden", !camState.showing);
  }

  function closeCamerasModal() {
    // stop every preview stream (what everyone sees has its own image element)
    document.querySelectorAll("#camGrid img").forEach((img) => { img.onerror = null; img.removeAttribute("src"); });
    closeModal("modalCameras");
  }

  async function showCameraToEveryone(camId) {
    const tile = document.querySelector(`[data-cam-img="${CSS.escape(camId)}"]`);
    if (!tile || !tile.src || !tile.naturalWidth) {
      toast(camEs() ? "Esa cámara aún no muestra imagen." : "That camera is not showing a picture yet.");
      return;
    }
    if (camState.showing) await camStopShowing(true);
    const img = new Image();  // its own stream: rebuilding the tiles never detaches what everyone sees
    img.src = tile.src;
    img.onerror = () => { if (camState.showing && camState.showing.img === img) { camStopShowing(true); toast(camEs() ? "Se perdió la cámara." : "Camera lost."); } };
    if (state.sharing) await toggleScreenShare(true);
    const cv = document.createElement("canvas");
    cv.width = 1280; cv.height = 720;
    const g = cv.getContext("2d");
    const draw = () => {
      if (!img.naturalWidth) return;
      const s = Math.min(cv.width / img.naturalWidth, cv.height / img.naturalHeight);
      const w = img.naturalWidth * s, h = img.naturalHeight * s;
      g.fillStyle = "#000"; g.fillRect(0, 0, cv.width, cv.height);
      try { g.drawImage(img, (cv.width - w) / 2, (cv.height - h) / 2, w, h); } catch (_) {}
    };
    draw();
    const stream = cv.captureStream(8);
    camState.showing = { id: camId, img, stream };
    clearInterval(camState.timer);
    camState.timer = setInterval(() => {
      if (!state.sharing || state.screenStream !== stream) { camStopShowing(false); return; }
      draw();
    }, 125);
    await beginShare(stream, true);
    $("btnCamStopShow").classList.remove("hidden");
    closeCamerasModal();
  }

  async function camStopShowing(stopShare = true) {
    clearInterval(camState.timer);
    camState.timer = null;
    const sh = camState.showing;
    camState.showing = null;
    if (stopShare && sh && state.sharing && state.screenStream === sh.stream) await toggleScreenShare(true);
    if (sh) sh.img.src = "";  // always end its MJPEG connection (review: leaked stream kept ffmpeg running)
    $("btnCamStopShow").classList.add("hidden");
  }

  async function loadCameraSettings() {
    const es = camEs();
    const camOn = state.camBrands || [];
    const siteOn = camOn.includes(state.siteBrand) && camOn.includes(state.brand);  // ?brand=bh on any host: hidden
    $("cardCameras").classList.toggle("hidden", !siteOn);  // John 30 Nov: AlertnessAI.com version only, never BH
    if (!siteOn) return;
    [...$("camAddBrand").options].forEach((o) => { o.hidden = o.disabled = !camOn.includes(o.value); });
    $("camSetTitle").textContent = es ? "Cámaras IP" : "IP Cameras";
    $("camSetSub").textContent = es
      ? "Cámaras fijas (Tapo, Hikvision, Dahua…) por su dirección RTSP. El anfitrión y los coanfitriones las ven durante la reunión y pueden mostrar una a todos. La dirección y su contraseña quedan en el servidor."
      : "Fixed cameras (Tapo, Hikvision, Dahua ...) by their RTSP address. Host and co-hosts can watch them during a meeting and show one to everyone. The address and its password stay on the server.";
    $("camAddName").placeholder = es ? "Nombre (ej. Púlpito)" : "Name (e.g. Pulpit)";
    $("btnCamAdd").textContent = es ? "Agregar" : "Add";
    $("camAddBrand").value = camOn.includes(state.brand) ? state.brand : state.siteBrand;
    try {
      const all = [];
      for (const b of camOn) {
        const d = await (await fetch(`/api/cameras?brand=${b}`)).json();
        (d.cameras || []).forEach((c) => all.push(c));
      }
      const names = { alertness: "Alertness AI", ab: "Alertness Books", bh: "Bautistas Históricos" };
      $("camSetList").innerHTML = all.length ? all.map((c) => `
        <div class="room-item"><div class="sched-meta"><div class="sched-title">${escapeHtml(c.name)}</div>
          <div class="muted">${escapeHtml(names[c.brand] || c.brand)} · <code>${escapeHtml(c.where || "")}</code></div></div>
          <button class="btn btn-ghost btn-xs" type="button" data-cam-del="${escapeHtml(c.id)}">${es ? "Quitar" : "Remove"}</button></div>`).join("")
        : `<div class="muted">${es ? "Sin cámaras todavía." : "No cameras yet."}</div>`;
    } catch (_) {}
  }

  async function addCamera() {
    const es = camEs();
    const body = { name: $("camAddName").value.trim(), url: $("camAddUrl").value.trim(), brand: $("camAddBrand").value };
    const r = await fetch("/api/cameras", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(body) });
    const d = await r.json().catch(() => ({}));
    if (r.ok) {
      $("camAddName").value = ""; $("camAddUrl").value = "";
      $("camAddMsg").textContent = es ? "✓ Cámara agregada" : "✓ Camera added";
      loadCameraSettings();
    } else {
      const msg = { bad_scheme: es ? "La dirección debe empezar con rtsp://, rtsps://, http:// o https://" : "The address must start with rtsp://, rtsps://, http:// or https://",
        name_required: es ? "Falta el nombre" : "Name required", host_login_required: es ? "Inicia sesión como anfitrión" : "Host login required",
        too_many_cameras: es ? "Máximo 12 cámaras" : "At most 12 cameras",
        camera_brand_off: es ? "Las cámaras no están activas en este sitio" : "Cameras are not enabled for this site" }[d.error] || (es ? "Dirección no válida" : "Invalid address");
      $("camAddMsg").textContent = "⚠ " + msg;
    }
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
      if (window.HymnSynth && window.HymnSynth.getStream()) mix(window.HymnSynth.getStream());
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

  function startRecording(opts = {}) {
    if (state.recActive) return;
    state.recActive = true;
    state.recPaused = false;
    state.recChunks = [];
    state.recPublishIvoox = Boolean(opts.publishIvoox);
    // snapshot NOW: when the recorder stops (leaving, meeting ended) the room and the token may be gone (review a0b4268)
    state.recMeta = {
      code: state.room ? state.room.code : "",
      token: state.modToken || state.hostToken || "",
      title: (state.recTitle || "").trim() || (state.room ? state.room.title : BRANDS[state.brand].defaultRoomTitle),
    };
    const defaultLbl = state.brand === "bh" ? "Disco local" : "Local Disk";
    state.recDestLabels = (opts.destLabels && opts.destLabels.length) ? opts.destLabels.slice() : [defaultLbl];
    const stream = buildCompositeBroadcastStream();
    const mime = MediaRecorder.isTypeSupported("video/webm;codecs=vp8,opus") ? "video/webm;codecs=vp8,opus" : "video/webm";
    const mr = new MediaRecorder(stream, { mimeType: mime, videoBitsPerSecond: 1_800_000 });
    state.recorder = mr;
    mr.ondataavailable = (e) => { if (e.data && e.data.size > 0) state.recChunks.push(e.data); };
    mr.onstop = async () => {
      const blob = new Blob(state.recChunks, { type: "video/webm" });
      state.recChunks = [];
      if (blob.size > 1000) await uploadRecordingBlob(blob, state.recPublishIvoox, state.recMeta);
    };
    mr.start(1000);
    state.recStartTs = Date.now();
    clearInterval(state.recTimerId);
    state.recTimerId = setInterval(() => {
      if (!state.recPaused) $("recTimer").textContent = fmtDuration(Math.floor((Date.now() - state.recStartTs) / 1000));
    }, 1000);
    updateCallLabels();
    sendWs({ type: "rec_status", active: true, destinations: state.recDestLabels });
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
    sendWs({ type: "rec_status", active: false, destinations: state.recDestLabels });
    state.recDestLabels = [];
    updateCallLabels();
  }

  async function uploadRecordingBlob(blob, publishIvoox = false, meta = null) {
    toast(state.brand === "bh" ? "Guardando y convirtiendo a MP4 + MP3…" : "Saving & converting to MP4 + MP3…", 5000);
    const m = meta || { code: state.room ? state.room.code : "", token: state.modToken || state.hostToken || "",
                        title: state.room ? state.room.title : BRANDS[state.brand].defaultRoomTitle };
    const fd = new FormData();
    fd.append("title", m.title);
    fd.append("roomCode", m.code || "meeting");
    fd.append("brand", state.brand);
    if (publishIvoox) fd.append("publishIvoox", "1");
    fd.append("file", blob, "recording.webm");
    try {
      const hdrs = {};
      if (m.code && m.token) { hdrs["X-Room-Code"] = m.code; hdrs["X-Mod-Token"] = m.token; }
      const r = await fetch("/api/recordings", { method: "POST", body: fd, headers: hdrs });
      if (r.ok) toast(state.brand === "bh" ? "✅ Grabación guardada en pestaña Grabaciones (MP4 + MP3)." : "✅ Saved in Recordings tab (MP4 + MP3).", 4500);
      else throw new Error("upload " + r.status);  // never lose a service: save it on this device instead
    } catch (_) {
      toast(state.brand === "bh" ? "⚠ No se pudo subir: la grabación se descargó en este equipo." : "⚠ Upload failed: the recording was downloaded to this device.", 7000);
      const a = document.createElement("a");
      a.href = URL.createObjectURL(blob);
      a.download = `recording-${Date.now()}.webm`;
      a.click();
    }
  }

  // ==================== LIVE SUBTITLES + TRANSLATION (v2.4, John 30 Nov) ====================
  // Each person reads subtitles in their own language; each microphone that is ON sends short spoken phrases
  // (only while someone in the room has subtitles on). The server transcribes (Whisper) and translates (m2m100).
  const CAP_LANGS = [
    ["en", "English"], ["es", "Español"], ["it", "Italiano"], ["pt", "Português"], ["fr", "Français"],
    ["bn", "বাংলা (Bengali)"], ["hi", "हिन्दी (Hindi)"], ["ur", "اردو (Urdu)"], ["ml", "മലയാളം (Malayalam)"],
    ["ko", "한국어 (Korean)"], ["yo", "Yorùbá"], ["sw", "Kiswahili"], ["ln", "Lingála"], ["am", "አማርኛ (Amharic)"], ["af", "Afrikaans"], ["id", "Bahasa Indonesia"], ["vi", "Tiếng Việt (Vietnamese)"], ["ar", "العربية (Arabic)"], ["fa", "فارسی (Persian)"], ["zh", "中文 (普通话 Mandarin)"], ["ja", "日本語 (Japanese)"],
  ];
  const cap = { timer: null, ctx: null, an: null, buf: null, ms: null, track: null, srcId: "", rec: null, recStart: 0,
                lastVoice: 0, voicedMs: 0, floor: 0.01, inFlight: 0, pausedUntil: 0 };

  function capStore(k, v) { try { localStorage.setItem(k, v); } catch (_) {} }
  function capLoad(k) { try { return localStorage.getItem(k) || ""; } catch (_) { return ""; } }

  function capFillSelects() {
    const es = state.brand === "bh" || navigator.language.startsWith("es");
    const opts = CAP_LANGS.map(([c, n]) => `<option value="${c}">${n}</option>`).join("");
    $("selCapLobby").innerHTML = `<option value="">${es ? "Sin subtítulos" : "No subtitles"}</option>` + opts;
    $("selCapRead").innerHTML = `<option value="">${es ? "Sin subtítulos" : "Off"}</option>` + opts;
    $("selCapSpeak").innerHTML = `<option value="">${es ? "Detectar solo (ES / EN / IT…)" : "Detect automatically (ES / EN / IT…)"}</option>` + opts;
    $("selCapLobbySpeak").innerHTML = $("selCapSpeak").innerHTML;
    $("selCapLobbySpeak").value = state.capSpeak;
    $("lblCapLobbySpeak").textContent = es ? "Mi idioma nativo" : "My native language";
    $("capPopAsk").textContent = es
      ? "¿En qué idioma quieres leer los subtítulos? ¿Cuál es tu idioma nativo y qué otros idiomas hablas?"
      : "Which language do you want to read the subtitles in? What is your native language, and which other languages do you speak?";
    $("btnCapDone").textContent = es ? "Listo" : "Done";
    $("selCapLobby").value = state.capRead;
    $("selCapRead").value = state.capRead;
    $("selCapSpeak").value = state.capSpeak;
    $("lblCapLobby").textContent = es ? "Leer subtítulos en" : "Read subtitles in";
    $("capPopTitle").textContent = es ? "Subtítulos" : "Subtitles";
    $("lblCapRead").textContent = es ? "Leer subtítulos en" : "Read subtitles in";
    $("lblCapSpeak").textContent = es ? "Mi idioma nativo" : "My native language";
    capRenderAlso();
    $("lblCaptions").textContent = es ? "Subtítulos" : "Subtitles";
    $("lblInvite").textContent = es ? "Invitar" : "Invite";
    $("capPopNote").textContent = es
      ? "Traducción automática: puede tener errores. Con tu micrófono abierto, lo que dices se transcribe para los demás."
      : "Automatic translation: it can make mistakes. With your microphone on, what you say is transcribed for others.";
  }

  function capRenderAlso() {
    const es = state.brand === "bh" || navigator.language.startsWith("es");
    const names = Object.fromEntries(CAP_LANGS);
    state.capAlso = state.capAlso.filter((c) => names[c] && c !== state.capSpeak);
    for (const [boxId, listId, sumId] of [["capAlsoBox", "capAlsoList", "capAlsoSum"], ["capAlsoLobby", "capAlsoListLobby", "capAlsoSumLobby"]]) {
      const list = $(listId);
      if (!list) continue;
      list.innerHTML = CAP_LANGS.filter(([c]) => c !== state.capSpeak).map(([c, n]) =>
        `<label class="check-row"><input type="checkbox" value="${c}"${state.capAlso.includes(c) ? " checked" : ""}/> <span>${escapeHtml(n)}</span></label>`).join("");
      const label = es ? "Otros idiomas que hablo" : "Other languages I speak";
      $(sumId).textContent = state.capAlso.length ? `${label}: ${state.capAlso.map((c) => c.toUpperCase()).join(", ")}` : `${label} (${es ? "opcional" : "optional"})`;
    }
  }

  function capAlsoChanged(e) {
    if (!e.target || e.target.type !== "checkbox") return;
    const c = e.target.value;
    state.capAlso = e.target.checked ? [...new Set([...state.capAlso, c])].slice(0, 6) : state.capAlso.filter((x) => x !== c);
    capStore("capChosen", "1");
    capStore("capAlso", state.capAlso.join(","));
    capStore("capAsked", "1");
    capRenderAlso();
    if (state.room) sendWs({ type: "caption_prefs", also: state.capAlso, read: state.capRead, speak: state.capSpeak, remember: true });
  }

  function capAskOnce() {
    if (!state.room || !$("popCaptions").classList.contains("hidden")) return;
    capStore("capAsked", "1");
    capFillSelects();
    $("capPopAsk").classList.remove("hidden");
    togglePopover("popCaptions");
  }

  function capSetPrefs(read, speak) {
    capStore("capChosen", "1");  // the person chose (lobby or call): remember it for them
    if (speak !== undefined) { state.capAlso = state.capAlso.filter((c) => c !== speak); capStore("capAlso", state.capAlso.join(",")); }
    if (read !== undefined) { state.capRead = read; capStore("capRead", read); }
    if (speak !== undefined) { state.capSpeak = speak; capStore("capSpeak", speak); }
    if (state.room) sendWs({ type: "caption_prefs", read: state.capRead, speak: state.capSpeak, also: state.capAlso, remember: true });
    capFillSelects();
    capUpdateUI();
  }

  function capUpdateUI() {
    const avail = Boolean(state.captions && state.captions.available) || Boolean(state.capsAvailable);
    document.querySelectorAll(".cap-avail-only").forEach((el) => el.classList.toggle("hidden", !avail));
    $("btnCaptions").classList.toggle("cap-on", Boolean(state.capRead));
    if (!state.capRead) { state.capLines = []; capRender(); }
  }

  function capShow(msg) {
    if (!state.capRead) return;
    // John 30 Nov: always the reader's chosen language when there is one (never another language instead)
    const trd = msg.tr && msg.tr[state.capRead];
    const same = !trd && msg.lang && msg.lang === state.capRead;
    const txt = trd || msg.text;
    const tag = (!trd && !same && msg.lang) ? msg.lang.toUpperCase() : "";
    const ms = isModerator() && msg.ms ? (msg.ms / 1000).toFixed(1) + " s" : "";
    // John 2 Dec: long enough to read (grows with the length of the line), and every line kept for scrolling back
    const keep = Math.min(20000, Math.max(6000, 4500 + 55 * String(txt || "").length));
    const line = { name: msg.name || "", text: txt, tag, ms, at: Date.now(), until: Date.now() + keep };
    state.capLines.push(line);
    state.capLines = state.capLines.slice(-2);
    state.capHist = (state.capHist || []).concat([line]).slice(-400);
    capRender();
    capHistRender(true);
    setTimeout(capRender, keep + 300);
  }

  function capRender() {
    const bar = $("captionBar");
    if (!bar) return;
    const now = Date.now();
    state.capLines = state.capLines.filter((l) => now < (l.until || l.at + 9000));
    bar.innerHTML = state.capLines.map((l) =>
      `<div class="caption-line" dir="auto"><b>${escapeHtml(l.name)}:</b>${escapeHtml(l.text)}${l.tag ? `<small>(${escapeHtml(l.tag)})</small>` : ""}${l.ms ? `<small class="cap-ms">⏱ ${escapeHtml(l.ms)}</small>` : ""}</div>`).join("")
      + ((state.capHist || []).length ? `<button type="button" class="cap-hist-btn" id="btnCapHist">📜 ${escapeHtml(tr("cap_history") || "History")}</button>` : "");
    bar.classList.toggle("hidden", !state.capLines.length && !(state.capHist || []).length);
  }

  // Subtitle history (John 2 Dec): the whole meeting's subtitles, scrollable; follows new lines unless scrolled up.
  function capHistRender(fromNewLine) {
    const box = $("capHistList");
    if (!box || $("capHistPanel").classList.contains("hidden")) return;
    const atEnd = box.scrollHeight - box.scrollTop - box.clientHeight < 40;
    box.innerHTML = (state.capHist || []).map((l) => {
      const t = new Date(l.at);
      const hhmm = String(t.getHours()).padStart(2, "0") + ":" + String(t.getMinutes()).padStart(2, "0");
      return `<div class="cap-hist-line" dir="auto"><small>${hhmm}</small> <b>${escapeHtml(l.name)}:</b> ${escapeHtml(l.text)}${l.tag ? ` <small>(${escapeHtml(l.tag)})</small>` : ""}</div>`;
    }).join("") || `<p class="muted">${escapeHtml(tr("cap_history_empty") || "No subtitles yet.")}</p>`;
    if (!fromNewLine || atEnd) box.scrollTop = box.scrollHeight;
  }
  function capHistOpen() {
    $("capHistPanel").classList.remove("hidden");
    $("btnCapHistClose").setAttribute("aria-label", tr("close") || "Close");
    capHistRender(false);
  }

  function capMicTrack() {
    const t = state.localStream && state.localStream.getAudioTracks()[0];
    return t && t.readyState === "live" ? t : null;
  }

  function capWanted() {
    return Boolean(state.room && state.captions && state.captions.active && !state.muted && capMicTrack()
      && state.capTicket && Date.now() > cap.pausedUntil && typeof MediaRecorder !== "undefined");
  }

  function capStart() {
    const t = capMicTrack();
    if (!t) return;
    try {
      cap.track = t.clone();
      cap.srcId = t.id;
      cap.ms = new MediaStream([cap.track]);
      cap.ctx = new (window.AudioContext || window.webkitAudioContext)();
      const src = cap.ctx.createMediaStreamSource(cap.ms);
      cap.an = cap.ctx.createAnalyser();
      cap.an.fftSize = 1024;
      src.connect(cap.an);
      cap.buf = new Float32Array(cap.an.fftSize);
      cap.floor = 0.01;
      cap.timer = setInterval(capTick, 100);
    } catch (_) { capStop(); }
  }

  function capStop() {
    clearInterval(cap.timer);
    cap.timer = null;
    if (cap.rec && cap.rec.state !== "inactive") { cap.rec.onstop = null; try { cap.rec.stop(); } catch (_) {} }
    cap.rec = null;
    if (cap.track) { try { cap.track.stop(); } catch (_) {} }
    cap.track = null;
    if (cap.ctx) { try { cap.ctx.close(); } catch (_) {} }
    cap.ctx = null; cap.an = null; cap.ms = null; cap.srcId = "";
  }

  function capSync() {
    const want = capWanted();
    const t = capMicTrack();
    if (cap.timer && (!want || !t || t.id !== cap.srcId)) capStop();  // off, muted, or the microphone changed
    if (want && !cap.timer) capStart();
    if (!state.room) return;
    const on = Boolean(cap.timer);  // tell the hosts whether this microphone is being transcribed (John 1 Dec)
    if (on !== state.capCapSent) { state.capCapSent = on; sendWs({ type: "cap_capturing", on }); }
    if (isModerator() && !state.capStatAsked) { state.capStatAsked = true; sendWs({ type: "cap_status_get" }); }
    if (!isModerator()) state.capStatAsked = false;
  }

  // ---- Hosts' subtitle view (John 1 Dec): on each tile and in the Participants panel, hosts/co-hosts only ----
  const CC_LIVE_MS = 4000;
  function ccBadgeHtml(pid) {
    if (!isModerator()) return "";
    const es = state.brand === "bh";
    const st = state.capStat.get(pid);
    if (!st) return "";
    const now = Date.now();
    const live = state.capLive.get(pid);
    const fresh = live && now - live.at < CC_LIVE_MS;
    const spokeOk = fresh && live.status === "ok";
    const spokeBad = fresh && !["ok", "silence"].includes(live.status);
    const heard = now - (state.capHeard.get(pid) || 0) < CC_LIVE_MS;
    const up = (c) => escapeHtml(String(c || "").toUpperCase());
    const speak = st.speak ? [st.speak, ...(st.also || [])].map(up).join("/") : (es ? "auto" : "auto");
    const sp = `<span class="cc-part cc-speak${st.capturing ? "" : " cc-idle"}${spokeOk ? " cc-live" : ""}${spokeBad ? " cc-err" : ""}"`
      + ` title="${escapeHtml(st.capturing ? (es ? "Su micrófono se está transcribiendo" : "Their microphone is being transcribed")
        : (es ? "Su micrófono NO se transcribe (silenciado, sin micrófono o nadie lee subtítulos)" : "Their microphone is NOT transcribed (muted, no microphone, or nobody reads subtitles)"))}`
      + `${spokeBad ? " — " + escapeHtml(live.status) : ""}">🎙 ${es ? "habla" : "speaks"} ${speak}</span>`;
    const rd = st.read
      ? `<span class="cc-part cc-read${heard ? " cc-live" : ""}" title="${escapeHtml(es ? "Lee subtítulos en este idioma" : "Reads subtitles in this language")}">👂 ${es ? "lee" : "reads"} ${up(st.read)}</span>`
      : `<span class="cc-part cc-idle" title="${escapeHtml(es ? "Subtítulos apagados" : "Subtitles off")}">👂 ${es ? "sin subtítulos" : "subtitles off"}</span>`;
    const miss = fresh && live.missing && live.missing.length
      ? `<span class="cc-part cc-err" title="${escapeHtml(es ? "No se pudo traducir la última frase a" : "The last phrase could not be translated into")} ${live.missing.map(up).join(", ")}">⚠ ${live.missing.map(up).join(" ")}</span>` : "";
    return `<span class="cc-badge">CC ${sp}${rd}${miss}</span>`;
  }
  function ccClearIfNotHost() {  // a demoted co-host's page drops the hosts' view at once (review a9f61d1)
    if (isModerator() || !(state.capStat.size || state.capLive.size || state.capHeard.size)) return;
    state.capStat = new Map(); state.capLive = new Map(); state.capHeard = new Map();
    ccRefreshAll();
  }
  function ccRefreshAll() {  // at most one repaint per frame, however many messages arrive
    if (state.ccFrame) return;
    state.ccFrame = requestAnimationFrame(() => { state.ccFrame = 0; ccRepaint(); });
  }
  function ccRepaint() {
    document.querySelectorAll(".video-tile[data-peer]").forEach((tile) => {
      let el = tile.querySelector(".tile-cc");
      if (!el) { el = document.createElement("div"); el.className = "tile-cc"; tile.appendChild(el); }
      el.innerHTML = ccBadgeHtml(tile.dataset.peer);
    });
    document.querySelectorAll("#peopleList [data-cc-peer]").forEach((el) => { el.innerHTML = ccBadgeHtml(el.dataset.ccPeer); });
  }
  setInterval(capSync, 1000);

  function capLevel() {
    cap.an.getFloatTimeDomainData(cap.buf);
    let s = 0;
    for (let i = 0; i < cap.buf.length; i++) s += cap.buf[i] * cap.buf[i];
    return Math.sqrt(s / cap.buf.length);
  }

  function capTick() {
    if (!cap.an) return;
    if (cap.ctx && cap.ctx.state === "suspended") { try { cap.ctx.resume(); } catch (_) {} }
    const lvl = capLevel();
    const now = Date.now();
    const thr = Math.max(0.012, cap.floor * 3);
    if (lvl < thr) cap.floor = cap.floor * 0.97 + lvl * 0.03;  // follows the room's background noise
    const voiced = lvl > thr;
    if (voiced) {
      cap.lastVoice = now;
      if (!cap.rec) capBegin();
      cap.voicedMs += 100;
    }
    // John 30 Nov 'faster': a phrase ends after 0.6 s of silence (was 0.8 s) or at 8 s (was 12 s)
    if (cap.rec && (now - cap.lastVoice > 600 || now - cap.recStart > 8000)) capEnd();
  }

  function capMime() {
    for (const m of ["audio/webm;codecs=opus", "audio/ogg;codecs=opus", "audio/mp4", "audio/webm"]) {
      try { if (MediaRecorder.isTypeSupported(m)) return m; } catch (_) {}
    }
    return "";
  }

  function capBegin() {
    try {
      const mime = capMime();
      const rec = new MediaRecorder(cap.ms, mime ? { mimeType: mime, audioBitsPerSecond: 32000 } : undefined);
      const parts = [];
      rec.ondataavailable = (e) => { if (e.data && e.data.size) parts.push(e.data); };
      rec.onstop = () => {
        if ((rec._voiced || 0) >= 400 && parts.length) capSend(new Blob(parts, { type: rec.mimeType || mime || "audio/webm" }));
      };
      cap.rec = rec;
      cap.recStart = Date.now();
      cap.voicedMs = 0;
      rec.start();
    } catch (_) { cap.rec = null; }
  }

  function capEnd() {
    const rec = cap.rec;
    cap.rec = null;
    if (rec) rec._voiced = cap.voicedMs;  // counted now: the next phrase may start before this one's onstop runs
    cap.voicedMs = 0;
    if (rec && rec.state !== "inactive") { try { rec.stop(); } catch (_) {} }
  }

  async function capSend(blob) {
    if (!state.room || !state.capTicket || cap.inFlight >= 2 || blob.size > 600 * 1024) return;
    cap.inFlight += 1;
    try {
      const r = await fetch(`/api/rooms/${encodeURIComponent(state.room.code)}/caption`, {
        method: "POST", body: blob,
        headers: { "X-Peer-Id": state.myPeerId, "X-Cap-Ticket": state.capTicket, "Content-Type": blob.type || "application/octet-stream" },
      });
      if (r.status === 429) {
        const d = await r.json().catch(() => ({}));
        if (d.status === "daily_cap") cap.pausedUntil = Date.now() + 15 * 60 * 1000;
      }
    } catch (_) {
    } finally { cap.inFlight -= 1; }
  }

  // ==================== GO LIVE & RECORDING DESTINATIONS (BH / ALERTNESS + 3 CUSTOM SITES) ====================

  const FALLBACK_PRESETS = [
    { id: "local_disk", kind: "local", name_es: "Guardar en disco local (Grabación MP4 + MP3)", name_en: "Save to Local Disk (MP4 + MP3 Recording)", url: "", default_brands: ["bh"], key_set: true },
    { id: "bh_youtube", kind: "youtube", name_es: "Bautistas Históricos — YouTube", name_en: "Bautistas Históricos — YouTube", url: "https://www.youtube.com/@bautistashistoricos2692", default_brands: ["bh"] },
    { id: "bh_ivoox", kind: "ivoox", name_es: "Bautistas Históricos — iVoox (ministerio.php)", name_en: "Bautistas Históricos — iVoox (ministerio.php)", url: "https://www.ivoox.com/podcast-bautistas-historicos_sq_f1809080_1.html", default_brands: ["bh"], key_set: true },
    { id: "ab_facebook", kind: "facebook", name_es: "Alertness Books — Facebook", name_en: "Alertness Books — Facebook", url: "https://www.facebook.com/profile.php?id=61588611983402", default_brands: ["alertness"] },
    { id: "ean_facebook", kind: "facebook", name_es: "EscapeAmericaNow — Facebook", name_en: "EscapeAmericaNow — Facebook", url: "https://www.facebook.com/Escapeamerica2", default_brands: [] },
    { id: "pistolero_youtube", kind: "youtube", name_es: "El Mundo del Pistolero de Reñaca — YouTube", name_en: "El Mundo del Pistolero de Reñaca — YouTube", url: "https://www.youtube.com/@DrJohnCobin", default_brands: [] },
  ];

  async function loadLiveView() {
    // a co-host (or a host without the login) sees the saved channels and whether a key is saved, never a key
    if (!state.room || !(state.modToken || state.hostToken)) return null;  // (modToken first below)
    try {
      const r = await fetch(`/api/rooms/${encodeURIComponent(state.room.code)}/live_view`,
        { headers: { "X-Mod-Token": state.modToken || state.hostToken } });
      return r.ok ? await r.json() : null;
    } catch (_) { return null; }
  }

  async function onLiveButton() {
    if (state.liveActive) {
      const es = state.brand === "bh";
      if (confirm(es ? "¿Detener la transmisión en vivo?" : "Stop the live stream?")) stopLiveBroadcast();
      return;
    }
    openLiveDestinationsModal();
  }

  async function openLiveDestinationsModal() {
    const cfg = state.hostAuthed ? await loadIntegrations() : await loadLiveView();
    $("liveExtraDetails").classList.toggle("hidden", !state.hostAuthed);  // saving channels needs the host login
    const presets = (cfg && cfg.presets && cfg.presets.length) ? cfg.presets : FALLBACK_PRESETS;
    const customs = (cfg && cfg.custom_destinations) ? cfg.custom_destinations : [];
    const es = state.brand === "bh";
    const rows = [];

    for (const p of presets) {
      const checked = (p.default_brands || []).includes(state.brand);
      const icon = p.kind === "local" ? "💾" : p.kind === "youtube" ? "📺" : p.kind === "ivoox" ? "🎙️" : "📘";
      const lbl = es ? p.name_es : p.name_en;
      const needKey = (p.kind === "youtube" || p.kind === "facebook");
      const keyNote = needKey ? (p.key_set ? (es ? "🔑 Clave guardada" : "🔑 Saved key") : (es ? "Sin clave guardada" : "No saved key")) : "";
      rows.push(`<div class="live-dest-row">
        <div class="live-dest-top">
          <label class="check-row"><input type="checkbox" class="live-dest-chk" data-dest-id="${escapeHtml(p.id)}" data-dest-kind="${escapeHtml(p.kind)}" data-dest-label="${escapeHtml(lbl)}"${checked ? " checked" : ""} /> <strong>${icon} ${escapeHtml(lbl)}</strong></label>
          <span style="display:flex;gap:8px;align-items:center;">
            ${keyNote ? `<small class="muted">${keyNote}</small>` : ""}
            ${p.url ? `<a class="live-dest-link" href="${escapeHtml(p.url)}" target="_blank" rel="noopener">${es ? "Abrir canal ↗" : "Open channel ↗"}</a>` : ""}
          </span>
        </div>
        ${needKey ? `<input type="password" class="live-dest-key" data-dest-key="${escapeHtml(p.id)}" placeholder="${es ? "Clave de transmisión opcional (usa la guardada si está vacía)" : "Optional override stream key (uses saved key if blank)"}" autocomplete="off" />` : ""}
      </div>`);
    }

    for (const c of customs) {
      if (!c.name && !c.url && !c.stream_key_set) continue;
      const icon = c.platform === "youtube" ? "📺" : c.platform === "facebook" ? "📘" : c.platform === "ivoox" ? "🎙️" : "📡";
      const lbl = c.name || c.id;
      const needKey = (c.platform !== "ivoox");
      rows.push(`<div class="live-dest-row">
        <div class="live-dest-top">
          <label class="check-row"><input type="checkbox" class="live-dest-chk" data-dest-id="${escapeHtml(c.id)}" data-dest-kind="${escapeHtml(c.platform)}" data-dest-label="${escapeHtml(lbl)}" /> <strong>${icon} ${escapeHtml(lbl)}</strong></label>
          <span style="display:flex;gap:8px;align-items:center;">
            ${needKey ? `<small class="muted">${c.stream_key_set ? "🔑 " + escapeHtml(c.stream_key_masked) : "No key"}</small>` : ""}
            ${c.url ? `<a class="live-dest-link" href="${escapeHtml(c.url)}" target="_blank" rel="noopener">↗</a>` : ""}
          </span>
        </div>
        ${needKey ? `<input type="password" class="live-dest-key" data-dest-key="${escapeHtml(c.id)}" placeholder="Optional override stream key" autocomplete="off" />` : ""}
      </div>`);
    }

    $("liveDestList").innerHTML = rows.join("");
    renderCustomSlotInputs("liveExtraSlots", customs);
    $("liveModalStatus").textContent = "";
    updateCallLabels();
    openModal("modalLive");
  }

  function startLiveBroadcast() {
    if (!isModerator() || !state.room) return;
    const chks = [...document.querySelectorAll("#liveDestList .live-dest-chk:checked")];
    if (!chks.length) {
      $("liveModalStatus").textContent = state.brand === "bh" ? "Marca al menos un destino." : "Select at least one destination.";
      return;
    }
    const epT = $("inpEpTitle").value.trim(), epP = $("inpEpPassage").value.trim();
    state.recTitle = epT ? (epP ? `${epT} - ${epP}` : epT) : "";  // BH iVoox format: "Título - Pasaje"
    const wantLocal = chks.some((c) => c.dataset.destKind === "local");
    const wantIvoox = chks.some((c) => c.dataset.destKind === "ivoox");
    const rtmpChks = chks.filter((c) => c.dataset.destKind !== "local" && c.dataset.destKind !== "ivoox");
    const recLabels = chks.filter((c) => c.dataset.destKind === "local" || c.dataset.destKind === "ivoox").map((c) => c.dataset.destLabel);

    if (wantLocal || wantIvoox) {
      startRecording({ publishIvoox: wantIvoox, destLabels: recLabels });
    }
    if (!rtmpChks.length) {
      closeModal("modalLive");
      return;
    }

    const destinations = rtmpChks.map((c) => c.dataset.destId);
    const overrideKeys = {};
    for (const id of destinations) {
      const inp = document.querySelector(`#liveDestList .live-dest-key[data-dest-key="${id}"]`);
      if (inp && inp.value.trim()) overrideKeys[id] = inp.value.trim();
    }

    const proto = location.protocol === "https:" ? "wss:" : "ws:";
    const lws = new WebSocket(`${proto}//${location.host}/ws/stream`);
    state.liveWs = lws;
    $("liveModalStatus").textContent = state.brand === "bh" ? "Conectando transmisión RTMP…" : "Connecting to ffmpeg RTMP bridge…";

    lws.onopen = () => {
      lws.send(JSON.stringify({
        room: state.room.code,
        hostToken: state.modToken || state.hostToken,
        capTicket: state.capTicket,  // proves who starts the stream: it survives others leaving (John 30 Nov)
        destinations,
        overrideKeys,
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
        $("liveModalStatus").textContent = "⚠ " + (m.message || "Stream failed") + (wantLocal || wantIvoox ? (state.brand === "bh" ? " (La grabación local/iVoox sí sigue activa)." : " (Local/iVoox recording is running).") : "");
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

  // ==================== PRESENTER DECK (SLIDES / HYMNAL / TEXT OVERLAY / ORGAN-PIANO AUDIO) ====================

  function openPresentModal() {
    const sel = $("selHymnTune");
    if (sel && !sel.options.length && window.HymnSynth) {
      const es = state.brand === "bh";
      sel.innerHTML = Object.entries(window.HymnSynth.TUNES).map(([id, t]) =>
        `<option value="${escapeHtml(id)}">${escapeHtml(es ? t.name_es : t.name_en)} (${t.bpm} BPM)</option>`
      ).join("");
    }
    renderSlideDeck();
    openModal("modalPresent");
  }

  function renderSlideDeck() {
    const grid = $("slideDeckGrid");
    const audList = $("roomAudioList");
    if (!grid) return;
    const imgs = state.slides.filter((s) => s.kind === "image");
    const auds = state.slides.filter((s) => s.kind === "audio");
    grid.innerHTML = imgs.length ? imgs.map((s) => `
      <button type="button" class="slide-thumb-btn" data-show-slide="${escapeHtml(s.id)}">
        <img src="${escapeHtml(s.url)}" alt="${escapeHtml(s.title)}" />
        <span>${escapeHtml(s.title)}</span>
      </button>`).join("") : `<div class="muted">${state.brand === "bh" ? "Sube PDFs, páginas del himnario o láminas de griego/hebreo aquí." : "Upload PDFs, hymnal pages, or Greek/Hebrew slides here."}</div>`;
    if (audList) {
      audList.innerHTML = auds.length ? auds.map((a) => `
        <div class="rec-item">
          <div class="rec-meta"><strong>🎵 ${escapeHtml(a.title)}</strong></div>
          <div class="rec-actions">
            <button type="button" class="btn btn-primary btn-xs" data-play-room-audio="${escapeHtml(a.id)}">▶ Play</button>
          </div>
        </div>`).join("") : "";
    }
  }

  function renderActiveSlide() {
    const s = state.activeSlide;
    const imgEl = $("activeSlideImg");
    const txtEl = $("activeSlideText");
    if (!s) {
      imgEl.classList.add("hidden");
      txtEl.classList.add("hidden");
      return;
    }
    if (s.kind === "image") {
      imgEl.src = s.url;
      imgEl.classList.remove("hidden");
      txtEl.classList.add("hidden");
    } else {
      txtEl.dataset.style = s.style || "";
      $("activeSlideTitle").textContent = s.title || "";
      $("activeSlideBody").textContent = s.body || "";
      $("activeSlideFooter").textContent = s.footer || "";
      $("activeSlideFooter").classList.toggle("hidden", !s.footer);
      txtEl.classList.remove("hidden");
      imgEl.classList.add("hidden");
    }
    const imgs = state.slides.filter((x) => x.kind === "image");
    const idx = imgs.findIndex((x) => x.id === s.id);
    $("slideCounterLbl").textContent = idx >= 0 ? `${idx + 1} / ${imgs.length} — ${s.title}` : (s.title || "");
  }

  function stepSlide(delta) {
    const imgs = state.slides.filter((x) => x.kind === "image");
    if (!imgs.length) return;
    const cur = state.activeSlide ? imgs.findIndex((x) => x.id === state.activeSlide.id) : -1;
    const nxt = (cur + delta + imgs.length) % imgs.length;
    sendWs({ type: "present_slide", slide: imgs[nxt] });
  }

  function renderStageOverlay() {
    const ov = state.textOverlay;
    const box = $("stageTextOverlay");
    if (!ov || ov.mode === "off") {
      box.classList.add("hidden");
      return;
    }
    box.className = "stage-text-overlay " + (ov.mode === "fullscreen" ? "fullscreen" : "lower_third");
    $("stageOverlayTitle").textContent = ov.title || "";
    $("stageOverlayBody").textContent = ov.body || "";
    $("stageOverlayBody").classList.toggle("hidden", !ov.body);
  }

  function applyStageAudio(a) {
    const bar = $("stageAudioBar");
    const el = $("stageAudioEl");
    if (window.HymnSynth) window.HymnSynth.stop();
    if (el) { el.pause(); el.removeAttribute("src"); }
    if (!a || a.action !== "play") {
      bar.classList.add("hidden");
      return;
    }
    bar.classList.remove("hidden");
    if (a.mode === "file" && a.url) {
      $("stageAudioLabel").textContent = `🎵 ${a.title || "Audio"}`;
      el.src = a.url;
      el.play().catch(() => {});
    } else if (window.HymnSynth) {
      const icon = a.instrument === "piano" ? "🎼" : "🎹";
      $("stageAudioLabel").textContent = `${icon} ${a.title || a.tuneId || "Hymn"} (${a.instrument})`;
      window.HymnSynth.play({
        tuneId: a.tuneId, notes: a.notes, bpm: a.bpm, instrument: a.instrument,
        onEnd: () => { bar.classList.add("hidden"); },
      });
    }
  }

  async function photographPage() {
    const track = state.rawStream && state.rawStream.getVideoTracks()[0];
    if (!track || !track.enabled || track.readyState !== "live") {
      toast(state.brand === "bh" ? "Activa tu cámara para fotografiar la página." : "Turn your camera on to photograph the page.");
      return;
    }
    const v = document.createElement("video");
    v.muted = true; v.playsInline = true; v.srcObject = new MediaStream([track]);
    try { await v.play(); } catch (_) {}
    await new Promise((r) => setTimeout(r, 250));
    if (!v.videoWidth) {
      v.srcObject = null;
      toast(state.brand === "bh" ? "La cámara aún no muestra imagen; inténtalo otra vez." : "The camera shows no picture yet; try again.");
      return;
    }
    const c = document.createElement("canvas");
    c.width = v.videoWidth; c.height = v.videoHeight;
    c.getContext("2d").drawImage(v, 0, 0, c.width, c.height);
    v.srcObject = null;
    const blob = await new Promise((r) => c.toBlob(r, "image/jpeg", 0.92));
    if (!blob) return;
    const stamp = new Date().toTimeString().slice(0, 8).replace(/:/g, "");
    await uploadRoomSlides([new File([blob], `${state.brand === "bh" ? "himnario" : "page"}_${stamp}.jpg`, { type: "image/jpeg" })]);
  }

  async function uploadRoomSlides(files) {
    if (!state.room || !files || !files.length) return;
    $("slideUploadStatus").textContent = state.brand === "bh" ? "Subiendo…" : "Uploading…";
    const fd = new FormData();
    for (const f of files) fd.append("file", f, f.name);
    const hdrs = {};
    if (state.presenterToken) hdrs["X-Presenter-Token"] = state.presenterToken;
    try {
      const r = await fetch(`/api/rooms/${encodeURIComponent(state.room.code)}/slides`, { method: "POST", headers: hdrs, body: fd });
      const d = await r.json();
      if (!r.ok) {
        $("slideUploadStatus").textContent = "⚠ " + (d.message || d.error || "Upload failed");
        return;
      }
      state.slides = d.slides || [];
      renderSlideDeck();
      if (d.musicXml && window.HymnSynth) {
        const parsed = window.HymnSynth.parseMusicXml(d.musicXml);
        if (parsed) {
          $("inpSynthNotes").value = parsed;
          toast(state.brand === "bh" ? "🎹 Partitura MusicXML cargada en pestaña Órgano/Piano" : "🎹 MusicXML notes loaded in Organ/Piano tab", 4000);
        }
      }
      $("slideUploadStatus").textContent = `✓ +${(d.added || []).length}`;
    } catch (err) {
      $("slideUploadStatus").textContent = "⚠ " + err.message;
    }
  }

  // ==================== VOICE & VIDEO MESSAGE RECORDER IN CHAT (GROUP CHAT / WHATSAPP / TELEGRAM) ====================

  function discardChatClip() {
    if (state.clipRecorder && state.clipRecorder.state !== "inactive") { try { state.clipRecorder.stop(); } catch (_) {} }
    if (state.clipStream) { state.clipStream.getTracks().forEach((t) => t.stop()); state.clipStream = null; }
    clearInterval(state.clipTimerId);
    state.clipRecorder = null;
    state.clipBlob = null;
    state.clipKind = null;
    state.clipChunks = [];
    $("chatClipRecBadge").classList.add("hidden");
    $("chatMediaPreview").classList.add("hidden");
    $("chatMediaPlayer").innerHTML = "";
  }

  // A format this browser can really record. MP4/AAC first: it plays on iPhones, Android and computers and WhatsApp
  // accepts it (John 29 Nov: WhatsApp refused Pamela's WebM note as 'formato incompatible'). None = browser default.
  function pickClipMime(kind) {
    const list = kind === "video"
      ? ["video/mp4;codecs=avc1,mp4a.40.2", "video/mp4", "video/webm;codecs=vp8,opus", "video/webm"]
      : ["audio/mp4;codecs=mp4a.40.2", "audio/mp4", "audio/webm;codecs=opus", "audio/webm", "audio/ogg;codecs=opus"];
    try { return list.find((m) => window.MediaRecorder && MediaRecorder.isTypeSupported(m)) || ""; } catch (_) { return ""; }
  }

  // Record from copies of the tracks the call already uses (John 29 Nov: Pamela's voice notes recorded nothing; a
  // second microphone capture on a phone can come back silent or silence the call). A muted call mic still records:
  // the copy is switched on, and the call itself stays muted.
  async function clipSourceStream(kind) {
    const raw = state.rawStream;
    const a = raw && raw.getAudioTracks().find((t) => t.readyState === "live");
    const v = raw && raw.getVideoTracks().find((t) => t.readyState === "live");
    if (a && (kind !== "video" || v)) {
      const tracks = [a.clone()];
      if (kind === "video") tracks.push(v.clone());
      tracks.forEach((t) => { t.enabled = true; });
      return new MediaStream(tracks);
    }
    return navigator.mediaDevices.getUserMedia(
      kind === "video" ? { audio: true, video: { width: { ideal: 480 }, height: { ideal: 270 }, frameRate: { ideal: 15 } } } : { audio: true }
    );
  }

  async function toggleChatClipRec(kind) {
    if (state.clipRecorder && state.clipRecorder.state === "recording") {
      state.clipRecorder.stop();
      return;
    }
    discardChatClip();
    let stage = "mic";
    try {
      const stream = await clipSourceStream(kind);
      stage = "rec";
      state.clipStream = stream;
      state.clipKind = kind;
      state.clipChunks = [];
      const mimeType = pickClipMime(kind);
      const opts = kind === "video" ? { videoBitsPerSecond: 140_000, audioBitsPerSecond: 24_000 } : { audioBitsPerSecond: 24_000 };
      if (mimeType) opts.mimeType = mimeType;
      const mr = new MediaRecorder(stream, opts);
      state.clipRecorder = mr;
      mr.ondataavailable = (e) => { if (e.data && e.data.size > 0) state.clipChunks.push(e.data); };
      mr.onstop = () => {
        clearInterval(state.clipTimerId);
        $("chatClipRecBadge").classList.add("hidden");
        if (state.clipStream) { state.clipStream.getTracks().forEach((t) => t.stop()); state.clipStream = null; }
        const mime = (mr.mimeType || (state.clipChunks[0] && state.clipChunks[0].type) || (kind === "video" ? "video/webm" : "audio/webm")).split(";")[0];
        const blob = new Blob(state.clipChunks, { type: mime });
        if (!blob.size) {
          toast(state.brand === "bh" ? "La nota quedó vacía; inténtalo otra vez (mantén la página abierta mientras grabas)." : "The note came out empty; try again.", 5000);
          return;
        }
        state.clipBlob = blob;
        const url = URL.createObjectURL(blob);
        $("chatMediaPlayer").innerHTML = kind === "video"
          ? `<video controls playsinline src="${url}"></video>`
          : `<audio controls src="${url}"></audio>`;
        $("chatMediaPreview").classList.remove("hidden");
      };
      mr.start(250);
      state.clipStartTs = Date.now();
      const maxSec = kind === "video" ? 12 : 40;
      $("chatClipRecBadge").textContent = "● 00:00";
      $("chatClipRecBadge").classList.remove("hidden");
      state.clipTimerId = setInterval(() => {
        const elap = Math.floor((Date.now() - state.clipStartTs) / 1000);
        $("chatClipRecBadge").textContent = `● ${fmtDuration(elap)}`;
        if (elap >= maxSec && mr.state === "recording") mr.stop();
      }, 500);
    } catch (err) {
      if (state.clipStream) { state.clipStream.getTracks().forEach((t) => t.stop()); state.clipStream = null; }
      const denied = stage === "mic" && err && (err.name === "NotAllowedError" || err.name === "SecurityError");
      toast(state.brand === "bh"
        ? (denied ? "Permite acceso al micrófono/cámara para grabar la nota." : "Este navegador no pudo grabar la nota (" + ((err && err.name) || "error") + ").")
        : (denied ? "Allow mic/camera access to record the note." : "This browser could not record the note (" + ((err && err.name) || "error") + ")."), 5000);
    }
  }

  function clipExt() {
    const t = (state.clipBlob && state.clipBlob.type) || "";
    return t.includes("mp4") ? (state.clipKind === "video" ? "mp4" : "m4a") : t.includes("ogg") ? "ogg" : "webm";
  }

  function sendClipToChat() {
    if (!state.clipBlob || !state.clipKind) return;
    if (state.clipBlob.size > 640_000) {
      toast(state.brand === "bh" ? "Nota muy larga para el chat: graba una más corta, o usa Guardar o WhatsApp/Telegram." : "Note too long for the chat: record a shorter one, or use Save or WhatsApp/Telegram.", 6000);
      return;
    }
    const reader = new FileReader();
    reader.onload = () => {
      const caption = $("inpChat").value.trim();
      sendWs({
        type: "chat",
        text: caption || (state.clipKind === "video" ? "🎥 Video" : "🎙️ Audio"),
        to: $("selChatTarget").value || "",
        media: { kind: state.clipKind, dataUrl: reader.result },
      });
      $("inpChat").value = "";
      discardChatClip();
    };
    reader.readAsDataURL(state.clipBlob);
  }

  function saveClipLocal() {
    if (!state.clipBlob) return;
    const ext = clipExt();
    const a = document.createElement("a");
    a.href = URL.createObjectURL(state.clipBlob);
    a.download = `${state.clipKind || "clip"}-${Date.now()}.${ext}`;
    a.click();
  }

  async function shareClipExternal(channel) {
    if (!state.clipBlob) return;
    const room = state.room;
    const invite = room ? buildFullInviteText(room.title, room.code, "", state.brand) : "";
    const note = ($("inpChat").value.trim() ? $("inpChat").value.trim() + "\n\n" : "") + invite;
    const fname = `${state.clipKind || "voice"}-${Date.now()}.${clipExt()}`;
    try {
      const file = new File([state.clipBlob], fname, { type: state.clipBlob.type || "audio/webm" });
      if (navigator.canShare && navigator.canShare({ files: [file] })) {
        await navigator.share({ files: [file], title: room ? room.title : BRANDS[state.brand].title, text: note });
        return;
      }
    } catch (_) {}
    // Desktop fallback: download file so user can attach it + open WhatsApp/Telegram with the invite/question pre-filled
    saveClipLocal();
    if (channel === "wa") window.open(`https://wa.me/?text=${encodeURIComponent(note)}`, "_blank", "noopener");
    else if (channel === "tg") window.open(`https://t.me/share/url?url=${encodeURIComponent(window.location.href)}&text=${encodeURIComponent(note)}`, "_blank", "noopener");
    toast(state.brand === "bh" ? "Clip descargado — adjúntalo en WhatsApp/Telegram." : "Clip downloaded — attach it in WhatsApp/Telegram.", 4200);
  }

  // ==================== TEARDOWN, MODALS & POPOVERS ====================

  // ---- phone Back button during a meeting -----------------------------------------------------------------------
  function closeTopOverlay() {
    if ($("capHistPanel") && !$("capHistPanel").classList.contains("hidden")) { $("capHistPanel").classList.add("hidden"); return true; }
    const modals = [...document.querySelectorAll("#callView ~ .modal:not(.hidden), .modal:not(.hidden)")];
    if (modals.length) { modals[modals.length - 1].classList.add("hidden"); return true; }
    const pops = [...document.querySelectorAll(".popover:not(.hidden)")];
    if (pops.length) { pops.forEach((p) => p.classList.add("hidden")); return true; }
    if (state.panelOpen) { state.panelOpen = false; $("sidePanel").classList.add("hidden"); return true; }
    return false;
  }

  function armBackGuard() {
    if (state.backGuard) return;
    state.backGuard = true;
    // re-arm with the meeting URL (after Back the address bar shows the entry before the guard)
    try { history.pushState({ meetingGuard: true }, "", state.callUrl || location.href); } catch (_) {}
  }

  window.addEventListener("popstate", () => {
    if (!state.backGuard) return;
    state.backGuard = false;
    if ($("callView").classList.contains("hidden")) return;
    if (closeTopOverlay()) { armBackGuard(); return; }
    if (confirm(state.brand === "bh" ? "¿Salir de la reunión?" : "Leave the meeting?")) teardownCall(true);
    else armBackGuard();
  });

  function teardownCall(sendLeave = true, keepReconnect = false) {
    if (!keepReconnect) reconnectStop();  // left, removed, denied, ended: no more reconnecting (review 738d1ff)
    try { proy.idx = -1; proy.slides = []; $("proyCtl").classList.add("hidden"); if (camState.showing) camStopShowing(false); } catch (_) {}
    if (state.backGuard) { state.backGuard = false; try { history.back(); } catch (_) {} }
    state.waitingForHost = false;
    clearTimeout(waitRetryTimer);
    if (state.recActive) stopRecording();
    if (state.liveActive) stopLiveBroadcast();
    capStop();
    state.capLines = [];
    if (!keepReconnect) {  // a connection blip keeps the meeting's subtitle history (review M3)
      state.capHist = [];
      $("capHistPanel")?.classList.add("hidden");
    }
    state.modToken = null;
    state.capTicket = null;
    state.captions = { available: state.captions.available, active: false, langs: [] };
    capRender();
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
    state.iceConfig = null;
    state.isHost = false;
    state.isCoHost = false;
    state.canPresent = false;
    state.presenterToken = null;
    state.slides = [];
    state.activeSlide = null;
    state.textOverlay = null;
    state.audioState = null;
    discardChatClip();
    applyStageAudio(null);
    renderActiveSlide();
    renderStageOverlay();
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
    // Host Login / Logout + Show/Remember Password + Change Password
    $("btnHostAuth").addEventListener("click", () => state.hostAuthed ? hostLogout() : promptHostLogin());
    $("btnSubmitHostLogin").addEventListener("click", submitHostLogin);
    $("inpHostPassword").addEventListener("keydown", (e) => { if (e.key === "Enter") submitHostLogin(); });
    $("chkShowHostPw").addEventListener("change", (e) => {
      $("inpHostPassword").type = e.target.checked ? "text" : "password";
    });
    $("btnChangeHostPw").addEventListener("click", changeHostPassword);
    $("btnSaveExtraModal").addEventListener("click", async () => {
      await saveIntegrations(true);
      await openLiveDestinationsModal();
      toast(state.brand === "bh" ? "✓ Sitios extra guardados" : "✓ Extra sites saved");
    });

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
    $("inpName").addEventListener("input", () => { saveDisplayName($("inpName").value); updatePreviewUI(); });
    $("inpRoomCode").addEventListener("input", updateDownloadLinks);
    // Bob (30 Nov): typed the entry password, pressed Enter and nothing happened; he could not see what he typed.
    $("chkShowSitePw")?.addEventListener("change", (e) => { $("inpSitePw").type = e.target.checked ? "text" : "password"; });
    ["inpName", "inpSitePw", "inpRoomCode"].forEach((id) => $(id)?.addEventListener("keydown", (e) => {
      if (e.key === "Enter" && !e.isComposing) { e.preventDefault(); startNewOrJoin(false); }
    }));
    $("lnkGuestCamOpts")?.addEventListener("click", (e) => {
      e.preventDefault();
      document.querySelectorAll(".guest-advanced").forEach((el) => el.classList.toggle("shown-for-guest"));
    });
    $("captionBar")?.addEventListener("click", (e) => {
      if (e.target.closest("#btnCapHist") || e.target.closest(".caption-line")) capHistOpen();
    });
    $("btnCapHistClose")?.addEventListener("click", () => $("capHistPanel").classList.add("hidden"));
    $("selBhRoom")?.addEventListener("change", (e) => { $("inpRoomCode").value = e.target.value; updateDownloadLinks(); });
    $("lnkOtherRoom")?.addEventListener("click", (e) => {
      e.preventDefault();
      $("fldRoomCode").classList.add("shown-for-guest");
      $("inpRoomCode").focus();
    });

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
      if (t.dataset.joinCode) {
        $("inpRoomCode").value = t.dataset.joinCode;
        if ($("selBhRoom") && BH_ROOMS.includes(t.dataset.joinCode)) $("selBhRoom").value = t.dataset.joinCode;
        startNewOrJoin(false); return;
      }

      if (t.dataset.rsvpAns) { rsvpAnswer(t.dataset.rsvpSid, t.dataset.rsvpAns); return; }
      if (t.dataset.rsvpList) { rsvpShowList(t.dataset.rsvpList); return; }
      if (t.dataset.rsvpAsk) {
        const sid = $("modalRsvpAsk").dataset.sid;
        const nm = $("rsvpAskName").value.trim();
        if (!nm) { $("rsvpAskName").focus(); return; }
        if (await rsvpAnswer(sid, t.dataset.rsvpAsk, nm)) closeModal("modalRsvpAsk");
        return;
      }
      if (t.dataset.schStart) {
        const s = state.schedules.find((x) => x.id === t.dataset.schStart);
        if (s) startNewOrJoin(true, s);
        return;
      }
      if (t.dataset.schCopy) {
        const s = state.schedules.find((x) => x.id === t.dataset.schCopy);
        if (s) copyText(buildFullInviteText(s.title, s.code, s.passcode, s.brand, formatScheduleWhen(s), s.id), tr("copy_invite") + " ✓");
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
      if (t.dataset.ns) { closeAllPopovers(); nsSet(!state.nsOn); return; }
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
      if (t.dataset.schShare) {
        const [ch, sid] = t.dataset.schShare.split(":");
        const s = state.schedules.find((x) => x.id === sid);
        if (s) shareInviteChannel(ch, s.title, s.code, s.passcode, s.brand, formatScheduleWhen(s), s.id);
        return;
      }
      if (t.dataset.pRename) { openRenameModal(t.dataset.pRename); return; }
      if (t.dataset.pMute) {
        const p = state.peers.get(t.dataset.pMute);
        sendWs({ type: (p && p.muted) ? "host_unmute" : "host_mute", peerId: t.dataset.pMute });
        return;
      }
      if (t.dataset.pVid) {
        const p = state.peers.get(t.dataset.pVid);
        sendWs({ type: (p && p.videoOff) ? "host_start_video" : "host_stop_video", peerId: t.dataset.pVid });
        return;
      }
      if (t.dataset.pPres) {
        const isCur = t.dataset.curPres === "1";
        sendWs({ type: isCur ? "revoke_presenter" : "grant_presenter", peerId: t.dataset.pPres });
        return;
      }
      if (t.dataset.presTab) {
        document.querySelectorAll("[data-pres-tab]").forEach((b) => b.classList.toggle("active", b === t));
        document.querySelectorAll(".pres-pane").forEach((p) => p.classList.toggle("hidden", p.id !== `presPane-${t.dataset.presTab}`));
        return;
      }
      if (t.dataset.showSlide) {
        const sl = state.slides.find((x) => x.id === t.dataset.showSlide);
        if (sl) { sendWs({ type: "present_slide", slide: sl }); closeModal("modalPresent"); }
        return;
      }
      if (t.dataset.playRoomAudio) {
        const a = state.slides.find((x) => x.id === t.dataset.playRoomAudio);
        if (a) sendWs({ type: "stage_audio", action: "play", mode: "file", url: a.url, title: a.title });
        return;
      }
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
    $("btnAcceptUnmute").addEventListener("click", async () => {
      closeModal("modalAskUnmute");
      if (state.askKind === "cam") {
        if (!state.rawStream || !state.rawStream.getVideoTracks().length) await initPreviewMedia();
        if (state.videoOff) await toggleCamera(false);
      } else if (state.muted) {
        toggleMic(false);
      }
      state.askKind = null;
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
    $("btnPresent").addEventListener("click", openPresentModal);
    $("btnRecord").addEventListener("click", () => state.recActive ? stopRecording() : startRecording());
    $("btnPauseRec").addEventListener("click", pauseResumeRecording);
    $("btnLive").addEventListener("click", onLiveButton);
    $("btnStartLiveStream").addEventListener("click", startLiveBroadcast);
    state.capRead = CAP_LANGS.some(([c]) => c === capLoad("capRead")) ? capLoad("capRead") : "";
    state.capSpeak = CAP_LANGS.some(([c]) => c === capLoad("capSpeak")) ? capLoad("capSpeak") : "";
    state.capAlso = capLoad("capAlso").split(",").filter((c) => CAP_LANGS.some(([x]) => x === c)).slice(0, 6);
    ["capAlsoList", "capAlsoListLobby"].forEach((id) => $(id)?.addEventListener("change", capAlsoChanged));
    capFillSelects();
    $("selCapLobby").addEventListener("change", (e) => { capStore("capAsked", "1"); capSetPrefs(e.target.value, undefined); });
    $("selCapLobbySpeak").addEventListener("change", (e) => { capStore("capAsked", "1"); capSetPrefs(undefined, e.target.value); });
    $("btnCapDone").addEventListener("click", () => { $("popCaptions").classList.add("hidden"); $("capPopAsk").classList.add("hidden"); });
    // John 30 Nov: the Subtitles menu closes as soon as a choice is made (one tap on Subtitles reopens it)
    const capCloseSoon = () => setTimeout(() => { $("popCaptions").classList.add("hidden"); $("capPopAsk").classList.add("hidden"); }, 250);
    $("selCapRead").addEventListener("change", (e) => { capStore("capAsked", "1"); capSetPrefs(e.target.value, undefined); capCloseSoon(); });
    $("selCapSpeak").addEventListener("change", (e) => { capStore("capAsked", "1"); capSetPrefs(undefined, e.target.value); capCloseSoon(); });
    proyWire();
    $("btnCameras").addEventListener("click", openCamerasModal);
    $("btnCamClose").addEventListener("click", closeCamerasModal);
    $("btnCamClose2").addEventListener("click", closeCamerasModal);
    $("btnCamStopShow").addEventListener("click", () => camStopShowing(true));
    $("camGrid").addEventListener("click", (e) => { const b = e.target.closest("[data-cam-show]"); if (b) showCameraToEveryone(b.dataset.camShow); });
    $("btnCamAdd").addEventListener("click", addCamera);
    $("camSetList").addEventListener("click", async (e) => {
      const b = e.target.closest("[data-cam-del]");
      if (!b || !confirm(camEs() ? "¿Quitar esta cámara?" : "Remove this camera?")) return;
      await fetch(`/api/cameras/${encodeURIComponent(b.dataset.camDel)}`, { method: "DELETE" });
      loadCameraSettings();
    });
    $("btnCaptions").addEventListener("click", () => { capFillSelects(); $("capPopAsk").classList.add("hidden"); togglePopover("popCaptions"); });
    fetch("/api/health").then((r) => r.json()).then((h) => { state.capsAvailable = Boolean(h.captions); capUpdateUI(); }).catch(() => {});
    $("btnStopLiveStream").addEventListener("click", () => {
      if (state.liveActive) stopLiveBroadcast();
      if (state.recActive) stopRecording();
      closeModal("modalLive");
    });
    $("btnVbg").addEventListener("click", () => openModal("modalVbg"));
    $("btnHandBar").addEventListener("click", () => {
      state.handRaised = !state.handRaised;
      updateCallLabels();
      sendWs({ type: "state", handRaised: state.handRaised });
    });
    $("btnReact").addEventListener("click", () => togglePopover("popReactions"));
    $("btnToggleHand").addEventListener("click", () => {
      state.handRaised = !state.handRaised;
      updateCallLabels();
      sendWs({ type: "state", handRaised: state.handRaised });
      closeAllPopovers();
    });
    $("btnInvite").addEventListener("click", invOpen);
    $("btnPanelRsvp").addEventListener("click", () => sendWs({ type: "rsvp_list_get" }));
    $("btnPanelRsvp").textContent = state.brand === "bh" ? "📋 Asistencia" : "📋 Attendance";
    $("btnInvWa").addEventListener("click", () => invSend("wa"));
    $("btnInvTg").addEventListener("click", () => invSend("tg"));
    $("btnInvEmail").addEventListener("click", () => invSend("email"));
    $("btnInvCopy").addEventListener("click", () => invSend("copy"));
    $("btnInvShare").addEventListener("click", () => invSend("share"));
    // Share invite via Email / WhatsApp / Telegram inside live room
    $("btnShareEmail").addEventListener("click", () => { if (state.room) shareInviteChannel("email", state.room.title, state.room.code, "", state.brand); });
    $("btnShareWa").addEventListener("click", () => { if (state.room) shareInviteChannel("wa", state.room.title, state.room.code, "", state.brand); });
    $("btnShareTg").addEventListener("click", () => { if (state.room) shareInviteChannel("tg", state.room.title, state.room.code, "", state.brand); });

    // Voice & Video Message recorder in Chat
    $("btnChatVoice").addEventListener("click", () => toggleChatClipRec("audio"));
    $("btnChatVideo").addEventListener("click", () => toggleChatClipRec("video"));
    $("btnSendClipChat").addEventListener("click", sendClipToChat);
    $("btnSendClipWa").addEventListener("click", () => shareClipExternal("wa"));
    $("btnSendClipTg").addEventListener("click", () => shareClipExternal("tg"));
    $("btnSaveClip").addEventListener("click", saveClipLocal);
    $("btnDiscardClip").addEventListener("click", discardChatClip);

    // Presenter Deck, Text/Hymn Overlay & Organ-Piano Synth controls
    $("btnPresPhoto")?.addEventListener("click", photographPage);
    $("inpSlideFiles").addEventListener("change", (e) => {
      if (e.target.files && e.target.files.length) uploadRoomSlides(e.target.files);
      e.target.value = "";
    });
    $("btnSlidePrev").addEventListener("click", () => stepSlide(-1));
    $("btnSlideNext").addEventListener("click", () => stepSlide(1));
    $("btnSlideClose").addEventListener("click", () => sendWs({ type: "present_slide", slide: null }));
    $("btnStopSlideModal").addEventListener("click", () => { sendWs({ type: "present_slide", slide: null }); closeModal("modalPresent"); });
    $("btnShowOverlay").addEventListener("click", () => {
      const mode = $("selOverlayMode").value;
      const title = $("inpOverlayTitle").value.trim();
      const body = $("inpOverlayBody").value.trim();
      if (!title && !body) return;
      if (mode === "fullscreen_slide") {
        sendWs({ type: "present_slide", slide: { kind: "text", title, body, footer: state.room ? state.room.title : "" } });
      } else {
        sendWs({ type: "stage_overlay", mode, title, body });
      }
      closeModal("modalPresent");
    });
    $("btnHideOverlay").addEventListener("click", () => sendWs({ type: "stage_overlay", mode: "off" }));
    $("btnClearOverlayStage").addEventListener("click", () => sendWs({ type: "stage_overlay", mode: "off" }));
    $("btnPlaySynth").addEventListener("click", () => {
      const tuneId = $("selHymnTune").value;
      const notes = $("inpSynthNotes").value.trim();
      const bpm = Number($("inpSynthBpm").value || 92);
      const inst = $("selSynthInst").value || "organ";
      const lbl = $("selHymnTune").selectedOptions[0]?.textContent || "Hymn";
      sendWs({ type: "stage_audio", action: "play", mode: "synth", instrument: inst, tuneId, notes, bpm, title: lbl });
      closeModal("modalPresent");
    });
    $("btnStopSynth").addEventListener("click", () => sendWs({ type: "stage_audio", action: "stop" }));
    $("btnStopStageAudio").addEventListener("click", () => sendWs({ type: "stage_audio", action: "stop" }));
    $("btnRenameBar").addEventListener("click", () => openRenameModal(state.myPeerId));
    $("btnConfirmRename").addEventListener("click", confirmRename);
    $("inpRename").addEventListener("keydown", (e) => { if (e.key === "Enter") confirmRename(); });

    $("btnLeave").addEventListener("click", () => {
      if (!isModerator()) { teardownCall(true); return; }
      const others = [...state.peers.values()].filter((p) => p.peerId !== state.myPeerId);
      const es = state.brand === "bh";
      $("leaveHandover").classList.toggle("hidden", !(state.isHost && others.length));
      if (state.isHost && others.length) {
        others.sort((a, b) => Number(Boolean(b.isCoHost)) - Number(Boolean(a.isCoHost)));
        $("selHandTo").innerHTML = others.map((p) => `<option value="${escapeHtml(p.peerId)}">${escapeHtml(p.name)}${p.isCoHost ? " (☆)" : ""}</option>`).join("");
        $("lblHandTo").textContent = es ? "Pasar anfitrión a" : "Make host";
        $("btnLeaveHandover").textContent = es ? "Salir y pasar anfitrión" : "Leave and hand over host";
      }
      togglePopover("popLeave");
    });
    $("btnLeaveHandover").addEventListener("click", () => {
      const tid = $("selHandTo").value;
      if (tid && state.isHost) sendWs({ type: "make_host", peerId: tid });
      teardownCall(true);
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
    // The site (web address) decides the brand; ?brand= still works as an override for old links.
    try {
      const site = await (await fetch("/api/site")).json();
      state.siteBrand = BRANDS[site.siteBrand] ? site.siteBrand : "alertness";
      state.guestPwRequired = site.guestPasswordRequired || {};
      state.camBrands = Array.isArray(site.cameraBrands) ? site.cameraBrands : [];
    } catch (_) {
      state.siteBrand = "alertness";
      state.guestPwRequired = {};
      state.camBrands = [];
    }
    try { const pw = sessionStorage.getItem("meetings_site_pw"); if (pw) $("inpSitePw").value = pw; } catch (_) {}
    const qb = (params.get("brand") || "").toLowerCase();
    const initBrand = BRANDS[qb === "aai" ? "alertness" : qb] ? (qb === "aai" ? "alertness" : qb) : state.siteBrand;
    const initRoom = params.get("room") || "";
    state.rsvpPending = (params.get("rsvp") || "").slice(0, 60);  // an invitation's RSVP link (John 1 Dec)
    const savedName = (() => { try { return localStorage.getItem("meetings_name"); } catch (_) { return ""; } })();
    state.nsOn = nsLoadPref();
    if ($("chkNoise")) { $("chkNoise").checked = state.nsOn; $("chkNoise").addEventListener("change", (e) => nsSet(e.target.checked)); }
    nsRenderItem();
    try {  // the background this person chose last time on this device (John 30 Nov)
      const vb = localStorage.getItem("meetings_vbg") || "";
      const eng = window.VirtualBgEngine;
      if (eng && eng.PRESETS.some((p) => p.id === vb) && (vb !== "custom" || eng.hasCustom())) state.vbgMode = vb;
    } catch (_) {}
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
