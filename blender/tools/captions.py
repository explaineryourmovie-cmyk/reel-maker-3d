"""Captions, live WhatsApp-style chat, mirror fog, rain and the final bloom + vignette (2026-12-22, lifted from MARRY ME?). Pillow only, no bpy.
caps items: ("TEXT", (x centre, y top) 0-1, scale) | ("WA", {...wa_card keys...}, 1) | ("FOG", {...}, k) | ("RAIN", seconds, 1).
Text always shrinks to fit the frame and never leaves the safe area. Drawn after the render, so it is never blurred or ghosted."""
import math, os, random
HERE_ = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'fonts'); FONT = os.path.join(HERE_, 'MontserratXB.ttf'); FI = os.path.join(HERE_, 'Inter560.ttf')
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
        if txt in ('RAIN', 'FOG'): continue
        if txt == 'WA':
            y0 = pos.get('y', 88) + pos.get('dy', 0); m = [q[0] for q in pos['msgs']] or ['typing']
            if y0 < -150: continue
            y1 = y0 + 170 + max(pos.get('body', 0), 134 * len(m)) + (112 if pos.get('bar') is not None else 0); st = '%s|%d|%s' % (pos.get('bar') or '', len(pos['msgs']), pos.get('typing') is not None)
            out += ['WA ' + q for q in m[:-1]]; out.append(['WA ' + m[-1], .11, max(y0 / 1920, .03 if pos.get('dy', 0) else y0 / 1920), .89, y1 / 1920, st]); continue
        f, x, y, w = place(txt, pos, k, 1080, 1920); out.append([txt, x / 1080, y / 1920, (x + w) / 1080, y / 1920 + 62 * k / 1920])
    return out
def wa_card(im, q, u):
    """chat that reads like the real app. q: name, status, heart, msgs [(text, me, time, ticks 0/1/2, heart)], typing (seconds or None), bar (typed text or None), y, dy, rows (fixed height)"""
    from PIL import Image, ImageDraw, ImageFont, ImageFilter
    W, H = im.size; F = lambda s: ImageFont.truetype(FI, int(s * u)); x0, x1, y0 = 120 * u, 960 * u, q.get('y', 88) * u + q.get('dy', 0) * u; f, ft = F(45), F(27)
    hts = [(58 * (m[0].count('\n') + 1) + 62) * u for m in q['msgs']]; body = max(sum(h + 14 * u for h in hts) + (84 * u if q.get('typing') is not None else 0), q.get('body', 0) * u); h = 132 * u + 22 * u + body + (112 * u if q.get('bar') is not None else 8 * u)
    ov = Image.new('RGBA', im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(ov); d.rounded_rectangle((x0, y0, x1, y0 + h), 40 * u, fill=(60, 110, 200, 120)); im.paste(ov.filter(ImageFilter.GaussianBlur(18 * u)), (0, 0), ov.filter(ImageFilter.GaussianBlur(18 * u))); ov = Image.new('RGBA', im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
    def heart(hx, hy, s): d.polygon([(hx + 16 * math.sin(k / 20 * math.pi) ** 3 * s, hy - (13 * math.cos(k / 20 * math.pi) - 5 * math.cos(k / 10 * math.pi) - 2 * math.cos(k * .15 * math.pi) - math.cos(k * .2 * math.pi)) * s) for k in range(40)], fill=(255, 62, 84))
    def ticks(x, y, n):
        for j in range(n): X = x + j * 11 * u; d.line([(X, y + 12 * u), (X + 7 * u, y + 19 * u), (X + 21 * u, y + 3 * u)], fill=(150, 215, 255) if n > 1 else (190, 215, 205), width=max(1, int(3.4 * u)))
    d.rounded_rectangle((x0, y0, x1, y0 + h), 40 * u, fill=(11, 18, 24, 255), outline=(62, 84, 110, 255), width=max(1, int(3 * u))); d.rounded_rectangle((x0 + 3 * u, y0 + 3 * u, x1 - 3 * u, y0 + 90 * u), 37 * u, fill=(31, 42, 50)); d.rectangle((x0 + 3 * u, y0 + 60 * u, x1 - 3 * u, y0 + 130 * u), fill=(31, 42, 50))
    cx, cy = x0 + 78 * u, y0 + 66 * u; r = 42 * u; d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=q.get('col', (208, 44, 54))); d.ellipse((cx - 19 * u, cy - 24 * u, cx + 19 * u, cy + 14 * u), fill=(245, 240, 235)); d.pieslice((cx - 30 * u, cy + 8 * u, cx + 30 * u, cy + 66 * u), 200, 340, fill=(245, 240, 235))
    d.text((x0 + 140 * u, y0 + 22 * u), q['name'], font=F(47), fill=(255, 255, 255)); w = d.textlength(q['name'], font=F(47))
    if q.get('heart'): heart(x0 + 140 * u + w + 36 * u, y0 + 50 * u, 1.25 * u)
    d.text((x0 + 140 * u, y0 + 78 * u), 'typing...' if q.get('typing') is not None else q['status'], font=F(31), fill=(70, 214, 130) if q.get('typing') is not None else (150, 165, 175)); y = y0 + 154 * u
    clip = (int(x0 + 4 * u), int(y0 + 134 * u), int(x1 - 4 * u), int(y0 + h - (108 * u if q.get('bar') is not None else 6 * u)))
    for i, ((tx, me, tm, tk, ht), hh) in enumerate(zip(q['msgs'], hts)):
        an = (q.get('an') or [1] * 9)[i]; base, d0, yk = ov, d, y   # an: 0 = still outside, 1 = in place (slides in like the app)
        if an < 1: lay = Image.new('RGBA', im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay); y = y + (1 - an) * 130 * u
        w = max(d.textlength(l, font=f) for l in tx.split('\n')) + 56 * u; w = max(w, d.textlength(tx.split('\n')[-1], font=f) + 56 * u + (62 * u if ht else 0), 230 * u); bx = x1 - 26 * u - w if me else x0 + 26 * u
        d.rounded_rectangle((bx, y, bx + w, y + hh), 26 * u, fill=(18, 110, 84) if me else (47, 60, 69)); d.multiline_text((bx + 28 * u, y + 14 * u), tx, font=f, fill=(255, 255, 255), spacing=12 * u)
        if ht: heart(bx + 28 * u + d.textlength(tx.split('\n')[-1], font=f) + 34 * u, y + hh - 80 * u, 1.3 * u)
        d.text((bx + w - (72 if tk else 22) * u, y + hh - 42 * u), tm, font=ft, fill=(175, 200, 200), anchor='ra')
        if tk: ticks(bx + w - 60 * u, y + hh - 38 * u, tk)
        if an < 1:
            cut = lay.crop(clip); sh = int((1 - an) * (260 if me else -420) * u); mv_ = Image.new('RGBA', cut.size, (0, 0, 0, 0)); mv_.paste(cut, (sh, 0)); base.alpha_composite(mv_, clip[:2]); d = d0; y = yk
        y += (hh + 14 * u) * min(1, max(0, an))
    if q.get('typing') is not None:
        d.rounded_rectangle((x0 + 26 * u, y, x0 + 190 * u, y + 72 * u), 26 * u, fill=(47, 60, 69))
        for j in range(3): r = (8 + 5 * max(0, math.sin(q['typing'] * 11 - j))) * u; cx = x0 + (68 + 40 * j) * u; d.ellipse((cx - r, y + 36 * u - r, cx + r, y + 36 * u + r), fill=(205, 215, 220))
    if q.get('bar') is not None:
        yb = y0 + h - 100 * u; d.rounded_rectangle((x0 + 26 * u, yb, x1 - 128 * u, yb + 78 * u), 39 * u, fill=(31, 42, 50)); d.text((x0 + 60 * u, yb + 14 * u), q['bar'] or 'Message', font=F(39), fill=(235, 240, 242) if q['bar'] else (125, 140, 150)); cx, cy = x1 - 70 * u, yb + 39 * u
        d.ellipse((cx - 40 * u, cy - 40 * u, cx + 40 * u, cy + 40 * u), fill=(26, 178, 120)); d.polygon([(cx - 17 * u, cy - 19 * u), (cx + 23 * u, cy), (cx - 17 * u, cy + 19 * u), (cx - 9 * u, cy)], fill=(255, 255, 255))
    im.paste(ov, (0, 0), ov)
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
        if txt == 'WA': wa_card(im, pos, u); continue
        if txt == 'FOG': fog(im, pos, k); continue
        f, x, y, w = place(txt, pos, k, W, H); dr = ImageDraw.Draw(im)
        dr.text((x, y), txt, font=f, fill=(255, 255, 255), stroke_width=int(7 * u), stroke_fill=(10, 10, 16))
    im.save(d)
