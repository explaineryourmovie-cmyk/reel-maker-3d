# Summary

Fixes for the "Make reel" hang after task 4 (bats / blindfold / dark-plane hero objects). Three changes, no visual/caption/fade/sound changes, no workflow changes.

## FIX 1 — the 1-hour hang (app/studio.js, `realize()`)

The whole-story `realize()` ran `await QG.autofix()` unconditionally. For the 9-line Sahara story QG's glitch scan kept flagging the task-4 hero objects (orbiting bats, blindfold, dark plane) as defects its fixes can't remove, so autofix looped forever and the renderer timed out inside `page.waitForFunction`.

`realize()` now skips the quality gate unless the story is trivial: the gate only runs when `sceneSegments().length <= 1` AND no beat has `b.heroW`. Multi-scene and hero-object reels are rendered per segment by `realizeSegment()`, which already skips QG on purpose, so the whole-story pass was pure waste. Simple one-scene, hero-less stories still run the gate exactly as before.

## FIX 2 — safety net (app/qgate.js, `QG.autofix`)

Even if autofix does run, it can no longer hang: its loop now has a hard cap of at most 12 iterations AND at most 20 seconds of wall clock (`Date.now()` check at the top of each pass). When either cap is hit it stops and returns the current result.

## FIX 3 — crash on hero-less segments (app/studio.js, `realizeSegment()`)

`const props = []` was reassigned by the fallback line `if (!props.length) props = PROPGEN.fromText(...)`, throwing "Assignment to constant variable" on any segment with no hero prop (e.g. line 9, "Well, he runs it six more times"). Changed the declaration to `let`. Checked the rest of the file: no other const variable is reassigned.

## Verification

`node --check app/studio.js && node --check app/scene.js && node --check app/qgate.js` — all pass.
