# One set per scene segment — summary

Goal: in the cloud renderer, each run of consecutive beats with the same `beat.scene` gets its own set (max 4 segments), rendered as its own clip through the existing pipeline, joined with 0.35 s crossfades; voice/music mix and captions stay on the global timeline. One-scene stories keep the current single-set path. No workflow files touched, no new deps.

## app/studio.js

- `sceneSegments()` — groups `P.beats` into runs of consecutive beats sharing the exact `scene` string; while more than 4 runs, the shortest run merges into its shorter neighbour. Empty scene strings all match, so plans without scenes give 1 segment (old path).
- `realizeSegment(i, lead)` (new page function on `window.STUDIO`) — builds ONE segment as its own set:
  - spec like `specFrom` but from the segment: `SETGEN.fromText(`${describe} in the ${where} ${time}`)` with the same ROOMS/PLACES/time/signs/seed handling, using the segment beat's `where`/`time`.
  - SAME cast for the whole story (`castFrom(P)`; CASTGEN dressing is seeded, so the lead looks identical in every set).
  - props from that segment's `hero` words (falls back to `P.objects`/story text when a segment names no hero; Poly-registered words work as before).
  - beats re-timed from 0 on the global voice-stretched clock, shifted by `lead` (the 0.35 s crossfade pre-roll for every clip after the first — the fade eats idle pre-roll, not story beats, so the joined video stays in sync with the mix).
  - existing camera kit (`applyShots`, now taking the segment's beat list so per-shot fixes keep mapping correctly); the first shot of each segment is forced to the widest size (WS) unless the beat has an explicit shot-size fix. Skips `QG.autofix` (it would rebuild the whole-story timeline and wipe the segment).
- `wordAt` gained `SEGOFF`/`CAPB`: while a segment is on screen, captions still look up words on the GLOBAL timeline (voice `CAPS` times + global beats), so caption look and sync are unchanged. `realize()` resets both, so normal app use is untouched.
- `window.STUDIO` now also exposes `sceneSegments` and `realizeSegment`.

## render.js (root — the renderer that really runs)

- After the Poly Pizza block: `STUDIO.sceneSegments()`; 1 segment = exactly the previous single pipeline.
- Multi-segment: for each segment `STUDIO.realizeSegment(k, k ? 0.35 : 0)`, frames pumped with the same `STUDIO.frame(t)` loop (captions burned with global beat times) into `reel_seg<k>.mp4` (libx264 crf 15), then:
  - join: one `ffmpeg -filter_complex` chain of `xfade=transition=fade:duration=0.35` (offsets chained from the actual per-clip frame counts; no hard cuts), re-encoded with the previous output settings (crf 17, preset slow, yuv420p, faststart);
  - then the already-captured global voice/music mix is muxed over the joined video (`-c:v copy`, aac 192k, `-shortest`); without a mix the joined file is copied to the output. Temp clips are deleted.
- Shared frame-pump helper `shoot()` used by both paths; ffmpeg failures now fail the render with a clear message.

## app/render/render.js

- Same two changes mirrored (it keeps its local offline-plan variant of the setup lines); the render workflow copies the root render.js over it for cloud runs anyway.

## Verified

- `node --check` on `render.js`, `app/render/render.js`, `app/studio.js` (and `app/render/fetch_props.js` unchanged) — all pass.
- Grouping/merge and the xfade offset math were simulated in Node: segment first-beats land on their global times within 1 frame, joined duration equals the global duration within 1 frame; 6 scene runs correctly merge to 4; alternating scenes preserved as separate segments.
- Not run end-to-end here (needs Chrome + ffmpeg + the render workflow).
