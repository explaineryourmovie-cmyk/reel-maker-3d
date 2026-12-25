"""Clocks for shots that are stretched after they were built ("rushed in the middle, hard to catch up", 2026-12-25): the shot keeps all its keys, the clock says which key beat is on at a beat of the film.
Picture (scene_grind.py) and sound (sfx_grind.py) read the same clock, so they cannot drift apart. DOOR(b) = the key beat at film beat b, DOOR.at(k) = the film beat of a key.
Poses and camera run on the key clock. Rain, splashes, dust, drops and shakes keep REAL time: age = (film beat - CLOCK.at(key)) * BEAT, or the whole street would look like slow motion."""
class Clock:
    def __init__(s, *p):
        s.p, s.m = p, {}; X, Y = [q[0] for q in p], [q[1] for q in p]; n = len(p); d = [(Y[i + 1] - Y[i]) / (X[i + 1] - X[i]) for i in range(n - 1)]; assert min(d) > 0, 'a clock never stands still or runs back'
        s.X, s.Y, s.g = X, Y, [d[0]] + [3 * (X[i + 1] - X[i - 1]) / ((2 * X[i + 1] - X[i] - X[i - 1]) / d[i - 1] + (X[i + 1] + X[i] - 2 * X[i - 1]) / d[i]) for i in range(1, n - 1)] + [d[-1]]   # speeds that never overshoot, so no jerk where two speeds meet
    def __call__(s, b):
        X, Y, g = s.X, s.Y, s.g
        if b <= X[0]: return Y[0] + (b - X[0])
        if b >= X[-1]: return Y[-1] + (b - X[-1])
        i = max(j for j in range(len(X) - 1) if b >= X[j]); h = X[i + 1] - X[i]; w = (b - X[i]) / h
        return (2 * w ** 3 - 3 * w * w + 1) * Y[i] + (w ** 3 - 2 * w * w + w) * h * g[i] + (3 * w * w - 2 * w ** 3) * Y[i + 1] + (w ** 3 - w * w) * h * g[i + 1]
    def at(s, k):
        if k not in s.m:
            lo, hi = s.X[0] - 9, s.X[-1] + 9
            for _ in range(44): mi = (lo + hi) / 2; lo, hi = (mi, hi) if s(mi) < k else (lo, mi)
            s.m[k] = (lo + hi) / 2
        return s.m[k]
#              film   key
DOOR = Clock((5.50, 5.50), (6.10, 5.92), (6.88, 6.42), (7.00, 6.50),    # he runs up, one clear stride after the other
             (7.50, 6.75), (8.00, 6.985), (8.45, 7.30),                 # knock on 7, knock on 7.5, on 8 the door opens and there is light
             (9.00, 7.58), (9.50, 7.80), (9.90, 7.94), (10.0, 8.00),    # he holds the box out, the customer takes hold of it, on 10 it is torn away
             (11.0, 9.00), (11.6, 9.55))                                # his open palm, on 11 the door slams
HILL = Clock((14.40, 16.70), (15.0, 17.0), (16.0, 17.5), (17.0, 18.0),  # one heavy step on every beat instead of two
             (17.5, 18.5), (18.0, 19.0), (19.0, 20.0), (19.5, 20.47),   # the foot slips, on 18 both knees, he slides back, on 19 hand and foot into the road
             (20.7, 20.83), (21.0, 21.0), (22.0, 22.0), (22.7, 22.7))   # time almost stands still while he looks at the photo; 21 his hand on the bar, 22 the engine
