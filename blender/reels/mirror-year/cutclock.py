"""CLOCK OF THE CUT-DOWN (31 Dec): V = second of the reel. drop 20.98, WIN! 22.49 (teaser: 21.35 and 22.86). The basin got 3 beats more (SH): he really throws up (vomit.py, 9700+), after it everything runs on the older clock + SH"""
import numpy as np
FPS = 30; B = 60 / 118.69; SH = 3 * B; DROP0 = 19.468; DROP = DROP0 + SH; VOM = 2.585; CHAT = 4.60; DAD, DADA = 8.45, .75; THROW, THRA = 11.30, .08; DASH = 12.90; BATH = 13.94; WIN = 20.978 + SH; END = 21.75 + SH
_v = [13.94, 14.44, 15.02, 16.0, 16.85, 17.5, 18.2, 19.30, 19.468, 30]; _i = [10.64, 11.05, 12.35, 13.45, 14.45, 15.6, 16.72, 18.02, 18.2, 28.732]
def inner(v):
    """v = second on the OLDER clock (without SH), as s_bath in draft.py uses it"""
    from scipy.interpolate import PchipInterpolator as Pc
    return float(Pc(_v, _i)(v)) if v < DROP0 else v - DROP0 + 18.2
def pic(v):
    """number of the picture for second v"""
    f = lambda x: int(x * FPS + .5)
    if v < CHAT + .4: return 7000 + f(v)
    if v < DAD: return 7000 + f(CHAT + .4)
    if v < THROW - 1e-6: return 2000 + f(v - DAD + DADA)
    if v < DASH - 1e-6: return 8000 + f(v - THROW + THRA)
    if v < BATH - 1e-6: return 9000 + f(v - DASH)
    if v < BATH + VOM - 1e-6: return 9700 + f(v - BATH)
    if v < WIN - 1e-6: return 9100 + f(v - SH - BATH)
    return 3001 + f(v - WIN)
def need(): return sorted({pic(i / FPS) for i in range(int(END * FPS))})
if __name__ == '__main__': print(','.join(str(n) for n in need() if not 7000 <= n < 8000))
