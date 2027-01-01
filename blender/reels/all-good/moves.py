"""Feet on fixed places (from dad-calling/scene.py): legs() bends knee and foot so both ankles reach their spots, steps() walks one foot from spot to spot"""
import math
from reelkit import ss, D
def legs(hip, nf, ff, yaw, sc):
    """thigh, knee and foot angles that put both ankles on their world places (x, height above the landing, pitch). A planted sole lies flat; only when the shin leans far does the heel come up"""
    o = {}; s = 1 if math.cos(yaw) >= 0 else -1; k_ = max(.05, abs(math.cos(yaw))); A, B = .42 * sc, .39 * sc
    for k, q in (('n', nf), ('f', ff)):
        x, z = q[:2]; pit = q[2] if len(q) > 2 else 0.; dx, dz0 = (x - hip[0]) * s * k_, z + .062 * sc - hip[1]; heel = 0.
        for _ in range(4):
            pt = pit + heel; dz = dz0 + max(0, -math.sin(pt * D)) * .13 * sc + max(0, math.sin(pt * D)) * .03 * sc; fx = dx + (.13 * sc * (1 - math.cos(pt * D)) if pt < 0 else 0)
            L = min(math.hypot(fx, dz), (A + B) * .9985); ph = math.atan2(fx, -dz); al = math.acos(max(-1, min(1, (A * A + L * L - B * B) / (2 * A * L)))); be = math.acos(max(-1, min(1, (B * B + L * L - A * A) / (2 * B * L)))); th, kn = ph + al, al + be; sh = (th - kn) / D; heel = heel * .5 + .5 * min(0., (sh + 34) * 1.1)
        o[k + 'th'], o[k + 'kn'], o[k + 'toe'] = th / D, kn / D, pt
    return o
def steps(r, x0, S_, slide=None, h=.12):
    """one foot: planted at x0, then for each (lifts, lands, x, z) an arc to the next place. slide = (from, to, metres): it skids while it carries weight"""
    x, z, p = x0, 0., 0.
    for a, b1, x1, z1 in S_:
        if r >= b1: x, z = x1, z1
        elif r > a: w = (r - a) / (b1 - a); e = ss(w); x, z = x + (x1 - x) * e, z + (z1 - z) * e + h * math.sin(math.pi * w); p = -30 * math.sin(2 * math.pi * w) if w < .5 else -13 * math.sin(2 * math.pi * w); break
        else: break
    if slide and r > slide[0] and x == S_[-2][2]: x += slide[2] * (1 - (1 - min(1, (r - slide[0]) / (slide[1] - slide[0]))) ** 2)
    return (x, z, p)
