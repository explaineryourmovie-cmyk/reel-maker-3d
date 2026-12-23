"""Bakes the things that fall in this reel with real physics (tools/physics.py). Run once, commit the json."""
import sys, os, math
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H + '/../../tools')
import bpy
from mathutils import Matrix, Vector, Quaternion
import physics
from rich import BEERP
S = 1.1; V = [(r * S * math.cos(a), r * S * math.sin(a), z * S - .14) for z, r in BEERP for a in [i * math.pi / 12 for i in range(24)]]
def make(rn):   # slips out of a hanging hand at table height, neck up and a little tilted
    a = rn.uniform(0, 6.28); st = Matrix.Translation((rn.uniform(.6, 1.2), rn.uniform(-.95, -.5), .85)) @ Matrix.Rotation(rn.uniform(.8, 1.9), 4, (math.cos(a), math.sin(a), 0)) @ Matrix.Rotation(rn.uniform(0, 6.28), 4, 'Z')
    return dict(start=st, vel=(rn.uniform(-1.1, -.2), rn.uniform(-.2, .3), 0), spin=(rn.uniform(-3, 3), rn.uniform(-4, 4), rn.uniform(-2, 2)), walls=[((.24, -.60, .012), (.2, .13, .024), .3), ((.36, .02, .4), (.95, .5, .8), .2)])
def score(P):
    e = P[int(1.05 * physics.FPS)]; ax = Quaternion(e[3:]) @ Vector((0, 0, 1)); mv = math.dist(P[-1][:3], P[-12][:3]); b = max(p[2] for p in P[int(.42 * 60):]); roll = math.dist(P[int(.65 * 60)][:2], e[:2])
    ang = abs(ax.x)   # seen from the side, not end on
    return 3 * math.dist(e[:2], (.50, -.66)) + 2 * max(0, .75 - ang) + 4 * mv + (0 if .09 < b < .3 else 1) + 3 * max(0, .25 - roll) + 5 * abs(ax.z) + 6 * max(0, P[int(.68 * 60)][2] - .05)
print(physics.find(H + '/bottle.json', V, make, score, n=int(sys.argv[1]) if len(sys.argv) > 1 else 40)[:2])
F = physics.Fall(H + '/bottle.json'); [print('%.2f' % t, [round(x, 2) for x in F.at(t)[0]], [round(math.degrees(x)) for x in F.at(t)[1]]) for t in (0, .2, .35, .45, .55, .7, .9, 1.1, 1.3, 1.5)]
