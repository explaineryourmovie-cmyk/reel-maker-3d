# Summary

Fixed the "Make reel" hang (stuck ~1 hour on "Building the set, cast and acting…").

## Cause

In `app/scene.js`, the helper `A.inRoom` was defined inside the body of `A.planWalks`, but `A.build` (added in task 4) calls `A.inRoom` and runs on every build before `A.planWalks` ever runs. On the first build `A.inRoom` was undefined, throwing "A.inRoom is not a function", which aborted the build and left the page's busy flag set forever, so the workflow's renderer wait timed out after the full hour.

## Change

- `app/scene.js`: moved the single line defining `A.inRoom` out of `A.planWalks` and placed it on its own line immediately before the `A.build = (beats, cast = [], props = []) =>` definition. The function body is unchanged; there is now exactly one definition of `A.inRoom` in the file, defined before both `A.build` and `A.planWalks` use it.

No other files or workflows were touched.

## Verification

- `node --check app/scene.js` passes.
- `grep -c "A.inRoom = (p, m = 0.3)" app/scene.js` prints `1`.
