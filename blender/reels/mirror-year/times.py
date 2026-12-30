"""teaser clock. OLD(video second) -> second of the acting; need(fps) -> video frames that must be drawn (not black, thin under the phone)"""
import numpy as np
OLD = lambda t: float(np.interp(t, [0, .5, 1.32, 6.4, 8.2, 8.55], [1.05, 1.28, 2.42, 7.0, 8.2, 8.55])) if t < 8.55 else t
def need(fps=24):
    out = []
    for i in range(int(25.9 * fps)):
        t = i / fps
        if 20.04 <= t < 21.23 or 21.92 <= t < 22.24 or t >= 23.755: continue
        if 1.75 < t < 6.2 and i % 12: continue
        out.append(i)
    return out
if __name__ == '__main__':
    import sys; N = need(); k, n = int(sys.argv[1]), int(sys.argv[2]); print(','.join(map(str, N[k::n])))
