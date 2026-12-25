"""ALL GOOD, beats 50 to 70 (37.40 to 47.58 s): he comes home too late. One camera move without a cut.
It stands behind him in the rain when he bursts through the door and stops dead (50), goes past him and looks where he looks: her photo with a candle, her empty chair, her full plate (54), over to dad (57),
down dad's arm to his hand next to her plate (60.8). His son's raw hand comes down on it (61.6), on 62 dad's hand turns and closes. Slowly back until both sit at the table with her chair between them (66.5). Then GO HOME FOR DINNER. over the calm picture, and nothing else but the candle and a tear.
r = beats, 0 = the drop. SHOTS + SETS + FX at the bottom are what the lead joins into scene.py.
film it alone: python3 scene_home.py --beats=50,54,62 --rs 1 --spp 6 --out /tmp/h"""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import scene as LEAD
from props import *
from lightkit import *
from wetkit import Storm, wetstone, tick
from fogfx import Mist, source, capsules
from handkit import Grip
from timing import beat, time as at_, BEAT
from weight import spring, settle, legs2
from wear import Wear, disc, plain
B0, B1, COOL = 50, 70, LEAD.COOL
YD = -1.62                             # the wall with the front door
HX, HY = .30, -1.24                    # where he stops, holding himself on the door frame
PALM, FWD = V((-.075, .150, .802)), V((.67, -.74, 0))      # dad's left hand on the table: its fingers touch the rim of her plate
TOP = V((-.030, .118, .872))           # where his son's hand lies on it
GO = .34                               # the camera goes past him (53 to 54.2): so far he drifts to the side, otherwise he is still in the picture when he is taken away
SLIP, SEE, IN, TURN, SHUT, TEXT = 51.05, 52.3, 61.6, 62.0, 1.05, 66.8      # the phone slips out of his hand; the camera leaves him; the hand lands; dad's hand turns; how many beats until it is closed; the words, once the camera stands still
def linked(L, objs):
    """a light that only reaches these things: the street lamp must not shine into the room through a wall that is only there for the lens"""
    k = bpy.data.collections.new('only'); [k.objects.link(o) for o in objs]; L.light_linking.receiver_collection = k
class Front:
    """the front of the house with the open door, seen from the rain. Only the lens sees it, so the light in the room stays the same when it is gone. put(r) swings the door and hides everything once the camera is inside"""
    def __init__(s, c):
        old = set(c.objects); m = brick('brkh', (.23, .115, .095)); fr = wood('dfr', (.30, .19, .11), 2, rough=.45, worn=.9); st = wetstone('paveh', (.05, .055, .07), .40)
        b = Batch(c, 1); [b.box((q * 2.5, YD, 2.0), (4.0, .20, 4.0), m, r=.002) for q in (-1, 1)]; b.box((0, YD, 3.12), (1.0, .20, 1.76), m, r=.002); b.done()
        b = Batch(c); [b.box((q * .465, YD - .02, 1.09), (.085, .30, 2.18), fr, r=.012) for q in (-1, 1)]; b.box((0, YD - .02, 2.20), (1.06, .30, .10), fr, r=.012); b.done()
        rbox((0, YD - 2.62, -.012), (8, 5.0, .03), st, c, idx=3, r=0)
        dm = wood('leaf', (.17, .065, .04), 2, rough=.35, worn=.8); hd = metal('knob', (.72, .50, .18), .25, .1)
        def leaf(): rbox((.42, 0, 1.07), (.84, .045, 2.10), dm, c, r=.008); [rbox((x, q * .026, z), (.29, .016, h), dm, c, r=.012) for q in (-1, 1) for x in (.23, .61) for z, h in ((1.62, .72), (.62, .86))]; [rbox((.775, q * .055, 1.05), (.032, .07, .032), hd, c, r=.012) for q in (-1, 1)]; [rbox((.735, q * .088, 1.05), (.12, .022, .026), hd, c, r=.01) for q in (-1, 1)]
        s.leaf = grp(c, leaf); s.P = V((.70, YD - .20, 1.86)); b = Batch(c, 999); b.box(s.P, (.10, .10, .17), gloss('lant', (1, .66, .34), .3, 7.), r=.02); b.done(); b = Batch(c); ir = metal('lant2', (.05, .05, .06), .4, .4); b.box(s.P + V((0, 0, .11)), (.16, .16, .03), ir); b.box(s.P + V((0, 0, -.10)), (.13, .13, .02), ir); b.box(s.P + V((0, .10, .05)), (.03, .14, .03), ir); b.done()
        s.o = [o for o in c.objects if o not in old]
        for o in s.o: o.visible_shadow = o.visible_diffuse = o.visible_glossy = o.visible_transmission = False
        s.o[-1].visible_shadow = False
    def put(s, r, inside): t = (r - B0) * BEAT; s.leaf((-.42, YD + .06, 0), (0, 0, settle(t, 38., 700., 101., 1.5, .42) * D)); [setattr(o, 'hide_render', inside) for o in s.o]
class Tears:
    """one tear after the other: a wet line grows down the round face, its drop falls from the chin. runs = (first beat, beats to run down, side, how long the line gets)"""
    def __init__(s, c, runs, sc=1.): s.R, s.runs = .155 * sc, runs; m = gloss('wetline', (.46, .72, 1.), .05, .16); s.l = [Limb(9, m, c, 999) for _ in runs]; s.d = [new(ball(), m, c, 999) for _ in runs]
    def off(s): [setattr(o, 'hide_render', True) for L in s.l for o in L.t + s.d]
    def put(s, r, hd, yaw, dip, floor=.80):
        f, sd = V((math.cos(yaw), math.sin(yaw), 0)), V((-math.sin(yaw), math.cos(yaw), 0)); hd = V(hd)
        for (r0, n, side, ln), L, o in zip(s.runs, s.l, s.d):
            def on(u): e = .10 - 1.42 * u - dip; a = side + .05 * math.sin(u * 7 + side * 9); return hd + (f * math.cos(a) * math.cos(e) + sd * math.sin(a) * math.cos(e) + V((0, 0, math.sin(e)))) * s.R * .995
            g = (r - r0) / n; [setattr(q, 'hide_render', g <= 0) for q in L.t + [o]]
            if g <= 0: continue
            k = ln * min(1., g) ** 1.6; L.put([on(k * i / 8) for i in range(9)], .0045 * s.R / .155); p = on(k); fl = max(0., (g - 1.12) * n * BEAT); z = p.z - 4.905 * fl * fl; o.hide_render = z < floor; o.matrix_world = Matrix.Translation((p.x, p.y, z)) @ Matrix.Diagonal((.0098 - .0028 * min(1, fl * 8), .0098 - .0028 * min(1, fl * 8), .0145, 1))
def crust():
    """roast skin: orange brown, darker where the oven got it, fat that shines softly"""
    if 'crust' in MATS: return MATS['crust']
    g = G('crust', (.62, .25, .05), .3, .5, .02); v = g.pos(); k = g.mix(g.ramp(g.noise(v, 24., 5), .48, .74), (.70, .30, .06), (.30, .088, .016)); k = g.mix(g.mul(g.noise(v, 95., 3), .35), k, (.86, .46, .12)); g.set('Base Color', k); g.set('Roughness', .34); g.set('Coat Weight', .4); g.set('Coat Roughness', .2); g.set('Subsurface Weight', .1); g.set('Subsurface Radius', (.02, .01, .004)); g.set('Subsurface Scale', .3); g.bump(g.noise(v, 60., 4), .16, .002); return g.m
def meal(c, p, w=.34, seed=1):
    """mom's dinner for a camera that comes close: same plate, same food, same places as dinner() in props.py, but every grain of rice is a grain, the leg is one smooth roasted shape, nothing has corners"""
    from mathutils import noise
    p = V(p); s, R = w / .34, w / 2; rn = random.Random(seed); q = lambda x, y, z: p + V((x, y, z)) * s; b = Batch(c); wh, bl = gloss('china', (.86, .84, .8), .1, var=.08), gloss('chinab', (.05, .13, .42), .1, var=.2); up = lambda r: (.036 + .021 * (r - .76) / .225) * s * .82 + .0012
    b.turn(p, [(z * s * .82, r * R) for z, r in ((0, .58), (.012, .6), (.03, .8), (.052, .99), (.057, 1.0), (.057, .985), (.036, .76), (.02, .64), (.014, .56), (.0135, 1e-5))], wh, 128); [b.turn(p, [(up(a), a * R), (up(e), e * R)], bl, 128) for a, e in ((.93, .965), (.86, .875))]; [b.turn(p + V((.815 * R * math.cos(k * PI / 8), .815 * R * math.sin(k * PI / 8), up(.815) - .0004)), [(0, .0080 * s), (.0008, .0076 * s), (.0012, .0062 * s), (.0014, 1e-5)], bl, 28, (0, -.42, k * PI / 8)) for k in range(16)]; b.done()
    b = Batch(c); ri, bed = gloss('grain', (.93, .885, .77), .36, .04, .25, var=.07, coat=.25), gloss('ricebed', (.74, .67, .53), .8, .02, .2, var=.12, coat=0.); C, E = V((-.055, .02, .026)), V((.071, .059, .047)); b.blob(q(*C), tuple(E * s), bed, 40)
    T = [(math.sin(PI * j / 6) * math.cos(PI * i / 4), math.sin(PI * j / 6) * math.sin(PI * i / 4), -math.cos(PI * j / 6)) for j in range(7) for i in range(8)]; F_g = [(j * 8 + i, j * 8 + (i + 1) % 8, (j + 1) * 8 + (i + 1) % 8, (j + 1) * 8 + i) for j in range(6) for i in range(8)]
    def grain(at, n): t = n.cross(V((rn.gauss(0, 1), rn.gauss(0, 1), rn.gauss(0, 1)))).normalized(); a = (t + n * rn.gauss(.05, .22)).normalized(); x = a.cross(n).normalized(); y = a.cross(x); l, r = rn.uniform(.0066, .0084), rn.uniform(.0024, .0029); b._a([q(*(at + x * u * r + y * v * r + a * z * l)) for u, v, z in T], F_g, ri, True)
    for _ in range(1250): z = rn.uniform(-.12, 1.); a = rn.uniform(0, 2 * PI); m = math.sqrt(1 - z * z); d = V((m * math.cos(a), m * math.sin(a), z)); n = V((d.x / E.x, d.y / E.y, d.z / E.z)).normalized(); grain(C + V((d.x * E.x, d.y * E.y, d.z * E.z)) + n * rn.uniform(-.0005, .0030), n)
    for _ in range(16): a = rn.uniform(1.6, 4.9); grain(V((C.x + E.x * 1.12 * math.cos(a), C.y + E.y * 1.12 * math.sin(a), .0165)), V((0, 0, 1)))
    b.done(); b = Batch(c); st, ca, pe = gloss('stewS', (.50, .16, .032), .12, .02, var=.18), gloss('carrotS', (.90, .34, .05), .24, .03), gloss('peaS', (.20, .46, .07), .28, .02); b.blob(q(.055, .025, .022), (.07 * s, .06 * s, .0215 * s), st, 64)
    [b.blob(q(.055 + rn.uniform(-.045, .045), .025 + rn.uniform(-.035, .035), .0405), (.016 * s, .013 * s, .0095 * s), rn.choice((ca, st, st)), 26) for _ in range(11)]; [b.blob(q(rn.uniform(-.05, .05), -.07 + rn.uniform(-.018, .018), .028 + rn.uniform(0, .01)), .0095 * s, pe, 22) for _ in range(26)]; b.done()
    b = Batch(c); a = q(.028, -.012, .075); D_ = V((.075, -.045, .03)) * s; L, d = D_.length, D_.normalized(); u = d.cross(V((0, 0, 1))).normalized(); v = u.cross(d); K_ = ((-.0420, 0.), (-.0405, .0105), (-.036, .0195), (-.028, .0275), (-.016, .0335), (-.002, .0360), (.012, .0350), (.028, .0305), (.044, .0245), (.060, .0190), (.076, .0152), (.088, .0132), (.0925, .0112), (.0915, .0085)); N = 56
    pr = [K_[0]] + [(Sp(k / 3, *[(i, z) for i, (z, _) in enumerate(K_)]), Sp(k / 3, *[(i, r) for i, (_, r) in enumerate(K_)])) for k in range(1, 3 * (len(K_) - 1) + 1)]; vs = [a + (d * z + (u * math.cos(2 * PI * i / N) + v * .93 * math.sin(2 * PI * i / N)) * r) * s for z, r in pr for i in range(N)]
    vs = [x + (x - a - d * (x - a).dot(d)).normalized() * .0016 * s * noise.noise(x * 42) if (x - a - d * (x - a).dot(d)).length > 1e-5 else x for x in vs]; b._a(vs, [(j * N + i, j * N + (i + 1) % N, (j + 1) * N + (i + 1) % N, (j + 1) * N + i) for j in range(len(pr) - 1) for i in range(N)], crust(), True)
    bn = gloss('bonem', (.93, .86, .72), .3); b.tube(a + d * L * .9, a + d * L * 1.4, .0078 * s, bn, 28); [b.blob(a + d * L * 1.42 + V((0, 0, k * .008 * s)), .0115 * s, bn, 28) for k in (-1, 1)]; b.done()
def soft_fringe(c):
    """the fringe of her shawl as soft threads: the straight sticks of shawl_on_chair() show next to the hands"""
    old = [o for o in c.objects if o.name.startswith('batch')][-1]; sh = [o for o in c.objects if o.name.startswith('shc')][-1]; i, m = old.pass_index, old.data.materials[0]; bpy.data.objects.remove(old); W_ = [V(q.co) for q in sh.data.vertices][-45:]; rn = random.Random(4)
    for k in range(1, 44, 2): a, e, f = rn.uniform(-.008, .008), rn.uniform(-.011, .011), rn.uniform(.056, .068); pts = [W_[k] + V((a * math.sin(PI * u) + e * u * u, -.004 * u, -f * u)) for u in [j / 9 for j in range(10)]]; b = Batch(c, i); [b.tube(x, y + (y - x) * .06, .0040, m, 10) for x, y in zip(pts, pts[1:])]; [b.blob(x, .0040, m, 10) for x in pts[1:-1]]; b.blob(pts[-1], (.0058, .0058, .0075), m, 12); b.done()
def pic_missed():
    """what his phone shows in the doorway: a lit lock screen with dad's 17 missed calls. A plain white screen reads as a sheet of paper"""
    from PIL import Image, ImageDraw
    w, h = 270, 564; im = Image.new('RGB', (w, h)); d = ImageDraw.Draw(im); [d.line((0, y, w, y), fill=tuple(int(mix(a, b, y / h)) for a, b in ((22, 62), (64, 28), (150, 96)))) for y in range(h)]
    d.rounded_rectangle((14, 150, w - 14, 262), 26, fill=(246, 248, 252)); d.ellipse((28, 172, 96, 240), fill=(226, 32, 36)); d.arc((44, 192, 80, 236), 200, 340, fill=(255, 255, 255), width=9); d.text((110, 166), 'Dad', font=F_('Inter-SemiBold.otf', 34), fill=(16, 18, 24)); d.text((110, 210), '17 missed calls', font=F_('Inter-SemiBold.otf', 19), fill=(200, 24, 30))
    [d.rounded_rectangle((14, 278 + 70 * k, w - 14, 336 + 70 * k), 22, fill=(120 - 30 * k, 146 - 30 * k, 204 - 34 * k)) for k in range(2)]; d.rounded_rectangle((92, h - 20, w - 92, h - 13), 3, fill=(235, 238, 245)); return im
def muddy(W, g):
    """the hand with fingers gets the dirt of the arm it belongs to (wear.py). Returns a function to call after every pose of it"""
    LM = g.f + [g.th, g.neck]; g.palm.data.materials[0] = MATS['heroBh']
    for L in LM: L.o.data.materials[0] = MATS['heroBw']; L.o.data.attributes.new('rest', 'FLOAT_VECTOR', 'POINT'); W.Rn[id(L)] = (len(L.o.data.vertices) // 24, 6)
    def put(side, dirt=.60):
        for o in [L.o for L in LM] + [g.palm]: o['dirt'], o['wet'], o['cut'] = dirt, 1., 0.; o.update_tag()
        for i, L in enumerate(LM): w = W.rest(L, None, 9. + i, side); w[..., 2] += .16 if L is not g.neck else .22; L.o.data.attributes['rest'].data.foreach_set('vector', w.ravel())
    return put
def ribbon(c, p, w=.036, L=.17):
    """black ribbon across the corner of her photo"""
    m = gloss('mourn', (.012, .011, .014), .45); o = rbox((0, 0, 0), (L, .006, w), m, c, r=.002); o.matrix_world = Matrix.Translation(p) @ Euler((0, 45 * D, 0)).to_matrix().to_4x4(); return o
def s_home(c, cam):
    SITF, SEAT = LEAD.SITF, LEAD.SEAT; LEAD.home(c, 'gone'); d = LEAD.people(c, 0); h = Actor('hero', c, **{**HERO, 'emit': 0.}); bothsides(h); LEAD.quiet_skin(('hero',), .45, .35); W = Wear(h, c)
    [meal(c, (x, y, .76), .34, k + 1) for k, (x, y) in enumerate(zip(SEAT, (-.12, -.135, -.12)))]; shawl_on_chair(c, 0, .52); soft_fringe(c); CN = LEAD.photo(c); ribbon(c, (.03 + .235 / 2 - .040, 1.606, 1.578 + .28 + .028 - .040))
    cl = light('POINT', tuple(CN + V((0, -.03, .01))), None, 9, (1, .60, .25), .02, c); po = pool(c, (.10, .9, 2.35), (0, .30, .9), 46, (1, .66, .34), 74, .05); rim(c, (-1.0, 1.55, 2.2), (.1, .3, 1.0), 330, COOL, 60); ke = light('AREA', (-1.7, -1.8, 2.3), (.1, .1, 1.0), 30, (.46, .60, 1), .9, c); wm = light('AREA', (.2, -1.0, 1.75), (0, .1, .8), 13, (1, .72, .42), .5, c)
    FR = Front(c); body = [o for o in W.obj + [q[0] for q in W.all]] + [h.trunk.o if hasattr(h.trunk, 'o') else h.pel, h.pel] + [q[k] for q in (h.strp,) for k in q] + [q[k].o for q in (h.sole,) for k in q]; LN = light('POINT', tuple(FR.P + V((-.05, -.14, -.04))), None, 26, (1, .66, .34), .05, c); BK = light('AREA', (-1.5, -5.6, 3.4), (.2, -1.2, 1.0), 150, (.50, .64, 1), 1.2, c)
    [linked(L, set(FR.o + body)) for L in (LN, BK)]
    import scene_pay as PAY
    PH0, scr, fl_ = PAY.handy(c); fl_.default_value = scr.default_value = .02; mp = picture('missed', pic_missed(), .25, 1.); lit_ = mp.node_tree.nodes['Principled BSDF'].inputs['Emission Strength']; PP = grp(c, lambda: card(c, (0, -.0114, 0), .115, .2406, mp, idx=999))
    def PH(p, rot=(0, 0, 0)): PH0(p, rot); PP(p, rot)
    pl = light('POINT', (0, 0, -5), None, 0, (.55, .75, 1), .05, c)
    gd, gh = Grip('gd', c, MATS['dadB'], r=.031), Grip('gh', c, MATS['heroB'], r=.031); T1, T2 = Tears(c, ((61.0, 2.6, -.40, 1.), (62.6, 2.4, .34, .92), (65.2, 2.2, .02, .8))), Tears(c, ((56.4, 1.7, .36, .96), (57.7, 1.5, -.34, .98), (59.0, 1.5, .10, .85), (63.4, 2.4, .44, .9)), 1.06); MI = Mist(.055, far=8.)
    GR = [gd.palm, gh.palm] + gd.neck.t + gh.neck.t + [o for g in (gd, gh) for L in g.f + [g.th] for o in L.t]; ring = new(lathe('band', [(0, .945), (.03, .985), (.14, 1.), (.5, 1.014), (.86, 1.), (.97, .985), (1, .945)], 80), metal('gold', (1., .62, .16), .18, .0), c, 999); mud = muddy(W, gh); rawm = gloss('rawk', (.44, .035, .03), .42); raw = [new(ball(), rawm, c, 999) for _ in range(4)]
    pq = [new(disc(lambda x, y: (x * .040, y * .0125, 0), 2, 0, 5, soft=False), plain('wplast', (.78, .46, .27)), c, fid()), new(disc(lambda x, y: (x * .013, y * .0095, .0010), 2, 0, 6, soft=False), plain('wplast2', (.90, .72, .54)), c, 999)]
    y1, y2 = -PI / 2 + .42, -PI / 2 - .50
    def comes(r):
        """50 to 54: two stumbling steps through the door, stops dead, holds himself on the frame, only his back still breathes. His phone slips out of his hand"""
        t = (r - B0) * BEAT; w = ss((r - 51.0) / .5); br = math.sin(t * 2 * PI * 1.35) * w; yaw = PI / 2 - .10; o_ = GO * ss((r - 53.) / 1.2); x = K(r, (50, .20), (51.1, HX)) + o_; y = K(r, (50, -2.16), (50.45, -1.62, 'l'), (51.1, HY, 'o')); z = K(r, (50, .79), (50.32, .83), (50.62, .775), (51.0, .77), (51.7, .815)) + .006 * br
        q = P(lean=K(r, (50, 27.), (50.5, 24.), (50.95, 15.), (51.25, 3., 'o'), (52.2, 9.)) + 2.4 * br, nk=K(r, (50, -16.), (51.1, -10.), (51.4, -2.), (52.6, 5.)) - 2. * br)
        ft = PAY_foot; n_ = ft(r, [(.30, -2.30, 0), (50.12, 50.62, (.38, -1.42, 0), .13), (51.05, 51.35, (.42, -1.20, 0), .05)]); f_ = ft(r, [(.16, -2.02, 0), (50.55, 51.0, (.12, -1.14, 0), .11)])
        n_, f_ = ((v[0] + o_, *v[1:]) for v in (n_, f_)); q.update(legs2((x, y, z), yaw, n_, f_)); J = h.pose(q, (x, y), yaw, rz=z); post = V((.392 + o_, YD - .03, 1.31)); hip = V(J['hip']); sh = V(J['fs'])
        fh = V(Sp(r, (50, (x - .20, y + .34, 1.18)), (50.35, tuple(sh + V((-.08, .35, -.17)))), (50.75, tuple(sh + V((-.08, .35, -.33)))), (51.05, tuple(sh + V((-.09, .20, -.465)))), (51.4, tuple(sh + V((-.10, .06, -.505)))), (54, tuple(sh + V((-.10, .05, -.51)))))); nh = V(K(r, (50, (x + .06, y + .42, 1.28)), (50.60, (.42, YD + .10, 1.33)), (51.0, tuple(post)), (54, tuple(post + V((0, 0, -.02))))))
        J = h.pose(q, (x, y), yaw, rz=z, nh=tuple(nh), fh=tuple(fh)); W.put(4, yaw, 0, t, wind=(0, -max(0., 1.2 - t * 2.2), 0), wet=1.); hp = V(J['fh'])
        s_ = (r - SLIP) * BEAT; tl = K(r, (50, -.34), (50.7, -.55), (SLIP, -.90)); PH(hp + V((-.012, .035, .085)), (tl, .10, -.16))
        if s_ > 0 and slip:   # he stops, the phone does not: it slips out, flies on into the room, lands flat. The screen looks up at him and goes out
            p0, v0 = slip; T_ = (v0.z + math.sqrt(v0.z ** 2 + 2 * 9.81 * (p0.z - .012))) / 9.81; u = min(1., s_ / T_); w = max(0., s_ - T_); q_ = abs(math.sin(w * 22)) * math.exp(-w * 13); p1 = p0 + V((-.03, .82, 0)) * (min(s_, T_) + .10 * (1 - math.exp(-w * 9))); p1.z = max(.012, p0.z + v0.z * s_ - 4.905 * s_ * s_) + .055 * q_; PH(p1, (mix(-.90, -PI / 2, u) - .30 * q_, .10 * (1 - u) + .12 * q_, mix(-.16, .42, u)))
        lit = 0. if s_ > 0 and slip and s_ > T_ + .60 else 1.; lit_.default_value = 1.5 * lit; pl.location = hp + V((0, -.16, .05)) if s_ < 0 or not slip else p1 + V((0, 0, .20)); pl.data.energy = 1.1 * lit; return J
    slip = []; a_, b_ = (V(comes(q)['fh']) + V((-.012, .035, .085)) for q in (SLIP - .05, SLIP)); slip += [b_, (b_ - a_) / (.05 * BEAT)]
    def sits(r):
        """from 60.6 on he sits in his chair, wet and beaten up. His right hand comes over the table, waits above dad's hand for a breath, comes down on it"""
        b_ = math.sin((r - 60) * 2.1) * .7 + .9 * abs(math.sin((r - 60) * 5.2)) * ss((r - 63) / 1.5) * (1 - .65 * ss((r - 65.4) / 1.2)); lift = .085 * math.sin(PI * ss((r - TURN) / SHUT / .62)); top = TOP + V((0, 0, lift - .004 * K(r, (62.95, 0.), (63.2, 1.), (63.7, .4)))); F = V((-.965, .17, -.10)).normalized()
        p = V(Sp(r, *[(q_, tuple(TOP + V(v_))) for q_, v_ in ((60.6, (.47, -.018, .148)), (60.85, (.24, -.012, .110)), (61.05, (.135, -.006, .088)), (61.25, (.070, -.002, .070)), (61.42, (.028, 0, .046)), (IN, (0, 0, 0)))])) if r < 62 else top; p.z += .006 * math.sin(r * 23) * (1 - ss((r - 61.3) / .3)); wr = p - F * .108 + V((0, .012, .014))
        q = add(SITF, lean=19 + .8 * b_, nk=K(r, (62, 10.), (64.5, 15.), (70, 17.)) + b_); J = h.pose(q, (.47, .44), y2, rz=.60, nh=(.655, .03, .848), fh=tuple(wr)); W.put(4, y2, 0, at_(r), wet=1.); T1.put(r, J['head'], y2, .32 + .1 * ss((r - 62) / 2)); wr = V(J['fh'])
        curl = K(r, (61.45, .15), (61.7, .0), (62.6, .1), (63.2, 1.3)); L = gh.lay(p, F, (0, 0, 1), wr, spread=.10, curl=curl, thumb=1, tuck=.8); mud(V((.878, -.479, 0))); N = V((0, 0, 1)); side = N.cross(F)
        for i, (o, f_) in enumerate(zip(raw, L)): a = f_[0].lerp(f_[1], .35) + N * .0265; o.matrix_world = Matrix.Translation(a) @ Matrix((F, side, N)).transposed().to_4x4() @ Matrix.Diagonal((.0145 + .003 * (i % 2), .0125, .0065, 1))
        M_ = Matrix.Translation(p - F * .012 + N * .0372 + side * .012) @ Matrix((F * math.cos(.5) + side * math.sin(.5), side * math.cos(.5) - F * math.sin(.5), N)).transposed().to_4x4(); [setattr(o, 'matrix_world', M_ @ Matrix.Translation((0, 0, .0012 * k))) for k, o in enumerate(pq)]; [setattr(o, 'hide_render', True) for o in (h.hand['f'], *[q[0] for q in ()], *W.raw['R'], *W.hp)]; return J
    def dad(r):
        """alone at three full plates, one hand over his eyes. He hears his son, takes the hand away and looks up (57.6), his head sinks again. When the other hand has closed round his he covers his eyes again"""
        t = at_(r); env = .55 + .45 * math.sin(r * 1.35 + .6); sb = abs(math.sin(t * 8.6)) * env * K(r, (50, .7), (57, .8), (57.8, 1.5), (60.2, 1.1), (62, .9), (64, 1.2), (66.4, .5), (70, .35)); up = K(r, (57.3, 0.), (57.9, 1.), (58.8, 1.), (59.7, .15), (62, 0.)); face = K(r, (56.9, 1.), (57.55, 0.), (63.9, 0.), (64.9, 1.)); y_ = y1 + .16 * up
        still = 1 - ss((r - IN) / .15); tr = still * .0028; pd = PALM + V((tr * math.sin(t * 41), 0, tr * .6 * math.sin(t * 53))); pd.z -= .003 * K(r, (IN - .05, 0.), (IN + .05, 1.), (IN + .4, .3)); F = FWD.normalized(); wr = pd - F * .108 + V((0, 0, .012)); q = add(SITF, lean=15 + 1.5 * sb - 3 * up, nk=12 + 1.8 * sb - 15 * up); at = (-.50, .46)
        J = d.pose(q, at, y_, rz=.60 + .004 * sb, nh=(-.70, .06, .86), fh=tuple(wr)); f = V((math.cos(y_), math.sin(y_), 0)); eye = V(J['head']) + V((-.020, -.180, -.022)); rest_ = V((-.690, .075, .850)); nh = mix(tuple(rest_), tuple(eye), face); J = d.pose(q, at, y_, rz=.60 + .004 * sb, nh=nh, fh=tuple(wr)); T2.put(r, J['head'], y_, (27 + 1.5 * sb - 18 * up) * D)
        q_ = (r - TURN) / SHUT; O = TOP + V((0, 0, .085 * math.sin(PI * ss(q_ / .62)))) - V((0, 0, .004 * K(r, (62.95, 0.), (63.2, 1.), (63.7, .4)))); L = gd.hold(pd, F, V(J['fh']), O, q_, thumb=-1, fwd2=(.22, -.975, 0)); a, b = L[2][1], L[2][2]; e = (b - a).normalized() * .0062; m_ = a.lerp(b, .15); along(ring, m_ - e, m_ + e, .0332); d.hand['f'].hide_render = True; return J
    def upd(t, a):
        r = beat(t); tick(a + 3); ins = r > 53.9
        cm = (Sp(r, (50, (-.10, -4.60, 1.34)), (51.5, (-.10, -4.44, 1.36)), (SEE, (-.13, -4.05, 1.40)), (53.2, (-.17, -2.75, 1.45)), (54.1, (-.05, -2.04, 1.47)), (55.2, (.02, -1.88, 1.46)), (56.0, (.05, -1.72, 1.45)), (57.3, (.07, -1.36, 1.41)), (59.0, (.06, -1.25, 1.39)), (60.1, (.10, -1.08, 1.42)), (61.1, (.12, -.97, 1.45)), (62.2, (.11, -.96, 1.44)), (63.6, (.10, -1.00, 1.43)), (64.7, (.06, -1.75, 1.47)), (65.75, (.02, -3.55, 1.61)), (66.7, (0, -4.74, 1.71)), (70, (0, -4.92, 1.73))),
              Sp(r, (50, (.04, .2, 1.13)), (51.7, (.03, .2, 1.13)), (SEE, (.03, .4, 1.19)), (53.2, (.05, .8, 1.27)), (54.1, (.08, 1.1, 1.17)), (55.2, (.06, 1.1, 1.02)), (56.0, (-.03, .95, 1.03)), (57.3, (-.42, .22, 1.24)), (59.0, (-.42, .20, 1.23)), (60.1, (-.22, .145, 1.03)), (61.1, (-.045, .10, .870)), (62.2, (-.02, .095, .868)), (63.6, (-.01, .09, .880)), (64.7, (-.003, .07, .955)), (65.75, (0, .02, 1.09)), (66.7, (0, 0, 1.15)), (70, (0, 0, 1.16))),
              Sp(r, (50, 44.), (51.5, 43.5), (SEE, 42.), (53.2, 40.), (54.1, 40.), (55.2, 40.), (56.0, 38.5), (57.3, 30.), (59.0, 28.5), (60.1, 27.), (61.1, 26.), (62.2, 25.), (63.6, 25.5), (64.7, 27.), (65.75, 28.6), (66.7, 29.), (70, 29.)))
        look(cam, *cm); bpy.context.view_layer.update(); FR.put(r, ins); on = r >= 60.6
        if on: J = sits(r)
        elif r < 54.4: J = comes(r)
        else: J = h.pose(P(), (2.6, -1.0), PI / 2, rz=.86); W.put(4, PI / 2, 0, t, wet=1.)
        if not on: T1.off()
        DJ = dad(r); [setattr(o, 'hide_render', not on) for o in [gh.palm] + gh.neck.t + [o for L in gh.f + [gh.th] for o in L.t] + raw + pq]; h.hand['f'].hide_render = on; [setattr(o, 'hide_render', on) for o in W.raw['R'] + W.hp]
        close = K(r, (59.6, 0.), (60.2, 1.), (64.6, 1.), (65.4, 0.)) > .5; gd.fine(close); gh.fine(close)
        if r >= 53.9: PH((0, 0, -20)); pl.data.energy = 0.
        out_ = 1 - ss((r - 53.0) / .8); BK.data.energy, LN.data.energy = 150 * out_, 26 * out_; near_ = K(r, (59.6, 0.), (61.0, 1.), (63.7, 1.), (65.7, 0.)); wm.data.energy = mix(13, 5., near_); po.data.energy = mix(46, 30, near_); cl.data.energy = 9 * (1 + .07 * math.sin(t * 11) + .05 * math.sin(t * 17.3 + 1)); foc = Sp(r, (50, 3.6), (51.6, 3.7), (52.6, 5.6), (53.4, 4.6), (54.1, 3.5), (55.6, 3.0), (57.3, 1.70), (59.0, 1.58), (60.1, 1.34), (61, 1.24), (63.6, 1.24), (64.7, 1.95), (65.75, 3.75), (66.7, 4.95), (70, 5.15))
        LA = [source(CN, (1, .62, .28), .10, reach=2.2, core=.02), source((-.98, 1.6, 1.9), COOL, .34, to=(.1, -.6, .8), ang=80, reach=4.5)]; wall = [source(FR.P + V((0, -.05, 0)), (1, .68, .36), .10 * out_, reach=2.)] if out_ > .02 else []
        pre, post = [MI.grab], [lambda p: MI.paint(p, t, LA + wall, capsules(J) + capsules(DJ, 1.06))]
        if r < 52.9:   # gone when the door frame has left the picture, or it rains in the room
            rn_ = 1 - ss((r - 52.25) / .62); sm = Storm([(FR.P, (1, .70, .40), .8 * rn_), (V((0, -.6, 1.4)), (1, .72, .44), .35 * rn_), (V((-1.5, -4.6, 3.0)), (.50, .64, 1), 1.2 * rn_)], lambda x, y: 0., amb=(.30 * rn_, .38 * rn_, .52 * rn_), n=2200, box=(-2.4, 2.4, -5.4, YD - .20), top=4.6, near=.9); pre = [sm.depth] + pre; post.append(lambda p: sm.paint(p, a + 3, cm[0], [(J['head'], .16)] if r < 50.4 else [], speed=1.))
        sh = kick(t, [at_(50)], .012, 11, 8) + .0016 * math.sin(t * 5.3) + .0010 * math.sin(t * 8.7 + 1)
        return dict(cam=cm, shake=sh, travel=1, whip_max=0. if 53 < r < 54.4 else 1e4, caps=[('GO HOME FOR DINNER.', (.5, .745), 1.6 * K(r, (TEXT, .92), (TEXT + .5, 1., 'o')))] if r >= TEXT else [], air=dict(focus=foc, blur=1.0, top=.85, sat=1.06, gain=mix(1.14, 1.04, near_), halos=[(FR.P, .16, (1, .70, .40), .30 * out_)] if out_ > .05 else []), pre=pre, post=post, figs=dict(hero=h, dad=d) if on or r < 54.4 else dict(dad=d))
    return upd
def PAY_foot(r, S_):
    """one foot: stands on its place, then (lifts, lands, next place, height of the arc)"""
    p = S_[0]
    for a_, b_, q, hi in S_[1:]:
        if r >= b_: p = q
        elif r > a_: w = (r - a_) / (b_ - a_); e = ss(w); return (mix(p[0], q[0], e), mix(p[1], q[1], e), hi * math.sin(PI * w) ** .8)
        else: break
    return p
# ---------- what the lead joins ----------
SHOTS, SETS, FX = dict(home=s_home), [(B0, B1 + .2, 'home')], dict(cuts=[], hits=[], pulse=[], bursts=[])
class Part(Reel):
    """this part alone, on the clock of the whole reel (frame 1122 = beat 50)"""
    def __init__(s, sets, shots, fx):
        s.dir = LEAD.HERE; B = json.load(open(os.path.join(s.dir, 'beats.json')))['beats']; s.plan = dict(dur=at_(sets[-1][1]), beats='beats.json', sets=[[at_(a), at_(b), n] for a, b, n in sets], fx=fx, detail=0); s.B = B; s.shots = shots; s.sm = 0.; DETAIL['amount'] = 0; s.sets = s.plan['sets']; s.cut = [q[0] for q in s.sets]; s.dur = s.plan['dur']
        s.act = Ramps([], s.dur + 1); NOW['act'] = s.act; s.cur = None; s.fx = EditFX.from_plan(s.plan, B); s.fx.dir = s.dir
if __name__ == '__main__':
    for i_, q in enumerate(sys.argv):
        if q.startswith('--beats='): sys.argv[i_:i_ + 1] = ['--times', ','.join('%.4f' % (round(at_(float(v)) * 30) / 30) for v in q[8:].split(','))]
    Part(SETS, SHOTS, FX).main()
