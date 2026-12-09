{ // extras.js (2026-12-08, thread "Add script writer, sound and thumbnails") — runs on the phone, free, no Claude.
  // 1) Script writer: topic -> free Gemini writes a script with our reel-script rules, checks itself (Gemini rows + hard local checks), rewrites up to 2x, person edits, "Use this script".
  // 2) Voiceover cheat sheet: "Anurag 2" settings + tagged text to paste in ElevenLabs + in-browser pause trimmer (caps gaps, never speeds up).
  // 3) Auto sound: word-timed captions from the voiceover (energy aligner on the real audio, words from the script or Gemini transcript), beats snap to the words,
  //    music from our kit by mood, ambience from the set, SFX from story words (Rick levels live in sound.js).
  // 4) Thumbnail maker (9:16, 2-3 word Montserrat Black in the top 20 %), first-2-seconds hook check, backup / restore of everything learned.
  // Own file on purpose: studio.js only got two tiny hooks (wordAt + timeBeats call CAPS).
  const $ = (id) => document.getElementById(id), esc = (s) => String(s ?? '').replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
  const LSg = (k, d) => { try { const v = localStorage.getItem(k); return v == null ? d : v; } catch (e) { return d; } }, LSs = (k, v) => { try { localStorage.setItem(k, v); } catch (e) {} };
  const say = (t, bad) => { const m = $('msg'); if (m) { m.textContent = t; m.dataset.bad = bad ? 1 : ''; } };
  const words = (s) => String(s || '').replace(/\[[^\]]*\]/g, ' ').split(/\s+/).filter((w) => /[a-z0-9]/i.test(w));
  const syl = (w) => { w = w.toLowerCase().replace(/[^a-z]/g, ''); if (!w) return 1; if (w.length <= 3) return 1; w = w.replace(/(?:[^laeiouy]es|ed|[^laeiouy]e)$/, '').replace(/^y/, ''); return Math.max(1, (w.match(/[aeiouy]{1,2}/g) || []).length); };

  // =====================================================================  CAPTIONS: word times from the real voiceover
  const CAPS = { voice: null, key: '', words: null, gem: null };
  // energy aligner: 10 ms frames, speech = within 30 dB of the loud frames; silences are skipped, words spread over speech time by syllables.
  CAPS.align = (buf, list) => { const d = buf.getChannelData(0), sr = buf.sampleRate, hop = Math.round(sr * 0.01), n = Math.floor(d.length / hop), db = new Float32Array(n);
    for (let f = 0; f < n; f++) { let s = 0; for (let i = f * hop; i < (f + 1) * hop; i++) s += d[i] * d[i]; db[f] = 10 * Math.log10(s / hop + 1e-10); }
    const srt = Array.from(db).sort((a, b) => a - b), p95 = srt[Math.floor(n * 0.95)], thr = Math.max(p95 - 30, -55), on = new Uint8Array(n);
    for (let f = 0; f < n; f++) on[f] = db[f] > thr ? 1 : 0;
    for (let f = 0; f < n;) { if (on[f]) { f++; continue; } let g = f; while (g < n && !on[g]) g++; if (f > 0 && g < n && g - f < 7) on.fill(1, f, g); f = g; }   // stops inside words (< 70 ms) count as speech
    for (let f = 0; f < n;) { if (!on[f]) { f++; continue; } let g = f; while (g < n && on[g]) g++; if (g - f < 4) on.fill(0, f, g); f = g; }   // clicks < 40 ms are not speech
    // speech runs split by real pauses (>= 100 ms); each pause is matched to a word boundary (DP: syllable position + punctuation), then words spread by syllables inside each run
    const R = []; for (let f = 0; f < n;) { if (!on[f]) { f++; continue; } let g = f; while (g < n && on[g]) g++; if (R.length && f - R[R.length - 1][1] < 10) R[R.length - 1][1] = g; else R.push([f, g]); f = g; }
    if (!R.length || !list.length) return []; const nw = list.length, wt = list.map((w) => syl(w) + 0.35), cum = [0]; wt.forEach((x) => cum.push(cum[cum.length - 1] + x)); const tot = cum[nw];
    const sp = R.map(([a, b]) => b - a), spT = sp.reduce((a, b) => a + b, 0), gpos = []; let acc = 0; for (let i = 0; i < R.length - 1; i++) { acc += sp[i]; gpos.push(acc / spT); }
    const pen = (b) => /[.?!]["”]?$/.test(list[b - 1]) ? 0 : /[,;:—-]["”]?$/.test(list[b - 1]) ? 0.4 : 2.2, m = gpos.length;
    let best = null; if (m && m < nw) { const INF = 1e9, C = Array.from({ length: m }, () => new Float64Array(nw).fill(INF)), P = Array.from({ length: m }, () => new Int32Array(nw));
      const cst = (i, b) => { const e = (cum[b] / tot - gpos[i]) / 0.025, gl = (R[i + 1][0] - R[i][1]) * 0.01; return e * e + pen(b) * (gl > 0.25 ? 1.6 : 1); };
      for (let b = 1; b < nw; b++) C[0][b] = cst(0, b);
      for (let i = 1; i < m; i++) { let mn = INF, ai = 0; for (let b = 1; b < nw; b++) { if (C[i - 1][b - 1] < mn) { mn = C[i - 1][b - 1]; ai = b - 1; } if (mn < INF) { C[i][b] = mn + cst(i, b); P[i][b] = ai; } } }
      let bb = 1; for (let b = 1; b < nw; b++) if (C[m - 1][b] < C[m - 1][bb]) bb = b; best = new Array(m); for (let i = m - 1; i >= 0; i--) { best[i] = bb; bb = P[i][bb]; } }
    const cuts = [0].concat(best || []).concat([nw]), segs = best ? R : [[R[0][0], R[R.length - 1][1]]], out = [];
    for (let s = 0; s < segs.length; s++) { const [a, b] = segs[s], w0 = cuts[s], w1 = cuts[s + 1], V = []; for (let f = a; f < b; f++) if (on[f]) V.push(f); const T = cum[w1] - cum[w0];
      const at = (fr) => V[Math.min(V.length - 1, Math.max(0, Math.round(fr * (V.length - 1))))] * 0.01;
      for (let k = w0; k < w1; k++) out.push({ w: list[k], t0: +at((cum[k] - cum[w0]) / T).toFixed(3), t1: +(at((cum[k + 1] - cum[w0]) / T) + 0.01).toFixed(3) }); }
    return out; };
  CAPS.ensure = (voice, text) => { const list = CAPS.gem && CAPS.gem.voice === voice ? CAPS.gem.words : words(text), key = list.join(' ');
    if (CAPS.voice !== voice || CAPS.key !== key) { CAPS.words = CAPS.align(voice, list); CAPS.voice = voice; CAPS.key = key; } return CAPS.words; };
  // studio hook: beats start on their first spoken word (no more even stretching)
  CAPS.fit = (B, voice) => { try { const G = []; B.forEach((b, j) => { if (j && b.text === B[j - 1].text) G[G.length - 1].p.push(b); else G.push({ text: b.text, p: [b] }); });   // long shots are split in parts that repeat the same line
      const W = CAPS.ensure(voice, G.map((g) => g.text).join(' ')); if (!W || W.length < 2) return false; const nb = G.map((g) => words(g.text).length), N = nb.reduce((a, b) => a + b, 0); let k = 0;
      const st = nb.map((m) => { const i = Math.min(W.length - 1, Math.round((k / N) * W.length)); k += m; return i; });
      G.forEach((g, j) => { g.t0 = j === 0 ? 0 : Math.max(G[j - 1].t0 + 0.4, W[st[j]].t0 - 0.06); }); G.forEach((g, j) => { g.t1 = j < G.length - 1 ? G[j + 1].t0 : Math.max(voice.duration, g.t0 + 0.5); });
      G.forEach((g) => { const m = g.p.length, d = (g.t1 - g.t0) / m; g.p.forEach((b, i) => { b.t0 = +(g.t0 + i * d).toFixed(3); b.t1 = +(g.t0 + (i + 1) * d).toFixed(3); }); }); return true; } catch (e) { return false; } };
  // studio hook: the word on screen at time t (Rick: one word, shown from its start until the next word, max 0.7 s after it ends)
  CAPS.at = (t) => { const W = CAPS.words; if (!W || !W.length || !CAPS.voice) return null; let lo = 0, hi = W.length - 1; if (t < W[0].t0) return '';
    while (lo < hi) { const m = (lo + hi + 1) >> 1; if (W[m].t0 <= t) lo = m; else hi = m - 1; } const w = W[lo]; if (t > w.t1 + 0.7) return ''; return w.w.toLowerCase().replace(/[“”]/g, '"'); };
  // optional: Gemini listens to the voiceover and writes the words actually spoken (timing still comes from the aligner above)
  CAPS.transcribe = async (file) => { if (!window.GEM || !GEM.key()) throw new Error('Add the free Gemini key in Setup first.'); if (file.size > 15e6) throw new Error('Voiceover file is too big for Gemini (max 15 MB).');
    const b64 = await new Promise((ok) => { const r = new FileReader(); r.onload = () => ok(String(r.result).split(',')[1]); r.readAsDataURL(file); });
    const list = await GEM.models(); let err = null;
    for (const m of list.slice(0, 4)) { const r = await fetch('https://generativelanguage.googleapis.com/v1beta/models/' + m + ':generateContent', { method: 'POST', headers: { 'content-type': 'application/json', 'x-goog-api-key': GEM.key() },
        body: JSON.stringify({ contents: [{ role: 'user', parts: [{ text: 'Transcribe this voiceover exactly, word for word, keeping punctuation. Return ONLY JSON {"text":"..."}' }, { inline_data: { mime_type: file.type || 'audio/mpeg', data: b64 } }] }], generationConfig: { responseMimeType: 'application/json', temperature: 0 } }) });
      if (!r.ok) { err = new Error('Gemini could not listen (' + r.status + ')'); if (r.status === 429 || r.status >= 500 || r.status === 404) continue; break; }
      const j = await r.json(), txt = ((j.candidates || [])[0]?.content?.parts || []).map((p) => p.text || '').join(''); const w = words(GEM.json(txt).text); if (w.length < 3) throw new Error('Gemini heard no words.');
      return w; }
    throw err || new Error('Gemini did not answer.'); };
  window.CAPS = CAPS;

  // =====================================================================  SOUND: ambience from the set, SFX from story words (levels stay Rick's, in sound.js)
  const SFXW = [[/\bpee|pour|fill/i, 'pour'], [/phone|call(s|ed)?\b|text(s|ed)?\b/i, 'phone_buzz'], [/\bdoor|knock/i, 'door_knock'], [/money|coin|dollar|cash|\bpaid|\bpay/i, 'coins'], [/ticket|paper|letter|\bmap\b|note\b|scratch/i, 'paper_rustle'],
    [/\bfall|fell|trip|collapse/i, 'body_fall'], [/\bhit|punch|slap|smash/i, 'punch_hit'], [/scream|yell|shout/i, 'scream_short'], [/helicopter/i, 'helicopter_fly'], [/plane|jet\b/i, 'plane_fly'], [/\bcar\b|drive|truck|taxi/i, 'car_pass'], [/engine|start(s|ed)? the/i, 'car_start'],
    [/\bdog/i, 'dog_bark'], [/\bbird|\bbats?\b|pigeon/i, 'birds_flutter'], [/camel/i, 'camel_grunt'], [/thunder|lightning/i, 'thunder'], [/explo|blast|bomb/i, 'explosion'], [/splash|jump(s|ed)? in|river|\blake\b|\bsea\b/i, 'splash'], [/\bdig|shovel|bury/i, 'dig_shovel'],
    [/cheer|\bwins?\b|\bwon\b|crowd/i, 'crowd_cheer'], [/gasp|shock|stunned/i, 'crowd_gasp'], [/sigh|relief|\bsafe\b|saved|rescue/i, 'sigh_relief'], [/heart|scared|afraid|terrified/i, 'heartbeat'], [/\bidea\b|realiz|notice|spots?\b/i, 'sparkle'],
    [/drink|gulp|swallow|\beat|\bbite/i, 'swallow_gulp'], [/glass|cheers/i, 'glass_clink'], [/rope|bridge/i, 'rope_creak'], [/\bfire\b|burn/i, 'fire_crackle'], [/\bwalk|\brun|\bstep|footprint/i, 'steps'], [/\bcrash|\bdrop/i, 'impact_heavy']];
  const stepsFor = (sp) => { const p = String((sp && (sp.place || sp.room)) || ''); return /desert|beach|sand/.test(p) ? 'steps_sand' : /meadow|forest|village|grass|park|farm/.test(p) ? 'steps_grass' : 'steps_wood'; };
  const ambFor = (sp, story) => { const p = String((sp && (sp.place || sp.room)) || '') + ' ' + ((sp && sp.time) || ''); if (/storm/.test(p)) return /desert|sand/.test(p) ? 'sandstorm_roar' : 'rain_loop'; if (/rain/.test(story)) return 'rain_loop';
    return /desert|sand/.test(p) ? 'wind_desert' : /beach|sea|coast/.test(p) ? 'ocean_bed' : /river|lake/.test(p) ? 'river_stream' : /village|town/.test(p) ? 'village_amb' : /meadow|forest|park|farm|field/.test(p) ? 'meadow_amb' : /street|market|city/.test(p) ? 'crowd_bed' : /class|school/.test(p) ? 'class_bed' : /bar|cafe|restaurant/.test(p) ? 'crowd_bed' : /night/.test(p) ? 'fire_crackle' : null; };
  function patchSound() { if (!window.SOUND || SOUND._x) return; SOUND._x = 1; const auto0 = SOUND.auto, mix0 = SOUND.mix;
    SOUND.auto = (b) => { const sp = window.STUDIO && STUDIO.T && STUDIO.T.spec, ids = []; for (const [re, id] of SFXW) if (re.test(b.text || '')) { const x = id === 'steps' ? stepsFor(sp) : id; if (!ids.includes(x)) ids.push(x); if (ids.length >= 2) break; }
      if (/^\s*well,/i.test(b.text || '')) ids.unshift('pop_soft'); auto0(b).forEach((x) => ids.length < 2 && !ids.includes(x) && ids.push(x)); const have = new Set(SOUND.ids()); return ids.filter((x) => have.has(x)).slice(0, 2); };
    SOUND.mix = (o) => { if (!o.amb && $('ambAuto') && $('ambAuto').checked) { const T = window.STUDIO && STUDIO.T; o = Object.assign({}, o, { amb: ambFor(T && T.spec, (STUDIO.P && STUDIO.P.story) || '') }); } return mix0(o); }; }

  // music from our kit (person's own tracks, vendor/music); picked by story mood or by hand. Loads into the normal music picker so studio mixes it.
  const MUS = [['auto', 'Auto (by story mood)'], ['hide_and_sneak_fly_guy_five.mp3', 'Hide and sneak (playful, sneaky)'], ['pizzicato_comedy_rafael_krux.mp3', 'Pizzicato comedy (light, funny)'], ['lurking_behind_fly_guy_five.mp3', 'Lurking behind (suspense, playful)'], ['exactly_who_tsunami.mp3', 'Exactly who (tsunami reel)']];
  const moodPick = (story) => /\b(lost|storm|wave|tsunami|fire|trapped|danger|disaster|sink|crash|flood|killed|dead|die)\b/i.test(story) ? 'lurking_behind_fly_guy_five.mp3' : /\b(funny|joke|laugh|prank|lottery|boss|won|win)\b/i.test(story) ? 'pizzicato_comedy_rafael_krux.mp3' : 'hide_and_sneak_fly_guy_five.mp3';
  async function useKitMusic(file) { const story = (window.STUDIO && STUDIO.P && STUDIO.P.story) || $('story').value; if (file === 'auto') file = moodPick(story);
    try { const r = await fetch('vendor/music/' + file); if (!r.ok) throw 0; const f = new File([await r.blob()], file, { type: 'audio/mpeg' }), dt = new DataTransfer(); dt.items.add(f); $('muFile').files = dt.files; $('muFile').dispatchEvent(new Event('change')); $('musNote').textContent = 'Music: ' + file.replace(/_/g, ' ').replace('.mp3', '') + '.'; }
    catch (e) { $('musNote').textContent = 'Kit music is not on this copy of the app. Pick your own track above.'; } }

  // =====================================================================  VOICEOVER: pause trimmer (never speeds up), WAV out
  function tighten(buf, cap = 0.22) { const sr = buf.sampleRate, C = buf.numberOfChannels, hop = Math.round(sr * 0.005), n = Math.floor(buf.length / hop), d0 = buf.getChannelData(0), db = new Float32Array(n);
    for (let f = 0; f < n; f++) { let s = 0; for (let i = f * hop; i < (f + 1) * hop; i++) s += d0[i] * d0[i]; db[f] = 10 * Math.log10(s / hop + 1e-10); }
    const p95 = Array.from(db).sort((a, b) => a - b)[Math.floor(n * 0.95)], thr = Math.min(-35, p95 - 28), keep = []; let f = 0, cut = 0;
    while (f < n) { if (db[f] > thr) { f++; continue; } let g = f; while (g < n && db[g] <= thr) g++; const len = (g - f) * 0.005, c = f === 0 ? 0.05 : g >= n ? 0.3 : cap;
      if (len >= 0.08 && len > c) keep.push([f * hop + Math.round((c / 2) * sr), g * hop - Math.round((c / 2) * sr)]), (cut += len - c); f = g; }
    const segs = []; let a = 0; for (const [x, y] of keep) { segs.push([a, x]); a = y; } segs.push([a, buf.length]); const N = segs.reduce((s, [x, y]) => s + (y - x), 0), F = Math.round(sr * 0.006);
    const out = new AudioBuffer({ length: N, numberOfChannels: C, sampleRate: sr });
    for (let c = 0; c < C; c++) { const src = buf.getChannelData(c), dst = out.getChannelData(c); let o = 0; segs.forEach(([x, y], k) => { for (let i = x; i < y; i++) { let g = 1; if (k > 0 && i - x < F) g = (i - x) / F; if (k < segs.length - 1 && y - i < F) g = Math.min(g, (y - i) / F); dst[o++] = src[i] * g; } }); }
    return { out, cut }; }
  function wav(buf) { const C = buf.numberOfChannels, N = buf.length, sr = buf.sampleRate, b = new ArrayBuffer(44 + N * C * 2), v = new DataView(b), W = (o, s) => [...s].forEach((ch, i) => v.setUint8(o + i, ch.charCodeAt(0)));
    W(0, 'RIFF'); v.setUint32(4, 36 + N * C * 2, true); W(8, 'WAVE'); W(12, 'fmt '); v.setUint32(16, 16, true); v.setUint16(20, 1, true); v.setUint16(22, C, true); v.setUint32(24, sr, true); v.setUint32(28, sr * C * 2, true); v.setUint16(32, C * 2, true); v.setUint16(34, 16, true); W(36, 'data'); v.setUint32(40, N * C * 2, true);
    const ch = Array.from({ length: C }, (_, c) => buf.getChannelData(c)); let o = 44; for (let i = 0; i < N; i++) for (let c = 0; c < C; c++) { const s = Math.max(-1, Math.min(1, ch[c][i])); v.setInt16(o, s < 0 ? s * 0x8000 : s * 0x7fff, true); o += 2; }
    return new Blob([b], { type: 'audio/wav' }); }
  const VO_CALM = '[calm, matter-of-fact, relaxed low voice, casual storyteller, not loud]', VO_LIVE = '[casual storyteller, steady pace, lively melody, voice goes up on surprises and drops low on facts]';
  const voText = (s) => { const L = String(s).replace(/!/g, '.').replace(/\.{2,}|…/g, '.').replace(/\b([A-Z]{3,})\b/g, (m) => m[0] + m.slice(1).toLowerCase()).split(/\n+|(?<=[.?])\s+(?=[A-Z"“])/).map((x) => x.trim()).filter(Boolean);
    return L.length ? VO_CALM + ' ' + L[0] + (L.length > 1 ? '\n' + VO_LIVE + ' ' + L.slice(1).join(' ') : '') : ''; };

  // =====================================================================  SCRIPT WRITER (our reel-script rules; Gemini writes + checks, local hard checks force rewrites)
  const SHAPES = { auto: 'pick the shape that fits the true story best (not fail-then-rewind unless it truly fits)', ladder: 'rising ladder: each line makes it worse until the turn', mystery: 'strange true fact first, the story proves it, the WHY lands at the end', decision: 'one decision in a disaster: the wrong instinct, then the right move against a countdown', flip: 'ordinary start, then a human twist that flips line 1', rewind: 'fail-then-rewind (use rarely)' };
  const ZACK = 'She rolled the last body into the cooler, then reached for the light switch, but her coworker stopped her and quietly shook his head. So that night, they went home and left the lights on. Not because anyone was still working, but because the person they placed in there was a little 6-year-old boy. And even though this child could no longer feel afraid, they still couldn\'t bring themselves to leave him alone in the darkness. So the light stayed on until it was time for him to finally go home.';
  const OURS = 'A runner pees into his water bottle, and saves it for later.\nBecause a sandstorm wiped out the race trail, and he\'s lost in the Sahara.\nHe hides in an old tomb, eating bats.\nA helicopter flies right over him, then a plane flies past his SOS.\nOn day eight, footprints lead him to a little girl.\nIn her village, soldiers blindfold him as a spy.\nHe\'s walked into a whole different country.\nBack home, his wife already thought this race was crazy.\nWell, he runs it six more times.';
  const ROWS = ['opening', 'hook', 'middle', 'twist', 'ending', 'interest', 'wording', 'length'];
  const RULES = `CHANNEL: animated 9:16 shorts (Zack D Films / Rick's Clips style). Niche: one decision in a disaster, true stories first.
RULES (all must hold):
1. TRUE and specific: only facts you are sure of (names, year, place, numbers). List each fact you used. If the topic is not a true story, say so in "facts".
2. Third person, present tense, about what the person does right now. Never talk to the viewer ("you", "imagine", "most people").
3. Line 1 = the strangest true IMAGE of the story in 6-12 plain words, stated as fact. No question, no "Did you know", no intro. Plant the payoff object or person in line 1.
4. Every line causes the next: join clauses with and / so / but / because / until / then. Escalate like a ladder with concrete numbers. Deadpan, concrete.
5. Plain spoken words a 12-year-old gets by ear (Zack simplicity). No written phrases ("won't budge", "pin it shut", "amid", "plummet"), no idioms that need reading twice.
6. No contrast lines ("it's not X, it's Y", "not because X, but because Y"), no morals, no "!" and no ALL CAPS.
7. Withhold WHY it worked until the end. One human surprise that flips an earlier image. Ending = a consequence, not a lesson. A short sarcastic setup line, then a punch line that starts with "Well,".
8. Every line must be one picture a plain human action can show in one place (the app films each line; no abstract lines like "time passes" or "it changed everything").
9. Length: 85-115 words total (about 30-36 s spoken), one sentence per line, 7-12 lines, no line over 20 words.
10. Story shape: SHAPE.
BENCHMARK A, Zack D Films "morgue light" (91 words): ${ZACK}
BENCHMARK B, our approved script (90 words, beats Zack on every row):
${OURS}`;
  const writePrompt = (topic, shape, fix) => `You write the voiceover script for one short reel.
${RULES.replace('SHAPE', SHAPES[shape] || SHAPES.auto)}
SELF-CHECK before answering: compare your script with Zack's on each row (${ROWS.join(', ')}). For each row write ours vs Zack in a few words and win=true only if ours is clearly better. If any row is not a win, rewrite until every row wins.${fix ? '\nYOUR LAST DRAFT FAILED THESE HARD CHECKS, FIX THEM ALL:\n- ' + fix.join('\n- ') : ''}
TOPIC FROM THE PERSON: ${topic}
Return ONLY JSON: {"title":"2-4 words","shape":"shape used","lines":["line 1","line 2","..."],"facts":["fact - where it is from"],"rows":{"opening":{"ours":"","zack":"","win":true},"hook":{...},"middle":{...},"twist":{...},"ending":{...},"interest":{...},"wording":{...},"length":{...}},"thumb":["2-3 word thumbnail text","another option"]}`;
  const WRITTEN = /\b(won't budge|pin(ned)? (it )?shut|amid|plummet\w*|thus|hence|whilst|commence\w*|endeavou?r\w*|utilize\w*|nevertheless|furthermore|moreover|subsequently|perilous|treacherous|deem\w*|plight)\b/i;
  function hardCheck(lines) { const txt = lines.join(' '), n = words(txt).length, bad = [], l1 = lines[0] || '';
    if (n < 85 || n > 118) bad.push(`length is ${n} words; must be 85-115`);
    if (lines.length < 6 || lines.length > 13) bad.push(`${lines.length} lines; must be 7-12`);
    if (words(l1).length > 13) bad.push(`line 1 has ${words(l1).length} words; max 12`);
    if (/\?\s*$/.test(l1) || /^did you know/i.test(l1)) bad.push('line 1 is a question; make it a stated strange image');
    if (/\b(you|your|you're|imagine)\b/i.test(txt)) bad.push('talks to the viewer ("you"); keep it third person');
    if (/\bnot (because|just|only)\b[^.]*\bbut\b|\bit'?s not\b[^.]*\bit'?s\b/i.test(txt)) bad.push('has a contrast line ("not X but Y"); remove it');
    if (/!/.test(txt)) bad.push('has "!"; remove it');
    const w = txt.match(WRITTEN); if (w) bad.push(`written-English word "${w[0]}"; use plain spoken words`);
    const long = lines.findIndex((x) => words(x).length > 21); if (long >= 0) bad.push(`line ${long + 1} is over 20 words; split it`);
    if (!lines.slice(-2).some((x) => /^\s*well,/i.test(x))) bad.push('no punch line starting with "Well," at the end');
    return { n, secs: +(n / 3.2).toFixed(1), bad }; }
  async function writeScript() { const topic = $('swTopic').value.trim(); if (!topic) return say('Type a topic or true story first.', 1); if (!GEM.key()) return say('The script writer needs the free Gemini key (Setup).', 1);
    LSs('sw_topic', topic); const btn = $('swGo'); btn.disabled = true; let j = null, chk = null, fix = null;
    try { for (let round = 0; round < 3; round++) { say(round ? `Rewriting to fix ${fix.length} problem(s)…` : 'Gemini is writing the script…'); j = await GEM.ask(writePrompt(topic, $('swShape').value, fix), [], { temp: round ? 0.6 : 0.8 });
        j.lines = (j.lines || []).map((x) => String(x).trim()).filter(Boolean); chk = hardCheck(j.lines); const lost = ROWS.filter((r) => !(j.rows && j.rows[r] && j.rows[r].win)); fix = chk.bad.concat(lost.map((r) => `row "${r}" does not beat Zack yet`)); if (!fix.length) break; }
      $('swOut').value = j.lines.join('\n'); LSs('sw_last', JSON.stringify(j)); showChecks(j, chk); say(fix.length ? 'Script written; some checks still fail (see list). Edit it or tap Write again.' : 'Script written and every check passes. Edit anything, then tap Use this script.', !!fix.length); }
    catch (e) { say(e.message, 1); } btn.disabled = false; }
  function showChecks(j, chk) { if (!chk) chk = hardCheck($('swOut').value.split('\n').map((x) => x.trim()).filter(Boolean)); const rows = j && j.rows ? ROWS.map((r) => { const o = j.rows[r] || {}; return `<li>${o.win ? '✅' : '❌'} <b>${r}</b>: ours ${esc(o.ours)} · Zack ${esc(o.zack)}</li>`; }).join('') : '';
    $('swChk').innerHTML = `<li>${chk.bad.length ? '❌' : '✅'} Hard checks: ${chk.n} words, about ${chk.secs} s${chk.bad.length ? '<br>' + chk.bad.map(esc).join('<br>') : ''}</li>${rows}${j && j.facts && j.facts.length ? `<li>📌 Facts: ${j.facts.map(esc).join('; ')}</li>` : ''}`; }

  // =====================================================================  THUMBNAIL + HOOK CHECK
  const STOP = new Set('a an the and so but because until then he she his her they their it its is was are were in on at of to for with by from into over just one this that who what when there here has had have be been very all'.split(' '));
  const thumbGuess = (P) => { const j = (() => { try { return JSON.parse(LSg('sw_last', 'null')); } catch (e) { return null; } })(); if (j && j.thumb && j.thumb[0] && P && j.lines && P.story.includes(j.lines[0].slice(0, 20))) return j.thumb[0];
    const w = words(P ? P.beats[0].text : '').map((x) => x.replace(/[^a-z0-9']/gi, '')).filter((x) => x.length > 2 && !STOP.has(x.toLowerCase())); return w.slice(0, 3).join(' ') || 'WAIT FOR IT'; };
  function drawThumb(cv, t, text) { const S = window.STUDIO, W = 1080, H = 1920, g = cv.getContext('2d'); cv.width = W; cv.height = H; S.frame(t, false); g.drawImage($('out'), 0, 0, W, H);
    const gr = g.createLinearGradient(0, 0, 0, H * 0.3); gr.addColorStop(0, 'rgba(0,0,0,0.45)'); gr.addColorStop(1, 'rgba(0,0,0,0)'); g.fillStyle = gr; g.fillRect(0, 0, W, H * 0.3);
    const ws = String(text).toUpperCase().trim().split(/\s+/).slice(0, 3); let fs = 190; const lines = ws.length === 3 && ws.join(' ').length > 13 ? [ws.slice(0, 2).join(' '), ws[2]] : [ws.join(' ')];
    g.font = `900 ${fs}px Mont, sans-serif`; while (Math.max(...lines.map((l) => g.measureText(l).width)) > W * 0.9 && fs > 70) { fs -= 6; g.font = `900 ${fs}px Mont, sans-serif`; }
    g.textAlign = 'center'; g.textBaseline = 'middle'; g.lineJoin = 'round'; const top = H * 0.1 - ((lines.length - 1) * fs * 0.95) / 2;   // block stays inside the top 20 %
    lines.forEach((l, i) => { const y = top + i * fs * 0.95; g.fillStyle = 'rgba(0,0,0,0.55)'; g.fillText(l, W / 2 + 6, y + 10); g.lineWidth = fs * 0.2; g.strokeStyle = '#000'; g.strokeText(l, W / 2, y); g.fillStyle = i === lines.length - 1 && lines.length > 1 ? '#ffd23f' : '#fff'; g.fillText(l, W / 2, y); }); }
  async function hookCheck() { const S = window.STUDIO, T = S && S.T, P = S && S.P; if (!T) return say('Plan shots first.', 1); const rows = [], R = (ok, t) => rows.push((ok ? '✅ ' : '❌ ') + t);
    const l1 = P.beats[0].text, W = CAPS.voice && CAPS.words; R(words(l1).length <= 12 && !/\?\s*$/.test(l1) && !/^did you know/i.test(l1), `Line 1 is a stated image in ${words(l1).length} words ("${l1.slice(0, 60)}")`);
    if (W && W.length) { R(W[0].t0 <= 0.35, `Voice starts at ${W[0].t0.toFixed(2)} s (≤ 0.35 s)`); const n2 = W.filter((w) => w.t0 < 2).length; R(n2 >= 4, `${n2} words heard in the first 2 s (≥ 4, Zack pace)`); }
    else R(false, 'No voiceover loaded: voice start and words-per-2 s not measured');
    const b0 = T.beats[0], s0 = T.shots[0] || {}; R(!(b0.type === 'place' && b0.mood === 'calm'), `First shot is "${b0.type}/${b0.mood}" (a calm establishing shot loses the scroll)`);
    R(String(s0.size || '') !== 'WS', `First shot size ${s0.size || 'auto'} (face or story object readable, not a tiny wide)`);
    const snap = (t) => { S.frame(t, false); const c = document.createElement('canvas'); c.width = 72; c.height = 128; c.getContext('2d').drawImage($('out'), 0, 0, 72, 128); return c.getContext('2d').getImageData(0, 0, 72, 128).data; };
    const a = snap(0), b = snap(Math.min(2, T.dur - 0.05)); let d = 0; for (let i = 0; i < a.length; i += 4) d += Math.abs(a[i] - b[i]) + Math.abs(a[i + 1] - b[i + 1]) + Math.abs(a[i + 2] - b[i + 2]); d /= (a.length / 4) * 3;
    R(d > 3, `Picture changes ${d.toFixed(1)} levels between 0 s and 2 s (camera/action moving, > 3)`); R(!!$('caps').checked, 'Captions on from the first word');
    if (GEM.key() && $('hkAi').checked) { try { say('Gemini is watching the first 2 s…'); const ims = [0, 1, 1.9].map((t) => { S.frame(t, false); const c = document.createElement('canvas'); c.width = 270; c.height = 480; c.getContext('2d').drawImage($('out'), 0, 0, 270, 480); return c.toDataURL('image/jpeg', 0.8); });
        const j = await GEM.ask(`These are frames at 0, 1 and 2 seconds of a 9:16 short. The narrator says: "${T.beats.filter((x) => x.t0 < 2.2).map((x) => x.text).join(' ')}". Would a viewer scrolling fast stop here? Be strict, no praise. Return ONLY JSON {"stops":true,"why":"one plain sentence","fix":"one concrete change to the first line or first shot, or empty"}`, ims);
        R(!!j.stops, 'Gemini: ' + (j.why || '') + (j.fix ? ' Fix: ' + j.fix : '')); } catch (e) { rows.push('⚠️ Gemini check skipped: ' + e.message); } }
    S.frame(0); $('hkOut').textContent = rows.join('\n'); say('Hook check done: ' + rows.filter((r) => r.startsWith('❌')).length + ' problem(s).'); }

  // =====================================================================  BLACK / BLOCKED FRAME GUARD (person 2026-12-08: camera stuck inside a dark rock = never again)
  // samples every 0.25 s before export: a frame fails if > 45 % of it is near-black (luma < 28) or its mean luma < 40. Blocks "Make video" once; a 2nd tap renders anyway.
  async function blackScan() { const S = window.STUDIO, T = S && S.T; if (!T) return []; const bad = [], c = document.createElement('canvas'); c.width = 54; c.height = 96; const g = c.getContext('2d');
    for (let t = 0.05; t < T.dur; t += 0.25) { S.frame(t, false); g.drawImage($('out'), 0, 0, 54, 96); const d = g.getImageData(0, 0, 54, 96).data; let dark = 0, sum = 0;
      for (let i = 0; i < d.length; i += 4) { const y = 0.299 * d[i] + 0.587 * d[i + 1] + 0.114 * d[i + 2]; sum += y; if (y < 28) dark++; } const N = d.length / 4;
      if (dark / N > 0.45 || sum / N < 40) bad.push({ t: +t.toFixed(2), dark: Math.round((dark / N) * 100), mean: Math.round(sum / N) }); if (bad.length > 200) break; }
    S.frame(0); return bad; }
  const spans = (bad) => { const r = []; bad.forEach((b) => { const l = r[r.length - 1]; if (l && b.t - l[1] < 0.3) l[1] = b.t; else r.push([b.t, b.t]); }); return r.map(([a, b]) => a === b ? a + ' s' : a + '-' + b + ' s').join(', '); };
  window.BLACKSCAN = blackScan;
  let forced = 0;
  document.addEventListener('click', async (e) => { if (!e.target || e.target.id !== 'make' || e.target.disabled) return; if (forced) { forced = 0; return; } e.stopImmediatePropagation(); e.preventDefault();
    say('Checking every frame for black or blocked shots…'); const bad = await blackScan();
    if (bad.length) { forced = 1; say(`STOP: ${bad.length} dark or blocked moments at ${spans(bad)} (camera inside something or scene too dark). Fix those shots (type "camera is blocked, move it" or "make it brighter") and check again, or tap Make video again to render anyway.`, 1); return; }
    forced = 1; say('Frame check passed: no black or blocked shots.'); e.target.click(); }, true);

  // =====================================================================  BACKUP / RESTORE (everything the app learned lives in localStorage)
  function backup() { const all = {}, withKey = $('bkKey').checked; for (let i = 0; i < localStorage.length; i++) { const k = localStorage.key(i); if (k === 'gem_key' && !withKey) continue; all[k] = localStorage.getItem(k); }
    const a = document.createElement('a'); a.href = URL.createObjectURL(new Blob([JSON.stringify({ app: 'reel-maker', at: new Date().toISOString(), data: all }, null, 1)], { type: 'application/json' })); a.download = 'reel-maker-backup-' + new Date().toISOString().slice(0, 10) + '.json'; document.body.appendChild(a); a.click(); a.remove();
    say(`Backup saved (${Object.keys(all).length} settings: learned notes, votes, fixes, last plan${withKey ? ', Gemini key' : ''}).`); }
  async function restore(f) { try { const j = JSON.parse(await f.text()); if (!j || j.app !== 'reel-maker' || !j.data) throw 0; Object.entries(j.data).forEach(([k, v]) => LSs(k, v)); say('Restored. Reloading…'); setTimeout(() => location.reload(), 600); } catch (e) { say('That file is not a Reel Maker backup.', 1); } }

  // =====================================================================  UI (cards injected so index.html stays untouched apart from one script tag)
  function card(html, before) { const d = document.createElement('div'); d.className = 'card'; d.innerHTML = html; before.parentNode.insertBefore(d, before); return d; }
  function ui() { const storyCard = $('story').closest('.card'), soundCard = $('voFile').closest('.card'), setupCard = $('key').closest('.card');
    card(`<h2>0. Script writer</h2><p class="note">Type a topic or a true story. Free Gemini writes it with our script rules, compares it with Zack's best script row by row and rewrites until the checks pass. You can edit everything.</p>
      <textarea id="swTopic" style="min-height:70px" placeholder="e.g. Mauro Prosperi, lost in the Sahara race in 1994"></textarea>
      <label class="note" for="swShape">Story shape</label><select id="swShape">${Object.keys(SHAPES).map((k) => `<option value="${k}">${k === 'auto' ? 'Auto (best fit)' : SHAPES[k].split(':')[0]}</option>`).join('')}</select>
      <div class="bar"><button id="swGo" class="go">Write script</button><button id="swRe">Re-check my edits</button></div>
      <textarea id="swOut" placeholder="The script appears here, one sentence per line."></textarea><ul id="swChk" class="note" style="margin:0;padding-left:18px"></ul>
      <div class="bar"><button id="swUse" class="go">Use this script</button><button id="swCopyVo">Copy for ElevenLabs</button></div>`, storyCard);
    const vo = card(`<h2>Voiceover cheat sheet (ElevenLabs)</h2><details><summary>Settings that made our approved voiceovers</summary><ol class="steps">
      <li>Voice: <b>Anurag 2</b> (your remix of your own clone). Model: <b>Eleven v3 / eleven_v4</b> (the newest expressive model).</li>
      <li>Stability <b>0.4</b> (Creative/Natural side), similarity <b>0.85</b>, speed 1.0. Never raise speed and never speed it up later.</li>
      <li>Tap <b>Copy for ElevenLabs</b>: it adds the tags for you. Line 1 gets <i>${esc(VO_CALM)}</i>, the rest <i>${esc(VO_LIVE)}</i>.</li>
      <li>Text rules: no "!", no CAPS, no "…"; spoken lines in quotes. 85-115 words lands at about 30-36 s.</li>
      <li>Make 1 take (2 at most) and pick by ear. Opening should sound calm, like telling a friend news, not shouting.</li>
      <li>Download the MP3, then below tap <b>Trim pauses</b>: every gap is cut to 0.22 s (Zack's average pause is 0.24 s). It never speeds the voice up.</li></ol></details>
      <label for="voRaw" style="font-weight:600">Trim pauses in an ElevenLabs MP3</label><input id="voRaw" type="file" accept="audio/*"><p class="note" id="voRawNote">Picks it as your voiceover after trimming. Save the trimmed WAV if you want to keep it.</p><a id="voRawDl" hidden>Save trimmed WAV</a>`, soundCard);
    const xs = document.createElement('div'); xs.style.cssText = 'display:grid;gap:8px'; xs.innerHTML = `<label class="note" for="musPick">Music from our kit</label><div class="bar"><select id="musPick" style="width:auto;flex:1">${MUS.map(([v, t]) => `<option value="${v}">${t}</option>`).join('')}</select><button id="musUse">Use</button></div><p class="note" id="musNote"></p>
      <label class="bar note"><input type="checkbox" id="ambAuto" checked style="width:auto"> Ambience bed from the place (wind, birds, crowd…), Rick level</label>
      <button id="capGem">Captions: let Gemini listen for the exact spoken words</button><p class="note" id="capNote">Captions follow the real voice: each word appears when it is spoken.</p>`;
    $('voClear').before(xs);
    card(`<h2>4. Thumbnail and hook</h2><label class="note" for="thShot">Picture from shot</label><select id="thShot"></select><input id="thText" placeholder="2-3 words, e.g. HE DRANK IT"><div class="bar"><button id="thGo" class="go">Make thumbnail</button><button id="thAi">Ideas from Gemini</button><a id="thDl" hidden>Save PNG</a></div>
      <canvas id="thCv" style="width:45%;border-radius:10px;display:none"></canvas>
      <h2 style="margin-top:8px">First 2 seconds check</h2><label class="bar note"><input type="checkbox" id="hkAi" checked style="width:auto"> Also ask Gemini if a fast scroller would stop</label><button id="hkGo">Check the hook</button><pre id="hkOut"></pre>`, setupCard);
    const bk = document.createElement('details'); bk.innerHTML = `<summary>Backup and restore</summary><div style="display:grid;gap:8px;margin-top:8px"><p class="note">Saves everything the app learned (notes, votes, fixes, last plan) to one file. Restore it on a new phone or after clearing the browser.</p>
      <label class="bar note"><input type="checkbox" id="bkKey" style="width:auto"> Include my Gemini key</label><div class="bar"><button id="bkSave" class="go">Save backup</button></div><label for="bkLoad" class="note">Restore from a backup file</label><input id="bkLoad" type="file" accept="application/json,.json"></div>`;
    setupCard.appendChild(bk);
    // wiring
    $('swTopic').value = LSg('sw_topic', ''); try { const j = JSON.parse(LSg('sw_last', 'null')); if (j && j.lines) { $('swOut').value = j.lines.join('\n'); showChecks(j); } } catch (e) {}
    $('swGo').onclick = writeScript; $('swRe').onclick = () => { let j = null; try { j = JSON.parse(LSg('sw_last', 'null')); } catch (e) {} showChecks(j); };
    $('swUse').onclick = () => { const s = $('swOut').value.trim(); if (!s) return; $('story').value = s; try { localStorage.setItem('st_story', JSON.stringify(s)); } catch (e) {} $('story').scrollIntoView({ behavior: 'smooth' }); say('Script is in the Story box. Tap Plan shots.'); };
    $('swCopyVo').onclick = async () => { const t = voText($('swOut').value.trim() || $('story').value.trim()); try { await navigator.clipboard.writeText(t); say('Copied with voice tags. Paste it in ElevenLabs with voice Anurag 2.'); } catch (e) { $('swOut').value = t; say('Copy blocked here: the tagged text is in the box, copy it by hand.'); } };
    $('voRaw').onchange = async (e) => { const f = e.target.files[0]; if (!f) return; try { const ac = new (window.AudioContext || window.webkitAudioContext)(), buf = await ac.decodeAudioData(await f.arrayBuffer()), r = tighten(buf), blob = wav(r.out), nf = new File([blob], f.name.replace(/\.\w+$/, '') + '_tight.wav', { type: 'audio/wav' });
        const dt = new DataTransfer(); dt.items.add(nf); $('voFile').files = dt.files; $('voFile').dispatchEvent(new Event('change')); const a = $('voRawDl'); a.href = URL.createObjectURL(blob); a.download = nf.name; a.hidden = false;
        $('voRawNote').textContent = `Trimmed ${r.cut.toFixed(1)} s of pauses: ${buf.duration.toFixed(1)} s → ${r.out.duration.toFixed(1)} s, same speed. Now used as your voiceover.`; } catch (err) { $('voRawNote').textContent = 'Could not read that file: ' + err.message; } };
    $('musUse').onclick = () => useKitMusic($('musPick').value);
    $('capGem').onclick = async () => { const f = $('voFile').files[0], S = window.STUDIO; if (!f || !CAPS.voice) return say('Load the voiceover (and plan shots) first; Gemini needs the file you just picked.', 1);
      try { $('capNote').textContent = 'Gemini is listening…'; const v = CAPS.voice, w = await CAPS.transcribe(f); CAPS.gem = { voice: v, words: w }; CAPS.voice = null; $('capNote').textContent = `Gemini heard ${w.length} words; captions now show those words.`; if (S && S.T) await S.realize(false); } catch (e) { $('capNote').textContent = e.message; } };
    $('thGo').onclick = () => { const S = window.STUDIO; if (!S || !S.T) return say('Plan shots first.', 1); const i = +$('thShot').value || 0, b = S.T.beats[i]; if (!$('thText').value.trim()) $('thText').value = thumbGuess(S.P);
      const cv = $('thCv'); drawThumb(cv, b.t0 + Math.min(0.9, (b.t1 - b.t0) * 0.55), $('thText').value); cv.style.display = 'block'; S.frame(0); const a = $('thDl'); a.href = cv.toDataURL('image/png'); a.download = 'thumbnail.png'; a.hidden = false; say('Thumbnail ready (1080×1920). Tap Save PNG.'); };
    $('thAi').onclick = async () => { const S = window.STUDIO; if (!S || !S.P) return say('Plan shots first.', 1); if (!GEM.key()) { $('thText').value = thumbGuess(S.P); return; } try { const j = await GEM.ask(`Write 4 thumbnail texts for this 9:16 story short. Each 2-3 plain words, the strangest concrete thing, makes people curious, no clickbait words like SHOCKING, no emoji. Story: ${S.P.story}\nReturn ONLY JSON {"options":["",""]}`);
        const o = (j.options || []).map(String).filter(Boolean); if (o.length) { $('thText').value = o[0]; say('Ideas: ' + o.join(' · ')); } } catch (e) { say(e.message, 1); } };
    $('hkGo').onclick = hookCheck; $('bkSave').onclick = backup; $('bkLoad').onchange = (e) => e.target.files[0] && restore(e.target.files[0]);
    // keep the thumbnail shot list in step with the plan
    setInterval(() => { const T = window.STUDIO && STUDIO.T, sel = $('thShot'); if (!T || sel.dataset.n === String(T.beats.length) + T.beats[0].text) return; sel.dataset.n = String(T.beats.length) + T.beats[0].text;
      let best = 0; T.beats.forEach((b, i) => { if (/shock|scared|excited|crying/.test(b.mood) && !best) best = i; }); sel.innerHTML = T.beats.map((b, i) => `<option value="${i}"${i === best ? ' selected' : ''}>${i + 1}. ${esc(b.text.slice(0, 40))}</option>`).join(''); }, 1500); }
  patchSound(); (function w() { if (window.SOUND && window.STUDIO) patchSound(); else setTimeout(w, 200); })();
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', ui); else ui();
}
