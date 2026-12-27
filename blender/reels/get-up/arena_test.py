"""the killshot punch in fight_hall, any camera. python3 arena_test.py out.png azimuth(0 = front) [warm] [rs] [spp]"""
import killshot
from arena import *
def build(c, az, warm):
    keep = killshot.dc_hall, killshot.canvas_; killshot.dc_hall, killshot.canvas_ = lambda c: None, lambda rg: None
    try: d = killshot.build(c)
    finally: killshot.dc_hall, killshot.canvas_ = keep
    fight_hall(c, warm, front=az != 0)
    if az: a = az * D; d['cam'] = ((-.4 + 1.9 * math.sin(a), .2 - 1.9 * math.cos(a), RH + .5), (-.4, .05, RH + 1.25), 62); d['roll'] = 0
    if az: d['post'] = d['post'][:-1]   # clouds() is drawn for the front camera
    if warm: d['post'] = d['post'] + [warm_grade]
    return d
if __name__ == '__main__': n = [int(q) for q in sys.argv[3:] if q.isdigit()]; picture_of(lambda c: build(c, float(sys.argv[2]), 'warm' in sys.argv), sys.argv[1], *(n or [1, 8]))
