"""THE BROKEN MIRROR, numbers only (no bpy): pieces, when each one is in the frame, camera, where a piece is on the screen. Used by story.py (3D) and story_join.py (the run / push-ups fly into the mirror as a piece of glass).
b = beats since WIN!. t = 200 + b * BT (pictures 4000+). The mirror between the trainings has its own pictures 5600+: TM(b)."""
import math, random, numpy as np
from shapely.geometry import Polygon, MultiPoint, box
from shapely.ops import voronoi_diagram, unary_union
BT = 60 / 118.69; WY, MZ, MW, MH = 1.0, 1.86, 1.30, 1.30
T = lambda b: 200 + b * BT; TM = lambda b: 320 + ((b - 12) if b < 20 else (b - 21.5)) * BT; BM = lambda t: (lambda q: q + 12 if q < 6.3 else q + 21.5)((t - 320) / BT)
PTS = [(-.44, .48), (.02, .52), (.47, .42), (-.50, .02), (-.17, .10), (.24, .13), (.52, -.10), (-.36, -.42), (.06, -.33), (.42, -.50)]
def cells():
    V_ = voronoi_diagram(MultiPoint(PTS), envelope=box(-2, -2, 2, 2)); fr = box(-MW / 2 + .02, -MH / 2 + .02, MW / 2 - .02, MH / 2 - .02); out = [None] * len(PTS); rn = random.Random(4)
    from shapely.geometry import Point
    for q in V_.geoms:
        for i, p in enumerate(PTS):
            if q.contains(Point(p)): out[i] = q.intersection(fr)
    return out
C = cells()
# piece -> when it is in the frame (from, to), beats
IN = {0: [(0, 17.12), (33, 99)], 6: [(0, 3.05), (33, 99)], 4: [(13, 17.0), (29, 99)], 3: [(13, 17.25), (29, 99)], 5: [(13.98, 17.05), (29.98, 99)], 7: [(29, 99)], 8: [(33, 99)], 9: [(33.98, 99)], 2: [(36, 99)], 1: [(37, 99)]}
HIT = {13: (3, 4), 29: (3, 4, 7), 33: (0, 6, 8), 36: (2,), 37: (1,)}   # these fly in together, showing what he just did
DIVE = {13.5: 5, 29.5: 5, 33.5: 9}   # we go through this piece into what he does next
def isin(i, b): return any(a <= b < z for a, z in IN[i])
def ss(x): x = max(0., min(1., x)); return x * x * (3 - 2 * x)
def cam(b):
    """behind his shoulder, always the same place, one slow push: the eye can compare"""
    s = next((q for q in (12.4, 17, 28.4, 32.4, 35.4) if q <= b < q + 1.9 or (q == 35.4 and b >= q)), 12.4); k = (b - s) / 2; k = k if b < 37 else .8 + .45 * ss((b - 37) / 4.2)
    return (-1.10 + .12 * k, -1.80 + .22 * k, 1.62), (.09, 1.0, 1.63), 39.
def screen(pts, c, asp=9 / 16):
    """(x, z) on the mirror -> 0..1 on the picture"""
    loc, tgt, fov = [np.array(q, float) for q in c]; f = tgt - loc; f /= np.linalg.norm(f); r = np.cross(f, [0, 0, 1.]); r /= np.linalg.norm(r); u = np.cross(r, f); k = 1 / math.tan(math.radians(float(c[2])) / 2); o = []
    for x, z in pts: d = np.array([x, WY, MZ + z]) - loc; w = d @ f; o.append((.5 + d @ r / w * k / 2 / asp, .5 - d @ u / w * k / 2))
    return o
def poly(ids):
    g = unary_union([C[i].buffer(.004) for i in ids]); g = max(g.geoms, key=lambda q: q.area) if g.geom_type == 'MultiPolygon' else g; return list(g.exterior.coords)
