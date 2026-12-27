"""GET UP! 0:05-0:09.5, rough moving draft: mom's hand over his eyes, the floating walk home, the box, NEVER OPEN IT AGAIN.
One take, no cut. Their feet are planted on the ground; ring hall, street and room are one long strip that glides past faster than they walk: that is the float.
Not in the story text (ours): the boy grows up and mom turns grey during the walk, mom takes the gloves out of his hands.
python3 walk.py OUTDIR k n [step] [spp] | python3 walk.py OUTDIR at 12 48 60   (frame numbers, 30 fps, clip time 0 = reel 0:05)"""
from stills import *
from reelkit import gait
import shutil
FPS_, DUR = 30, 4.5
XH, DS = 3.62, 6.4          # where the room stands at the end, how far the strip glides more than they walk
W0, W1 = .30, 2.35          # walk starts, he stops at the table
def lerp(a, b, k): return a + (b - a) * k
def sm(t, a, b): return ss((t - a) / (b - a))
def grow(t): return lerp(.62, 1.0, sm(t, .95, 1.95))
def tracks():
    """integrate steps and distance once, so the feet stay where they land while he grows"""
    st = gait(1, False)[1]; N = 480; dt = DUR / N; v = lambda t: 1.62 * sm(t, W0, W0 + .35) * (1 - sm(t, W1 - .30, W1)); xs = [0.]; [xs.append(xs[-1] + v((i + .5) * dt) * dt) for i in range(N)]
    ub = [0.]
    for i in range(N): ub.append(ub[-1] + (xs[i + 1] - xs[i]) / (st * grow(i * dt)))
    k = round(ub[-1]) / ub[-1]; ub = [u * k for u in ub]            # he stops on a landed foot
    at_ = lambda a, t: (lambda q: a[int(q)] + (a[min(N, int(q) + 1)] - a[int(q)]) * (q - int(q)))(max(0, min(N - 1e-6, t / dt)))
    bx = [0.]
    for i in range(N): bx.append(bx[-1] + (gait(ub[i + 1], False)[1] - gait(ub[i], False)[1]) * grow(i * dt))
    return (lambda t: at_(ub, t)), (lambda t: at_(bx, t)), st, bx[-1]
def layer(c, name, dx, build, dy=0.):
    c = coll(name); r = build(c); e = bpy.data.objects.new(name, None); c.objects.link(e); bpy.context.view_layer.update()
    for o in [o for o in c.objects if o is not e and o.parent is None]: o.parent = e
    e.location = (dx, dy, 0); return e, r
def fade_x(m, x0, x1, flip=False):
    """the ground melts into the next one over x0..x1 (world), with a soft uneven edge, no line"""
    nt = m.node_tree; b = nt.nodes['Principled BSDF']; g = nt.nodes.new('ShaderNodeNewGeometry'); sp = nt.nodes.new('ShaderNodeSeparateXYZ'); no = nt.nodes.new('ShaderNodeTexNoise'); ad = nt.nodes.new('ShaderNodeMath'); mr = nt.nodes.new('ShaderNodeMapRange'); L = nt.links
    no.inputs['Scale'].default_value = 1.7; no.inputs['Detail'].default_value = 5; ad.operation = 'MULTIPLY_ADD'; ad.inputs[1].default_value = .9; L.new(g.outputs['Position'], sp.inputs[0]); L.new(g.outputs['Position'], no.inputs['Vector']); L.new(no.outputs[0], ad.inputs[0]); L.new(sp.outputs[0], ad.inputs[2])
    mr.interpolation_type = 'SMOOTHSTEP'; mr.inputs[1].default_value = x0 + .45; mr.inputs[2].default_value = x1 + .45; mr.inputs[3].default_value, mr.inputs[4].default_value = (1, 0) if flip else (0, 1); L.new(ad.outputs[0], mr.inputs[0]); L.new(mr.outputs[0], b.inputs['Alpha'])
def hall_(c):
    b = Batch(c, 41); dk = gloss('hallw', (.018, .019, .026), .7); b.box((-3.6, 3.1, 3.4), (11.2, .2, 6.8), dk); [b.box((-9 + i * .34, 2.98, 3.4), (.05, .05, 6.8), gloss('hallr', (.028, .03, .042), .6)) for i in range(33)]; b.box((1.98, 3.0, 3.4), (.22, .5, 6.8), gloss('halle', (.05, .055, .075), .5)); b.done()
    b = Batch(c, 999); lm = gloss('bulbh', (1, .9, .5), .3, 2.2); [b.blob((x, 2.9, z), (.085, .05, .085), lm, 14) for x in (-.62, -.38) for z in (2.0, 2.42, 2.84, 3.26, 3.68)]; b.done(); rn = random.Random(4)
    for i, x in enumerate((-2.6, -1.9, -1.25, .15, .8, 1.4)): fan(c, x, 2.35 + .2 * (i % 2), i + 1, rn, -PI / 2, False, .75)
    B = Batch(c, 42); ir = metal('iron', (.07, .075, .09), .35, .1); B.tube((-.98, .75, 0), (-.98, .75, 1.95), .06, ir, 14); pw = gloss('padw', (.62, .03, .05), .35); [B.blob((-.95, .70, z), (.09, .09, .15), pw, 18) for z in (.55, 1.0, 1.45)]; B.done()
    for k, z in enumerate((.55, 1.0, 1.45)): B = Batch(c, 43 + k); m_ = gloss('ropw%d' % k, ((.10, .16, .50), (.72, .72, .74), (.62, .03, .05))[k], .35); B.tube((-.98, .70, z), (-6, 1.0, z), .026, m_, 10); B.done()
    light('SPOT', (-1.0, -1.0, 5.2), (-.6, -.3, 0), 1300, (1, .96, .9), .2, c, 50)
def street2(c):
    city(c, 1.0, 11, y=5.2, seed=5, lit=.35, skyk=dict(lo=(.10, .13, .30), mid=(.05, .06, .18), hi=(.02, .025, .09), e=.6)); return [lamp(c, x, 1.55, 3.1, 620) for x in (3.1, 5.9)]
def house_(c):
    home(c, True); b = Batch(c, 58); br = gloss('housew', (.075, .06, .075), .8); b.box((0, 1.75, 5.2), (6.9, .5, 3.66), br); b.box((-3.33, 1.30, 3.4), (.20, 1.0, 6.8), br); b.done()
    table2(c, .32, -.35, w=1.04, d=.7, h=.62)
def box_anim(c, p):
    """box_ of stills.py with a lid that turns: returns the hinge"""
    o0 = set(c.objects); box_(c, p, True); lift = bpy.data.objects.new('lift', None); c.objects.link(lift); bpy.context.view_layer.update(); [setattr(o, 'parent', lift) for o in c.objects if o not in o0 and o is not lift and o.pass_index != 60]; x, y, z = p; old = set(c.objects); w = MATS['boxw']; b = Batch(c, 60); b.box((0, -.21, 0), (.70, .44, .03), w, r=.004); b.done(); e = bpy.data.objects.new('hinge', None); c.objects.link(e); [setattr(o, 'parent', e) for o in c.objects if o not in old and o is not e]; e.location = (x, y + .20, z + .275); return e, lift
def build(c):
    ub, bx, st, X1 = tracks(); xh = X1 + .66; global XH; XH = xh
    R, _ = layer(c, 'R', 0, hall_); Sx, LP = layer(c, 'S', 0, street2, .46); road = [o for o in Sx.children if o.pass_index == 4]
    for o in road: o.parent = None
    H, (hinge, lift) = layer(c, 'H', 0, lambda c: (house_(c), box_anim(c, (.30, -.35, .63)))[1])
    # the static lid of box_ is replaced by the turning one: it is the box Batch, so it is cut out by its place
    for o in list(H.children):
        if o.pass_index == 60 and o.type == 'MESH':
            me = o.data; bad = {v.index for v in me.vertices if (o.matrix_local @ v.co).z > .63 + .263}
            if bad:
                import bmesh; bm = bmesh.new(); bm.from_mesh(me); bm.verts.ensure_lookup_table(); isl = [v for v in bm.verts if v.index in bad]; bmesh.ops.delete(bm, geom=isl, context='VERTS'); bm.to_mesh(me); bm.free()
    fl = [o for o in H.children if o.type == 'MESH' and o.data.materials and o.data.materials[0] in (MATS['floor'], MATS['gap'])]
    for o in fl: o.parent = None; o.location.x += xh; o.location.z += .006; o.pass_index = 4   # same ink id as the road: no ink dots in the melt
    for k in ('floor', 'gap'): fade_x(MATS[k], xh - 2.05, xh - 1.15)
    g = G('floorw', (.5, .5, .54), .45, .3); fade_x(g.m, .35, 1.5, True); rbox((-2.0, -1.7, .006), (9, 6.4, .008), g.m, c, idx=4, r=0)
    fillL = light('AREA', (0, -5, 3), (0, 0, .9), 70, (.65, .75, 1), 2, c)
    b = Actor('boy', c, **BOY); m = mom(c); gl = [Glove(c, RED_GLOVE, 'gld', .92) for _ in range(2)]; hair = MATS['momyhair'].node_tree.nodes['Principled BSDF'].inputs['Base Color']
    mst = gait(1, False)[1] * .98; T_ = dict(open=(2.42, 2.78), mom_in=(2.95, 3.50), slam=(3.46, 3.60))
    def upd(t, cam):
        NOW['t'] = t; s = DS * ss((t - W0) / (W1 - W0)); R.location.x = -s; Sx.location.x = -s; H.location.x = xh + DS - s; fillL.location.x = bx(t)
        k = sm(t, 1.5, 2.3); world((lerp(.06, .10, k), lerp(.08, .12, k), lerp(.2, .24, k)), .5)
        # him
        sc = grow(t); b.sc, b.R = sc, .054 * sc; p, _, z = gait(ub(t), False); x = bx(t); hm = sm(t, 2.1, 2.5); old = sm(t, 1.3, 2.0); hs = sm(t, *T_['slam'])
        p['lean'] = lerp(lerp(5, 3, old), 18, hm) - 19 * hs; p['nk'] = lerp(lerp(20, 4, old), 20, hm) - 18 * hs; op_ = ss((t - T_['open'][0]) / .36); a = lerp(0, 1.95, op_) * (1 - ss((t - T_['slam'][0]) / .13) ** 2)
        nat = b.pose(p, (x, -.52), 0, rz=z * sc, breath=0); nh, fh = nat['nh'].copy(), nat['fh'].copy()
        hold = 1 - sm(t, 1.15, 1.5); gx = V((x + .30 * sc, -.70, 1.05 * sc)); nh = nh.lerp(gx + V((-.02, .02, 0)), hold); fh = fh.lerp(gx + V((-.02, .25 * sc, 0)), hold)
        lid = lambda sy: V((XH + .30, -.15, .905)) + V((0, -.42 * math.cos(a), .42 * math.sin(a))) + V((-.27 + (.26 if sy > 0 else 0), -.03, .03))
        g1 = sm(t, 2.18, 2.44); touch = sm(t, 2.80, 3.05); rest = [V((XH - .01, -.58, .90 + .10 * touch)), V((XH + .10, -.30, .92 + .10 * touch))]
        for q, (h, sy, r) in enumerate(((nh, -1, rest[0]), (fh, 1, rest[1]))):
            w_ = h.lerp(lid(sy), g1).lerp(r, touch) if t > 2.18 else h; w_ = w_.lerp(V((XH - .30, -.68 + .36 * q, 1.22)), sm(t, T_['slam'][0] - .06, T_['slam'][0] + .08)); (nh if q == 0 else fh)[:] = w_
        J = b.pose(p, (x, -.52), 0, rz=z * sc, nh=nh, fh=fh, breath=0); hd = J['head']
        hinge.rotation_euler = (-a, 0, 0); up_ = touch * (1 - sm(t, T_['slam'][0] - .08, T_['slam'][0] + .02)); lift.location.z = -.125 + .15 * up_   # he lifts them out, the slam drops them back
        # her
        back = sm(t, 1.35, 2.3); left = t > 2.62; hair.default_value = tuple(lerp(u, v, sm(t, 1.05, 1.9)) for u, v in zip(YOUNG, GREY)) + (1,)
        if not left:
            u = upd.um(t); p, dx, z = gait(u, False); mx = -.44 + dx * .98; p['lean'], p['nk'] = 8, lerp(20, 12, back); nat = m.pose(p, (mx, -.32), 0, rz=z * .98); nh, fh = nat['nh'].copy(), nat['fh'].copy()
            on = sm(t, -.1, .22) * (1 - sm(t, 1.12, 1.5)); eye = hd + V((.045 * sc / .62, -.115 * sc / .62, .015)); nh = nh.lerp(eye, on); tk = sm(t, .85, 1.15) * (1 - sm(t, 1.5, 1.9)); fh = fh.lerp(gx + V((-.05, .14, .06)), tk)
            m.pose(p, (mx, -.32), 0, rz=z * .98, nh=nh, fh=fh); mine = sm(t, 1.15, 1.22); far = m.J['fh']
            for q in (0, 1): c0 = gx + V((.07 * sc + .03 * q, .06 + .14 * q, -.02 + .03 * q)); c1 = far + V((.06 + .03 * q, -.10 + .14 * q, -.05)); h = c0.lerp(c1, mine); gl[q].put(h, h + V((-.10, .02, .20)))
        else:
            [gl[q].put((0, 40, 0), (0, 40, 1)) for q in (0, 1)]; ar = ss((t - T_['mom_in'][0]) / (T_['mom_in'][1] - T_['mom_in'][0])); n = 2; u = n * ar; p, dx, z = gait(u, False); xe = XH + .97; mx = xe + (n * mst - dx * .98); hit = sm(t, 3.38, T_['slam'][0] + .05)
            p['lean'] = lerp(10, 25, hit); p['nk'] = lerp(4, -14, hit); nat = m.pose(p, (mx, -.40), PI, rz=z * .98); nh, fh = nat['nh'].copy(), nat['fh'].copy(); top = lid(1) + V((.04, 0, .03)); hh = sm(t, 3.32, 3.46)
            nh = nh.lerp(top + V((-.04, -.10, 0)), hh); fh = fh.lerp(top + V((-.06, .16, 0)), hh); m.pose(p, (mx, -.40), PI, rz=z * .98, nh=nh, fh=fh)
        # camera: walks along, closes in on the box, jolts once on the slam
        q = sm(t, 0, .5); near = sm(t, 1.9, 2.7); out = sm(t, 3.05, 3.5); cx = lerp(x - .16, XH + .02, near); jolt = .05 * math.exp(-(t - 3.58) * 9) * math.cos((t - 3.58) * 42) if t > 3.58 else 0
        dist = lerp(lerp(4.7, 6.3, q), 4.9, near) + .75 * out - .10 * max(0, t - 3.6); zc = lerp(1.25, 1.55, near); zt = lerp(lerp(1.05, 1.36, q), 1.30, near) + jolt
        look(cam, (cx, -dist, zc + jolt), (cx + .02, 0, zt), 39, -2.5 * sm(t, 3.45, 3.6)); return dict(halos=[(L[1] + V((-s, .46, 0)), .24, (1, .66, .34), .5 * (1 - sm(t, 1.75, 2.2))) for L in LP] if t < 2.2 else [], focus=dist + 1.9)
    N = 540; dt = DUR / N; us = [0.]
    for i in range(N): t = i * dt; x_ = lambda t: bx(t) - 2.0 * sm(t, 1.35, 2.3); us.append(us[-1] + max(0, x_(t + dt) - x_(t)) / mst)
    upd.um = lambda t: us[min(N, int(t / dt + .5))]
    return upd
def main():
    out = sys.argv[1]; os.makedirs(out, exist_ok=True); S.render.threads_mode = 'FIXED'
    if sys.argv[2] == 'at': fr = [int(q) for q in sys.argv[3:]]; spp = 4; S.render.threads = 4
    else: k, n = int(sys.argv[2]), int(sys.argv[3]); step = int(sys.argv[4]) if len(sys.argv) > 4 else 1; spp = int(sys.argv[5]) if len(sys.argv) > 5 else 4; fr = list(range(0, int(FPS_ * DUR), step))[k::n]; S.render.threads = 1
    cam = setup(540, 960, 1, spp); S.cycles.transparent_max_bounces = 16; S.cycles.sample_clamp_indirect = 3; S.cycles.seed = 3; up = build(coll('b')); S.render.use_persistent_data = True
    for f in fr:
        d = '%s/f%03d.png' % (out, f)
        if os.path.exists(d): continue
        t = f / FPS_; a = up(t, cam); shoot(d, ink=5, inkz=9); air(d, **{**dict(blur=1.4, top=.75, sat=1.05, gain=1.12), **a}); w = '%s/words/f%03d.png' % (out, f); os.makedirs(out + '/words', exist_ok=True); shutil.copy(d, w); finish(d, []); finish(w, cap('10 YEARS LATER', .09, 1.5) if 1.95 <= t < 3.35 else cap('NEVER OPEN IT AGAIN!', .09, 1.35) if t >= 3.5 else []); print('done', f, flush=True)
if __name__ == '__main__': main()
