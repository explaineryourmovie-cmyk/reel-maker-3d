// Camera smoothness gate (generic): needs window.camPath(t) -> [shot, px,py,pz, lx,ly,lz, fov] in the scene page.
// usage: NODE_PATH=.../node_modules node cam_smooth.cjs URL frames [fps=30] [out.json]
// Reports per-frame acceleration of camera position (m/s^2) and look-direction (deg/s^2) inside each shot; spikes = jerks.
const {chromium} = require('playwright-core'); const fs = require('fs');
const [,, url, N, fpsS, out] = process.argv; const fps = +(fpsS || 30);
(async () => { const b = await chromium.launch({executablePath: process.env.CHROME || '/opt/pw-browsers/chromium', args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader']});
  const p = await b.newPage({viewport: {width: 300, height: 540}}); p.on('pageerror', e => console.log('ERR', e.message));
  await p.goto(url); await p.waitForFunction('window.ready === true', null, {timeout: 120000});
  const C = await p.evaluate(([n, fps]) => { const r = []; for (let f = 0; f < n; f++) r.push(window.camPath(f / fps)); return r; }, [+N, fps]); await b.close();
  const dir = c => { const d = [c[4] - c[1], c[5] - c[2], c[6] - c[3]]; const l = Math.hypot(...d); return d.map(v => v / l); };
  const ang = (a, b) => Math.acos(Math.min(1, a[0] * b[0] + a[1] * b[1] + a[2] * b[2])) * 180 / Math.PI;
  const rows = [];
  for (let f = 1; f < C.length - 1; f++) { const [a, m, c] = [C[f - 1], C[f], C[f + 1]]; if (a[0] !== m[0] || m[0] !== c[0]) continue;
    const acc = Math.hypot(a[1] - 2 * m[1] + c[1], a[2] - 2 * m[2] + c[2], a[3] - 2 * m[3] + c[3]) * fps * fps;
    const da = dir(a), dm = dir(m), dc = dir(c); const w1 = ang(da, dm), w2 = ang(dm, dc); const aacc = Math.abs(w2 - w1) * fps * fps;
    const fa = Math.abs(a[7] - 2 * m[7] + c[7]) * fps * fps; rows.push({f, t: +(f / fps).toFixed(2), shot: m[0], acc: +acc.toFixed(2), aacc: +aacc.toFixed(1), facc: +fa.toFixed(1)}); }
  const bad = rows.filter(r => r.acc > 6 || r.aacc > 400 || r.facc > 60);
  console.log('frames', rows.length, 'jerk frames', bad.length, '| worst pos', Math.max(...rows.map(r => r.acc)).toFixed(1), 'm/s2 | worst turn', Math.max(...rows.map(r => r.aacc)).toFixed(0), 'deg/s2');
  const byT = {}; bad.forEach(r => { const k = Math.floor(r.t); byT[k] = (byT[k] || 0) + 1; }); console.log('jerks per second:', JSON.stringify(byT));
  if (out) fs.writeFileSync(out, JSON.stringify({rows, C}));
  console.log(bad.length ? 'FAIL' : 'PASS'); })();
