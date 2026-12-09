// LEARN KIT (2026-12-08): makes the app stronger with every video.
// 1) AUTO-TUNE: after a shot renders, REFPACK.check() compares it with the matching Rick/Zack shot type; each miss turns ONE knob a step toward the ref range,
//    re-render, up to maxRounds. Knob changes that end inside range are kept as the new default for that shot type.
// 2) NOTES: the person types what's wrong ("customer blocks him", "too dark"); the note -> knob patch (offline keyword rules here; Gemini JSON patch when hosted),
//    shown before/after; a thumbs-up stores {type, when, patch} as a RULE applied to every future shot of that type.
// 3) EXPORT: LEARN.export() gives all rules + tuned defaults as JSON to send back to Claude, who folds the good ones into the kits for everyone.
(function (root) {
  const KEY = 'learnkit_v1', L = { rules: [], defaults: {} };
  L.load = () => { try { Object.assign(L, JSON.parse(localStorage.getItem(KEY) || '{}')); } catch (e) {} return L; };
  L.save = () => { try { localStorage.setItem(KEY, JSON.stringify({ rules: L.rules, defaults: L.defaults })); } catch (e) {} };
  // knobs a shot exposes: { bri, hemi, rsat, con, inkw, headH, x, y, bear, drift, custSide, ... } ; step sizes + limits
  L.KNOBS = { bri: [0.03, -0.2, 0.3], hemi: [0.3, 0.5, 4], rsat: [0.08, -0.5, 0.4], con: [0.06, 0, 0.6], inkw: [0.6, 1, 7], headH: [0.015, 0.03, 0.3], x: [0.04, 0.25, 0.75], y: [0.03, 0.35, 0.55], drift: [0.02, 0, 0.2], custSide: [0.2, -1.6, 1.6] };
  const step = (k, v, dir) => { const [s, lo, hi] = L.KNOBS[k]; return Math.min(hi, Math.max(lo, (v ?? 0) + dir * s)); };
  // REFPACK miss -> which knob, which way
  L.fromMiss = (miss, knobs) => { const lo = miss.ours < miss.target[0], d = lo ? 1 : -1, P = {};
    switch (miss.what) { case 'brightness': P.bri = step('bri', knobs.bri, d); break; case 'colour variety': P.rsat = step('rsat', knobs.rsat, d); break;
      case 'dark lines': P.con = step('con', knobs.con, d); break; case 'head size': P.headH = step('headH', knobs.headH, d); break;
      case 'head height in frame': P.y = step('y', knobs.y, d); break; case 'head left/right': P.x = step('x', knobs.x, d); break; case 'motion': P.drift = step('drift', knobs.drift, d); break; }
    return P; };
  // offline note rules (Gemini replaces this when the app is hosted with a key)
  L.NOTE_RULES = [[/block|in front|cover/i, (k) => ({ custSide: step('custSide', k.custSide ?? -0.95, -1) })], [/dark|dim/i, (k) => ({ bri: step('bri', k.bri, 1) })], [/bright|washed/i, (k) => ({ bri: step('bri', k.bri, -1) })],
    [/bigger|closer|small face|too far/i, (k) => ({ headH: step('headH', k.headH, 1) })], [/smaller|too close|zoom out/i, (k) => ({ headH: step('headH', k.headH, -1) })], [/cartoon|saturat|colou?rful/i, (k) => ({ rsat: step('rsat', k.rsat, -1) })],
    [/flat|no depth|outline|ink/i, (k) => ({ con: step('con', k.con, 1), inkw: step('inkw', k.inkw, 1) })], [/dead|static|still|boring/i, (k) => ({ drift: step('drift', k.drift, 1) })]];
  L.note = (text, knobs) => { for (const [re, f] of L.NOTE_RULES) if (re.test(text)) return f(knobs || {}); return null; };
  L.accept = (type, patch, why) => { L.rules.push({ type, patch, why, at: Date.now() }); L.defaults[type] = Object.assign({}, L.defaults[type], patch); L.save(); };
  L.apply = (type, knobs) => Object.assign({}, knobs, L.defaults[type] || {});
  // auto-tune: render(knobs) -> canvas ; measure(canvas) -> numbers ; REFPACK.check(type, numbers) -> misses
  L.autoTune = async (type, knobs, render, measure, maxRounds = 3) => { let k = L.apply(type, knobs), log = [];
    for (let r = 0; r < maxRounds; r++) { const cv = await render(k), miss = root.REFPACK.check(type, measure(cv)); log.push({ round: r, miss: miss.map((m) => m.what) }); if (!miss.length) break;
      Object.assign(k, ...miss.map((m) => L.fromMiss(m, k))); }
    return { knobs: k, log }; };
  L.export = () => JSON.stringify({ rules: L.rules, defaults: L.defaults }, null, 1);
  root.LEARN = L.load(); if (typeof module !== 'undefined') module.exports = L;
})(typeof window !== 'undefined' ? window : globalThis);
