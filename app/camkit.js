// camkit.js — ONE reusable camera + character-pace kit (2026-12-08). Math only (no THREE), works in browser (window.CAMKIT) and node (require).
// Baseline = the tsunami opening camera (person: ~7/10, our best): one continuous monotone-cubic path through timed keys, already moving at
// frame 0, low ground-level start, look target blended between beat subjects, aim smoothed, fixed 50° lens, camera slows on the key action.
// Numbers = measured from 14 Rick/Timeless refs (agents/references/cams/moves.json, 940 moves; ref-*.analysis.json) + 3 Zack refs.
// WHY of every recipe: agents/kit/CAMERA_KIT.md. Feedback loop: agents/kit/camkit_scores.json (👍/👎 per recipe; pick() favours winners).
// Never copy Ex-Boss camera patterns (generic whips, ease-to-full-stop at every shot then a 2D smear).
(function (root) {
'use strict';
const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
const lerp = (a, b, s) => a + (b - a) * s;
const sm = (x) => { x = clamp(x); return x * x * (3 - 2 * x); };
const D2R = Math.PI / 180;

// ---------------- measured reference numbers (medians, p25-p75). Re-run tools to update; recipes read these.
const REF = {
  pushZoomPerS: 40, pullZoomPerS: 20,          // subject size change %/s (pull-outs are HALF the speed of push-ins)
  push: { dur: [0.4, 0.56, 0.9], deg: [9, 17, 29] },  // a push lasts ~0.56 s: a short, decided move, not a drift
  pull: { dur: [0.37, 0.5, 0.7], deg: [10, 19, 26] },
  creep: { dur: [0.33, 0.46, 0.74], degPerS: 5.6 },  // the "breathing" camera between big moves
  truck: { dur: [0.33, 0.37, 0.6], degPerS: 59 },    // fast lateral: impact / travel only
  holdAfterBigMove: [0.5, 0.8, 1.2],           // after a big move the frame settles ~0.8 s so the eye can read it
  movesPer10s: 7, holdShare: 0.37,             // ~7 camera moves / 10 s, frame (near) still ~37 % of the time
  pictureChangeS: [0.5, 1.9, 6], cutsPerMin: 22, // pictures change ~every 1.9 s (median shot); a PLACE lasts 3-6 s
  moveMix: { push: 56, pull: 33, pan: 13, tilt: 9 },
  grammar: 'HOLD<->PUSH and HOLD<->CREEP are the top pairs (88/86/97/91 of 940); big moves are almost never back to back',
};

// ---------------- character + story pace (Rick/Zack measured; rick-vs-ours-lessons, rick-character-study)
const PACE = {
  walk: { stepsPerS: 2, maxPer10s: 1, hideFeet: true }, run: { stepsPerS: 3 },
  people: 'pre-placed when the camera arrives; the CAMERA travels, people mostly do not',
  headPop: { pctHeadHeight: [6, 9], frames: [3, 4], settleS: [0.4, 1.0], who: 'only the character who speaks, on stressed words' },
  idle: { breathHz: [0.1, 0.2], eyeDartS: [1.8, 3.8] },
  faceChangePerS: { rick: [4, 6], gateMin: 2.5 },
  onScreenPct: 35, headHeightPct: { median: 10, min: 9 },
  holds: { insert: [0.5, 1.0], insertWithText: 0.6, reaction: 0.7, keyReaction: [2, 4.5], place: [3, 6] },
  mood: {   // how fast the camera "breathes" per mood: shorter holds + more pushes = tension
    calm: { holdS: 1.2, moves: ['creep', 'settle'], sizeStep: 0.15 },
    curious: { holdS: 0.9, moves: ['push', 'creep'], sizeStep: 0.25 },
    tension: { holdS: 0.6, moves: ['push', 'push', 'creep'], sizeStep: 0.35 },
    shock: { holdS: 0.8, moves: ['snap', 'truck'], sizeStep: 0.45 },
    relief: { holdS: 1.4, moves: ['pull', 'rise'], sizeStep: -0.4 },
  },
  captionBand: [0.62, 0.78],   // faces must stay out of this screen-height band
};

// ---------------- recipes. size = subject height as a fraction of frame height (head beats: use head h, body beats: body h).
// yaw = degrees from the subject's facing (0 = straight at the face, 25 = 3/4, 90 = profile, 180 = behind). h = camera height above subject centre (m).
// ease: snap = fast start + long settle (Rick push), settle = smooth both ends, glide = keeps moving (tsunami: never stops between beats).
const R = (o) => Object.assign({ yaw: [25, 25], h: [0, 0], size: [0.3, 0.3], ease: 'settle', dur: [1, 2], hold: 0, sx: 0.5, sy: 0.45 }, o);
const RECIPES = {
  hook: [
    R({ id: 'hook_low_chase', size: [0.18, 0.42], yaw: [30, 10], h: [-0.45, -0.1], ease: 'glide', dur: [1.4, 2.3], from: 'tsunami 0-2.3 s (CK keys 0.36->0.62 m)', why: 'Starts already moving at ground level so frame 0 is mid-action; low lens gives parallax on the ground and the cause leads the eye to the subject.' }),
    R({ id: 'hook_push_strange', size: [0.3, 0.45], yaw: [25, 20], ease: 'snap', dur: [0.55, 0.7], hold: 0.8, from: 'cashier-lottery 1.10-1.73 PUSH 43° then HOLD', why: 'A strange action is on screen at once; a short decided push says "look at THIS", the hold lets the viewer read it.' }),
    R({ id: 'hook_crane_down', size: [0.12, 0.35], yaw: [35, 25], h: [3.5, 0.3], ease: 'settle', dur: [1.8, 2.6], from: 'railroads dolly + crane, all-refs place openers', why: 'One move tells WHERE (high wide) and WHO (lands on the subject); place and person in one breath.' }),
  ],
  insert: [
    R({ id: 'insert_locked_macro', size: [0.5, 0.53], yaw: [20, 20], h: [0.35, 0.35], ease: 'settle', dur: [0.5, 1.0], from: 'Zack hand-on-object macros, Rick shell/pan inserts', why: 'The named object fills the frame the moment it is said, with the hand on it; locked so the eye reads it in 0.5 s.' }),
    R({ id: 'insert_dive', dive: true, size: [0.22, 0.5], yaw: [20, 10], h: [0.6, 0.35], ease: 'snap', dur: [0.4, 0.6], hold: 0.6, from: 'cashier-lottery 0.6-3.2 dive to the paper', why: 'Diving from the person to their object keeps WHO and WHAT linked: no cut needed, the cause is still in the move.' }),
  ],
  reaction: [
    R({ id: 'react_hold_creep', size: [0.13, 0.16], yaw: [25, 22], h: [0.05, 0.05], ease: 'settle', dur: [2, 4.5], from: 'mine-salting buddy 4.5 s; CREEP 5.6°/s', why: 'The face does the acting; the camera only breathes forward so the frame is alive but never steals the moment.' }),
    R({ id: 'react_snap_push', size: [0.12, 0.17], yaw: [20, 15], ease: 'snap', dur: [0.4, 0.5], hold: 0.8, from: 'PUSH->HOLD (86 pairs), grave-bell', why: 'A sudden realisation gets a sudden camera: 0.4 s push lands with the face change, then holds ≥0.7 s for the reaction.' }),
  ],
  cause: [
    R({ id: 'cause_pan_follow', size: [0.25, 0.2], yaw: [40, 40], h: [0.4, 0.4], ease: 'settle', dur: [0.8, 2], fixed: true, from: 'Rick PAN 18°/s median (fuse spark to the stick)', why: 'The camera stays put and only turns with the moving cause; standing still makes the movement of the cause the whole story.' }),
    R({ id: 'cause_follow', size: [0.25, 0.3], yaw: [70, 20], h: [0.3, 0.3], ease: 'glide', dur: [0.9, 1.6], follow: true, from: 'mine-salting shot down the tunnel; tsunami look hull->bow', why: 'The camera follows the moving cause to its effect, then settles on who watches: the viewer sees WHY things happen, not just that they did.' }),
  ],
  reveal: [
    R({ id: 'reveal_reflection', size: [0.3, 0.3], yaw: [30, 15], h: [0.1, 0.1], ease: 'settle', dur: [1, 2], trick: 'reflection', from: 'Rick mirror/water reflections (camtricks CT.mirrorTex)', why: 'Show the threat in a mirror, window or water first, then the real thing: a reveal without moving the subject.' }),
    R({ id: 'reveal_pull', size: [0.35, 0.18], yaw: [20, 30], h: [0.1, 0.8], ease: 'settle', dur: [1.0, 1.6], from: 'cashier PULL 46°, mirror-race; pulls run at half push speed', why: 'Pulling back reveals the stakes around the subject (the crowd, the wave, the empty desert); slower than a push so the new info lands.' }),
    R({ id: 'reveal_tilt_up', size: [0.25, 0.22], yaw: [20, 20], h: [-0.3, -0.2], lookDy: [-0.5, 0.6], ease: 'settle', dur: [1, 2], from: 'Rick TILT (feet -> face, face -> sky threat)', why: 'Starting low and tilting up delays the answer: first the clue (feet in water, a shadow), then what it means.' }),
    R({ id: 'reveal_orbit_rise', size: [0.45, 0.16], yaw: [24, -24], h: [0.55, 2.65], ease: 'glide', dur: [3, 5.4], from: 'tsunami p85 rising widening arc (R 1.7->6.3 m, h 0.55->2.65)', why: 'Arc + rise shows the subject from new sides while the world opens behind; moving round, never backwards, feels like discovery.' }),
  ],
  travel: [
    R({ id: 'travel_glide', size: [0.3, 0.3], yaw: [30, 30], h: [0.4, 0.4], ease: 'glide', dur: [0.8, 1.5], join: 'glide', from: 'Zack (0 hard cuts), tsunami B 5.35-7.05 s', why: 'One camera flies from subject to subject in one world, so geography is never lost; the look turns BEFORE the body moves (look leads).' }),
    R({ id: 'travel_through', size: [0.3, 0.6], yaw: [0, 0], ease: 'snap', dur: [0.6, 0.9], join: 'match', from: 'Rick porthole/door fly-throughs, camtricks zoomThrough', why: 'Push through a REAL object that exists in both places (lamp, window, pupil), same screen spot and size: a join, not a cover.' }),
    R({ id: 'travel_portal', size: [0.3, 0.5], yaw: [0, 0], h: [0.1, 0.1], ease: 'snap', dur: [0.8, 1.2], join: 'match', trick: 'portal', from: 'Rick door/porthole fly-throughs (camtricks CT.portal)', why: 'Fly through a real door or window into the next room: the doorway is the cut, so the viewer always knows where they went.' }),
    R({ id: 'travel_match_shape', size: [0.35, 0.35], yaw: [0, 0], ease: 'settle', dur: [0.6, 1], join: 'match', trick: 'matchShape', from: 'Rick pupil->lens, photo->poster (camtricks CT.matchPlace)', why: 'Two real objects with the same shape, same screen spot and size (coin -> moon): the eye stays put while the world changes.' }),
    R({ id: 'travel_cut', size: [0.3, 0.3], ease: 'settle', dur: [0, 0], join: 'cut', from: 'Rick between places (cut on the naming word)', why: 'A plain cut on the word that names the new place, and the new place opens on its sign. Max 2-3 per reel.' }),
  ],
  emotion: [
    R({ id: 'emotion_slow_push', size: [0.12, 0.17], yaw: [15, 10], h: [0.05, 0.0], ease: 'settle', dur: [2, 4], from: 'Zack slow face push, Rick creeps', why: 'A still face + a slow push = the viewer leans in; speed must stay at creep (~5°/s) or it turns into a gimmick.' }),
  ],
  impact: [
    R({ id: 'impact_truck', size: [0.3, 0.32], yaw: [60, 20], ease: 'snap', dur: [0.33, 0.4], hold: 0.8, from: 'TRUCK 59°/s median, gunshots/explosions', why: 'Fast camera ONLY when something hits on screen; the hold after it is what makes it feel heavy.' }),
  ],
  establish: [
    R({ id: 'establish_wide', size: [0.1, 0.14], yaw: [35, 28], h: [1.6, 1.2], ease: 'settle', dur: [1.5, 3], from: 'Rick place openers (SURE THING MINE sign), Timeless 1-2 places/reel', why: 'A new place opens wide on the thing that names it (sign, building, landmark) with the person already in it; a slow push says "this is where it happens".' }),
  ],
  threat: [
    R({ id: 'threat_wide', size: [0.07, 0.11], yaw: [25, 20], h: [1.2, 0.9], ease: 'settle', dur: [1.2, 2.5], mood: 'tension', from: 'Zack armored-car threat ladder (threat wide -> insert -> effect)', why: 'The danger is shown BIG next to the small person, so the viewer feels the stakes before anything happens.' }),
    R({ id: 'threat_low_hero', size: [0.28, 0.36], yaw: [20, 15], h: [-0.55, -0.45], ease: 'settle', dur: [1.2, 2.5], from: 'Rick low camera with leading lines; storm-oil', why: 'A low lens looking up makes the person face something bigger (or makes their decision feel strong); the sky/threat fills the top of the frame.' }),
  ],
  explain: [
    R({ id: 'explain_overhead', size: [0.25, 0.2], yaw: [0, 20], h: [6, 6.5], ease: 'settle', dur: [1.2, 2.5], trick: 'overhead', from: 'Rick overhead plans, Zack top-down beds', why: 'Top-down turns a situation into a map: who is where and which way things move, readable in one look.' }),
    R({ id: 'explain_cross_section', size: [0.4, 0.16], yaw: [90, 90], h: [0.2, 0.6], ease: 'settle', dur: [1.5, 3], trick: 'crossSection', from: 'Rick grave-box / mine cross-sections, camtricks crossSection', why: 'Cutting the world open shows what nobody can see (underground, inside a wall) in the same shot, so the mechanism is obvious.' }),
  ],
  dialogue: [
    R({ id: 'dialogue_two_shot', size: [0.3, 0.33], yaw: [70, 65], h: [0.05, 0.05], ease: 'settle', dur: [2, 6], from: 'Rick conflict two-shots up to 6 s', why: 'Both faces side by side: the viewer reads action and reaction at once; the camera barely creeps so acting leads.' }),
    R({ id: 'dialogue_ots', size: [0.3, 0.34], yaw: [160, 165], h: [0.15, 0.15], ease: 'settle', dur: [1, 3], needs: 'look', from: 'Zack over-shoulder POV from inside the car', why: 'Over the shoulder = we see what THEY see; the plan passes look = the thing they look at.' }),
  ],
  timejump: [
    R({ id: 'timejump_wide', size: [0.06, 0.05], yaw: [35, 40], h: [4, 6], ease: 'settle', dur: [2, 3], from: 'Zack wide exteriors, Rick sky/colour time changes', why: 'Small figures in a big place + a sky change tell time passed without words.' }),
  ],
  ending: [
    R({ id: 'ending_bookend_pull', size: [0.3, 0.1], yaw: [20, 35], h: [0.3, 2.5], ease: 'settle', dur: [2, 3], from: 'Zack bookends (last shot = first place/object)', why: 'Return to the opening object, then pull away: the story closes a loop and the viewer feels the change.' }),
  ],
};
const ALL = Object.values(RECIPES).flat(); const BYID = Object.fromEntries(ALL.map((r) => [r.id, r]));

// ---------------- pick: favour 👍 recipes, never repeat the last look (desert v5: "every beat looked the same")
function rnd(seed) { let a = (seed * 2654435761) >>> 0; return () => { a = (a + 0x6D2B79F5) >>> 0; let t = Math.imul(a ^ (a >>> 15), 1 | a); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; }  // mulberry32
function bucket(r) { return [Math.round(r.yaw[1] / 40), r.size[1] < 0.15 ? 0 : r.size[1] < 0.35 ? 1 : 2, r.h[1] > 1 ? 2 : r.h[1] < -0.2 ? 0 : 1, r.ease]; }
function differs(a, b) { if (!a || !b) return 9; const x = bucket(a), y = bucket(b); return x.filter((v, i) => v !== y[i]).length; }
function pick(type, ctx = {}) {
  let list = RECIPES[type]; if (!list) throw new Error('camkit: unknown beat type ' + type); if (ctx.moving && list.some((c) => c.ease === 'glide')) list = list.filter((c) => c.ease === 'glide');
  const scores = ctx.scores || {}, prev = ctx.prev ? BYID[ctx.prev] || ctx.prev : null, used = ctx.used || [], r = rnd(ctx.seed || 7);
  const w = list.map((c) => { const s = scores[c.id] || { up: 0, down: 0 }; let v = (s.up + 1) / (s.up + s.down + 2);
    if (prev && differs(c, prev) < 2) v *= 0.15; if (ctx.moving && c.ease !== 'glide') v *= 0.1; /* a racing subject needs a camera that travels with it */ if (used.includes(c.id)) v *= 0.6; if (ctx.mood && PACE.mood[ctx.mood] && PACE.mood[ctx.mood].moves.includes(c.ease)) v *= 1.3; return v; });
  let x = r() * w.reduce((a, b) => a + b, 0); for (let i = 0; i < list.length; i++) { x -= w[i]; if (x <= 0) return list[i]; } return list[list.length - 1]; }

// ---------------- shot -> camera position (relative to subject, like desert SHOT(): direction, size %, height, screen x)
const VFOV = 50; const TAN = Math.tan((VFOV / 2) * D2R);
function distFor(hMeters, size) { return hMeters / (Math.max(0.02, size) * 2 * TAN); }
function camFor(subj, yawDeg, size, h) { // subj: {p:[x,y,z] centre, h: height m, face:[fx,fz] facing}
  const f = subj.face || [0, 1], a0 = Math.atan2(f[0], f[1]) + yawDeg * D2R, d = distFor(subj.h, size);
  return [subj.p[0] + Math.sin(a0) * d, subj.p[1] + h, subj.p[2] + Math.cos(a0) * d]; }

// ---------------- keys for one beat (time spacing makes the ease shape through the monotone cubic)
const EASE = { snap: [[0.35, 0.72]], settle: [[0.5, 0.5]], glide: [[0.5, 0.5]] };
// glide joins INHERIT the camera's current bearing/size/height (tsunami: one path that keeps travelling); the recipe only sets where it lands,
// and the orbit sweep is capped (tsunami arc ~10°/s, Rick creep 5.6°/s; fast sweeps only on impact) so the camera never jumps round a new subject.
const SWEEP = { impact: 60, travel: 35, def: 25 };
const TYPES = ['hook', 'establish', 'insert', 'reaction', 'cause', 'reveal', 'travel', 'emotion', 'impact', 'threat', 'explain', 'dialogue', 'timejump', 'ending'];
function startFrom(prevPos, subj) { const f = subj.face || [0, 1], dx = prevPos[0] - subj.p[0], dz = prevPos[2] - subj.p[2], d = Math.hypot(dx, prevPos[1] - subj.p[1], dz);
  let yaw = (Math.atan2(dx, dz) - Math.atan2(f[0], f[1])) / D2R; yaw = ((yaw + 540) % 360) - 180; return { yaw, size: clamp(subj.h / (d * 2 * TAN), 0.02, 0.9), h: prevPos[1] - subj.p[1] }; }
const T1d = (b) => b.t1 - b.t0;
function beatKeys(beat, rec, from) {
  if (from) { const cap = (SWEEP[beat.type] || SWEEP.def) * Math.max(0.3, beat.t1 - beat.t0); let y1 = rec.yaw[1]; while (y1 - from.yaw > 180) y1 -= 360; while (from.yaw - y1 > 180) y1 += 360;
    rec = Object.assign({}, rec, { yaw: [from.yaw, from.yaw + clamp(y1 - from.yaw, -cap, cap)], size: [from.size, rec.size[1]], h: [from.h, rec.h[1]] }); }
  // Rick: frames settle after a move and are still ~37 % of the time (kit v1: 10 %): non-glide beats >= 1 s hold 35 % of their length (0.5-1.2 s)
  const autoHold = !rec.hold && rec.ease !== 'glide' && T1d(beat) >= 1.0 ? clamp(T1d(beat) * 0.35, 0.5, 1.2) : 0;
  const T0 = beat.t0, T1 = beat.t1, hold = Math.min(rec.hold || autoHold, Math.max(0, (T1 - T0) * 0.5)), Tm = T1 - hold, s = beat.subject, e = beat.subjectEnd || s;
  // speed caps from the refs: push <= 1.5x Rick (60 %/s of subject size; dives 100 %/s), pull <= 30 %/s; impacts are fast in TURN, not in zoom
  { const md = Math.max(0.3, Tm - T0), s0 = rec.size[0], s1 = rec.size[1];
    const hi = s0 * (1 + (rec.dive ? 1.0 : 0.6) * md), lo = s0 / (1 + 0.3 * md); if (s1 > hi || s1 < lo) rec = Object.assign({}, rec, { size: [s0, clamp(s1, lo, hi)] }); }
  const at = (u) => { const uu = u; const ss = { p: s.p.map((v, i) => lerp(v, e.p[i], u)), h: lerp(s.h, e.h, u), face: e.face || s.face };
    if (rec.fixed) { const s0 = { p: s.p, h: s.h, face: s.face }; return camFor(s0, rec.yaw[0], rec.size[0], rec.h[0]); } return camFor(ss, lerp(rec.yaw[0], rec.yaw[1], u), lerp(rec.size[0], rec.size[1], u), lerp(rec.h[0], rec.h[1], u)); };
  const k = [[T0, ...at(0)]]; for (const [ft, fp] of EASE[rec.ease] || EASE.settle) k.push([lerp(T0, Tm, ft), ...at(fp)]);
  k.push([Tm, ...at(1)]); if (hold > 0.05) { const p = at(1); k.push([T1, p[0] + (p[0] - k[k.length - 2][1]) * 0.02, p[1], p[2] + (p[2] - k[k.length - 2][3]) * 0.02]); } // hold = slow creep, never dead
  return k; }

// ---------------- monotone cubic (copied from tsunami p86 pchip: never overshoots, never reverses; m0 > 0 = already moving at frame 0)
function pchip(keys, col, m0 = 0.85) { const n = keys.length, x = keys.map((k) => k[0]), y = keys.map((k) => k[col]), h = [], d = [], m = new Array(n).fill(0);
  if (n === 1) return () => y[0];
  for (let i = 0; i < n - 1; i++) { h.push(Math.max(1e-4, x[i + 1] - x[i])); d.push((y[i + 1] - y[i]) / h[i]); }
  for (let i = 1; i < n - 1; i++) { if (d[i - 1] * d[i] <= 0) m[i] = 0; else { const w1 = 2 * h[i] + h[i - 1], w2 = h[i] + 2 * h[i - 1]; m[i] = (w1 + w2) / (w1 / d[i - 1] + w2 / d[i]); } }
  m[0] = d[0] * m0; m[n - 1] = 0;
  return (t) => { t = clamp(t, x[0], x[n - 1]); let i = 0; while (i < n - 2 && t > x[i + 1]) i++; const s = (t - x[i]) / h[i], s2 = s * s, s3 = s2 * s;
    return (2 * s3 - 3 * s2 + 1) * y[i] + (s3 - 2 * s2 + s) * h[i] * m[i] + (-2 * s3 + 3 * s2) * y[i + 1] + (s3 - s2) * h[i] * m[i + 1]; }; }

// ---------------- build: plan beats -> camera(t) = {pos, look, fov, cut}
// plan = [{t0, t1, type, recipe?(id), mood?, subject:{p,h,face}, subjectEnd?, look?:[x,y,z] (default subject centre), word?}]
// Glide joins share one path (tsunami); 'cut' joins start a new path segment. Look blends between beat targets over 0.6 s, then gaussian-smoothed ±0.12 s.
function build(plan, opt = {}) {
  const scores = opt.scores || {}; let prev = null; const used = [];
  const beats = plan.map((b, i) => { const mv = b.subjectEnd ? Math.hypot(...b.subjectEnd.p.map((v, j) => v - b.subject.p[j])) / Math.max(0.1, b.t1 - b.t0) > 1.5 : false;
    const rec = b.recipe ? BYID[b.recipe] : pick(b.type, { scores, prev, used, seed: (opt.seed || 7) + i * 31, mood: b.mood, moving: mv });
    prev = rec.id; used.push(rec.id); return Object.assign({}, b, { rec }); });
  // Rick: between places = a plain cut. If the camera would have to jump >3x in subject size (or swing >100°) to reach the new beat, that join becomes a cut
  // (max opt.maxCuts, default 3 = person's rule); otherwise the camera keeps travelling (tsunami).
  const maxCuts = opt.maxCuts == null ? 3 : opt.maxCuts; let nCuts = beats.filter((b, i) => i > 0 && b.rec.join === 'cut').length;
  const jumps = [];
  for (let i = 1; i < beats.length; i++) { const b = beats[i], a = beats[i - 1]; if (b.rec.join === 'cut') continue;
    const pa = camFor(a.subjectEnd || a.subject, a.rec.yaw[1], a.rec.size[1], a.rec.h[1]), f = startFrom(pa, b.subject), ratio = b.rec.size[1] / f.size;
    const ea = a.subjectEnd || a.subject, da = norm(ea.p.map((v, k) => v - pa[k])), db = norm(b.subject.p.map((v, k) => v - pa[k])), turn = Math.acos(clamp(da[0] * db[0] + da[1] * db[1] + da[2] * db[2], -1, 1)) / D2R;
    b.joinTurn = turn; const score = Math.max(Math.abs(Math.log(ratio)) / Math.log(3), Math.abs(f.yaw - b.rec.yaw[1]) / 100, turn / 90); if (score > 1) jumps.push([score, b]); }
  jumps.sort((x, y) => y[0] - x[0]).forEach(([, b]) => { if (nCuts < maxCuts) { b.cutJoin = true; nCuts++; } });   // biggest jumps get the cuts
  const segs = []; let cur = [];
  beats.forEach((b, i) => { if (i > 0 && (b.rec.join === 'cut' || b.cutJoin)) { segs.push(cur); cur = []; } cur.push(b); }); segs.push(cur);
  const paths = segs.map((sg) => { let keys = []; sg.forEach((b, j) => { const from = j > 0 && keys.length ? startFrom(keys[keys.length - 1].slice(1), b.subject) : null; const k = beatKeys(b, b.rec, from); if (keys.length && Math.abs(keys[keys.length - 1][0] - k[0][0]) < 0.08) k.shift(); keys = keys.concat(k); });
    keys.sort((a, b) => a[0] - b[0]); const m0 = sg[0] === beats[0] ? 0.85 : 0.5; return { t0: sg[0].t0, X: pchip(keys, 1, m0), Y: pchip(keys, 2, m0), Z: pchip(keys, 3, m0), keys }; });
  const lookOf = (b, t) => { if (b.look) return b.look; const u = clamp((t - b.t0) / Math.max(0.01, b.t1 - b.t0)), e = b.subjectEnd || b.subject, s = b.subject;
    const p = s.p.map((v, i) => lerp(v, e.p[i], u)), hh = lerp(s.h, e.h, u), ld = b.rec.lookDy ? lerp(b.rec.lookDy[0], b.rec.lookDy[1], sm(u)) : (0.5 - b.rec.sy) * 0.6;
    return [p[0], p[1] + hh * ld, p[2]]; };
  const BL = opt.lookBlend || 0.9;   // tsunami blends subject->subject over 0.5-1.0 s: the look LEADS the move
  const rawLook = (t) => { let L = lookOf(beats[0], t).slice(); for (let i = 1; i < beats.length; i++) { const b = beats[i];
      const bl = clamp((b.joinTurn || 0) / 55, BL, 2.4);   // big look swings get a longer blend: keeps turns under ~90°/s without a cut
      const pre = beats[i - 1].rec.ease === 'glide' ? bl * 0.6 : 0.1;   // after a held frame the look waits (Rick: hold still, then move); after a glide it leads (tsunami)
      const w = (b.rec.join === 'cut' || b.cutJoin) ? (t >= b.t0 ? 1 : 0) : sm((t - (b.t0 - pre)) / bl); const n = lookOf(b, t); L = L.map((v, j) => lerp(v, n[j], w)); } return L; };
  const lookAt = (t) => { const acc = [0, 0, 0]; let ws = 0; for (let j = -6; j <= 6; j++) { const tt = t + j * 0.02; const segIdx = segOf(tt); if (segIdx !== segOf(t)) continue; const w = Math.exp(-(j * j) / 18), L = rawLook(tt); for (let k = 0; k < 3; k++) acc[k] += L[k] * w; ws += w; } return acc.map((v) => v / ws); };
  function segOf(t) { let s = 0; for (let i = 0; i < paths.length; i++) if (t >= paths[i].t0) s = i; return s; }
  const ground = opt.ground || (() => 0), clear = opt.clearance || 0.12;   // never under the floor (scene passes its groundH)
  function at(t) { const si = segOf(t), P = paths[si], x = P.X(t), z = P.Z(t); return { pos: [x, Math.max(P.Y(t), ground(x, z) + clear), z], look: lookAt(t), fov: VFOV, seg: si, cut: si > 0 && Math.abs(t - P.t0) < 1e-3 }; }
  return { at, beats, paths, recipes: beats.map((b) => b.rec.id) }; }

// ---------------- checks on numbers only (no render): run before any stills
function check(cam, plan, opt = {}) {
  const T0 = plan[0].t0, T1 = plan[plan.length - 1].t1, dt = 1 / 30, out = { fails: [], warns: [] }; let prev = null, prevL = null, hist = [], moving = 0, still = 0, maxDeg = 0, reversals = 0, lastV = null;
  for (let t = T0; t <= T1; t += dt) { const c = cam.at(t); if (prev && c.seg === prev.seg) { const v = c.pos.map((x, i) => x - prev.pos[i]), sp = Math.hypot(...v) / dt;
      const a = norm(c.look.map((x, i) => x - c.pos[i])), b = norm(prevL), deg = Math.acos(clamp(a[0] * b[0] + a[1] * b[1] + a[2] * b[2], -1, 1)) / D2R / dt;
      hist.push(a); const o6 = hist.length > 6 ? hist[hist.length - 7] : null; const deg02 = o6 ? Math.acos(clamp(a[0] * o6[0] + a[1] * o6[1] + a[2] * o6[2], -1, 1)) / D2R / (6 * dt) : 0;
      maxDeg = Math.max(maxDeg, deg02); if (deg < 2 && sp < 0.15) still++; else moving++;
      if (lastV && sp > 0.3 && Math.hypot(...lastV) / dt > 0.3 && v[0] * lastV[0] + v[1] * lastV[1] + v[2] * lastV[2] < 0) reversals++; lastV = v;
      const beat = plan.find((b) => t >= b.t0 && t < b.t1); const fast = beat && (beat.type === 'impact' || beat.type === 'travel');
      if (deg02 > 90 && !fast) out.fails.push(`t=${t.toFixed(2)} turn ${deg02.toFixed(0)}°/s (0.2 s avg) > 90°/s outside impact/travel (Ex-Boss whip)`); }
    if (prev && c.seg !== prev.seg) hist = []; prev = c; prevL = c.look.map((x, i) => x - c.pos[i]); }
  const cuts = cam.paths.length - 1; if (cuts > 3) out.fails.push(`${cuts} cuts > 3`);
  if (reversals > 2) out.warns.push(`${reversals} direction reversals (tsunami path never reverses)`);
  const holdShare = still / Math.max(1, still + moving); if (holdShare > 0.6) out.warns.push(`camera still ${Math.round(holdShare * 100)} % (> 60 %: desert v5 "static camera")`);
  for (let i = 1; i < cam.beats.length; i++) if (differs(cam.beats[i].rec, cam.beats[i - 1].rec) < 2 && !plan[i].recipe && cam.beats[i].rec.join !== 'cut' && cam.beats[i - 1].rec.join !== 'cut') out.warns.push(`beats ${i - 1}->${i} look alike (${cam.beats[i - 1].rec.id} -> ${cam.beats[i].rec.id})`);
  plan.forEach((b) => { const d = b.t1 - b.t0, H = PACE.holds; if (b.type === 'insert' && d < H.insert[0]) out.fails.push(`insert at ${b.t0} only ${d.toFixed(2)} s (< 0.5)`); if (b.type === 'reaction' && d < H.reaction) out.fails.push(`reaction at ${b.t0} only ${d.toFixed(2)} s (< 0.7)`); });
  const changes = plan.length / Math.max(0.1, T1 - T0) * 10; if (changes < 3) out.warns.push(`${changes.toFixed(1)} picture changes / 10 s (refs ~5)`);
  out.stats = { cuts, holdSharePct: Math.round(holdShare * 100), maxTurnDegPerS: Math.round(maxDeg), reversals, pictureChangesPer10s: +changes.toFixed(1), recipes: cam.recipes };
  out.pass = out.fails.length === 0; return out; }
function norm(v) { const l = Math.hypot(...v) || 1; return v.map((x) => x / l); }

// ---------------- generate-and-test: try look blends x seeds until check() PASSES (the app calls this, never build() raw)
function auto(plan, opt = {}, depth = 0) { let best = null;
  for (const lb of [0.9, 1.2, 1.5]) for (let k = 0; k < 6; k++) { const o = Object.assign({}, opt, { lookBlend: lb, seed: (opt.seed || 7) + k * 101 }); const cam = build(plan, o), res = check(cam, plan);
    if (res.pass) return { cam, res, tries: k + 1, lookBlend: lb, plan }; if (!best || res.fails.length < best.res.fails.length) best = { cam, res, tries: k + 1, lookBlend: lb, plan }; }
  // still too fast somewhere = the next subject is off to the side/behind and no cut is left: give the camera a flight (Zack/tsunami travel)
  // by turning the last 45 % of the beat before into a travel_glide beat aimed at the next subject. Repeats up to 4 times.
  const m = best.res.fails.map((f) => /t=([\d.]+)/.exec(f)).find(Boolean); if (!m || depth >= 4) return best;
  const t = +m[1], j = plan.findIndex((b) => t >= b.t0 && t < b.t1), nxt = plan[j + 1] && t > plan[j].t0 + (plan[j].t1 - plan[j].t0) * 0.4 ? j + 1 : j; if (nxt < 1) return best;
  const a = plan[nxt - 1], b = plan[nxt]; if (a.type === 'travel' || a.t1 - a.t0 < 1.0) return best;
  const cutT = a.t1 - (a.t1 - a.t0) * 0.45, np = plan.slice(0, nxt - 1).concat([Object.assign({}, a, { t1: cutT }), { t0: cutT, t1: a.t1, type: 'travel', recipe: 'travel_glide', subject: b.subject, auto: true }], plan.slice(nxt));
  const again = auto(np, opt, depth + 1); return again.res.fails.length < best.res.fails.length ? again : best; }

// ---------------- feedback (app loop): vote(scores, id, +1|-1) -> updated scores object (save to camkit_scores.json)
function vote(scores, id, v) { const s = scores[id] || (scores[id] = { up: 0, down: 0 }); if (v > 0) s.up++; else s.down++; return scores; }

const CAMKIT = { TYPES, REF, PACE, RECIPES, BYID, VFOV, pick, build, check, auto, vote, camFor, distFor, pchip, differs };
if (typeof module !== 'undefined' && module.exports) module.exports = CAMKIT; else root.CAMKIT = CAMKIT;
})(typeof window !== 'undefined' ? window : globalThis);
