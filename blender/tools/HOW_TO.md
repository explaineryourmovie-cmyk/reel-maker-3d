# Blender stickman reel kit (2026-12-20, from the crowd-cliff remake). Generic: any ref video + our Blender scene.
Look base (LOCKED, person loved it): reels/crowd-cliff/blender/hall2.py = Skin+Subsurf stickmen (one template mesh per kind,
linked copies), fake beam cones (emission * (1-facing)^2.6, camera-only), ink lines from Object Index + Depth passes
(ink.py, Freestyle fails behind transparent beams), depth haze, render 2x then downscale, AgX Medium High Contrast.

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
7. Gates on the render: `clarity_check.py ours.mp4 ref.mp4` (numbers: hero size, contrast, clutter per window) and
   `gem_windows.py ours.mp4 ref.mp4 --win 2` (BLIND Gemini A/B both orders; ours must win readability + overall in EVERY
   window). Gemini key: ~/.gemini_key locally, repo secret GEMINI_KEY on GitHub; never in files.

## Free extra tools (2026-12-20, branch claude/project-thread-ywctfx until merged). All run on the person's repo, zero cost.
Each workflow is triggered by pushing its request file (or Actions -> Run once merged to main); outputs are committed back.
- MUSIC, ACE-Step 1.5 (MIT): edit `music/request.json` (tracks: name, caption, duration, bpm, seed) -> workflow
  "Blender music (ACE-Step)" -> `music/out/<name>.mp3`. DiT turbo only, instrumental. 20 s track = 94 s CPU (+~8 min install).
  Caption = instruments + mood + "no vocals". Same seed = same track.
- VO BACKUP, Kokoro-82M (Apache-2.0): edit `tts/request.json` (lines: name, text, voice, speed) -> "Blender TTS (Kokoro)"
  -> `tts/out/<name>.wav` (24 kHz). Faster than real time on CPU. US male voices: am_michael, am_puck, am_adam, am_fenrir.
  Only when ElevenLabs credits run out; channel voice stays "Anurag 2".
- BLENDER SKILLS (EL4CTEO, MIT, vendored v2.1.1 in `blender-skills/`): 45 headless tools (qa_check, review_shots contact
  sheet, camera_frame, loop_check, retarget, rigify_build + bind_mesh = CPU auto-rig, scatter, etc.). Runs on pip bpy via
  `bpyshim/blender` (fake Blender CLI, no Blender install). `sh blender-skills/bs.sh --list`; per-tool `-- --help`.
  Needs libegl1 libgl1 for renders. On GitHub: lines in `blender-skills/run.txt` -> "Blender skills" -> `blender-skills/out/`.
  Skill docs (how to approach each task): `blender-skills/skills/<name>/SKILL.md`; read the matching one before bpy work.
- SFX FROM VIDEO, HunyuanVideo-Foley XL (Tencent community licence: commercial OK under 100M users, not EU/UK/KR): GPU only
  Rehearsed end to end 2026-12-20 (CPU 4 steps, 4 s clip, wav + merged mp4 OK). Phone steps: /mnt/project-files/tool-tests/FOLEY_COLAB.md.
  -> one Colab cell `gpu/foley_colab.sh` (header has the cell). Rehearse any Colab script first on a CPU runner: edit
  `gpu/rehearse.env` -> "Blender GPU rehearsal" (py3.13 + newest torch like Colab). Hand out COMMIT-SHA raw URLs only.
- RULED OUT: GVHMR (licence bans commercial entertainment animation), UniRig (needs flash_attn = no T4 support; use
  blender-skills rigify_build instead), MMAudio (CC-BY-NC).
- BONES-SEED mocap (142k BVH): free for us (<$1M revenue), rendered animations OK, credit "Motion Data by Bones Studio".
  NEVER commit raw BVH to the public repo (redistribution banned): download on the runner with secret HF_TOKEN, render, discard.
- HALF-TIME RENDERS, RIFE v4.6 (rife-ncnn-vulkan, MIT, CPU via lavapipe): `post/rife_fill.sh FRAMES_DIR N` fills missing
  fNNNNN.png. Render workflow input `step: 2` passes FRAME_STEP=2 to scene.py (add `if f % int(os.environ.get('FRAME_STEP','1')): continue`
  in the frame loop) and stitch fills the gaps: ~14 s per in-between vs ~56 s per real 1080 frame. Dense-crowd test: 28 dB vs
  real frame, no visible ghosting. Render impact/flash/cut frames for real (use step 1 on fight-heavy reels).
- REAL-ESRGAN: tested, NOT for our renders (thickens ink lines, changes the locked look; our 2x render + downscale is better).
  OK only for upscaling low-res refs/stock.
- WORD TIMINGS, faster-whisper (MIT, CPU): `post/word_times.py vo.wav out.json [--prompt "<script>"]` -> per-word start/end
  (s) for captions, acting keys on words, cuts on words. On GitHub: list audio paths in `post/captions_request.txt`
  -> "Blender captions" -> `<audio>.words.json`. Tested on the Kokoro line (punch-line pause before "Well," caught).
- BONES-SEED access: "Blender BONES-SEED check" workflow (needs repo secret HF_TOKEN + accepted licence on HF).
