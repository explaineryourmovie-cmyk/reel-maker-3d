"""Edit-feel kit (2026-12-22): makes a Blender reel feel EDITED, on the beat. Pure python, no bpy.
ramp = Ramps([(t_in, t_hit, speed, t_out)], dur): slow-mo between t_in and t_hit, back to full speed by t_out.
  acting time = ramp(t). Feed it to every pose/prop/walk phase; captions, camera beats and music stay on real t.
swing(t, t_pass, hold, back, amount): camera offset that lets the action run past the lens, then swings back to the hero.
punch(t, hits, amt): fast zoom-in on each hit that eases out (fov multiplier). snap(t, beats): nearest beat time."""
import math
def _s(x): x = max(0., min(1., x)); return x * x * (3 - 2 * x)
class Ramps:
    def __init__(s, ramps, dur, fps=240):
        s.r, s.fps = ramps, fps; s.tab = [0.0]
        for i in range(int(dur * fps) + 2): s.tab.append(s.tab[-1] + s.speed(i / fps) / fps)
    def speed(s, t):
        v = 1.0
        for a, h, k, o in s.r:
            e = min(.12, (h - a) / 3)
            if a <= t < h: v = min(v, 1 + (k - 1) * _s((t - a) / e))
            elif h <= t < o: v = min(v, k + (1 - k) * _s((t - h) / (o - h)))
        return v
    def __call__(s, t): x = max(0, t) * s.fps; i = min(int(x), len(s.tab) - 2); return s.tab[i] + (s.tab[i + 1] - s.tab[i]) * (x - i)
def swing(t, t_pass, hold=.25, back=.55, amount=1.0):
    if t < t_pass: return amount * _s((t - t_pass + .35) / .35)
    if t < t_pass + hold: return amount
    x = (t - t_pass - hold) / back; return 0.0 if x >= 1 else amount * (1 - _s(x)) - amount * .06 * math.sin(math.pi * _s(x))
def punch(t, hits, amt=.07, up=.05, down=.35):
    k = 0
    for h in hits:
        d = t - h; k = max(k, _s((d + up) / up) if -up <= d < 0 else (1 - _s(d / down)) if 0 <= d < down else 0)
    return 1 - amt * k
def snap(t, beats): return min(beats, key=lambda b: abs(b - t))
# ---------- edit look on the finished frame, before the captions (2026-12-22, "make it look like a crazy edit") ----------
def stepz(r, L):
    """the MARRY ME? mirror zoom. L = [(beat, fov)]: snaps to each fov on its beat with a small overshoot, then creeps so it never parks. r = beats now"""
    i = max(n for n, q in enumerate(L) if n == 0 or r >= q[0]); f = r - L[i][0]; p = L[max(0, i - 1)][1]; return (L[i][1] + (p - L[i][1]) * math.exp(-f * 11) * math.cos(f * 8)) * (1 - .022 * max(0, f))
class EditFX:
    """cuts {time: (kind, strength)}: the picture speeds up into the cut and lands out of it IN THE SAME DIRECTION, so the eye is carried across.
      shatter = the old picture is a mirror and bursts at the viewer (shatter.py), once per reel.
      zoom = push through (old shot grows, new shot grows into place) | whip / whipl = the world runs left / right | drop / rise = the camera falls / jumps | spin
    hits {time: strength}: punch + colour split for 4 frames on the beat. pulse [(t0, t1, amount)] + beats: small punch on every beat of the grind.
    a hit may be (strength, degrees): the picture also kicks sideways. bursts {time: strength}: the drop. A shock ring runs out from the middle and the picture streaks outward.
    Captions are drawn afterwards and stay still. Keep strength <= .3 on a match cut, or the matching pose is lost. No flashes here.
    MARRY ME? v4 looked off at some cuts for 3 reasons, all fixed here (2026-12-22): the frame ON the cut was sharp between blurred ones and sat at the far end of the move (a one-frame jump);
    a zoom grew into the cut and shrank out of it (bounce); strong effects sat on cuts where nothing moved (whip from a still mirror to a parked truck, spin on a jar). So now: blur on every frame, one direction, and only cuts named in plan.json with a reason"""
    PRE, POST = .167, .267; dir = '.'
    def __init__(s, cuts=None, hits=None, pulse=None, beats=(), bursts=None):
        if pulse and not isinstance(pulse[0], (list, tuple)): beats = pulse[3] if len(pulse) > 3 else beats; pulse = [pulse[:3]]   # old reels: one (t0, t1, amount, beats)
        on = lambda q: {math.ceil((c - .017) * 30 - 1e-6) / 30: v for c, v in (q or {}).items()}; s.cuts, s.hits, s.bursts = on(cuts), on(hits), on(bursts)   # the first frame that really shows the new shot (Reel.shot switches .017 s early)
        s.pulse, s.B = pulse or [], beats
    @classmethod
    def from_plan(cls, plan, B):
        """hits and beat pulse come by themselves inside the montage (or from the first hit to the last place). Cut effects do NOT: name them, with the movement that carries them.
        plan.json "fx": {"cuts": [[t, kind, strength, why]], "hits": [[t, strength]], "pulse": [[t0, t1, amount]]} replaces a part, "fx": false turns it off"""
        q = plan.get('fx', {})
        if q is False: return cls()
        win = plan.get('montage') or ([[plan['hits'][0], plan['sets'][-1][0]]] if plan.get('hits') else []); inside = lambda t: any(a <= t <= b for a, b in win)
        hits = q.get('hits', [[h, .6] for h in plan.get('hits', []) if inside(h)]); p = q.get('pulse', [[a, b, .02] for a, b in win]); p = [p] if p and not isinstance(p[0], (list, tuple)) else p
        return cls({c[0]: (c[1], c[2]) for c in q.get('cuts', [])}, {h[0]: h[1] for h in hits}, p, B, dict(q.get('bursts', [])))
    def at(s, t):
        z, dx, rot, split, dy = 0., 0., 0., 0., 0.
        for c, (kind, k) in s.cuts.items():
            d = t - c + 1e-5; side = -1 if d < 0 else 1
            if not -s.PRE <= d < s.POST: continue
            if kind == 'shatter': continue   # the pieces of the old picture are the whole effect
            e = (1 + d / s.PRE) ** 2.4 if d < 0 else (1 - d / s.POST) ** 3
            if kind == 'whip': dx += side * e * k * .9
            elif kind == 'whipl': dx -= side * e * k * .9
            elif kind == 'drop': dy += side * e * k * .7
            elif kind == 'rise': dy -= side * e * k * .7
            elif kind == 'spin': rot += -side * e * 16 * k; z += e * .55 * k
            else: z += e * .7 * k if d < 0 else -e * .3 * k
            split = max(split, e * .35 * k)
        for h, k in s.hits.items():
            d = t - h; k, tilt = k if isinstance(k, (tuple, list)) else (k, 0)
            if -1e-4 <= d < .4: q = math.exp(-max(0, d) * 13); z += .09 * k * q; rot += tilt * q; split = max(split, k * q)
        for a, b, n in s.pulse:
            if a <= t < b: d = min((t - q for q in s.B if q <= t + .001), default=9); z += n * math.exp(-max(0, d) * 12)
        return z, dx, rot, split, dy
    def burst(s, path, d, k):
        """d = seconds since the drop. Shock ring (bends the picture where it passes) + streaks outward from the middle, gone after .4 s"""
        import numpy as np
        from PIL import Image
        im = Image.open(path).convert('RGB'); W, H = im.size; cx, cy = W * .5, H * .52; q = k * math.exp(-d * 9); n = 20; acc = np.zeros((H, W, 3), np.float32)
        for i in range(n): m = 1 / (1 + .3 * q * i / n); acc += np.asarray(im.transform((W, H), Image.AFFINE, (m, 0, cx * (1 - m), 0, m, cy * (1 - m)), Image.BILINEAR), np.float32)
        a = np.asarray(im, np.float32); yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); dx, dy = xx - cx, yy - cy; r = np.hypot(dx, dy) + 1e-3
        e = np.clip((r / W - .12) / .35, 0, 1)[..., None] * min(1, q * 1.6); o = a * (1 - e) + acc / n * e   # the middle stays sharp, so the action reads
        R = (.08 + d * 3.6) * W; g = np.exp(-((r - R) / (.06 * W)) ** 2) * k * math.exp(-d * 5); s_ = g * .07 * W / r; o = o[np.clip(yy - dy * s_, 0, H - 1).astype(int), np.clip(xx - dx * s_, 0, W - 1).astype(int)] + (g * 46)[..., None]
        Image.fromarray(np.clip(o, 0, 255).astype(np.uint8)).save(path)
    def moved(s, t, dt=1 / 30):
        """where the picture is at the start, middle and end of this frame's shutter. On a cut the shutter stays inside the shot that is on screen, so that frame is blurred like its neighbours"""
        lo, hi = t - dt * .5, t + dt * .5
        for c in s.cuts: lo, hi = (max(lo, c), hi) if t >= c - 1e-4 else (lo, min(hi, c - 2e-5))
        for h in s.hits: lo, hi = (max(lo, h), hi) if t >= h - 1e-4 else (lo, min(hi, h - 2e-4))   # a punch snaps in, only its way back is blurred
        a0, b = s.at(lo), s.at(hi); g = min(3., dt / max(hi - lo, 1e-4)); return a0, s.at(t), tuple(x + (y - x) * g for x, y in zip(a0, b))
    def apply(s, path, t, dt=1 / 30):
        import numpy as np
        from PIL import Image
        for c, (kind, _) in s.cuts.items():
            if kind == 'shatter' and -1e-4 <= t - c < .85: import shatter; shatter.burst(path, s.dir, max(0, t - c) + .012, .3)
        for b_, k in s.bursts.items():
            if -1e-4 <= t - b_ < .4: s.burst(path, max(0, t - b_), k)
        a0, a, b = s.moved(t, dt)
        if max(abs(x) for q in (a0, a, b) for x in q) < .004: return
        im = Image.open(path).convert('RGB'); W, H = im.size; src = np.asarray(im); far = lambda i: max(abs(q[i]) for q in (a0, a, b))
        px = min(W - 1, int(W * (far(1) + .06 + max(0, -min(a0[0], a[0], b[0])) * .7))) if far(1) > .002 or min(a0[0], a[0], b[0]) < 0 or far(4) > .002 else 0; py = min(H - 1, int(H * (far(4) + .06 + max(0, -min(a0[0], a[0], b[0])) * .7))) if px else 0
        if px: src = np.pad(src, ((py, py), (px, px), (0, 0)), 'reflect')   # mirrored sides, only ever seen blurred
        big = Image.fromarray(src); D_ = [abs(b[j] - a0[j]) for j in range(5)]
        n = 1 + min(36, int((D_[0] * W * .5 + D_[1] * W + D_[4] * H + D_[2] * W / 90) / (7 * W / 1080))); acc = np.zeros((H, W, 3), np.float32)
        for i in range(n):
            f = (i + .5) / n; z, dx, rot, _, dy = (a0[j] + (b[j] - a0[j]) * f for j in range(5)) if n > 1 else a; q = 1 / (1 + max(-.3, z)); r = rot * math.pi / 180; c, w = math.cos(r) * q, math.sin(r) * q; cx, cy = W / 2, H * .47
            acc += np.asarray(big.transform((W, H), Image.AFFINE, (c, w, cx - c * cx - w * cy + px - dx * W * q, -w, c, cy + w * cx - c * cy + py - dy * H * q), Image.BICUBIC), np.float32)
        o = acc / n; p = int(round(a[3] * 9 * W / 1080))
        if p: o = np.stack([np.roll(o[..., 0], p, 1), o[..., 1], np.roll(o[..., 2], -p, 1)], -1); o[:, :p, 0] = o[:, p:p + 1, 0]; o[:, W - p:, 2] = o[:, W - p - 1:W - p, 2]
        Image.fromarray(np.clip(o, 0, 255).astype(np.uint8)).save(path)
if __name__ == '__main__':
    r = Ramps([(3, 4, .3, 4.3)], 10); assert abs(r(2) - 2) < .01; assert all(r(i / 30 + 1 / 30) > r(i / 30) for i in range(290)); assert 3.3 < r(4) < 3.45; assert abs((r(9) - r(8)) - 1) < 1e-3
    assert swing(1, 2) == 0 and swing(2.1, 2) == 1 and swing(3, 2) == 0; assert abs(punch(5, [5]) - .93) < 1e-9; P_ = dict(sets=[[0, 4, 'a'], [4, 8, 'b'], [8, 12, 'c']], hits=[1, 5], montage=[[4, 12]])
    f = EditFX.from_plan({**P_, 'fx': {'cuts': [[4, 'zoom', .5, 'he runs']]}}, [4, 4.5, 5]); assert f.at(2) == (0, 0, 0, 0, 0) and f.at(3.99)[0] > .25 and f.at(4.01)[0] < 0 and list(f.hits) == [5]; assert not EditFX.from_plan(P_, []).cuts and EditFX.from_plan({**P_, 'fx': False}, []).at(4.01)[0] == 0
    for kind, i in (('whip', 1), ('zoom', 0), ('drop', 4)):   # one direction through the cut, and the frame on the cut is blurred as much as its neighbours
        f = EditFX({4: (kind, .5)}); V = [f.moved(4 + n / 30) for n in (-2, -1, 0, 1)]; v = [b[i] - a[i] for a, _, b in V]; assert all(x * v[0] > 0 for x in v) and min(map(abs, v)) > .02, (kind, v)
    assert abs(stepz(1.6, [(0, 30), (1, 20)]) - 20) < .6; print('edit_fx OK')
