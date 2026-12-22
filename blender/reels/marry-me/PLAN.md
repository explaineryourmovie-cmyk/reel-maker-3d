# MARRY ME? (cheating -> comeback, our own story). Target 28 s, music only + short captions
Through-line: the banner. MARRY ME? -> the word MARRY falls off -> ME -> HAPPY B-DAY DAD. Same friends hide in shot 1 and in the last shot.
Song: the ref reel's song, read from the ref audio for now. 152 BPM, bass drop at 25.0 s of the ref audio. Start the song at ~13.0 s so the drop
lands at 12.0 s on the pull-up. Snap every time below to beats.json made from the final song file.
| t | place | what happens | words | edit |
|---|---|---|---|---|
| 0.0 | flat, dark | he kneels with the ring, friends hide with cake + party hats, banner MARRY ME? | SHH! SHE'S COMING! | slow push to the door |
| 1.7 | same | door opens, light floods in: she is kissing another guy | | light lands on the beat |
| 2.9 | same | lights ON, confetti pops, everybody freezes | SURPRI... | the ONE flash, then slow-mo ramp 30 % |
| 4.6 | same | she turns, ring box slips out of his hand, hits the floor | | speed back to 100 % on the hit |
| 6.3 | flat, night | alone on the floor, letters hanging, cake, bottles | her: so sorry. it's not what u think | locked wide, days flick by outside |
| 10.4 | flat, morning | same friend, still in the party hat, opens the curtain, holds out a hand | GET UP, BRO. | sunlight sweep |
| 12.0 | same | pulled to his feet. DROP. MARRY letters fall, only ME stays | | punch-in, letters fall in slow-mo |
| 13.2 | pawn counter | ring slides over, cash slides back (insert) | SOLD | 1 s insert |
| 14.2 | flat, SAME wide | every 1-2 beats one change: swept floor, push-ups, weights, 5 AM shoes, night desk; he gets broader | DAY 1 ... DAY 900 | one locked frame, time flicks |
| 19.5 | street dawn | run: passes the lens, camera lets him go, swings back | | swing-back + ramp |
| 21.5 | new front door, night | 4 years later. Phone: "i miss you". Whisper behind the door | shh! he's coming! | music dips, hold the breath |
| 24.3 | new home | door opens, lights ON: wife, kid, the SAME friends in party hats. He flinches, then the kid hugs him | SURPRISE! | same slow-mo confetti as 2.9 |
| 27.0 | same | candles blown out -> dark = frame 1 (loop) | | |
Motion: real mocap (BONES-SEED on the runner) for sit, get up, run, hug; hand keys only for props. No cartoon walks.
Before the full render: scene.py --dump, gates.json + plan.json, overlap pairs (kiss, hand pull, kid hug) in the hug list, first 5 s test.

## Song status (2026-12-22): NOT locked, waiting for the person's pick
- A) ref audio: 152 BPM, drop 25.0 s -> start at 13.0 s. May contain the friend's sound effects.
- B) their MP3 (ref/song.mp3, slowed + reverb, not the ref's track): 123 BPM, silent gap 30.6-31.7 s, bass drop 31.9 s -> use 19.9-47.9 s.
  The gap before the drop fits the hand reaching out, the drop fits the pull-up.
## Smears
SMEAR v1.1.8 bakes fail on Blender 5.3.1 (it writes geometry-node inputs the old way) and it needs keyframed meshes, ours are posed by code.
Do it in stickfig instead: for 1-2 frames of a fast move, stretch the head / hand / foot along its own velocity.
