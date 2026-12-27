"""GET UP! arena layer (28 Dec): smoke in hard beams, a wild blurred crowd with camera flashes, a used canvas, worn ropes and pads, a deeper hall.
    from arena import *
    rg = ring(c, warm); A = dress(c, rg, warm)      # one call, after ring(). warm=True = the old ring in the memory, False = fight night
    tick(A, t)                                       # moving shots: smoke drifts, crowd jumps, other flashes fire. t in seconds
    me, A = fight_hall(c, warm)                      # the hall of the reel: killshot's lamp and smoke + all of the above, instead of ring() + dress()
Rules: the crowd stays darker than the fighters and has no ink line, the brightest smoke sits behind the fighters, blood on the canvas is old and dark (fresh blood belongs to the bodies)."""
from look import *
from PIL import Image, ImageDraw, ImageFilter
import numpy as np
def _noise(w, h, seed, base=3, octs=5):
    r = np.random.default_rng(seed); a = np.zeros((h, w), np.float32); k = 1.
    for o in range(octs): n = base * 2 ** o; a += k * np.asarray(Image.fromarray((r.random((max(2, n * h // w) + 1, n + 1)) * 255).astype(np.uint8)).resize((w, h), Image.BICUBIC), np.float32) / 255; k *= .55
    a -= a.min(); return a / a.max()
def _glow(name, im, k=1.):
    """RGBA picture that shines by itself and is see-through where alpha is 0. No light bounces off it, so it is cheap"""
    if name in MATS: return MATS[name]
    im = im.transpose(1); I = bpy.data.images.new(name, *im.size, alpha=True); q = np.asarray(im, np.float32) / 255; q[..., 3] *= .96; I.pixels.foreach_set(q.ravel()); I.pack()   # never quite solid: see pass_alpha_threshold in dress()
    m = bpy.data.materials.new(name); m.use_nodes = True; T = m.node_tree; T.nodes.clear(); N = lambda q: T.nodes.new('ShaderNode' + q); o, mx, tr, em, tx = N('OutputMaterial'), N('MixShader'), N('BsdfTransparent'), N('Emission'), N('TexImage'); L = T.links.new
    tx.image = I; em.inputs[1].default_value = k; L(tx.outputs[0], em.inputs[0]); L(tx.outputs[1], mx.inputs[0]); L(tr.outputs[0], mx.inputs[1]); L(em.outputs[0], mx.inputs[2]); L(mx.outputs[0], o.inputs[0]); MATS[name] = m; return m
def _plain(o):
    for k in ('visible_shadow', 'visible_diffuse', 'visible_glossy', 'visible_transmission'): setattr(o, k, False)
    return o
def _crowd(seed, warm, soft, dim, W=2048, H=640):
    """one row of people: round heads, fists and open arms up, some with phones, lit on the top edge by the ring lamp"""
    r = random.Random(seed); rim = (255, 176, 96) if warm else (170, 196, 255); im = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    for row in range(2):
        L = Image.new('L', (W, H), 0); d = ImageDraw.Draw(L); x = -40
        while x < W + 40:
            R = r.uniform(38, 47); y = H * (.50 + .16 * row) + r.uniform(-26, 26); d.ellipse((x - R, y - R, x + R, y + R), fill=255); d.rounded_rectangle((x - R * 1.25, y + R * 1.05, x + R * 1.25, H + 60), 34, fill=255); d.line((x, y, x, y + R * 1.5), fill=255, width=20)
            for s in (-1, 1):
                if r.random() < .62: ex, ey = x + s * R * r.uniform(1.5, 2.1), y + R * r.uniform(-.3, .6); hx, hy = ex + s * r.uniform(-34, 22), ey - R * r.uniform(1.5, 2.9); d.line((x + s * R, y + R * 1.5, ex, ey, hx, hy), fill=255, width=22, joint='curve'); d.ellipse((hx - 19, hy - 19, hx + 19, hy + 19), fill=255)
            x += r.uniform(92, 128)
        m = np.asarray(L, np.float32) / 255; up = np.zeros_like(m); up[9:] = m[:-9]; e = np.clip(m - up, 0, 1); e = np.asarray(Image.fromarray((e * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(2.5)), np.float32) / 255; fall = np.clip(1.25 - np.linspace(0, 1, H), 0, 1)[:, None] ** 2
        body = np.array((44, 22, 14) if warm else (16, 22, 42), np.float32) * (.75 + .5 * row * 0 + .35 * (1 - row)); a = body[None, None] * (.35 + .65 * fall[..., None]) + np.array(rim, np.float32) * (e * fall * 1.1)[..., None]; im.alpha_composite(Image.fromarray(np.dstack([np.clip(a * dim, 0, 255), m * 255]).astype(np.uint8), 'RGBA'))
    # blur with the colour weighted by alpha, else the edges go black
    p = np.asarray(im, np.float32); al = p[..., 3:] / 255; q = [np.asarray(Image.fromarray(np.clip(x, 0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(soft)), np.float32) for x in (*np.moveaxis(p[..., :3] * al, 2, 0), p[..., 3])]; A_ = np.maximum(q[3] / 255, .004); return Image.fromarray(np.dstack([np.clip(x / A_, 0, 255) for x in q[:3]] + [q[3]]).astype(np.uint8), 'RGBA')
def _smoke(seed, col, k, W=768, H=512):
    n = _noise(W, H, seed); y, x = np.mgrid[0:H, 0:W]; e = np.clip(1 - ((x / W - .5) * 2) ** 2, 0, 1) * np.clip(1 - ((y / H - .5) * 2) ** 2, 0, 1); a = np.clip((n - .38) / .5, 0, 1) ** 1.9 * e * k * 1.15; return Image.fromarray(np.dstack([np.full((H, W), q, np.uint8) for q in col] + [(a * 255).astype(np.uint8)]), 'RGBA')
def _flash():
    y, x = np.mgrid[-1:1:256j, -1:1:256j]; r = np.hypot(x, y); a = np.exp(-(r / .10) ** 2) * 1.2 + .40 * np.exp(-(r / .32) ** 2) + .5 * np.exp(-np.abs(y) / .014) * np.clip(1 - np.abs(x), 0, 1) ** 2 + .3 * np.exp(-np.abs(x) / .012) * np.clip(1 - np.abs(y) * 1.4, 0, 1) ** 2; a *= np.clip(1.05 - r, 0, 1); return Image.fromarray(np.dstack([np.full((256, 256), q, np.uint8) for q in (255, 250, 240)] + [(np.clip(a, 0, 1) * 255).astype(np.uint8)]), 'RGBA')
def _mats(seed, warm, grime=True, W=1536, H=1280):
    """what many fights leave on the canvas: grey boot scuffs, sweat rings, tape seams, old brown blood with drops and one wiped smear"""
    r = random.Random(seed); im = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    def layer(col, blur, f):
        L = Image.new('L', (W, H), 0); f(ImageDraw.Draw(L)); a = np.asarray(L.filter(ImageFilter.GaussianBlur(blur)), np.float32) * (.45 + .75 * _noise(W, H, r.randint(1, 9999), 14, 4)); im.alpha_composite(Image.fromarray(np.dstack([np.full((H, W), q, np.uint8) for q in col] + [np.clip(a, 0, 255).astype(np.uint8)]), 'RGBA'))
    def sweat(d): [d.ellipse((x - q, y - q * .7, x + q, y + q * .7), fill=r.randint(50, 110)) for x, y, q in ((r.gauss(W / 2, W * .22), r.gauss(H / 2, H * .2), r.uniform(30, 120)) for _ in range(26))]
    def scuff(d):
        for _ in range(170): x, y, a, q = r.gauss(W / 2, W * .24), r.gauss(H / 2, H * .24), r.uniform(0, PI), r.uniform(16, 80); d.arc((x - q, y - q * .6, x + q, y + q * .6), a * 57, a * 57 + r.uniform(25, 90), fill=r.randint(70, 210), width=r.randint(3, 11))
    def seam(d): [d.line((W * k, 0, W * k, H), fill=150, width=5) for k in (.25, .5, .75)]; [d.line((0, H * k, W, H * k), fill=150, width=5) for k in (.34, .67)]
    def blood(d):
        for _ in range(11):
            x, y, q = r.gauss(W / 2, W * .20), r.gauss(H * .52, H * .18), r.uniform(12, 40); d.polygon([(x + math.cos(i / 22 * 2 * PI) * q * r.uniform(.7, 1.25), y + math.sin(i / 22 * 2 * PI) * q * r.uniform(.5, .95)) for i in range(22)], fill=230); a = r.uniform(0, 2 * PI)
            for _ in range(20): t = q * r.uniform(1.2, 5.5); u = a + r.gauss(0, .4); s = r.uniform(2, 8); X, Y = x + math.cos(u) * t, y + math.sin(u) * t; d.ellipse((X - s, Y - s, X + s, Y + s), fill=230)
        for k in range(16): d.line((W * .55 + k * 3, H * .60 + k * 4, W * .55 + 190 + r.uniform(-50, 50), H * .60 + k * 5 - 34), fill=r.randint(60, 170), width=5)
    y, x = np.mgrid[0:H, 0:W]; e = np.clip(np.hypot((x / W - .5) * 1.9, (y / H - .5) * 1.9), 0, 1); g_ = np.clip(.34 + .42 * _noise(W, H, seed + 3, 4) * (.6 + e) + .30 * e ** 2, 0, .9); grime and im.alpha_composite(Image.fromarray(np.dstack([np.full((H, W), q, np.uint8) for q in ((64, 50, 38) if warm else (46, 47, 56))] + [(g_ * 255).astype(np.uint8)]), 'RGBA'))
    layer((20, 19, 24), 26, sweat); layer((14, 13, 17), 1.6, scuff); layer((12, 12, 16), 1, seam); layer((44, 9, 5) if warm else (40, 3, 5), 1.2, blood); return im
def _banner(warm, W=1400, H=520):
    from PIL import ImageFont
    im = Image.new('RGB', (W, H), (96, 40, 16) if warm else (104, 10, 18)); d = ImageDraw.Draw(im); [d.polygon([(i * 130, 0), (i * 130 + 55, 0), (i * 130 - 120, H), (i * 130 - 175, H)], fill=(80, 30, 12) if warm else (84, 6, 14)) for i in range(14)]; [d.rectangle((0, y, W, y + 8), fill=(214, 160, 70)) for y in (38, H - 46)]
    f = os.path.join(MY, '../../tools/fonts'); f = os.path.join(f, sorted(q for q in os.listdir(f) if q.lower().endswith('.ttf') and 'montserrat' in q.lower())[-1]); d.text((W / 2, H / 2), 'FIGHT NIGHT', font=ImageFont.truetype(f, 178), fill=(238, 226, 204), anchor='mm')
    n = _noise(W, H, 9, 4)[..., None]; a = np.asarray(im.filter(ImageFilter.GaussianBlur(2)), np.float32) * (.45 + .75 * n); return Image.fromarray(np.dstack([np.clip(a, 0, 255), np.full((H, W), 255)]).astype(np.uint8), 'RGBA')
def _decal(name, im):
    g = G(name, (.1, .1, .1), .55, .3); I = bpy.data.images.new(name, *im.size, alpha=True); I.pixels.foreach_set((np.asarray(im.transpose(1), np.float32) / 255).ravel()); I.pack(); t = g.n('TexImage', image=I); g.set('Base Color', t.outputs[0]); g.set('Alpha', t.outputs[1]); return g.m
def _worn(name, col):
    """leather and rope that took ten years of backs: pale rubbed patches, black grime, cracks"""
    if name in MATS: return MATS[name]
    g = G(name, col, .5, .4); v = g.pos(True); c = g.mix(g.noise(v, 7., 5), mul(col, .45), mul(col, 1.15)); c = g.mix(g.mul(g.ramp(g.noise(v, 15., 5), .57, .66), .75), c, (.42, .38, .33)); c = g.mix(g.mul(g.ramp(g.noise(v, 5., 4), .58, .70), .8), c, (.025, .02, .02)); g.set('Base Color', c); g.bump(g.noise(v, 45., 4), .5, .006); return g.m
def _wear(c):
    N_ = {'rope0': (.10, .16, .50), 'rope1': (.62, .60, .56), 'rope2': (.55, .03, .04), 'pad0': (.50, .025, .035), 'pad1': (.08, .13, .42)}
    for o in c.objects:
        for s in o.material_slots if o.type == 'MESH' else ():
            n = s.material.name.split('.')[0] if s.material else ''
            if n in N_: s.material = _worn('worn_' + n, N_[n])
def dress(c, rg, warm=False, seed=5, crowd=1., smoke=1., flashes=1., full=True):
    """dress the ring of look.ring(). full=False = only crowd, flashes, canvas marks, ropes and pads, for a hall that has its own lamps, towers and banner (see fight_hall). crowd, smoke, flashes = strength, 0 = none (an echo scene can fade the crowd out)"""
    rn = random.Random(seed); w = 'w' if warm else 'c'; A = dict(crowd=[], smoke=[], flash=[], seed=seed); X = lambda p, a, b, m, rot=(0, 0, 0): _plain(card(c, p, a, b, m, rot=rot, idx=999)); _wear(c)
    # see-through layers must not write depth or index, else the ink line of a fighter in front of the crowd breaks into dashes
    bpy.context.view_layer.pass_alpha_threshold = .98; S.cycles.min_transparent_bounces = 24; S.cycles.transparent_max_bounces = 48   # min bounces: no ray dies at random inside the smoke
    # one hard lamp over the middle, dark edges
    q = rg['light'] if full else None
    if full: q['key'].data.spot_size = 50 * D; q['key'].data.spot_blend = .55; q['key'].data.shadow_soft_size = .10; q['key'].data.energy = 2300; q['fill'].data.energy = 34; q['l'].data.energy = 2300; q['r'].data.energy = 2100
    # canvas
    x0, x1, y0, y1 = -XR - .6, XR + .8, YF - .43, YB + .43; o = card(c, ((x0 + x1) / 2, (y0 + y1) / 2, RH + .004), x1 - x0, y1 - y0, _decal('usedcv' + w, _mats(seed, warm, full)), rot=(-PI / 2, 0, 0), idx=40); o.visible_shadow = False
    # tape round the ropes, some of it stained, and lacing down the pads
    b = Batch(c, 46); tp, ts = cloth('tapew', (.52, .48, .42)), cloth('tapes', (.24, .05, .045))
    for k, z in enumerate(RZ):
        for q in (-1.5, -.2, 1.15): x = q + rn.uniform(-.25, .25); b.tube((x, YB, RH + z), (x + rn.uniform(.07, .16), YB, RH + z), .030, ts if rn.random() < .3 else tp, 12)
    for sx in (-1, 1): px = sx * (XR + .16) * .965; py = (YB + .14) * .965; [b.box((px, py - .088, RH + z + dz), (.052, .012, .010), tp, rot=(0, .5 * (-1) ** i, 0), r=.002) for z in RZ for i, dz in enumerate((-.09, -.045, 0, .045, .09))]
    b.done()
    # steel towers and the banner of the night
    B = Batch(c, 42); ir = MATS['iron']
    for x in (-3.35, 3.35) if full else ():
        [B.tube((x + a, 4.7 + b_, 0), (x + a, 4.7 + b_, 7.5), .035, ir, 8) for a in (-.2, .2) for b_ in (-.2, .2)]; [B.tube((x - .2 * (-1) ** i, 4.5, .36 * i), (x + .2 * (-1) ** i, 4.5, .36 * i + .36), .018, ir, 6) for i in range(20)]
    if full: B.done(); X((.25, 7.9, 5.75), 5.8, 2.15, _glow('banner' + w, _banner(warm), .42), (.10, 0, 0))
    # hall: rows of people that rise into the dark, on all four sides
    if crowd > 0:
        for k, (y, z, h, sf, dm) in enumerate(((5.3, 1.75, 2.7, 5, 1.), (6.8, 2.75, 3.0, 8, .72), (8.4, 3.9, 3.2, 11, .5))): m = _glow('crowd%d%s' % (k, w), _crowd(seed + k, warm, sf, dm * crowd)); A['crowd'].append(X((rn.uniform(-.3, .3), y, z), 10.6, h, m))
        m = MATS['crowd0' + w]; A['crowd'] += [X((s * 5.15, 1.2, 2.1), 9, 3.2, m, (0, 0, -s * PI / 2)) for s in (-1, 1)] + [X((0, -7.2, 1.9), 11, 2.9, m, (0, 0, PI))]
    # a dark veil between the ropes and the front row: they stay shapes, the fighters stay first. Then one bright core of light deep in the hall
    y, x = np.mgrid[0:128, 0:8]; v = np.dstack([np.full((128, 8), q, np.uint8) for q in ((16, 8, 5) if warm else (5, 7, 16))] + [(np.clip(y / 40, 0, 1) * 150).astype(np.uint8)]); X((0, 2.75, 1.15), 9, 2.3, _glow('veil' + w, Image.fromarray(v, 'RGBA'))); [X((s * 3.02, .8, 1.15), 5, 2.3, MATS['veil' + w], (0, 0, -s * PI / 2)) for s in (-1, 1)]
    y, x = np.mgrid[-1:1:200j, -1:1:200j]; v = full and np.dstack([np.full((200, 200), q, np.uint8) for q in ((255, 176, 92) if warm else (196, 216, 255))] + [(np.clip(1 - np.hypot(x, y), 0, 1) ** 1.8 * 190).astype(np.uint8)]); full and X((.9, 4.6, 3.5), 7.0, 4.6, _glow('core' + w, Image.fromarray(v, 'RGBA')))
    # smoke: behind the fighters bright, over the crowd wide, a thin one at the canvas edge
    col = (255, 186, 112) if warm else (150, 178, 235)
    if smoke > 0 and full:
        for k, (p, a, h, q) in enumerate((((-.5, 2.95, 3.0), 7.5, 3.4, .34), ((.8, 4.9, 4.0), 10, 4.5, .40), ((0, 7.6, 5.6), 11, 5, .34), ((.3, 2.7, RH + .25), 6.5, 1.3, .22))): A['smoke'].append(X(p, a, h, _glow('smoke%d%s' % (k, w), _smoke(seed + 20 + k, col, q * smoke))))
        A['smoke'] += [X((s * 4.0, 1.0, 3.0), 8, 4.2, MATS['smoke1' + w], (0, 0, -s * PI / 2)) for s in (-1, 1)] + [X((0, -5.6, 3.0), 10, 4.2, MATS['smoke1' + w], (0, 0, PI))]   # the other three sides, for side and reverse cameras
        cs = ((1, .72, .40), (1, .50, .20)) if warm else ((.62, .76, 1), (1, .22, .18)); B = Batch(c, 42); ir = MATS['iron']; B.box((0, 3.2, 6.05), (9.6, .10, .10), ir); B.box((0, 3.2, 6.45), (9.6, .10, .10), ir); [B.box((-4.6 + .5 * i, 3.2, 6.25), (.04, .05, .5), ir, rot=(0, .7 * (-1) ** i, 0)) for i in range(19)]
        for i, (x, tx) in enumerate(((-3.9, -1.5), (-2.4, -2.6), (-.9, .6), (.9, -.7), (2.4, 2.7), (3.9, 1.4))): q = cs[i in (0, 5)]; op.cone(c, (x, 3.2, 5.95), (tx, 3.7, .9), .09, .62, q, .16 * smoke, 'beam%d%s' % (i in (0, 5), w)); B.tube((x, 3.2, 6.02), (x, 3.12, 5.86), .13, ir, 14); B.blob((x, 3.08, 5.88), (.10, .05, .10), gloss('beamf%d%s' % (i in (0, 5), w), q, .3, 9), 12)
        B.done()
        q = Batch(c, 999); dm = _glow('mote' + w, Image.new('RGBA', (2, 2), (255, 205, 130, 255) if warm else (205, 225, 255, 255)), .9); [q.blob((rn.uniform(-2.2, 2.2), rn.uniform(-1.2, 2.2), RH + rn.uniform(.3, 2.6)), rn.uniform(.002, .006), dm, 6) for _ in range(90)]; _plain(q.done())
    if flashes > 0 and not warm:
        m = _glow('flashm', _flash(), 1.6)
        for i in range(48):   # half of them behind the ring, the rest on the other three sides
            k = rn.randrange(3); q = rn.uniform(.30, .75); e = i % 6; u = rn.uniform(-1, 1); z = rn.uniform(1.8, 2.7)
            p, a = ((u * 4.4, (5.2, 6.7, 8.3)[k], (1.9, 3.0, 4.2)[k] + rn.uniform(-.3, .5)), 0) if e < 3 else ((-5.05, 1.2 + u * 3, z), PI / 2) if e == 3 else ((5.05, 1.2 + u * 3, z), -PI / 2) if e == 4 else ((u * 4, -7.0, z), PI); A['flash'].append(X(p, q, q, m, (0, 0, a)))
    A['n'] = max(1, round(10 * flashes)); A['home'] = [(o, o.location.copy()) for o in A['crowd'] + A['smoke']]; tick(A, 0.); return A
def fight_hall(c, warm=False, front=False, **k):
    """THE hall of the reel: killshot.dc_hall (DAD CALLING lamp, towers, banner, smoke from depth) + this file's crowd, flashes, canvas and ropes. returns (canvas mesh, A).
    front=True shows the ropes and posts at our side (cameras from the side or from behind need them). warm=True = the memory: also add warm_grade to post, last"""
    from killshot import dc_hall, canvas_
    old = set(c.objects); me = dc_hall(c); canvas_(dict(canvas=me)); names = lambda o: [s.material.name.split('.')[0] for s in o.material_slots if s.material]
    if front: [setattr(o, 'hide_render', False) for o in c.objects if o not in old and o.type == 'MESH' and (o.pass_index in (42, 43, 44, 45) or any(n.startswith('ropeF') for n in names(o)))]
    if warm:
        for o in c.objects:
            if o not in old and o.type == 'LIGHT': r_, g_, b_ = o.data.color; o.data.color = (1, .42, .13) if b_ > r_ * 1.3 else (1, .74, .44)
    return me, dress(c, None, warm, full=False, **{'crowd': .55, **k})
def warm_grade(p):
    """old memory light over the finished picture: amber, blacks a little lifted and brown"""
    a = np.asarray(Image.open(p).convert('RGB'), np.float32) / 255; g = a.mean(2, keepdims=True); a = (g * .35 + a * .65) * np.array((1.14, .93, .66)) + np.array((.030, .016, .006)); Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)).save(p)
def tick(A, t):
    """place everything for the time t (seconds)"""
    for i, (o, p) in enumerate(A['home']): o.location = p + (V((.16 * math.sin(t * .35 + i), 0, .05 * math.sin(t * .5 + 2 * i))) if o in A['smoke'] else V((0, 0, .07 * abs(math.sin(t * 5.2 + 1.7 * i)))))
    r = random.Random(A['seed'] * 1000 + int(t * 10)); on = set(r.sample(range(len(A['flash'])), min(A['n'], len(A['flash'])))); [setattr(o, 'hide_render', i not in on) for i, o in enumerate(A['flash'])]
if __name__ == '__main__':   # python3 arena.py punch|getup|... out.png [rs] [spp] [warm]
    import stills; keep = stills.ring; wm = 'warm' in sys.argv
    def ring_(c, *a, **k): rg = keep(c, wm, **k); dress(c, rg, wm); return rg
    stills.ring = ring_; n = [q for q in sys.argv[3:] if q.isdigit()] + ['1', '6']; picture_of(stills.S_[sys.argv[1]], sys.argv[2], int(n[0]), int(n[1]) if len(n) > 3 else 6)
