"""A messenger that is ALIVE, held up in front of the picture (2026-12-25, person: "the chat must look very realistic, last time it had no animation and felt like a still").
Everything is a pure function of the time, so any frame can be rendered on its own. Pillow + numpy only.

    from live_chat import Chat
    CH = Chat(name='Mom', heart=True, pic='mom.png', status='online', show=(3.0, 5.4),
              old=[('them', 'ARE YOU OK?', '23:40')],
              ev=[('type', 3.2, 3.6, 'I fell'), ('del', 3.9, 4.1), ('type', 4.2, 4.8, 'ALL GOOD, MOM.'), ('send', 4.9, '23:41'), ('ticks', 5.0, 2), ('ticks', 5.2, 3)])
    caps=[('CHAT', CH, t)]            # in upd(): the last thing drawn, never blurred by the edit look
    python3 live_chat.py demo.mp4     # a film of every feature;  CH.sounds() + chat_sound(CH, dur) = its clicks and pops

events, all in seconds:  ('type', t0, t1, text) letter by letter, uneven like a thumb   ('del', t0, t1[, what stays]) backspace   ('send', t, clock) the bar text becomes a bubble
  ('ticks', t, n) last own message: 1 grey, 2 grey, 3 blue (a small clock shows until the first tick)   ('dots', t0, t1) the other one is typing   ('in', t, text, clock) their bubble   ('pic', t, file, clock) he sends a photo
  ('status', t, text)   ('keys', t, 0/1) keyboard down / up   ('day', t, text) grey chip   ('note', t, title, text) banner from the top; text may hold {n}, then add (from, to, seconds): it counts up
cam=[(t, zoom, where)] camera on the phone, where = 'card' 'write' 'bar' 'status' 'last' 'ticks' 'note' or (x, y) in card units.   look=[(t, 0..1)] 1 = only the head with name and last seen is in focus, the messages sink into the dark (for the one line that must be read).
  READ IT AT ONCE (person's reel, 25 Dec: small text on a big dark screen was too weak): show the whole phone for a third of a second, then (t, 1.35, 'write') = last bubble, message bar and upper keys edge to edge; a short text ('I fell') bears 1.9 on 'bar'; one small bubble 2 on 'last'.   wet=0-1 raindrops on the glass   blood=t a red thumb print stays on the send key from t on.
rise=False: the phone does not fly in from below, it opens and goes in place within .13 s (no flight). For a camera that dives into a phone lying in the scene: end the dive at the size of the card (width 910 of 1080 at size 1) and give Chat the H of that phone.
still=t: from here nothing on the phone moves any more except the slow push (the silence after a message that nobody reads)."""
import math, os, random, sys
from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); FONTS = os.path.join(HERE, 'fonts'); REG, SEMI = (os.path.join(FONTS, n) for n in ('Inter-Regular.otf', 'Inter-SemiBold.otf'))
BG, DOODLE, TOP, OUT, IN, TXT, META, GREEN, BLUE = (11, 20, 26), (24, 35, 42), (31, 44, 52), (0, 96, 78), (38, 52, 61), (238, 242, 244), (142, 158, 168), (0, 176, 136), (83, 195, 245)
KBG, KEY, KEY2, HOT = (24, 28, 32), (54, 60, 66), (38, 43, 48), (96, 104, 112)
SW, SBAR, HEAD, PAD, BEZ, KBH = 880, 58, 122, 20, 15, 452      # screen width, status bar, header, margin, frame of the phone, keyboard height
PW, LH, FS, UP = 600, 66, 52, .42          # width of a photo, line height and size of a message (the smallest that reads on a phone at arm's length), seconds a photo takes to go out
HEART = [(16 * math.sin(k / 24 * math.pi) ** 3, -(13 * math.cos(k / 24 * math.pi) - 5 * math.cos(k / 12 * math.pi) - 2 * math.cos(k / 8 * math.pi) - math.cos(k / 6 * math.pi))) for k in range(48)]
ROWS = ('qwertyuiop', 'asdfghjkl', 'zxcvbnm')
sat = lambda x: 0. if x < 0 else 1. if x > 1 else x
ease = lambda x: (lambda q: q * q * (3 - 2 * q))(sat(x))
out3 = lambda x: 1 - (1 - sat(x)) ** 3
def back(x, k=1.9): x = sat(x) - 1; return 1 + (k + 1) * x ** 3 + k * x * x      # shoots a little past 1 and settles

class Chat:
    def __init__(s, name='Mom', heart=True, pic=None, status='online', clock='23:41', batt=.31, old=(), ev=(), show=(0, 1e9), keys=True, H=1500, at=(540, 880), size=1., tilt=-1.6, dim=.62, blur=9, wet=0., blood=None, cam=(), look=(), still=1e9, seed=1, rise=True):
        s.look = sorted(look); s.__dict__.update(name=name, heart=heart, pic=pic, status=status, clock=clock, batt=batt, show=show, H=H, at=at, size=size, tilt=tilt, dim=dim, blur=blur, wet=wet, blood=blood, still=still, seed=seed, rise=rise)
        s.cam = sorted(cam, key=lambda q: q[0]); s.ev = sorted(ev, key=lambda q: q[1]); s.C = {}; s.T = None
        s.kb = [(-1e9, 1. if keys else 0.)] + [(e[1], float(e[2])) for e in s.ev if e[0] == 'keys']; s.st = [(-1e9, status)] + [(e[1], e[2]) for e in s.ev if e[0] == 'status']; s.notes = [e for e in s.ev if e[0] == 'note']; s.press = []; s.bars = [(-1e9, '')]; s.items = []
        for m in old: s.items.append(dict(who='me' if m[0] == 'pic' else m[0], text='' if m[0] == 'pic' else m[1], pic=m[1] if m[0] == 'pic' else None, clock=m[2] if len(m) > 2 else '', born=-1e9, end=1e9, ticks=[(-1e9, m[3] if len(m) > 3 else 3)]))
        for e in s.ev:
            k, now = e[0], s.bars[-1][1]
            if k == 'type':   # uneven like a real thumb: a breath before a new word, double letters fast
                rn = random.Random('%s%s' % (e[3], seed)); add = e[3]; w = [rn.uniform(.7, 1.35) * (1.45 if i and add[i - 1] == ' ' else .62 if i and add[i - 1] == add[i] else 1) for i in range(len(add))]; tot = sum(w[1:]) or 1; q = 0
                for i, ch in enumerate(add): q += w[i] if i else 0; tk = e[1] + (e[2] - e[1]) * q / tot; s.bars.append((tk, now + add[:i + 1])); s.press.append((tk, ch))
            elif k == 'del':
                left = e[3] if len(e) > 3 else ''; n = len(now) - len(left); assert now.startswith(left), 'del: %r does not start with %r' % (now, left)
                for i in range(n): tk = e[1] + (e[2] - e[1]) * (i / max(1, n - 1)) ** .8; s.bars.append((tk, now[:len(now) - i - 1])); s.press.append((tk, 'DEL'))
            elif k == 'send':
                assert now, 'send at %.2f with an empty message bar' % e[1]
                s.items.append(dict(who='me', text=now, clock=e[2] if len(e) > 2 else clock, born=e[1], end=1e9, ticks=[(e[1], 0)])); s.bars.append((e[1], '')); s.press.append((e[1], 'SEND'))
            elif k == 'ticks': [m for m in s.items if m['who'] == 'me' and m['born'] <= e[1]][-1]['ticks'].append((e[1], e[2]))
            elif k == 'pic': s.items.append(dict(who='me', text='', pic=e[2], clock=e[3] if len(e) > 3 else clock, born=e[1], end=1e9, ticks=[(e[1], 0)]))
            elif k == 'in': s.items.append(dict(who='them', text=e[2], clock=e[3] if len(e) > 3 else clock, born=e[1], end=1e9, ticks=[]))
            elif k == 'dots': s.items.append(dict(who='dots', text='', clock='', born=e[1], end=e[2], ticks=[]))
            elif k == 'day': s.items.append(dict(who='day', text=e[2], clock='', born=e[1], end=1e9, ticks=[]))
        s.zmax = max([1.] + [q[1] for q in s.cam])
    # ---------- drawing tools: everything is drawn once at double size, made small, and kept ----------
    def font(s, f, z): return s.C.setdefault((f, z), None) or s.C.__setitem__((f, z), ImageFont.truetype(f, max(4, round(z * s.T * 2)))) or s.C[(f, z)]
    def wide(s, tx, f=REG, z=FS): return s.font(f, z).getlength(tx.replace('❤', '')) / s.T / 2 + tx.count('❤') * z * 1.05
    def sprite(s, key, w, h, fn):
        if key not in s.C:
            k = s.T * 2; W, H = max(1, round(w * s.T)), max(1, round(h * s.T)); im = Image.new('RGBA', (W * 2, H * 2), (0, 0, 0, 0)); fn(im, ImageDraw.Draw(im), k); s.C[key] = im.convert('RGBa').resize((W, H), Image.BOX).convert('RGBA')
        return s.C[key]
    def text(s, d, k, x, y, tx, f, z, col, anchor='ls'):
        """one line, hearts in the text are drawn (no emoji font needed)"""
        for i, part in enumerate(tx.split('❤')):
            if i: d.polygon([((x + z * .53 + a * z * .029) * k, (y - z * .33 + b * z * .029) * k) for a, b in HEART], fill=(255, 56, 80)); x += z * 1.05
            d.text((x * k, y * k), part, font=s.font(f, z), fill=col, anchor=anchor); x += s.font(f, z).getlength(part) / k
        return x
    def wrap(s, tx, z, w):
        L = ['']
        for word in tx.split(' '):
            n = (L[-1] + ' ' + word) if L[-1] else word
            if s.wide(n, REG, z) > w and L[-1]: L.append(word)
            else: L[-1] = n
        return L
    def put(s, im, sp, x, y, a=1., z=1., ox=0., oy=0.):
        """sprite at x, y (card units), scaled around ox, oy (0-1 of the sprite)"""
        if a <= 0: return
        w, h = sp.size
        if abs(z - 1) > .002: n = (max(1, round(w * z)), max(1, round(h * z))); x += (w - n[0]) * ox / s.T; y += (h - n[1]) * oy / s.T; sp = sp.resize(n, Image.BICUBIC)
        if a < 1: sp = sp.copy(); sp.putalpha(sp.getchannel('A').point(lambda v: int(v * a)))
        im.alpha_composite(sp, *s.clip(im, sp, round(x * s.T), round(y * s.T))) if s.seen(im, sp, round(x * s.T), round(y * s.T)) else None
    seen = staticmethod(lambda im, sp, x, y: x < im.width and y < im.height and x + sp.width > 0 and y + sp.height > 0)
    clip = staticmethod(lambda im, sp, x, y: ((max(0, x), max(0, y)), (max(0, -x), max(0, -y))))
    # ---------- parts ----------
    def shape(s, m):
        """size of a bubble and its lines: the clock sits behind the last word if there is room, like in the app"""
        if 'L' in m: return m['w'], m['h'], m['L']
        if m['who'] == 'dots': m.update(w=164, h=92, L=[])
        elif m.get('pic'): w, h = Image.open(m['pic']).size; m.update(w=PW, h=round((PW - 14) * h / w) + 14, L=[])
        elif m['who'] == 'day': m.update(w=s.wide(m['text'], REG, 30) + 56, h=58, L=[m['text']])
        else:
            L = s.wrap(m['text'], FS, SW * .80 - 56); tail = s.wide(m['clock'], REG, 29) + (58 if m['who'] == 'me' else 0) + 22; w = max(s.wide(l) for l in L); last = s.wide(L[-1]) + tail; more = 0
            if last > SW * .80 - 56: more = 34
            m.update(L=L, w=max(w, 0 if more else last, tail) + 52, h=len(L) * LH + 26 + more)
        return m['w'], m['h'], m['L']
    def bubble(s, m, tailed):
        w, h, L = s.shape(m); me = m['who'] == 'me'; col = OUT if me else IN
        def fn(im, d, k):
            x0, x1, r = 14 * k, (14 + w) * k, 27 * k; sh = Image.new('L', im.size, 0); ImageDraw.Draw(sh).rounded_rectangle((x0, 5 * k, x1, (h + 4) * k), r, fill=120); im.paste((0, 0, 0, 255), (0, 0), sh.filter(ImageFilter.GaussianBlur(3 * k))); im.putalpha(sh.filter(ImageFilter.GaussianBlur(3 * k)))
            d.rounded_rectangle((x0, 0, x1, h * k), r, fill=col)
            if tailed: d.polygon([(x1 - 34 * k, 0), (x1 + 13 * k, 0), (x1 - 1 * k, 24 * k), (x1 - 3 * k, 34 * k), (x1 - 34 * k, 34 * k)] if me else [(x0 + 34 * k, 0), (x0 - 13 * k, 0), (x0 + 1 * k, 24 * k), (x0 + 3 * k, 34 * k), (x0 + 34 * k, 34 * k)], fill=col)
            if m.get('pic'):   # the photo fills the bubble, the clock and the ticks lie on its dark lower edge
                b = 7 * k; q = Image.open(m['pic']).convert('RGB').resize((round(w * k - 2 * b), round(h * k - 2 * b)), Image.LANCZOS); sh = Image.linear_gradient('L').resize(q.size).point(lambda v: max(0, int((v - 176) * 1.9))); q.paste((0, 0, 0), (0, 0), sh); M = Image.new('L', q.size, 0); ImageDraw.Draw(M).rounded_rectangle((0, 0, q.width - 1, q.height - 1), 21 * k, fill=255); im.paste(q, (round(x0 + b), round(b)), M)
            for i, l in enumerate(L): s.text(d, k, 14 + 26, 13 + LH * i + 50, l, REG, FS, TXT)
            if m['clock']: d.text(((14 + w - 20 - (58 if me else 0)) * k, (h - 16) * k), m['clock'], font=s.font(REG, 29), fill=(236, 240, 240) if m.get('pic') else (158, 202, 190) if me else META, anchor='rs')
        return s.sprite(('b', id(m), tailed), w + 28, h + 14, fn)
    def tick(s, n):
        def fn(im, d, k):
            c = BLUE if n == 3 else (172, 206, 198); w = round(3.6 * k)
            if n == 0: d.ellipse((11 * k, 5 * k, 33 * k, 27 * k), outline=c, width=round(2.8 * k)); d.line([(22 * k, 10 * k), (22 * k, 17 * k), (27 * k, 19 * k)], fill=c, width=round(2.6 * k)); return
            for o in ((0, 11) if n > 1 else (6,)): d.line([((3 + o) * k, 17 * k), ((11 + o) * k, 25 * k), ((28 + o) * k, 6 * k)], fill=c, width=w, joint='curve')
        return s.sprite(('t', n), 44, 32, fn)
    def wall(s):
        """dark wallpaper with faint little drawings, ours"""
        def fn(im, d, k):
            im.paste(BG + (255,), (0, 0) + im.size); rn = random.Random(5); w = round(2.6 * k)
            for j in range(-1, int(s.H / 92) + 1):
                for i in range(-1, 10):
                    x, y, a, n = (i * 98 + (j % 2) * 49 + rn.uniform(-12, 12)) * k, (j * 92 + 40 + rn.uniform(-12, 12)) * k, rn.uniform(-.5, .5), rn.randrange(7); q = lambda P, z=1.: [(x + (u * math.cos(a) - v * math.sin(a)) * z * k, y + (u * math.sin(a) + v * math.cos(a)) * z * k) for u, v in P]; ln = lambda P: d.line(q(P), fill=DOODLE, width=w, joint='curve'); ci = lambda u, v, r: ln([(u + r * math.cos(t / 9 * math.pi), v + r * math.sin(t / 9 * math.pi)) for t in range(19)])
                    if n == 0: ln([(u * 1.25, v * 1.25) for u, v in HEART + HEART[:1]])
                    elif n == 1: ln([(-22, -14), (22, -14), (22, 12), (-4, 12), (-14, 22), (-14, 12), (-22, 12), (-22, -14)])
                    elif n == 2: ci(0, 0, 19); ci(-7, -5, 1.5); ci(7, -5, 1.5); ln([(-9, 6), (-4, 11), (4, 11), (9, 6)])
                    elif n == 3: ln([(-16, -12), (12, -12), (10, 16), (-13, 16), (-16, -12)]); ln([(12, -6), (21, -4), (19, 8), (11, 8)])
                    elif n == 4: ln([(-22, 2), (22, -18), (6, 20), (-2, 6), (-22, 2)]); ln([(-2, 6), (22, -18)])
                    elif n == 5: ln([(-20, 0), (0, -20), (20, 0)]); ln([(-14, -4), (-14, 18), (14, 18), (14, -4)])
                    else: ci(-9, 13, 6); ln([(-3, 13), (-3, -18), (15, -22), (15, 8)]); ci(9, 8, 6)
        return s.sprite('wall', SW, s.H, fn)
    def head(s):
        def fn(im, d, k):
            P = lambda *a: [q * k for q in a]; d.rectangle((0, 0) + im.size, fill=TOP); d.text((38 * k, 41 * k), s.clock, font=s.font(SEMI, 32), fill=TXT, anchor='ls')
            for i in range(4): d.rounded_rectangle(P(SW - 196 + i * 11, 38 - 7 * i - 6, SW - 189 + i * 11, 41), 2 * k, fill=TXT)
            for r in (22, 14.5, 7): d.arc(P(SW - 122 - r, 40 - r, SW - 122 + r, 40 + r), 225, 315, fill=TXT, width=round(4.4 * k))
            d.rounded_rectangle(P(SW - 88, 18, SW - 40, 41), 6 * k, outline=(170, 180, 186), width=round(2.4 * k)); d.rounded_rectangle(P(SW - 84, 22, SW - 84 + 40 * s.batt, 37), 3 * k, fill=(240, 74, 60) if s.batt < .2 else TXT); d.rounded_rectangle(P(SW - 37, 25, SW - 33, 34), 2 * k, fill=(170, 180, 186))
            y = SBAR + 58; d.line(P(48, y - 17, 30, y, 48, y + 17), fill=TXT, width=round(5 * k), joint='curve'); d.line(P(31, y, 62, y), fill=TXT, width=round(5 * k)); r = 43; cx = 122; m = Image.new('L', im.size, 0); ImageDraw.Draw(m).ellipse(P(cx - r, y - r, cx + r, y + r), fill=255)
            if s.pic: pc = (s.pic if isinstance(s.pic, Image.Image) else Image.open(s.pic)).convert('RGB').resize((round(2 * r * k),) * 2, Image.LANCZOS); q = Image.new('RGB', im.size); q.paste(pc, (round((cx - r) * k), round((y - r) * k))); im.paste(q, (0, 0), m)
            else: d.ellipse(P(cx - r, y - r, cx + r, y + r), fill=(96, 112, 122)); d.ellipse(P(cx - 16, y - 24, cx + 16, y + 8), fill=(206, 214, 218)); d.pieslice(P(cx - 29, y + 12, cx + 29, y + 66), 180, 360, fill=(206, 214, 218))
            s.text(d, k, 186, y - 3, s.name + (' ❤' if s.heart else ''), SEMI, 47, TXT); w = round(4.6 * k)
            x = SW - 226; d.rounded_rectangle(P(x - 26, y - 17, x + 10, y + 17), 8 * k, outline=TXT, width=w); d.polygon(P(x + 14, y - 4, x + 28, y - 14, x + 28, y + 14, x + 14, y + 4), fill=TXT)
            x = SW - 128; d.arc(P(x - 30, y - 44, x + 40, y + 26), 92, 178, fill=TXT, width=round(9 * k)); [d.ellipse(P(x + a - 8, y + b - 8, x + a + 8, y + b + 8), fill=TXT) for a, b in ((-24, -13), (9, 20))]
            [d.ellipse(P(SW - 48 - 4.5, y + q - 4.5, SW - 48 + 4.5, y + q + 4.5), fill=TXT) for q in (-15, 0, 15)]
        return s.sprite('head', SW, SBAR + HEAD, fn)
    def keypos(s, ch):
        """middle and width of a key, from the top of the keyboard"""
        kw, g, hh, r0 = 76, 11, 88, 22
        for j, row in enumerate(ROWS):
            if ch.lower() in row and len(ch) == 1: n = len(row); return SW / 2 + (row.index(ch.lower()) - (n - 1) / 2) * (kw + g), r0 + 42 + j * 100, kw, hh
        y = r0 + 342; return {'DEL': (SW - 66, r0 + 242, 108, hh), 'SHIFT': (66, r0 + 242, 108, hh), '123': (66, y, 108, hh), ',': (169, y, kw, hh), ' ': (SW / 2 - 2, y, 440, hh), '.': (SW - 169, y, kw, hh), 'ENTER': (SW - 66, y, 108, hh)}.get({'?': '.', '!': '.'}.get(ch, ch), (SW - 169, y, kw, hh))
    def board(s, up, hot=None):
        def fn(im, d, k):
            P = lambda *a: [q * k for q in a]; d.rectangle((0, 0) + im.size, fill=KBG); d.line(P(0, 0, SW, 0), fill=(44, 50, 55), width=round(2 * k))
            for ch in list(''.join(ROWS)) + ['DEL', 'SHIFT', '123', ',', ' ', '.', 'ENTER']:
                x, y, w, h = s.keypos(ch); c = GREEN if ch == 'ENTER' else KEY2 if ch in ('DEL', 'SHIFT', '123', ',', '.') else KEY; c = HOT if ch == hot else (70, 84, 96) if ch == 'SHIFT' and up else c; d.rounded_rectangle(P(x - w / 2, y - h / 2 + 3, x + w / 2, y + h / 2 + 3), 13 * k, fill=(12, 14, 17)); d.rounded_rectangle(P(x - w / 2, y - h / 2, x + w / 2, y + h / 2), 13 * k, fill=c); L = lambda *a: d.line(P(*a), fill=TXT, width=round(4 * k), joint='curve')
                if len(ch) == 1 and ch != ' ': d.text((x * k, (y + 14) * k), ch.upper() if up else ch, font=s.font(REG, 42), fill=TXT, anchor='ms')
                elif ch == '123': d.text((x * k, (y + 11) * k), '?123', font=s.font(REG, 31), fill=TXT, anchor='ms')
                elif ch == 'DEL': L(x - 26, y, x - 10, y - 17, x + 24, y - 17, x + 24, y + 17, x - 10, y + 17, x - 26, y, x - 10, y - 17); L(x - 3, y - 7, x + 11, y + 7); L(x - 3, y + 7, x + 11, y - 7)
                elif ch == 'SHIFT': d.polygon(P(x, y - 21, x + 21, y + 2, x + 9, y + 2, x + 9, y + 19, x - 9, y + 19, x - 9, y + 2, x - 21, y + 2), fill=TXT if up else None, outline=TXT, width=round(3.6 * k))
                elif ch == 'ENTER': L(x + 20, y - 14, x + 20, y + 4, x - 20, y + 4); L(x - 9, y - 7, x - 20, y + 4, x - 9, y + 15)
            d.rounded_rectangle(P(SW / 2 - 120, KBH - 16, SW / 2 + 120, KBH - 9), 4 * k, fill=(150, 158, 164))
        return s.sprite(('kb', up, hot), SW, KBH, fn)
    def balloon(s, ch):
        def fn(im, d, k): d.rounded_rectangle((6 * k, 8 * k, 110 * k, 126 * k), 22 * k, fill=(10, 12, 14, 150)); d.rounded_rectangle((6 * k, 2 * k, 110 * k, 120 * k), 22 * k, fill=(84, 92, 100)); d.text((58 * k, 84 * k), ch, font=s.font(REG, 66), fill=(255, 255, 255), anchor='ms')
        return s.sprite(('bal', ch), 116, 130, fn)
    def barbg(s, h):
        def fn(im, d, k):
            P = lambda *a: [q * k for q in a]; d.rounded_rectangle(P(0, 0, SW - 128, h), 44 * k, fill=TOP); y = h - 44; c = META; x = 46; w = round(4 * k); d.ellipse(P(x - 21, y - 21, x + 21, y + 21), outline=c, width=w); d.arc(P(x - 11, y - 9, x + 11, y + 12), 20, 160, fill=c, width=w); [d.ellipse(P(x + q - 3, y - 9, x + q + 3, y - 3), fill=c) for q in (-8, 8)]
        return s.sprite(('bar', h), SW - 128, h, fn)
    def sendkey(s, plane):
        def fn(im, d, k):
            P = lambda *a: [q * k for q in a]; d.ellipse(P(1, 1, 93, 93), fill=GREEN); w = (255, 255, 255); d.polygon(P(30, 27, 71, 47, 30, 67, 34, 50, 54, 47, 34, 44), fill=w) if plane else (d.rounded_rectangle(P(39, 23, 55, 53), 8 * k, fill=w), d.arc(P(31, 30, 63, 62), 10, 170, fill=w, width=round(4 * k)), d.line(P(47, 61, 47, 71), fill=w, width=round(4 * k)))
        return s.sprite(('send', plane), 94, 94, fn)
    def banner(s, e, tx):
        def fn(im, d, k):
            P = lambda *a: [q * k for q in a]; d.rounded_rectangle(P(0, 0, SW - 32, 158), 36 * k, fill=(50, 60, 68)); d.rounded_rectangle(P(2, 2, SW - 34, 156), 34 * k, fill=(42, 52, 60)); d.ellipse(P(28, 32, 122, 126), fill=(226, 54, 52)); w = round(12 * k); d.arc(P(47, 66, 103, 122), 205, 335, fill=(255, 255, 255), width=w); d.line(P(57, 58, 75, 72, 95, 52), fill=(255, 255, 255), width=round(6 * k), joint='curve'); d.line(P(57, 70, 57, 58, 69, 58), fill=(255, 255, 255), width=round(6 * k), joint='curve')
            d.text((150 * k, 66 * k), e[2], font=s.font(SEMI, 46), fill=TXT, anchor='ls'); d.text((150 * k, 124 * k), tx, font=s.font(SEMI, 45), fill=(255, 122, 112), anchor='ls'); d.text(((SW - 62) * k, 62 * k), 'now', font=s.font(REG, 30), fill=META, anchor='rs')
        return s.sprite(('n', e[1], tx), SW - 32, 158, fn)
    # ---------- what is true at the time t ----------
    @staticmethod
    def last(L, t): return [q for q in L if q[0] <= t][-1]
    def bar(s, t): return s.last(s.bars, t)[1]
    def lines(s, t): return s.wrap(s.bar(t), 50, SW - 128 - 84 - 36)
    def kbd(s, t):
        k = s.kb[0][1]
        for a, v in s.kb[1:]: k += (v - k) * out3((t - a) / .30)
        return k
    def anchor(s, w, A): return w if isinstance(w, tuple) else A.get(w) or A['card']
    # ---------- one frame of the screen ----------
    def screen(s, t):
        """picture of the screen + where its parts are (card units)"""
        im = s.wall().copy(); A = {'card': (SW / 2, s.H / 2), 'status': (408, SBAR + 74), 'note': (352, SBAR + 84)}
        kb = s.kbd(t); hb = 88 + 60 * (sum(len(s.lines(t - .02 * i)) for i in range(6)) / 6 - 1); Y1 = s.H - KBH * kb - 34 * (1 - kb) - hb - 11 - 18; y = Y1 - 20; vis = []
        for i in range(len(s.items) - 1, -1, -1):   # from the newest up: the list stands on the message bar and is pushed up by what arrives
            m = s.items[i]
            if m['born'] > t or m['end'] + .16 < t: continue
            pv = next((q for q in reversed(s.items[:i]) if q['who'] != 'dots' and q['born'] <= t), None); w, h, _ = s.shape(m); g = out3((t - m['born']) / .26) * (1 - out3((t - m['end']) / .16)); tailed = pv is None or pv['who'] != m['who']; slot = h + (22 if tailed else 8); y -= slot * g; vis.append((m, y + (slot - h) * g, tailed, w, h, g))
            if y < SBAR + HEAD - 40: break
        for m, y, tailed, w, h, g in reversed(vis):
            a = t - m['born']; z = .62 + .38 * back(a / .30); al = sat(a / .07)
            if m['who'] == 'day': s.put(im, s.sprite(('day', m['text']), w, h, lambda i_, d, k: (d.rounded_rectangle((0, 0, w * k, h * k), 18 * k, fill=(28, 41, 49)), d.text((w / 2 * k, 40 * k), m['text'], font=s.font(REG, 30), fill=(182, 194, 200), anchor='ms'))), SW / 2 - w / 2, y, al); continue
            if m['who'] == 'dots':
                sp = s.sprite(('dots', tailed), w + 28, h, lambda i_, d, k: (d.rounded_rectangle((14 * k, 0, (14 + w) * k, h * k), 27 * k, fill=IN), d.polygon([(48 * k, 0), (1 * k, 0), (15 * k, 24 * k), (17 * k, 34 * k), (48 * k, 34 * k)], fill=IN) if tailed else None)); fd = al * (1 - sat((t - m['end']) / .06)); s.put(im, sp, PAD - 14, y, fd, z, 0, 0)
                for j in range(3): b = max(0, math.sin((a * 1.35 - j * .16) * 2 * math.pi)); s.put(im, s.sprite(('dot', round(b * 8)), 24, 24, lambda i_, d, k, b=b: d.ellipse((2 * k, 2 * k, 22 * k, 22 * k), fill=tuple(int(120 + 100 * b) for _ in range(3)))), PAD + 30 + 40 * j, y + 35 - 11 * b, fd * sat((z - .8) * 8)) if a > .08 else None
                continue
            me = m['who'] == 'me'; x = SW - PAD - w - 14 if me else PAD - 14; s.put(im, s.bubble(m, tailed), x, y, al, z, 1 if me else 0, 0)
            if m.get('pic') and 0 <= a < UP + .16:   # it is still being sent: veiled, a ring closes in the middle
                q = sat(a / UP); fd = al * (1 - sat((a - UP) / .16)); s.put(im, s.sprite(('veil', w, h), w, h, lambda i_, d, k: d.rounded_rectangle((7 * k, 7 * k, (w - 7) * k, (h - 7) * k), 21 * k, fill=(8, 14, 18, 130))), x + 14, y, fd, z, 1, 0)
                s.put(im, s.sprite(('ringp', round(q * 24)), 120, 120, lambda i_, d, k: (d.ellipse((4 * k, 4 * k, 116 * k, 116 * k), fill=(8, 14, 18, 190)), d.arc((14 * k, 14 * k, 106 * k, 106 * k), -90, -90 + 360 * q, fill=(255, 255, 255), width=round(8 * k)))), x + 14 + w / 2 - 60, y + h / 2 - 60, fd, z, .5, .5)
            if me and a > .10:
                (tk, n), age = s.last(m['ticks'], t), 0; age = t - tk; X, Y = x + 14 + w - 62, y + h - 43; s.put(im, s.tick(n), X, Y, sat((a - .10) / .08), 1 + (.55 * (1 - out3(age / .28)) if n and tk > -1e8 else 0), .5, .5); A['ticks'] = (X + 22, Y + 16)
            A['last'] = (x + 14 + w / 2, y + h / 2)
        s.put(im, s.head(), 0, 0); st = s.last(s.st, t); typing = [m for m in s.items if m['who'] == 'dots' and m['born'] <= t < m['end']]; lab = 'typing...' if typing else st[1]; age = t - (typing[0]['born'] if typing else max([st[0]] + [m['end'] for m in s.items if m['who'] == 'dots' and m['end'] <= t])); s.put(im, s.sprite(('st', lab), 520, 48, lambda i_, d, k: d.text((0, 36 * k), lab, font=s.font(REG, 35), fill=(38, 208, 124) if lab == 'typing...' else (178, 190, 197), anchor='ls')), 186, SBAR + 66 + 8 * (1 - out3(age / .18)), sat(age / .14))
        # message bar
        yb = s.H - KBH * kb - 34 * (1 - kb) - hb - 11; tx = s.bar(t); L = s.lines(t); 
        s.put(im, s.barbg(round(hb / 4) * 4), 12, yb); pr = [q for q in s.press if q[0] <= t]; lp = t - pr[-1][0] if pr else 9
        s.put(im, s.sprite(('btx', tx), SW - 128 - 70, 60 * len(L) + 28, lambda i_, d, k: [s.text(d, k, 4, 58 + 60 * i, l, REG, 50, TXT) for i, l in enumerate(L)] if tx else d.text((4 * k, 58 * k), 'Message', font=s.font(REG, 48), fill=META, anchor='ls')), 12 + 84, yb + hb - 60 * len(L) - 28)
        if kb > .5 and (lp < .35 or t * 1.9 % 1 < .55): s.put(im, s.sprite('caret', 5, 54, lambda i_, d, k: d.rectangle((0, 0) + i_.size, fill=(40, 216, 150))), 12 + 84 + 6 + s.wide(L[-1] + (' ' if tx.endswith(' ') else ''), REG, 50) if tx else 98, yb + hb - 71)
        ch = max([q[0] for q in s.bars if q[0] <= t and not q[1]] + [-1e9]); full = [q[0] for q in s.bars if ch < q[0] <= t and q[1]]; sw = back((t - (full[0] if full else ch)) / .2); sn = [q[0] for q in s.press if q[1] == 'SEND' and q[0] <= t]; sa = t - sn[-1] if sn else 9; X, Y = SW - 107, yb + hb - 91; A['bar'] = (SW * .42, yb + hb / 2); A['write'] = (SW * .55, yb - 175)
        if sa < .34: q = sa / .34; s.put(im, s.sprite('ring', 170, 170, lambda i_, d, k: d.ellipse((2 * k, 2 * k, 168 * k, 168 * k), fill=GREEN)), X - 38, Y - 38, .5 * (1 - q), .55 + .45 * out3(q), .5, .5)
        s.put(im, s.sendkey(bool(tx) or sa < .10), X, Y, 1, (.7 + .3 * sw) * (1 - .16 * math.sin(math.pi * sat(sa / .16))), .5, .5); A['send'] = (X + 47, Y + 47)
        if kb > .01:
            nx = [q for q in s.press if q[0] > t and len(q[1]) == 1 and q[1].isalpha()]; pc = [q for q in pr if len(q[1]) == 1 and q[1].isalpha()]; ref = pc[-1][1] if pc and lp < .5 else nx[0][1] if nx else pc[-1][1] if pc else 'A'; Y = s.H - KBH * kb; c = pr[-1][1] if pr and lp < .10 else None; s.put(im, s.board(ref.isupper(), c.lower() if c and len(c) == 1 else {'?': '.', '!': '.'}.get(c, c)), 0, Y)
            if c and len(c) == 1 and c != ' ': kx, ky, _, kh = s.keypos(c); s.put(im, s.balloon(c), min(max(kx - 58, 2), SW - 118), Y + ky - kh / 2 - 112, 1 - sat((lp - .07) / .03))
        if kb < .99: s.put(im, s.sprite('home', 250, 8, lambda i_, d, k: d.rounded_rectangle((0, 0) + i_.size, 4 * k, fill=(150, 158, 164))), SW / 2 - 125, s.H - 18, 1 - kb)
        if s.blood is not None and t >= s.blood: s.put(im, s.thumb(), A['send'][0] - 92, A['send'][1] - 60, .92)
        for e in s.notes:
            a = t - e[1]
            if a < 0 or a > (e[5] if len(e) > 5 else 1e9): continue
            tx = e[3]
            if len(e) > 4 and e[4]: f, to, sec = e[4]; tx = tx.format(n=round(f + (to - f) * out3(a / sec)))
            shk = 5 * math.sin(a * 70) * math.exp(-a * 7); s.put(im, s.banner(e, tx), 16 + shk, -170 + (170 + SBAR + 4) * back(a / .34, 1.2))
        return im, A
    def thumb(s):
        """a wet red thumb print: ridges, thin in the middle, gone on one side"""
        def fn(im, d, k):
            import numpy as np
            W, H = im.size; y, x = np.mgrid[0:H, 0:W]; u, v = (x / W - .5) * 2, (y / H - .5) * 2; r = np.random.default_rng(4); nz = lambda a, b: np.asarray(Image.fromarray((r.random((a, b)) * 255).astype('uint8')).resize((W, H), Image.BICUBIC), np.float32) / 255
            n, f = nz(7, 6), nz(26, 20); R = np.hypot(u * 1.35 + .16 * v, (v + .22) * 1.3) + .22 * (n - .5); print_ = np.clip((.86 - R) * 6, 0, 1); rid = np.clip(.5 + .9 * np.sin(np.hypot(u * 1.15, (v + .55) * .75) * 40 + n * 5), 0, 1); wet = np.clip((R - .50) * 3, 0, 1)   # blood is pressed out to the rim, the middle is thin
            a = print_ * np.clip(.40 + .22 * rid + .45 * wet, 0, 1) * np.clip(.55 + .8 * f, 0, 1); drag = np.clip((.52 - np.abs(u + .16 * v)) * 4, 0, 1) * np.clip(v * 2.2, 0, 1) * np.clip((1 - v) * 1.6, 0, 1) * np.clip(1.9 * nz(3, 17) - .45, 0, 1); a = np.maximum(a, .75 * drag)   # and it slipped a little
            q = np.zeros((H, W, 4), 'uint8'); q[..., 0] = 138 - 52 * wet * print_ + 16 * f; q[..., 1] = 5; q[..., 2] = 10; q[..., 3] = np.clip(a * 330, 0, 236); im.paste(Image.fromarray(q, 'RGBA').rotate(-16, Image.BICUBIC))
        return s.sprite('thumb', 124, 150, fn)
    # ---------- the glass ----------
    def drops(s, im, t):
        """raindrops on the glass: each shows the screen upside down, small and bright, some let go and run down"""
        rn = random.Random(s.seed + 40); T = s.T; src = im.copy()
        for i in range(int(30 * s.wet)):
            x, y, r, sp, t0 = rn.uniform(10, SW - 10), rn.uniform(0, s.H), rn.choice((7, 8, 9, 11, 13, 17, 21, 25)) * rn.uniform(.85, 1.15), rn.uniform(0, 1), rn.uniform(-2, 1.6) + s.show[0]
            if t < t0 or r > 8 and s.H - KBH - 420 < y < s.H - KBH + 10 or y < 240 and 120 < x < 720: continue   # never on the words that must be read
            run = r > 15 and sp > .3; q = (t - t0) * 1.1; y = (y + (70 * (q + .30 * math.sin(q * 5.1 + i)) if run else 0)) % (s.H + 40); r *= .6 + .4 * back((t - t0) / .12); w, h = max(3, round(2 * r * T)), max(3, round(2.25 * r * T)); X, Y = round(x * T - w / 2), round(y * T - h / 2); b = (X - w, Y - h, X + 2 * w, Y + 2 * h); c = src.crop(b).transpose(Image.ROTATE_180).resize((w, h), Image.BILINEAR).convert('RGB').point(lambda v: min(255, int(v * 1.22 + 9)))
            if run:   # the wet way it came
                L = min(190, 95 * q) + 4; tw, th = max(3, round(r * 1.1 * T)), max(3, round(L * T)); tm = Image.new('L', (tw, th), 0); ImageDraw.Draw(tm).polygon([(tw * .42, 0), (tw * .58, 0), (tw * .92, th), (tw * .08, th)], fill=255); tm = ImageChops.multiply(tm.filter(ImageFilter.GaussianBlur(tw / 9)), Image.linear_gradient('L').resize((tw, th))); X_, Y_ = round(x * T - tw / 2), round((y - L) * T); bh = src.crop((X_, Y_ - 5, X_ + tw, Y_ + th - 5)).convert('RGB').filter(ImageFilter.GaussianBlur(2.2 * T)).point(lambda v: min(255, int(v * 1.12 + 6))); im.paste(bh, (X_, Y_), tm)
            m = Image.new('L', (w * 3, h * 3), 0); ImageDraw.Draw(m).ellipse((2, 2, w * 3 - 3, h * 3 - 3), fill=255); m = m.resize((w, h), Image.LANCZOS); o = Image.new('RGB', (w, h), (3, 7, 10)); q_ = Image.new('L', (w, h), 0); ImageDraw.Draw(q_).ellipse((w * .10, h * .16, w * .90, h * .97), fill=255); o.paste(c, (0, 0), q_.filter(ImageFilter.GaussianBlur(max(.6, w * .07)))); d = ImageDraw.Draw(o); d.ellipse((w * .24, h * .14, w * .46, h * .32), fill=(235, 246, 255)); d.arc((w * .16, h * .2, w * .84, h * .9), 30, 110, fill=(150, 185, 205), width=max(1, w // 12)); im.paste(o, (X, Y), m.point(lambda v: int(v * .93)))
    # ---------- the phone in front of the picture ----------
    def view(s, t, A):
        """zoom, point of the card that is looked at, where that point sits on the 1080 x 1920 frame, turn in degrees"""
        z, F, C = s.size, (SW / 2, s.H / 2), s.at; v = 0.
        for i, (tk, zz, w) in enumerate(s.cam):
            nxt = s.cam[i - 1] if i else (s.show[0], 1., 'card'); dur = tk - nxt[0]; e = ease((t - nxt[0]) / max(.01, dur)); q = s.anchor(w, A); q = (min(q[0], SW + 14 - 540 / (zz * s.size)), q[1]) if w in ('last', 'ticks') else (min(q[0], 540 / (zz * s.size) - 14), q[1]) if w == 'bar' else q   # the edge of the phone stays the edge of the picture: typed words start at the left, never cut a bubble there
            if t <= nxt[0]: break
            z = z * (s.size * zz / z) ** e; F = tuple(a + (b - a) * e for a, b in zip(F, q)); tg = (540, 700) if w != 'card' else s.at; C = tuple(a + (b - a) * e for a, b in zip(C, tg)); v = v + ((1 if zz > 1.3 else 0) - v) * e
        a = t - s.show[0]; b = s.show[1] - t; up = back(a / .42, 1.15) if s.rise else 1.; dn = sat((.24 - b) / .24) ** 2 if s.rise else 0.; z *= 1 + .016 * max(0, a)
        nx, ny, nr = s.nudge(t); return z, F, (C[0] + 2.2 * math.sin(t * 1.7 + 1) + nx, C[1] + (1 - up) * 1500 + dn * 1700 + 3. * math.sin(t * 1.23) + ny), s.tilt * (1 - .5 * v) + 9 * (1 - up) + .22 * math.sin(t * .9) - 6 * dn + nr
    def zoom(s, t):
        """how big the phone is at the time t (1 = whole phone)"""
        z = s.size
        for i, (tk, zz, _) in enumerate(s.cam):
            a = s.cam[i - 1][0] if i else s.show[0]
            if t > a: z *= (s.size * zz / z) ** ease((t - a) / max(.01, tk - a))
        return z
    def nudge(s, t):
        """the phone lies in a hand: every tap pushes it a little, down and towards the side of the key. returns x, y (frame pixels) and turn (degrees)"""
        x = y = r = 0.
        for tk, ch in s.press:
            a = t - tk
            if not 0 <= a < .4: continue
            kx = s.keypos(ch)[0] if ch != 'SEND' else SW - 60; f = 2.6 if ch == 'SEND' else 1.; w = f * math.exp(-a * 13) * math.sin(a * 34); y += 4.2 * w; r += .30 * w * (kx / SW - .5) * 2; x += 1.6 * w * (kx / SW - .5) * 2
        for e in s.notes:
            a = t - e[1]
            if 0 <= a < .5: w = math.exp(-a * 7); x += 7 * w * math.sin(a * 97); r += .30 * w * math.sin(a * 83 + 1); y += 9 * w * math.sin(a * 21)
        return x, y, r
    def paint(s, im, t):
        a, b = s.show
        if not a <= t < b: return im
        W, H = im.size; u = W / 1080; T = u * min(2.6, max(1.25, s.zmax * s.size * 1.15))
        if s.T != T: s.T = T; s.C = {}; [m.pop('L', None) for m in s.items]
        ts = min(t, s.still); scr, A = s.screen(ts)
        if s.wet: s.drops(scr, t)
        scr = s.focus(scr, t)
        k = T; bz = round(BEZ * k); w, h = scr.width + 2 * bz, scr.height + 2 * bz; body = s.C.get('body')
        if body is None:   # metal edge, black frame, round corners
            B = Image.new('RGBA', (w * 2, h * 2), (0, 0, 0, 0)); d = ImageDraw.Draw(B); r = 74 * k * 2; [d.rounded_rectangle((q, q, 2 * w - 1 - q, 2 * h - 1 - q), r - q, fill=c) for q, c in ((0, (46, 52, 60, 255)), (2 * k, (112, 122, 134, 255)), (5 * k, (58, 64, 72, 255)), (8 * k, (4, 5, 7, 255)))]; M = Image.new('L', (scr.width * 2, scr.height * 2), 0); ImageDraw.Draw(M).rounded_rectangle((0, 0, M.width - 1, M.height - 1), 60 * k * 2, fill=255)
            gl = Image.new('L', scr.size, 0); q = scr.width; ImageDraw.Draw(gl).polygon([(q * .62, 0), (q, 0), (q, scr.height * .34), (q * .30, scr.height)], fill=10); body = s.C['body'] = (B.resize((w, h), Image.BOX), M.resize(scr.size, Image.BOX), gl.filter(ImageFilter.GaussianBlur(3 * k)))
        tex = body[0].copy(); scr = scr.convert('RGB'); scr.paste((215, 230, 245), (0, 0), body[2]); d = ImageDraw.Draw(scr); q = scr.width / 2; d.ellipse((q - 13 * k, 14 * k, q + 13 * k, 40 * k), fill=(3, 4, 6)); tex.paste(scr, (bz, bz), body[1])
        def inv(t_):
            z, F, C, an = s.view(t_, A); g = z * u / T; c, n = math.cos(math.radians(an)), math.sin(math.radians(an)); fx, fy = F[0] * T + bz, F[1] * T + bz; return g, fx, fy, C[0] * u, C[1] * u, c, n
        def corner(M, x, y): g, fx, fy, cx, cy, c, n = M; x, y = (x - fx) * g, (y - fy) * g; return cx + c * x - n * y, cy + n * x + c * y
        M0, M1 = inv(t), inv(t - 1 / 60); mv = max(math.dist(corner(M0, x, y), corner(M1, x, y)) for x in (0, w) for y in (0, h)); n = 1 if mv < 3 * u or t - a < 1 / 60 else min(36, 3 + int(mv / (3 * u))); lo = 2 if n > 12 else 1   # very fast: many copies at half size
        mip = 2 if M0[0] < .56 or lo == 2 else 1; tx = tex.convert('RGBa'); tx = tx.reduce(2) if mip == 2 else tx; lay = None
        for i in range(n):   # its own motion blur: only while it really flies
            g, fx, fy, cx, cy, c, sn = inv(t - i / max(1, n - 1) / 60) if n > 1 else M0; q = 1 / g / mip; wp = tx.transform((W // lo, H // lo), Image.AFFINE, (c * q * lo, sn * q * lo, fx / mip - (c * cx + sn * cy) * q, -sn * q * lo, c * q * lo, fy / mip - (-sn * cx + c * cy) * q), Image.BICUBIC if lo == 1 else Image.BILINEAR); lay = wp if lay is None else Image.blend(lay, wp, 1 / (i + 1))
        if lo == 2: lay = lay.resize((W, H), Image.BICUBIC)
        if not s.rise and (t - a < .13 or b - t < .13): lay = Image.blend(Image.new('RGBa', lay.size, (0, 0, 0, 0)), lay, min(ease((t - a + 1 / 60) / .13), ease((b - t) / .13)))
        al = lay.split()[3]; on = ease((t - a) / .28) * (1 - ease((t - (b - .22)) / .22)); bg = im
        if s.blur and on > .01: sm = im.resize((W // 4, H // 4), Image.BOX).filter(ImageFilter.GaussianBlur(s.blur * u / 4 * 1.4)).resize((W, H), Image.BICUBIC); bg = Image.blend(im, sm, on)
        bg = Image.blend(bg, Image.new('RGB', im.size), (1 - s.dim) * on) if s.dim < 1 else bg; S = al.resize((W // 8, H // 8), Image.BOX); far = S.filter(ImageFilter.GaussianBlur(5 * u)).transform(S.size, Image.AFFINE, (1, 0, 0, 0, 1, -4 * u)).resize((W, H), Image.BICUBIC); glow = S.filter(ImageFilter.GaussianBlur(22 * u)).resize((W, H), Image.BICUBIC)
        bg = ImageChops.add(bg, Image.merge('RGB', [glow.point(lambda v, q=q: int(v * q)) for q in (.05, .115, .135)])); bg.paste((0, 0, 0), (0, 0), far.point(lambda v: int(v * .55))); return ImageChops.add(ImageChops.multiply(bg, Image.merge('RGB', [ImageChops.invert(al)] * 3)), Image.merge('RGB', lay.split()[:3]))
    def focus(s, im, t):
        """look=[(t, 0..1)]: at 1 only the head of the chat (name, last seen) is sharp and bright, the rest lies out of focus in the dark, like a lens very close to the glass"""
        v = 0.
        for i, (tk, q) in enumerate(s.look):
            a = s.look[i - 1][0] if i else s.show[0]
            if t > a: v += (q - v) * ease((t - a) / max(.01, tk - a))
        if v < .01: return im
        T = s.T; im = im.convert('RGB'); w, h = im.size; Y0, Y1 = (SBAR + HEAD - 6) * T, (SBAR + HEAD + 120) * T; far = im.resize((w // 4, h // 4), Image.BOX).filter(ImageFilter.GaussianBlur(2.6 * T * v)).resize((w, h), Image.BICUBIC).point(lambda q: int(q * (1 - .62 * v)))
        m = Image.new('L', (1, h), 0); m.putdata([int(255 * ease((y - Y0) / (Y1 - Y0))) for y in range(h)]); near = im.crop((0, 0, w, int(Y1))).point(lambda q: min(255, int(q * (1 + .30 * v)))); im.paste(near, (0, 0)); return Image.composite(far, im, m.resize((w, h)))
    # ---------- for the gates and the sound ----------
    def box(s, t):
        """like capbox() in captions.py: every text on the phone that must stay long enough to be read, plus the area"""
        if not s.show[0] <= t < s.show[1]: return []
        m = [q for q in s.items if q['born'] <= t < q['end'] and q['who'] in ('me', 'them')]; z = s.size; w, h = (SW / 2 + BEZ) * z / 1080, (s.H / 2 + BEZ) * z / 1920; x, y = s.at[0] / 1080, s.at[1] / 1920; new = [q['text'] or 'photo' for q in m if q['born'] > -1e8] or ['chat']; st = '%s|%d|%s' % (s.bar(t), len(m), any(q['who'] == 'dots' and q['born'] <= t < q['end'] for q in s.items))
        return ['WA ' + q for q in new[:-1]] + [['WA ' + new[-1], x - w, max(.05, y - h), x + w, y + (s.H / 2 - KBH) * z / 1920, st, round(FS * s.zoom(t))]]   # down to the message bar: the keyboard needs no safe area. last = height of the words in pixels of the film
    def sounds(s):
        """[(second, 'key' 'space' 'del' 'send' 'in' 'buzz' 'up')]"""
        return sorted([(t, {'DEL': 'del', 'SEND': 'send', ' ': 'space'}.get(c, 'key')) for t, c in s.press] + [(m['born'], 'in') for m in s.items if m['who'] == 'them' and m['born'] > -1e8] + [(m['born'], 'send') for m in s.items if m.get('pic') and m['born'] > -1e8] + [(e[1], 'buzz') for e in s.notes] + ([(s.show[0], 'up')] if s.show[0] > -1e8 else []))
def chat_sound(ch, dur, sr=48000, kinds=None):
    """the phone's own sounds as a stereo float track of dur seconds, made here (no samples, no rights). kinds = {'key': loudness, ...} to change or mute one"""
    import numpy as np
    g = {'key': .16, 'space': .19, 'del': .15, 'send': .42, 'in': .42, 'buzz': .5, 'up': .16, **(kinds or {})}; N = int(dur * sr); o = np.zeros(N + sr, np.float32); r = np.random.default_rng(3); q = lambda d: np.arange(int(d * sr)) / sr; sm = lambda x, n: np.convolve(x, np.ones(n) / n, 'same')
    gl = lambda f0, f1, d, k: (lambda t: np.sin(2 * np.pi * np.cumsum(f1 + (f0 - f1) * np.exp(-t * 38)) / sr) * np.exp(-t * k) * np.minimum(1, t * 700))(q(d))
    def make(k):
        if k in ('key', 'space', 'del'): t = q(.05); f = {'key': 1900, 'space': 1150, 'del': 1500}[k] * r.uniform(.94, 1.06); return .55 * sm(r.normal(size=len(t)), 5) * np.exp(-t * 420) * 1.8 + .6 * np.sin(2 * np.pi * f * t) * np.exp(-t * 190) + .5 * np.sin(2 * np.pi * f * .22 * t) * np.exp(-t * 120)
        if k == 'send': t = q(.26); w = sm(r.normal(size=len(t)), 9) * np.sin(np.pi * np.clip(t / .2, 0, 1)) ** 2 * .7; p = gl(420, 1150, .16, 26); w[int(.03 * sr):int(.03 * sr) + len(p)] += .8 * p; return w
        if k == 'in': a, b = gl(700, 1046, .2, 24), gl(1000, 1568, .24, 20); x = np.zeros(int(.34 * sr)); x[:len(a)] += .7 * a; x[int(.07 * sr):int(.07 * sr) + len(b)] += .8 * b; return x
        if k == 'buzz': t = q(.95); e = ((t < .36) | ((t > .52) & (t < .88))).astype(float); return sm(e, 900) * np.tanh(2.2 * np.sin(2 * np.pi * 168 * t)) * (.75 + .25 * np.sin(2 * np.pi * 24 * t)) * .7
        t = q(.3); return sm(r.normal(size=len(t)), 14) * np.sin(np.pi * t / .3) ** 2 * 1.6
    for t, k in ch.sounds():
        if 0 <= t < dur and g[k]: x = make(k); i = int(t * sr); o[i:i + len(x)] += (x * g[k] * r.uniform(.85, 1.1)).astype(np.float32)[:len(o) - i]
    return np.stack([o[:N]] * 2, 1)
def demo(out, pic=None):
    """hook + silence, every feature once"""
    import subprocess, wave, numpy as np
    A = Chat(pic=pic, batt=.14, show=(.3, 4.2), wet=.8, blood=2.55, old=[('them', 'ARE YOU OK?', '23:40')], ev=[('type', .8, 1.15, 'I fell'), ('del', 1.45, 1.62), ('type', 1.75, 2.35, 'ALL GOOD, MOM.'), ('send', 2.55, '23:41'), ('ticks', 2.68, 1), ('ticks', 2.8, 2), ('ticks', 2.95, 3), ('dots', 3.05, 3.55), ('in', 3.55, 'OK ❤', '23:41')])
    B = Chat(pic=pic, clock='18:32', batt=.62, status='last seen yesterday, 21:47', show=(4.4, 13.), old=[('me', 'SOON, MOM.', '19:20', 3), ('them', 'PROUD OF YOU, SON ❤', '21:47'), ('day', 'Today')], ev=[('type', 4.9, 6.1, 'BUY SOMETHING FOR YOU, MOM ❤'), ('send', 6.4, '18:32'), ('ticks', 6.7, 1), ('type', 8., 8.4, 'MOM?'), ('send', 8.7, '18:40'), ('ticks', 8.95, 1), ('keys', 9.1, 0), ('note', 11.2, 'Dad', '{n} missed calls', (1, 17, .7))], cam=[(9.2, 1, 'card'), (10.1, 1.65, 'status'), (11., 1.65, 'status'), (11.4, 1.1, 'note')])
    bg = Image.new('RGB', (720, 1280), (46, 54, 78)); d = ImageDraw.Draw(bg); [d.ellipse((x, y, x + r, y + r), fill=c) for x, y, r, c in ((60, 90, 260, (210, 130, 50)), (420, 500, 200, (90, 120, 190)), (120, 900, 320, (160, 70, 60)))]; snd = chat_sound(A, 13) + chat_sound(B, 13); w = wave.open(out + '.wav', 'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(48000); w.writeframes((np.clip(snd, -1, 1) * 32000).astype('<i2').tobytes()); w.close()
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '720x1280', '-r', '30', '-i', '-', '-i', out + '.wav', '-c:v', 'libx264', '-crf', '19', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-shortest', out], stdin=subprocess.PIPE)
    for i in range(390): p.stdin.write(B.paint(A.paint(bg.copy(), i / 30), i / 30).tobytes())
    p.stdin.close(); p.wait(); os.remove(out + '.wav')
if __name__ == '__main__': demo(*sys.argv[1:])
