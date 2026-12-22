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
if __name__ == '__main__':
    r = Ramps([(3, 4, .3, 4.3)], 10); assert abs(r(2) - 2) < .01; assert all(r(i / 30 + 1 / 30) > r(i / 30) for i in range(290)); assert 3.3 < r(4) < 3.45; assert abs((r(9) - r(8)) - 1) < 1e-3
    assert swing(1, 2) == 0 and swing(2.1, 2) == 1 and swing(3, 2) == 0; assert abs(punch(5, [5]) - .93) < 1e-9; print('edit_fx OK')
