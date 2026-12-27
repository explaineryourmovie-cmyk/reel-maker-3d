"""0:37.5-0:43, run by down.py: in the ring with mom. He x < 0 looks right, she x > 0 looks left, the giant lies behind them on dad's spot."""
def hall(k, warm):
    rg = ropes_ring(c); [setattr(o, 'hide_render', True) for o, a in rg[3]]; world((.10, .14, .26), .05); back(c, (.020, .016, .024), (1, .72, .42), e=.6); people(c, 3, k, 1 if warm else 2)
    light('SPOT', (-.3, -.9, 5.4), (.25, -.35, RH + .4), 1100, (1, .93, .82), .10, c, 32, .5); light('AREA', (0, -3.4, RH + 1.2), (.2, 0, RH + .8), 32, (1, .86, .70), 1.6, c); light('AREA', (1.6, 2.2, RH + 2.4), (.2, -.3, RH + .9), 90, (1, .66, .36), 1.0, c)
SKIN = dict(emit=.03, far=WHITE_); wet = tuple(v * .5 for v in MOM['dress']); Y0 = -.45
if SHOT in ('knees', 'hug'):
    hall(.32, True); h = Actor('hero', c, **SON); m = Actor('mom', c, sc=.98, dress=wet, shoes=(.2, .1, .08), **SKIN); lk = Locks(c, (.33, .34, .37), .98, True)
    if SHOT == 'knees':
        g = giant(c, old=True); g.pose(P(lean=88, nk=4, nth=-86, nkn=6, fth=-80, fkn=12), (1.12, YB - 1.0), PI, rz=RH + .20, nh=(-.62, YB - 1.35, RH + .12), fh=(-.5, YB - .5, RH + .12))
        J = h.pose(P(lean=14, nk=26, nth=6, nkn=94, fth=-2, fkn=86, ntoe=-60, ftoe=-60), (-.34, Y0), 0, rz=RH + .47, nh=(-.16, Y0 - .16, RH + .36), fh=(-.10, Y0 + .14, RH + .38), breath=0); G_ = [Glove(c, GLV, 'glR') for _ in 'nf']
        for q, k in zip(G_, 'nf'): h.hand[k].hide_render = True; q.put(J[k + 'h'], J[k + 'e'])
        jm = m.pose(P(lean=12, nk=16, nth=8, nkn=8, fth=-6, fkn=6), (.56, Y0), PI, rz=RH + .80, nh=(.10, Y0 - .13, RH + 1.03), fh=(.10, Y0 + .15, RH + 1.06), breath=0); lk.put(jm, PI); H = J['head']
        CAM = (V((.10, -3.9, RH + 1.25)), V((.14, 0, RH + .74)), 39); A = dict(focus=4.3, blur=1.6, top=.8); fw = V((.62, -.78, .05))
    else:
        J = h.pose(P(lean=16, nk=14, nth=8, nkn=96, fth=-2, fkn=86, ntoe=-60, ftoe=-60), (-.20, Y0), 0, rz=RH + .47, nh=(.36, Y0 - .15, RH + .70), fh=(.38, Y0 + .16, RH + .86), breath=0); H = J['head']; q = Glove(c, GLV, 'glR'); q.put((-.52, Y0 - .35, RH + .10), (-.70, Y0 - .30, RH + .09))
        jm = m.pose(P(lean=12, nk=18, nth=10, nkn=96, fth=2, fkn=88, ntoe=-60, ftoe=-60), (.42, Y0 + .15), PI, rz=RH + .47, nh=(-.16, Y0 - .15, RH + .74), fh=(-.10, Y0 + .14, RH + 1.0), breath=0); lk.put(jm, PI)
        CAM = (V((-.25, -2.9, RH + .95)), V((.08, 0, RH + .80)), 40); A = dict(focus=3.3, blur=2.4, top=.8); fw = V((.25, -.95, .05)); T = [('I CAME BACK.', .5, .13, .115, 1, W1)]
    nose(c, H, fw, (0, 0, -1), 1, .9); cut_brow(c, H, fw, (0, 0, 1))
if SHOT == 'hand':
    hall(.22, True); B = mat('skinH', (.93, .92, .90), .03); mat('tape', TAPE); mat('tape2', TAPE); recol('tape', (.50, .27, .08)); recol('tape2', (.34, .18, .05)); tp = MATS['tape']; z = RH + .95; y = Y0
    him = Grip('gh', c, B, wrap=tp); him.lay((0, y, z), (1, 0, 0), (0, 0, 1), (-.16, y, z - .03), curl=.9); a1 = Limb(2, B, c, fid()); a1.put([(-.16, y, z - .03), (-.75, y + .05, z - .22)], .052); w = Wrap(c, 8); w.put((-.10, y, z - .01), (-.75, y + .05, z - .22), .9)
    up_ = Grip('mu', c, B); up_.wrap((-.13, y, z), (1, 0, 0), (0, 0, 1), (0, -1, 0), .054, (-.02, y + .16, z + .13), 1., (0, -1, 0)); a2 = Limb(3, B, c, fid()); a2.put([(-.02, y + .16, z + .13), (.35, y + .28, z + .24), (.85, y + .30, z + .30)], .048)
    lo = Grip('ml', c, B); lo.lay((.10, y - .015, z - .085), (-1, -.10, 0), (0, 0, -1), (.26, y, z - .10), curl=-.8); a3 = Limb(2, B, c, fid()); a3.put([(.26, y, z - .10), (.85, y + .05, z - .22)], .048)
    q = Glove(c, GLV, 'glR'); q.put((-.10, y + .55, RH + .10), (-.40, y + .60, RH + .09))
    CAM = (V((-.12, -1.75, z + .34)), V((-.01, y, z - .04)), 36); A = dict(focus=1.9, blur=3, top=.8)
