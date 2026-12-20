// usage: node export.mjs outDir t0 t1 [fps=30]  -> outDir/fNNNNN.bin (float32 rows of 22: kind,cat,mat16,rgb) + fNNNNN.json (camera, shot)
import {chromium} from 'playwright-core'; import fs from 'fs';
const [,, out, a, b, fpsS] = process.argv; const fps = +(fpsS || 30); fs.mkdirSync(out, {recursive: true});
const br = await chromium.launch({executablePath: process.env.CHROME || '/usr/bin/google-chrome', args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist']});
const p = await br.newPage({viewport: {width: 300, height: 540}});
p.on('pageerror', e => console.log('PAGEERR', e.message));
await p.goto(`http://127.0.0.1:${process.env.PORT || 8765}/web/index.html?w=120`); await p.waitForFunction('window.ready === true', null, {timeout: 120000});
for (let f = +a; f <= +b; f++) { const r = await p.evaluate(t => window.exportAt(t), f / fps); const nm = `${out}/f${String(f).padStart(5, '0')}`;
  fs.writeFileSync(nm + '.bin', Buffer.from(r.data, 'base64')); delete r.data; fs.writeFileSync(nm + '.json', JSON.stringify(r)); }
await br.close();
