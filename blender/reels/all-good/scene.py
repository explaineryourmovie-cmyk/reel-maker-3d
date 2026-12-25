"""ALL GOOD (2026-12-25): he crashes his delivery bike in the rain and tells mom he is all good. She is ill, puts her last money into FEES instead of MEDICINE and tells him she is all good.
r = beats, 0 = the drop (timing.py). Places: street (the fall), home (mom's table: envelopes, his childhood, the ending: one room, so the last picture answers the first), mirror.
stills: python3 scene.py --beats=-16,-10,-1.5,6 --rs 2 --spp 24 --out /tmp/s"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from props import *
from lightkit import *
from wetkit import Storm, wetstone, tick
from fogfx import Mist, source, capsules
from handkit import Grip
from live_chat import Chat
import timing
from timing import beat, time as at_
WARM_, COOL, RED = (1, .66, .34), (.50, .66, 1), (1, .12, .10)
def quiet_skin(names, rough=.45, spec=.4):   # wet or lamp-lit skin catches the light, that is what puts a figure into the scene
    for k, m in MATS.items():
        if k.startswith(names): q = m.node_tree.nodes['Principled BSDF'].inputs; q['Roughness'].default_value = rough; q['Specular IOR Level'].default_value = spec
class Trails:
    """tears: wet lines that follow the round face, a drop at the end of each. put(head, yaw, lean of the face down in radians, 0..1)"""
    def __init__(s, c, n=2, R=.155): s.R = R; m = gloss('wetline', (.52, .70, .90), .06, .04); s.l = [Limb(9, m, c, 999) for _ in range(n)]; s.d = [new(ball(), m, c, 999) for _ in range(n)]
    def put(s, hd, yaw, dip, full, side=(-.42, .40), start=.05):
        f, sd = V((math.cos(yaw), math.sin(yaw), 0)), V((-math.sin(yaw), math.cos(yaw), 0))
        for j, (L, o) in enumerate(zip(s.l, s.d)):
            on = lambda u: V(hd) + (f * math.cos(side[j]) * math.cos(start - 1.15 * u - dip) + sd * math.sin(side[j] + .05 * math.sin(u * 7)) * math.cos(start - 1.15 * u - dip) + V((0, 0, math.sin(start - 1.15 * u - dip)))) * s.R * .995
            g = max(.03, full * (1 - .22 * j)); L.put([on(g * i / 8) for i in range(9)], .0052); o.matrix_world = Matrix.Translation(on(g)) @ Matrix.Diagonal((.0115, .0115, .017, 1))
# ---------- the street ----------
def s_street(c, cam):
    world((.05, .07, .13), .30); wetstone('wetr', (.050, .054, .07), .47); city(c, -5.4, 7.0, 6.4, seed=4, lit=.42, skyk=dict(lo=(.055, .07, .13), mid=(.03, .04, .085), hi=(.008, .012, .035), e=.6, cloud=.6, name='skn'))
    street_things(c, 1, 2.2, (-2.3, 2.5)); wires(c, 4.4, 5.4, 3); L1, P1 = lamp(c, .86, 1.75, 2.42, 1500, (1, .70, .40), -1); L2, P2 = lamp(c, -3.6, 1.8, 3.35, 420, (1, .70, .40), 1)
    CH = Chat(pic=pic_mom(), clock='23:41', batt=.14, show=(3.03, 5.40), wet=.8, blood=4.62, old=[('them', 'ARE YOU OK?', '23:40')], ev=[('type', 3.33, 3.62, 'I fell'), ('del', 3.86, 4.0), ('type', 4.06, 4.52, 'ALL GOOD, MOM.'), ('send', 4.62, '23:41'), ('ticks', 4.74, 1), ('ticks', 4.86, 2), ('ticks', 5.05, 3)])
    h = Actor('hero', c, **{**HERO, 'emit': 0.}); bothsides(h); quiet_skin(('hero',)); sc_ = ride(c); ph = bigphone(c, pic_call(), .185); g = Grip('hh', c, MATS['heroB']); bl = gloss('blood', (.42, .008, .012), .16); MI = Mist(.075, low=(.5, .30), far=16.)
    pizza_box(c, (-.17, -1.40, .0), .34, .31, 30); [slice_(c, q, a, .23, 44, tl, k) for k, (q, a, tl) in enumerate((((-.20, -1.43, .02), 2.4, (0, 0)), ((.13, -1.74, .012), .5, (0, 0)), ((.70, -1.15, .012), -2.3, (.04, 0)), ((-.80, -.62, .012), -1.2, (0, 0)), ((.80, -.30, .012), 1.4, (0, 0)), ((-.20, -1.86, .012), 2.3, (0, 0))))]
    back = light('SPOT', (-1.6, 2.6, 3.0), (.1, -.5, .2), 900, COOL, .25, c, 50, .5); key = light('SPOT', (1.9, -2.6, 3.2), (-.1, -.5, .2), 330, (.62, .74, 1), .3, c, 40, .6); pl = light('AREA', (.3, -1.3, .35), (.0, -.5, .35), 5, (.5, .74, 1), .2, c); hd = light('SPOT', (0, 0, 0), (1, 0, 0), 420, (1, .88, .66), .05, c, 46, .8)
    for L in (back, key, pl, hd): L.visible_glossy = False
    kn = [new(ball(), bl, c, 999) for _ in range(5)]; dr = [new(ball(), bl, c, 999) for _ in range(7)]
    SP, SY = (1.17, 1.05, .16), -2.42   # the scooter on its side, nose and lamp towards us on the left
    sc_(SP, (0, 0, 0)); E_ = Euler((54 * D, 0, 0)).to_matrix(); Rz = Euler((0, 0, SY)).to_matrix(); sc_(SP, tuple((Rz @ E_).to_euler())); HL = V(SP) + Rz @ E_ @ V((.66, 0, .97)); HD = (Rz @ E_ @ V((1, 0, -.02))).normalized()
    hd.location = HL + HD * .04; hd.rotation_euler = HD.to_track_quat('-Z', 'Y').to_euler()
    def upd(t, a):
        r = beat(t); tick(a + 3); yaw = -38 * D; sh = .004 * math.sin(t * 31); f = V((math.cos(yaw), math.sin(yaw), 0)); root = V((-.52, -.10, 0)); PH = V((.36, -1.30, .185))
        ln, z = 66, .16; W = V((.27, -.93, .25 + sh)); el = root + f * .36 + V((-.20, -.08, .045))
        J = h.pose(P(lean=ln, nk=-52, nth=-86, nkn=4, fth=-62, fkn=52), (root.x, root.y), yaw, rz=z, nh=tuple(el), fh=tuple(W), breath=.3); W = V(J['fh'])
        ph(PH, (-.20, .10, .16)); h.hand['f'].hide_render = True; fw = (PH + V((-.03, 0, .03)) - W).normalized(); g.lay(W + fw * .06, fw, (-.25, -.35, .9), W, spread=.32, curl=-.35); g.fine(True)
        n = V((-.25, -.35, .9)).normalized(); sd = n.cross(fw).normalized()
        for o, (u, v, a_, b_) in zip(kn, ((.030, -.012, .026, .017), (.052, .006, .020, .013), (.012, .012, .016, .011), (.070, -.020, .012, .008), (-.006, -.020, .010, .016))):   # one graze over the back of the hand, not a row of beads
            o.matrix_world = Matrix.Translation(W + fw * u + sd * v + n * .034) @ Matrix((fw, sd, n)).transposed().to_4x4() @ Matrix.Diagonal((a_, b_, .006, 1))
        hd_ = V(J['head']); view = (V((.35, -3.6, 1.0)) - hd_).normalized()
        for o, (u, v, w_, h_) in zip(dr, ((-.34, .52, .030, .017), (-.26, .47, .022, .013), (-.40, .45, .017, .012), (-.30, .40, .008, .020), (-.30, .30, .0055, .024), (-.29, .21, .005, .022), (-.285, .15, .0085, .012))):   # one scrape on the forehead, one drop runs down from it
            q = (view + V((u, 0, v))).normalized(); o.matrix_world = Matrix.Translation(hd_ + q * .1545) @ q.to_track_quat('Z', 'Y').to_matrix().to_4x4() @ Matrix.Diagonal((w_, h_, .004, 1))
        cm = ((.34, -3.75, 1.06), (.0, .10, .70), 44.)
        W3 = [(P1, (1, .72, .42), 2.6), (P2, (1, .72, .42), 1.6), (V((0, 4.6, 1.2)), (1, .6, .3), 2.0), (PH, (.5, .74, 1), .05)] + [(HL + HD * q, (1, .88, .66), .55) for q in (.4, 1., 1.7)]
        sm = Storm(W3, lambda x, y: 0. if y < 1.35 else .13, n=3000, box=(-4.5, 4.5, -3., 5), top=6.5); body = capsules(J); bodies = [(J['head'], .16), (J['ns'], .08), (J['fs'], .08), (V(SP) + V((0, 0, .25)), .2)]; pre = [sm.depth, MI.grab]
        LA = [source(P1 - V((0, 0, .1)), (1, .66, .36), .9, to=(P1.x, P1.y - .6, 0), ang=120, reach=6), source(P2, (1, .66, .36), .4, reach=5), source((-1.6, 2.6, 3.0), COOL, .10, to=(.1, -.5, .2), ang=50, reach=8), source(HL + HD * .05, (1, .86, .60), 3.2, to=tuple(HL + HD * 3), ang=44, reach=6, core=.35, soft=.8), source(PH + V((0, -.03, 0)), (.42, .66, 1), .006, reach=1.2)]
        rain = lambda p: sm.paint(p, a + 3, cm[0], bodies, speed=1.)
        return dict(cam=cm, roll=-5., caps=[('CHAT', CH, t)] if 3.0 <= t < 5.40 else [], air=dict(focus=5.4, blur=1.6, top=.85, sat=1.10, gain=1.34, halos=[(HL + HD * .02, .16, (1, .88, .66), .55), (P1, .30, (1, .74, .44), .40)]), pre=pre, post=[lambda p: MI.paint(p, t, LA, body), rain], figs=dict(hero=h), held=[])
    return upd
# ---------- mom's home: one table, three chairs, one window ----------
SEAT = (-.50, 0., .50)
def home(c, mood):
    """mood: 'ill' (night, one lamp), 'kid' (golden evening, years ago), 'gone' (cold night, one candle)"""
    kid, gone = mood == 'kid', mood == 'gone'; world({'ill': (.10, .11, .18), 'kid': (.45, .28, .15), 'gone': (.07, .10, .19)}[mood], {'ill': .30, 'kid': .42, 'gone': .30}[mood])
    wl = paint('wall', (.40, .29, .20), (.42, .36, .28), (.33, .22, .155), None, .5 if kid else .9); tr = wood('trim', (.42, .33, .25), 0, rough=.5, worn=.8); fl = wood('floor', (.22, .125, .075), 1, True, .4, .9, .3, 0); Y1 = 1.75; X0 = -.98   # X0 = middle of the window
    rbox((0, -1.5, -.05), (8, 7, .1), fl, c, idx=3, r=0); b = Batch(c, 1); [b.box(q, w, wl, r=.002) for q, w in (((X0 - 1.72, Y1 + .1, 1.8), (2.5, .2, 3.8)), ((1.86, Y1 + .1, 1.8), (4.72, .2, 3.8)), ((X0, Y1 + .1, .50), (.96, .2, 1.2)), ((X0, Y1 + .1, 3.05), (.96, .2, 1.3)))]; b.done()
    b = Batch(c); lo = paint('wains', (.21, .27, .26), (.4, .3, .2), age=.9); b.box((0, Y1 - .02, .48), (8, .03, .96), lo, r=.002); b.box((0, Y1 - .045, .98), (8, .07, .055), tr); [b.box((-3 + i * .44, Y1 - .04, .5), (.36, .02, .74), lo, r=.006) for i in range(15)]
    for s in (-1, 1): b.box((X0 + s * .50, Y1 - .03, 1.75), (.075, .09, 1.42), tr)
    b.box((X0, Y1 - .03, 2.44), (1.12, .1, .09), tr); b.box((X0, Y1 - .06, 1.075), (1.14, .18, .05), tr); b.box((X0, Y1 + .02, 1.75), (.035, .04, 1.35), tr); b.box((X0, Y1 + .02, 1.95), (.96, .04, .035), tr); b.done()
    if kid: sk = gloss('sunset', (1, .44, .13), .6, 1.7, var=.12); rbox((X0, Y1 + .5, 1.75), (1.6, .02, 1.8), sk, c, idx=2, r=0).visible_shadow = False
    else: card(c, (X0 + .05, Y1 + .32, 1.75), 1.25, 1.55, pic_night(), idx=2).visible_shadow = False; MATS['sky'].node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = .85
    g = rbox((X0, Y1 + .06, 1.75), (.94, .008, 1.34), glass('pane', (.9, .95, 1), .02), c, idx=2, r=0); g.visible_shadow = g.visible_diffuse = False
    if not kid:   # rain on the pane
        b = Batch(c, 999); dw = glass('dew', (.8, .9, 1), .02, .12, .6); rn = random.Random(8)
        for _ in range(130): x, z = X0 + rn.uniform(-.46, .46), rn.uniform(1.1, 2.4); q = rn.uniform(.003, .0075); b.blob((x, Y1 + .05, z), (q, .003, q * 1.4), dw, 8); rn.random() < .22 and b.tube((x, Y1 + .05, z), (x + rn.uniform(-.006, .006), Y1 + .05, z + rn.uniform(.05, .2)), .0022, dw, 5)
        b.done()
    cu = cloth('curt', (.36, .15, .10)); [sheet(c, X0 + s * .66, X0 + s * .36, .98, 2.56, Y1 - .13, cu, 5, .032, .3, 2 + s) for s in (-1, 1)]; b = Batch(c); rd = metal('rodm', (.5, .34, .12), .3, .4); b.tube((X0 - .74, Y1 - .13, 2.58), (X0 + .74, Y1 - .13, 2.58), .014, rd); b.done()
    counter(c, .62, 2.3, Y1 - .33); shelf(c, 1.12, 1.95, .74, y=Y1, items='jars', empty=.7, seed=4); shelf(c, 1.12, 1.55, .74, y=Y1, items='books' if kid else 'jars', empty=.6, seed=9)
    b = Batch(c); b.box((.09, Y1 - .10, 1.56), (.56, .2, .03), wood('shelfw', (.34, .19, .1), 0)); [b.box((.09 + s * .2, Y1 - .06, 1.50), (.02, .1, .1), metal('iron', (.05, .055, .07), .45, .5)) for s in (-1, 1)]; b.done()
    table2(c, 0, 0, 1.62, .66, .76, (.36, .19, .095)); [chairf(c, x, .52) for x in SEAT]; BL = lamp_cord(c, (0, -.02, 2.16), col=(.40, .10, .06), w=.2, e={'ill': 8, 'kid': 9, 'gone': .02}[mood]); return BL
def photo(c, x=.03, y=1.63, z=1.578, gone=True, im=None):
    """her picture on the shelf above her chair. gone: a candle burns next to it"""
    from PIL import Image
    w, h = .235, .28; i = nid(); b = Batch(c, i); fr = wood('frw2', (.16, .08, .04), 0, rough=.3); t = .028; zc = z + h / 2 + t; [b.box((x + s * (w / 2 + t / 2), y, zc), (t, .03, h + 2 * t), fr) for s in (-1, 1)]; [b.box((x, y, zc + s * (h / 2 + t / 2)), (w, .03, t), fr) for s in (-1, 1)]; b.done(); im = im or picture('mompic', pic_mom(500).crop((40, 20, 460, 500)), .4, .10, .4); card(c, (x, y - .002, zc), w, h, im, idx=i)
    if not gone: return
    b = Batch(c); wx = gloss('wax', (.92, .86, .70), .4, .25, .4); cx = x + .20; b.turn((cx, y - .03, z), [(0, .045), (.012, .048), (.014, .03), (.016, .001)], metal('brass', (.7, .45, .14), .25, .1), 20); b.tube((cx, y - .03, z + .012), (cx, y - .03, z + .12), .019, wx, 16); [b.blob((cx + .018 * math.cos(q), y - .03 + .018 * math.sin(q), z + .10 - .02 * k), (.005, .005, .017), wx, 8) for k, q in enumerate((4.2, 5.1, 3.4))]; b.tube((cx, y - .03, z + .12), (cx, y - .03, z + .135), .002, gloss('blk', (.01, .01, .01)), 6); b.done()
    b = Batch(c, 999); b.turn((cx, y - .03, z + .128), [(0, .002), (.012, .0095), (.024, .0085), (.044, .003), (.055, .0003)], gloss('flame', (1, .62, .18), .5, 14), 14); b.done().visible_shadow = False; return V((cx, y - .03, z + .155))
SITF = P(nth=80, nkn=84, fth=78, fkn=84)
def s_envelopes(c, cam):
    home(c, 'ill'); m = Mum('mom', c, dress=TEAL_, emit=0.); bothsides(m); quiet_skin(('mom',), .5, .3); sw = Shawl(c); ph_g = photo(c, x=.09, gone=False, im=pic_family()); MI = Mist(.05, far=8.)
    em = envelope(c, 'MEDICINE', (170, 22, 26), 0, .335); ef = envelope(c, 'FEES', (24, 40, 92), 4, .335, 3); em((-.165, -.24, .76), (-.10, 0, .05)); ef((.215, -.22, .76), (-.10, 0, -.07)); pills(c, (-.405, -.25, .76)); nt = grp(c, lambda: [card(c, (0, 0, 0), .2, .1, pic_note(), curl=.05), card(c, (.02, .006, .008), .2, .1, pic_note(), rot=(0, .12, 0), curl=.05)])
    b = Batch(c); tw = gloss('tissue', (.90, .90, .88), .9); rn = random.Random(5); [b.blob((.60 + rn.uniform(-.05, .05), -.02 + rn.uniform(-.05, .05), .785 + rn.uniform(-.005, .02)), (.035, .03, .024), tw, 9) for _ in range(7)]; [b.blob((.52 + rn.uniform(-.03, .03), .12 + rn.uniform(-.03, .03), .782), (.03, .028, .02), tw, 9) for _ in range(5)]; b.done()
    pool(c, (0, -.05, 2.10), (0, .02, .8), 115, (1, .74, .44), 96, .05); rim(c, (-1.0, 1.55, 2.2), (0, .3, 1.15), 260, COOL, 50); fr = light('AREA', (-1.4, -3, 2.0), (0, 0, 1.0), 46, (.55, .68, 1), 1.2, c); gh = Grip('mh', c, MATS['momB'], r=.0185); gc = Grip('mc', c, MATS['momB'], r=.0185); hk = cloth('hanky', (.42, .60, .74), (.9, .9, .9)); tis = Batch(c, fid()); [tis.blob((.030 * math.cos(k * 1.05) * (1 + .35 * (k % 2)), -.004 * (k % 3), .034 * math.sin(k * 1.05) - .012), (.036, .022, .032), hk, 14) for k in range(6)]; [tis.blob((x_, .0, z_), (.024, .016, .042), hk, 12) for x_, z_ in ((-.034, -.075), (.004, -.090), (.040, -.070))]; rd_ = gloss('blood', (.42, .008, .012), .3); [tis.blob((x_, y_, z_), (w_, .010, h_), rd_, 14) for x_, y_, z_, w_, h_ in ((.016, -.019, -.012, .020, .015), (.030, -.017, -.022, .013, .012), (.006, -.015, -.060, .007, .010))]; o = tis.done()
    def upd(t, a):
        r = beat(t); co = .5 + .5 * math.sin(t * 5); yaw = -PI / 2 + .10; NT = V((.215, -.215, .985)); H = NT + V((.065, .03, .06)); q = add(SITF, lean=13 + 2 * co, nk=15)
        J = m.pose(q, (0, .46), yaw, rz=.60, nh=(-.075, .10, 1.11), fh=tuple(H)); hd = V(J['head']); J = m.pose(q, (0, .46), yaw, rz=.60, nh=tuple(hd + V((-.035, -.165, -.105))), fh=tuple(H)); sw.put(J, yaw); nt(NT, (0, -.10, -.10)); o.location = V(J['nh']) + V((.050, -.030, .012))
        for g in (gh, gc): [setattr(k, 'hide_render', True) for k in g.objs]
        cm = ((-.28, -3.5, 1.86), (-.01, 0, 1.085), 29.); LA = [source((0, -.02, 2.10), (1, .70, .40), .50, to=(0, 0, .7), ang=92, reach=3.2), source((-.98, 1.6, 1.8), COOL, .20, to=(0, -.6, .9), ang=80, reach=4)]
        return dict(cam=cm, caps=pop('"ALL GOOD, SON."', (.5, .755), 1.7, t, at_(-9.6)), air=dict(focus=4.4, blur=1.5, top=.85, sat=1.1, gain=1.12), pre=[MI.grab], post=[lambda p: MI.paint(p, t, LA, capsules(J, .94))], figs=dict(hero=m))
    return upd
def people(c, kid):
    d = Actor('dad', c, **DADK); bothsides(d); quiet_skin(('dad',), .5, .3); return d
CAMT = ((0., -5.0, 1.72), (0., 0, 1.16), 29.)
def s_kid(c, cam):
    """what he sees in the wiped glass: the same table, three full plates, him between them"""
    home(c, 'kid'); d = people(c, 1); m = Mum('mom', c, dress=TEAL_, emit=0.); h = Actor('hero', c, sc=.66, **{**HERO, 'emit': 0.}); bothsides(m); bothsides(h); quiet_skin(('mom', 'hero'), .5, .3); [dinner(c, (x, -.10, .76), .34, True, k + 1) for k, x in enumerate(SEAT)]; b = Batch(c); wd = wood('cush', (.5, .2, .1), 0); b.box((0, .44, .57), (.36, .34, .16), cloth('cushc', (.2, .3, .5), (.6, .5, .4)), r=.03); b.done()
    pool(c, (0, -.05, 2.10), (0, .1, .8), 120, (1, .78, .48), 100, .06); beam(c, (-1.05, 2.6, 2.3), (.2, -.2, .7), 700, (1, .66, .32), 40); light('AREA', (0, -3.4, 2.2), (0, 0, 1), 46, (1, .80, .58), 1.6, c); MI = Mist(.05, far=8.)
    def upd(t, a):
        up = .5 + .5 * math.sin(t * 6); y1, y2 = -PI / 2 + .55, -PI / 2 - .55; DJ = d.pose(add(SITF, lean=9, nk=8), (-.52, .46), y1, rz=.60, nh=(-.62, .02, .84), fh=(-.17, .30, 1.10)); MJ = m.pose(add(SITF, lean=12, nk=12), (.50, .46), y2, rz=.60, nh=(.13, .30, 1.12), fh=(.52, .04, .86)); J = h.pose(add(SITF, lean=4, nk=-10), (0, .42), -PI / 2, rz=.72, nh=(-.21, .20, 1.36 + .03 * up), fh=(.21, .20, 1.38 - .03 * up))
        LA = [source((0, -.02, 2.10), (1, .74, .44), .30, to=(0, 0, .7), ang=100, reach=3.2), source((-1.0, 1.9, 2.1), (1, .60, .26), 1.1, to=(.2, -.4, .7), ang=50, reach=4)]
        return dict(cam=((.34, -5.0, 1.72), (.34, 0, 1.12), 45.), air=dict(focus=6.2, blur=1.2, top=1., sat=1.15, gain=1.06, halos=[(V((x, -.1, .98)), .05, (1, .9, .75), .18) for x in SEAT]), pre=[MI.grab], post=[lambda p: MI.paint(p, t, LA)], figs=dict(hero=h, mom=m, dad=d))
    return upd
def s_plates(c, cam):
    home(c, 'gone'); d = people(c, 0); h = Actor('hero', c, **{**HERO, 'emit': 0.}); bothsides(h); quiet_skin(('hero',), .45, .35); [dinner(c, (x, -.12, .76), .34, True, k + 1) for k, x in enumerate(SEAT)]; shawl_on_chair(c, 0, .52); CN = photo(c); T1, T2 = Trails(c), Trails(c, 2, .155 * 1.06); MI = Mist(.055, far=8.)
    cl = light('POINT', tuple(CN + V((0, -.03, .01))), None, 9, (1, .60, .25), .02, c); pool(c, (.10, .9, 2.35), (0, .30, .9), 46, (1, .66, .34), 74, .05); rim(c, (-1.0, 1.55, 2.2), (.1, .3, 1.0), 330, COOL, 60); ke = light('AREA', (-1.7, -1.8, 2.3), (.1, .1, 1.0), 30, (.46, .60, 1), .9, c); wm = light('AREA', (.2, -1.0, 1.75), (0, .1, .8), 5, (1, .72, .42), .5, c); wm.data.energy = 13
    gd, gh = Grip('gd', c, MATS['dadB']), Grip('gh', c, MATS['heroB']); gf = Grip('gf', c, MATS['dadB'])
    def upd(t, a):
        sob = math.sin(t * 4.2) + .4 * math.sin(t * 9); y1, y2 = -PI / 2 + .42, -PI / 2 - .50; C = V((-.02, .13, .872))
        DJ = d.pose(add(SITF, lean=15 + .8 * sob, nk=12 + sob), (-.50, .46), y1, rz=.60, nh=(-.60, .06, 1.0), fh=tuple(C + V((-.03, .01, -.012)))); hd = V(DJ['head']); fc = hd + V((-.045, -.150, -.055)); DJ = d.pose(add(SITF, lean=15 + .8 * sob, nk=12 + sob), (-.50, .46), y1, rz=.60, nh=tuple(fc + V((.02, -.03, .035))), fh=tuple(C + V((-.03, .01, -.012))))
        J = h.pose(add(SITF, lean=19, nk=14), (.47, .44), y2, rz=.60, nh=tuple(C + V((.018, -.012, .040))), fh=(.60, .02, .845)); T1.put(J['head'], y2, .25, .85); [setattr(k, 'hide_render', True) for g in (gd, gh, gf) for k in g.objs]
        T2.put(DJ['head'], y1, .45, .85, start=.0)
        LA = [source(CN, (1, .62, .28), .10, reach=2.2, core=.02), source((-.98, 1.6, 1.9), COOL, .34, to=(.1, -.6, .8), ang=80, reach=4.5)]
        return dict(cam=CAMT, caps=pop('GO HOME FOR DINNER.', (.5, .745), 1.6, t, at_(3)), air=dict(focus=6.2, blur=.9, top=.85, sat=1.06, gain=1.14), pre=[MI.grab], post=[lambda p: MI.paint(p, t, LA, capsules(J) + capsules(DJ, 1.06))], figs=dict(hero=h, dad=d))
    return upd
# ---------- the mirror ----------
GW, GH, GZ = 1.36, 1.86, 1.86   # the glass: width, height, middle
def glass_picture(n=1., k_=(0, 0)):
    """the foggy mirror as one picture: fog, his blurred reflection behind it, and the wiped stripe with the memory in it. n = how far the third wipe has come"""
    import numpy as np
    from PIL import Image, ImageDraw, ImageFilter
    W, H = 1360, 1860; X = lambda x: (x / GW + .5) * W; Z = lambda z: (.5 - (z - GZ) / GH) * H; rf = Image.new('RGB', (W, H), (18, 26, 40)); d = ImageDraw.Draw(rf)
    d.rounded_rectangle((X(-.02), Z(1.42), X(.42), Z(.9)), 90, fill=(176, 78, 16)); d.ellipse((X(.03), Z(1.80), X(.37), Z(1.46)), fill=(196, 200, 206)); d.line((X(.03), Z(1.34), X(-.20), Z(1.62), X(-.10), Z(1.9)), fill=(150, 154, 162), width=95, joint='curve'); d.rectangle((X(-.35), Z(2.80), X(.35), Z(2.72)), fill=(190, 220, 235))
    rf = np.asarray(rf.filter(ImageFilter.GaussianBlur(46)), np.float32); r = np.random.default_rng(6); nz = lambda a, b: np.asarray(Image.fromarray((r.random((a, b)) * 255).astype(np.uint8)).resize((W, H), Image.BICUBIC), np.float32)[..., None] / 255
    fog = np.array((168, 186, 196), np.float32) * (.62 + .5 * nz(9, 7) * .6 + .25 * nz(40, 30)); A = rf * .62 + fog * .55
    A += (np.asarray(Image.fromarray((r.random((H // 3, W // 3)) * 255).astype(np.uint8)).resize((W, H), Image.BILINEAR), np.float32)[..., None] - 128) * .07
    mem = Image.open(os.path.join(HERE, 'pics', 'mem.png')).convert('RGB'); mw, mh = mem.size; bw, bh = W, int(W * mh / mw); M = Image.new('RGB', (W, H), (60, 34, 18)); zc = Z(1.955); M.paste(mem.resize((bw, bh), Image.LANCZOS), (0, int(zc - bh / 2))); M = np.asarray(M, np.float32) * 1.12
    s = Image.new('L', (W, H), 0); d = ImageDraw.Draw(s); rn = random.Random(3); N = 60   # the stripe: a wide sweep of the forearm, from the left up to his hand on the right
    P0 = [(X(-.60 + 1.22 * i / N * n), zc + (52 * math.cos(i / N * PI) + 10 * math.sin(i * .5))) for i in range(N + 1)]
    for x, y in P0: q = 262 + 14 * math.sin(x * .02) + 8 * math.sin(x * .071); d.ellipse((x - 150, y - q, x + 150, y + q), fill=255)
    for i in range(26): y = zc - 285 + i * 22; x = P0[-1][0] + 118 + rn.uniform(-26, 30); d.line((x - 120, y, x + rn.uniform(0, 40), y - rn.uniform(0, 14)), fill=235, width=rn.randint(7, 17))
    runs = []
    for i in range(17):   # water runs down from the lower edge
        x = X(-.62 + 1.24 * n * rn.random()); y0 = zc + 235; L = rn.uniform(60, 420) * (1 if rn.random() < .6 else .4); w = rn.uniform(5, 11); pts = [(x + 5 * math.sin(j * .8 + i), y0 + L * j / 12) for j in range(13)]; d.line(pts, fill=230, width=int(w), joint='curve'); runs.append((pts[-1], w))
    m = np.asarray(s.filter(ImageFilter.GaussianBlur(5)), np.float32)[..., None] / 255; ed = np.asarray(s.filter(ImageFilter.GaussianBlur(16)), np.float32)[..., None] / 255; A = A * (1 + .55 * np.clip(ed * (1 - m) * 2, 0, 1)); out = A * (1 - m) + M * m; im = Image.fromarray(np.clip(out, 0, 255).astype(np.uint8)); d = ImageDraw.Draw(im, 'RGBA')
    def bead(x, y, q): d.ellipse((x - q, y - q * 1.25, x + q, y + q * 1.25), fill=(24, 34, 46, 120)); d.ellipse((x - q * .8, y - q * .2, x + q * .8, y + q * 1.1), fill=(196, 214, 224, 90)); q > 5 and d.ellipse((x - q * .45, y - q * .8, x, y - q * .3), fill=(255, 255, 255, 230))
    [bead(x, y, w * 1.15) for (x, y), w in runs]
    for _ in range(420): x, y = rn.uniform(0, W), rn.uniform(0, H); bead(x, y, rn.uniform(1.6, 5.5)) if m[int(y), int(x), 0] < .1 else None
    return im
def s_mirror(c, cam):
    world((.07, .10, .18), .22); b = Batch(c, 1); rn = random.Random(5); T = [gloss('tl%d' % k, mul((.085, .16, .22), q), .14) for k, q in enumerate((1, .8, 1.18, .65))]; gr = wood('grt', (.03, .05, .07), 0); b.box((0, .10, 1.8), (4.4, .1, 4.4), gr); [b.box((-1.9 + x * .2 + (z % 2) * .1, .04, .1 + z * .2), (.19, .03, .19), T[min(3, int(rn.random() ** 2 * 4))], r=.01) for x in range(20) for z in range(18)]; b.done()
    im = glass_picture(); im.save('/tmp/glass.png'); mp = picture('mirr', im, .5, .85, .15); card(c, (0, -.012, GZ), GW, GH, mp, idx=2); F = wood('mfr', (.16, .085, .045), 2, worn=.9); [rbox(p, q, F, c, idx=4, r=.02) for p, q in (((-GW / 2 - .04, -.03, GZ), (.09, .07, GH + .17)), ((GW / 2 + .04, -.03, GZ), (.09, .07, GH + .17)), ((0, -.03, GZ + GH / 2 + .04), (GW + .17, .07, .09)), ((0, -.03, GZ - GH / 2 - .04), (GW + .17, .07, .09)))]
    b = Batch(c); ce, st = gloss('cer', (.62, .66, .68), .1), metal('stl', (.6, .62, .65), .2, .15); b.box((0, -.24, .82), (2.6, .5, .08), ce, r=.03); b.path([(-.38, -.10, .86), (-.38, -.10, 1.0), (-.38, -.24, 1.02), (-.38, -.28, .97)], .018, st); b.turn((-.60, -.16, .86), [(0, .04), (.11, .045), (.11, .038), (.01, .036), (.01, .0005)], gloss('cupb', (.6, .3, .08), .15), 24); b.done()
    b = Batch(c, 999); b.tube((-.36, -.10, 2.96), (.36, -.10, 2.96), .026, gloss('mtube', (.8, .92, 1), .3, 5.), 12); b.done()
    h = Actor('hero', c, **{**HERO, 'emit': 0.}); bothsides(h); quiet_skin(('hero',), .4, .45); g = Grip('gw', c, MATS['heroB'], r=.031); MI = Mist(.09, far=6.)
    tb = light('AREA', (0, -.16, 2.93), (.1, -.9, 1.3), 16, (.62, .80, 1), .6, c); mem = light('AREA', (-.08, -.03, 1.95), (.15, -1.0, 1.55), 26, (1, .66, .32), .9, c); mem.data.shape = 'RECTANGLE'; mem.data.size, mem.data.size_y = 1.1, .45; bk = light('SPOT', (-1.7, -2.6, 2.7), (.2, -.8, 1.3), 95, COOL, .2, c, 40, .6); mem.visible_glossy = False
    b = Batch(c, 999); dw = glass('dew', (.8, .9, 1), .02, .06, .6); b.done
    def upd(t, a):
        yaw = PI / 2 + .12; W = V((.28, -.075, 2.0)); J = h.pose(P(lean=9, nk=6, nth=4, nkn=4, fth=-6, fkn=4), (.23, -.80), yaw, rz=.80, nh=tuple(W + V((.02, -.05, -.06))), fh=(.02, -.34, .93)); w = V(J['nh']); h.hand['n'].hide_render = True; g.lay(V((w.x + .0, -.045, w.z + .07)), (.10, .0, 1), (0, -1, 0), w, spread=.24, curl=-.0); g.fine(True)
        cm = ((-.22, -3.15, 1.62), (-.12, 0, 1.72), 40.); LA = [source((0, -.12, 2.93), (.62, .82, 1), .25, reach=2.2), source((-.05, -.06, 1.95), (1, .66, .32), .28, to=(.0, -2, 1.7), ang=140, reach=2.2)]
        return dict(cam=cm, air=dict(focus=3.6, blur=.0, top=.85, sat=1.08, gain=1.04), pre=[MI.grab], post=[lambda p: MI.paint(p, t, LA, capsules(J))], figs=dict(hero=h))
    return upd
if __name__ == '__main__':
    for i_, q in enumerate(sys.argv):
        if q.startswith('--beats='): sys.argv[i_:i_ + 1] = ['--times', ','.join('%.4f' % (round(at_(float(v)) * 30) / 30) for v in q[8:].split(','))]
R = Reel(__file__, dict(street=s_street, envelopes=s_envelopes, mirror=s_mirror, plates=s_kid if os.environ.get('KID') else s_plates), max_smear=.0)
if __name__ == '__main__': R.main()
