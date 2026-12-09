// render.js — cloud renderer: story -> MP4 (same app, same look; runs in GitHub Actions or any Linux box with Chrome + ffmpeg)
// usage: node render/render.js "<story>" out.mp4 [voice.mp3|''] [music.mp3|''] [quality best|good]
const { chromium } = require('playwright-core'); const { spawn } = require('child_process'); const fs = require('fs'); const path = require('path');
const fetchProps = require('./fetch_props');   // poly 2026-12-12: Poly Pizza gap-filler (never throws; skips quietly without POLY_KEY)
const [story, out = 'reel.mp4', voice = '', music = '', q = 'best'] = process.argv.slice(2);
const PORT = +(process.env.PORT || 8790), FPS = 30, CHROME = process.env.CHROME || '/usr/bin/google-chrome';
(async () => {
  if (!story) throw new Error('no story');
  const srv = spawn('python3', ['-m', 'http.server', String(PORT)], { cwd: path.join(__dirname, '..'), stdio: 'ignore' }); await new Promise((r) => setTimeout(r, 1500));
  const b = await chromium.launch({ executablePath: CHROME, args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--autoplay-policy=no-user-gesture-required'] });
  const p = await b.newPage({ viewport: { width: 500, height: 900 } }); p.on('pageerror', (e) => console.log('page error:', e.message));
  await p.addInitScript(([q, k]) => { localStorage.clear(); localStorage.setItem('reel_q', q); if (k) localStorage.setItem('gem_key', k); }, [q, process.env.GEMINI_KEY || '']);
  await p.goto(`http://127.0.0.1:${PORT}/index.html`); await p.waitForFunction(() => window.STUDIO && localStorage.getItem('boot_done') === '1', null, { timeout: 3600000 }); console.log('app ready');
  const tick = setInterval(async () => { try { console.log('…', await p.evaluate(() => document.getElementById('msg').textContent)); } catch (e) {} }, 60000);
  if (voice && !fs.existsSync(voice)) console.log('VOICE FILE NOT FOUND:', voice, '(check the exact file name in the repo)');
  const note = async (id) => p.evaluate((id) => document.getElementById(id).textContent, id);
  if (voice && fs.existsSync(voice)) { const n0 = await note('voNote'); await p.setInputFiles('#voFile', voice); await p.waitForFunction(([id, n0]) => document.getElementById(id).textContent !== n0, ['voNote', n0], { timeout: 120000 }); console.log(await note('voNote')); }
  if (music && fs.existsSync(music)) { const n0 = await note('muNote'); await p.setInputFiles('#muFile', music); await p.waitForFunction(([id, n0]) => document.getElementById(id).textContent !== n0, ['muNote', n0], { timeout: 120000 }); console.log(await note('muNote')); }
  await p.evaluate((s) => { document.getElementById('story').value = s; }, story);
  await p.evaluate(() => { window.__T0 = STUDIO.T; document.getElementById('planAi').click(); });
  await p.waitForFunction(() => STUDIO.T && STUDIO.T !== window.__T0 && !document.querySelector('button[data-busy][disabled]'), null, { timeout: 3600000 });
  const dur = await p.evaluate(() => STUDIO.T.dur); console.log(await p.evaluate(() => document.getElementById('planSrc').textContent + ' | ' + document.getElementById('msg').textContent)); console.log('planned', dur.toFixed(1), 's,', await p.evaluate(() => STUDIO.T.beats.length), 'shots');
  const bl = await p.evaluate(() => (STUDIO.T ? STUDIO.T.beats : []).map((b, i) => { const pb = (STUDIO.P && STUDIO.P.beats || [])[i] || {};
    return `beat ${i + 1}: ${b.t0.toFixed(1)}-${b.t1.toFixed(1)}s time=${pb.time || '-'} scene=${pb.scene || '-'} hero=${pb.hero || '-'} action=${pb.action || '-'} camTarget=${pb.camTarget || '-'}`; }));
  bl.forEach((l) => console.log(l));
  // poly 2026-12-12: kit misses (STUDIO.missing = hero/object words PROPGEN has no ref for) -> fetch free Poly Pizza models,
  // register them in the page with PROPGEN.addPoly(word), re-realize so they appear in their beats. Never fails the render.
  let polyGot = [];
  try { const missing = await p.evaluate(() => (STUDIO.missing || []).slice());
    if (!missing.length) console.log('poly: no kit misses');
    else if (!process.env.POLY_KEY) console.log('poly: POLY_KEY empty, skipping:', missing.join(', '));
    else { console.log('poly: fetching', missing.join(', '));
      polyGot = (await fetchProps(missing)).got || [];
      const added = await p.evaluate((words) => words.filter((w) => window.PROPGEN && window.PROPGEN.addPoly && window.PROPGEN.addPoly(w)), polyGot.map((g) => g.word));
      if (added.length) { console.log('poly props added:', added.join(', ')); await p.evaluate(() => STUDIO.realize(true)); console.log('re-realized with poly props'); } } }
  catch (e) { console.log('poly props skipped:', e.message); }
  // sets 2026-12-14: one set per run of CONSECUTIVE beats with the same beat.scene (max 4, studio.js merges the shortest run away).
  // One segment = the old single-set path below. Voice/music/captions stay on the GLOBAL timeline throughout.
  const segs = await p.evaluate(() => (STUDIO.sceneSegments ? STUDIO.sceneSegments() : [])).catch(() => []);
  if (segs.length > 1) console.log('multi-scene story:', segs.length, 'sets:', segs.map((s) => s.scene || '-').join(' | '));
  // sound: run the app's own Make-video mix (same args), capture it, stop before the in-browser encoder
  const wav = await p.evaluate(async () => { const orig = SOUND.mix; let got = null; SOUND.mix = async (o) => { got = await orig(o); throw new Error('captured'); };
    document.getElementById('make').click(); for (let i = 0; i < 1200 && !got; i++) await new Promise((r) => setTimeout(r, 100)); SOUND.mix = orig; if (!got) return null;
    const ch = got.numberOfChannels, n = got.length, sr = got.sampleRate, buf = new DataView(new ArrayBuffer(44 + n * ch * 2)); const W = (o, s) => { for (let i = 0; i < s.length; i++) buf.setUint8(o + i, s.charCodeAt(i)); };
    W(0, 'RIFF'); buf.setUint32(4, 36 + n * ch * 2, true); W(8, 'WAVEfmt '); buf.setUint32(16, 16, true); buf.setUint16(20, 1, true); buf.setUint16(22, ch, true); buf.setUint32(24, sr, true); buf.setUint32(28, sr * ch * 2, true); buf.setUint16(32, ch * 2, true); buf.setUint16(34, 16, true); W(36, 'data'); buf.setUint32(40, n * ch * 2, true);
    const C = [...Array(ch)].map((_, c) => got.getChannelData(c)); let o = 44; for (let i = 0; i < n; i++) for (let c = 0; c < ch; c++) { const v = Math.max(-1, Math.min(1, C[c][i])); buf.setInt16(o, v * 32767, true); o += 2; }
    let s = ''; const u = new Uint8Array(buf.buffer); for (let i = 0; i < u.length; i += 32768) s += String.fromCharCode.apply(null, u.subarray(i, i + 32768)); return btoa(s); });
  const wavPath = out.replace(/\.mp4$/, '') + '_mix.wav'; if (wav) { fs.writeFileSync(wavPath, Buffer.from(wav, 'base64')); console.log('sound mixed'); } else console.log('no sound');
  await p.waitForFunction(() => !document.querySelector('button[data-busy][disabled]'), null, { timeout: 60000 }).catch(() => {});
  // frame pump shared by both paths; STUDIO.frame burns captions with GLOBAL beat times (realizeSegment keeps the mapping), so the look never changes
  const shoot = async (ff, n, tag) => { for (let i = 0; i < n; i++) { const d = await p.evaluate((t) => { STUDIO.frame(t); return document.getElementById('out').toDataURL('image/jpeg', 0.95); }, i / FPS);
    if (!ff.stdin.write(Buffer.from(d.split(',')[1], 'base64'))) await new Promise((r) => ff.stdin.once('drain', r)); if (i % 60 === 0) console.log(`frame ${i}/${n}` + (tag ? ' (' + tag + ')' : '')); } };
  const ffDone = (ff, what) => new Promise((ok, no) => ff.on('close', (c) => (c ? no(new Error(what + ' failed (' + c + ')')) : ok())));
  if (segs.length > 1) {
    // one clip per segment: its own set (same cast, props from the segment's hero words, beats re-timed from 0, camera kit as usual,
    // first shot the widest size). Clips join with 0.35 s crossfades (never a hard cut); each clip after the first is built with a
    // 0.35 s lead-in so the fade region eats idle pre-roll, not story beats - the joined video stays exactly on the global clock.
    const XFADE = 0.35, clips = [], durs = [];
    for (let k = 0; k < segs.length; k++) {
      const info = await p.evaluate(([i, lead]) => STUDIO.realizeSegment(i, lead), [k, k ? XFADE : 0]);
      if (!info) throw new Error('realizeSegment ' + k + ' returned nothing');
      const N = Math.ceil(info.dur * FPS), cp = out.replace(/\.mp4$/, '') + `_seg${k}.mp4`;
      console.log(`set ${k + 1}/${segs.length}: ${info.beats} shots, ${info.dur.toFixed(1)} s, scene=${info.scene || '-'}`);
      const ff = spawn('ffmpeg', ['-y', '-loglevel', 'error', '-f', 'image2pipe', '-framerate', String(FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'medium', '-crf', '15', '-pix_fmt', 'yuv420p', cp], { stdio: ['pipe', 'inherit', 'inherit'] });
      await shoot(ff, N, `set ${k + 1}`); ff.stdin.end(); await ffDone(ff, 'clip ' + (k + 1)); clips.push(cp); durs.push(N / FPS); }
    const joined = out.replace(/\.mp4$/, '') + '_joined.mp4', fx = []; let last = '[0:v]', off = durs[0] - XFADE;
    for (let j = 0; j < clips.length - 1; j++) { if (j) off += durs[j] - XFADE; const lbl = `[v${j + 1}]`;
      fx.push(`${last}[${j + 1}:v]xfade=transition=fade:duration=${XFADE}:offset=${off.toFixed(3)}${lbl}`); last = lbl; }
    fx.push(`${last}format=yuv420p[vout]`);
    const fj = spawn('ffmpeg', ['-y', '-loglevel', 'error', ...clips.flatMap((c) => ['-i', c]), '-filter_complex', fx.join(';'), '-map', '[vout]', '-c:v', 'libx264', '-preset', 'slow', '-crf', '17', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', joined], { stdio: 'inherit' });
    await ffDone(fj, 'xfade join');
    // the captured global voice/music mix goes over the joined video; captions were already burned on the global clock
    if (wav) { const fa = spawn('ffmpeg', ['-y', '-loglevel', 'error', '-i', joined, '-i', wavPath, '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', out], { stdio: 'inherit' }); await ffDone(fa, 'mix over join'); }
    else fs.copyFileSync(joined, out);
    clips.forEach((c) => { try { fs.unlinkSync(c); } catch (e) {} }); try { fs.unlinkSync(joined); } catch (e) {} }
  else {
    const ff = spawn('ffmpeg', ['-y', '-loglevel', 'error', '-f', 'image2pipe', '-framerate', String(FPS), '-i', '-', ...(wav ? ['-i', wavPath] : []), '-c:v', 'libx264', '-preset', 'slow', '-crf', '17', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', ...(wav ? ['-c:a', 'aac', '-b:a', '192k', '-shortest'] : []), out], { stdio: ['pipe', 'inherit', 'inherit'] });
    await shoot(ff, Math.ceil(dur * FPS)); ff.stdin.end(); await new Promise((r) => ff.on('close', r)); }
  clearInterval(tick);
  // poly 2026-12-12: credit file next to reel.mp4 for every CC-BY model used (CC0 needs no credit)
  const ccb = polyGot.filter((g) => g.licence === 'CC-BY' && g.url);
  if (ccb.length) { const cp = path.join(path.dirname(out), 'credits.txt');
    fs.writeFileSync(cp, '3D models used in this reel (Poly Pizza, CC-BY - please credit):\n' + ccb.map((g) => `${g.title} by ${g.creator} - ${g.licence} - ${g.url}`).join('\n') + '\n');
    console.log('credits written:', cp); }
  await b.close(); srv.kill(); console.log('done', out, (fs.statSync(out).size / 1e6).toFixed(1), 'MB');
})().catch((e) => { console.error('FAILED:', e.message); process.exit(1); });
