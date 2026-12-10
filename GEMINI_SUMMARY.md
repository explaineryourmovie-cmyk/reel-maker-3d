# Summary

Five fixes for scene handling and prop placement in the reel (Sahara opening, stuck tomb scene, ground-bound plane, floating bottle, black-blob models).

## Changes

### FIX 1 — outdoor lines stay outdoors (`app/studio.js`, `offlinePlan`)
A beat that names no place inherited the previous beat's place, so "A helicopter flies over him", "a plane flies past" and "footprints lead him" all inherited "tomb" and rendered inside it. `offlinePlan` now tracks `lastExt` (the last open-air place the story named) and, when a beat names no place but matches a new `OUTRX` regex (helicopter, plane, flies/flying, overhead, in the sky, footprints, dunes, sandstorm, sahara, desert, lost in, outside, open sky, horizon), it snaps `where`/`scene` back to `lastExt` instead of inheriting a room.

### FIX 2 — plane no longer bleeds into the wrong scene (`app/studio.js`, `realizeSegment`)
The no-hero-prop fallback for segment props used the WHOLE STORY text, dumping the plane/helicopter into scenes that never mention one (the meadow). It now builds props from `segBeats.map((b) => b.text).join(' ')` only — this segment's own lines.

### FIX 3 — flying objects fly (`app/scene.js`, `A.beatDraw`, `mode === 'sky'`)
The old code unprojected screen coordinates, which could park the plane on the ground. The sky branch now places the object at a fixed high world Y: `x = lead.x + (u - 0.5) * 8` (crosses left to right over ~8 units), `y = lead.y + 6` (well above head height), `z = lead.z + 4`, rotated to face along its travel (`rotation.y = PI/2`). The `u3` screen-unprojection helper, now unused, was removed.

### FIX 4 — water bottle held in the hand (`app/scene.js`, `A.beatHero` / `A.beatDraw`)
Added `A.HOLDRX` (bottle/flask/canteen) and `A.DRINKRX` (drink/sip/pee forms). A beat whose hero word or text matches gets a new `held` mode instead of the generic `near` placement: the prop is scaled to hand size (0.3 u), positioned at the lead's hand (just in front, `lead.y + 1.0`), and the lead's baked arm keys inside the beat's time span are set to `holdUp` so the arm is raised. If no hero word matched, it falls back to finding a bottle/flask/canteen in the prop group.

### FIX 5 — no more black blobs (`app/scene.js`, `PG.load`)
Fetched models (Poly/vehicle GLB) whose meshes have no texture map AND a near-black base colour (r+g+b < 0.22) now get a mid-grey lit `MeshToonMaterial` (0x8a8f94) via a new `unBlob` pass, so a helicopter/plane never renders as a solid black silhouette.

Captions, fades, sound and the character look are untouched; no workflow files changed.

## Verification

- `node --check app/studio.js` passes.
- `node --check app/scene.js` passes.
