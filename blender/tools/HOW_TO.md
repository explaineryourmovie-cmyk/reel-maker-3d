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

## Opening gate, BEFORE anything after the opening is built (2026-12-28, Anisagi: no loose or weak openings any more)
1. Second 0 = who we care about + the threat, in one clear picture. 2. The first 4 s stay in one place, best one shot, no jump in time. 3. What matters is seen bright and sharp (a death = he goes down and stays down), never by blur or through someone's eyes. 4. One short human line or action ("WATCH ME, SON."). 5. The hero TRIES before he loses. 6. One open question. 7. Fresh viewers get only the first 4 s, on paper and again as a rough moving clip, and must say who, what happened, and if they would stay. 8. LOGIC, on paper before any picture: second by second, for EVERY person, "what would a real one do right now?" (plan.json opening.doing). Nobody waits for the other's line: lines are said while moving (GET UP! build 2: the giant let dad talk to his son, a whole round was wasted). Ask fresh viewers straight out "does anything here make no sense?". Find the seconds where a man stands (tired pause after a hit) and cut them or play them at double speed. 9. Music from second 0, muffled is fine, a silent opening is "nothing". 10. The one blow the story hangs on gets slow motion in real in-between poses (get-up/open9.py: a clock CL(t) in fractions, glove sinks in, head pressed flat, head flies and the arms lag behind, knees give way, drops hang as pearls, camera goes in and comes back out before the landing at full speed); lengthen it by whole song beats. Sound: song cut on contact, only heart and a ringing ear, song back on the landing. If the picture already says it, take the spoken line out. Slow motion shows what full speed hides: the kit swaps near and far arm when a body turns past the camera (keep the side fixed until he lies there: open9.Slow8), painted blood that flips, feet in the floor, a camera that starts a little off. Run get-up/check_slow.py BEFORE the render.
Write it into plan.json `"opening"`; `story_gates.py --paper plan.json` checks 1, 2, 4, 5, 6 and 7. Number 3 a program can't see: look yourself. In the starter's plan.json the viewers' answers are only an example, replace them with real ones.

## Promise and payment, on paper BEFORE any picture (2026-12-27, from the graphs of our five posted reels)
1. Write plan.json `"promise"`: ask (the question in the viewer's head), asked, turn (he hits back), paid (seconds that SHOW the promised thing; a run-up doesn't count).
2. `python3 blender/tools/story_gates.py --paper blender/reels/<name>/plan.json` must PASS before stills. run_gates.py checks it again.
3. Draw the feeling per beat from -5 to 5. Target for ~48 s: one clear picture 0, it breaks by 3, worst felt to 12, turn 13, promised thing 13-21, second low ~26, second hit ~30, small doubt ~40, full payment 45, end within a second or two.
4. Blind-read the WHOLE story, not only the hook: a fresh reader who knows nothing names the second they would leave, the moment that hit, and why each person acts. Fix, then read again with a NEW reader.
5. A change of heart needs one visible action with the hero object, planted in the first seconds (boxing mom: she ties dad's glove at 0:00; at the turn she starts to untie her son's, then pulls it tight). A scream alone was not believed.
6. Score a new story blind against our posted reels: tools/paper_test (sheets.py = our reels and the drafts as second-by-second sheets, `mk.py mom2,marry,dad,advance,<new> 3 r1` = shuffled sets without names, task.txt = what the reader answers). New readers every round, 3-4 per round, keep the letter key away from them. Rewrite the lowest row, stop when it no longer rises. The scores rank ideas, they do NOT predict views (MARRY ME? scores low, got 1.5M).
7. Tone before score. The first question to every blind reader is "does any second feel funny, silly or fake?" and a yes gets fixed before the scores count. The towel version of the boxing mom story scored 7.8 and was rejected: it made a serious story funny, and the readers were never asked about tone. A rewrite keeps the heart that was liked, no household jokes in a serious story, and every word on screen is simple school English.
8. What helped the serious version (sheets v11 to v14): one object with one meaning (the glove lace), the first picture coming back at the low point and at the end, a mom who acts, a bare hand that closes (a glove that squeezes by itself looks like magic), and a reason to survive that you can see (glove up, where she put it). A hand breaking on a forehead looked like a cartoon.
9. Our stickmen have blank heads. A beat that needs eyes, a mouth, teeth or a look can't be drawn: carry it with hands, hair, light, posture, tears or blood, and tell the readers so (task.txt does). People who float without steps read as ghosts: their feet walk, the world slides past. Training is the build-up, the music drop belongs to the fight. A fight gets a hit list on paper: every hit has its own camera and hurts in its own way (the DAD CALLING fight was nearly all side view at one distance).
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

## Detail level for fights (GET UP!, 28 Dec 2026)
The first 10 stills were rejected ("no detail, no realism, our last match was better"). Do this before a second still exists:
1. Start from the light and hall of our best matching reel (`reels/get-up/killshot.py: dc_hall`), never from a new empty hall. One hard lamp above, weak fill, coloured rims from behind.
2. Surfaces from `reels/get-up/grit.py`: `dirty` (skin, shirt), `leather`, `canvas_`, `drops_` (sweat, blood). Keep skin dirt weak, strong noise reads as marble.
3. Air: `finish_air` + `clouds` (smoke by depth, a post pass, no new render). Big round lamps behind fighters look like cheap discs.
4. In a hit: the glove touches the head, no arm of the victim covers the head, his feet are off the floor.
5. Lay it beside a DAD CALLING and an ADVANCE frame before showing it. Still open against ADVANCE: torn, hanging cloth and deep background layers.
6. Cloth: `reels/get-up/garb.py` `dress_man()` (vest, shorts, waistband, sleeves as folded meshes in warkit's `battered`). A noise bump on the kit's stiff shirt reads as a plastic bag. Vest and body share one ink number, else every tear gets a fat black line; the kit's body ends in a wide bell that pokes through shorts, dress_man narrows it.
7. Sweat and blood: `garb.spray()` in post. Solid white drops read as paper, straight lines with a ball read as pins; a thin tail that swells into a round front reads as wet.
8. Give every depth effect the FULL depth file (`.zf.npy`, env ZFULL): the quarter file makes stairs round the men. The crowd needs a real ink number (not 999), else a leg in front of it loses its outline.
9. `reels/get-up/filmburn.py`: melting film. Pass `keep=` for the heads, .13 is enough for the edges.

## One punch that hits (GET UP!, 28 Dec, blender/reels/get-up/punch.py)
- Make ONE punch until it hits, then build the fight from it. 15 frames loaded and creeping, 4 frames strike, 3 frames held contact, 1-2 frames snap, slow motion after.
- Compare a new opening with the old one BEFORE the full-size render (29 Dec, GET UP!): one sheet of stills of the first 6 s for each, neutral names, fresh viewers, ask which one they keep watching. The clearer opening lost 8 of 8: its punches all came from one angle and the time jump came at 8.2 s. What won 2 of 2: the old opening's best first 0.4 s (camera riding the glove), a match cut on the blow, then the clear slow death, time jump at 6 s. Stills only hint, real views decide. Example: `reels/get-up/open10_join.py`.
- The contact must be readable as a silhouette: air between the two heads, straight arm, nothing of the other man in front of the glove.
- Order: hips, shoulders, arm, contact, head, shoulders, hips, feet. Each starts later than the one before. The hit man never stops after the snap: his knees give and he keeps sinking, a held pose reads as frozen.
- Fast glove = one sharp picture plus one painted stroke (animefx.smear). Averaging 4 sub-frames shows 4 ghost gloves.
- Cloth in motion: keep the Garb objects and rebuild their grids from the new joints every frame, pushed back by where the body was .035 s ago.
- Camera pushes to the glove on the contact, then follows the head that was hit.
- `punch.py check` poses all frames without rendering and lists arms inside heads and jumping joints.
10. Under water: `reels/get-up/drown.py` `water()` in post (depth fog that eats red, shafts, lamp through the surface, caustics, bubbles, blood as smoke). He sinks hips first, limbs, hems and laces trail UP; a flat back reads as lying on a bed. One small warm thing (burning scraps, `filmburn.scrap`) in a cold picture. Fog that eats too much red turns fire green.
11. Depth: `killshot.depth_()` in post draws lamp rows, thin beams and rows of dark people that get paler with distance, only where the depth file says there is hall. Draw people only behind the 3D crowd, else they read as a fence.
12. Memories: a cut-out with a torn edge reads as a sticker (two fresh viewers). `filmburn.ghost()` has no edge and is laid in after the fog, under the light shafts. `filmburn.edges()` = burning rim, `filmburn.through()` = burns open onto the next scene. Fire line thin and broken; a full bright line reads as lightning.
13. A quiet room: one hard lamp, wall sunk to half (`memory.dim`), dust only inside the lamp's cone (`memory.lampdust`). Hold a glove by the cuff with the fist up, else it reads as a ball. No regular stitches on a round white head: baseball.
15. One man, one light, nothing else beat both versions with memories round him (blind rank last -> 2nd of 4). Limp under water = one arm up to the light, the other drifting, back in a soft curve, head tipped back, one knee bent (POSES['d'] in drown.py). A loose glove right behind a head reads as a clown nose.
14. From side views hide a limb that only shows as a white lump on the chest.

## Fire, dream calls and big camera rides (GET UP!, 28 Dec, hook.py, hook_join.py, fight2.py)
- Fire never sits round the edge of the picture as a border: it reads as a photo frame. It starts at ONE spot and eats across into the next picture (`filmburn.through`, about .7-1.4 s), then it is gone.
- A cry that tells the story comes first and is one word the viewer gets at once ("DAD!!"), before the second line ("GET UP!"). Half heard = soft glowing word that swells and melts, sound through water, but still understandable.
- Camera riding on a glove: it only feels fast if the field of view falls (90 to 60) while the fist path is long and the hall slides past.
- An orbit round a hit stops before the camera reaches the ropes on the far side, or hide those ropes.
- Rolling the camera upside down with a falling man: turn colour to teal and let the canvas become the water's surface in the same move.
- An effect that also tints the picture (`filmburn.through`) must fade its tint in over ~10 frames (`hook_join.heat`), else the colour jumps on its first frame. Check: mean difference frame to frame, look at every spike that is not a cut.
- Match cut on a hit: build the training floor at ring height and use the same body function (`punch.son`) with the sack's face where the giant's jaw will be; .4 s black between.
- Painted strokes and sprays lie on top of the picture: skip them when his head, body or the sack stands between the lens and the fist (`train.Train.clear`).

## Weight, blood, tear, water (GET UP! part 1 v2, 28 Dec, get-up/train2.py, fight3.py, part2_join.py)
- A training punch has weight when he coils ~7 frames, steps in with the fist, and the THING HIT answers: sack is a mesh that folds round the fist, its lower end lags, it swings away on the beat (`train2.Sack`, `sway`, `fold`). A stiff sack makes every punch look weak.
- "Trained to death" = tape on bare hands, blood that adds up hit by hit (prints on the sack, runs on the forearm, drops on the floor), then his body gives up: he hangs on the sack, breath, shaking knees.
- Tape and gloves have different radii: measure fist centre to skin AND look at the hit at full size; a constant that is right for a glove (.13) leaves a visible gap at a taped fist (.055).
- Drop without black: same pose + same camera path in two sets (`ridecam` used by cellar and ring), ring rendered ~10 frames early, poster torn open from the fist (`part2_join.tear`). The real face opens exactly behind the printed one.
- Floor to water: waterline climbs over the lens (`part2_join.dive`), 8 frames. Under water everything must drift (shafts, bubbles, blood that stays where it left him), one warm lamp gets smaller.
- A light pulse (heartbeat) needs a soft rise over 3+ frames; `exp(-|d|)` is a one-frame flicker.
- `fogfx.Mist`: with a flying camera use ~56 slices, at 16 the tip of a light cone jumps.
- Several shots in one Blender run: clear cached materials between shots (`part2.fresh`), else dad gets the son's orange. Compute the camera before the pose.
- One GitHub machine hangs: cancel the run, put its id into `get-up/collect_request.txt`, push (get-up-collect.yml brings the finished pieces), render the missing piece here with `k/72c`.
- Flicker check: a frame far from the mean of its two neighbours (`tools/flash_check.py DIR shot ...`), then look at each one: hits are fine, light changes are not.

## No missing step in a fight (GET UP! full rough, 28 Dec, get-up/part3.py, part3_join.py)
- RULE (from the reel's owner): never cut from a man falling to the same man punching. Between them the viewer must see: he staggers, a foot or hand catches him, he turns, he winds up. If there is no time for it, the fall was too big: make it a stagger.
- Every shot STARTS in the pose, place and camera direction in which the last one ended. Camera cuts are free, bodies are not. `python part3.py joins` walks the whole fight frame by frame across all cuts without rendering and lists every hand, foot, hip or head that jumps, and every limb inside a body. Copy it for each new fight and run it BEFORE the render.
- Two moves that don't fit: blend the two states over ~18 frames (`mst`, `joined`) instead of cutting; or add a link shot on whole beats (24 frames at 150 BPM), then the song stays in time.
- A whole comeback as one camera take = one list of camera keys over all blows (`back`): nothing can go missing where there is no cut.
- Into a head: camera drives at the forehead, the memory grows inside a round soft edge that swims (`part3_join.into`). Out of water: `dive` played backwards.
- A person who is only a shadow: normal body with `visible_camera = False`, lamp low behind, camera above; check that the head of the shadow stays in frame.
- White skin close to the lens burns out: for a close-up lower gain first, then give the background lamps and a row of dark heads, or she stands in black nothing (`standsoff`).
- Distance checks do not see what the CAMERA sees: a loose arm of the man who is hit can hide the glove. Look at every contact frame from the shot camera; the arm that missed swings back behind him (`arm_back`).

## Damage, arrivals, a ghost (GET UP! rough v2, 28 Dec, get-up/part4.py)
- RULE (from the reel's owner, "he looks like he came to a party with new clothes"): damage starts with the first hit, only builds up and never resets, on both men. One curve per man over the whole reel (`hurt_son(R)`, `hurt_giant(R)`), and `hurt(C, name)` puts it on any old shot: cuts, blood running down the head, swelling, torn and bloody shirt.
- Wounds on a blank head: an environment picture in the head's own directions, carried by an empty that turns with the head (`Wound`, `paint`), so nothing swims. Cycles shows pictures whose pixels were set in memory, packed or reloaded as BLACK: write a new PNG for every state, load it, leave it on disk. Blender's column u looks to 360 * (.5 - u) degrees.
- NOBODY TELEPORTS: whoever is needed in the next shot is seen arriving in the background of this one (mom climbs through the ropes while the giant falls, planted steps, then the hug).
- Getting up = gasp, first try, the hand SLIPS, crash, trembling, second try on his own knee, and he stands exactly on the drop. Keep the gloves away from his head in the gasp.
- A ghost in the same picture (`Weep.ghost`): render the frame a second time with him in it, mask = where his depth is nearer, lay him over AFTER blur and smoke (or they swallow him), pale + cold rim + glow, no shadow; one noise map burns him in and out, embers fly from the same places at the same moment. He stands BEHIND and above the others, gloves on their backs, or nobody sees him.
- Materials are cached by NAME: `Mum('momo')` already owns 'momohair'; a new colour under an old name is silently ignored.
- Crying without a face (`sob`, `tearfall`): a smooth little shake looks frozen. Each sob = he draws air (shoulders and head climb, 9 frames), holds, then drops in 4 jerks that die down, 30-36 frames each; wide light tracks on the head, big single drops that hang, fall and are drawn AFTER blur; the sound sits on every drop. Camera closer while he cries, back when the next person comes.
- When a new function takes over a man in the middle of a move, take over the OTHER man with the old clock too: `back(1127)` instead of `back(min(r, 1127))` made the falling giant jump three frames. Look at consecutive frames of every spike, also when it sits next to a hit.
- Shots whose file numbers cross 999 to 1000 are sorted wrong by `ls`: give them a base (`BASE`).

## A drop that is earned, a punch that breaks something, going to 1080 (GET UP! v3, 28 Dec)
- **The drop belongs to HIM, not to the clock.** Anisagi on v2: the song dropped while he was still coughing on the floor. While he struggles there is no song beat at all: muffled build, heartbeat, count. The drop lands on his first real hit (or on standing up). Check on paper: "what does he DO on the frame of the drop?"
- **A crushing body punch = load, sink, fold, x-ray, lift, silence.** The glove goes INTO the body (12-15 cm), the trunk folds round it, 5-7 frames x-ray (own bones, two ribs snap), both feet leave the floor, half a second without music, then the last swing. The fall gets a bounce, a camera shake, whipping ropes, dust and sweat that jump.
- **Sleeves are open pipes.** From above there is a black hole on the shoulder between vest and sleeve. `hook.Cloth.caps()` closes it with a ball of the same shirt; use Cloth.put, not garb's functions alone.
- **1080x1920:** GU_FINAL=1 in hook.main = 2x size, ink 9, thin line 5 (2x540 lines plus one odd step), same samples. Put ONE full picture of every scene next to the rough one before the long render: pixel-fixed blurs, waves and ring widths only show there. Everything in post must count in W/540, never in pixels.
- **GitHub collector:** a shot with a hole in its numbers was cut off at the hole (ffmpeg stops). Films are now made from a file list, `<shot>.lst` holds the real numbers: unpack with that list, never by counting.
- **Scratches:** a drop of spray that flies past the lens is projected to an endless thin line over the whole picture (also behind the camera). `hook.py` throws every drop longer than .55 picture widths out of the frame. Find old ones without a real render: `GU_RS=.2 python partX.py OUT full 0/1c FRAMES` prints SCRATCH with the coordinates (~1.5 s a picture), `part5_join.heal()` wipes them out of finished pictures.
- **Circling camera round a hug:** check where the hands lie from EVERY angle of the circle. Gloves placed "round her" for one view stuck out behind her 40 degrees later; put them ON her back (`HOLD` in part4.py).
- `from other_join import *` brings that file's O, PART, A, J with it and overwrites your own: read your own arguments after the import.

## Last mile of a full render (GET UP!, 28 Dec)
- Hand the last 30-40 pictures out one by one to free machines (`reels/get-up/final4.py`): the tail took 15 min instead of waiting for 2 slow machines.
- Turn finished stretches into video while the tail still renders (`reels/get-up/final_encode.sh A B`), then glue the pieces with ffmpeg concat and `-c copy`. crf 17 gave ~135 MB; crf 19 with maxrate 10M = 61 MB, crf 22 with maxrate 6M = 37 MB for the phone.
- A join that was cut off by a time limit leaves half-written pictures: open every picture once before the encode.

## A hook picture that reads at a glance (GET UP! new hook, 28 Dec, `reels/get-up/open5.py`)
- A fist held up high reads as cheering. A punch reads when the man leans in from the side, arm bent, fist at the height of the other's head, clear air between the two heads.
- Three people straight behind each other read as a totem pole: put them on a diagonal, smallest in front.
- No rope across a fist or a face: leave the top front rope out, let the others ride on the back of the man who leans through.
- Test the first picture alone AND the pair on fresh viewers, ask "what is the tall one doing?". It finds this kind of fault for the price of one still.

## A talking line in a picture with two men (GET UP! new opening)
- The words of a line stand right beside the head of the man who says it, on a soft dark bed. On top of the picture, a fresh viewer gave "WATCH ME, SON." to the wrong man.
- Arms thrown up by a shocked child read as cheering. Shock = both hands on his own head (`open6.py`, frames 46-74).
- When a memory of a shot is shown again later in the reel, re-cut the memory too when the shot changes (`open6_join.memory_`).
- New seconds in front of a finished reel: put the first hit on a beat of the song and push the old mix by whole beats (here 2 beats = 24 frames); nothing behind it has to be drawn or timed again.
- A line that belongs to the smaller man in front of a big one gets a small tail pointing at his head; placed beside him without a tail, 3 of 4 fresh viewers still wondered who speaks (`open7_join.line`).
- Three hits in a row from the same camera read as "the same shoving pose". Give one of them a different body: he ducks under a swing and hits the ribs, and the camera moves in for the exchange and out again on the big hit (`open7.py`, frames 28-69).
- Blood and sweat start where the head IS on the contact picture, never where it will be two pictures later (it hung in empty air).
