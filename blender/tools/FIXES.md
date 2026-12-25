# Every reel fix and how it is enforced

Made by `fix_audit.py --md` from `fixes.json`, do not edit by hand.

## Built into the kit (49)

- Straight limbs with round joints, no noodle bends _(marry-me)_
- Far arm and leg are grey so the pose reads _(marry-me)_
- Off-white body without glow _(marry-me)_
- Shirt and shorts overlap, no gap at the waist _(marry-me)_
- Shoes with a sole and a stripe _(marry-me)_
- Dress, shirt, hair and caps are real shapes, not a column or a vase _(dad-shoes)_
- The hero keeps one signature outfit in every scene _(marry-me)_
- Everyone breathes by default _(marry-me)_
- Real sprint: long strides, forward lean, arm pump, both feet off the ground _(dad-shoes)_
- No head smear while the camera moves _(marry-me)_
- Bold outline on characters, thin lines on the set _(marry-me)_
- Outline gets thinner with distance, so far people never turn into black mush _(crowd-cliff)_
- Blur only on the background, the hero stays sharp _(dad-shoes)_
- Background streaks while the camera follows a runner _(dad-shoes)_
- Soft light shafts and glows in the scene _(marry-me)_
- Colours stay clean, orange never goes muddy _(marry-me)_
- Detailed sets ready to use: room, gym, street, store, yard, club, front door _(dad-shoes)_
- Muted walls that reach past the top of the frame _(marry-me)_
- Denoised render, no grainy bodies or lights _(dad-shoes)_
- One small still per place is checked for a clear hero and light before the long render _(crowd-cliff)_
- The plan that gets checked is the reel that gets rendered _(marry-me)_
- Hits get a small zoom punch and camera shake _(crowd-cliff)_
- Chat looks like real WhatsApp: status, ticks, times, typing, message bar _(marry-me)_
- Big bold white captions that pop in and always fit _(dad-shoes)_
- Song is cut to be loud on frame 1 and its real beats are found _(crowd-cliff)_
- Zoom, whip and spin cuts, colour split on hits and a small pulse on every beat, only in the montage _(marry-me)_
- Chat can show grey app lines such as "You blocked this contact" _(marry-me)_
- Cut-ins to a ring, a hand or shoes without smear on the cut _(marry-me)_
- Hands blend when they let go of something, no jump _(marry-me)_
- A viewer who knows nothing retells the story from the draft _(marry-me)_
- Rooms, gyms, streets and warehouses furnish themselves, muted so the characters stay the clearest thing _(2026-12-22)_
- The beat drop explodes: shock ring, streaks and a dark-to-light break on the exact beat (plan.json fx.bursts) _(marry-me v4)_
- Nothing looks like a block: soft edges, worn wood and paint, real windows, readable food, glossy glass, every raindrop splashes _(2026-12-22 20:01)_
- A light panel never shows up as a white square in the picture _(did-you-eat stills v2)_
- The frame on a cut is blurred like its neighbours and moves the same way, no one-frame jump, no zoom that bounces back _(marry-me v4, 2026-12-22 21:25)_
- Things that fall use baked real physics and touch down on the beat, never a hand-keyed drop _(did-you-eat, 2026-12-23 03:19)_
- The paper he hands in says JOB APPLICATION, readable from the bin _(did-you-eat, 2026-12-23 03:12)_
- A travelling camera runs through its keys without a stop at each one _(dad-calling, 2026-12-23)_
- When a grab is the story, the hands have real fingers that close round the wrist _(dad-calling, 2026-12-23)_
- Reflections in wet ground bend with rain rings _(dad-calling round 1 rejected, 2026-12-23 19:24)_
- Arms, legs and fingers are one skin with rounded bends: no seam at knees and elbows _(dad-calling, 2026-12-23 20:05 ("his legs are glitched"))_
- Rain is painted after the camera blur; blurred sideways the streaks become little boxes _(dad-calling, 2026-12-23)_
- A planted sole lies flat, a standing leg is nearly straight, only a foot that lifts tilts _(dad-calling, 2026-12-23 20:05 ("his legs are glitched"))_
- A chat is a phone that lives: keys light up under the thumb, letters appear and are deleted, bubbles bounce in and push the list up, dots, ticks 1 -> 2 -> blue, last seen, missed calls, own sounds _(all-good, 2026-12-25 ("the chat must look very realistic, without animation it felt like a still"))_
- The captions draw the living phone and the gates can read its messages _(all-good, 2026-12-25)_
- Things and bodies have weight: exact springs after a hit, jumps with real gravity, a runner who starts from a push, paper that flutters _(all-good, 2026-12-25 ("the real physics is still not there"))_
- A foot or a thing that lands in a puddle throws up strands and drops of water and rings run out: Splash() in wetkit.py paints them after the blur. Drops made of 3D balls turn into little white boxes in the motion blur and look like bits of paper _(all-good, 2026-12-25 (own check of the landing))_
- The one line on a phone that carries the story is the only thing in focus while it must be read (Chat look=), the rest sinks into the dark _(all-good, 2026-12-25 (last seen yesterday, when the song dies))_
- Two people hold hands so that it reads up close: one hand lies on the other, the lower one turns its palm up and closes round it, thumb over the wrist: Grip.hold() in handkit.py, one Grip.lay() for the hand on top _(all-good, 2026-12-25 (dad and son at the table, no words))_

## Checked before every render (41)

- Every arm ends in a round hand _(marry-me)_
- Elbows hang down, never poke up _(marry-me)_
- No hand, foot or body jumps between two frames _(marry-me)_
- Bodies never pass through each other, hugs included _(dad-shoes)_
- Feet stay planted when he walks or runs, no skating _(crowd-cliff)_
- Feet never sink into the floor _(crowd-cliff)_
- The phone, box or bottle is really in his hand _(reel app)_
- Characters never freeze _(marry-me)_
- Running steps land on the beat _(dad-shoes)_
- Smooth camera, no jerks _(dad-shoes, crowd-cliff)_
- Hero is never too zoomed in or too small _(dad-shoes)_
- One steady framing per place _(dad-shoes)_
- Camera never inside or hugging a body _(crowd-cliff)_
- Nobody is parked half out of the frame _(dad-shoes)_
- Cuts, hits and slow-mo land on the beat _(dad-shoes)_
- At least one slow-mo that snaps back to speed _(dad-shoes)_
- At least one camera swing back to him _(dad-shoes)_
- Max one white flash _(dad-shoes)_
- Grind cuts keep him in the same spot of the frame _(marry-me)_
- Real close-ups in every reel _(marry-me)_
- Enough different places _(marry-me)_
- The comeback part never sits on one shot _(marry-me)_
- No shot too short to understand _(marry-me, dad-shoes)_
- Something new happens all the time, no dead middle _(crowd-cliff)_
- Under 30 s unless a longer story is agreed _(crowd-cliff)_
- In a remake the cuts sit on the ref's cuts _(dad-shoes)_
- Words that show what is at stake on frame 1 _(dad-shoes)_
- One thing at a time in the hook _(marry-me)_
- A person on frame 1 _(marry-me)_
- Chat slides in and types live, never a screenshot _(marry-me)_
- Every caption and message stays long enough to read _(marry-me)_
- Captions stay in the safe area and never overlap _(dad-shoes)_
- Captions never cover his face _(miners)_
- No doubled captions: every frame is really rendered _(dad-shoes)_
- Words at the end that people answer _(crowd-cliff)_
- Sound starts on frame 1 in the plan _(crowd-cliff)_
- A comment can never swallow a line of the scene _(dad-shoes)_
- A reel without its plan cannot be rendered _(marry-me)_
- A transition effect sits only where something on screen already moves that way _(marry-me v4, 2026-12-22 21:25)_
- A phone is a dark body with a lit screen, its lower half inside the fist, never a white stick next to the hand _(did-you-eat, 2026-12-23 02:31)_
- Words in a chat are at least 62 pixels high while they are read: whole phone for a third of a second, then close on the last bubble and the message bar _(all-good, 2026-12-25 (fall clip: small text on a big dark screen))_

## Checked on the picture and the finished video (10)

- The hero stands out from what is behind him in every place _(crowd-cliff)_
- No place is too dark _(crowd-cliff, dad-shoes)_
- Sound on frame 1 of the finished video _(crowd-cliff)_
- Sound and picture have the same length _(crowd-cliff)_
- Song at a normal loudness, turned down in the export when it is too hot _(crowd-cliff)_
- No frozen picture in the finished video _(marry-me)_
- No black hole in the video _(crowd-cliff)_
- No single odd frame _(dad-shoes)_
- Max one flash in the finished video _(dad-shoes)_
- 1080x1920, and files small enough to play and post from the phone _(crowd-cliff)_

## Only a person can judge (the plan must answer it) (34)

- Someone who knows nothing about it: what do they say happens, scene by scene? _(marry-me)_
- Why does the first second stop a stranger from scrolling? _(dad-shoes)_
- Which real situation will viewers recognise themselves in? _(idea rule)_
- What is our own here, compared with the ref and our last reels? _(dad-shoes)_
- Where does the wronged person see it, freeze and react? _(marry-me)_
- How does each grind scene lead into the next one? _(marry-me)_
- Which object shows the point, and would everyone get it at once? _(dad-shoes)_
- If he enters a place: is it one move with him through the door? _(marry-me)_
- Next to the ref, shot by shot: which shots still lose? _(marry-me, crowd-cliff)_
- Does the song fit the mood, and is it the one the person picked? _(marry-me)_
- Did the person see the stills or plan and say go? _(standing rule)_
- Which movement or object carries each cut, and which cuts have no effect at all? _(marry-me v4)_
- What will people write or who will they send it to after the last line? _(2026-12-22)_
- Where does the ref still win in the idea score, and did the person see it? _(2026-12-22)_
- Name the story job of the props in each scene, and what each zoom leads to _(2026-12-22 20:01)_
- What does he win, and how many viewers want exactly that? _(2026-12-22 19:53)_
- Which moment is the saddest, how long does it stay, and is it free of edit effects? _(did-you-eat, 2026-12-23 03:17)_
- At every cut out of a moving camera: does the next shot carry the same speed on? _(did-you-eat, 2026-12-23 04:44)_
- For every tear, crack and splash: what on screen causes it, and does it start exactly there? _(did-you-eat, 2026-12-23 04:41 and 04:45)_
- Look at the ten frames before the drop: does anything already show what the drop reveals? _(dad-calling, 2026-12-23)_
- For every step of the scene: who or what on screen causes it? _(dad-calling round 1 rejected, 2026-12-23 19:24)_
- For each light and glow in every scene: which visible lamp, sign or screen makes it? _(dad-calling round 1 rejected, 2026-12-23 19:24)_
- In every pull or push: do both bodies show the weight, leaning against each other? _(dad-calling round 1 rejected, 2026-12-23 19:24)_
- Every phone in a close-up: are thumb and fingers round it, and does it move with the forearm? _(dad-calling, 2026-12-23)_
- Did dot_check.py run on the finished clip and did somebody look at the frames it lists? _(dad-calling, 2026-12-23)_
- Before the rescue: is the rescuer nowhere in the picture, not even in the background? _(dad-calling v1, 2026-12-24 ("a 3rd person is already there"))_
- Night or show scene: is every glow made by a lamp in the picture, and is black still black? _(dad-calling v1, 2026-12-24 ("glowing without reason"))_
- Does beat_drift.py show the same offset in every row, from the first to the last beat? _(dad-calling v3, 2026-12-24)_
- For each hit, fall and landing: which body part or thing takes the force, and in how many frames does it come to rest? _(all-good, 2026-12-25 ("him falling from the bike doesn't feel like that"))_
- For every seat, bike, table and wall: does an arm, a leg or a thing go through it in any frame? Look at the stills at full size. _(all-good, 2026-12-25 (his near leg cut through the scooter))_
- For every phone, letter, sign and screen in the picture: what is on it, and does it still read as that thing at 60 pixels wide? _(all-good, 2026-12-25 (his phone in the doorway))_
- When a body part is swapped for a close-up: same dirt, wounds, ring and light as the arm it hangs on? _(all-good, 2026-12-25 (a clean hand on a filthy arm looked like a brown ball at the wrist))_
- Which things fill more than a quarter of the picture at any moment? Render those frames at full size: do you see corners, flat patches or edges of triangles? _(all-good, 2026-12-25 (mom's plate looked like toy blocks when the camera went past it))_
- For every crouch and every bend with something in his hands: look at each frame of it at full size, not at every third one. _(all-good, 2026-12-25 (a black square on the pay envelope, frame 859 = the outline of his shoulder))_
