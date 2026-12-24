"""the song under this part. r = song beats after the drop; the bars 50.5-58.5 are left out in song and picture (common.py CA, CB)"""
import os, sys
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../did-you-eat'))
CA, CB, BEAT, DROP = 50.5, 58.5, .508, 35.135
def song_shape(r):
    """(share that is dull, volume) at song beat r, 16 to 90.5: nothing dull, softer under the last card"""
    return np.zeros_like(np.asarray(r, float)), np.interp(r, [87.6, 88.2, 90.5], [1, .45, .35])
def song_bed(song_at, src, dur, sr):
    """the song for this part with these bars left out, joined on the beat over 256 samples"""
    n1, N, xf = int((CA - 16) * BEAT * sr), int(round(dur * sr)), 256; s1, s2 = song_at(src, DROP + 16 * BEAT, (n1 + xf) / sr + .1), song_at(src, DROP + CB * BEAT, (N - n1) / sr + .1); w = np.linspace(0, 1, xf)[:, None]
    return np.concatenate([s1[:n1], s1[n1:n1 + xf] * (1 - w) + s2[:xf] * w, s2[xf:]])[:N]
