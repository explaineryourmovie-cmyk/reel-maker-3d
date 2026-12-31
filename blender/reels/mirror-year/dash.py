"""THE DASH (31 Dec, "him running to the wash basin should have better detail"): t = 700 + seconds, pictures 9000+. real recorded running (tools/realmove.py), drunk on top.
0 dark, it comes up: doubled over, hand on his mouth | .30 up and running | 1.08 through the door, cold light floods the room, his shadow falls on us | 1.40 cut"""
import draft as DR
from draft import *
import low as LW
from macro import *
T0_, DOOR_, END_ = .26, .70, 1.16
def s_dash(c, cam):
    s_den(c, cam, 'light'); D_ = dict(LW.SK); h, fl, zi, cg, fp, ph, G1, G2 = (D_[k] for k in ('h', 'fl', 'zi', 'cg', 'fp', 'ph', 'G1', 'G2')); S1, S2 = D_['lamp']; [q(AWAY) for q in (fl, zi, cg)]; ph((.20, -.36, .385), (0, 75 * D, .2)); fp.data.energy = S1.data.energy = S2.data.energy = 0; strength('bulbk', 0); strength('shade3', 0); fill = [o for o in c.objects if o.type == 'LIGHT' and o.data.type == 'AREA' and 10 < o.data.energy < 20][0]
    [setattr(o, 'hide_render', True) for q in (G1, G2) for o in q.objs]; [setattr(h.hand[k], 'hide_render', False) for k in 'nf']; f = V((math.cos(YAW), math.sin(YAW), 0)); H0 = V((-.98, .66, .55)); r = random.Random(5)
    for o in c.all_objects:   # the shade lies on the floor now
        if o.type == 'MESH' and any(m and m.name.split('.')[0] in ('shade3', 'trimr') for m in o.data.materials): o.matrix_world = Matrix.Translation((.30, -.80, .085)) @ Matrix.Rotation(1.5, 4, V((1, .5, 0)).normalized()) @ Matrix.Translation((-.06, .42, -.70))
        elif o.type == 'MESH' and any(m and m.name.split('.')[0] in ('bulbk', 'sack') for m in o.data.materials): o.hide_render = True
    gs = gloss('shardd', (.03, .24, .08), .08, .02); b = Batch(c); [b.box((r.gauss(.12, .30), r.gauss(-.62, .24), .008 if k % 3 else .012), (r.uniform(.008, .05), r.uniform(.006, .035), .004), gs, rot=(r.uniform(-.2, .2), r.uniform(-.2, .2), r.uniform(0, 3)), r=.001) for k in range(70)]; b.done()
    moon = light('SPOT', (-2.6, -2.2, 3.1), (-.5, .7, .7), 210, (.42, .58, 1.), .05, c, 48, .5); rim = light('AREA', (-1.5, 1.35, 2.35), (-.4, .4, .8), 16, (.45, .60, 1), .5, c); flood = light('SPOT', (.56, 3.3, 1.75), (.05, -.6, .35), 0, (.74, .95, .86), .035, c, 75, .35); hall = light('AREA', (.5, 2.5, 2.3), (.4, .8, .6), 0, (.70, .92, .82), .8, c)
    JG = RM.Move('jog', .10, 1.30, 1.02, turn=lambda q: (.95 - YAW) * float(ss((q + .08) / .40)), soft=1.4); P0 = (-.80, .47); print('steps', [round(T0_ + s_, 2) for s_, _ in JG.steps], [tuple(round(float(v), 2) for v in JG.at(u, P0, YAW)[0]['hip']) for u in (0, .3, .5, .7, .8, 1.)], flush=True)
    gag = P(lean=52, nk=34, nth=62, nkn=78, fth=38, fkn=70); aft = P(lean=56, nk=26, nth=78, nkn=80, fth=66, fkn=74); lr = lambda J: {k: np.array(J[k if len(k) > 2 else (('n' if k[0] == 'r' else 'f') + k[1])]) for k in ('hip', 'neck', 'head') + tuple(q + w for q in 'lr' for w in 'pkftseh')}
    def upd(t, a):
        t = t - 700; Jr, yw = JG.at(max(0, t - T0_), P0, YAW); Jr = RM.drunk(Jr, yw, lean=20 + 5 * math.sin(9 * t), roll=9 * math.sin(8.2 * t + .4), head=16 + 7 * math.sin(9 * t - .9)); k = e(t, .10, .44)
        if k < 1: u = e(t, 0, .34); Jr = RM.blend(lr(h.pose(mix(aft, gag, u), (H0.x + .10 + .12 * u, H0.y - .05 - .10 * u), YAW, rz=mix(H0.z + .05, .60, u), bulk=1.1)), Jr, k)
        f_ = np.array([math.cos(yw), math.sin(yw), 0]); hd = Jr['head']; Jr = RM.arm(Jr, 'r', hd + f_ * .16 + np.array([0, 0, -.10]), e(t, .04, .30)); Jr = RM.arm(Jr, 'l', (.30, 1.56, 1.18), e(t, DOOR_ - .16, DOOR_) * (1 - e(t, DOOR_ + .10, DOOR_ + .28))); h.pose(gag, None, yw, bulk=1.1, joints=RM.fig(Jr, yw)); hd = V(h.J['head'])
        op = -1.25 * e(t, DOOR_ - .01, DOOR_ + .15); D_['door'](op); D_['panel'].hide_render = op < -.01; k = -op / 1.25; flood.data.energy = 520 * k; hall.data.energy = 70 * k; strength('strip', 2.6); moon.data.energy = 210 * e(t, -.05, .20); fill.data.energy = 30 * e(t, -.05, .2) + 8
        cm = Sp(t, (0, (-.42, -2.9, .80)), (.35, (-.34, -2.95, .86)), (.75, (-.12, -2.6, .96)), (1.0, (.10, -2.1, 1.00)), (1.2, (.22, -1.75, 1.02))), Sp(t, (0, (-.66, .4, .72)), (.35, (-.52, .4, .84)), (.75, (.16, 1.0, .98)), (1.0, (.44, 1.6, 1.04)), (1.2, (.55, 2.2, 1.06))), Sp(t, (0, 27.), (.35, 31.), (.75, 35.), (1.0, 38.), (1.2, 36.))
        return dict(cam=cm, roll=2.2 * math.sin(8.2 * t) * e(t, .2, .5), shake=.020 * math.sin(43 * t) * e(t, .2, .5) + .05 * math.sin(60 * t) * math.exp(-max(0, t - DOOR_) * 10) * (t > DOOR_), air=dict(halos=[((.5, 1.7, 1.2), .34, (.62, .85, .78), .30 * k)] if k > 0 else [], sat=.96, top=.72, gain=1.28, blur=.3, focus=30), figs=dict(hero=h))
    return upd
