"""Starter reel: passes every gate as it is. Change the story, keep the structure. Copy it with: python3 blender/tools/new_reel.py <name> <song> --from <s> --dur <s>
stills: python3 scene.py --times 0.5,6 --rs 1 --spp 4 --out /tmp/s    gates: python3 ../../tools/run_gates.py .    full render: GitHub workflow "Blender render" """
import sys, os
sys.path.insert(0, os.environ.get('KIT') or next(p for p in (os.path.join(os.path.dirname(os.path.abspath(__file__)), q) for q in ('../tools', '../../tools')) if os.path.isdir(p)))
from reelkit import *
WIDE = (0, -8.6, 1.75)   # one steady wide per place, only the lens moves
def s_room(c, cam):   # hook: one person, one thing. The chat slides in and he types live
    world((.2, .18, .28), .5); room(c, **LIVE, door=0, window=((.16, .2, .5), 1.1)); h = Actor('hero', c, **HERO); ph, em, L = phone(c)
    light('AREA', (-2, -5, 3.6), (0, 0, 1), 120, (1, .8, .6), 2, c); light('SPOT', (.9, -4.2, 2.6), (-.1, -.3, 1.2), 300, (.75, .84, 1), .5, c, 26); T0 = 'I start tomorrow'
    def upd(t, a):
        r = R.beat(t); n = int(K(r, (0, 0.), (2, len(T0), 'l'))); up = K(r, (5, 0.), (5.6, 1., 'b'))
        h.pose(P(lean=3, nk=24 - 26 * up, nth=4, nkn=5, fth=-5, fkn=5), (-.12, -.3), 0, nh=(.24, -.46, 1.2), fh=(.21, -.12, 1.17 + .012 * abs(math.sin(t * 22)) * (r < 2))); H = h.J['nh']; q = H + V((.05, .02, .1)); ph(q, (0, -24 * D, 0)); L.location = H + V((0, -.2, .24)); L.data.energy = 7
        M = ([(T0, 1, '21:47', 1 if r < 3 else 2, False)] if r >= 2.2 else []) + ([('You said that last year', 0, '21:48', 0, False)] if r >= 4.4 else [])
        return dict(cam=(WIDE, (0, 0, 1.62), K(r, (0, 31.), (8, 29., 'l'))), caps=wa(name='Bro', heart=False, dy=slide(r, -.2), msgs=M, an=[K(r, (2.2, 0.), (2.6, 1., 'b')), K(r, (4.4, 0.), (4.8, 1., 'b'))], body=268, bar=T0[:n] if r < 2.2 else '', typing=t if 3.2 < r < 4.4 else None),
                    air=dict(halos=[(H + V((.05, 0, .1)), .2, (.5, .75, 1), .5)], sat=1.2, top=.7), figs=dict(hero=h), held=[('phone', 'hero', 'n', q)])
    return upd
def s_gym(c, cam):   # work: weights go up on the beat
    world((.1, .12, .2), .55); gym(c); h = Actor('hero', c, **HERO); w = {k: group(c, lambda: dumbbell(c, 0, 0, 0, .1), (0, 0, 0)) for k in 'nf'}; light('SPOT', (0, -1.6, 5.2), (0, -.3, 0), 1100, (1, .92, .8), .12, c, 50); light('AREA', (-3, -5, 3), (0, 0, 1), 110, (.65, .75, 1), 2, c)
    def upd(t, a):
        r = R.beat(t); u = .5 - .5 * math.cos(math.pi * r); z = 1.42 + .42 * ss(u); hits = [x for x in R.plan['hits'] if R.shot(x) == R.shot(t)]
        h.pose(P(nth=8, nkn=6 * (1 - u), fth=8, fkn=6 * (1 - u), nk=-4), (0, -.3), -math.pi / 2, bulk=1.1, nh=(-.33, -.42, z), fh=(.33, -.42, z)); [w[k](h.J[k + 'h'] + V((0, .04, 0))) for k in 'nf']
        return dict(cam=(WIDE, (0, 0, 1.42), K(r, (0, 36.), (8, 33.5, 'l')) * punch(t, hits, .06)), caps=pop('DAY 1', (.5, .15), 1.5, t, R.at(t, .3)), shake=kick(t, hits, .025), air=dict(halos=[((0, 1.5, 2.75), .5, (1, .6, .15), .15)], top=.4), figs=dict(hero=h), held=[('weight ' + k, 'hero', k, h.J[k + 'h']) for k in 'nf'])
    return upd
def s_street(c, cam):   # run: planted feet, slow-mo into the hit, the camera lets him pass and swings back
    world((.08, .11, .24), .7); street(c, 17, (-1.15, 2.9, 6.95, 11.0)); h = Actor('hero', c, **HERO); kl = light('AREA', (0, -4, 4), (0, 0, 1), 260, (.7, .78, 1), 2, c); SW = R.plan['swings'][0]; b0 = round(R.bi(R.cut[R.shot(SW)])); T0 = R.cut[R.shot(SW)]
    def upd(t, a):
        u = R.steps(t, b0, SW); p, x, z = gait(u, True); h.pose(p, (x - .5, -.4), 0, rz=z, bulk=1.1)
        lag = swing(t, SW + .1, .12, .55, 1.1); cx = gait(1, True)[1] * u - .3 - lag; kl.location.x = x
        return dict(cam=((cx, -8.6, 1.6), (cx, 0, 1.38), K(t, (T0, 36.5), (SW, 34.), (SW + .6, 36.5)) * punch(t, [SW], .05)), roll=2 * lag, caps=[('RAIN', a, 1)] + pop('DAY 100', (.5, .12), 1.5, t, R.at(t, .3)), shake=kick(t, [SW], .025), air=dict(focus=9.0, blur=.9, top=.55), figs=dict(hero=h))
    return upd
def s_end(c, cam):   # close-up on him, and a line people answer
    world((.6, .5, .38), .55); room(c, **NEW, door=0, window=((1, .8, .55), 3)); h = Actor('hero', c, **HERO); light('AREA', (0, -2.5, 3.3), (0, 0, 1), 150, (1, .86, .64), 1.6, c); light('AREA', (-2, -6, 3), (0, 0, 1), 140, (1, .9, .78), 2, c)
    def upd(t, a):
        r = R.beat(t); h.pose(P(lean=-2, nk=K(r, (1, 16.), (2, -6., 'b')), nsh=-6, nel=12, fsh=6, fel=14), (0, -.3), 0, bulk=1.15)
        return dict(cam=(WIDE, (0, 0, 1.36), K(r, (0, 20.), (6, 17.5, 'l'))), caps=pop('WHAT DAY ARE YOU ON?', (.5, .1), 1.5, t, R.at(t, .3)), air=dict(top=.6, gain=.92), figs=dict(hero=h))
    return upd
R = Reel(__file__, {'bedroom': s_room, 'gym': s_gym, 'street': s_street, 'home': s_end})
if __name__ == '__main__': R.main()
