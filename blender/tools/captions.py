"""Captions, live WhatsApp-style chat, mirror fog, rain and the final bloom + vignette (2026-12-22, lifted from MARRY ME?). Pillow only, no bpy.
caps items: ("TEXT", (x centre, y top) 0-1, scale) | ("WA", {...wa_card keys...}, 1) | ("CHAT", live_chat.Chat, seconds) | ("FOG", {...}, k) | ("RAIN", seconds, 1) | ("PHONE", {name, sub}, size): everything drawn before it is seen on a phone screen.
Text always shrinks to fit the frame and never leaves the safe area. Drawn after the render, so it is never blurred or ghosted."""
import math, os, random, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from chat_card import wa_card   # the live chat, one copy for every reel
HERE_ = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'fonts'); FONT = os.path.join(HERE_, 'MontserratXB.ttf')
def place(txt, pos, k, W, H):
    """font, x, y, width of a caption after fitting it into the safe area (6 % side margin, 4 % top, ends above 78 %)"""
    from PIL import ImageFont
    s = 50 * k * W / 1080; f = ImageFont.truetype(FONT, max(4, int(s))); w = f.getlength(txt)
    if w > W * .88: s *= W * .88 / w; f = ImageFont.truetype(FONT, max(4, int(s))); w = f.getlength(txt)
    return f, min(max(pos[0] * W - w / 2, W * .06), W * .94 - w), min(max(pos[1], .04), .78 - 1.24 * s / H) * H, w
def capbox(caps):
    """caption boxes for the gates: [text, x0, y0, x1, y1] in 0-1"""
    out = []
    for txt, pos, k in caps:
        if txt in ('RAIN', 'FOG', 'PHONE'): continue
        if txt == 'CHAT': out += pos.box(k); continue
        if txt == 'WA':
            y0 = pos.get('y', 88) + pos.get('dy', 0); m = [q[0] for q in pos['msgs']] or ['typing']
            if y0 < -150: continue
            y1 = y0 + 170 + max(pos.get('body', 0), 134 * len(m)) + (112 if pos.get('bar') is not None else 0); st = '%s|%d|%s' % (pos.get('bar') or '', len(pos['msgs']), pos.get('typing') is not None)
            out += ['WA ' + q for q in m[:-1]]; out.append(['WA ' + m[-1], .11, max(y0 / 1920, .05 if pos.get('dy', 0) else y0 / 1920), .89, y1 / 1920, st]); continue
        f, x, y, w = place(txt, pos, k, 1080, 1920); out.append([txt, x / 1080, y / 1920, (x + w) / 1080, y / 1920 + 62 * k / 1920])
    return out
def fog(im, q, k):
    """steam on a mirror, wiped away along q['path'] (0-1 screen points) up to q['n'] of its length. q['rect'] = mirror"""
    from PIL import Image, ImageDraw, ImageFilter
    import numpy as np
    W, H = im.size; w, h = W // 4, H // 4; m = Image.new('L', (w, h), 0); d = ImageDraw.Draw(m); x0, y0, x1, y1 = q['rect']; d.rounded_rectangle((x0 * w, y0 * h, x1 * w, y1 * h), w // 40, fill=255); p = q['path']; n = q['n'] * (len(p) - 1); pts = [(a * w, b * h) for a, b in p[:int(n) + 1]]
    if n > 0 and int(n) < len(p) - 1: f = n - int(n); a, b = p[int(n)], p[int(n) + 1]; pts.append(((a[0] + (b[0] - a[0]) * f) * w, (a[1] + (b[1] - a[1]) * f) * h))
    if len(pts) > 1:
        R = .1 * w; d.line(pts, fill=0, width=int(2 * R), joint='curve'); [d.ellipse((x - R, y - R, x + R, y + R), fill=0) for x, y in pts]
    m = np.asarray(m.filter(ImageFilter.GaussianBlur(w / 110)), np.float32); r = np.random.default_rng(4); nz = np.asarray(Image.fromarray((r.random((40, 24)) * 255).astype(np.uint8)).resize((w, h), Image.BICUBIC), np.float32) / 255; m = Image.fromarray(np.clip(m * (.72 + .28 * nz) * k, 0, 255).astype(np.uint8)).resize((W, H), Image.BILINEAR)
    im.paste((168, 192, 194), (0, 0), m)
def phone_view(im, q, k):
    """the finished picture seen on a phone in the dark: k = size of the phone, 1 = the screen fills the frame. q: name, sub (call timer). A push from .7 to 1 takes the viewer INTO the call"""
    from PIL import Image, ImageDraw, ImageFont, ImageFilter
    if k >= 1.12: return im
    W, H = im.size; u = W / 1080; w, h = int(W * k), int(H * k); x, y = (W - w) // 2, int((H - h) * .5); b = int(26 * u * k); r = int(90 * u * k)
    if q.get('hand') and k < q['k1'] * .985 and os.path.exists(q['hand'] + '/hand.jpg'): return phone_open(im, q, k)
    bg = im.resize((W // 8, H // 8)).filter(ImageFilter.GaussianBlur(W / 60)).resize((W, H), Image.BILINEAR).point(lambda v: int(v * .28)); d = ImageDraw.Draw(bg); d.rounded_rectangle((x - b, y - b, x + w + b, y + h + b), r + b, fill=(9, 10, 14), outline=(92, 100, 116), width=max(1, int(5 * u)))
    m = Image.new('L', (w, h), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, w - 1, h - 1), r, fill=255); s = im.resize((w, h), Image.LANCZOS); d = ImageDraw.Draw(s); F = lambda z: ImageFont.truetype(os.path.join(HERE_, 'Inter560.ttf'), max(4, int(z * u * k)))
    d.text((w / 2, 92 * u * k), q.get('name', 'Mom'), font=F(62), fill=(255, 255, 255), anchor='mm'); d.text((w / 2, 152 * u * k), q.get('sub', 'video call'), font=F(38), fill=(190, 205, 215), anchor='mm')
    for j, c in ((-1, (70, 78, 90)), (0, (225, 48, 52)), (1, (70, 78, 90))):
        cx, cy, R = w / 2 + j * 190 * u * k, h - 150 * u * k, 66 * u * k; d.ellipse((cx - R, cy - R, cx + R, cy + R), fill=c)
        if j == 0: d.arc((cx - R * .5, cy - R * .2, cx + R * .5, cy + R * .7), 200, 340, fill=(255, 255, 255), width=max(1, int(15 * u * k)))
        else: d.rounded_rectangle((cx - R * .3, cy - R * .32, cx + R * .3, cy + R * .32), R * .15, fill=(255, 255, 255))
    bg.paste(s, (x, y), m); return bg
def phone_open(im, q, k):
    """the camera drives from the phone in his hand into the call without a stop: the last picture of the scene before (hand.jpg, hand.json: c = phone centre 0-1, a = its tilt in degrees) keeps growing at the same speed,
    the phone turns upright and its screen fades into the call. k0 = its size at the cut, k1 = where phone_view takes over"""
    import json, math
    from PIL import Image, ImageDraw, ImageFilter
    W, H = im.size; u = W / 1080; j = json.load(open(q['hand'] + '/hand.json')); g = k / q['k0']; p = max(0, min(1, math.log(g) / math.log(q['k1'] / q['k0']))); e = p * p * (3 - 2 * p); an = math.radians(j['a']) * (1 - e); full = phone_view(im, {**q, 'hand': None}, k)
    cx, cy = (j['c'][0] + (.5 - j['c'][0]) * e) * W, (j['c'][1] + (.5 - j['c'][1]) * e) * H; d = math.radians(j['a']) - an; ca, sa = math.cos(d) / g, math.sin(d) / g; ox, oy = j['c'][0] * W, j['c'][1] * H
    o = Image.open(q['hand'] + '/hand.jpg').convert('RGB').resize((W, H)); bg = o.transform((W, H), Image.AFFINE, (ca, -sa, ox - ca * cx + sa * cy, sa, ca, oy - sa * cx - ca * cy), Image.BICUBIC)
    bg = bg.filter(ImageFilter.GaussianBlur((1 + 16 * p) * u)); x = (W - int(W * k)) // 2; b = int(26 * u * k); bk = full.copy(); bk.paste(im.resize((W // 8, H // 8)).filter(ImageFilter.GaussianBlur(W / 60)).resize((W, H), Image.BILINEAR).point(lambda v: int(v * .28)), (0, 0)); bg = Image.blend(bg, bk, min(1, max(0, (p - .25) / .7)))
    w, h = int(W * k) + 2 * b, int(H * k) + 2 * b; card = full.crop(((W - w) // 2, (H - h) // 2, (W - w) // 2 + w, (H - h) // 2 + h)).convert('RGBA'); m = Image.new('L', (w, h), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, w - 1, h - 1), int(116 * u * k), fill=255); card.putalpha(m)
    nw = max(2, int(w * (.72 + .28 * min(1, e * 1.6)))); card = card.resize((nw, h), Image.LANCZOS).rotate(-math.degrees(an), Image.BICUBIC, expand=True); al = min(1, p / .3); card.putalpha(card.getchannel('A').point(lambda v: int(v * al))); bg.paste(card, (int(cx - card.width / 2), int(cy - card.height / 2)), card); return bg
def finish(d, caps):
    import numpy as np
    from PIL import Image, ImageDraw, ImageFont, ImageFilter
    im = Image.open(d).convert('RGB'); W, H = im.size; a = np.asarray(im).astype(np.float32)
    q = Image.fromarray(np.clip((a - 215) * 6, 0, 255).astype(np.uint8)).resize((W // 4, H // 4)); emi = q.filter(ImageFilter.GaussianBlur(W / 90)).resize((W, H), Image.BILINEAR); a += .22 * np.asarray(emi, np.float32)
    yy, xx = np.mgrid[0:H, 0:W]; v = 1 - .5 * np.clip(((xx / W - .5) * 1.1) ** 2 + ((yy / H - .5) * 1.15) ** 2 - .06, 0, 1) * 1.7; a *= v[..., None]
    im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
    u = W / 1080
    for txt, pos, k in caps:
        if txt == 'RAIN':
            rn = random.Random(7); ov = Image.new('L', im.size, 0); dr = ImageDraw.Draw(ov)
            for _ in range(330): x, y, l = rn.uniform(0, W * 1.1), rn.uniform(-60, H), rn.uniform(40, 120) * u; sp = 1900 * u * (.8 + .5 * l / (120 * u)) * (pos or 0); x = (x - .16 * sp) % (W * 1.1); y = (y + 60 + sp) % (H + 60) - 60; dr.line([(x, y), (x - l * .16, y + l)], fill=rn.randint(60, 150), width=max(1, int(2 * u)))
            im.paste((185, 200, 235), (0, 0), ov.point(lambda v: int(v * .6))); continue
        if txt == 'PHONE': im = phone_view(im, pos, k); continue
        if txt == 'WA': wa_card(im, pos, u); continue
        if txt == 'CHAT': im = pos.paint(im, k); continue   # live_chat.py: the phone held up, k = seconds
        if txt == 'FOG': fog(im, pos, k); continue
        f, x, y, w = place(txt, pos, k, W, H); dr = ImageDraw.Draw(im)
        dr.text((x, y), txt, font=f, fill=(255, 255, 255), stroke_width=int(7 * u), stroke_fill=(10, 10, 16))
    im.save(d)
