// qgate.js (2026-12-08) — runs on the phone, free, no Claude:
//  1) QG.scan(T): glitch scan before any shot is shown (camera jerk/turn caps, sudden zoom jumps, flicker/black frames, stray black dots near feet,
//     faces cut at the frame edge, captions over faces, people inside set pieces). QG.autofix() turns each glitch into a kit-field fix and re-renders (max 3 rounds).
//  2) QG.gate(): strict per-area quality gate (character, framing, camera, set, light, acting, clarity). Each area = the LOWER of
//     (a) measured numbers vs the matching Rick/Zack ref-pack shot type and (b) free Gemini vision comparing our frames with matched ref frames.
//     Loops fixes per shot until every area >= target (9 or 10), or it plateaus, or the free Gemini limit is hit; says which. Person's 👍 always wins.
//  3) QG.variants(i): 3 versions of a shot (as is / mirrored angle / other size), scored by the gate, best kept; tap a variant to override.
(function () {
  const $ = (id) => document.getElementById(id), S = () => window.STUDIO, RP = window.REFPACK;
  const msg = (t, bad) => { const m = $('msg'); if (m) { m.textContent = t; m.dataset.bad = bad ? 1 : ''; } };
  const LSg = (k, d) => { try { const v = localStorage.getItem(k); return v ? JSON.parse(v) : d; } catch (e) { return d; } };
  const votes = () => LSg('st_votes', {});
  const QG = { busy: false, AREAS: ['character', 'framing', 'camera', 'set', 'light', 'acting', 'clarity'], last: null };
  const CAP_BAND = [0.62, 0.78];   // Rick caption: one word centred at 70 % height (studio.js caption())

  // ---------------- 1) glitch scan
  QG.scan = (T, opts = {}) => { const I = [], add = (i, t, kind, why) => { if (!I.some((x) => x.i === i && x.kind === kind)) I.push({ i, t: +t.toFixed(2), kind, why }); };
    const c = T.gate || ACT.check(T), r = c.rows || {};
    const beatAt = (t) => { let i = 0; while (i < T.beats.length - 1 && t >= T.beats[i + 1].t0) i++; return i; };
    // camera numbers (whole video) from the acting gate, pinned to the shot where they happen below
    let pv = null; const two = APP._cards.cust.visible, HH = ACT.HH();
    for (let t = 0; t < T.dur; t += 1 / 24) { const fr = ACT.cam(T, t), i = fr.beat;
      if (pv && pv.beat === i || (pv && !T.shots[i].cut)) { const a1 = Math.atan2(fr.look[0] - fr.pos[0], fr.look[2] - fr.pos[2]), a0 = Math.atan2(pv.look[0] - pv.pos[0], pv.look[2] - pv.pos[2]); let da = Math.abs(a1 - a0); if (da > Math.PI) da = 2 * Math.PI - da;
        const turn = da * 180 / Math.PI * 24, zoom = Math.abs(Math.log(fr.headH / pv.headH)) * 24, slide = Math.hypot(fr.pos[0] - pv.pos[0], fr.pos[1] - pv.pos[1], fr.pos[2] - pv.pos[2]) * 24;
        if (turn > 62) add(i, t, 'jerk', `camera turns ${Math.round(turn)}°/s (cap 60)`); if (zoom > Math.log(1.9)) add(i, t, 'zoom', `size jumps ${Math.round((Math.exp(zoom) - 1) * 100)} %/s (cap 90, Rick's decisive push)`);
        if (slide > 6.5) add(i, t, 'jerk', `camera slides ${slide.toFixed(1)} m/s`); }
      pv = fr;
      if (Math.round(t * 24) % 3) continue;   // faces/captions every 1/8 s
      for (const ci of two ? [0, 1] : [0]) { const P = ACT.headAt(ci, t), q = ACT.proj(fr, P); if (!(q[2] < 1)) continue; const hs = Math.abs(ACT.proj(fr, [P[0], P[1] - HH / 2, P[2]])[1] - ACT.proj(fr, [P[0], P[1] + HH / 2, P[2]])[1]) / 2;
        const subj = (T.shots[i].sub || 0) === ci; const inX = q[0] > -hs && q[0] < 1 + hs, cutX = (q[0] - hs < 0.01 || q[0] + hs > 0.99) && inX, cutY = q[1] - hs < 0.01 && q[1] + hs > 0;
        if ((cutX || cutY) && (subj || (q[0] > 0.04 && q[0] < 0.96))) add(i, t, 'edge', `${ci ? 'second' : 'main'} face cut by the frame edge`);
        if (subj && q[0] > 0.06 && q[0] < 0.94 && q[1] + hs > CAP_BAND[0] && q[1] - hs < CAP_BAND[1]) add(i, t, 'caption', 'caption would sit over a face'); } }
    // people inside set pieces (walk paths + standing spots)
    const G = SETGEN.cur && SETGEN.cur.group, THREE = window.SCN && SCN.THREE; if (G && THREE) { const boxes = []; G.updateMatrixWorld(true);
      G.traverse((o) => { if (!o.isMesh || !o.visible || o.userData.fg || o.geometry.type === 'PlaneGeometry') return; const b = new THREE.Box3().setFromObject(o), z = b.getSize(new THREE.Vector3()); if (z.y < 0.35 || b.max.y < 1.2 || b.min.y > 1.2 || z.x > 6 || z.z > 6 || z.x < 0.08 || z.z < 0.08) return; boxes.push(b); });
      for (let t = 0; t < T.dur; t += 0.25) for (const ci of two ? [0, 1] : [0]) { const p = ACT.posAt(T, ci, t); for (const b of boxes) if (p[0] > b.min.x + 0.1 && p[0] < b.max.x - 0.1 && p[2] > b.min.z + 0.1 && p[2] < b.max.z - 0.1 && b.min.y < p[1] + 1.0) { add(beatAt(t), t, 'clip', `${ci ? 'second person' : 'main person'} stands inside a set piece`); break; } }
      const RM = SETGEN.cur.room; if (RM) for (let t = 0; t < T.dur; t += 0.25) for (const ci of two ? [0, 1] : [0]) { const p = ACT.posAt(T, ci, t), q = ACT.inRoom(p, 0.25); if (Math.hypot(p[0] - q[0], p[2] - q[2]) > 0.05) { add(beatAt(t), t, 'outside', `${ci ? 'second person' : 'main person'} is outside the room walls`); break; } } }
    // stray dark bits near feet (the old 3D rig's hand balls etc.): any small visible mesh near the feet that is not a card, prop or set piece
    if (window.SCN) { const C = APP._cards, near = [C.lead, C.cust].filter((m) => m && m.visible).map((m) => m.position); let stray = 0;
      SCN.scene.children.forEach((g) => { if (g === (SETGEN.cur && SETGEN.cur.group) || g === C.lead || g === C.cust || !g.visible) return; g.traverse((o) => { if (o.isMesh && o.geometry && !o.geometry.boundingSphere) o.geometry.computeBoundingSphere(); if (o.isMesh && o.visible && o.geometry.boundingSphere && o.geometry.boundingSphere.radius < 0.06) { const w = o.getWorldPosition(new THREE.Vector3()); if (near.some((p) => Math.hypot(w.x - p.x, w.z - p.z) < 1.2 && w.y < p.y + 1.0)) { o.visible = false; stray++; } } }); });
      if (stray) I.push({ i: -1, t: 0, kind: 'stray', why: `${stray} stray dark bits near the feet hidden`, fixed: true }); }
    // flicker / black frames: render at 6 fps, compare frame brightness with its neighbours (only when asked: costs a render pass)
    if (opts.frames) { const cv = document.createElement('canvas'); cv.width = 27; cv.height = 48; const g = cv.getContext('2d'), gl = $('c'), L = [];
      for (let t = 0; t < T.dur; t += 1 / 6) { ACT.frame(T, t); g.drawImage(gl, 0, 0, 27, 48); const d = g.getImageData(0, 0, 27, 48).data; let s = 0; for (let k = 0; k < d.length; k += 4) s += d[k] + d[k + 1] + d[k + 2]; L.push([t, s / (d.length / 4) / 765]); }
      L.forEach(([t, l], k) => { if (l < 0.03) add(beatAt(t), t, 'black', 'black frame'); if (k && k < L.length - 1) { const a = L[k - 1][1], b = L[k + 1][1]; if (Math.abs(a - b) < 0.04 && Math.abs(l - (a + b) / 2) > 0.1) add(beatAt(t), t, 'flicker', 'one frame flickers'); } }); }
    { const cv = document.createElement('canvas'); cv.width = 27; cv.height = 48; const g = cv.getContext('2d'), gl = $('c');   // black void (camera sees past the set) on each shot's key frame
      T.beats.forEach((b, i) => { for (const k of [0.2, 0.8]) { const t = b.t0 + (b.t1 - b.t0) * k; ACT.frame(T, t); g.drawImage(gl, 0, 0, 27, 48); const d = g.getImageData(0, 0, 27, 48).data; let n = 0; for (let j = 0; j < d.length; j += 4) if (d[j] + d[j + 1] + d[j + 2] < 15) n++; if (n / (d.length / 4) > 0.22) { add(i, t, 'void', `black empty area (${Math.round(100 * n / (d.length / 4))} % of frame)`); break; } } }); }
    if ((r.cuts || 0) > 0 || T.shots.some((s) => s.cut)) T.shots.forEach((s, i) => { if (s.cut) add(i, T.beats[i].t0, 'cut', 'hard cut (Rick never cuts between people)'); });
    QG.lastScan = I; return I; };

  // glitch -> kit-field fix on the plan (studio applies it with the same path as the fix box)
  const FIX = { void: (s) => ({ bear: Math.round((s.bear || 0) * 0.5) }), outside: (s) => ({ bear: (s.bear || 0) - 14 }), edge: (s) => ({ x: +(0.5 + (s.x - 0.5) * 0.55).toFixed(3), headH: +(s.headH * 0.9).toFixed(3) }), caption: (s) => ({ y: Math.min(+s.y, 0.42), headH: +(s.headH * 0.95).toFixed(3) }),
    jerk: (s) => ({ slowK: +Math.min(2.6, (s.slowK || 1) * 1.45).toFixed(2), orb: +((s.orb || 0) * 0.6).toFixed(2) }), zoom: (s) => ({ slowK: +Math.min(2.6, (s.slowK || 1) * 1.45).toFixed(2) }), cut: () => ({ cut: false }),
    clip: (s) => ({ bear: (s.bear || 0) + 14 }) };
  QG.autofix = async (rounds = 3) => { const st = S(); if (!st || QG.busy) return []; QG.busy = true; let I = [];
    const T0 = Date.now();   /* safety net: never loop past 12 rounds or 20 s total — some glitches (dark/moving hero objects) can never be fixed */
    try { for (let r = 0; r < rounds && r < 12 && Date.now() - T0 < 20000; r++) { I = QG.scan(st.T, { frames: r === 0 && QG.FRAMES }); const fixable = I.filter((x) => x.i >= 0 && FIX[x.kind] && !x.fixed); if (!fixable.length) break;
        msg(`Glitch check: fixing ${fixable.length} (${[...new Set(fixable.map((x) => x.kind))].join(', ')})…`);
        for (const x of fixable) { const b = st.P.beats[x.i]; if (!b) continue; b.shot = Object.assign({}, b.shot, FIX[x.kind](Object.assign({}, st.T.shots[x.i], b.shot || {}))); }
        await st.realize(false); }
      I = QG.scan(st.T); } catch (e) { console.log('error QG autofix ' + e.message); } QG.busy = false; QG.showGlitch(I); return I; };
  QG.showGlitch = (I) => { const left = I.filter((x) => !x.fixed); const el = $('qgGlitch'); if (el) el.textContent = left.length ? 'Glitch check: still ' + left.map((x) => `shot ${x.i + 1} ${x.why}`).join('; ') : 'Glitch check: clean (turns, zooms, edges, captions, clipping, stray bits' + (QG.FRAMES ? ', flicker' : '') + ').'; };

  // ---------------- 2) strict per-area gate
  const rpType = (s) => (s.two ? 'two_' + (s.size === 'MCU' || s.size === 'CU' ? 'MCU' : 'MS') : s.size === 'WS' ? 'WS' : s.size);
  const AREA_OF = { 'brightness': 'light', 'colour variety': 'light', 'hue families': 'set', 'dark lines': 'light', 'head size': 'framing', 'head height in frame': 'framing', 'head left/right': 'framing', 'motion': 'camera' };
  // measured part: 10 minus a step per miss, scaled by how far outside the ref range it is; camera/acting/clarity from the acting gate + glitch scan
  QG.measured = (i) => { const st = S(), T = st.T, s = T.shots[i], b = T.beats[i], A = {}; QG.AREAS.forEach((a) => (A[a] = 10)); const notes = [];
    st.frame(b.t0 + Math.min(0.9, (b.t1 - b.t0) * 0.55), false); const m = RP && RP.T ? RP.measure($('c'), [[s.headH * (s.fitK || 1), s.x, s.y]]) : null;
    if (m) for (const x of RP.check(rpType(s), m)) { const a = AREA_OF[x.what] || 'set', r = x.target, v = x.ours, span = Math.max(1e-3, (r[2] || r[1]) - r[0]), far = v < r[0] ? (r[0] - v) / span : (v - (r[2] ?? r[1])) / span;
      A[a] = Math.min(A[a], Math.max(3, 9.4 - 1.6 * Math.min(3, Math.max(0.3, far)))); notes.push(`${x.what} ${v} vs ${r[0]}-${r[2] ?? r[1]}`); }
    if (!s.rickLine) { A.camera = Math.min(A.camera, 5); notes.push('no Rick ref move matched this line (camera self-invented)'); } else notes.push('copies Rick: ' + String(s.rickLine).slice(0, 60));
    const R = (T.gate && T.gate.rows) || {}; if (R.camera_parked_pct > 30) { A.camera = Math.min(A.camera, 8); notes.push('camera parked ' + R.camera_parked_pct + ' %'); }
    if (R.face_change_ok === false) { A.acting = Math.min(A.acting, 8); notes.push('face changes off Rick timing'); } if (R.listener_changes_without_cause > 0) { A.acting = Math.min(A.acting, 8.5); notes.push('listener reacts without cause'); }
    for (const g of (QG.lastScan || []).filter((x) => x.i === i && !x.fixed)) { const a = g.kind === 'edge' || g.kind === 'caption' || g.kind === 'clip' || g.kind === 'outside' ? 'clarity' : g.kind === 'black' || g.kind === 'flicker' ? 'light' : g.kind === 'void' ? 'set' : 'camera'; A[a] = Math.min(A[a], 6.5); notes.push(g.why); }
    return { A, notes, m }; };
  const b64 = (url) => new Promise((ok) => { const im = new Image(); im.onload = () => { const c = document.createElement('canvas'); c.width = 180; c.height = 320; c.getContext('2d').drawImage(im, 0, 0, 180, 320); ok(c.toDataURL('image/jpeg', 0.8)); }; im.onerror = () => ok(null); im.src = url; });
  async function refImgs(s, k = 3) { const out = []; if (!RP || !RP.F) return out; QG.refImg = (f) => S().refImg(f); for (const f of RP.match(rpType(s), s.headH, k)) { const u = QG.refImg(f); const d = u && (await b64(u)); if (u && u.startsWith('blob:')) URL.revokeObjectURL(u); if (d) out.push(d); } return out; }
  const gatePrompt = (i, cur, notes, nOurs, nRefs, target) => `You are the strictest director at Rick's Clips / Zack D Films. The first ${nOurs} image(s) are OUR shot ${i + 1} (start, middle, end). The next ${nRefs} are real reference frames of the same shot type.
Score OUR shot 0-10 for each area, where 10 = indistinguishable from the references and 9 = a viewer would not notice a quality drop. Be harsh: cartoonish, toy-like, empty, flat, or confusing is <= 6.
Areas: character (look, face, expression, shading, fits the light), framing (face size, where it sits, head room, empty floor), camera (angle, depth, does the move follow what the line names), set (detail, painted surfaces, grime, believable place), light (brightness, colour, contrast, night reads as night), acting (pose and face match the line), clarity (a viewer instantly gets what happens; nothing important blocked or cut).
Measured differences vs the references: ${JSON.stringify(notes)}
The line: "${cur.beat.text}". CURRENT kit fields: ${JSON.stringify(cur)}
Then fix the LOWEST areas with kit fields only. Fields: shot {size WS|MS|MCU|CU, headH 0.04-0.32, x 0.2-0.8, y 0.35-0.55, bear -60..60, elev -0.2..0.8, dir, orb -8..8, two, entryD 0.3-1.4}, beat {mood, arms}, look {bright -0.15..0.15, sat -0.3..0.3, contrast -0.2..0.3} (look = whole video, only if every shot needs it).
Target: every area >= ${target}. Return ONLY JSON: {"scores":{"character":n,"framing":n,"camera":n,"set":n,"light":n,"acting":n,"clarity":n},"diff":["..."],"shot":{},"beat":{},"look":{},"say":"what you changed"}`;
  const ourImgs = (i) => { const st = S(), b = st.T.beats[i], d = b.t1 - b.t0, out = []; for (const k of [0.15, 0.55, 0.92]) { st.frame(b.t0 + d * k, false); const c = document.createElement('canvas'); c.width = 270; c.height = 480; c.getContext('2d').drawImage($('c'), 0, 0, 270, 480); out.push(c.toDataURL('image/jpeg', 0.8)); } return out; };
  const minA = (A) => Math.min(...QG.AREAS.map((a) => A[a]));
  let lastCall = 0; const pace = async () => { const w = 6500 - (Date.now() - lastCall); if (w > 0) await new Promise((r) => setTimeout(r, w)); lastCall = Date.now(); };   // ~9 calls/min = inside the free tier
  QG.score = async (i, target) => { const st = S(), mz = QG.measured(i); let A = Object.assign({}, mz.A), g = null, src = 'numbers only';
    if (GEM.key()) { await pace(); const ours = ourImgs(i), refs = await refImgs(st.T.shots[i]); g = await GEM.ask(gatePrompt(i, curCtx(i), mz.notes, ours.length, refs.length, target), ours.concat(refs), { temp: 0.2 });
      if (g && g.scores) { src = 'numbers + Gemini' + (refs.length ? ' vs ' + refs.length + ' ref frames' : ' (no private ref frames loaded)'); QG.AREAS.forEach((a) => { const v = +g.scores[a]; if (v >= 0 && v <= 10) A[a] = Math.min(A[a], v); }); } }
    return { A, min: minA(A), g, notes: mz.notes, src }; };
  const curCtx = (i) => { const st = S(), b = st.P.beats[i], s = st.T.shots[i]; return { shot: { size: s.size, headH: +(+s.headH).toFixed(3), x: s.x, y: s.y, bear: s.bear, elev: s.elev, orb: s.orb, two: !!s.two, entryD: s.entryD }, beat: { text: b.text, type: b.type, mood: b.mood, focus: b.focus, arms: b.arms } }; };
  const isLimit = (e) => /limit|429|quota/i.test(String(e && e.message));
  QG.gate = async (opts = {}) => { const st = S(); if (!st || !st.T || QG.busy) return; const target = +(opts.target || ($('qgTarget') && $('qgTarget').value) || 9), maxR = opts.rounds || 5; QG.busy = true; const res = [];
    const T0 = Date.now(); let stop = null; try { await QG.autofix(); QG.busy = true; const V = votes(); const N = st.T.beats.length;
      for (let i = 0; i < N && !stop; i++) { const key = st.P.beats[i].text; if ((V[key] || 0) > 0) { res[i] = { i, why: 'kept: you gave it 👍', A: null, min: null }; continue; }
        msg(`Quality gate: shot ${i + 1} of ${N}, trying 3 versions…`); let best;
        try { best = opts.variants === false ? await QG.score(i, target) : await QG.variants(i, target); } catch (e) { if (isLimit(e)) { stop = 'Gemini free limit reached'; break; } throw e; }
        let bestPlan = JSON.stringify(st.P.beats[i]), flat = 0, r = 0, why = '';
        for (; r < maxR; r++) { if (best.min >= target) { why = 'reached ' + target; break; } if (!best.g || !(best.g.shot || best.g.beat)) { why = best.g ? 'Gemini had no further fix' : 'numbers only (add a Gemini key to push further)'; break; }
          msg(`Quality gate: shot ${i + 1}, round ${r + 1}: lowest area ${best.min.toFixed(1)} → fixing (${(best.g.diff || []).slice(0, 2).join('; ')})`);
          st.applyPatch(i, { shot: best.g.shot, beat: best.g.beat, all: best.g.look && Object.keys(best.g.look).length ? { look: best.g.look } : {} }); await st.realize(false); QG.busy = true;
          let cand; try { cand = await QG.score(i, target); } catch (e) { if (isLimit(e)) { stop = 'Gemini free limit reached'; why = stop; break; } throw e; }
          if (cand.min > best.min + 0.2) { best = cand; bestPlan = JSON.stringify(st.P.beats[i]); flat = 0; } else { flat++; st.P.beats[i] = JSON.parse(bestPlan); best.g = cand.g; await st.realize(false); QG.busy = true; if (flat >= 2) { why = 'plateau (2 rounds without a gain)'; break; } } }
        if (!why) why = r >= maxR ? 'round limit' : stop || ''; res[i] = { i, A: best.A, min: best.min, why, src: best.src, notes: best.notes, diff: best.g && best.g.diff, ok: best.min >= target }; QG.render(res, target, stop); }
    } catch (e) { stop = 'error: ' + e.message; } QG.busy = false; await st.realize(false); QG.render(res, target, stop);
    const fails = res.filter((x) => x && x.min != null && !x.ok).length; msg(stop ? `Quality gate stopped: ${stop}. ${fails} shot(s) below ${target}.` : fails ? `Quality gate done: ${fails} shot(s) can't reach ${target} with the kits (flagged). 👍/👎 or type a fix.` : `Quality gate done: every scored shot is at ${target}+.`, !!fails);
    QG.last = { res, target, stop, s: Math.round((Date.now() - T0) / 1000) }; return QG.last; };
  QG.render = (res, target, stop) => { const el = $('qgOut'); if (!el) return; const ab = { character: 'char', framing: 'frame', camera: 'cam', set: 'set', light: 'light', acting: 'act', clarity: 'clear' };
    el.innerHTML = (stop ? `<p class="note" data-bad="1">Stopped: ${stop}</p>` : '') + '<table class="qg"><tr><th>Shot</th>' + QG.AREAS.map((a) => `<th>${ab[a]}</th>`).join('') + '<th></th></tr>' + res.filter(Boolean).map((x) => `<tr class="${x.ok ? 'ok' : x.A ? 'bad' : ''}"><td>${x.i + 1}</td>` + (x.A ? QG.AREAS.map((a) => `<td class="${x.A[a] >= target ? 'ok' : 'bad'}">${(+x.A[a]).toFixed(1)}</td>`).join('') : `<td colspan="${QG.AREAS.length}">${x.why}</td>`) + `<td>${x.A ? (x.ok ? '✓' : '⚑ ' + x.why) : ''}</td></tr>`).join('') + '</table><p class="note">Each number = the lower of the measured ref-pack numbers and Gemini\'s look. ⚑ = cannot reach the target with the kits: 👍 keeps it anyway, 👎 or a typed fix changes it.</p>'; };

  // ---------------- 3) variants per shot
  const SIZES = ['WS', 'MS', 'MCU', 'CU'];
  QG.variants = async (i, target = 9) => { const st = S(), base = JSON.stringify(st.P.beats[i]), s = st.T.shots[i];
    const cur = Object.assign({}, st.P.beats[i].shot || {}), k = SIZES.indexOf(s.size), other = SIZES[k <= 1 ? k + 1 : k - 1];
    const V = [{ name: 'as planned', shot: cur }, { name: 'mirrored angle', shot: Object.assign({}, cur, { bear: -(s.bear || 0) || 18, dir: -(s.dir || 1), x: +(1 - s.x).toFixed(3) }) }, { name: other + ' size', shot: Object.assign({}, cur, { size: other, headH: { WS: 0.05, MS: 0.105, MCU: 0.15, CU: 0.27 }[other] }) }];
    const out = []; for (const v of V) { st.P.beats[i] = JSON.parse(base); st.P.beats[i].shot = v.shot; await st.realize(false); QG.busy = true; const sc = await QG.score(i, target); out.push(Object.assign(v, sc, { img: st.shotJpeg(i, 150, 0.7) })); }
    let bi = 0; out.forEach((v, k) => { if (v.min > out[bi].min + 0.05) bi = k; }); st.P.beats[i] = JSON.parse(base); st.P.beats[i].shot = out[bi].shot; await st.realize(false); QG.busy = true;
    QG.showVariants(i, out, bi); return out[bi]; };
  QG.showVariants = (i, out, bi) => { const li = document.querySelector(`#beats li[data-i="${i}"] .say`); if (!li) return;
    li.innerHTML = 'Versions: ' + out.map((v, k) => `<button class="var${k === bi ? ' on' : ''}" data-var="${k}" data-i="${i}" aria-label="${v.name}"><img src="${v.img}" alt="${v.name}" width="60"><br>${v.name} ${v.min.toFixed(1)}</button>`).join(' ');
    li._vars = out; };
  document.addEventListener('click', async (e) => { const bt = e.target.closest('button[data-var]'); if (!bt || QG.busy) return; const i = +bt.dataset.i, li = bt.closest('.say'), v = li && li._vars && li._vars[+bt.dataset.var]; if (!v) return;
    const st = S(); st.P.beats[i].shot = v.shot; await st.realize(false); msg(`Shot ${i + 1}: using "${v.name}" (your pick wins over the gate).`); });

  // ---------------- UI wiring
  window.addEventListener('load', () => { const r = $('qgRun'); if (r) r.onclick = () => QG.gate(); const f = $('qgFrames'); if (f) f.onchange = () => { QG.FRAMES = f.checked; }; });
  window.QG = QG;
})();
