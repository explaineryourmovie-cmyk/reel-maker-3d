# Summary of changes

## STEP 0 — unpack the app
- Unzipped `app-part1.zip` + `app-part2.zip` into `app/` and deleted both zips. The app has no `parts/` folder or `build.sh`; `scene.js` is prebuilt.
- `.github/workflows/render.yml`: the "Unpack app" step now does `mkdir site && cp -r app/. site/` instead of unzipping; the `render.js -> site/render/render.js` copy step is unchanged (it still runs after the copy, so the root `render.js` wins).

## Per-beat plan fields (scene / where / time / hero / action / camTarget)

### app/gemini.js
- `GEM.planPrompt` extended (all existing fields and RULES kept): each beat in the returned JSON now also carries `scene` (short place name; beats in the same place share the EXACT same string), `where` (one room/outdoor place from the lists), `time` (one time), `hero` (the concrete object the line names, or empty), `action` (2-5 word verb phrase), `camTarget` (lead|friend|hero|two|place), plus one added RULE paragraph defining them.

### app/studio.js — `cleanPlan()`
- Validates the new fields: `scene` trimmed (max 40 chars), `hero` trimmed (40), `action` trimmed (60), `time` must be in `GEM.V.times` else falls back to the story set's time (else 'day'), `camTarget` must be lead|friend|hero|two|place (default 'lead').
- `where`: exact vocab value kept; unknown value resolved to the nearest `GEM.V.rooms`/`GEM.V.places` entry by word match (shared-word count, words longer than 2 chars); if nothing matches, falls back to the story-level `set.where`.
- Missing `scene` defaults to the beat's `where`, so beats in the same place always share the exact string.
- camTarget mapping: `hero` -> `focus = 'prop'` (insert on the story object); `place` -> focus kept, `beat.wide = true`.

### app/studio.js — `offlinePlan()` (no key / Gemini failure)
- Still builds beats from `ACT.fromText`; now also fills per beat: `scene`/`where` from `SETGEN.fromText(beat.text)` when it finds a place, else the previous beat's place carries over (seeded by the story-level place); `time` only moves when the line itself names a time (SETGEN.fromText defaults to 'day'); `hero` = first prop word present in the line; `camTarget` derived from focus (prop->hero, friend, two, else lead).

### app/studio.js — `applyShots()`
- A beat with `wide: true` (camTarget 'place') gets the widest size through the normal per-shot override channel (`size 'WS'` -> `headH 0.05` from the existing `SIZE_H` table). No camera-kit internals (camkit.js / scene.js camera) touched; captions, sound and look untouched.

### app/scene.js (one targeted line)
- `SETGEN.fromText` now records `SG.lastHit` (whether the keyword table matched this text) so the offline plan can tell "names a place" from the 'shop' default.

### render.js
- After planning, logs one line per beat: `beat N: t0-t1s time=… scene=… hero=… action=… camTarget=…` (time read from the timeline, plan fields from `STUDIO.P.beats`).

## Verification
- `node --check` passes on `app/gemini.js`, `app/studio.js`, `app/scene.js`, `app/camkit.js`, `render.js`.
- `cleanPlan` and `offlinePlan` were extracted and unit-tested in Node with stubbed vocab/kits: nearest-word where matching, story set.where fallback, hero->focus 'prop', place->wide with focus kept, offline place carry-over and time carry-over all verified (temporary test scripts removed afterwards). The browser render path itself was not run in this environment.
