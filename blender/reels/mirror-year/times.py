"""teaser clock. The story runs on inner time t; dad (a = 0-L) is slipped in at CUT, the story goes on at BACK. at(v) = video second -> ('t', t) or ('dad', a)"""
import numpy as np
CUT, BACK, L = 5.95, 6.4, 3.6; DX = L - (BACK - CUT); END = 26.30; DUR = END + DX
OLD = lambda t: float(np.interp(t, [0, .5, 1.32, 6.4, 8.2, 8.55], [1.05, 1.28, 2.42, 7.0, 8.2, 8.55])) if t < 8.55 else t
at = lambda v: ('t', v) if v < CUT else ('dad', v - CUT) if v < CUT + L else ('t', v - DX)
vid = lambda t: t if t < CUT + .4 else t + DX   # inner second -> video second
black = lambda t: 20.70 <= t < 21.225 or t >= 23.755
def need(fps=24):
    """picture numbers: inner frame, or 2000 + dad frame"""
    out = []
    for i in range(int(DUR * fps)):
        k, t = at(i / fps)
        if k == 'dad': out.append(2000 + int(round(t * fps))); continue
        if black(t): continue
        n = int(round(t * fps))
        if 1.75 < t < 5.9 and n % 12: continue
        out.append(n)
    return sorted(set(out))
if __name__ == '__main__':
    import sys; N = need(); k, n = int(sys.argv[1]), int(sys.argv[2]); print(','.join(map(str, N[k::n])))
