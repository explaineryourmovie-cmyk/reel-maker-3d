"""which pictures the story after WIN! needs (no bpy). python3 story_need.py -> n1,n2,..."""
from glass import *
def num(b, mir=False, fps=30): return int(5000 + (TM(b) - 300) * fps + .5) if mir else int(4000 + b * BT * fps + .5)
def need(fps=30):
    o = set(); f = lambda a, b, m: o.update(range(num(a, m, fps), num(b, m, fps)))
    [f(a, b, False) for a, b in ((1.5, 13), (13.5, 17), (18, 29), (29.5, 33), (33.5, 36), (37, 57))]; [f(a, b, True) for a, b in ((12.5, 14), (17, 18), (28.5, 30), (32.5, 34), (35.5, 37))]; return sorted(o)
if __name__ == '__main__': print(','.join(map(str, need())))
