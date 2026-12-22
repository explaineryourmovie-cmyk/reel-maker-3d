"""Named film lights for any stickman set (2026-12-22, light judge). Each one has ONE job; say which story point it serves before adding it.
from lightkit import *   (after reelkit). All return the light, so energy and colour can be keyed: L.data.energy, L.data.color.
Order for a scene: 1) dim() the flat fill, 2) one pool() on the story point, 3) rim() from the side of the window or lamp behind them, 4) colour contrast: warm where love or hope is, cool elsewhere."""
from stick_stage import *
WARM, GOLD, COLD, PHONE, HOPE = (1, .74, .44), (1, .66, .32), (.42, .56, 1), (.5, .72, 1), (1, .7, .42)
def pool(c, lamp, on, e=70, col=WARM, ang=70, soft=.06):
    """cone from a lamp you can SEE down onto the story point (plate, desk, bin). Small soft = clear shadow edge"""
    return light('SPOT', lamp, on, e, col, soft, c, ang, .75)
def rim(c, frm, on, e=160, col=COLD, ang=45, soft=.12):
    """from behind, on the side of the real window or street lamp: cuts the figure out of the wall. No grey sheen on wet floors"""
    o = light('SPOT', frm, on, e, col, soft, c, ang, .5); o.visible_glossy = False; return o
def beam(c, frm, on, e=1200, col=GOLD, ang=40, soft=.04):
    """hard sun or hallway light that lays a long shape on the floor and points at the story"""
    return light('SPOT', frm, on, e, col, soft, c, ang, .25)
def dim(c, k, names=('AREA',)):
    """turn every fill of this set down to k. Call it BEFORE adding pools and rims. Lights keyed per frame in upd() must be changed there"""
    for o in c.objects:
        if o.type == 'LIGHT' and o.data.type in names: o.data.energy *= k
