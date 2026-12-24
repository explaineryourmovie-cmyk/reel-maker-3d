"""the song under this part. r = song beats after the drop (= picture beats). The bars 50.5-58.5 are left out in the picture (common.py CA, CB).
The song itself is NOT cut there: it runs straight on, eight beats behind but exactly on the beat, and jumps to its place at JN, deep inside the dip:
the big hit (60) knocks the song under, he falls with his heartbeat, it holds its breath in the last half beat and comes back all at once on 63.75."""
import numpy as np
CA, CB, BEAT, DROP = 50.5, 58.5, .508, 35.135
JN, XF = 61.6, .60      # song join and the length of its crossfade in beats
def song_shape(r):
    """(share that is dull, volume) at song beat r, 16 to 89.5"""
    r = np.asarray(r, float)
    return np.interp(r, [60.0, 60.35, 63.70, 63.74], [0, .96, .96, 0]), np.interp(r, [59.98, 60.08, 60.5, 61.2, 62.1, 62.8, 63.2, 63.70, 63.74, 88.4, 89.5], [1, .55, .34, .12, .12, .20, .03, .03, 1, 1, .55])
def song_bed(song_at, src, dur, sr):
    """the song for this part, without the volume curve"""
    tl = lambda q: (q - 16 - (CB - CA if q >= CB else 0)) * BEAT; N = int(round(dur * sr)); n0, xf = int(tl(JN) * sr), int(XF * BEAT * sr); s1, s2 = song_at(src, DROP + 16 * BEAT, (n0 + xf) / sr + .1), song_at(src, DROP + JN * BEAT, (N - n0) / sr + .1); w = np.sin(np.linspace(0, np.pi / 2, xf))[:, None]
    return np.concatenate([s1[:n0], s1[n0:n0 + xf] * np.cos(np.linspace(0, np.pi / 2, xf))[:, None] + s2[:xf] * w, s2[xf:]])[:N]
