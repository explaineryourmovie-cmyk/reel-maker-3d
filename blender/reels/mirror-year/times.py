"""teaser clock. The story runs on inner time t; dad (a = 0-L) is slipped in at CUT, the story goes on at BACK. at(v) = video second -> ('t', t) or ('dad', a)"""
import numpy as np
CUT, BACK, L = 5.95, 6.4, 3.6; DX = L - (BACK - CUT); BURST = 19.71; END = 25.40; DUR = END + DX
OLD = lambda t: float(np.interp(t, [0, .5, 1.32, 6.4, 8.2, 8.55], [1.05, 1.28, 2.42, 7.0, 8.2, 8.55])) if t < 8.55 else t
at = lambda v: ('t', v) if v < CUT else ('dad', v - CUT) if v < CUT + L else ('t', v - DX)
vid = lambda t: t if t < CUT + .4 else t + DX   # inner second -> video second
black = lambda t: t >= BURST + 4.95
def need(fps=24):
    """picture numbers: inner frame, 2000 + dad frame, or 3000 + date frame (date31.py)"""
    out = []
    for i in range(int(DUR * fps)):
        k, t = at(i / fps)
        if k == 'dad': out.append(2000 + int(round(t * fps))); continue
        if black(t): continue
        if t >= BURST: out.append(3000 + int((t - BURST) * fps + .5)); continue
        n = int(round(t * fps))
        if fps == 24 and 1.75 < t < 5.9 and n % 12: continue
        out.append(n)
    return sorted(set(out))
if __name__ == '__main__':
    import sys; N = need(); k, n = int(sys.argv[1]), int(sys.argv[2]); print(','.join(map(str, N[k::n])))
