// gemini.js (2026-12-08) — the app's free "brain": the person's own free Gemini API key, called straight from the phone browser.
// GEM.ask(prompt, images?) -> parsed JSON. Picks the best free Flash model the key can use, falls back to the next one on quota/404.
// Prompts: GEM.planPrompt (story -> full plan), GEM.fixPrompt (typed note -> patch), GEM.reviewPrompt (our frame vs Rick/Zack refs -> patch).
// The kits do all the drawing; Gemini only fills words into the kit's own fields (never free-form 3D), so quality stays the kits' quality.
(function (root) {
  const G = {}, BASE = 'https://generativelanguage.googleapis.com/v1beta/';
  const LS = (k, v) => { try { if (v === undefined) return localStorage.getItem(k); if (v === null) localStorage.removeItem(k); else localStorage.setItem(k, v); } catch (e) { return null; } };
  G.key = () => LS('gem_key') || ''; G.setKey = (k) => { LS('gem_key', k ? k.trim() : null); LS('gem_models', null); };
  // newest stable Flash first; lite / preview as fallbacks. Never image/tts/live/embedding models.
  G.models = async () => { const c = LS('gem_models'); if (c) { try { const o = JSON.parse(c); if (Date.now() - o.at < 3 * 864e5 && o.list.length) return o.list; } catch (e) {} }
    const r = await fetch(BASE + 'models?pageSize=200', { headers: { 'x-goog-api-key': G.key() } }); if (!r.ok) throw new Error(r.status === 400 || r.status === 403 ? 'Gemini says the key is not valid. Paste it again.' : 'Gemini list failed: ' + r.status);
    const j = await r.json(), ver = (n) => +((n.match(/gemini-(\d+(?:\.\d+)?)/) || [0, 0])[1]);
    const list = (j.models || []).filter((m) => (m.supportedGenerationMethods || []).includes('generateContent')).map((m) => m.name.replace('models/', ''))
      .filter((n) => /^gemini-/.test(n) && /flash/.test(n) && !/image|tts|live|audio|embed|thinking|learnlm|-8b/.test(n))
      .sort((a, b) => { const s = (n) => ver(n) * 10 - (/lite/.test(n) ? 3 : 0) - (/preview|exp/.test(n) ? 2 : 0) - (/\d{3,}$/.test(n) ? 1 : 0); return s(b) - s(a); });
    if (!list.length) list.push('gemini-2.5-flash', 'gemini-2.5-flash-lite'); LS('gem_models', JSON.stringify({ at: Date.now(), list })); return list; };
  G.last = '';
  G.ask = async (prompt, images = [], opts = {}) => { if (!G.key()) throw new Error('Add your free Gemini key first (Setup).'); const list = await G.models(); let err = null;
    const parts = [{ text: prompt }].concat(images.map((d) => ({ inline_data: { mime_type: 'image/jpeg', data: String(d).replace(/^data:image\/\w+;base64,/, '') } })));
    for (const m of list.slice(0, 5)) { try { const r = await fetch(BASE + 'models/' + m + ':generateContent', { method: 'POST', headers: { 'content-type': 'application/json', 'x-goog-api-key': G.key() },
          body: JSON.stringify({ contents: [{ role: 'user', parts }], generationConfig: { responseMimeType: 'application/json', temperature: opts.temp ?? 0.5, maxOutputTokens: 8192 } }) });
        if (r.status === 429 || r.status === 404 || r.status === 503 || r.status === 500) { err = new Error(r.status === 429 ? 'Free Gemini limit reached for now. Wait a minute and try again.' : 'Gemini busy (' + r.status + ').'); continue; }
        if (!r.ok) throw new Error('Gemini error ' + r.status + ': ' + (await r.text()).slice(0, 160));
        const j = await r.json(), txt = ((j.candidates || [])[0]?.content?.parts || []).map((p) => p.text || '').join(''); G.last = m;
        return G.json(txt); } catch (e) { err = e; if (/key/.test(e.message)) break; if (!/busy|limit|JSON/.test(e.message)) break; } }
    throw err || new Error('Gemini did not answer.'); };
  G.json = (txt) => { let s = String(txt).trim().replace(/^```(?:json)?/i, '').replace(/```$/, ''); const a = s.indexOf('{'), b = s.lastIndexOf('}'); if (a < 0) throw new Error('Gemini gave no JSON.'); return JSON.parse(s.slice(a, b + 1)); };

  // ---------------- the kit's vocabulary (filled from the live kits at boot, see studio.js)
  G.V = { rooms: [], places: [], times: ['day', 'golden', 'dusk', 'night', 'storm'], roles: [], types: ['place', 'cause', 'insert', 'reveal', 'impact', 'threat', 'dialogue'],
    moods: ['calm', 'curious', 'tension', 'shock', 'scared', 'relief', 'happy', 'sad', 'angry', 'smug', 'excited', 'nervous', 'determined', 'confused', 'proud', 'crying'], arms: ['none', 'hip', 'point', 'holdUp', 'cheer', 'out', 'chin', 'mouth', 'cross', 'wave', 'thumb'],
    sizes: ['auto', 'WS', 'MS', 'MCU', 'CU'], focus: ['lead', 'friend', 'prop', 'two'], sfx: [], amb: [],
    outfits: ['tee', 'hoodie', 'overalls', 'suit', 'trench', 'lab', 'toga', 'vest', 'pilot', 'school', 'dress'], hats: ['none', 'cap', 'fedora', 'hardhat', 'straw', 'pilot', 'beanie', 'tophat', 'flatcap', 'bowler'],
    hair: ['hair', 'bald', 'bun', 'long', 'pigtails', 'curly', 'spiky'], held: ['none', 'phone', 'scroll', 'book', 'coffee', 'briefcase', 'clipboard', 'magnifier', 'wrench', 'pitchfork', 'flask', 'pipe', 'coin'] };
  const STYLE = `STYLE (Rick's Clips / Zack D Films shorts, measured): 9:16, narrator talks ~2.8 words a second, one clear idea per shot, the picture explains the words through a plain human action.
Most shots are medium (MS) or medium close-up (MCU) with the face big; close-up (CU) only on the punch or the biggest reaction (max one per 6 s); WS only to say where we are.
Faces react only to something on screen. Mouths move only when a person speaks a quoted line. Camera always moves slowly (never parked); max 3 cuts.
Never cartoonish: no crowds of tiny people, no speed walking, no random effects. One big story object near camera when the story has a thing.`;
  const vocab = () => { const V = G.V; return `rooms: ${V.rooms.join(', ')}
outdoor places: ${V.places.join(', ')}
times: ${V.times.join(', ')}
roles: ${V.roles.join(', ')} (or "lead" = our channel lead)
beat types: ${V.types.join(', ')}
moods: ${V.moods.join(', ')}
arms: ${V.arms.join(', ')}
shot sizes: ${V.sizes.join(', ')}
focus: lead (main person), friend (second person), prop (the story object), two (both people)
sound effects (ids): ${V.sfx.join(', ')}
ambience beds (ids): ${V.amb.join(', ')}`; };
  G.taste = () => { try { return JSON.parse(LS('taste_notes') || '[]'); } catch (e) { return []; } };
  const tasteTxt = () => { const t = G.taste(); return t.length ? `\nTHE PERSON'S STANDING NOTES (always follow): \n- ${t.slice(-25).join('\n- ')}` : ''; };

  G.planPrompt = (story) => `You plan a short animated story reel. The app already has a set builder, a cast builder, props and an acting/camera kit; you only choose words from the lists.
${STYLE}${tasteTxt()}
ALLOWED VALUES
${vocab()}
Return ONLY this JSON:
{"set":{"where":"one room or outdoor place from the lists","time":"one time","describe":"6-12 words: the place, its job, its mood","signs":["0-2 short sign texts that tell the story, e.g. LOTTERY or OPEN 24H"]},
"people":[{"word":"the word the story uses (chef, boss, I, he)","role":"one role from the list"}],
"objects":["0-4 concrete nouns from the story the viewer must SEE (soup, pot, ticket, car, dog)"],
"ambience":"one ambience id or none",
"beats":[{"text":"exact narration words, in story order","type":"beat type","mood":"main person's face","focus":"lead|friend|prop|two","talk":false,"speaker":0,"arms":"arms value for the person in focus","size":"shot size or auto","sfx":["0-2 sound ids that match an action in this beat"],"scene":"short place name where this line happens (2-3 words; beats in the same place share the EXACT same string)","where":"one room or outdoor place from the lists for this line","time":"one time for this line","hero":"the concrete object this line names (one of the objects), or empty","action":"2-5 word verb phrase for what happens on screen in this line","camTarget":"lead|friend|hero|two|place"}]}
RULES: people = max 2, the first is the main person (people[0]); a narrator "I" or no person = role "lead". Split into beats of one clause (1-4 s, 5-16 beats). Every story word appears once, in order. talk=true only when the beat has a quoted line someone says; speaker 0 = people[0], 1 = people[1]. First beat hooks (the strangest moment); the last beat lands the twist with a clear face. Use friend focus only if there are 2 people.
Every beat also carries its place and job: scene + where + time = where and when the line happens (a story that moves between places keeps each place's beats together, and beats in the same place share the exact scene string); hero = the object the line names; action = the short verb phrase; camTarget = what the camera is on: lead (the main person), friend (the second person), hero (the story object), two (both people), place (the location itself, e.g. when the line names or moves to a place).
STORY:
${story}`;

  G.fixPrompt = (note, ctx) => `You fix ONE shot of an animated story reel. The person looked at the attached frame and typed a change. Turn it into a patch of the kit's fields. Change ONLY what the note asks.
${STYLE}
ALLOWED VALUES
${vocab()}
CURRENT (shot ${ctx.i + 1} of ${ctx.n}):
${JSON.stringify(ctx.cur)}
Shot fields you can set: size (WS|MS|MCU|CU), headH (head height as share of frame, 0.04-0.32), x (0.2-0.8 where the face sits left-right), y (0.35-0.55 face height, smaller = higher), bear (-60..60 degrees, camera angle around the person), elev (-0.2..0.8, camera height: higher = looking down), dir (1 push in, -1 pull out), orb (-8..8 degrees per second slow orbit), cut (true/false), two (true = keep both people in frame).
Beat fields: text, type, mood, focus, talk, speaker, arms, sfx.
Whole-video fields (only if the note is about the whole video, the place or a person's look): set {where,time,describe,signs}, people[i].o (partial costume: outfit, hat, hairStyle, hair, top, pants, shirt, tie, beard as "#hex" or names from the lists), people[i].held, objects, look {bright -0.15..0.15, sat -0.3..0.3, contrast -0.2..0.3}, hero (true/false big story object near camera).
Return ONLY JSON: {"shot":{...only changed shot fields},"beat":{...only changed beat fields},"all":{...only changed whole-video fields},"say":"one short plain sentence of what you changed","remember":"if the note is a general taste rule worth applying to every future video, write it as a short rule, else empty"}
NOTE FROM THE PERSON: ${note}`;

  G.reviewPrompt = (ctx) => `You are a strict director comparing OUR frame (first image) with frames from the reference channels Rick's Clips / Zack D Films (the other images, same shot type). Do not praise. Find the 1-3 differences that matter most for looking professional and not cartoonish (framing, face size, where the face sits, empty floor, camera angle, light, colour, clutter, what the action reads as), and fix them with kit fields only.
${STYLE}
Measured numbers for our frame vs the reference range: ${JSON.stringify(ctx.miss)}
CURRENT shot ${ctx.i + 1}: ${JSON.stringify(ctx.cur)}
Fields you may change: shot {size, headH 0.04-0.32, x 0.2-0.8, y 0.35-0.55, bear -60..60, elev -0.2..0.8, dir, orb -8..8, two}, beat {mood, arms}, look {bright -0.15..0.15, sat -0.3..0.3, contrast -0.2..0.3} (look changes the whole video: only if every shot needs it).
Return ONLY JSON: {"diff":["short plain difference 1", "..."],"shot":{...},"beat":{...},"look":{...},"say":"one short sentence of what you changed"}`;
  root.GEM = G;
})(window);
