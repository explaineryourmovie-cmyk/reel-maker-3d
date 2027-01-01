# Blender stickman reel kit (2026-12-20, from the crowd-cliff remake). Generic: any ref video + our Blender scene.

## The bar (2026-12-23)
"Did you eat?" v2 (reels/did-you-eat, 48.5 s) is the START for the next reel, not the goal: "we start the bar from here and lift it more". Before the first still, write down
what the new reel does better than it in the hook, the drop, the middle and the ending. Its parts to reuse: mirror (`s_mirror`), work slams (`s_office`), rain street, mom's one long camera move, the first line coming back at the end.

## START HERE for every new reel (2026-12-22)
1. `python3 blender/tools/new_reel.py <name> <song> --from <s> --dur <s>` copies `blender/starter`: a small reel that already has every fix (live chat, planted
   feet, breathing, hands, slow-mo, swing-back, close-up, captions that fit) and passes every check. Never start from an old reel.
2. Story into `plan.json` (places, times, hits, ramps, swings, close-ups; scene.py READS these) + `scene.py` (`from reelkit import *`, sets in propkit.py).
   Answer the "human" questions in plan.json honestly: they are the things no program can judge.
3. `python3 blender/tools/run_gates.py blender/reels/<name> --stills /tmp/s` = all checks + one small still per place. Pair the stills with the ref, show the person.
4. Workflow "Blender render" runs the same checks again, stops on any FAIL, renders, then checks the finished video (out/video_check.txt). plan.json "accept" works for that check too ("FLASHES 2": reason); a red run still saves the video in out/.
Accept a FAIL on purpose: plan.json `"accept": {"EDGE CUT riv": "he leaves the frame, story beat"}`.

**New fix from the person?** Code it in the kit or as a check, add a line to `fixes.json`, add its case to `test_gates.py`, run `fix_audit.py --md FIXES.md`.
"Blender kit check" goes red if a fix is only written down. The full list: FIXES.md.
Not covered: whether the story lands, whether a joke is funny, whether the song fits, and anything not in the dump (a prop poking through a wall, ugly light).
Look base (LOCKED, person loved it): reels/crowd-cliff/blender/hall2.py = Skin+Subsurf stickmen (one template mesh per kind,
linked copies), fake beam cones (emission * (1-facing)^2.6, camera-only), ink lines from Object Index + Depth passes
(ink.py, Freestyle fails behind transparent beams), depth haze, render 2x then downscale, AgX Medium High Contrast.

## Promise and payment, on paper BEFORE any picture (2026-12-27, from the graphs of our five posted reels)
1. Write plan.json `"promise"`: ask (the question in the viewer's head), asked, turn (he hits back), paid (seconds that SHOW the promised thing; a run-up doesn't count).
2. `python3 blender/tools/story_gates.py --paper blender/reels/<name>/plan.json` must PASS before stills. run_gates.py checks it again.
3. Draw the feeling per beat from -5 to 5. Target for ~48 s: one clear picture 0, it breaks by 3, worst felt to 12, turn 13, promised thing 13-21, second low ~26, second hit ~30, small doubt ~40, full payment 45, end within a second or two.
Why: the worst loss after the hook came right after the biggest hit in ADVANCE (14 points in 4 s), MARRY ME? (10) and ALL GOOD (10), where the next scene was weaker. Did you eat? and DAD CALLING kept the energy and lost 5.
The limits (5 s, 2.4 s, 15 %, 3 s) are our own choice from five reels, not a law. Graphs: claude.ai artifact "Hook to payoff graphs", numbers in project files reels/graphs/.

## Order for a new reel (Claude writes scene.py only; everything heavy runs on GitHub)
1. `stick_track.py ref.mp4 ref_track.json --every 2`  -> hero size/pos/lean/contrast + skeleton endpoints per frame.
2. `cam_solve.py ref.mp4 ref_cam.json --vfov 50` (agents/tools) then
   `ref_camplan.py ref_cam.json ref_track.json <cuts> ref_camplan.json --lead 0.07` -> per shot 0.5 s keys (his yaw/pitch
   rates + his hero framing). Cuts from detect_cuts.py / the shot map.
3. `beat_map.py song_synced.wav beats.json --events events.json` -> beat grid, drops, actions snapped onto drops.
   (Sync the song to the ref first with waveform xcorr + speed search; see crowd-cliff memory.)
4. scene.py: `import bl_camkit; bl_camkit.solve(cam, shot, hero_fn, yaw0, pitch0)` per shot = his framing, a touch ahead.
   Acting keys at beats.json event times. scene.py must accept `--frames A B --spp N --out DIR` (writes fNNNNN.png via
   ink.py) and `--dump out.json` (joints as capsules + camera per frame, no render).
5. `bl_gate.py dump.json --cam_min 1.2 --dist lo,hi` -> collisions, camera inside/hugging bodies, framing distance. Must PASS.
6. GitHub (person's repo explaineryourmovie-cmyk/reel-maker-3d, NEVER the friend's account): "Blender gates" then
   "Blender render" (20 parallel jobs, ~1 h for 43 s at 1080). Workflows: agents/blender-gh/blender-*.yml -> .github/workflows/.
   Repo layout (person rule: Blender only under blender/): blender/tools/ (this folder), blender/reels/<reel>/scene.py, audio.wav, ref.mp4. Results: <reel>/out/ (final_1080.mp4,
   final_preview.mp4, clarity.txt, gemini_windows.md, gate.txt) read via raw.githubusercontent.com.
7. Gates on the render: `clarity_check.py ours.mp4 ref.mp4` (numbers: hero size BOTH ways (too small or too big = zoomed in, +-25%), contrast, clutter per window; FAIL lines also go to the run's summary page). Run it on the 5 s opening test first: dad-shoes v3 race shots were ~35% too big vs the ref (person: 'looks zoomed in'), and the old one-sided check never flagged it and
   `gem_windows.py ours.mp4 ref.mp4 --win 2` (BLIND Gemini A/B both orders; ours must win readability + overall in EVERY
   window). Gemini key: ~/.gemini_key locally, repo secret GEMINI_KEY on GitHub; never in files.

## ONE COMMAND (2026-12-20): workflow "Blender reel" (.github/workflows/blender-reel.yml)
Put the ref (with audio) + song in the repo, run it with reel folder, ref path, song path. It does:
shot_map.py (cuts) -> music_sync.py (waveform xcorr + speed search, out audio.wav already trimmed, reel.json trim = sound
from frame 1) -> beat_map.py -> stick_track.py -> cam_solve.py -> ref_camplan.py (analysis/ in the reel) -> copies the
template scene if the reel has none -> bl_gate (only if scene.py supports --dump; FAIL stops the render) -> calls
"Blender render" (measured frame-cost split from out/frame_cost.json, step 2 = RIFE fill, trim, master + <10 MB preview +
~20 MB final_1080_post.mp4, clarity + blind Gemini gates). Copy the ref SHOT FOR SHOT: scene.py must read analysis/*.json.
- Scene keying: analysis_js.py writes <reel>/motion/web/analysis.js (window.ANALYSIS: cuts, refplan = ref hero framing per
  0.5 s, beats/hits on the ref timeline, trim). The template scene.js uses refplan for its framing lock and beats for the end
  removals; ref cuts replace the template's shot times only when the counts match (shots are coded per index).
- Test only the opening: input seconds (default 5) renders the first N s (still split over all jobs: 5 s ≈ 20 min); seconds 0 = whole reel.

## reel_gates.py (motion gates, run automatically before every Blender render, 2026-12-21)
Put `gates.json` in the reel folder: {"ref_cuts": "5.467,...", "beats": "beats.json", "hug": "dad:mom,...", "src": "acting.py,scene.py"}.
The workflow job `motion-gates` runs `scene.py --dump` (per frame: t, cam, camb = camera before deliberate shake, set, figs joints) and
reel_gates.py; any FAIL stops the render. Checks: (1) body overlap (torso segments < 0.2 m, hugs < 0.14, heads < 0.22),
(2) camera cuts within 0.1 s of the ref cuts, (3) camera jerk inside shots (Catmull-Rom with uneven keys kinks: spl() averages +-0.25 s),
(4) footfalls (first contact after a swing) within 1.5 frames of the DETECTED librosa beat/half-beat grid: drive run phase from
bphase(t) over beats.json, never a fixed tempo (beats drift up to 5 frames), hip height from run_root (planted stance + flight arc),
(5) set changes only on ref cuts, (6) code swallowed by a trailing comment (`x = 1  # note; setcam(...)` silently drops the setcam).
Look numbers per shot: ReelMimic (blender/tools/reelmimic) vs the ref: brightness + crushed-black share per set, camera ease timing.

## Character v2 + first-render kit (2026-12-22, use for EVERY new reel)
- `stickfig.py`: THE stickman now (crisp capsule joints, grey far limbs, off-white without glow, overlapping clothes, real shoes,
  one ink id per limb). `stick_stage.py`: render set-up, lights, boxes, text, `shoot()` = render + ink. View transform Standard
  (AgX made the orange muddy). Ink 9 px at 1080 with inkz 9. Pass index 999 = never outlined (confetti, flames, gems).
- Set lesson: wall panels must abut exactly. Overlapping coplanar boxes render as black bars, gaps get an ink line.
- `edit_fx.py`: Ramps (slow-mo; acting on ramp(t), music and captions on real t), swing (camera swing-back), punch, snap.
- `first_render_gates.py` + `<reel>/plan.json`: hook caption on frame 1, under 30 s, max 1 flash, slow-mo + swing-back present,
  hits/cuts on the beat, hero size, one steady framing per place, captions safe. Runs in motion-gates before any render.
- motion-gates used `| tee` without pipefail, so a FAIL never stopped a render. Fixed 2026-12-22.

## Look rules from the ref comparison (2026-12-22, defaults in stick_stage.py / ink.py)
- Pair every still with the ref's matching shot BEFORE showing it, fix what loses, pair again.
- Bold outline only on characters (ids >= 1000), thin soft lines on sets and props (`--thin`).
- `air(png, shafts=, halos=, focus=, blur=, top=)` after `shoot()`: one light shaft or glow per shot, slightly soft background,
  smoky walls, dark top for captions. Blur stays small (.7-1.6); more washes the set out. Halos on white windows stay under .3.
- Walls muted and flat, reaching past the top of the frame. The hero keeps ONE signature colour in every scene; nothing big
  behind him shares it (truck cab, kid's shirt).
- Outdoor shots need a lit building, trees and a sunset gradient that is visible ABOVE the building, not hidden behind it.

## Story and edit rules from the MARRY ME? feedback (2026-12-22, checked by first_render_gates.py)
- Hook: one thing at a time (`hook_figs`). First the message, then where she really is.
- Chat = `('WA', {...})`, tools/chat_card.py `wa_card`: looks like the real app (status, typing, ticks, times, message bar). `min_chat` 1.2 s, captions `min_read` .85 s.
- Grind cuts are match cuts (`match` in plan.json): same pose, same spot of the frame, action carries on (hands on the sink -> hands on the bar -> runs out -> rain).
- Entering a place = one move through the door: put the street wall in front of the room set and dolly the camera through (marry-me `s_enter`).
- A wronged character must get a reaction: see, freeze, act, then the consequence. No head smear when the camera itself moves.
- Recut of a finished reel: `old(fn, k)` replays a v1 shot on the new beat grid.
- No frozen picture: `max_still` (.5 s) fails when the camera and all characters hold still. Old shots replayed on a longer beat grid run out of motion at their end, so add breathing or a slow push there. In a finished video, check with ffmpeg `freezedetect=n=0.0003:d=0.4`.
- Arms (2026-12-22, person: "the hands look so glitched"): `ik` bent the elbow UP for every figure facing right, and arms ended without hands. Now elbows hang down/behind (down and outward in front view) and every Fig has round hands with their own outline. Checked by the ELBOW and HANDS lines of first_render_gates.py. Props go behind the hand ball (+y), a phone is seen edge-on. Check hands on a zoomed crop before a full render, a full-frame sheet is too small to show them.
- Chat in a hook is live, never a finished screenshot: the card slides in, the text types in the bar (`bar`), bubbles slide in (`an` 0-1 per message), ticks change, dots, then the answer. Frame 1 shows one person and one thing; keep the rest of the set dark/hidden until it matters.
- Crazy edit (2026-12-22): `EditFX` in edit_fx.py runs on the finished frame before the captions: zoom / whip / spin cuts, colour split + punch on hits, a small pulse on every beat. Only after the drop; the story part before it stays calm. Match cuts get strength <= .25.
- Cut-ins: `close(d, loc, tgt, fov)` in marry-me/scene.py turns part of a shot into a close-up of the detail that tells the story (ring, shoes, handshake). List the window in plan.json `insert`.
- Never switch IK off in one frame: `freehand()` blends held hands into free arms. Stepping figures need a gait while they move, blend walk to stand over .3 beat.
- Longer story on the same song: play one clean 8-beat loop twice, joined at the best match around the beat. Later shots keep their clock with `late()`.
- Blind viewer: put a draft and the ref link in blender/blind/request.txt and push. blind_viewer.py has a viewer that knows nothing tell both stories back; fix what it finds confusing BEFORE the full render.
- Now automatic in every kit reel (2026-12-22, from MARRY ME? v3): the edit look runs by itself inside plan.json "montage" (`EditFX.from_plan`; "fx": {...} replaces a part, "fx": false turns it off). `close()` = cut-in without smear, `freehand()` = hands let go in a blend. One chat card for all: chat_card.py (system line = me 2).
- Render with 18 jobs, not 20: two runners stay free for scheduled jobs.

## Free extra detail (2026-12-22, detail.py, runs by itself)
- room / gym / street / store in propkit.py furnish themselves from 30-odd free models (blender/tools/packs) and draw planks, wallpaper, bricks and tiles. No AI, no Claude, about the same render time.
- plan.json: `"detail": 1` (default), `.5` = big pieces only, `0` = off. `"detail_seed": 2` = another furnished version of the same places. One shot: `room(..., detail=0)`.
- One more prop: `pack(c, 'kenney_furniture/books', (x, y, z), h=.2)`. A new model goes in as a GLB under blender/tools/packs (the full 490 are in project-files assets3d).
- Rules: props are muted and pulled toward the wall colour, thin ink only, nothing bright behind a head, curtain rod below a banner (z 2.4).
- Reels that show the gym need the credit "3D gym models: VNB-Leo" in the caption (CC BY 4.0). The rest is CC0.
- Not used: Infinigen and Poly Haven look realistic, so they would clash with this look.

## Drop and zoom edit (2026-12-22, MARRY ME? v4, the person asked for a harder edit)
- The drop needs contrast BEFORE it: dark, cold, red heat on the beat, cut-in on two hands, picture sinks to black for 3 frames. On the beat: light breaks in, camera rips out from the hands, he is yanked into the air, everything hangs half a beat, then lands on the next beat. Copy `s_drop` in marry-me/scene.py.
- `bursts` in EditFX / plan.json fx = shock ring + streaks. One per reel at full strength.
- `stepz(r, [30, 28, 25, 15, 11])` = one harder zoom per beat with a small overshoot. Hits may be `(strength, degrees)` for a sideways kick; alternate the sign.
- Anything glued to the picture (steam) is painted BEFORE EditFX, only captions after it.

## Before anything is built, and calmer cuts (2026-12-22, DID YOU EAT?)
- Order: story on paper -> score against the ref row by row (hook, middle, drop, relatable, ending, shareable), each with its reason and where the ref still wins -> the person sees it -> stills -> their go -> render. A score judges the idea, it does not predict views.
- MARRY ME? v4 verdict: great, but some transitions tried too hard. Default is a clean cut on the beat. Use a whip or zoom only when a body or object already moves that way, strength .3 to .45, a handful per reel.
- Every prop must be named at a glance. Test it small (330 px wide still). If it needs a caption to be understood, change the prop.
- Low point: show it in the same room as the hook, emptier and darker, and let the relationship (a text) get him up, not willpower.
- New props in propkit.py: noodles, plate, chicken, pizza, cvsheet, bin_, bag, cart, wheel, neon, ashtray, cigarette, Mum. Seen through a phone: `phone_view` in captions.py.
- Write mkplan.py with beat numbers, not seconds: a new song then only needs a new beats.json and drop beat.

## Rich look, no blocks (2026-12-22, DID YOU EAT? stills v2)
- `from rich import *` after reelkit. Call rich_room / wet_street style sets instead of plain boxes: soft edges, worn paint, wood grain, real windows with somebody's life behind them. Keep scratches faint, strong ones look like cobwebs.
- Food must read at 330 px: fork lifting noodles, pack with the name on it, rim pattern on the plate. An empty plate needs its own close-up from above, nothing near it.
- Rain(c, n) falls, crowns and rings by itself; burst() for a foot or a fall. Pass acting time so slow-mo hangs the drops. Water you see big must be round (_tear, icosphere), low-poly balls look like broken glass.
- Side view hides flat things (tie, paper, phone): turn them toward the camera (Tie.face).
- Falling things (2026-12-23, person: "looks fake"): bake them with physics.py (example reels/did-you-eat/bake.py), release at (beat time - F.hit) so the first touch lands on the beat. Commit the json.
- Breaking mirror (2026-12-23, person on version 1: "cartoonish, just cracking from the middle, no impact"): somebody HITS the glass on the beat (class Punch in reels/did-you-eat/scene.py), shatter.crack() starts at the fist and off the middle, pieces slip and fall per beat, cut kind `shatter` in plan fx = 3D pieces hang one beat in slow motion. Render the last mirror frame once with GLASS_OUT=<reel>. Once per reel. No extra story prop (letter, phone) in the mirror shot. The version the person asked for next (blood, more crazy, more emotion): a punch per beat left and right, class Punch(hurt) for split knuckles, crack(blood=, mem=) for a small smear on the glass and pieces that show a memory, flicker() for the lamp, one hard spot in a dark room. The memory is the reason for the last punch. Keep blood small, Instagram hides gore. Round 3 (after a hard critique): mom in many small pieces did not read, so crack(big=) shows the memory in one or two big clean pieces, no hands over the face, held 2 beats, with one thing happening in it (a tear falls) while everything else stops. Hits grow (pw), the body sways into the hitting side, the head hangs between hits, camera moves in only for that moment, the song goes under water and comes back with the last hit.
- Into a phone call without a stop (2026-12-23, person: "it gets stuck for 0.1 second"): zoom with even speed on the eye (fov = a * exp(-b * x^2)), save the last frame as hand.jpg + hand.json {c, a}, then caption PHONE with hand=<reel>, k0, k1 carries the same speed on (captions.phone_open). Never cut from a moving camera to a still one.
- Tears (2026-12-23, person: "dropping from the sky"): a drop starts at the front edge of the face that is on screen, and a close-up of the plate keeps the crying face in the picture (fov 9, not 5).
- `post=[fn(path)]` in a scene's dict paints on the picture before the edit look, so it moves with the picture.
- The saddest moment gets one slow camera move without a cut and no effects. Follow the tear.
- Phone in a hand (2026-12-23, person: "phone holding glitch"): `q = grip(h.J['nh']); ph(q, (0, 24 * D, 0))` and always `held=[('phone', 'hero', 'n', q)]`. Tilt is positive (top leans away from the face), 88 degrees lies on a table. The gate NOT HELD allows .13 for a phone. Thin metal (fork) is drawn without an ink line, a thin line breaks into dots.
- Props that change hands: check the arm can reach (about .55 m from the shoulder), else the paper floats. Put the bin or desk where the hand really is.
- Song words for free: put the path in tools/post/song_words_request.txt and push, answer = *.words.txt. Slowed vocals transcribe badly, trust lines that repeat at two speeds.

## Transitions and beat zooms (2026-12-22, from MARRY ME? v4 -> DID YOU EAT?)
- Why some v4 cuts looked off: the frame on the cut was sharp and one jump away between two blurred frames; zooms grew into the cut and shrank out of it; strong effects sat where nothing moved. EditFX now blurs that frame and keeps one direction. plan.json fx cuts need a reason (gate FX REASON), strength max .6.
- Match shapes first (plate -> bowl, CV -> CV): no effect at all there. Else continue the movement: runs right = whip, paper or tie falls = drop, arms up = rise, push into a screen = zoom.
- The mirror zoom people loved = stepz(r, [(beat, fov), ...]): something must hit on each beat (a fog word, a NO letter), closer each time, last one tightest. One such moment per reel, about 1 s before the turn.
- Before the full render: motion test (motion_test_request.txt, small and free), then look at 9 frames around every cut and at each hit.

## Two renderers, one look (2026-12-23)
Two surfaces in exactly the same place (rug corner tiles, awning scallops) gave black dots on GitHub's processors and were clean on Kaggle's graphics cards. So: never build two boxes in one place (offset by 1 mm), and never mix frames from both inside one reel without comparing a still of EVERY set (mean difference under .1, look at the difference picture). Everything on Kaggle: `.github/workflows/blender-patch-frames-4.yml` + `patch_request_4.txt` renders any ranges on two machines and stitches them with earlier runs, about 4 to 8 s a frame.

## After the biggest hit, nothing may stand still (2026-12-23)
Person on the scene after the mirror: "it rised to the peak then stopped at still". The new place must already be moving when we see it, with the SAME body part and direction as the hit (fist through the glass, fist slams the paper on the desk), an event on every beat that gets faster, one shot with the camera closing in, and an exit that carries on (into the bin, out into the rain). A calm talk scene never follows the drop. See s_office in reels/did-you-eat.

## Light the story (2026-12-22, lightkit.py + light_judge.py, tested on the mom reel stills)
- Each scene: `dim()` the flat fill, one `pool()` from a lamp you can see onto the story point, a `rim()` from the window or street lamp side, then warm where love or hope is and cold elsewhere. Every light has a story job.
- Light may change on the story beat: the tube dies on the rejection, mom's text turns the phone from blue to warm.
- The time in a chat must match the window (18:00 = golden hour, not night). A lit doorway is gold, not lemon: `hall=(1,.5,.2), hall_e=.75`.
- Wet road: rims and fills need `visible_glossy = False`, else a grey sheen pulls the eye. Smoke halos over white paper stay under .2.
- Judge: put stills + `stills.json` in blender/light and push; workflow "Blender light judge" writes the notes in its summary. Numbers only: `light_judge.py stills.json`.
- Limits: the numbers also flag windows and lamps that are fine; ShotVL (Vchitect/ShotBench) only answers two things well, where the light comes from and what you look at first: if that is not the story point, relight. Not a gate. Always look at the before/after pair yourself.

## The hand grab, one shot without a cut (2026-12-23, reels/dad-calling, 8.6 s test clip)
- Map the song first and let IT choose the staging: the bass of FALL FROM THE SKY PT.2 dies at 32.8 s and comes back at 35.135 s. He goes under water exactly when the bass goes, so the hush sounds like water in his ears, and the hand lands with the bass.
- Two worlds in one shot: two collections (street, water), only the one the lens is in renders, and `fxgrab.waterline` wipes between them with a wavy line while the camera really crosses z = 0. Not a hidden cut, one path of one camera.
- Closing bars = `shatter.lids`, one step per heartbeat. Last frame before the drop saved with GLASS_OUT=1 (glass.jpg), then `lids_burst` breaks it. Works; render that one frame again after every change of the scene.
- Impact without a freeze: frame 0 light through the slit, frames 1 and 2 two-tone manga pictures (dark on light, then light on dark), from frame 3 colour with speed lines while he is already flying up.
- `handkit.py`: hands with fingers (`Grip.wrap`), forearm with boxing tape (`Taped`). Only for shots where the hand is the story. Every finger outlined in the close-up, one outline in the wide (`fine()`), otherwise it looks like a skeleton hand. Bend the hand round the thing it holds, and let the other hand close too.
- Camera keys with `K()` stop at every key. For a travelling camera use `Sp()` (reelkit): same keys, never stops.
- A big mirror puddle in the foreground doubles the concert lights and gives him something to sink through.

## The hand grab, ROUND 2 (2026-12-23): what the person rejected in the puddle version, and the rule for each
The section above (puddle, two worlds, shattering bars) was REJECTED. Keep only: song map, `Sp()`, `handkit`.
- Nobody goes through the ground as a metaphor. Write WHO CAUSES each step before building anything: shoved -> rings -> ashamed -> heel slips -> falls -> caught -> dragged.
- Rain and wet ground = `wetkit.py`: `Storm` paints the rain after the render, behind things by depth and bright only near a lamp; `wetstone` + `tick(a)` make rings that bend the reflection. The camera must look down enough (about 20 degrees) or the puddle mirrors only the wall foot.
- Light only from lamps the viewer sees. Character `emit` .03, not .16, else no shadow lands on them. One strong colour per sad scene.
- Neon = one glass tube per stroke (`neon` in dad-calling/scene.py), never a font outline.
- A pull has weight when both lean AWAY from each other and the arms make one straight line.
- The call needs the camera: phone in front and sharp, everything else soft.

## A packed concert that reads at once (2026-12-23, reels/dad-calling-opening, stills only)
- What is on a screen inside the picture is a real render of the same characters (`feed1`, `feed2` -> s1.jpg, s2.jpg), then hung in the hall with `picture()`. The phones in the crowd show the same picture.
- `cone()` = light you can see in the haze, only ever from a lamp that is in the picture (`lamps()` puts both there together). It lights nothing itself, the spot next to it does.
- Full crowd: rows of about 35 `crowdman()`, plus two dark soft heads right in front of the lens (`near_blur`). Lower the arms of everybody who stands between the lens and the story point. Nobody else wears his orange or her red.
- Mood by light: warm house lights while he is happy, off with the kiss, one hard spot on him for the "no".
- One hall and one camera axis for three pictures, so the film can push in without a cut.
- Two threads, one place: one thread owns the set, the other imports it and says what it changed.
## Animating one long shot (2026-12-23, dad-calling/scene.py: hero_at, dad_at, cam_at, legs, steps)
- Everything is a function of the beat r. Bodies: `Sp()` keys for hip, lean, neck, hands. Feet: `steps(r, start, [(lifts, lands, x, height)])` puts them on world places, `legs(hip, nf, ff, yaw, scale)` bends knee and foot to reach them. Nothing slides. Standing hips at .86 (scale 1), lower looks like broken knees.
- Hand paths must go AROUND the shoulder, never through it: through it the elbow flips in one frame. Check without rendering: `scene.py --dump d.json` and list every joint that moves more than .2 m in a frame (8 seconds for 10 s of film).
- A thing in the hand is one rigid piece with the forearm; let go = start its flight from exactly that place and angle.
- Slow motion = `ramps` in plan.json; give `Storm.paint` the speed, then the rain hangs as beads.
- Two people hugging: the arm in front belongs to the one nearer the lens, move the bodies .05 to .1 m apart in depth, else the arms cut through each other.
- Lamps with a point-sized light throw shadows that look like black holes at a step edge: `shadow_soft_size` .3 or more.
- A black dot on a white head for ONE frame = a ray slipped through a mesh point (fixed in ink.py). On every finished clip: `python3 blender/tools/dot_check.py clip.mp4`, look at the listed frames; a single bad frame is repaired with ffmpeg `delogo` (enable='eq(n,197)'), no new render.
- Black-and-white impact frames: impact.py (2 frames, then speed lines that die in 6).

## Punches that hit (DAD CALLING, comeback part)
- hitfx.py: `rip` (fist cuts the air), `dust`, `drops`, `Blood`. Dust must stay thinner than the body behind it: a white cloud over a black suit made the head look cut off. Keep k under .6 when somebody lies in it.
- An object that is shown before it is placed sits at the world centre at full size. Tie hide_render to the same beat as its placing.
- Spots on skin: ray_cast from the lens onto the finished pose, not guessed offsets.
- Black dot on a head for ONE frame = one ray slipped through a mesh point. ink.py now heals single lone pixels.
- Handing over to the next place: end on a shape (bloody fist), start on the same shape (new glove), `CARRY=frame:name.jpg` + carry().
- After merging another thread's branch look at github_frames.txt and the request files: the next push re-starts that render.
- See-through things in front (ring ropes near the lens) never as half transparent 3D: outlines turn into dashes or noise. `ghost_rope()` paints them after the ink, hidden by whatever is closer.
- Dust noise must be as large as the clouds, not a fixed grid (square blotches near the lens).
- Splicing repaired frames: ffmpeg trim + concat, never overlay with shifted time (it let old frames through). Compare every frame with its source afterwards.

## Fog and light that has a source, and a fall that hurts (2026-12-24, reels/dad-calling version 2)
- Person: "glowing without reason ... cheap". `fogfx.py` (Mist, source, capsules) replaces painted halos: the mist is lit only by lamps that stand in the scene, people throw shadows through beams. No front fill, figures emit 0, world .16, one hard lamp from above or behind. `tint` is linear light: .01 is already visible, more turns the night grey.
- A helper arrives only when he is needed. Nobody may stand in the background "already there"; show him for the first time running.
- A fall needs height you have seen before it happens (he looks over the edge first), a slip you see (close-up of the heel), limbs that lag, and something hard that stops the body (the wall, exactly on the beat after the grab).
- Contact: 4 pictures that flip black and white at the grab, 2 at the wall. Not on wide shots with two standing people: they turn into noise.
- Tears: one wet trail with a drop running down it, no ink outline. Round inked drops read as eyes.
- A hard cut inside one set = another `sub` number; change poses that do not connect (run -> dive) exactly on that cut.
- Words the person may still change (dialogue, jokes) do not belong in the rendered pictures. Keep them in a words.py beside the scene (see reels/dad-calling/words.py) and lay them over the finished frames: a new line costs seconds, not a render.
- Zoom on every beat: reels/dad-calling/beatzoom.py lays it over the finished pictures (5 to 10 % normal, 20 % on the biggest hit, tilt only in the fight, nothing on crying, hugs, phone). It crops towards the point of impact. Captions go on after it.
- "Song rise": sink the song (dull + quieter) where the picture gives a reason and let it rise INTO a beat. At most 2 or 3 per reel, the strongest one in the climax; sounds in that stretch must sink too, or nobody hears the dip. Never finish with loudnorm in one pass: it lifts the dips again. One gain + limiter (assemble.py).

## Beat length and last look (2026-12-24, DAD CALLING v3)
- One wrong digit in the beat length is heard: .508 s instead of .5054 s put the song 130 ms ahead of the punches after 50 beats. Run `python3 blender/tools/beat_drift.py song.mp3 <beat> <second of the drop>`: every row must show the same offset.
- If the pictures are already rendered, bend the song, not the pictures: resample it by 0.5 % (`song_on` in dad-calling/assemble.py) and hide the seam in a volume dip.
- A last shot that looks grey is fixed after rendering with dad-calling/grade.py: middle tones up, colours richer, white heads and the red bounce of the gloves on a face left alone.
- The last line tells the viewer one thing to do ("HUG YOUR DAD TODAY."), never a motivational quote.
## A crowd scene in motion without a cut (2026-12-23, reels/dad-calling-opening)
- `moves.py` holds only movement (who is where on which beat). Scene, sign bake, screen feed and checks all read it, so the picture on the giant screen can never disagree with the stage.
- `Walk(path, yaw, strikes)` = feet nailed to the floor in any direction, also while the body turns (the leg leans from the hip, `nroll` / `froll` in stickfig). Give the strikes in beats: every step lands on the music. `reach()` lowers the hips softly when a stride is long.
- Keep a figure's yaw between -89 and 89 degrees for the whole shot: at 90 its near and far side swap in one frame. Blend the grey far side to the body colour when he shows his front or back.
- `check_motion.py`: every joint of every frame without rendering (1 minute). It finds sliding feet, elbows that flip, hips that drop. Elbow flip = the hand passes the line "down and out" under its shoulder: keep the hand in front.
- Flexible sign: `bake_sign.py`, a sheet held only where the hands are. Air under a tilted card makes the flutter. Where it lands is searched with many throws, not placed by hand.
- Fast exit of a crowd: people have an own side and are moved away from the lane, so nobody stands in the lens and the camera can back out through them.
- Joining another thread's scene: call its own set function at its first frame and overwrite only the bodies. Then light, rain and doors match exactly. Look at both frames side by side.
- A hall behind a street wall: end its floor at its own door, else two floors lie in one place.
- Merging a branch that changed github_frames.txt starts a second full render on your branch. Look at the run list after every push and cancel it.
- A thrown prop (sign, bottle): never tune the throw by hand. Search impulse + spin with a score (crosses no railing, no body, lands face up in the free lane, readable angle); 90 s on 4 cores found one where hand tuning kept cutting through the gate.
- Make hits bigger with what is already in the scene, not with a new effect: confetti lies in the aisle by beat 9 and jumps when the sign lands and when the boot stamps (`Confetti.put`). Every flat piece gets its own height (2 to 3 cm), or they draw black dots.
- Two sets in one world: objects of set B that only exist for its mirrors (sky boards, material `skyr`) can stand right in front of set A. Compare the frame before and after every point where a set is switched on or off (here the giant screen vanished on frame 209). A picture difference sheet of ALL frames finds it, single beats do not.
- Every frame must be right when rendered alone, because machines start in the middle: never place an object inside an `if` that is only true earlier (the door leaf lay on the stairs).
- Two skins in one place (brick on wall panel) give black dots on GitHub. Lay one clean skin 2 mm in front, and hide a borrowed door leaf only when the camera can't see it.
## Two people who matter must be there, not on a screen (2026-12-24, DAD CALLING opening round 2)
- "Feels like he's in a cinema": the girlfriend and the star were small on the stage and big on a giant screen behind it. A picture of people on a screen reads as a film. Show the people themselves, close, live, and give one shot from THEIR side with the hero small between them. The screen behind a band shows light only.
- One long camera made it plain. Thirteen shots in 11 s, each cut on a beat and going to what somebody looks at or runs to; each shot starts already moving.
- Slow motion needs no new acting: `timing.py` maps beats of the song to beats of the story (SLOW). Change the speed only at whole beats, so every hit stays on the beat. The song goes dull with it and comes back on the cut (`song_shape` in mix.py).
- Tears: a drop that wells up, runs over the head and falls from the chin, with a thin wet track. No outline on them and the track lifted 2 mm off the head, or it breaks into dashes.
- Confetti near the lens covered the kiss: pieces shrink away within 2.4 m of the lens in close shots.
- Fog is measured per metre: .055 made a face 12 m away grey, .02 with stronger beams keeps the beams and the whites.

## When a scene "feels AI-made" (DAD CALLING opening, 24 Dec 2026)
Nothing is broken, but everything is too even. Check these before the person has to say it:
- Camera: a perfect glide has no operator. Add small handheld drift, less on close-ups, none on the emotional face.
- People never move in step: uneven jump heights and starts, every 4th person at half speed.
- A performer performs: sway, nod, free arm, hair and dress follow. Standing with a mic = a doll.
- Stage light moves: lamps in groups that alternate, screen steps with the beat, the follow-spot lags a little, two broken bulbs.
- No plastic shine: matte hair, woven cloth. Tears are clear water (scene.py water()), wobble on the way down, one small glint, no shadow.
- Dark patch on a face for some frames: look for confetti between lamp and face (its shadow) before you touch the face.
- Thin black line down the left or right picture edge = ink.py compared opposite edges (fixed 24 Dec). Always look at the outer 10 pixels at full size.
- Closing black bars are ONE special moment in a reel (dad's fall). Used again on the crying face the person called them unnecessary. For a quiet face shot fill the dark instead: one visible lamp behind him, fog, a rim on the shoulders, phone lights coming on one by one, tears.
### Fights and blood (DAD CALLING version 2, 24 Dec)
- A hit that is felt = slow loaded pose (~.5 s), strike in 2 to 4 frames, 2 to 4 flipping black/white/red pictures (`animefx.manga2`, frame counter from the contact), torn burst ON the knuckles of this frame (`splat` at the live fist, never at the old contact point: the target has already flown away), then .6 s of slow motion. New angle for every hit, cut on the beat.
- Write the poses in a plain clock and bend the song beats onto it with a table (WQ / BQ in dad-calling-end): slow creep, fast strike, slow aftermath, without touching one pose key.
- `bloodkit.py`: Blood3D = real drops (thrown along the punch, gravity, slow motion, stains that stay on the canvas), Cut = split brow with one line that follows the head. Drops only, no gore.
- Face close-ups under a hard ring lamp burn out: same lamps, about a tenth of the energy, for these shots only. Look for hall lamps shining into the face too. Tears without outline (pass index 999).
- Likes come at the ending: give the emotional end the most room and keep the last card about one second.
- "Only the wrist moves" (person): a punch needs the wind-up IN the picture. `pose(tw=degrees)` turns the shoulders against the hips; `drive()` in dad-calling-end/ring.py gives every hit load (sit down, lean back, shoulder back, glove far behind) and drive (hips in, lean, arm straight through the target). The camera follows the middle between both fighters, never a fixed point.
- Too long? Leave out a whole bar (4 beats) of song AND picture at the same place: CA, CB in common.py. All keys stay in song beats.
- Blood or tears on a face: sink the line into the skin (radius a little under the head's), thinner lower down, matt and dark. Standing on the skin it looks like a pipe.
- Memories: no framed panels. `memfx.py` Smoke(...) lets a picture grow out of the punch as smoke behind the people, the next punch burns it away (glowing edge, ash). Needs ZFULL=1 so ink.py saves the full depth.
- A camera that goes round a ring runs into the corner posts and side ropes: set `visible_camera = False` for them per shot (their shadows stay), never per frame, or they pop.
- The man who gets hit flies to the picture's edge: move the aim point with him within .14 beat, or his head leaves the picture in the strongest frame.
- Footwork: feet are planted, then on top a small bounce, front foot stamp, back heel turning out on each punch, stagger back when hit. Boxers who only move their arms look like statues.
- Yaw of exactly 90 degrees swaps the near and far arm: use PI/2 + .002. Arms to a fixed world point look cut off from behind; keep hand targets within reach of the shoulder and keep the gloves on.
- Tears: trail radius .0026, nearly white, sunk into the skin; .0058 in blue looked like pipes.
- Closing words go on AFTER rendering (dad-calling-end/endline.py), so they can change without a new render.
- FLASHBACKS (person rejected framed pictures rushing past: "it's like swiping"): one FULL-SCREEN memory at a time, soft, fades up and comes into focus, a hole burns into it and the next one is already behind the hole. `dad-calling-mind/flash.py` (Flash, burn, fire). At least .45 s per memory, three at most, the pain in the last one (kiss + NO. in one picture). He must stay IN the picture: one slow fall, camera falls with him, limbs trail upwards, sparks shoot up, floor appears, he catches himself and turns that into the punch. Falling out of the frame and standing in the next picture was called a glitch. `Flash.paint` gives him the memory's light and lets the floor melt into it.
- The biggest hit: ONE picture, everything stops (fire, embers, song, sounds) for .25 s, then the fist goes through it. Never a wall of four pictures. From the other side real glass pieces (shatter.cells -> meshes) still carry the picture, slow motion, then a cut on a beat.
- `from common import *` overwrites HERE: set it again after the imports. A bloodkit.Cut that is never placed sits at 0,0,0 as a red blob.

## Props that read as something else (2026-12-25, reels/all-good, found on the small stills)
- Wheels: a plain shiny disc reads as an EYE. Dark rims + five spokes (all-good/props.py `ride`).
- Scooter on its side: flat on the ground nobody recognises it. Tip it about 54 degrees, front wheel and headlight towards the camera.
- Fogged mirror: dark blue with white dots reads as a night sky. Light grey fog, few drops, highlights only on big ones (`glass_picture`).
- Envelopes: a 3D flap makes a box. Flat pocket, V flap drawn on the front, the word under it, banknotes looking out.
- Blood: drops in a row read as a pattern. One patch, one drop running down.
- Two people holding hands: both hand targets on ONE point, 5 cm apart, above the plates, or the camera shows a gap.
- Fingers seen from behind: Grip radius .031, thinner ones look like bones.

## A chat that lives: live_chat.py (2026-12-25, ALL GOOD). Use it for every message on screen; chat_card.py is only for old reels
- The line that carries the story ("last seen yesterday, 21:47") must be the only sharp thing: camera 'status' at 2.1 plus `look=[(t0, 0), (t1, 1), (t2, 1), (t3, 0)]`: the messages sink into the dark and out of focus, then come back.
- `CH = Chat(name='Mom', pic=..., show=(t0, t1), old=[...], ev=[...])` once at the top of the set, `caps=[('CHAT', CH, t)]` in upd(). The docstring lists every event. `python3 live_chat.py demo.mp4 [mom.png]` films all of it in about a minute.
- What makes it real: the pressed key lights up and pops, uneven thumb rhythm, he types the truth, deletes it, sends the lie; the bubble comes out from behind the bar and pushes the list up; clock -> 1 tick -> 2 ticks -> blue.
- The hush after a lively chat: keyboard goes down (`('keys', t, 0)`), nothing changes any more, `cam` goes in on 'ticks', then on 'status'. Only the slow push stays, so it is quiet but not a frozen picture.
- Phone in the rain: `wet=.8` and `blood=<second of the send>`. Big drops stay off the words on purpose.
- Sound: `CH.sounds()` = when, `chat_sound(CH, dur)` = the track (made here, no rights). Keep it under the song, but hear the send.
- Reading time: what he types can be read while it grows. A bubble that must land needs .6 s after the send, a line of five words 1.2 s.

## A crash that looks real (2026-12-25, ALL GOOD hook)
- Body: `reels/all-good/fallsim.py` throws a ragdoll (thousands of tries, pick one), `legs()` hangs real legs on it, `Fig.draw(joints, front, side)` draws it. Print thigh and knee angles; they must stay inside real limits.
- Look at EVERY picture cropped round the limbs at full size. Small sheets hid legs that looked like balloons, the person saw it at once.
- Blur: `mb=subs(points, t)`; never a fixed number. `onpic(p, cam)` = where a point sits on the picture.
- Props: `toss()` gives each one its own flight; test the distance to him in numbers and what it covers on the picture.
- Sound of the hit: a blink of nothing before it, impact + the same impact slowed down + 41 Hz boom + a low brass hit in the song's own notes with overtones for phone speakers, then the world dull until the next event. Keep it about as loud as the drop, not louder.

- CLOSE ENOUGH TO READ (gate CHAT TOO SMALL): the whole phone only for a third of a second, then `cam=[(t, 1.35, 'write')]` = last bubble, message bar and upper keys edge to edge, words about 70 pixels high. A short text ('I fell') bears 1.9 on 'bar', the last bubble 1.5 on 'last', "last seen yesterday" 2.2 on 'status', a missed-calls banner 1.6 on 'note'.
- He sends a photo: `('pic', t, file, clock)`, 4:3 picture made with the same scene (all-good/pay/scene.py --photo). A ring closes while it goes out. A photo of the thing says more than the message under it.
- The phone lies in a hand: it gives a little under every key, jolts on send, buzzes when a banner drops in. Comes by itself.

## Real weight: weight.py (2026-12-25, person on the first ALL GOOD clip: "the real physics is still not there")
- `spring` (a slap on the chest, a parked scooter that rocks), `settle` (knees after a landing, start it with the speed of the fall), `hop` (free flight: a jump of one beat rises 31 cm, not more), `sprint` (the first half second of a run), `Flutter` (banknotes, letters). Times in SECONDS, not beats. Worked example: all-good/scene_pay.py `paid`, `runs`, `bike`.
- Run from standing: lean 45 degrees into the first step, one foot stays planted until the hip is .4 m past it, first step short, arms against the legs. `legs2` + `foot` in scene_pay.py keep the feet on fixed places.
- A thing that falls needs a visible hit first (his foot passes it in that frame), then hop() with the landing on the beat, then it topples and rocks.
- Water: `SPL = Splash()` (wetkit.py), one `SPL.hit(second, place, strength, radius, push)` per landing or step, `SPL.depth` in `pre`, `SPL.paint(path, t, light)` in `post`. Strength 1.7 = jump into a puddle, .9 = running step, push = the way he runs away from. Never balls in 3D: the blur turns them into paper bits.
- Sitting on a bike or chair: `legs2(hip, yaw, near, far, wide=1)` leans the leg out to its place on the ground, else it cuts through the seat.
- Hands that go from the belly to above the head must swing out in front, or the elbow flips in one frame (gate POP).
- Look at the movement BEFORE rendering: `scene.py --frames a b --dump x.json`, then `python3 tools/strip.py x.json strip.jpg` draws every frame as a stick drawing in seconds. That finds bad poses, sliding feet and cut-off bodies for free.
- Evening sun that looks like gold: sun lamp low from the FRONT left (azimuth 212, 17 degrees), world light cool violet and weak, thin mist, sky colours dark and strong (strength .6): a bright sky turns grey in the grade.

## A quiet ending in one move (2026-12-25, ALL GOOD, all-good/scene_home.py)
- One camera move without a cut, and every stretch follows something: his back in the door, her photo with the candle, down over her empty chair to her full plate, along dad's arm to his face, down the same arm to his hand, back until both sit there. Nobody says what happened, the empty chair does.
- The feeling first (two hands, 2 s with nothing else), then the words over the living picture. Nothing new after them.
- `Grip.hold(p, fwd, root, O, q, thumb, fwd2)`: dad's hand lies under his son's (q = 0), turns its palm up and closes round it (q = 1). The hand on top: `Grip.lay(...)`, lifted .03 while the other one turns. Thumb over the wrist, not up in the air (that reads as a thumbs up). Finger ends short enough that both hands stay visible.
- The roll itself (palm down to palm up) happens in the air: the hand on top lifts .085, the turning one .03, its fingers curl while they point down, the thumb stays close to the fingers until the palm is up. Without that the fingers go through the plate and the thumb through the other hand. Look at every picture of the turn at full size, not at every third one.
- A hand with fingers in place of the round one gets the dirt of its arm: `muddy(W, grip)`.
- `wear.py` and everything drawn ON a figure reads the camera: in upd() work out the camera first, `look(cam, *cm); bpy.context.view_layer.update()`, then the poses and `W.put`. Otherwise the wounds sit where the camera was one frame ago.
- A wall that is only there for the lens (house front, camera flies through the door): `visible_shadow / diffuse / glossy / transmission = False`, its lamps get `light_linking.receiver_collection` (`linked()`), hide it once the camera is inside. The light in the room stays the same.
- Things that only appear later (tears, the second hand) lie at the origin until their first pose: hide them, a tear ball filled the doorway.
- Whoever stops dead: the thing in his hand does not stop. The phone flies on, lands flat, hops twice, goes dark (`comes()`).
- A phone in 3D needs a picture on its screen (`pic_missed()`), a white one reads as paper.
- What the camera passes closer than half a metre gets its own fine version: `meal()` has real grains of rice, a smooth roast and round dots, `ring` is one smooth band. The simple food stays for the wide shot.
- Rain that ends at a door: turn its lamps down over half a beat, never off in one frame, and be done when the door frame leaves the picture. After that the viewer thinks he is inside, even if the lens is still half a metre in front of the wall.
- Who stays behind while the camera goes on is taken away only when nothing of him is in the picture (gate VANISH). `GO` in `comes()`: he drifts .34 to the side in 1.2 beats, nobody sees it because the camera moves too. Keep him in `figs` until he is gone, or the gates are blind, and set `whip_max=0.` meanwhile, or his drift blurs the whole picture sideways.
- A hand that comes to comfort: one move that gets slower all the way (`Sp`, .5 s, enters at the edge of the picture, last 5 cm downwards), landing on the beat. Fast in and then waiting in the air looked mechanical.
- Sound (`sfx_home.py`): the door is the last loud thing. Then only small, near sounds: phone on wood, breath, a clock on the beat of the song that has died, two limping steps, one hand on the other. Rain through the wall needs some 2 kHz, a phone speaker plays nothing at 400 Hz.

- Rain that ends at a door: turn its lamps down over one beat, never off in one frame.
- Sound (`sfx_home.py`): the door is the last loud thing. Then only small, near sounds: phone on wood, breath, a clock on the beat of the song that has died, two limping steps, one hand on the other. Rain through the wall needs some 2 kHz, a phone speaker plays nothing at 400 Hz.

## A grind that wrecks him (2026-12-25, ALL GOOD, person: "the grind is the life of the vid, make it look as crazy as possible with him actually getting fucked up")
- Write a cost list first: beat -> what hits him -> what it takes from him for good. A shot in which nothing hits him or nothing stays is cut. The first doors (three polite handovers) were "so bad".
- Damage: `reels/all-good/wear.py`, `Wear(h, c)` once, `w.put(level 0..4, yaw, nod, t, wind=, wet=, mud=)` after every pose. Dirt, scrapes and soaked cloth live inside his materials, fixed to the body. Level 4 = everything after the grind.
- Water: `liquid.py` (`Liquid`, `fan`, `thrown`), read its head first: dark colour, two small lamps, balls stop at his body, the mud is on him in the same picture.
- Doors: hinge on the side near the camera, bright inside, dark outside; it slams on the beat and takes something (the light, his fingers, his face).
- The blow in the edit: `FX` in scene_grind.py = snap in, tip 1 to 2 degrees, colours split for 4 frames, on the strongest blows only (.6 to 1); a small punch on every beat of the work; nothing at home, so mom's table stays calm.
- Anything that turns towards the camera is posed after the camera is set: wrap the shot with `seen()`. It also adds the motion blur by itself where he moves more than 40 points while the shutter is open.
- Something odd in a still: `dev/pick.py <frame> x,y` names the object under that point. The check BODY PART FLIES (`Fig.stray()`) finds limbs that left the body.
- Sound: `sfx_grind.py`: slams sit 5 dB over the song, the song ducks a moment before each one and goes dull when he is under water or asleep.
- Test sheets: a new file name every time (an old picture with the same name fooled us twice), and look at fast shots at full size, cropped round the hands.

## A phone and a mirror are doors (2026-12-25, ALL GOOD opening, all-good/scene_open.py)
- **Through a phone from one place to the other, no cut:** `over(p)` = the camera straight above a phone that lies on a table, at the distance where its glass is exactly as big as the chat card. There `Chat(rise=False)` opens in place within .13 s; at the end it closes in place and the camera backs out of the OTHER person's phone (`repaint` its screen with `chat_pic`, so the same chat is on it). Phone pictures get no coat (`picture(..., coat=0)`), or lamps burn white blobs into them.
- **A flame in the dark:** one hand holds the lighter, the other one lies in his lap. A hand round the flame hid flame, cigarette and face together. The lamp of the flame sits 5 cm in front of it, or the cigarette's tip and the thumb burn out. `Spray(hot=True, wide=1.7)` for sparks in a close-up. The smoke he blows out rolls through the flame's light (`Smoke` + `swirl`: ridges of noise that is pushed around by slower noise = threads and eddies; plain stretched noise looked like stripes). It says "he smokes" while the camera already shows the letter.
- **Bandaged from the first picture:** after `Wear.put(1, ...)` call `clean(w)`, it hides the raw knuckles (they look like pink caps on the wrists).
- **The picture in a mirror that moves by itself:** render it as its own small scene (scene_kid.py), bake it to `pics/mem`, lay it under the fog, the wipes and the drops of the glass picture. A dark blink of the lamp (4 pictures) lets one memory become the next one, it needs no other trick.
- **Glass that bursts:** `Shards` = all pieces in ONE mesh (numpy writes the points, 300 pieces cost nothing), each front carries its part of the mirror's picture, edges ground bright and equally wide. Two flat pictures on the beat (`manga2`: first black/white, then black/orange, lamps and pictures off, only edges, fist and sleeve shine), then slow motion in full colour. Five big pieces hang in front of the lens with readable memories; they must be memories of the one who looks into the mirror. The pieces throw no shadow (they darkened the fist).
- **What lies behind the hole = the first picture of the next scene**, on a card that shines by itself, divided by what `air()` and `finish()` do to every picture (`beyond()`), inside a much wider picture of the same place (scene_beyond.py). The camera stops where the card fills the frame exactly: difference to the next picture 2 of 255, nobody can see the join. Rain that hangs in the air behind the hole gives the flight its depth.
- **Pictures drawn by many machines:** every machine draws only each 18th picture, so nothing may be painted only "while it changes". Remember the painted state and paint when it differs (the message on his lock screen was missing on every fourth picture).
- The most important picture needs .7 s before the hit: he stands there, lifts his head, two words, then the fist. With .5 s only the maker understood it.
- A scene file with its own `main()` must translate `--beats` (`beats_arg()`), or it draws the whole reel in every process.

## Heavy work on a hill, and one delivery that reads (2026-12-25, ALL GOOD, person: "we don't see him delivering anything, it feels rushed", "washing plates isn't a grind, it's more like emotional")
- Seconds on paper first. 12 shots in 16 s was the real fault: the turning point had 1 s. Now: hand-over 2 s, uphill fight 3 s, the slide he holds 1.7 s, flashes .4 s. A story picture stays at least .6 s clear between two cut effects (a cut effect eats .17 s before and .27 s after).
- Hand-over (`s_gdeliver`): he runs in, knocks twice on the beat, the door opens with warm light, the LID with the pizza picture is turned to the camera, the customer grabs it on the beat, his open empty hand stays in the air, slam. Other nights are flashes after it, never before it.
- Hill (`s_gpush`): keep the road flat at z = 0 (rain, puddles, feet, wheels and manga2 need nothing new) and lean the houses, the lamps and the CAMERA by the same angle (`hill()`, `level(cam)`). Water threads running down the road tell the eye it is steep.
- Pushing a dead bike: hips .45 m behind the saddle, trunk 62 degrees, legs long, one behind the other, both hands on the near half of the bar, else he looks as if he rides it. Steps on half beats, then he slips: knees 19, hand and foot stop the bike 20, he looks up at the phone that says MOM 20.5, gets up 21, shoves 22, the engine catches. The reason to get up is IN the picture.
- Smoke from a dead engine needs its own painter (`smoke()`, soft puffs with the depth of the pixel): the mist of the set looked like fog, then like nothing.
- Which side is bandaged: `w.put(..., left='f')` on a vehicle, because the pose is made at yaw 0 and turned afterwards.
- Joining shots: whip where he runs, zoom into what he looks at, `drop` when something falls on him, a light that grows until it IS the next lamp (`flood()`: headlight into desk lamp). One join, one reason.
- `Fig.miss` = metres between a hand and what it should hold; the dump carries it, `HAND MISSES` warns.
- What gets him up is a PICTURE, not a word (2026-12-25): in the mud his phone lights up with a photo of the table, two plates and his own under a bowl with mom's hand on it (`dev/photo.py` draws it with the same set, `pic_photo()` puts it on the screen). Camera into the phone in 6 pictures, .3 s of it, his bandaged hand slams on the bar in the same close-up, then the beat is back.
- Before a clip is requested: `python3 blender/tools/dry_run.py <scene file> <first> <last>` runs every painter on every picture without drawing (440 pictures = 5 min). One crash on one picture had left a hole of ten and everything after it ran ahead of the song. `out/<name>.missing.txt` next to a clip = holes, draw those numbers again.
- A blow needs clear pictures AFTER it: a cut effect starts .17 s early, so leave 6 pictures between the blow and the next cut (the door in his face on beat 11 was swallowed by the falling cut).
- A slide seen from the side does not look like a slide. When the wheel breaks out swing the camera about 45 degrees round to the front, low, and aim at the middle of the tipped body (`M @ (0, 0, .86)`), not at the road under it.
- "Felt rushed in the middle, it's actually hard to catch up" (person, 2026-12-25): three flashes of .4 to 1.1 s, each with a new place, a new person and a new night number. All three are out. RULE: one new thing to understand per beat (.5 s). In the delivery every beat is now one action: 7 knock, 8 the door opens, 9 other hands on the box, 10 it is torn away, 11 the door slams. On the hill one heavy step per beat instead of two, and .8 s for the photo.
- A rushed shot needs no new keys, it needs a slower clock: `reels/all-good/grind_clock.py` (film beat, key beat), smooth, never standing still. Poses and camera read the clock, rain, splashes, dust and shakes keep real time (`ag(k)`), the sound file reads the same clock. Two shots became 1 s longer in one step, every blow stayed on its beat.
- Shiny screens mirror the bike: phone pictures get rough .6 and coat 0. Lamps whose light lies on wet road like yellow sand: `visible_glossy = False`.

## The hit that is the reel (2026-12-25, ALL GOOD mirror, person: "it feels so light ... yeah, he punched, but whatsoever. It doesn't feel like the craziest shit ever")
One punch and then slow motion is light, however pretty the pieces are. What the heavy hits of "Did you eat?" and "DAD CALLING" had, and what the second version (all-good/scene_open.py, s_kidfilm, s_wipe, s_burst) does:
1. BUILD-UP: two blows before the big one, on -1 and -.5, in the quiet before the drop. The glass holds, every blow cracks it further (GlassK.cracked: the same pieces as cells(4), so the cracks are the lines along which it bursts later). Then a wind-up with the whole body and a breath of silence.
2. A VICTIM: somebody has to be hit. He is in the picture with his back to us, his hand is thrown off the glass, he stumbles a step back, on the drop he flies past the camera.
3. SIZE: on the drop the fist is as wide as half the picture (Grip twice as big as life, 1.4 m before the lens). You see WHO hits: head, shirt and the other fist come through the hole behind it.
4. THE CAMERA IS HIT TOO: every blow throws it back .2 to .4 m, rolls it a few degrees, opens the lens for a moment; the lamp flickers.
5. FLAT PICTURES flip: white on black, black on orange, white on black (three in a row on the drop), one more in orange on the second burst.
6. SPEED FIRST, then slow motion: the middle of the glass passes the lens within .25 s, the ring round it follows with a second blow on beat .5, only then time slows down for the memories (.7 to 1.1).
7. The picture on which it hits is sharp, the pictures after it are blurred with 7 to 10 copies (5 copies show as five ghost hands).
Sound: every blow = the recorded impact + a tone that falls (150 to 38 Hz) + a hard snap + glass + the pane booming; the last one twice as long.

## A battle that reads on a phone: warkit.py (2026-12-26, reels/advance, stills only so far)
- `warkit.py`: horse + rider as ONE mesh (`horse`, `rider`, `join`), `crownmesh`, `helmet`, `Cloak`, `Flag`, `shieldmesh`, `swordmesh`, arrows (`aim`), `field`, `redsky`, `haze` (goes into `pre`). Hundreds of riders are linked copies of 8 meshes; a 1080 still took well under a minute on 4 cores.
- Two colours tell who is who: blue + gold = ours, black = them. His own men are duller than the king and the boy. The bodies get neutral light, only lens and mirrors see the red sky, else blue and white turn to mud.
- The army stands on a rising hill (`rise`), so the rows behind stand above the rows in front. Hide the hill in dark smoke until the reveal.
- No beard on a stickman: it read as fat lips, a ninja mask, then a beak. Fur collar, cloak and crown are enough for a king.
- The wide shot got better with every man taken out: three dead, one being hit, the boy, the king, the crown in the mud.
- Sword: flat of the blade to the lens (`hold` in advance/scene.py), thin outline. Small holes in a flag read as smudges. Puddles that mirror half a leg read as nothing.
- `ground()` and `volley()` hide the spare arrows, so call them BEFORE `hit()`.
- Cold reader: small pictures without file names that tell the story, "you are a stranger scrolling", one sentence per picture, then what looks odd. It found the sword, the flag hole and the smoke blobs.
- The song is not in the repo: `new_reel.py advance <song> --from 19.4 --dur 45` cuts audio.wav again (use another folder name and copy it over).

### Round 2: he must look like he lost a battle (2026-12-27, Anisagi on the first stills: "colour, lighting looks cheap, king doesn't look like he fought, his clothes looking like he came from party")
- `battered(name, colour, kind)` = one material for cloth, steel, mail, skin, fur with mud from the ground up, blood, dents and torn hems. `limbrest()` after every pose keeps the marks on the body, `gridrest` + `edgeattr` for cloaks. Object coordinates are metres: scale 1, a small scale makes the dents invisible.
- Light: `stormsky()` (cold clouds, one low sun, keep the sun INSIDE the frame, the vignette turns it grey at the edge), sun lamp from behind, cold soft fill in front. `battleair()` in pre (dust hot near the sun and cold away from it, smoke, sun rays, embers), `film()` in post. redsky + haze are the old cheap version.
- Blood on a head: `headblood()`, painted into the skin. Loose spots read as two eyes, 3D runs as worms.
- Chainmail = rows of shifted rings; random holes read as punched leather. Shoulder plate and fur get a thin outline (id under 1000), a bold one turns them into a black knot.
- `litter()` = clods, dead grass, broken spears, dead men far back (20 m and more, nearer they look like beans). Keep a clear radius in front of the lens.
- Redo ONE picture, show old and new side by side, then the rest.

### Round 3: the war around him (2026-12-27, the six fixes on the crown picture)
- `warrior(kind, foe)` = a fighting man as one mesh (swing, lunge, guard, hit, run, dead), linked copies fill a battle. Only TWO clear duels near him, the rest far back in the haze; more near men turn into a tangle of legs.
- Lift the duels with `mound()` (about .9 m), so they stand above the hero's arms as silhouettes against the bright sky. On flat ground only their legs show behind him. No raised sword directly behind his head, it looks stuck in it.
- `sunrim(material, sun)` paints the burning edge INSIDE the ink outline; a real lamp behind him lights only the centimetres that the outline covers. Weak on cloaks (folds become stray orange stripes), strong on limbs, head, steel. Call `headwound()` before it.
- `headwound()` = one torn wound and one stream. A round wound with a dark middle reads as an eye; thin side streams read as insect legs.
- `churn()` + `wetmud()` = hoof pits and lumps with water only in the pits, colour nearly black: the sun makes it much lighter. A wide glossy sheet is a beach.
- `wreck(crownmesh())`: keep the ring round, break one point. A bent ring stops reading as a crown.
- `battleair(fires=...)`: small flames (.7 m); a flame bigger than the flag hides the flag.
- `Tabard`, `kneecop`: long shredded cloth and leg armour instead of the short skirt.
- Tender touch (first try read as a punch, 2026-12-27): never a round fist at a head. `Grip.lay`, one open hand on EACH side, elbows hanging, heads close together (about .4 m), camera close, `air` focus/blur puts the war out of focus. The forearm must not cross the other one's face: hand on the front corner of the helmet, wrist in front of and below it. Turn the small one about .6 towards the camera and give his face its own small light.
- Head wound seen from the side: turn the head up (nk down to -14), a stream along the chin reads as a mouth.
- `wornflag(flagpic())` + emission .4: muddy, sooty, frayed. A clean flag looks pasted on. Two small flames at its torn end, so the flag stays visible.
- `clearof(cam, head, r)` in advance/scene.py removes flying arrows that seem to touch a head from the camera.
- Nothing pointed (sword, spear) may end behind a hero's head: move that background man for this picture.
- Huge army against a handful (KNEEL. picture): one enemy ALONE on a knoll (`mound`, h 2.5, r 5.4) with his head inside the sun disc, he is found at once at phone size. Horde behind him on the rising hill with `sunrim` about 1.5, so every rider gets a thin gold edge; haze starts at 14 m and is slow (reach 62), or the horde drowns. Our men's cloth much darker and muddier than the king's, else he is one of six.
- Smoke in front of a dark slope: strength about .3; at .7 it looks like camouflage paint.
- Which way does a man without a face look? From behind he needs a BACK: `helmet(..., mail=...)` (ring curtain over the back of the head) and a short torn cape. White head + helmet alone reads as facing the camera.
- Shot by an arrow: the arrow lies ACROSS the picture (shaft in the picture plane), tip out of the back, white feathers on the other side, body arched, arms up, his cape hidden. Pointing at the lens it is only a dot.
- Horses in an army only read turned to the side, two of them beside the leader on his knoll. From the front they are poles.
- Dots in the crown on the flag = smiley. Taken out of `flagpic`.

### Round 4: a colour journey, one sharp hero (ADVANCE, the boy stands up)
- Four pictures in the same orange stop being looked at, however good each one is. Every story part gets its own light: burning orange, cold grey, white dust, dark red, blue dusk. `ashen(k)` puts the sun behind smoke (0 = sunset, 1 = cold grey, between = the smoke closing); give `battleair` grey `warm`/`cool` and `embers=0` with it.
- A hidden sun must be DIM and yellowish in a light grey sky. White disc + dark sky = a moon, and the scene reads as night.
- Painted sun edges (`sunrim`) must go down with the sun, else whole legs glow white.
- One sharp hero: `blur_ = dict(focus=just behind him, blur=2.4)`, everybody else blurred or in the haze, few arrows on the ground.
- "He stands, they kneel" needs the camera at his chest (1.1 m). From the ground, kneeling men in front are as tall as he is.
- A dead man reads when head, arm, trunk and the arrow in him are all inside the frame, lying diagonally away from us.
- ORDER OF WORK (Anisagi, 27 Dec: "re rendering twice eats credits"): rough picture (rs 1, 2 samples, about 15 s) -> go through the fault list -> somebody else criticises the rough -> fix everything in one go -> ONE full picture. Never the full one first.
- A round dome with a rim is a kitchen bowl. `helmet(nose=True)` has a comb, a crossing band and a nose guard. A crown carried on the belt is small, upright, points up; hung flat it is a horseshoe.
- Defiant = feet planted apart, leaning slightly back, chin up, both hands on the pole. Leaning forward with one foot ahead = just walking.
- Running = back leg straight with the toe on the ground, front thigh level, body leaning 30 degrees, mud thrown up behind (`clod`). Both knees bent = kneeling; lifted off the ground = floating.
- A dead man: head, then the arm on the FAR side stretched out with an open hand, so no arm covers the head. Lay him towards us at about 35 degrees.
- Black figures on white: `ashen(1, dust=1)`, world node FILL .035, front lamp 5, and `light_linking` so one lamp lights only the flag. Three figures with white between them; capes short (`kcl.put(L=.84)`), else they melt together.
- `streaks()` gives arrows their speed. Unused arrows in `fly` must be hidden by hand if `volley` isn't called, else they stand at the origin.

### Round 5: the dad moment and the cut (ADVANCE)
- One colour belongs to the heroes only. King, boy and their flag are blue, nobody else, not even their own men (dark grey): two test viewers lost track of who is who when everybody wore blue.
- `inback(J, side, k)`: arrows in a back fan out so each one can be counted. Every other arrow in the picture goes dark, else it reads as feathers.
- A hand that lifts a helmet: helmet almost level, open hand at the FRONT rim, elbow bent. Helmet tipped far back + long straight arm = a bucket being put on.
- A brutal moment without gore: `bolt()` (lightning) + `slash()` (path of the blade) + everybody black (FILL .02, front lamp 3). Nothing round may stay between the shoulders, else the head seems still on; wide shoulders + stump = a cowboy hat. The head flies in its own empty piece of sky, ahead of the blade, crown on top, a bit of neck below.

### Round 6: the hook moves (ADVANCE 0-5 s, two roughs + stills torn apart by a muted stranger)
- NEVER a black picture in the first seconds, not even two frames: "looks like a glitch", they swipe. Mud on the lens stays round the edge (`mudlens(edge=True)`), a hidden join sits in a whip of the camera (`whip`) with the same object at the same place before and after (`RC`).
- After the first hit the danger must go on: no new threat for a second = they leave at 3 s. Every spoken line gets an action that shows it ("stay behind me" = he cuts the arrow, then puts the boy behind him).
- The last second of a hook opens the next question: their king rides up over the crest into the sun. New things ride, rise or walk in, they never pop.
- A blow nobody saw coming reads as something else (a parry read as "a sword stabs the king's head"). Show the threat 0.4 s on its way against bright sky, coming from the side, hit it, then show the proof in slow motion (`halfarrow`, two spinning pieces). An arrow flying at the lens is only a dark dot.
- Hand and blade well clear of every head, sky between two heads, one hand on the helmet. Two round heads that overlap are a headbutt.
- A falling crown spins like a top, points up. End over end it is only a hoop.
- A boy in a long tunic is a girl in a dress: short tunic, tight belt, wide trousers. Blood on a round head = a small cut with thin runs, a big patch reads as a printed logo.
- Fear shows as trembling (`tr`): two mixed fast sines on body, knees, hands and helmet. Without it a still stretch freezes.
- Song on the beat: `HB(k)`, start the song so that a beat falls on the first hit, not the other way round. It ducks 0.1 s BEFORE a blow. sfx.py prints how loud the sounds are against the song.
- The enemy may never appear (Anisagi on the hook: "feels like appearing from the earth"): army and king stand in the world from the first picture of the shot, soft and smoky, and are revealed by focus (`blur_`) and thinning smoke only. This replaces "rides up over the crest" above. Big far things that come later get `visible_shadow = False`, else their shadow darkens the front.
- `horse(walk=0..1)` = a real slow four-beat walk, hooves never slide: phase = way / (WALK * scale). 32 meshes are built once, `foe.data` is swapped per picture (`ride(way)`).

### Round 7: a fight on the beat (reels/advance/charge.py, 10 to 25 s)
- `tau(t)`: inside each beat slow right after the hit, fast into the next one. Contacts then sit exactly on the beat and every blow has weight without extra keys.
- `fallen(...)`: a blow = bend round it first, real gravity, land on the back, one bounce. Throw him UP and out of the hero's way: a victim thrown forward at the hero's running speed floats beside him like a hug.
- One key pose may not stand still: a scream needs a punch in on every word (closer, tilted, shake), a held breath needs steps (the ring closes on 3 beats, camera with it, up to the face), then WIDE for the blow so all bodies stay in the picture.
- Spoken line: in the quiet part before the drop, song only turned down, no riser, no muffling (Anisagi: every word clear). The drop is the action, not the line. Word times live in one dict (`VOX`), picture, captions and sounds all read it.
- Captions on the dark mud (y .815), never across the raised sword.
- Dust as one puff looks like a ball: several puffs side by side, started .13 s in. Dark dust in a bright sky must be gone after .4 s.
- Runner next to a tracking camera: no `figs`, else the street streaks smear all heads.
- A crowd really runs with ten meshes of `warrior('run', run=phase)` swapped per picture.

### Round 8: a fight that is FELT on the beat (27 Dec 2026, ADVANCE)
Hits that only sit on the beat were not noticed ("beat sync you haven't added, right?"). Each big hit now gets all of these, on one beat number (`charge.py`: `KICK`, `warp`):
- `warp(t)`: slower before the contact, a leap into it, two pictures standing still on it, then it catches up. The contact itself never leaves the beat.
- the camera goes a little wide before the blow, is thrown in on it, swings out (roll). How hard = `KICK`, growing towards the last hit.
- the song is cut dead half a beat before the 3 or 4 biggest ones, then comes back with a deep blow under it (`sfx.py`, `g`).
- `hitfx.ink` = black blood (sheet, threads, drops, patches on the ground); keep it off the hero's head, black dots there read as eyes. `hitfx.inklens` = drops on the glass, only round the border. `hitfx.flip` = ONE picture black and white turned round, only on the 2 to 4 hardest.
- slow motion belongs under the shout, the picture stands still with a foot in the air in the last breath before the drop.
- the song may run faster from the drop on: `FAST` in charge.py, every time after the drop follows it.
- a small rough of a fight must have all 30 pictures a second, every second one hides the freezes and flips. Draw it on the free machines (clip_request.txt, rs 1, 3 samples).

Sound that carries on a phone: bass hits vanish on a phone speaker. Every hero hit also needs a crack at 1 to 5 kHz (`HERO` + `bite()` in advance/sfx.py: metal, wet, wood), the song ducks for about .13 s under it, and the script prints how far the sounds stick out of the song in 1 to 4 kHz (aim for +6 dB or more).

Dead on his feet and a kneeling crowd: weight on the planted sword (hand low, tip in the ground), head bowed 80 degrees. A bowed head turns a run of blood into a smile: turn the wound away with `head_turn`. A crowd only reads as kneeling from the side (`warrior('vow')`, all turned left or right, not to the middle), with free space round the hero.

### Round 9: a story that has a cause for everything (27 Dec 2026, ADVANCE from the middle to the end)
- For every person in every shot: how did they get there? Show what he SEES, then the way he goes, then the arrival. A planted flag is a landmark that keeps a chase readable.
- A win needs its cause on screen: the lines meet, the hero loses alone, their king falls, THEN they run (`clash`, `flee` in advance/charge.py).
- A volley is one blow in one frame (`nine`), not one arrow per beat.
- Light and weather follow the story: `dusk(o, k)` turns white dust into red inside a shot, `ashfall` from the death on. Never jump from one sky to another without it.
- Map the repeats of a song BEFORE planning a reel longer than one drop: a loud loop plays once. After that use the quiet middle, the build, only kick + bass, and the real outro with its last note.
- A helper object made for one picture sits as a unit ball at the origin in all the others: hide it at birth and give it to `charge.EXTRA`.

### ADVANCE, round 9: what strangers stumbled over (v5 rough)
- A death needs BOTH people whole in the frame until the last picture: the dead one gets heavy (hand slips, head falls on the other's shoulder), the living one shakes him, nothing answers, only cloth and flag still move. Then ease back.
- The one who matters never touches the frame edge or hides behind dust. Dust goes beside or behind a fallen body, never on it.
- Dark is at most .4 s, and what ends it is SEEN: `glow()` in ending.py lights the clash (warm core, wide halo, gone in a moment).
- Before a cut (blade), show the victim whole with air round his crown for half a second; hide the swinging blade until the swing (a fast blade with motion blur turns into a striped fan).
- A horse behind its rider's body makes one black lump: set it well to the side, or leave it out.
- Tears: thin wet lines (.0064), hardly any glow. Glowing ones read as bars.
- Arrow meshes: `aim(o, tip, d)`, d points to where it CAME FROM.
- A caption never lies over a crown or an arrow: check the last frame of the caption as well.

## Sounds and song (ADVANCE v7, Anisagi's notes on v6)
- Sounds made by code (sine rings for metal, "ringing ears", drops, heartbeats) are heard as AI at once. Use recordings: `reels/advance/sfx_real.py` takes them from npm packages (reachable from the cloud, CC0): `game-sound-effects`, `@nice2dev/assets-audio`, `media-cut-workbench-sounds-sfx` (its sounds.json says recorded or synthesized). Look at the spectrum: one or two straight lines = made by a machine, leave it out.
- After the biggest blow: almost nothing. Breath, cloth, one dull fall.
- A song cut out of order, at another speed or with stops sounds like three songs. One speed, one key, its own order, two joins at most, each on a phrase line (16 beats): `reels/advance/song_one.py`. Under a line only turn it down.
- A wounded man never sprints: start him near, upright, a few heavy strides. In a charge every hand holds a weapon, and after a few metres the armies are already in blows.
- Fight: one event every second beat, not on every beat; more is felt as rushed.

### ADVANCE v7, second half (sky, handover, kneel)
- `skyfx.py`: `cruelsky` (torn storm sky, opens and closes with the story) + `air` (ash, rain, wind). Ash flakes must stay small and faint (.0050 of the width): bigger ones read as grey blobs. Too much domain warp makes a sky look like marble.
- An army that kneels ALL AT ONCE: warkit kinds `stand` and `vow` have the same topology, so one shape morph moves thousands. Standing and kneeling men look alike from the front: camera low while they stand (a wall in front of the light), then rise as they go down.
- One crown, one journey: kid holds it up to dad, dad wears it, kid lifts it off his dead father. In a side view put the prop above the head in the PICTURE (screen), or it hides the face.
- A crown over a kid's forehead with dark points reads as a skull: keep it above the eyes.
- Every helper object that has a `put` must be placed or hidden in every scene, or it shows up as a big ball at the origin.
- Rain that changes its lean must be a SECOND rain that fades in (charge.py `soft`), a lean that turns in the middle makes every drop jump. `SOFT = 0` switches the rain of the last scene off.
- A small figure can only reach .35 m: check hand to prop with the numbers of the pose (`B['ns']`, `ch_`). To crown his father the kid needs the father to bow deep, not to kneel (he kneels only at the end).
- Nobody stands exactly between two people who touch each other: leave an aisle in the crowd behind them.
- Before the kill: open the clouds behind the place where the head will fly, a black head needs the brightest patch of the sky.

### ADVANCE v8 lessons (27 Dec): room, reasons, words
- A volley needs its reason in pictures first: (1) the enemy points AT the child, (2) all bows swing round to him with him small in the same frame, (3) the father sees it and freezes, (4) arrows fly OVER the father while he runs (a race), (5) the child looks up and the father comes in between, (6) one blow. Arrows without this read as "why is he walking there?".
- Few events held long give goosebumps, not more events: about one emotional beat per 5-7 s.
- One gesture told three times (helmet pushed up, helmet drops because the hand is gone, crown set right at the end) carries a relationship better than any line.
- Render WITHOUT words (scene.py draws none unless WORDS=1) and lay them on at the join (words.py, Cinzel, one style): a new style costs a minute instead of a render.
- A blade in the wind-up must not pass through its victim; nobody may stand between two people who belong together; a dark sword must not cross a dark horse, hold it against the sky.
- Arrows seen head-on look like insects: let them come in diagonally (y part in their direction) and make them 1.4-1.9x.
- The mud field ends at about 3.5 m to the side (a floating child, a mirror edge): keep people within +-3 m of the middle.

### Boss vs leader: a rich hall and a wet battlefield (1 Jan 2027)
- Run: `cd blender/reels/boss-leader; python3 sets.py hall|mud OUT.png 540 960 2 16` (about 1-1.5 min each at 1080x1920; rough: `1 8`, about 12 s). Song and state: project memory, boss-leader-reel.
- `tools/hallkit.py` = palace parts (throne, gold heaps, chests, coins, candles, stained windows, columns, vault). `tools/warcast.py` = Leader, Soldier, Wardrobe, trooper: dress nobody by hand again.
- Broken, dashed outlines: a person in front of something with pass index 999 loses his line there. Set INK_OVER=1 (sets.py does): people keep the line over 999 things behind them; ground gets 997 (people are lined against it, its own lumps never).
- The leader only beat the army behind him when the camera went LOWER (1.1 m) and CLOSER (4.5 m) and his head stood against the sky. From 1.5 m high he was one of many.
- Fire on a far building = many small flames in a row on top of the walls; four big ones look like stickers.
- Rich against wrecked must read without words: clean, warm gold and red on him, torn, cold blue and mud on the leader.
- Focus (air focus=) goes behind the hero, never on the camera side of him: blur also eats his outline.
- CAMERA (Anisagi: "make sure camera angle also looks good"): straight on at eye height is the boring default. Test 3 angles per picture at 360x640 first (`draw(..., cam_=(loc, target, fov))`, about 10 s each). What won: power = from low behind the small man's shoulder, looking UP at the throne; leader = knee height (0.5 m), close (3.2 m), head alone against the sky. Then check: no spear or hand touches a head, nothing bright peeks out from behind a head.
- Loudness tells where a drop IS, never whether the song fits. Cut 2 parts and let Anisagi listen.

## A whole moving film in one morning (boss vs leader, 1 Jan 2027)
- `reels/boss-leader/filmkit.py`: `Cycle` (a recorded stride that loops for ever), `Hero.put` (kit pose or recorded joints, sword always in the right hand), `act()` in film2.py (key poses with hands measured from the hips), `Foes.run / .fly`, `Mob` (ten meshes per army). One shot = one builder that returns `upd(t) -> cam, shake, after`.
- Test like this: 12-20 pictures at 270x480 spread over 4 processes (30 s), side by side in one sheet. Only then ask GitHub for the clip. 1196 pictures at rs 1 take ~13 min there because every machine builds all shots.
- Two armies need two COLOURS (ours blue, theirs red) on the crowd meshes too, otherwise the clash is a grey heap. Thrown bodies must fly against the sky: camera low.
- Every soldier that a set makes must be put or not made (`n_men=0`), else a giant head stands at the origin.
- A cut is only smooth if he holds the same things: the shield falls off his arm in the picture instead of being gone after the cut.
- `battered()` cloth gets muddy by its height above the ground: a cape laid on the ground needs a plain material.
- A run that looks weak ("their run looks weak", 1 Jan 2027): use `sprint()` in filmkit.py: longer stride, knees higher, body leaning 17 degrees, one stride per song beat so each step sits on a half beat, mud under every step, and a camera at three quarters, never straight from the front (from the front a run is only a bobbing head).
- "Every fight must sync with the song": placing the blow on the beat is not enough, a loud song hides it. Measured before: on 5 of 13 blows something else was louder. Fix in sound.py: music down to 10 % for 0.11 s before each blow. After: all 13 blows are the loudest jump, 10 to 20 ms from the beat.
- In a side-on fight the camera's x must follow the hero to the last blow, or that blow leaves the frame; never let him stand after the last blow, give him the pose that leads into the next shot.
- Sky (1 Jan 2027, "sky ain't has that colours and details like advance"): one sky for a whole film looks like blue-brown camouflage. `MOODS` in sets.py = a colour per part of the story (gold, silver storm, blood red, fire, dusk), `tune(t)` turns the lamps with it. Sun colour and cloud colour must not be far apart in brightness, or the clouds become camouflage blots.
- Tools for weight in film3.py: `weight(shot, hits)` (lens punch, shake, rushing edges), `warpt` (the picture sticks on the blow), `ramp(shot, t0, t1, beats)` (slow, then fast, starts and ends on the beat), `negative` (one ink picture, only for the two biggest hits), `H.ink` in red for the worst wounds (stop it before its puddles lie over people).
- A man on his back: thigh angles go to 84-89, or he lies with his legs in the ground. Enemies need real red and light grey, black on dark hides who gets hit.
- Ground far behind a crowd turns into a bright block with a flat edge: `N.skyfrom = 48..60` paints sky there.
- Only one shot changed after a clip was sent to GitHub: draw that shot's pictures on this machine (64 rough ones = 6 min) and lay them over the clip, don't redraw everything.
- The enemy must not wear the colour of another main figure (our enemies were red like the boss: nobody knew who was who). One colour per side: black and bone against blue; red and gold only for the boss.
- The villain is shown once BEFORE the drop, doing what starts the trouble (he lifts the blade, lets it fall, the arrows fly). Only then his head at the end pays something off.
- A sacrifice needs 3 beats in one wide shot: all three people visible, the threat rises, the third one runs in. Under 1 s it is not understood.
- First clear action by 1.2 s. When an opening drags, start the same shot later (`late(shot, -2*BT)`) instead of building a new one; then move words and sound by the same amount.
- Main enemy = the full `Leader` wardrobe in dark materials (plates, fur, torn cape), never the plain soldier with a helmet.
- Sky like ADVANCE in a fight = neutral white sun (252, 246, 236) + steel-blue clouds (106, 120, 146), sun hole at .34-.40 above the horizon, size .30, dark .26. A yellow sun over grey or blue clouds turns mustard. Change the colour only on a cut, never slowly through mustard. Low hole (.18) = hidden behind the army, the sky looks flat.
- WALK TOWARDS THE CAMERA (Anisagi, 1 Jan, refused twice: first a catwalk, then a waddle): never show the legs of our figure walking at the lens. Show the walk WITHOUT legs: from behind with the long cape (`backs`), or from the waist up with the camera gliding back (`walk1`), lowest line of the picture at most 4 degrees below the horizon, so that far figures are cut at the waist too. Weight comes from the sound of the step on the beat, a small shake, still hips, a cape that moves, men who turn their heads. A boot in close-up was tried: our legs are thick tubes, it looks cheap. `heavy(J, yaw, middle)` in filmkit.py = two tracks, still hips, leaning shoulders; contact of WALK at .523 s of a .537 s step.
- `BOLTS` in film.py: lightning on the blow or the shouted word, .24 s, flickering, plus quiet thunder in sound.py. Cheapest big gain of the day.
- The kill: camera crashes in on both heads .2 s before the blade lands (fov 56 to 36), stays for the cut, opens wide for the flight of the head.

### Boss vs leader, last lessons (1 Jan 2027)
- A fall and the getting up are ONE take: one camera, one pose track blended with flow(), the standing foot planted. A cut between lying and standing reads as teleporting.
- The big line of a reel is shown WIDE: him small in the lower half, his whole army behind, the enemies' backs close to the lens. Never him filling the picture. His words are stone letters in the sky behind the people (title3d.stone: slam on each word, cracks, rays, burst).
- Every part has its own sky colour (sets.MOODS): gold, violet, silver, fire, blood, green tempest, gold on navy, cold rain. Two parts in a row in the same brown look like one place. Clouds race (cruelsky wind=3.2).
- Rain that matters: rain(k=1.7-2.3) has splashes on the ground. Silence at the end feels dead: the song stays, low-passed and quiet.
- Voices: ElevenLabs v4 on the free plan starts one take at a time. Its own transcript only repeats the prompt, so check the loudness picture and the cut by yourself. sound.py say() lays a line on its first loud moment, adds weight (a lower copy) and the echo of the place; the rest goes down 7 dB under it.

### Boss vs leader: last lessons before the final
- A run away from the lens is dead when the camera stands still: chase low behind him, swing from one side to the other, own men close beside him, the enemy line runs at us. Never an enemy row that only watches.
- After replacing pictures, count the cut in pictures: a cut at 422.2 means picture 422 is still the OLD shot. One leftover picture flashes. Look at 3 pictures on each side of every join.
- Clips over 100 MB never reach the branch: cut the run's pictures with blender/tools/cut_request.txt (workflow clip-cut).
- A deep command is not made by shifting the pitch (sounds like a robot): cut the word out of a full spoken line and play it a little slower.
- join.py puts the clips of out/ at their picture numbers (no words, no sound); then words.py adds words and sound. Song and hits can move there without a new render.

