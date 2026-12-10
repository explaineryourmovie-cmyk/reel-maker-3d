{ // studio.js (2026-12-08) — the self-sufficient phone app: story -> plan (free Gemini, or offline kit rules) -> set + cast + props + acting + camera (kits)
  // -> per-shot thumbs + fix box (typed change -> Gemini patch -> that shot re-renders) -> self-review vs the private ref pack -> MP4 with voiceover, music, SFX, Rick captions.
  // Everything runs on the phone. No Claude needed. Data stays in this browser (localStorage + IndexedDB).
  const $ = (id) => document.getElementById(id), msg = (t, bad) => { const m = $('msg'); m.textContent = t; m.dataset.bad = bad ? 1 : ''; }, pg = (f) => { $('pg').style.width = Math.round(f * 100) + '%'; };
  const LS = { get(k, d) { try { const v = localStorage.getItem(k); return v ? JSON.parse(v) : d; } catch (e) { return d; } }, set(k, v) { try { localStorage.setItem(k, JSON.stringify(v)); } catch (e) {} } };
  const esc = (s) => String(s ?? '').replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
  const SAMPLE = 'A cashier sold a lottery ticket to an old man. The old man scratched it at the counter. He won a million dollars. "I want my ticket back," the cashier said. The old man just smiled and walked out.';
  const SIZE_H = { WS: 0.05, MS: 0.105, MCU: 0.15, CU: 0.27 };
  let P = LS.get('st_plan', null), T = null, busy = false, VOICE = null, MUSIC = null, blob = null, lastUndo = null, MISS = [];
  const out = $('out'), gl = $('c'), g2 = out.getContext('2d'); out.width = window.RW; out.height = window.RH;
  $('story').value = LS.get('st_story', SAMPLE); $('q').value = window.REEL_Q || 'good'; $('key').value = GEM.key() ? '••••••••' + GEM.key().slice(-4) : '';
  const setBusy = (b) => { busy = b; document.querySelectorAll('button[data-busy]').forEach((x) => (x.disabled = b)); };

  // ---------------- plan -> kit inputs
  const ROLE = (r) => CASTGEN.ROLES.find((x) => x.role === r) || CASTGEN.ROLES.find((x) => x.role === 'man');
  function specFrom(P) { const s = P.set || {}, story = P.story.replace(/"[^"]*"|“[^”]*”/g, ' ');
    if (!P.set) return SETGEN.fromText(story); const w = String(s.where || '').toLowerCase().trim();
    const spec = SETGEN.fromText(`${s.describe || ''} in the ${w} ${s.time || ''}`); if (SETGEN.ROOMS.includes(w)) { spec.kind = 'interior'; spec.room = w; delete spec.place; } else if (SETGEN.PLACES.includes(w)) { spec.kind = 'exterior'; spec.place = w; delete spec.room; }
    if (GEM.V.times.includes(s.time)) spec.time = s.time; spec.signs = (s.signs || []).filter(Boolean).slice(0, 3).map((x) => String(x).slice(0, 28)); if (P.seed) spec.seed = 777 + P.seed; return spec; }
  function castFrom(P, people, fill = true) { const ppl = people || P.people; let cast; if (!ppl || !ppl.length) cast = CASTGEN.fromText(P.story, { seed: P.seed || undefined });
    else { const used = new Set(), seed = (P.seed || 0) + 4242; cast = ppl.slice(0, 2).map((p, i) => { if (p.role === 'lead') { used.add('orange'); return { role: 'lead', word: p.word, o: Object.assign({}, CASTGEN.LEAD), held: null }; }
        const D = ROLE(p.role), o = CASTGEN.dress(D, seed + i * 977, used, i === 0); used.add(CASTGEN.famOf(o.top)); return { role: D.role, word: p.word || D.role, o, held: D.held || null }; });
      if (fill && cast.length < 2) cast.push({ role: 'friend', word: 'friend', o: CASTGEN.dress(ROLE('man'), seed + 5, used), held: null }); }
    (ppl || []).forEach((p, i) => { if (!cast[i]) return; if (p.o) Object.assign(cast[i].o, p.o); for (const k in cast[i].o) if (cast[i].o[k] === 'none' || cast[i].o[k] === null) delete cast[i].o[k]; if (p.held !== undefined) cast[i].held = p.held === 'none' ? null : p.held; });
    return cast; }
  // FIX A helper: which non-lead person do these beats name? (the segment's second card = that character; the LEAD is always people[0])
  function peopleFor(beats, all) { if (!all || !all.length) return null; const esc = (x) => String(x).replace(/[.*+?^${}()|[\]\\]/g, '\\$&');
    const rxOf = (p) => { const w = String(p.word || '').trim(); if (!w) return null; const last = w.split(/\s+/).pop(); return new RegExp('\\b(' + esc(w) + 's?|' + esc(last.replace(/s$/, '')) + 's?)\\b', 'i'); };
    const FEM = /^(girl|woman|wife|lady|mother|mom|mum|sister|daughter|grandma|granny|queen|princess|waitress|nurse|she|her)$/i;
    const hit = (p, b) => { const r = rxOf(p); return (r && r.test(b.text)) || (FEM.test(String(p.word || '').split(/\s+/).pop()) && /\b(she|her|hers)\b/i.test(b.text)); };
    const leadP = all.find((p) => p.role === 'lead') || all[0]; const others = all.filter((p) => p !== leadP);
    const named = others.filter((p) => beats.some((b) => hit(p, b)));
    if (!named.length) return [leadP];
    const count = (p) => beats.filter((b) => hit(p, b)).length;
    named.sort((a, b) => count(b) - count(a)); return [leadP, named[0]]; }
  // FIX B helper: the one object a line names — the plan's hero field, else the LAST kit/poly word in the line (the named object, not an early adjective)
  function heroOf(b, known) { const h = String(b.hero || '').toLowerCase().trim(); if (h && h.split(' ').length <= 3) return h;
    const t = String(b.text || ''), cands = [];
    (known || []).forEach((w) => { w = String(w || '').toLowerCase().trim(); if (!w) return; const m = new RegExp('\\b' + w.replace(/[.*+?^${}()|[\]\\]/g, '\\$&'), 'i').exec(t); if (m) cands.push({ w, at: m.index }); });
    try { PROPGEN.fromText(t).forEach((p) => { if (p.word && !cands.some((c) => c.w === p.word)) { const m = new RegExp('\\b' + p.word, 'i').exec(t); if (m) cands.push({ w: p.word, at: m.index }); } }); } catch (e) {}
    cands.sort((a, c) => a.at - c.at); return cands.length ? cands[cands.length - 1].w : ''; }
  function timeBeats(beats) { let t = 0; const B = beats.map((b) => { const nw = String(b.text).split(/\s+/).filter(Boolean).length, d = Math.max(1.0, nw / 2.8 + 0.2), q = (String(b.text).match(/["“]([^"”]+)["”]/) || [])[1];
      const o = Object.assign({}, b, { t0: +t.toFixed(3), t1: +(t + d).toFixed(3), spoken: b.talk && q ? q : b.text, arms: b.arms === 'none' ? null : b.arms || null, speaker: b.speaker ? 1 : 0, talk: !!b.talk, heroW: heroOf(b, P.objects || []) }); t += d; return o; });
    if (VOICE && B.length && !(window.CAPS && CAPS.fit(B, VOICE))) { const k = VOICE.duration / B[B.length - 1].t1; B.forEach((b) => { b.t0 *= k; b.t1 *= k; }); } return B; }
  function applyShots(B) { B = B || P.beats; /* polish 2026-12-08: v8 Rick camera is the default for EVERY story. The AI plan's per-beat size guess no longer overrides it; only an explicit per-shot fix (beat.shot) does, and never a hard cut (Rick never cuts between people). Then the camera is re-planned + re-baked so fixes really reach the video. */
    T.shots.forEach((s, i) => { const o = Object.assign({}, (B[i] || {}).shot || {}); if ((B[i] || {}).wide) o.size = o.size || 'WS'; delete o.cut;   /* camTarget 'place': widest size through the normal per-shot override */
      for (const k of ['size', 'headH', 'x', 'y', 'bear', 'elev', 'dir', 'orb', 'two', 'cut', 'entryD', 'slowK']) if (o[k] !== undefined && o[k] !== null) s[k] = o[k]; if (o.size && !o.headH && SIZE_H[o.size]) s.headH = SIZE_H[o.size]; delete s.found; s.cut = false; }); T._prep = false; T._tab = null; T._fg = false; }
  function applyLook() { const L = P.look || {}; try { if (SETGEN.BC) { SETGEN.BC.brightness = (SETGEN.cur.bri ?? SETGEN.bri0 ?? 0) + (+L.bright || 0); if (L.contrast) SETGEN.BC.contrast = (SETGEN.BC._c0 ??= SETGEN.BC.contrast) + (+L.contrast); }
      const HS = window.LOOKFX && LOOKFX.hsat; if (HS && L.sat) HS.saturation = (HS._s0 ??= HS.saturation) + (+L.sat); } catch (e) {} }
  // poly 2026-12-12: hero/object words the prop kit has no model for (PROPGEN.fromText finds nothing). The cloud renderer
  // fetches free Poly Pizza models for these (render/fetch_props.js), adds them with PROPGEN.addPoly(word) and re-realizes.
  function missingWords() { const words = new Set();
    (P.beats || []).forEach((b) => { const w = String(b.hero || '').toLowerCase().trim().replace(/\s+/g, ' '); if (w && w.split(' ').length <= 3) words.add(w); });
    (P.objects || []).forEach((o) => { const w = String(o || '').toLowerCase().trim().replace(/\s+/g, ' '); if (w) words.add(w); });
    const miss = []; for (const w of words) { try { if (!PROPGEN.fromText(w).length) miss.push(w); } catch (e) {} } return miss; }
  // sets (2026-12-14): each run of CONSECUTIVE beats with the same beat.scene becomes its own set. Max 4 segments; if the plan makes more,
  // the shortest run merges into its shorter neighbour. A single scene (or an all-empty scene chain) keeps the current single-set path.
  function sceneSegments() { const segs = [];
    (P.beats || []).forEach((b, i) => { const sc = String(b.scene || '').trim(); if (!segs.length || segs[segs.length - 1].scene !== sc) segs.push({ scene: sc, beats: [] }); segs[segs.length - 1].beats.push(i); });
    while (segs.length > 4) { let k = 0; for (let j = 1; j < segs.length; j++) if (segs[j].beats.length < segs[k].beats.length) k = j;
      const nb = k === 0 ? 1 : k === segs.length - 1 ? segs.length - 2 : (segs[k - 1].beats.length <= segs[k + 1].beats.length ? k - 1 : k + 1), a = Math.min(k, nb), m = Math.max(k, nb);
      segs[a].beats = segs[a].beats.concat(segs[m].beats); segs.splice(m, 1); }
    return segs; }
  // cloud segmented render: build + show ONE segment as its own set. Same cast as the whole story (CASTGEN is seeded -> the lead looks
  // identical everywhere), props from this segment's hero words, beats re-timed from 0 on the global (voice-stretched) clock shifted by
  // `lead` (the crossfade half the clip spends fading in, so the mix stays in sync), camera kit as usual, first shot the widest size.
  // Captions keep drawing on the GLOBAL timeline (SEGOFF/CAPB below) so the voice/music mix never drifts. Skips QG: its autofix would
  // rebuild the whole-story timeline from P.beats and wipe the segment.
  async function realizeSegment(i, lead = 0) { if (!P || !P.beats.length) return null; const seg = sceneSegments()[i]; if (!seg) return null;
    const glob = timeBeats(P.beats), gi0 = seg.beats[0], t0 = glob[gi0].t0, segBeats = seg.beats.map((k) => P.beats[k]);
    const s = P.set || {}, w = String(segBeats[0].where || s.where || '').toLowerCase().trim(), time = segBeats[0].time || s.time || 'day';
    const spec = SETGEN.fromText(`${s.describe || ''} in the ${w} ${time}`); if (SETGEN.ROOMS.includes(w)) { spec.kind = 'interior'; spec.room = w; delete spec.place; } else if (SETGEN.PLACES.includes(w)) { spec.kind = 'exterior'; spec.place = w; delete spec.room; }
    if (GEM.V.times.includes(time)) spec.time = time; spec.signs = (s.signs || []).filter(Boolean).slice(0, 3).map((x) => String(x).slice(0, 28)); if (P.seed) spec.seed = 777 + P.seed;
    const beats = seg.beats.map((k) => { const b = Object.assign({}, glob[k]); b.t0 = +(glob[k].t0 - t0 + lead).toFixed(3); b.t1 = +(glob[k].t1 - t0 + lead).toFixed(3); return b; });
    // FIX C: the set follows what the lines name — a tomb/cave/shelter line is a dark enclosed stone space; a flying object (plane,
    // helicopter…) needs open outdoor sky, never a room. Different outdoor things never share one indoor set (scene strings split them).
    const segTxt = beats.map((b) => (b.text || '') + ' ' + (b.heroW || '')).join(' ');
    if (/\b(tombs?|caves?|shelters?|crypts?|burial)\b/i.test(segTxt)) { spec.kind = 'interior'; spec.room = 'tomb'; delete spec.place; }
    else if (ACT.FLYRX && ACT.FLYRX.test(segTxt)) { spec.kind = 'exterior'; if (!SETGEN.PLACES.includes(spec.place)) spec.place = /desert|sahara|dune/i.test(P.story) ? 'desert' : 'meadow'; delete spec.room; }
    const heroes = [...new Set(beats.map((b) => b.heroW).filter(Boolean))];
    let props = []; for (const h of heroes) { try { PROPGEN.fromText(h, 1).forEach((p) => { if (!props.some((q) => q.ref === p.ref)) props.push(p); }); } catch (e) {} }
    if (!props.length) props = PROPGEN.fromText(segBeats.map((b) => b.text).join(' ').replace(/"[^"]*"|“[^”]*”/g, ' '));   /* only THIS segment's lines: the meadow must not inherit the story's plane */
    msg(`Building set ${i + 1}: ${segBeats[0].where || seg.scene || 'the story set'}…`);
    // FIX A: this segment's second card is the character these lines name (the LEAD is always people[0], identical in every set)
    T = await ACT.load(P.story, { spec, cast: castFrom(P, peopleFor(segBeats, P.people), false), props, beats, hero: P.hero !== false, beatHero: true });
    if (P.solo) T._solo = true;
    applyShots(segBeats); applyLook();
    if (T.shots[0] && !((segBeats[0].shot || {}).size)) { T.shots[0].size = 'WS'; T.shots[0].headH = SIZE_H.WS; }   /* every segment opens on the widest size */
    SEGOFF = t0 - lead; CAPB = glob; T.gate = ACT.check(T);
    frame(0);
    return { i, scene: seg.scene, beats: seg.beats.length, dur: T.dur, t0, end: glob[seg.beats[seg.beats.length - 1]].t1 }; }
  // full rebuild (set/cast/props changed) or timeline only
  async function realize(full = true) { if (!P) return; SEGOFF = 0; CAPB = null; P.beats.forEach((b) => (b.text = String(b.text || '').trim())); P.beats = P.beats.filter((b) => b.text);
    const beats = timeBeats(P.beats); MISS = missingWords(); msg('Building the set, cast and acting…');
    if (full || !T) { const cast = castFrom(P), props = PROPGEN.fromText((P.objects && P.objects.length ? P.objects.join(', ') : P.story).replace(/"[^"]*"|“[^”]*”/g, ' '));
      for (const h of [...new Set(beats.map((b) => b.heroW).filter(Boolean))]) { try { PROPGEN.fromText(h, 1).forEach((p) => { if (!props.some((q) => q.ref === p.ref)) props.push(p); }); } catch (e) {} }
      T = await ACT.load(P.story, { spec: specFrom(P), cast, props, beats, hero: P.hero !== false, beatHero: true });
      if (P.solo) T._solo = true; }
    else { T = ACT.build(beats, T.cast, T.props); T.spec = ACT.cur && ACT.cur.spec; ACT.cur = T; T.walks = ACT.planWalks(T); if (P.solo) T._solo = true; }   /* polish: keep v8 walk-ins on timeline-only rebuilds */
    applyShots(); applyLook(); LS.set('st_plan', P); let c = ACT.check(T); T.gate = c;
    /* gate 2026-12-08: glitch scan + auto-fix before any shot is shown. Multi-scene or hero-object stories are rendered per segment by
       realizeSegment (which skips QG anyway), and QG's scan keeps flagging dark/moving hero objects as unfixable glitches — so the
       whole-story pass loops forever. Only simple single-scene, hero-less stories run it here. */
    if (window.QG && !QG.busy && sceneSegments().length <= 1 && !P.beats.some((b) => b.heroW)) { await QG.autofix(); c = T.gate = ACT.check(T); }
    await list(); frame(0);
    msg(`${T.beats.length} shots, ${T.dur.toFixed(1)} s. Acting/camera check: ${c.pass ? 'PASS' : 'needs a look: ' + Object.entries(c.rows).filter(([k, v]) => v === false).map(([k]) => k).join(', ')}.`); }
  function offlinePlan(story) { const props = PROPGEN.fromText(story), B = ACT.fromText(story, { cast: CASTGEN.fromText(story), props });
    const V = GEM.V, clean = (t) => String(t || '').replace(/"[^"]*"|“[^”]*”/g, ' ');
    const sp0 = SETGEN.fromText(clean(story)); let scene = '', where = '', time = V.times.includes(sp0.time) ? sp0.time : 'day';
    let lastExt = '';   /* the last open-air place the story named: flying/outdoor lines snap back to it instead of inheriting a room */
    const OUTRX = /\b(helicopters?|choppers?|planes?|airplanes?|aircraft|jets?|fl(y|ies|ying)|overhead|in the sky|sos|footprints?|dunes?|sandstorms?|sahara|desert|lost in|outside|open sky|horizon)\b/i;
    if (SETGEN.lastHit) { where = [sp0.place, sp0.room].find((w) => V.rooms.includes(w) || V.places.includes(w)) || ''; scene = where; if (V.places.includes(where)) lastExt = where; }   /* the story's own place seeds the chain */
    const beats = B.map((b) => { const sp = SETGEN.fromText(b.text); let named = false;
      if (SETGEN.lastHit) { const w = [sp.place, sp.room].find((x) => V.rooms.includes(x) || V.places.includes(x)); if (w) { where = w; scene = w; named = true; if (V.places.includes(w)) lastExt = w; } }   /* this line names a place, else keep the previous beat's */
      if (!named && OUTRX.test(b.text) && lastExt && !V.places.includes(where)) { where = lastExt; scene = lastExt; }   /* helicopter / plane / footprints: back outdoors, never inside the tomb */
      if (/\b(night|midnight|dusk|sunset|evening|dawn|morning|storm|rain|thunder|golden|afternoon|day)\b/i.test(b.text) && V.times.includes(sp.time)) time = sp.time;   /* only a line that names a time moves it (fromText defaults to 'day') */
      const hero = (props || []).map((p) => p.word).filter((w) => w && new RegExp('\\b' + w, 'i').test(b.text)).pop() || '';
      return { text: b.text, type: b.type, mood: b.mood, focus: b.focus, talk: b.talk, speaker: b.speaker, arms: b.arms, propSub: b.propSub, size: 'auto', sfx: [], scene, where, time, hero, action: '',
        camTarget: b.focus === 'prop' ? 'hero' : b.focus === 'friend' ? 'friend' : b.focus === 'two' ? 'two' : 'lead' }; });
    return { story, set: null, people: null, objects: null, ambience: null, seed: 0, look: {}, beats, src: 'offline' }; }
  function cleanPlan(j, story) { const V = GEM.V, one = (v, L, d) => (L.includes(v) ? v : d), CAMT = ['lead', 'friend', 'hero', 'two', 'place'];
    const s = j.set || {}, w0 = String(s.where || '').toLowerCase(), setWhere = V.rooms.includes(w0) || V.places.includes(w0) ? w0 : '';
    const whereOf = (w) => { w = String(w || '').toLowerCase().trim(); if (V.rooms.includes(w) || V.places.includes(w)) return w;   /* unknown where -> nearest vocab entry by word match, else the story set.where */
      const words = w.split(/[^a-z]+/).filter((x) => x.length > 2); let best = '', n = 0;
      for (const c of V.rooms.concat(V.places)) { const m = words.filter((x) => c.includes(x) || x.includes(c)).length; if (m > n) { n = m; best = c; } }
      return best || setWhere; };
    const beats = (j.beats || []).map((b) => { const o = { text: String(b.text || ''), type: one(b.type, V.types, 'cause'), mood: one(b.mood, V.moods, 'calm'), focus: one(b.focus, V.focus, 'lead'), talk: !!b.talk, speaker: b.speaker ? 1 : 0,
      arms: one(b.arms, V.arms, 'none'), size: one(b.size, V.sizes, 'auto'), sfx: (b.sfx || []).filter((x) => V.sfx.includes(x)).slice(0, 2),
      scene: String(b.scene || '').trim().slice(0, 40), where: whereOf(b.where), time: one(b.time, V.times, ''), hero: String(b.hero || '').trim().slice(0, 40), action: String(b.action || '').trim().slice(0, 60), camTarget: one(b.camTarget, CAMT, 'lead') };
      if (!o.time) o.time = one(s.time, V.times, 'day'); if (!o.scene) o.scene = o.where;   /* beats in the same place share the exact string */
      if (o.camTarget === 'hero') o.focus = 'prop'; else if (o.camTarget === 'place') o.wide = true;   /* hero -> insert on the story object; place -> camera kit uses the widest size */
      return o; }).filter((b) => b.text.trim());
    if (!beats.length) throw new Error('Gemini plan had no shots. Try again.');
    return { story, set: { where: setWhere, time: one(s.time, V.times, 'day'), describe: String(s.describe || '').slice(0, 120), signs: (s.signs || []).slice(0, 2) },
      people: (j.people || []).slice(0, 2).map((p) => ({ word: String(p.word || ''), role: p.role === 'lead' || V.roles.includes(p.role) ? p.role : 'man' })),
      objects: (j.objects || []).map(String).slice(0, 4), ambience: V.amb.includes(j.ambience) ? j.ambience : null, seed: 0, look: {}, beats, src: 'gemini' }; }

  // ---------------- frames + captions (Rick: one lowercase word, punctuation kept, white heavy rounded sans, thick black outline + small shadow, ~70 % height)
  let SEGOFF = 0, CAPB = null;   /* segmented render: captions still follow the GLOBAL timeline (mix + voice), even while T holds one segment */
  function wordAt(t) { const g = t + SEGOFF, B = CAPB || (T && T.beats); const cw = VOICE && window.CAPS ? CAPS.at(g) : null; if (cw != null) return cw; /* extras.js: word times from the real voice */ const b = B && B.find((x) => g >= x.t0 && g < x.t1); if (!b) return ''; const w = b.text.split(/\s+/).filter(Boolean); const i = Math.min(w.length - 1, Math.floor(((g - b.t0) / (b.t1 - b.t0)) * w.length)); return w[i].toLowerCase(); }
  function caption(g, W, H, w) { const s = W / 1080; let fs = 112 * s; g.font = `900 ${fs}px Mont, sans-serif`; while (g.measureText(w).width > W * 0.86 && fs > 40 * s) { fs -= 6 * s; g.font = `900 ${fs}px Mont, sans-serif`; }
    g.textAlign = 'center'; g.textBaseline = 'middle'; g.lineJoin = 'round'; const y = H * 0.7; g.fillStyle = 'rgba(0,0,0,0.5)'; g.fillText(w, W / 2, y + 7 * s); g.lineWidth = 22 * s; g.strokeStyle = '#000'; g.strokeText(w, W / 2, y); g.fillStyle = '#fff'; g.fillText(w, W / 2, y); }
  function frame(t, caps = true) { if (!T) return; ACT.frame(T, t); g2.drawImage(gl, 0, 0, out.width, out.height); if (caps && $('caps').checked) { const w = wordAt(t); if (w) caption(g2, out.width, out.height, w); } }
  function shotJpeg(i, w = 270, q = 0.82) { const b = T.beats[i]; frame(b.t0 + Math.min(0.9, (b.t1 - b.t0) * 0.55), false); const c = document.createElement('canvas'); c.width = w; c.height = Math.round(w * 16 / 9); c.getContext('2d').drawImage(gl, 0, 0, c.width, c.height); return c.toDataURL('image/jpeg', q); }

  // ---------------- shot list (thumb, words, 👍/👎, fix box)
  const votes = () => LS.get('st_votes', {});
  async function list() { const V = votes(); let h = '';
    for (let i = 0; i < T.beats.length; i++) { const b = T.beats[i], s = T.shots[i], key = P.beats[i].text, v = V[key] || 0; const img = shotJpeg(i, 180, 0.75);
      h += `<li class="beat" data-i="${i}"><img class="th" src="${img}" alt="Shot ${i + 1}" data-i="${i}"><div class="bd"><div class="t">${i + 1}. ${esc(b.text)}</div>
        <div class="m">${b.t0.toFixed(1)}-${b.t1.toFixed(1)} s · ${esc(s.size)}${s.two ? ' two-shot' : ''} · ${esc(b.mood)}${b.arms ? ' · ' + esc(b.arms) : ''}${s.cut ? ' · cut' : ''}<br>Copies Rick: ${esc(String(s.rickLine || 'NO REF MATCH').replace(/\[.*$/, '').slice(0, 70))}</div>
        <div class="v"><button data-v="1" class="${v > 0 ? 'on' : ''}" aria-label="Good shot">👍</button><button data-v="-1" class="${v < 0 ? 'on' : ''}" aria-label="Bad shot">👎</button><button data-play aria-label="Play this shot">▶</button></div>
        <div class="fix"><input placeholder="Type a change for this shot…" aria-label="Change for shot ${i + 1}"><button data-fix data-busy>Fix</button></div><div class="say"></div></div></li>`;
      if (i % 3 === 2) await new Promise((r) => setTimeout(r, 0)); }
    $('beats').innerHTML = h; $('shotsCard').hidden = false; }
  $('beats').addEventListener('click', async (e) => { const li = e.target.closest('li.beat'); if (!li) return; const i = +li.dataset.i;
    if (e.target.matches('button[data-v]')) { const V = votes(), k = P.beats[i].text, v = +e.target.dataset.v; V[k] = V[k] === v ? 0 : v; LS.set('st_votes', V);
      li.querySelectorAll('button[data-v]').forEach((x) => x.classList.toggle('on', +x.dataset.v === V[k]));
      if (V[k] > 0 && li.dataset.patch) { LEARN.accept(T.shots[i].size, JSON.parse(li.dataset.patch), 'thumbs up after fix'); li.querySelector('.say').textContent = 'Kept. This fix is remembered.'; }
      if (V[k] < 0) li.querySelector('input').focus(); return; }
    if (e.target.matches('button[data-play]') || e.target.matches('img.th')) { playRange(T.beats[i].t0, T.beats[i].t1); return; }
    if (e.target.matches('button[data-fix]')) { const note = li.querySelector('input').value.trim(); if (note) fixShot(i, note, li); } });
  $('beats').addEventListener('keydown', (e) => { if (e.key === 'Enter' && e.target.matches('.fix input')) e.target.nextElementSibling.click(); });

  // ---------------- fix box: words -> Gemini patch -> re-render (offline keyword rules if no key)
  const curCtx = (i) => { const b = P.beats[i], s = T.shots[i]; return { shot: { size: s.size, headH: +s.headH.toFixed(3), x: s.x, y: s.y, bear: s.bear, elev: s.elev, dir: s.dir, orb: +(+s.orb).toFixed(2), two: !!s.two, cut: !!s.cut },
    beat: { text: b.text, type: b.type, mood: b.mood, focus: b.focus, talk: b.talk, speaker: b.speaker, arms: b.arms, sfx: b.sfx }, all: { set: P.set || T.spec, people: T.cast.slice(0, 2).map((c) => ({ role: c.role, o: c.o, held: c.held })), objects: P.objects, look: P.look, hero: P.hero !== false } }; };
  function applyPatch(i, j) { const before = JSON.stringify(P); let full = false; const b = P.beats[i];
    if (j.shot && Object.keys(j.shot).length) b.shot = Object.assign({}, b.shot, j.shot);
    if (j.beat) { for (const k of ['text', 'type', 'mood', 'focus', 'talk', 'speaker', 'arms', 'sfx']) if (j.beat[k] !== undefined) b[k] = j.beat[k]; }
    const a = j.all || {}; if (j.look) a.look = j.look;
    if (a.set) { P.set = Object.assign({}, P.set || { where: '', time: T.spec.time, describe: '', signs: [] }, a.set); full = true; }
    if (a.people) { P.people = P.people || T.cast.slice(0, 2).map((c) => ({ word: c.word, role: c.role })); a.people.forEach((p, k) => { if (!p) return; P.people[k] = Object.assign({}, P.people[k], p, { o: Object.assign({}, (P.people[k] || {}).o, p.o) }); }); if (a.people.length === 1 && /alone|remove|only one|no second/i.test(j.say || '')) P.solo = true; full = true; }
    if (a.objects) { P.objects = a.objects; full = true; } if (a.hero !== undefined) { P.hero = !!a.hero; full = true; }
    if (a.look) { P.look = Object.assign({}, P.look); for (const k of ['bright', 'sat', 'contrast']) if (a.look[k] !== undefined) P.look[k] = Math.max(-0.3, Math.min(0.3, +a.look[k] || 0)); }
    return { before, full }; }
  function offlineNote(note) { const n = note.toLowerCase(), j = { shot: {}, beat: {}, all: {} };
    if (/closer|bigger|zoom in|face small|too far/.test(n)) j.shot.size = 'MCU'; if (/close ?up|face fill/.test(n)) j.shot.size = 'CU'; if (/wider|zoom out|too close|see the place/.test(n)) j.shot.size = 'MS';
    if (/left/.test(n)) j.shot.x = 0.38; if (/right/.test(n)) j.shot.x = 0.62; if (/from above|higher/.test(n)) j.shot.elev = 0.45; if (/lower|from below/.test(n)) j.shot.elev = -0.1;
    if (/both|two people|show (him|her|them) too/.test(n)) j.shot.two = true; if (/dark/.test(n)) j.all.look = { bright: 0.06 }; if (/bright|washed/.test(n)) j.all.look = { bright: -0.06 };
    for (const m of GEM.V.moods) if (n.includes(m)) j.beat.mood = m; for (const a of GEM.V.arms) if (a !== 'none' && n.includes(a.toLowerCase())) j.beat.arms = a;
    j.say = 'Offline fix (no Gemini key): ' + (Object.keys(j.shot).concat(Object.keys(j.beat), Object.keys(j.all)).join(', ') || 'nothing matched; add a Gemini key for free-text fixes'); return j; }
  async function fixShot(i, note, li) { if (busy) return; setBusy(true); const say = li.querySelector('.say'); say.textContent = 'Working on it…';
    try { const before = li.querySelector('img').src; let j; if (GEM.key()) j = await GEM.ask(GEM.fixPrompt(note, Object.assign({ i, n: T.beats.length }, { cur: curCtx(i) })), [shotJpeg(i, 360, 0.8)], { temp: 0.3 }); else j = offlineNote(note);
      const r = applyPatch(i, j); lastUndo = r.before; await realize(r.full); const li2 = $('beats').querySelector(`li[data-i="${i}"]`);
      if (li2) { li2.dataset.patch = JSON.stringify({ shot: j.shot, beat: j.beat }); li2.querySelector('.say').innerHTML = `${esc(j.say || 'Changed.')} <img class="ba" src="${before}" alt="Before"> → <img class="ba" src="${li2.querySelector('img').src}" alt="After"> <button data-undo>Undo</button>`; li2.scrollIntoView({ block: 'center' }); }
      if (j.remember) { const t = GEM.taste(); if (!t.includes(j.remember)) { t.push(j.remember); LS.set('taste_notes', t); renderTaste(); } }
      LEARN.rules.push({ type: 'note', note, patch: { shot: j.shot, beat: j.beat, all: j.all }, at: Date.now() }); LEARN.save(); }
    catch (e) { say.textContent = e.message; } setBusy(false); }
  $('beats').addEventListener('click', async (e) => { if (!e.target.matches('button[data-undo]') || !lastUndo) return; P = JSON.parse(lastUndo); lastUndo = null; await realize(true); msg('Undone.'); });

  // ---------------- self-review vs the PRIVATE ref pack (numbers always; ref pictures only if the person loaded their private pack file)
  const RP = window.REFPACK; let RPIMG = null;
  const rpType = (s) => (s.two ? 'two_' + (s.size === 'MCU' || s.size === 'CU' ? 'MCU' : 'MS') : s.size === 'WS' ? 'WS' : s.size);
  async function loadPublicTargets() { try { RP.T = await (await fetch('refpack/targets.json')).json(); } catch (e) {} try { RP.X = await (await fetch('refpack/targets_extra.json')).json(); } catch (e) { RP.X = null; } }
  // private pack = one file (refpack_private.bin): "RPK1" + u32 header length + JSON {frames:[...{o,n}]} + JPEG bytes. Kept in IndexedDB on this phone only.
  const IDB = () => new Promise((ok, no) => { const r = indexedDB.open('reelapp', 1); r.onupgradeneeded = () => r.result.createObjectStore('f'); r.onsuccess = () => ok(r.result); r.onerror = () => no(r.error); });
  const idbGet = async (k) => { const db = await IDB(); return new Promise((ok) => { const q = db.transaction('f').objectStore('f').get(k); q.onsuccess = () => ok(q.result); q.onerror = () => ok(null); }); };
  const idbPut = async (k, v) => { const db = await IDB(); return new Promise((ok, no) => { const tx = db.transaction('f', 'readwrite'); tx.objectStore('f').put(v, k); tx.oncomplete = ok; tx.onerror = () => no(tx.error); }); };
  function openPack(buf) { const dv = new DataView(buf); if (dv.getUint32(0) !== 0x52504b31) throw new Error('That is not the private ref pack file.'); const n = dv.getUint32(4), H = JSON.parse(new TextDecoder().decode(new Uint8Array(buf, 8, n)));
    RP.F = H.frames; RPIMG = (f) => URL.createObjectURL(new Blob([new Uint8Array(buf, 8 + n + f.o, f.n)], { type: 'image/jpeg' })); RP.base = ''; $('packNote').textContent = `Private ref pack loaded on this phone: ${H.frames.length} frames.`; }
  $('packFile').onchange = async (e) => { const f = e.target.files[0]; if (!f) return; try { const b = await f.arrayBuffer(); openPack(b); await idbPut('refpack', b); } catch (err) { $('packNote').textContent = err.message; } };
  const b64img = (url) => new Promise((ok) => { const im = new Image(); im.onload = () => { const c = document.createElement('canvas'); c.width = 180; c.height = 320; c.getContext('2d').drawImage(im, 0, 0, 180, 320); ok(c.toDataURL('image/jpeg', 0.8)); }; im.onerror = () => ok(null); im.src = url; });
  async function review() { if (busy || !T) return; if (!GEM.key()) return msg('Self-review needs your free Gemini key (Setup).', 1); setBusy(true); let changed = 0; const rows = [];
    try { const N = T.beats.length, pick = [...Array(N).keys()].filter((i) => (votes()[P.beats[i].text] || 0) <= 0).slice(0, +$('revN').value || 6);
      for (const [k, i] of pick.entries()) { msg(`Self-review: shot ${i + 1} (${k + 1} of ${pick.length}) vs Rick/Zack refs…`); pg(k / pick.length); const s = T.shots[i], type = rpType(s);
        ACT.frame(T, T.beats[i].t0 + Math.min(0.9, (T.beats[i].t1 - T.beats[i].t0) * 0.55)); const m = RP.T ? RP.measure(gl, [[s.headH, s.x, s.y]]) : null; const miss = m ? RP.check(type, m) : [];
        const imgs = [shotJpeg(i, 360, 0.8)]; if (RP.F && RPIMG) for (const f of RP.match(type, s.headH, 3)) { const u = RPIMG(f); const d = await b64img(u); URL.revokeObjectURL(u); if (d) imgs.push(d); }
        const j = await GEM.ask(GEM.reviewPrompt({ i, cur: curCtx(i), miss }), imgs, { temp: 0.3 }); const r = applyPatch(i, { shot: j.shot, beat: j.beat, all: j.look ? { look: j.look } : {} });
        if (JSON.stringify(P) !== r.before) changed++; rows.push(`Shot ${i + 1}: ${(j.diff || []).join('; ')}${j.say ? ' → ' + j.say : ''}`); }
      if (changed) await realize(false); $('revOut').textContent = rows.join('\n') || 'No differences found.'; msg(`Self-review done: ${changed} shots changed. Check them, then 👍 the good ones.`); }
    catch (e) { msg(e.message, 1); } pg(1); setBusy(false); }
  $('review').onclick = review;

  // ---------------- preview (real time)
  let playing = false, AC = null, src = null; const ac = () => AC || (AC = new (window.AudioContext || window.webkitAudioContext)());
  function stopAudio() { if (src) { try { src.stop(); } catch (e) {} src = null; } }
  async function playRange(a, b) { if (!T || busy) return; if (playing) { playing = false; return; } showVid(false); playing = true; $('play').textContent = '■ Stop';
    if (VOICE || MUSIC) { try { const mix = await SOUND.mix({ dur: T.dur, voice: VOICE, music: MUSIC, beats: T.beats, amb: P.ambience, cuts: cutTimes(), sfx: $('sfx').checked }); ac().resume(); src = ac().createBufferSource(); src.buffer = mix; src.connect(ac().destination); src.start(0, a); } catch (e) {} }
    const t0 = performance.now(); const step = () => { const t = a + (performance.now() - t0) / 1000; if (!playing || t > b) { playing = false; stopAudio(); $('play').textContent = '▶ Preview'; return; } frame(t); pg(t / T.dur); requestAnimationFrame(step); }; requestAnimationFrame(step); }
  const cutTimes = () => T.beats.filter((b, i) => T.shots[i].cut).map((b) => b.t0);
  $('play').onclick = () => playRange(0, T ? T.dur : 0);
  function showVid(on) { $('vid').hidden = !on; out.style.visibility = on ? 'hidden' : 'visible'; $('saveBar').hidden = !on; }
  $('back').onclick = () => { showVid(false); $('vid').pause(); };

  // ---------------- story -> plan
  $('planAi').onclick = async () => { if (busy) return; const s = $('story').value.trim(); if (!s) return msg('Write a story first.', 1); LS.set('st_story', s); setBusy(true);
    try { if (!GEM.key()) { msg('No Gemini key yet: using the offline kit rules.'); P = offlinePlan(s); } else { msg('Gemini is planning the shots…'); P = cleanPlan(await GEM.ask(GEM.planPrompt(s)), s); }
      LS.set('st_votes', {}); await realize(true); $('planSrc').textContent = P.src === 'gemini' ? `Plan by ${GEM.last}. Set: ${P.set.where || T.spec.room || T.spec.place}, ${P.set.time}. People: ${T.cast.slice(0, 2).map((c) => c.role).join(' + ')}.` : 'Plan by the offline kit rules.'; }
    catch (e) { msg(e.message + ' Using the offline rules instead.', 1); P = offlinePlan(s); await realize(true); } setBusy(false); };
  $('planOff').onclick = async () => { if (busy) return; const s = $('story').value.trim(); if (!s) return; LS.set('st_story', s); setBusy(true); P = offlinePlan(s); await realize(true); $('planSrc').textContent = 'Plan by the offline kit rules.'; setBusy(false); };
  $('newLook').onclick = async () => { if (busy || !P) return; setBusy(true); P.seed = (P.seed || 0) + 1; await realize(true); setBusy(false); };

  // ---------------- audio files
  const decode = async (f) => ac().decodeAudioData(await f.arrayBuffer());
  $('voFile').onchange = async (e) => { const f = e.target.files[0]; if (!f) return; try { VOICE = await decode(f); await idbPut('voice', await f.arrayBuffer()); $('voNote').textContent = `Voiceover: ${f.name}, ${VOICE.duration.toFixed(1)} s. Shots stretch to fit it.`; if (P) await realize(false); } catch (err) { msg('Could not read that audio file. Try an MP3.', 1); } };
  $('muFile').onchange = async (e) => { const f = e.target.files[0]; if (!f) return; try { MUSIC = await decode(f); await idbPut('music', await f.arrayBuffer()); $('muNote').textContent = `Music: ${f.name}. Mixed ~15 dB under the voice, never stops.`; } catch (err) { msg('Could not read that music file.', 1); } };
  $('voClear').onclick = async () => { VOICE = null; MUSIC = null; await idbPut('voice', null); await idbPut('music', null); $('voNote').textContent = 'No voiceover.'; $('muNote').textContent = 'No music.'; if (P) await realize(false); };

  // ---------------- export: frame-exact H.264 (WebCodecs + mp4-muxer) with the mixed audio; else real-time MediaRecorder
  const FPS = 30;
  function loadMuxer() { return window.Mp4Muxer ? Promise.resolve() : new Promise((ok, no) => { const s = document.createElement('script'); s.src = 'vendor/mux/mp4-muxer.js'; s.onload = ok; s.onerror = () => no(new Error('muxer')); document.head.appendChild(s); }); }
  async function audioCfg() { if (!window.AudioEncoder) return null; for (const [codec, mux] of [['mp4a.40.2', 'aac'], ['opus', 'opus']]) { try { if ((await AudioEncoder.isConfigSupported({ codec, sampleRate: 48000, numberOfChannels: 2, bitrate: 160000 })).supported) return { codec, mux }; } catch (e) {} } return null; }
  async function addAudio(mux, A, mix) { let err = null; const ae = new AudioEncoder({ output: (c, m) => mux.addAudioChunk(c, m), error: (e) => { err = e; } }); ae.configure({ codec: A.codec, sampleRate: 48000, numberOfChannels: 2, bitrate: 160000 });
    const N = mix.length, st = 4096; for (let i = 0; i < N; i += st) { const n = Math.min(st, N - i), buf = new Float32Array(n * 2); buf.set(mix.getChannelData(0).subarray(i, i + n), 0); buf.set(mix.getChannelData(1).subarray(i, i + n), n);
      ae.encode(new AudioData({ format: 'f32-planar', sampleRate: 48000, numberOfFrames: n, numberOfChannels: 2, timestamp: Math.round((i / 48000) * 1e6), data: buf })); if (err) throw err; } await ae.flush(); }
  async function encodeExact(mix) { await loadMuxer(); const W = out.width, H = out.height; let cfg = null;
    for (const codec of ['avc1.640028', 'avc1.4d0028', 'avc1.42e028']) { const c = { codec, width: W, height: H, bitrate: Math.round(W * H * FPS * 0.2), framerate: FPS }; try { if ((await VideoEncoder.isConfigSupported(c)).supported) { cfg = c; break; } } catch (e) {} }
    if (!cfg) throw new Error('no h264'); const A = mix ? await audioCfg() : null, target = new Mp4Muxer.ArrayBufferTarget();
    const mux = new Mp4Muxer.Muxer({ target, video: { codec: 'avc', width: W, height: H }, audio: A ? { codec: A.mux, sampleRate: 48000, numberOfChannels: 2 } : undefined, fastStart: 'in-memory' }); let err = null;
    const enc = new VideoEncoder({ output: (c, m) => mux.addVideoChunk(c, m), error: (e) => { err = e; } }); enc.configure(cfg); const N = Math.ceil(T.dur * FPS), t0 = performance.now();
    for (let f = 0; f < N; f++) { if (err) throw err; frame(f / FPS); const vf = new VideoFrame(out, { timestamp: Math.round((f * 1e6) / FPS), duration: Math.round(1e6 / FPS) }); enc.encode(vf, { keyFrame: f % 60 === 0 }); vf.close();
      if (f % 2 === 0 || enc.encodeQueueSize > 3) { pg(f / N); const el = (performance.now() - t0) / 1000; msg(`Rendering frame ${f + 1} of ${N}… about ${Math.round((el / (f + 1)) * (N - f - 1))} s left. Keep this screen on.`); await new Promise((r) => setTimeout(r, 0)); } }
    await enc.flush(); if (A) { msg('Adding the sound…'); await addAudio(mux, A, mix); } mux.finalize(); return new Blob([target.buffer], { type: 'video/mp4' }); }
  async function encodeLive(mix) { const types = ['video/mp4;codecs=avc1', 'video/mp4', 'video/webm;codecs=vp9', 'video/webm']; const type = types.find((x) => window.MediaRecorder && MediaRecorder.isTypeSupported(x)); if (!type) throw new Error('This browser cannot record video.');
    const vs = out.captureStream(FPS); let s0 = null; if (mix) { const dst = ac().createMediaStreamDestination(); dst.stream.getAudioTracks().forEach((t) => vs.addTrack(t)); s0 = ac().createBufferSource(); s0.buffer = mix; s0.connect(dst); }
    const rec = new MediaRecorder(vs, { mimeType: type, videoBitsPerSecond: 8e6 }), parts = []; rec.ondataavailable = (e) => e.data.size && parts.push(e.data); const done = new Promise((r) => (rec.onstop = r));
    rec.start(); if (s0) { ac().resume(); s0.start(); } const t0 = performance.now();
    await new Promise((r) => { const step = () => { const t = (performance.now() - t0) / 1000; if (t > T.dur) return r(); frame(t); pg(t / T.dur); msg('Recording live (this phone lacks frame-exact export)…'); requestAnimationFrame(step); }; requestAnimationFrame(step); });
    rec.stop(); await done; return new Blob(parts, { type: type.split(';')[0] }); }
  $('make').onclick = async () => { if (busy || !T) return; setBusy(true); playing = false;
    try { const c = ACT.check(T); if (!c.pass) msg('Acting/camera check flagged: ' + Object.entries(c.rows).filter(([k, v]) => v === false).map(([k]) => k).join(', ') + '. Rendering anyway.');
      let mix = null; if (VOICE || MUSIC || $('sfx').checked) { msg('Mixing the sound (Rick mix)…'); mix = await SOUND.mix({ dur: T.dur, voice: VOICE, music: MUSIC, beats: T.beats, amb: P.ambience, cuts: cutTimes(), sfx: $('sfx').checked }); }
      try { blob = await encodeExact(mix); } catch (e) { blob = await encodeLive(mix); }
      $('vid').src = URL.createObjectURL(blob); showVid(true); pg(1); msg(`Done: ${(blob.size / 1e6).toFixed(1)} MB, ${T.dur.toFixed(1)} s. Save or share it.`); }
    catch (e) { msg('Export failed: ' + e.message, 1); } setBusy(false); };
  const fname = () => 'reel-' + new Date().toISOString().slice(0, 16).replace(/[:T]/g, '-') + (blob && blob.type.includes('webm') ? '.webm' : '.mp4');
  $('save').onclick = () => { if (!blob) return; const a = document.createElement('a'); a.href = $('vid').src; a.download = fname(); document.body.appendChild(a); a.click(); a.remove(); msg('Saved to Downloads. If not: play it, then ⋮ → Download.'); };
  $('share').onclick = async () => { if (!blob) return; const f = new File([blob], fname(), { type: blob.type }); try { if (navigator.canShare && navigator.canShare({ files: [f] })) await navigator.share({ files: [f], title: 'Reel' }); else msg('Sharing files is not supported here. Use Save.'); } catch (e) {} };

  // ---------------- setup: key, learning, taste notes
  $('keySave').onclick = async () => { const k = $('key').value.trim(); if (!k || k.startsWith('•')) return; GEM.setKey(k); try { const m = await GEM.models(); $('keyNote').textContent = `Key works. Using ${m[0]} (free).`; $('key').value = '••••••••' + k.slice(-4); } catch (e) { $('keyNote').textContent = e.message; } };
  $('keyDel').onclick = () => { GEM.setKey(''); $('key').value = ''; $('keyNote').textContent = 'Key removed from this phone.'; };
  function renderTaste() { const t = GEM.taste(); $('taste').innerHTML = t.length ? t.map((x, i) => `<li>${esc(x)} <button data-del="${i}" aria-label="Forget">✕</button></li>`).join('') : '<li class="note">None yet. Fixes you make teach it; you can also add one.</li>'; }
  $('taste').onclick = (e) => { const d = e.target.dataset.del; if (d === undefined) return; const t = GEM.taste(); t.splice(+d, 1); LS.set('taste_notes', t); renderTaste(); };
  $('tasteAdd').onclick = () => { const v = $('tasteIn').value.trim(); if (!v) return; const t = GEM.taste(); t.push(v); LS.set('taste_notes', t); $('tasteIn').value = ''; renderTaste(); };
  $('exportL').onclick = async () => { const data = JSON.stringify({ taste: GEM.taste(), learn: JSON.parse(LEARN.export()), votes: votes(), plan: P }, null, 1); try { await navigator.clipboard.writeText(data); msg('Learning copied (paste it to Claude later to fold into the kits).'); } catch (e) { const a = document.createElement('a'); a.href = URL.createObjectURL(new Blob([data], { type: 'application/json' })); a.download = 'reel-learning.json'; a.click(); } };
  $('q').onchange = () => { try { localStorage.setItem('reel_q', $('q').value); } catch (e) {} location.reload(); };

  // ---------------- boot
  async function boot() { try { BOOT("ready"); } catch (e) {} const V = GEM.V; V.rooms = SETGEN.ROOMS.slice(); V.places = SETGEN.PLACES.slice(); V.roles = CASTGEN.ROLES.map((r) => r.role);
    BOOT('boot: sounds'); await SOUND.load(); V.sfx = SOUND.ids(['foley', 'human', 'impact', 'camera', 'story', 'vehicle', 'animal']); V.amb = SOUND.ids('ambience'); BOOT('boot: targets'); await loadPublicTargets(); renderTaste();
    BOOT('boot: saved refpack'); try { const b = await idbGet('refpack'); if (b) openPack(b); } catch (e) {}
    BOOT('boot: saved voice/music'); try { const v = await idbGet('voice'); if (v) { VOICE = await ac().decodeAudioData(v.slice(0)); $('voNote').textContent = `Voiceover kept from last time (${VOICE.duration.toFixed(1)} s).`; } const m = await idbGet('music'); if (m) { MUSIC = await ac().decodeAudioData(m.slice(0)); $('muNote').textContent = 'Music kept from last time.'; } } catch (e) {}
    document.querySelectorAll('button[data-busy]').forEach((x) => (x.disabled = false)); if (GEM.key()) $('keyNote').textContent = 'Gemini key saved on this phone.';
    BOOT(P ? 'boot: reopening last plan' : 'boot: done'); if (P) { try { await realize(true); } catch (e) { msg('Last plan failed to load: ' + e.message, 1); } } else msg('Ready. Write or paste a story, then tap Plan shots.'); }
  window.STUDIO = { get P() { return P; }, set P(v) { P = v; }, get T() { return T; }, get missing() { return MISS; }, refImg: (f) => (RPIMG ? RPIMG(f) : null), realize, applyPatch, offlinePlan, cleanPlan, frame, review, fixShot, shotJpeg, sceneSegments, realizeSegment };
  document.fonts && document.fonts.load('900 40px Mont').catch(() => {});
  const kitsReady = () => window.__appReady && window.ACT && window.SETGEN && window.CASTGEN && window.PROPGEN;
  (function wait() { if (kitsReady()) boot(); else setTimeout(wait, 150); })();
  window.addEventListener('error', (e) => msg('Error: ' + e.message, 1));
}
