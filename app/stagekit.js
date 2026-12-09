// STAGE KIT (2026-12-08) - how Rick's Clips stages + frames a character. Numbers measured by agents/tools/stage_study.py on 8 Rick refs
// (first 45 s each, 4 fps, white-head tracker) + by-eye read of 36 frames. Every camera that frames a person goes through STAGE.frame().
// WHY: the model alone never fixed "cheap"; Rick's characters look expensive because they are IN a set doing a job, framed small-to-medium,
// off-centre, usually with a second person, with the set cutting the body. A lone, centred, full-body figure in open space reads as a cheap 3D toy.
(function (root) {
  const STAGE = {};
  STAGE.REF = {   // medians over the 8 refs (per-ref values in agents/kit/STAGE_KIT.md)
    headH: { median: 10.4, CU: 11, MCU: 27, MS: 40, WS: 21 },   // head height % of frame; share of frames (%) per size class: CU>=20, MCU 12-20, MS 7-12, WS<7
    headY: { median: 45, p25: 40, p75: 51 },                    // head centre % from top: just ABOVE the middle (eyes ~ 42-46 %), never in the top third
    offCentre: 47,                                              // % of frames with head outside the middle third (x 33-67 %)
    xDev: 15,                                                   // median |x - 50| in % when off-centre
    twoShot: 55,                                                // % of frames with 2+ people (one talks, the other reacts)
    bodyCut: 50,                                                // % of character frames where a set object (counter, desk, rail, bed, booth) hides the legs/hips (by eye)
    jobItem: 80,                                                // % of frames where the character wears a job item (hat/cap/apron/tie/badge) (by eye)
    estab: 20,                                                  // % of frames that are character-free or tiny-character establishing shots of the place
  };
  // shot sizes: target head height (fraction of frame) and where the head sits
  STAGE.SIZE = { WS: 0.05, MS: 0.105, MCU: 0.16, CU: 0.22 };
  // recipes: when + why. pick by beat type; check() enforces the mix.
  STAGE.RECIPES = [
    { id: 'establish', size: 'WS', x: 0.5, y: 0.6, two: false, why: 'say WHERE first: place + set read before any face; the character is small, inside it (Rick: tree/road, ship in space, racetrack)' },
    { id: 'job-ms', size: 'MS', x: 0.62, y: 0.44, cut: true, why: 'the character DOING their job behind a counter/desk/rail; the set cuts the body so the outfit+prop+face are the picture' },
    { id: 'two-ms', size: 'MS', x: 0.64, y: 0.45, two: 'ots', why: 'talker framed off-centre, listener as a soft over-the-shoulder shape on the near side; looking room toward the listener' },
    { id: 'react-mcu', size: 'MCU', x: 0.58, y: 0.43, cut: true, why: 'the reaction to a cause: face big enough to read the expression, still in the set (counter edge at the bottom)' },
    { id: 'beat-cu', size: 'CU', x: 0.52, y: 0.42, why: 'only for the punch beat (shock, smirk, decision): one per ~6 s; the face IS the story' },
    { id: 'frame-in-frame', size: 'MS', x: 0.5, y: 0.47, why: 'porthole / doorway / scope / window frames the character = depth + a reason to look' },
  ];
  STAGE.RULES = [
    'Never a lone character centred in open ground: put a set object in front (body cut) or a second character in frame.',
    'Head centre 40-51 % from top; eyes never in the top third, never in the caption band (62-78 %).',
    'Off-centre about half the time (x 30-38 % or 62-70 %), with looking room toward what they look at.',
    'Mix sizes like Rick: ~20 % wide, ~40 % medium, ~27 % MCU, ~11 % CU. Medium is the default, not close-up.',
    'Every character wears one job item (hat/cap/apron/tie/badge) and holds or touches a story prop at chest height (not dangling at the hip).',
    'Characters look at someone or something IN the story (3/4 to camera), never into the lens unless addressing the viewer.',
    'Expression is set by the line: default deadpan half-lid, then one clear change per beat (grin, glare, shock); listeners stay still.',
  ];
  // frame(): camera for a framed character. H = head centre [x,y,z], hh = head height (world m), bearing = camera yaw around the subject (rad,
  // world), elev = camera height above head (m), size = 'MS'|..., x/y = where the head centre lands (0..1 from left/top), fov vertical deg, aspect w/h.
  STAGE.frame = ({ H, hh, bearing, elev = 0.05, size = 'MS', x = 0.6, y = 0.45, fov = 40, aspect = 9 / 16, headH }) => {
    const tv = Math.tan((fov * Math.PI) / 360), th = tv * aspect, f = headH || STAGE.SIZE[size];
    const d = hh / (2 * tv * f);
    const pos = [H[0] + Math.sin(bearing) * d, H[1] + elev, H[2] + Math.cos(bearing) * d];
    const fx = -Math.sin(bearing), fz = -Math.cos(bearing), rx = -fz, rz = fx;   // forward (cam->subject) and right vectors on the ground
    const sx = (x - 0.5) * 2 * d * th, sy = (0.5 - y) * 2 * d * tv;              // shift the aim the opposite way so the head lands at (x,y)
    const look = [H[0] - rx * sx, H[1] + elev * 0.5 - sy, H[2] - rz * sx];
    return { pos, look, fov, d };
  };
  // check(): staging gate over a shot list [{size, x, y, two, cut, jobItem, propUp}] -> {pass, rows}
  STAGE.check = (shots) => { const n = shots.length || 1, pc = (f) => Math.round((100 * shots.filter(f).length) / n);
    const rows = { medium_or_wider: pc((s) => s.size === 'MS' || s.size === 'WS'), closeups: pc((s) => s.size === 'CU'), off_centre: pc((s) => Math.abs((s.x ?? 0.5) - 0.5) > 1 / 6),
      lone_uncut: pc((s) => s.size !== 'WS' && !s.two && !s.cut), head_y_ok: pc((s) => (s.y ?? 0.45) >= 0.38 && (s.y ?? 0.45) <= 0.52), job_item: pc((s) => s.jobItem), prop_up: pc((s) => s.propUp) };
    const pass = rows.medium_or_wider >= 45 && rows.closeups <= 20 && rows.off_centre >= 35 && rows.lone_uncut <= 25 && rows.head_y_ok >= 80 && rows.job_item >= 80;
    return { pass, rows }; };
  root.STAGE = STAGE; if (typeof module !== 'undefined') module.exports = STAGE;
})(typeof window !== 'undefined' ? window : globalThis);
