"""Live messenger card, drawn over a finished frame. Never show a finished screenshot: slide the card in (dy), type the text in the message bar (bar), let each bubble
slide in (an: 0-1 per message), change the ticks (1 -> 2), show the dots (typing=seconds) and then the answer. Every message stays readable for 1.2 s.
q: name, status, heart, col, msgs [(text, me 1 / other 0 / system line 2, time, ticks 0-2, heart)], an, typing, bar, body (fixed height), y, dy. u = frame width / 1080"""
import math, os
FI = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'fonts', 'Inter560.ttf')
def wa_card(im, q, u):
    """chat that reads like the real app. q: name, status, heart, msgs [(text, me, time, ticks 0/1/2, heart)], typing (seconds or None), bar (typed text or None), y, dy, rows (fixed height)"""
    from PIL import Image, ImageDraw, ImageFont, ImageFilter
    W, H = im.size; F = lambda s: ImageFont.truetype(FI, int(s * u)); x0, x1, y0 = 120 * u, 960 * u, q.get('y', 88) * u + q.get('dy', 0) * u; f, ft = F(45), F(27)
    hts = [(58 * (m[0].count('\n') + 1) + 62) * u if m[1] < 2 else 66 * u for m in q['msgs']]; body = max(sum(h + 14 * u for h in hts) + (84 * u if q.get('typing') is not None else 0), q.get('body', 0) * u); h = 132 * u + 22 * u + body + (112 * u if q.get('bar') is not None else 8 * u)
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
        if me == 2:   # grey system line in the middle
            w = d.textlength(tx, font=F(32)) + 60 * u; bx = (x0 + x1 - w) / 2; d.rounded_rectangle((bx, y, bx + w, y + 60 * u), 22 * u, fill=(30, 41, 49)); d.text((bx + 30 * u, y + 11 * u), tx, font=F(32), fill=(255, 196, 92))
            if an < 1: k_ = lay.getchannel('A').point(lambda v: int(v * max(0, min(1, an)))); lay.putalpha(k_); base.alpha_composite(lay); d = d0; y = yk
            y += hh + 14 * u; continue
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
