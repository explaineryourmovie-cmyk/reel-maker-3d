# Poly Pizza props for kit misses — summary

Goal: when a beat hero (or plan object word) has no match in the prop kit, download a free model from Poly Pizza and use it. No workflow files touched; no new deps.

## New file: app/render/fetch_props.js
Node 20, global `fetch`, no deps. Exported `fetchProps(words)`:
- For each word: `GET https://api.poly.pizza/v1/search/<word>?limit=8&format=glb` with `X-Auth-Token: POLY_KEY`.
- Picks the first result with `Licence` CC0 (else CC-BY) and tricount < 30000, downloads its `Download` URL, sanity-checks the `glTF` magic bytes, saves to `vendor/props/poly/<word>.glb` (filename: lowercase, non-alphanumerics to `_`, max 48 chars — the same rule `PROPGEN.load` uses to find the file).
- Appends `{word,title,creator,licence,url}` to `vendor/props/poly/credits.json`; skips words whose .glb already exists (returns them as `cached` so they still get registered in the page).
- Never throws: per-word errors are logged and collected in `failed`; with an empty `POLY_KEY` it returns `{skipped:true}` quietly.

## app/scene.js
- `PROPGEN.addPoly(word)`: unshifts one TABLE entry `{re: \b(word…)\b, kind:'poly', ref:word, where:'floor', h:0.5}` so `PROPGEN.fromText` matches the word in the story like any kit prop; dedupes, escapes regex characters, multi-word phrases match across whitespace.
- `PROPGEN.load` handles `kind:'poly'` → `vendor/props/poly/<fileSafe(word)>.glb`, same toon-material traverse as `gltf` (scale-to-fit already happens in `PG.inst`).
- `PROPGEN.hero` and the `ACT.load` fallback check accept `poly` props as the hero (so no fallback crate is added when a poly model exists).

## app/studio.js
- New `missingWords()` (run on every `realize()`): collects `beat.hero` phrases (≤3 words) and `P.objects`, keeps those for which `PROPGEN.fromText(word)` finds no kit prop; exposed as the page value `STUDIO.missing`.

## render.js (root — CI copies it to site/render/render.js) and app/render/render.js
- After the plan exists: reads `STUDIO.missing`, runs `fetchProps` on them (skipped with a log line when `POLY_KEY` is empty), calls `PROPGEN.addPoly(word)` in the page for every downloaded/cached word, then `STUDIO.realize(true)` so the props are realized into their beats. Wrapped in try/catch — poly problems never fail the render.
- At the end writes `credits.txt` next to `reel.mp4`, listing every CC-BY model used (title, creator, licence, url). CC0 models need no credit, so they are omitted.

## Verified
- `node --check` passes on all five edited/created JS files.
- fetch_props smoke-tested with a mocked Poly Pizza API: prefers CC0 under 30k tris, rejects oversized models, validates the .glb magic, caches, appends credits, and skips quietly without a key.
- addPoly/fromText regex behaviour tested (dedupe, word boundaries, multi-space phrases, regex-safe words, no false matches).

Not verified here: a real end-to-end render with a live POLY_KEY (no key in this environment); camera, captions, sound and look are untouched.
