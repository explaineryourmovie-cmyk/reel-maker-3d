# Per-beat casting, per-beat hero objects, sky/tomb set rules

Fixes three rendering bugs in the multi-scene reel path, validated against the 9-line
Sahara test story. Look, characters, captions, fades and sound mix are unchanged.
Only `app/scene.js` and `app/studio.js` were modified (both pass `node --check`).

## FIX A — characters appear only from the line that names them

- `ACT.beatCasts(T)` (scene.js) builds a per-beat `cast` list on each beat: the lead
  (cast 0) is in every beat; any other character is added only from the first beat
  whose line names them (their role word, pluralized, plus resolving she/her for
  female words like girl/woman/wife). A character never named by word falls back to
  the old always-visible two-card behavior, so one-place stories keep working.
- `ACT.frame` now shows only the characters in the current beat's cast
  (`C.cust.visible` per beat, max 2 visible).
- First appearance is staged as a reveal: `A.build` records a `T.spots[1]` position —
  the friend stands ahead of the lead at a distance (e.g. the girl in the distance at
  "footprints lead him to a little girl"), `A.posAt` honours it from that beat on,
  `A.planWalks` no longer walks the friend in before their beat, `A.prep` fits a
  two-shot only when both are actually in that beat's cast, and the reveal beat gets
  focus 'friend' so the camera moves lead -> girl.
- studio.js: `castFrom(P, people, fill)` now takes a per-segment people subset, and
  `peopleFor(beats, all)` picks which non-lead person the segment's lines name.

## FIX B — each beat shows the object its line names, with the right action

- studio.js: `heroOf(b, known)` picks the plan's `hero` field or the last
  kit/poly noun in the line; `timeBeats` stamps `heroW` on every timed beat;
  `realizeSegment` builds per-beat props from the re-timed beats' `heroW`
  (bottle, bats, tomb, helicopter, plane, footprints, village, soldiers, blindfold...).
- scene.js: `ACT.beatHero(T)` scans the beats, finds/creates the placed objects and
  returns per-beat entries `{from,to,mode,objs}`; `ACT.beatDraw` positions/animates
  them each frame: `near` (bottle raised beside the lead), `bats` (dark bats orbiting
  the lead's head), `blindfold` (cloth over the lead's eyes), `trail` (footprints
  leading from the lead toward the girl), `sky` (high crossing the frame).
  Objects are hidden outside their beat window.
- Fetched props that come back degenerate (no textures/normals, non-finite or
  oversized scale) are dropped — `PG.inst` returns an empty group, never a black
  blob; a fetch miss is skipped silently.

## FIX C — sky objects fly outdoors; tomb is a dark stone space

- `ACT.FLYRX` (helicopter/plane/jet/bird) forces the segment's set to an open
  exterior (desert when the story mentions desert/Sahara/dunes, else meadow) and the
  object is placed high in the sky, moving across the frame — never inside a room.
  Line 4's "helicopter ... then a plane" no longer renders parked in a brick room.
- New `tomb` room in `SETGEN.ROOMS` (dark stone walls, dim light, night view,
  windowless) plus a KEY rule `tomb|cave|shelter|crypt|burial -> interior/tomb`, so
  line 3 is a dark enclosed shelter, not a store interior.
- Different beats naming different outdoor things get different sets — the
  per-segment spec from the prior task is retained; `\bhome\b` maps to the living
  room for line 8.

## Verification

- `node --check` passes on app/scene.js, app/studio.js, app/gemini.js,
  app/render/fetch_props.js.
- Offline unit sims (beatCasts ordering, SETGEN spec detection for tomb/desert/
  village, stubbed-THREE beatHero/beatDraw windowing, peopleFor per segment) all
  pass for the 9-line test story: runner alone with bottle at line 1, girl first
  appears at line 5 via the footprint trail, dark tomb + bats at line 3, helicopter
  and plane flying in open sky at line 4, soldiers + blindfold at line 6.
- Browser end-to-end render could not be run in this sandbox (the app's boot loop
  never yields here; verified the pristine checkout hangs identically), so the
  GitHub render workflow remains the real end-to-end check.
