/**
 * Web Audio Pipe-Organ & Grand-Piano Worship Synthesizer + Public-Domain Baptist Hymn Tunes + MusicXML/Note Parser.
 * Plays clean congregational accompaniment in any browser (zero external APIs) and exposes an audio MediaStream
 * so Recording & YouTube Live capture the organ/piano music seamlessly alongside microphones.
 */
window.HymnSynth = (() => {
  const NOTE_SEMI = { C: 0, D: 2, E: 4, F: 5, G: 7, A: 9, B: 11 };

  // Classic public-domain Reformed Baptist hymn melodies (note + duration in beats)
  const TUNES = {
    doxology: {
      name_es: "Doxología (Old 100th)", name_en: "Doxology (Old 100th)", bpm: 92,
      notes: "G4:2 G4:1 F#4:1 E4:1 D4:1 G4:2 A4:2 B4:2 B4:1 B4:1 B4:1 A4:1 G4:1 C5:1 B4:2 A4:2 G4:2 G4:1 A4:1 B4:1 A4:1 G4:1 E4:1 F#4:2 G4:2 D5:2 B4:1 G4:1 A4:1 C5:1 B4:1 A4:1 G4:3",
    },
    mighty_fortress: {
      name_es: "Castillo Fuerte (Ein' feste Burg)", name_en: "A Mighty Fortress Is Our God", bpm: 96,
      notes: "C5:2 C5:1 C5:1 G4:1 A4:1 B4:1 C5:1 B4:1 A4:1 G4:2 C5:1 B4:1 A4:1 G4:1 A4:1 F4:1 E4:1 D4:1 C4:3",
    },
    amazing_grace: {
      name_es: "Sublime Gracia (New Britain)", name_en: "Amazing Grace", bpm: 84,
      notes: "D4:1 G4:2 B4:0.5 G4:0.5 B4:2 A4:1 G4:2 E4:1 D4:2 D4:1 G4:2 B4:0.5 G4:0.5 B4:2 A4:1 D5:3 B4:1 D5:1.5 B4:0.5 D5:0.5 B4:0.5 G4:2 D4:1 E4:1.5 G4:0.5 G4:0.5 E4:0.5 D4:2 D4:1 G4:2 B4:0.5 G4:0.5 B4:2 A4:1 G4:3",
    },
    holy_holy: {
      name_es: "Santo, Santo, Santo (Nicaea)", name_en: "Holy, Holy, Holy", bpm: 96,
      notes: "D4:1 D4:1 F#4:1 F#4:1 A4:2 A4:2 B4:2 B4:2 A4:2 F#4:2 A4:1 A4:1 A4:1 A4:1 D5:2 C#5:2 B4:1 A4:1 E4:1 A4:1 A4:3",
    },
    rock_of_ages: {
      name_es: "Roca de la Eternidad (Toplady)", name_en: "Rock of Ages", bpm: 88,
      notes: "G4:1.5 A4:0.5 G4:1 E4:1 C5:1.5 A4:0.5 G4:2 A4:1.5 B4:0.5 C5:1 B4:1 A4:1.5 G4:0.5 G4:2 B4:1.5 C5:0.5 D5:1 B4:1 G4:1.5 A4:0.5 G4:2",
    },
    how_great: {
      name_es: "¡Cuán Grande Es Él! (O Store Gud)", name_en: "How Great Thou Art", bpm: 86,
      notes: "E4:0.5 E4:0.5 E4:0.5 C4:1.5 E4:0.5 E4:0.5 E4:0.5 F4:1.5 D4:0.5 F4:0.5 A4:0.5 G4:2 E4:0.5 E4:0.5 D4:0.5 C4:2 E4:0.5 G4:0.5 C5:0.5 B4:1.5 A4:0.5 G4:0.5 A4:0.5 G4:2",
    },
  };

  let actx = null;
  let destNode = null;
  let playing = false;
  let timers = [];
  let activeNodes = [];

  function ensureAudio() {
    if (!actx) {
      actx = new (window.AudioContext || window.webkitAudioContext)();
      destNode = actx.createMediaStreamDestination();
    }
    if (actx.state === "suspended") actx.resume().catch(() => {});
  }

  function noteToFreq(tok) {
    const m = /^([A-Ga-g])([#b]?)(-?\d)$/.exec((tok || "").trim());
    if (!m) return null;
    let semi = NOTE_SEMI[m[1].toUpperCase()];
    if (m[2] === "#") semi += 1;
    if (m[2] === "b") semi -= 1;
    const oct = parseInt(m[3], 10);
    const midi = (oct + 1) * 12 + semi;
    return 440 * Math.pow(2, (midi - 69) / 12);
  }

  function parseNotes(str) {
    const out = [];
    for (const raw of String(str || "").split(/[\s,|]+/)) {
      if (!raw) continue;
      const [n, d] = raw.split(":");
      const beats = Math.max(0.25, Math.min(8, parseFloat(d || "1") || 1));
      if (n.toUpperCase() === "R" || n === "-") {
        out.push({ freq: 0, beats });
      } else {
        const f = noteToFreq(n);
        if (f) out.push({ freq: f, beats });
      }
    }
    return out;
  }

  function parseMusicXml(xmlText) {
    try {
      const doc = new DOMParser().parseFromString(xmlText, "application/xml");
      const divs = Math.max(1, parseInt(doc.querySelector("divisions")?.textContent || "1", 10) || 1);
      const tokens = [];
      for (const n of doc.querySelectorAll("note")) {
        if (n.querySelector("chord")) continue;
        const dur = Math.max(1, parseInt(n.querySelector("duration")?.textContent || String(divs), 10) || divs);
        const beats = Math.round((dur / divs) * 4) / 4;
        if (n.querySelector("rest")) {
          tokens.push(`R:${beats}`);
          continue;
        }
        const step = n.querySelector("pitch > step")?.textContent?.trim();
        const oct = n.querySelector("pitch > octave")?.textContent?.trim();
        const alt = parseInt(n.querySelector("pitch > alter")?.textContent || "0", 10);
        if (step && oct) {
          const acc = alt > 0 ? "#" : alt < 0 ? "b" : "";
          tokens.push(`${step}${acc}${oct}:${beats}`);
        }
      }
      return tokens.slice(0, 400).join(" ");
    } catch (_) {
      return "";
    }
  }

  function playTone(freq, startAt, durSec, instrument) {
    if (!freq || !actx) return;
    const master = actx.createGain();
    master.connect(actx.destination);
    if (destNode) master.connect(destNode);

    if (instrument === "organ") {
      // Rich 3-rank church pipe organ (8' principal + 4' octave + 16' sub-bass)
      const harmonics = [[1, 0.22, "sawtooth"], [2, 0.11, "triangle"], [0.5, 0.10, "sine"]];
      const lp = actx.createBiquadFilter();
      lp.type = "lowpass";
      lp.frequency.value = 1850;
      lp.connect(master);
      master.gain.setValueAtTime(0.0001, startAt);
      master.gain.linearRampToValueAtTime(0.32, startAt + 0.04);
      master.gain.setValueAtTime(0.30, startAt + Math.max(0.05, durSec - 0.06));
      master.gain.exponentialRampToValueAtTime(0.0001, startAt + durSec + 0.05);
      for (const [mult, amp, type] of harmonics) {
        const osc = actx.createOscillator();
        const g = actx.createGain();
        osc.type = type;
        osc.frequency.setValueAtTime(freq * mult, startAt);
        g.gain.value = amp;
        osc.connect(g).connect(lp);
        osc.start(startAt);
        osc.stop(startAt + durSec + 0.08);
        activeNodes.push(osc);
      }
    } else {
      // Warm acoustic piano envelope (fundamental + soft overtone with natural decay)
      const harmonics = [[1, 0.34, "triangle"], [2, 0.12, "sine"], [3, 0.04, "sine"]];
      master.gain.setValueAtTime(0.0001, startAt);
      master.gain.linearRampToValueAtTime(0.42, startAt + 0.012);
      master.gain.exponentialRampToValueAtTime(0.08, startAt + Math.min(durSec, 0.6));
      master.gain.exponentialRampToValueAtTime(0.0001, startAt + durSec + 0.18);
      for (const [mult, amp, type] of harmonics) {
        const osc = actx.createOscillator();
        const g = actx.createGain();
        osc.type = type;
        osc.frequency.setValueAtTime(freq * mult, startAt);
        g.gain.value = amp;
        osc.connect(g).connect(master);
        osc.start(startAt);
        osc.stop(startAt + durSec + 0.22);
        activeNodes.push(osc);
      }
    }
  }

  function stop() {
    playing = false;
    timers.forEach((t) => clearTimeout(t));
    timers = [];
    for (const n of activeNodes) { try { n.stop(); } catch (_) {} }
    activeNodes = [];
  }

  function play({ tuneId = "", notes = "", bpm = 92, instrument = "organ", onEnd = null } = {}) {
    stop();
    const spec = tuneId && TUNES[tuneId] ? TUNES[tuneId] : null;
    const seq = parseNotes(notes || (spec ? spec.notes : ""));
    if (!seq.length) return false;
    ensureAudio();
    playing = true;
    const beatSec = 60 / Math.max(40, Math.min(180, Number(bpm || (spec ? spec.bpm : 92)) || 92));
    let cursor = actx.currentTime + 0.08;
    for (const item of seq) {
      const dur = item.beats * beatSec;
      if (item.freq > 0) playTone(item.freq, cursor, dur * 0.96, instrument);
      cursor += dur;
    }
    const totalMs = Math.max(500, (cursor - actx.currentTime) * 1000 + 250);
    timers.push(setTimeout(() => {
      playing = false;
      if (typeof onEnd === "function") onEnd();
    }, totalMs));
    return true;
  }

  return {
    TUNES,
    play,
    stop,
    parseMusicXml,
    isPlaying: () => playing,
    getStream: () => (destNode ? destNode.stream : null),
  };
})();
