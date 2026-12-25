"""Real weight (2026-12-25, person on the first ALL GOOD clip: "the real physics is still not there"). Exact little formulas instead of eased keys; all times in SECONDS, so every frame can be computed alone.
  spring(t, v0, hz, z)          something gets a knock and swings out: a chest that takes a slap, a parked scooter, a head on its neck
  settle(t, x0, v0, x1, hz, z)  something arrives with a speed and comes to rest: knees after a landing (v0 = the speed of the fall, see hop)
  hop(t, z0, z1, T)             free flight between two heights in T seconds with real gravity -> height, speed at the start, speed at the end. T seconds in the air = 1.2 T^2 metres high, no more
  sprint(t, a, v0)              distance of somebody who starts running: he needs half a second to get fast, and he leans into it (lean = about atan(a / g))
  legs2(hip, yaw, n, f)         leg angles that keep both feet on their places on the ground while the body moves
  Flutter(...)                  a sheet of paper in the air: the throw dies at once, then it sinks about 1 m/s and swings from side to side until it lies on the floor
Rules that go with it: whoever pushes something moves back himself; the head comes a moment after the chest; a foot stays where it stands until it lifts; a thing that is hit needs a visible hit."""
import math, random
G9 = 9.81
def spring(t, v0, hz, z=.3):
    if t <= 0: return 0.
    w = 2 * math.pi * hz; d = w * math.sqrt(1 - z * z); return v0 / d * math.exp(-z * w * t) * math.sin(d * t)
def settle(t, x0, v0, x1, hz, z=.5):
    if t <= 0: return x0
    w = 2 * math.pi * hz; d = w * math.sqrt(1 - z * z); a = x0 - x1; b = (v0 + z * w * a) / d; return x1 + math.exp(-z * w * t) * (a * math.cos(d * t) + b * math.sin(d * t))
def hop(t, z0, z1, T): v = (z1 - z0) / T + G9 * T / 2; return z0 + v * t - G9 * t * t / 2, v, v - G9 * T
def sprint(t, a=8., v0=0., top=7.):
    """the push fades while he gets faster"""
    if t <= 0: return 0.
    k = top / a; return v0 * t + top * (t - k * (1 - math.exp(-t / k)))
class Flutter:
    """call(t) -> place, turn matrix (3x3) of a card that is drawn standing up with its picture to the front, k = 0-1 how much it already lies"""
    def __init__(s, t0, p, v, floor, yaw=0., sink=1.05, sway=.10, hz=1.5, drag=5., seed=0):
        rn = random.Random(seed); s.t0, s.p, s.v, s.fl, s.yaw, s.sk, s.sw, s.hz, s.k, s.ph = t0, p, v, floor, yaw, sink, sway, hz * rn.uniform(.85, 1.2), drag, rn.uniform(0, 6.28); s.T = next((i / 120 for i in range(1, 600) if s.free(i / 120)[2] <= floor), 5.)
    def free(s, a):
        q = (1 - math.exp(-s.k * a)) / s.k; g = min(1., a / .3); d = s.sw * g * (math.sin(2 * math.pi * s.hz * a + s.ph) - math.sin(s.ph)); return (s.p[0] + s.v[0] * q - math.sin(s.yaw) * d, s.p[1] + s.v[1] * q + math.cos(s.yaw) * d, s.p[2] + (s.v[2] + s.sk) * q - s.sk * a)
    def __call__(s, t):
        from mathutils import Euler
        a = max(0., t - s.t0); b = min(a, s.T); x, y, z = s.free(b); lie = min(1., max(0., (a - s.T + .10) / .16)); lie = lie * lie * (3 - 2 * lie); tl = .60 * math.cos(2 * math.pi * s.hz * b + s.ph) * (1 - lie); w = .0025 * math.sin((a - s.T) * 9) * math.exp(-(a - s.T) * 1.5) if a > s.T else 0.
        return (x, y, max(z, s.fl) + w), Euler((0, 0, s.yaw + .5 * b)).to_matrix() @ Euler((-math.pi / 2 + tl, 0, 0)).to_matrix(), lie
def legs2(hip, yaw, n=None, f=None, sc=1., wide=0.):
    """angles for stickfig that put the ankles on world points (x, y, height of the sole), n = near foot, f = far foot. Works for every yaw because it measures along the way he faces.
    wide=1: the leg also leans sideways to its point (0 = straight below the hip), so his leg goes around the scooter he sits on, not through it"""
    o, A, B, fx, fy = {}, .42 * sc, .39 * sc, math.cos(yaw), math.sin(yaw); sx, sy = (-fy, fx) if fx >= 0 else (fy, -fx)
    for k, p in (('n', n), ('f', f)):
        if p is None: continue
        ex, ey = p[0] - hip[0], p[1] - hip[1]; dx = ex * fx + ey * fy; dz = p[2] + .062 * sc - hip[2]; q = 1.
        if wide: rl = wide * math.atan2(-(ex * sx + ey * sy) - (.0525 if k == 'n' else -.0525) * sc, -dz); q = 1 / math.cos(rl); o[k + 'roll'] = math.degrees(rl); dz *= q
        for _ in range(3):   # the sole turns with the shin, so the ankle ends a little higher
            L = max(.12, min(math.hypot(dx, dz), (A + B) * .998)); ph = math.atan2(dx, -dz); al = math.acos(max(-1, min(1, (A * A + L * L - B * B) / (2 * A * L)))); be = math.acos(max(-1, min(1, (B * B + L * L - A * A) / (2 * B * L)))); th, kn = ph + al, al + be; toe = math.sin((th - kn) * .55) * .13 * sc; dz = (p[2] + .062 * sc + max(0, -toe) - hip[2]) * q
        o[k + 'th'], o[k + 'kn'] = math.degrees(th), math.degrees(kn)
    return o
if __name__ == '__main__':
    z = [hop(i / 100, .87, .80, .5)[0] for i in range(51)]; assert abs(z[-1] - .80) < 1e-6 and .25 < max(z) - .87 < .32, max(z)
    assert abs(settle(1e-6, .8, -2.6, .87, 1.5) - .8) < 1e-4 and abs((settle(1e-3, .8, -2.6, .87, 1.5) - .8) / 1e-3 + 2.6) < .05 and abs(settle(3, .8, -2.6, .87, 1.5) - .87) < .002
    assert spring(0, 5, 2) == 0 and abs(spring(3, 5, 2)) < 1e-3 and .2 < sprint(.25) < .3 and 1.2 < sprint(.7) < 2.2
    f = Flutter(0, (0, 0, .5), (1, 0, 1.5), .01); assert .4 < f.T < 1.2, f.T; print('weight OK')
