"""DAD CALLING, comeback + ending. Story and beats: mkplan.py. One file per place: grind.py (yard, one camera round the bag), bedroom.py (gloves + window), ring.py (final fight, girl, dad's sign on the screen)."""
from common import *
def lazy(mod, fn):
    def build(c, cam): return getattr(__import__(mod), fn)(c, cam)
    return build
def s_card(c, cam):
    """last picture: his phone, then the line"""
    world((0, 0, 0), 0); rbox((0, 3, 0), (9, .1, 9), mat('blackc', (.004, .004, .006), 0, 1), c, idx=999)
    def note(path, q):
        from PIL import Image, ImageDraw, ImageFilter
        im = Image.open(path).convert('RGB'); W, H = im.size; u = W / 1080; k = K(q, (88.0, 0.), (88.22, 1.06, 'o'), (88.4, 1.)); bz = 7 * u * math.sin((q - 88.3) * 70) * math.exp(-abs(q - 88.55) * 5); w, h = int(900 * u), int(230 * u); x, y = int((W - w) / 2 + bz), int(H * .36 - (1 - k) * 260 * u); n = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(n); d.rounded_rectangle((0, 0, w - 1, h - 1), 54 * u, fill=(38, 40, 48, 255))
        cx, cy, R_ = 118 * u, h / 2, 68 * u; d.ellipse((cx - R_, cy - R_, cx + R_, cy + R_), fill=(22, 92, 98, 255)); d.ellipse((cx - 38 * u, cy - 26 * u, cx + 38 * u, cy + 50 * u), fill=(242, 240, 236, 255)); d.pieslice((cx - 41 * u, cy - 42 * u, cx + 41 * u, cy + 34 * u), 180, 360, fill=(96, 62, 38, 255)); d.rounded_rectangle((cx - 62 * u, cy - 9 * u, cx + 16 * u, cy + 1 * u), 5 * u, fill=(96, 62, 38, 255))
        d.text((222 * u, 58 * u), 'Dad', font=F_('MontserratXB.ttf', int(58 * u)), fill=(255, 255, 255, 255)); d.text((222 * u, 134 * u), 'Missed call', font=F_('MontserratXB.ttf', int(44 * u)), fill=(255, 96, 88, 255)); d.text((w - 44 * u, 66 * u), 'now', font=F_('MontserratXB.ttf', int(34 * u)), fill=(150, 152, 162, 255), anchor='ra')
        n.putalpha(n.getchannel('A').point(lambda v: int(v * min(1, k)))); im.paste(n, (x, y), n); im.save(path)
    def upd(t, a): r = rr(t); return dict(cam=((0, -4, 0), (0, 0, 0), 40), air=dict(top=1, blur=0), post=[lambda p: note(p, r)], caps=[('CALL HIM BACK.', (.5, .56), 2.0 * K(r, (89, .94), (89.2, 1.05, 'o'), (90.5, 1.09, 'l')))] if r >= 88.99 else [], figs={})
    return upd
for i_, q_ in enumerate(sys.argv):   # --beats=26,27.5 = stills at these beats
    if q_.startswith('--beats='): sys.argv[i_:i_ + 1] = ['--times', ','.join('%.4f' % (round(bt_(float(v)) * 30) / 30) for v in q_[8:].split(','))]
R = Reel(__file__, {'grind': lazy('fury', 's_fury'), 'bedroom': lazy('bedroom', 's_bedroom'), 'ring': lazy('ring', 's_ring'), 'card': s_card}, max_smear=.0)
if __name__ == '__main__': R.main()
