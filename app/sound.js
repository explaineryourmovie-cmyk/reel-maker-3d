// sound.js (2026-12-08) — Rick's measured mix done in the phone browser (no Claude, no server).
// SOUND.mix({dur, voice, music, beats, amb, cuts}) -> AudioBuffer (48 kHz stereo-mono).
// Rick numbers (vendor/sfx/index.json "mix"): voice on top; music never stops, ~15 dB under the voice + 3 dB duck while talking;
// SFX ~4 dB under the voice, short, on actions; ambience bed ~24 dB under; camera whoosh only on real cuts; final loudness ~-14 LUFS (RMS approx) + limiter.
(function (root) {
  const S = { idx: null, cache: {} }, SR = 48000, db = (d) => Math.pow(10, d / 20);
  S.load = async () => { if (!S.idx) S.idx = await (await fetch('vendor/sfx/index.json')).json(); return S.idx; };
  S.ids = (cat) => S.idx ? S.idx.sounds.filter((s) => !cat || (Array.isArray(cat) ? cat.includes(s.cat) : s.cat === cat)).map((s) => s.id) : [];
  const ctx = () => S.ac || (S.ac = new (window.AudioContext || window.webkitAudioContext)());
  S.buf = async (id) => { if (S.cache[id]) return S.cache[id]; const s = S.idx.sounds.find((x) => x.id === id); if (!s) return null;
    const url = 'vendor/sfx/' + (s.path || s.file); try { const b = await ctx().decodeAudioData(await (await fetch(url)).arrayBuffer()); return (S.cache[id] = b); } catch (e) { try { const b = await ctx().decodeAudioData(await (await fetch('vendor/sfx/new/' + s.file)).arrayBuffer()); return (S.cache[id] = b); } catch (e2) { return null; } } };
  const rms = (b) => { if (!b) return 0; const d = b.getChannelData(0); let s = 0, n = 0; for (let i = 0; i < d.length; i += 7) { s += d[i] * d[i]; n++; } return Math.sqrt(s / Math.max(1, n)) || 1e-4; };
  // offline fallback when the plan names no sounds: a whoosh on cuts, a hit on impacts, a sting on reveals
  S.auto = (b) => b.type === 'impact' ? ['punch_hit'] : b.type === 'reveal' ? ['sting_reveal'] : b.mood === 'shock' ? ['pop_soft'] : b.type === 'threat' ? ['riser_suspense'] : [];
  S.mix = async ({ dur, voice, music, beats = [], amb, cuts = [], sfx = true }) => { await S.load(); const N = Math.ceil(dur * SR), oc = new OfflineAudioContext(2, N, SR);
    const bus = oc.createGain(), comp = oc.createDynamicsCompressor(); comp.threshold.value = -18; comp.ratio.value = 2.5; comp.attack.value = 0.01; comp.release.value = 0.2; bus.connect(comp); comp.connect(oc.destination);
    const ref = voice ? rms(voice) : 0.1;   // everything is set relative to the voice level
    const play = (b, t, gainDb, loop, base) => { if (!b) return; const s = oc.createBufferSource(); s.buffer = b; s.loop = !!loop; const g = oc.createGain(); g.gain.value = (ref / rms(b)) * db(gainDb) * (base || 1); s.connect(g); g.connect(bus); s.start(Math.max(0, t)); if (loop) s.stop(dur); return g; };
    if (voice) play(voice, 0, 0);
    if (music) { const g = play(music, 0, voice ? -15 : -4, true); /* gentle 3 dB duck under each beat's words */
      if (g && voice) { const base = g.gain.value; beats.forEach((b) => { g.gain.setValueAtTime(base, Math.max(0, b.t0)); g.gain.linearRampToValueAtTime(base * db(-3), Math.max(0, b.t0) + 0.15); g.gain.setValueAtTime(base * db(-3), Math.max(0.2, b.t1 - 0.15)); g.gain.linearRampToValueAtTime(base, b.t1); }); } }
    if (amb && amb !== 'none') play(await S.buf(amb), 0, -24, true);
    if (sfx) { for (const b of beats) { const ids = (b.sfx && b.sfx.length ? b.sfx : S.auto(b)).slice(0, 2); for (let k = 0; k < ids.length; k++) play(await S.buf(ids[k]), b.t0 + 0.12 + k * Math.min(0.6, (b.t1 - b.t0) * 0.45), -4); }
      for (const t of cuts) play(await S.buf('whoosh_fast'), t - 0.12, -10); }
    const out = await oc.startRendering();   // loudness: RMS to ~-16 dBFS, then a hard ceiling at -1 dBFS
    let s = 0, n = 0, pk = 0; for (let c = 0; c < 2; c++) { const d = out.getChannelData(c); for (let i = 0; i < d.length; i += 3) { s += d[i] * d[i]; n++; pk = Math.max(pk, Math.abs(d[i])); } }
    const k = Math.min(db(-16) / (Math.sqrt(s / Math.max(1, n)) || 1e-4), db(-1) / Math.max(pk, 1e-4) * 1.6), lim = db(-1);
    for (let c = 0; c < 2; c++) { const d = out.getChannelData(c); for (let i = 0; i < d.length; i++) { const v = d[i] * k; d[i] = Math.abs(v) > lim * 0.8 ? Math.sign(v) * (lim * 0.8 + (lim * 0.2) * Math.tanh((Math.abs(v) - lim * 0.8) / (lim * 0.2))) : v; } }
    return out; };
  root.SOUND = S;
})(window);
