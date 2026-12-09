// REFERENCE PACK (2026-12-08): Rick + Zack + Timeless frames (1 fps, first 60 s, 934 frames) sorted by shot type with measured numbers.
// PRIVATE: these frames belong to their creators. Never publish this folder on a public host (keep it on the phone / private build).
// Data: refpack/frames.json [{ref,t,img,type,heads:[[h,x,y]],n_heads,bright,colorful,hues,motion}], refpack/targets.json {type:{n,share,bright,colorful,hues,motion,headH,headX,headY: [p25,p50,p75]}}.
// Use: REFPACK.load() once; REFPACK.match(type, headH) -> 4 nearest ref frames (pair them with our frame for Gemini);
//      REFPACK.measure(canvas) -> our numbers; REFPACK.check(type, ours) -> [{what, ours, target, fix}] with the kit knob to turn.
(function (root) {
  const RP = { T: null, F: null };
  RP.load = async (base = 'refpack/') => { RP.T = await (await fetch(base + 'targets.json')).json(); try { RP.X = await (await fetch(base + 'targets_extra.json')).json(); } catch (e) { RP.X = null; } RP.F = await (await fetch(base + 'frames.json')).json(); RP.base = base; return RP; };
  RP.match = (type, headH, k = 4) => RP.F.filter((f) => f.type === type).map((f) => ({ f, d: Math.abs(((f.heads[0] || [0])[0]) - (headH || 0)) })).sort((a, b) => a.d - b.d).slice(0, k).map((x) => Object.assign({ url: RP.base + x.f.img }, x.f));
  RP.measure = (cv, heads = []) => { const s = document.createElement('canvas'); s.width = 180; s.height = 320; const g = s.getContext('2d'); g.drawImage(cv, 0, 0, 180, 320);
    const d = g.getImageData(0, 0, 180, 320).data; let L = 0, rgM = 0, ybM = 0, rgS = 0, ybS = 0, n = d.length / 4; const hb = new Array(12).fill(0); let hn = 0;
    for (let i = 0; i < d.length; i += 4) { const r = d[i], gg = d[i + 1], b = d[i + 2]; L += (r + gg + b) / 3; const rg = r - gg, yb = 0.5 * (r + gg) - b; rgM += rg; ybM += yb; rgS += rg * rg; ybS += yb * yb;
      const mx = Math.max(r, gg, b), mn = Math.min(r, gg, b); if (mx > 60 && (mx - mn) / Math.max(mx, 1) > 0.27) { let h = mx === r ? (gg - b) / (mx - mn) : mx === gg ? 2 + (b - r) / (mx - mn) : 4 + (r - gg) / (mx - mn); h = ((h * 60) + 360) % 360; hb[Math.floor(h / 30)]++; hn++; } }
    rgM /= n; ybM /= n; const sd = Math.hypot(Math.sqrt(rgS / n - rgM * rgM), Math.sqrt(ybS / n - ybM * ybM));
    return { bright: L / n / 255, colorful: sd + 0.3 * Math.hypot(rgM, ybM), hues: hn > 50 ? hb.filter((c) => c / hn > 0.04).length : 0, heads }; };   // heads: [[h,x,y]] from the scene (projected card heads), not detected
  RP.check = (type, o) => { const t = RP.T[type]; if (!t) return []; const out = [], add = (what, v, r, fix) => { if (v < r[0] * 0.92 || v > r[2] * 1.08) out.push({ what, ours: +v.toFixed(3), target: r, fix }); };
    add('brightness', o.bright, t.bright, 'raise hemi/lamps or grade bri (too dark) / lower (too bright)');
    add('colour variety', o.colorful, t.colorful, 'add complementary accents in props, signs, costumes');
    if (o.hues < t.hues[0]) out.push({ what: 'hue families', ours: o.hues, target: t.hues, fix: 'need >= ' + t.hues[0] + ' distinct hues: recolour a prop/sign/costume' });
    if (t.headH && o.heads && o.heads[0]) { const [h, x, y] = o.heads[0]; add('head size', h, t.headH, 'STAGE.frame headH (camera distance)'); add('head height in frame', y, t.headY, 'STAGE.frame y'); add('head left/right', x, [Math.min(t.headX[0], 0.3), 0.5, Math.max(t.headX[2], 0.7)], 'STAGE.frame x'); }
    if (RP.X && o.ink !== undefined) add('dark lines', o.ink, RP.X.ink, 'raise grade contrast (deep shadows) + ink width');
    if (o.motion !== undefined) add('motion', o.motion, t.motion, 'more camera drift/orbit + character sway, eye darts, reactors');
    return out; };
  RP.TYPES = { CU: 'close-up punch/reaction', MCU: 'reaction / talking face', two_MCU: 'two faces close', MS: 'job action, body cut by set', two_MS: 'two-shot / talker + listener', WS: 'place + small character', insert_or_place: 'object insert, establishing place, or characters the head detector missed (hats, dark, Zack style)' };
  root.REFPACK = RP; if (typeof module !== 'undefined') module.exports = RP;
})(typeof window !== 'undefined' ? window : globalThis);
