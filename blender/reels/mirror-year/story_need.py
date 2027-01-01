"""which pictures the story after WIN! needs (no bpy). python3 story_need.py -> n1,n2,..."""
from glass import *
def num(b, mir=False, fps=30): return int(5000 + (TM(b) - 300) * fps + .5) if mir else int(4000 + b * BT * fps + .5)
def need(fps=30):
    o = set(); f = lambda a, b, m: o.update(range(num(a, m, fps), num(b, m, fps)))
    [f(a, b, False) for a, b in ((1.5, 13), (13.5, 17), (18, 25), (29.5, 33), (37, 58))]; [f(a, b, True) for a, b in ((12.3, 14.1), (17, 18), (28.3, 30.1), (32.3, 34.1), (35.9, 37))]; o.update(range(6750, 6841)); o.update(range(6900, 6931)); return sorted(o)   # 6750+ the long comeback run, 6900+ the hug goes on
if __name__ == '__main__': print(','.join(map(str, need())))
