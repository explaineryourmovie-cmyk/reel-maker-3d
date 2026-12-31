"""the cut-down reel up to WIN!: phone, words, sound on the full pictures. python3 cut_join.py PICDIR OUT.mp4 [from,to]  (frames; with from,to = pictures only, no sound). MY_W=540 small. MY_SND=1 only the sound (OUT.wav). Clock: cutclock.py"""
import sys, os, subprocess, math, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE + '/../../tools'); sys.path.insert(0, HERE)
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops
from live_chat import Chat, chat_sound
import cutclock as CC, tricks as TK
from cutclock import *
D, OUT = sys.argv[1:3]; PK = '/tmp/packs'; SR = 48000; W = int(os.environ.get('MY_W', 1080)); H = W * 16 // 9; SHORT = float(os.environ.get('MY_END', CC.END))
EXT = 6 * B   # the chat got 6 beats more (Anisagi 31 Dec: dad asks if he comes home and made his favourite food). Everything below from the end of the chat on is in the OLDER second u, the reel shows it at u + EXT
bt_ = lambda n: DROP - (34 - n) * B   # beat n after dad's text (n = 0), all messages land on beats
CH = Chat(name='Dad', heart=False, status='online', clock='20:04', batt=.04, show=(CHAT, DAD + EXT), size=.98, old=[('them', 'Call me when you can.', '18:20'), ('them', 'Are you winning, son?', '20:04')],
          ev=[('type', 5.05, 5.36, 'Yes dad.'), ('send', 5.48, '20:04'), ('ticks', 5.56, 2), ('ticks', 5.64, 3), ('dots', 5.74, bt_(5)), ('in', bt_(5), 'are you coming home this year, son?', '20:04'), ('dots', 6.68, bt_(7)), ('in', bt_(7), 'i made your favourite food today ❤', '20:04'), ('type', 8.40, 8.62, 'yes'), ('del', 8.95, 9.10), ('type', 9.22, 10.18, 'cant make it. sorry dad'), ('send', bt_(13), '20:05'), ('ticks', bt_(13) + .12, 2), ('ticks', bt_(13) + .24, 3)], cam=[(CHAT, 1., 'card'), (5.9, 1.03, 'card'), (6.5, 1.12, 'last'), (8.2, 1.15, 'last'), (8.6, 1.13, 'write'), (10.2, 1.16, 'write'), (10.6, 1.15, 'last'), (11.10, 1.05, 'card')])
F = lambda z: ImageFont.truetype(HERE + '/../../tools/fonts/MontserratXB.ttf', int(z * W / 720))
WORDS = [(15.02 + SH, 16.86 + SH, 'YOU TOLD\nYOUR FATHER', 62, .78), (16.92 + SH, 17.92 + SH, "YOU'RE WINNING.", 66, .80), (DROP - .20, DROP + .46, 'YOU HAVE TO', 84, .80), (DROP + .50, DROP + .97, 'F**KING', 135, .80), (DROP + 1.0, WIN, 'WIN!', 225, .80), (DROP - 3 * B, DROP - 3 * B + .42, '3', 230, .17), (DROP - 2 * B, DROP - 2 * B + .42, '2', 230, .17), (DROP - B, DROP - .22, '1', 230, .17)]
SMALL = [(1.20, 2.27, 'just this\nonce.', 54, .165, .27)]   # his excuse, quiet, on the dark wall: a reason to stay before dad's text comes
LAY = {}
def words(im, t):
    """drawn once, big, then moved in parts of a pixel: in within .2 s with a small overshoot, slow growth, out in .08 s"""
    for a, b, s, z, y, *cx in WORDS + SMALL:
        cx = cx[0] if cx else .5
        if a <= t < b:
            if s not in LAY: f = F(z * 1.25); L = s.split('\n'); q = Image.new('RGBA', (int(W * 1.25), int((len(L) + .8) * z * 1.1 * 1.25 * W / 720)), (8, 8, 12, 0)); d = ImageDraw.Draw(q); [d.text((q.width / 2, (i + .9) * z * 1.1 * 1.25 * W / 720), l, font=f, fill=(255, 255, 255), stroke_width=int(max(5, z // 12) * 1.25 * W / 720), stroke_fill=(8, 8, 12), anchor='mm') for i, l in enumerate(L)]; LAY[s] = q.convert('RGBa')
            q = LAY[s]; u = min(1, (t - a + .012) / .20); k = 1 - (1 - u) ** 3 * .34 + .035 * math.sin(math.pi * u) + .05 * (t - a); al = min(1, (t - a + .034) / (.067 if s[0] != "j" else .22)) * min(1, (b - t) / (.08 if s[0] != "j" else .2)); k = k if s[0] != "j" else 1 + .02 * (t - a); g = 1.25 / k; cy = H * y; p = q.transform((W, H), Image.AFFINE, (g, 0, q.width / 2 - g * W * cx, 0, g, .9 * z * 1.1 * 1.25 * W / 720 - g * cy), Image.BICUBIC)
            if al < 1: p = Image.blend(Image.new('RGBa', p.size), p, max(0, al))
            im = ImageChops.add(ImageChops.multiply(im, Image.merge('RGB', [p.split()[3].point(lambda v: 255 - v)] * 3)), Image.merge('RGB', p.split()[:3]))
    return im
SM = lambda x: (lambda q: q * q * (3 - 2 * q))(min(1, max(0, x)))
def pan(im, z, cx=.5, cy=.5, rot=0):
    """zoom in parts of a pixel, so slow moves glide"""
    w, h = im.size; k = 1 if z < 1.02 else 1; g = 1 / z; x = min(max(0, cx * w - w * g / 2), w - w * g); y = min(max(0, cy * h - h * g / 2), h - h * g)
    if rot: im = im.rotate(rot, Image.BICUBIC, center=(cx * w, cy * h))
    return im.transform((W, H), Image.AFFINE, (g * w / W, 0, x, 0, g * h / H, y), Image.BICUBIC)
have = sorted(int(f[1:5]) for f in os.listdir(D) if len(f) == 9 and f[0] == 'f')
def ashgrey(im):
    """the warm light made the ash pink like meat: pale reddish parts go to a slightly warm grey, glowing cracks stay"""
    import scipy.ndimage as N
    a = np.asarray(im).astype(np.float32) / 255; r, g, b = a[..., 0], a[..., 1], a[..., 2]; mx = a.max(2); c = mx - a.min(2); sat = c / (mx + 1e-4)
    hue = np.where(mx == r, (g - b) / (c + 1e-4), 9) * 60; s = lambda x, p, q: np.clip((x - p) / (q - p), 0, 1)
    k = (1 - s(hue, 27, 36)) * (1 - s(sat, .52, .74)) * s(mx, .10, .2)
    glow = N.gaussian_filter(((r > .55) & (sat > .62) & (hue < 38)).astype(np.float32), 26); k = N.gaussian_filter(k * s(glow, .012, .05), .8)[..., None] * .82
    l = (a @ np.array([.35, .5, .15], np.float32))[..., None] * np.array([1.03, 1., .95], np.float32)
    return Image.fromarray((np.clip(a * (1 - k) + l * k, 0, 1) * 255 + .5).astype(np.uint8))
def load(n):
    im = Image.open(D + '/f%04d.png' % (n if n in HV else min(have, key=lambda q: (abs(q - n), q)))).convert('RGB')
    return ashgrey(im) if 7066 <= n <= 7112 else im
HV = set(have); isin = lambda n: n in HV
REF = Image.open(HERE + '/ref_flame.png')
def shoutlight(v):
    """the bathroom lamp dies on his words: a dip before each, black right before WIN!"""
    d = v - DROP; return float(np.interp(d, [-.24, -.16, -.04, 0, .20, .30, .38, .44, .49, .505, .72, .80, .86, .93, .995, 1.01, 1.22, 1.29, 1.36, 1.43, 1.505], [1, .45, .35, 1.0, .92, .55, .70, .22, .22, 1.0, .9, .5, .62, .03, .03, 1.0, .95, .60, .85, .72, 1.0])) if -.24 < d < 1.505 else 1.
KICKS = [(12.64, .07, 1), (13.62, .05, 1), (14.42, .07, 1)]   # bottle bursts, door, basin
def frame(v):
    """v = second of the reel"""
    return frame_(v) if v < CHAT else chat_(v) if v < DAD + EXT - 1e-6 else frame_(v - EXT)
def frame_(v):
    n_ = pic(v); im = load(n_)
    if 7000 <= n_ <= 7048: im = TK.flame_him(im, n_, REF)
    if im.width > 1.5 * W: im = im.resize((W, H), Image.LANCZOS)
    if v < DAD:
        w_ = getattr(frame_, 'w', v); ve = w_ - EXT   # w_ = second of the reel inside the chat, ve = the older clock its exit runs on
        if v > CHAT - .25: u = SM((v - CHAT + .25) / .60); im = pan(im, 1 + .55 * u + .03 * (v - CHAT), .5, .47); im = Image.eval(im.filter(ImageFilter.GaussianBlur(W / 60 * SM((v - CHAT) / .3))), lambda q, k=1 - .80 * SM((v - CHAT) / .45): int(q * k)) if v > CHAT else im
        im = im if im.size == (W, H) else im.resize((W, H), Image.LANCZOS)
        if v >= CHAT: im = CH.paint(im, w_)
        if v >= CHAT and ve > 8.0: u = (ve - 8.0) / (DAD - 8.0); im = pan(im, 2.2 ** (u ** 2.0), .5 + (.622 - .5) * SM(u * 1.6), .5 + (.456 - .5) * SM(u * 1.6), -2.2 * SM(u)); frame_.prev = im
    elif v < THROW:
        a = v - DAD + DADA; u = max(0, (a - 3.28) / .32); im = pan(im, 1 + 1.5 * u ** 2.2, .5 + .22 * min(1, u * 2), .5 - .15 * min(1, u * 2)); q = v - DAD
        if u > 0: im = Image.eval(im, lambda q_, k=1 - .75 * u ** 2: int(q_ * k))
        if q < .14: im = Image.blend(frame_.prev if getattr(frame_, 'prev', None) else chat_(DAD + EXT - 1 / FPS), im, min(1, (q + 1 / FPS) / .167))
    elif v < DASH: im = im.resize((W, H), Image.LANCZOS); q = v - THROW; im = Image.eval(im, lambda x, k=min(1, .35 + q / .16): int(x * k)) if q < .12 else im
    elif v < BATH: im = im.resize((W, H), Image.LANCZOS)
    elif v < WIN:
        k = float(np.interp(v - SH, [16.92, 17.4, 17.9, 18.9], [0, .06, .12, 0])); z, cx, cy = 1 + k, .5 - k * .25, .5 - k * .2
        if v >= DROP: u = min(v - q for q in (DROP, DROP + .505, DROP + 1.01) if v >= q - 1e-6); z = 1.05 + .07 * math.exp(-u * 9); a = (2.6 + 7 * math.exp(-u * 7)) / 360; cx, cy = .5 + a * math.sin(91 * v), .5 + a * .56 * math.cos(73 * v)
        im = pan(im, z, cx, cy)
    else:
        a = v - WIN; im = im.resize((W, H), Image.LANCZOS); f = .45 * math.exp(-a * 22); im = Image.eval(im, lambda q: int(q + (255 - q) * f)) if f > .02 else im; k = 1 - SM((a - .45) / .28); im = Image.eval(im, lambda q: int(q * k))
    if v >= BATH and v < WIN: k = 1 - .15 * SM((v - BATH - 1.9) / .7); im = Image.eval(im, lambda q: int(255 * (q / 255) ** (1 + (1 - k)) * k)) if k < .999 else im   # back to the teaser's darker mood
    for t_, z_, s_ in KICKS:
        u = v - t_
        if -1e-6 <= u < .5: im = im if im.size == (W, H) else im.resize((W, H), Image.LANCZOS); im = TK.split(TK.zoom(im, 1.012 + z_ * math.exp(-u * 9), dx=.008 * math.sin(90 * u) * math.exp(-u * 10), dy=.005 * math.cos(80 * u) * math.exp(-u * 10)), .010 * math.exp(-u * 14))
    k_ = shoutlight(v)
    if k_ < .995: im = TK.powercut(im, k_)
    return words(im, v)
def chat_(v):
    frame_.w = v
    try: return frame_(min(CHAT + (v - CHAT) * .6, DAD - .001))   # the room behind the phone keeps creeping
    finally: del frame_.w
def audio():
    N = int(CC.END * SR); o = np.zeros((N, 2)); T = np.arange(N) / SR; rg = np.random.default_rng(5); M = PK + '/media-cut-workbench-sounds-sfx-0.1.0/package/audio/'; G = PK + '/game-sound-effects-0.2.6/package/public/sounds/'; im = G + 'impact-sounds/'; SD = '/mnt/project-files/reels/did-you-eat/sound/'; RAW = '/mnt/project-files/reels/mirror-year/audio/raw/'
    def rd(p, ch=2): return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-f', 'f32le', '-ar', str(SR), '-ac', str(ch), '-'], capture_output=True, check=True).stdout, np.float32).reshape(-1, ch).astype(float)
    def add(x, t, g=1.): i = int(t * SR); x = x[:N - i]; o[i:i + len(x)] += (x if x.ndim > 1 else x[:, None]) * g
    def put(f, t, g, L=None): x = rd(f); x = x if L is None else x[:int(L * SR)]; x = np.tanh(x / max(1e-3, abs(x).max()) * 2.6) * g; q = min(len(x), int(.05 * SR)); x[-q:] *= np.linspace(1, 0, q)[:, None]; add(x, t)
    def band(lo, hi, tilt=0): Fq = np.fft.rfft(rg.standard_normal(N)); f = np.fft.rfftfreq(N, 1 / SR); x = np.fft.irfft(Fq / (1 + (lo / np.maximum(f, 1)) ** 4) / (1 + (f / hi) ** 4) * np.maximum(f, 20) ** tilt, N); return x / np.std(x)
    E = lambda *k: np.interp(T, [q[0] for q in k], [q[1] for q in k]); boom = lambda f0, f1, d, L: (lambda q: np.sin(2 * np.pi * np.cumsum(f0 + f1 * np.exp(-q * 12)) / SR) * np.exp(-q * d) * np.minimum(1, q * 200))(np.arange(int(L * SR)) / SR)
    # ---- opening (opening.py)
    fl = band(70, 520, -.5) * (.55 + .45 * np.clip(band(2, 9), -1, 1)); o += (fl * E((0, .30), (.09, 1), (.35, .5), (.6, .45), (1.3, .30), (1.56, .25), (1.62, 0)) * .13)[:, None] + np.stack([band(900, 5200, -.3) for _ in 'lr'], 1) * (E((0, .5), (.08, 1), (.4, .14), (1.56, .06), (1.62, 0)) * .05)[:, None]
    add(boom(38, 60, 5, 1.), 0, .5); put(G + 'interface-sounds/click_001.mp3', 0, .7); put(im + 'impactMetal_light_000.mp3', 0, .28); put(im + 'impactMetal_light_000.mp3', 1.60, .5); put(G + 'interface-sounds/click_003.mp3', 1.60, .5); put(M + '005-whoosh-slow.wav', .55, .24); put(im + 'impactPunch_heavy_000.mp3', 2.28, .22); put(im + 'impactPunch_heavy_000.mp3', 3.292, .22)
    for t in np.sort(rg.uniform(.33, 2.8, 260)):
        k = np.interp(t, [.33, .5, 1.3, 1.8, 2.8], [.5, 1, .8, .2, .10])
        if rg.random() < k: n = int(rg.uniform(.001, .006) * SR); add((rg.standard_normal(n) * np.exp(-np.linspace(0, 6, n)))[:, None] * [rg.uniform(.5, 1), rg.uniform(.5, 1)], t, rg.uniform(.05, .24) * k ** .5)
    o += (band(1100, 3600) * E((.38, 0), (.6, .5), (1.3, 1), (1.45, 0)) * .022)[:, None] + (band(350, 1900, -.3) * E((1.72, 0), (1.88, 1), (2.3, .5), (2.7, 0)) * .05)[:, None]
    put(im + 'impactGeneric_light_001.mp3', 2.98, .22); o += (band(120, 900, -.4) * E((3.28, 0), (3.70, 1), (3.735, 0)) ** 1.5 * .16)[:, None]; put(im + 'impactGlass_light_000.mp3', 3.735, .34); put(im + 'footstep_snow_002.mp3', 3.735, .30, L=.25)
    z = np.sin(2 * np.pi * 160 * T) + .5 * np.sin(2 * np.pi * 320 * T) + .25 * np.sin(2 * np.pi * 480 * T); o += (z * E((0, 0), (3.785, 0), (3.80, 1), (4.33, 1), (4.37, 0)) * .19)[:, None]; add(boom(34, 50, 4, 1.4), 3.797, .55); q = np.arange(int(1.1 * SR)) / SR; [add((np.sin(2 * np.pi * f * q) + .3 * np.sin(4 * np.pi * f * q)) * np.exp(-q * 6), t, .20) for f, t in ((1318.5, 3.815), (1760., 3.925))]
    # ---- chat, then dad
    put(M + '001-whoosh-fast.wav', 8.10, .32)
    da = lambda a: DAD + a - DADA
    [put(G + 'interface-sounds/click_00%d.mp3' % (1 + k % 3), da(t), .16, L=.06) for k, t in enumerate(list(np.arange(1.0, 1.75, .085)))]; put(M + '001-whoosh-fast.wav', da(1.95), .14)
    for t, g, up in ((1.18, .10, 1), (1.40, .13, 1), (1.66, .10, -1), (2.75, .09, 1)):
        n = int((.17 if up > 0 else .30) * SR); z = np.random.default_rng(int(t * 99)).normal(0, 1, n); z = z - np.convolve(z, np.ones(14) / 14, 'same') if up > 0 else np.convolve(z, np.ones(24) / 24, 'same') * 3; q = np.arange(n) / n; add(z * (q ** .8 * (1 - q) ** .35 if up > 0 else np.sin(math.pi * q) * (.6 + .4 * np.sin(2 * math.pi * 5 * q))), da(t), g)
    q = np.arange(int(.22 * SR)) / SR; add(np.sin(2 * np.pi * (700 + 1900 * q) * q) * np.exp(-q * 26), da(2.57), .42); put(im + 'impactGlass_light_000.mp3', da(2.57), .25)
    # ---- throw (throw.py)
    th = lambda t: THROW + t - THRA; o += (band(500, 2600, -.2) * E((th(.35), 0), (th(.72), 1), (th(.90), .2), (th(1.02), 1.6), (th(1.15), 0)) * .045)[:, None]; put(M + '001-whoosh-fast.wav', th(.92), .55); put(M + '005-whoosh-slow.wav', th(1.06), .30, L=.4)
    for k in range(5): put(M + '001-whoosh-fast.wav', th(1.09 + .06 * k), .07 + .03 * k, L=.09)
    put(M + '032-glass-break.wav', th(1.38), 1.); put(M + '031-glass-break.wav', th(1.40), .7); put(im + 'impactPunch_heavy_001.mp3', th(1.38), .7); add(boom(40, 70, 6, .9), th(1.38), .6)
    for t in (1.38, 1.44, 1.50, 1.56): n = int(.05 * SR); q = np.arange(n) / SR; add(np.sign(np.sin(2 * np.pi * 100 * q)) * rg.uniform(.2, 1, n), th(t), .13)
    # ---- dash (dash.py): steps where the feet land, the door, the cold hum
    da2 = lambda t: DASH + t; [put(im + 'footstep_wood_00%d.mp3' % (1 + 3 * (k % 2)), da2(t), g) for k, (t, g) in enumerate(((.10, .5), (.33, .55), (.59, .8), (.98, .7)))]; put(im + 'impactPunch_heavy_001.mp3', da2(.69), .75); put(SD + 'door.wav', da2(.70), .8); o += (band(90, 420, -.2) * E((da2(.68), 0), (da2(.74), 1), (15.2 + SH, .5), (17.6 + SH, .35), (DROP - .35, .2), (DROP - .33, 0)) * .020)[:, None]
    # ---- basin
    [put(im + 'footstep_concrete_00%d.mp3' % (1 + k % 2 * 3) if os.path.exists(im + 'footstep_concrete_004.mp3') else im + 'footstep_concrete_001.mp3', t, .6) for k, t in enumerate((14.02, 14.24))]; put(im + 'impactPunch_heavy_000.mp3', 14.46, .9); put(im + 'impactPlate_heavy_001.mp3', 14.46, .4)
    # he throws up (vomit.py): one recorded retch, cut to his two heaves, wet hits in the basin, a gasp, drops
    vm = lambda t: BATH + t; VS = rd(RAW + 'vomit_sfx.mp3', 1)[:, 0]; VS = VS / abs(VS).max()
    def bit(a, b, t, g, pit=1., drv=1.4):
        x = VS[int(a * SR):int(b * SR)].copy(); x = np.interp(np.arange(0, len(x) - 1, pit), np.arange(len(x)), x); q = int(.012 * SR); x[:q] *= np.linspace(0, 1, q); q = int(.09 * SR); x[-q:] *= np.linspace(1, 0, q); x = np.tanh(x / abs(x).max() * drv) * g; y = np.pad(x, (0, int(.5 * SR))); z = y.copy()
        for d, k in ((.013, .30), (.027, .24), (.049, .18), (.083, .12), (.13, .07)): q = int(d * SR); z[q:] += k * y[:-q]
        add(z, t, 1.)
    bit(.18, 1.05, vm(.80), .92, 1., 1.6); bit(.46, .98, vm(1.55), .62, 1.10, 1.4); bit(8.86, 9.32, vm(.60), .30, .92); bit(1.55, 1.85, vm(2.02), .22); bit(2.86, 3.12, vm(1.40), .20)
    OG = G + 'opengameart/'; put(OG + 'splash-2.mp3', vm(1.06), .42, L=.5); put(OG + 'squish-2.mp3', vm(1.08), .30, L=.4); put(OG + 'splash-4.mp3', vm(1.80), .30, L=.4); put(SD + 'splash.wav', vm(1.10), .30, L=.6); put(OG + 'breath-2.mp3', vm(2.10), .30, L=.9)
    [put(G + 'freesound/drip-%d.mp3' % k, vm(t), .30, L=.3) for k, t in ((1, 2.02), (3, 2.26), (2, 2.47))]
    for t in (15.6 + SH, 16.88 + SH, 18.3 + SH): q = np.arange(int(.12 * SR)) / SR; add(np.sin(2 * np.pi * (900 + 2600 * q) * q) * np.exp(-q * 45), t, .16)
    def voice(f, s, e, t, g, dr=1.6, wet=.55):
        x = rd(RAW + f, 1)[int(s * SR):int(e * SR), 0]; q = int(.01 * SR); x[:q] *= np.linspace(0, 1, q); x[-q:] *= np.linspace(1, 0, q); x = np.pad(np.tanh(x / abs(x).max() * dr) * g, (0, SR)); y = x.copy()
        for d, k in ((.021, .28), (.037, .22), (.061, .17), (.093, .12), (.14, .08), (.21, .05)): q = int(d * SR); y[q:] += k * wet * x[:-q]
        add(y, t, .9)
    c3 = rd(RAW + 'count_321.mp3', 1)[:, 0]; rng = np.random.default_rng(5)
    for k, (s, e) in ((3, (.08, .66)), (2, (1.08, 1.66)), (1, (1.92, 2.55))):
        for j in range(14):
            x = c3[int(s * SR):int(e * SR)]; p = rng.uniform(.80, 1.45); x = np.interp(np.arange(0, len(x) - 1, p), np.arange(len(x)), x); x = np.convolve(x, np.ones(26) / 26, 'same'); x = x / abs(x).max() * .15 * (1.25 - .15 * k); t = DROP - k * B - .03 + rng.uniform(0, .07); pn = rng.uniform(.25, .75)
            for d, g in ((0, 1), (.09, .4), (.19, .22)): add(np.stack([x * (1 - pn), x * pn], 1) * 2 * g, t + d)
    for k, g in ((3, .6), (2, .75), (1, .9)): q = np.arange(SR) / SR; add(np.tanh(1.8 * np.sin(2 * np.pi * np.cumsum(52 + 70 * np.exp(-q * 28)) / SR) * np.exp(-q * 5)), DROP - k * B, g * .8)
    X = lambda t: t - 18.2 + DROP; o[int(X(17.86) * SR):int(X(18.185) * SR)] *= 0
    for k, t in enumerate((18.2, 18.705, 19.21)): put(im + 'impactPunch_heavy_00%d.mp3' % k, X(t), .9); put(im + 'impactGlass_heavy_00%d.mp3' % k, X(t), .5 + .15 * k); put(G + 'sci-fi-sounds/lowFrequency_explosion_000.mp3', X(t), .35, L=.5)
    put(M + '032-glass-break.wav', WIN, 1.); put(M + '031-glass-break.wav', WIN + .02, .7); put(im + 'impactGlass_heavy_004.mp3', WIN, .8); put(im + 'impactPunch_heavy_003.mp3', WIN, 1.)
    voice('v3_hurt.mp3', .20, 2.05, 15.02 + SH, .95); voice('v3_hurt.mp3', 2.40, 3.45, 16.92 + SH, .95); voice('v3_hurt.mp3', 4.36, 4.92, X(17.42), .40, 1.5, .4)
    X_ = rd(RAW + 'v3_haveto_b.mp3', 1)[:, 0]
    def cut(s_, e_, dr): x = X_[int(s_ * SR):int(e_ * SR)].copy(); q = int(.008 * SR); x[:q] *= np.linspace(0, 1, q); q = int(.06 * SR); x[-q:] *= np.linspace(1, 0, q); return np.tanh(x / np.percentile(abs(x), 99) * dr)
    fast = lambda x, k: np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-af', 'atempo=%.3f' % k, '-f', 'f32le', '-'], input=x.astype(np.float32).tobytes(), capture_output=True, check=True).stdout, np.float32).astype(float)
    def lay(x, t, gl, gr):
        y = np.pad(x, (0, int(.9 * SR))); z = y.copy()
        for d, k in ((.023, .22), (.041, .18), (.083, .13), (.17, .11), (.31, .07), (.47, .04)): q = int(d * SR); z[q:] += k * y[:-q]
        add(np.stack([z * gl, z * gr], 1), t)
    for k, t in enumerate((18.2, 18.705, 19.21)):
        i = int(X(t) * SR); n = int(.42 * SR); o[i + int(.05 * SR):i + n] *= .45; m_ = cut(*((4.89, 5.84), (6.165, 6.77), (10.52, 11.38))[k], 2.6); w_ = cut(*((8.84, 9.72), (9.95, 10.52), (6.83, 7.46))[k], 2.0)
        if k == 0: m_, w_ = fast(m_, 1.30), fast(w_, 1.30); t -= .18
        if k == 2: t -= .06
        a_ = 1.0 + .12 * k; lay(m_, X(t) - .02, a_, a_); lay(w_, X(t) - .005, .40 * a_, .12 * a_); lay(np.interp(np.arange(0, len(w_) - 1, .97), np.arange(len(w_)), w_), X(t) + .006, .12 * a_, .40 * a_); lay(np.interp(np.arange(0, len(m_) - 1, .62), np.arange(len(m_)), m_)[:int(.62 * SR)], X(t) - .015, .30 * a_, .30 * a_)
    # ---- the lamp dies on his words
    for a_, b_, g_ in ((-.24, -.02, .10), (.28, .49, .10), (.78, .92, .11), (1.24, 1.44, .08)):
        n = int((b_ - a_) * SR); q = np.arange(n) / SR; z = np.sign(np.sin(2 * np.pi * 100 * q)) * (.5 + .5 * np.sign(np.sin(2 * np.pi * 23 * q + 3 * np.sin(31 * q)))) + .5 * rg.standard_normal(n) * (np.sin(2 * np.pi * 100 * q) > .6); add(z * np.minimum(1, q * 90) * np.minimum(1, (q[-1] - q) * 90), DROP + a_, g_)
    for a_ in (0, .505, .93, 1.01): put(G + 'interface-sounds/click_003.mp3', DROP + a_ - .01, .34, L=.08)
    # ---- song: muffled in his head, opens when the camera shows the room, on dad's text, and on the drop
    cu, ex = int(5.0 * SR), int(EXT * SR); q = int(.3 * SR); tail = o[cu:cu + q] * np.linspace(1, 0, q)[:, None]; head = o[cu:].copy(); head[:q] *= np.linspace(0, 1, q)[:, None]; o = np.concatenate([o[:cu], np.zeros((ex, 2)), head]); o[cu:cu + q] += tail; N += ex; TR = np.arange(N) / SR; T = np.where(TR < 5, TR, np.where(TR < 5 + EXT, 5, TR - EXT)); E = lambda *k: np.interp(T, [q[0] for q in k], [q[1] for q in k])   # T = the older second for every sample of the reel
    c = chat_sound(CH, DAD + EXT, SR); c = c if c.ndim > 1 else c[:, None]; i = min(len(c), int((DAD + EXT) * SR)); o[:i] += c[:i] * 1.3
    s = rd('/mnt/project-files/reels/did-you-eat/ref/song.mp3')[int((35.13 - DROP - EXT) * SR):][:N].copy(); f = np.fft.rfftfreq(N, 1 / SR); lo = np.fft.irfft(np.fft.rfft(s, axis=0) / (1 + (f / 420) ** 4)[:, None], N, axis=0)
    op = E((0, 0), (.6, 0), (1.27, 1), (2.90, 1), (3.02, .1), (3.73, .1), (3.80, 1), (th(1.36), 1), (th(1.40), 0), (DASH, 0), (da2(.70), 0), (da2(.76), 1), (CC.END, 1))[:, None]; s = lo * (1 - op) + s * op
    X2 = [0, .6, 1.27, 2.90, 3.02, 3.73, 3.80, 8.2, DAD + .1, th(.7), th(1.36), th(1.40), DASH, da2(.69), da2(.76), 14.45, 14.75, 16.0, 15.02 + SH, 17.9 + SH, X(17.84), X(17.87), X(18.19), X(18.2), X(19.70), X(19.72), CC.END]; Y2 = [.34, .36, .46, .42, .26, .26, .46, .36, .38, .42, .50, .10, .20, .30, .48, .40, .20, .20, .15, .14, .10, 0, 0, .40, .45, 0, 0]
    o += s * np.interp(T, X2, Y2)[:, None]; o *= E((0, 1.5), (8, 1.4), (11, 1.2), (12.9, 1.1), (CC.END, 1.0))[:, None]; o = np.tanh(o * .95) * .70; k = int(.12 * SR); n = int((SHORT + EXT) * SR); o = o[:n]; o[-k:] *= np.linspace(1, 0, k)[:, None]; return o
if __name__ == '__main__':
    if os.environ.get('MY_SND'): a = audio(); a.astype(np.float32).tofile(OUT + '.f32'); subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', OUT + '.f32', OUT]); os.remove(OUT + '.f32'); print('per second', [round(20 * math.log10(np.sqrt((a[i:i + SR] ** 2).mean()) + 1e-6)) for i in range(0, len(a), SR)], 'peak', round(float(abs(a).max()), 2)); sys.exit()
    I0, I1 = [int(q) for q in sys.argv[3].split(',')]; I1 = min(I1, int(SHORT * FPS)); p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '%dx%d' % (W, H), '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-crf', '15', '-preset', 'medium', '-pix_fmt', 'yuv420p', OUT], stdin=subprocess.PIPE)
    for i in range(I0, I1): p.stdin.write(frame(i / FPS + 1e-9).convert('RGB').tobytes())
    p.stdin.close(); p.wait()
