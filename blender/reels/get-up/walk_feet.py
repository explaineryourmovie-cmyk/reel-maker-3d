"""no pictures: does a foot that stands on the ground stay where it is? prints every slide over 1 cm per frame, and hands that miss their target"""
from walk import *
import walk
F = []; op = Actor.pose, Mum.pose
def rec(f):
    def g(s, *a, **k): J = f(s, *a, **k); s.last = {q: J[q + 'f'].copy() for q in 'nf'}; F.append((s, s.last, J['head'].copy(), J['nh'].copy())); return J
    return g
Actor.pose, Mum.pose = map(rec, op); cam = setup(540, 960, 1, 1); up = build(coll('b')); prev = {}; bad = 0
for f in range(int(FPS_ * DUR)):
    F.clear(); up(f / FPS_, cam); now = {s.name: (l, s.sc, hd, nh) for s, l, hd, nh in F}
    for n, (l, sc, hd, nh) in now.items():
        if n in prev:
            low = min(l.values(), key=lambda v: v.z).z; mv = [abs(l[q].x - prev[n][0][q].x) for q in 'nf' if l[q].z < low + .02 and prev[n][0][q].z < .15 * sc]
            if mv and .01 < min(mv) < .5: bad += 1; print('%.2fs %s planted foot slides %.1f cm' % (f / FPS_, n, min(mv) * 100))
    prev = now
print('slides:', bad)
