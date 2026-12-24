"""One clock for pictures, sound and plan. R = beats of the song since the first frame, r = beats of the story (slower where the picture is in slow motion). No bpy here"""
BEAT = .508; N0 = 275; N = 336; END = 32 - 213 / 30 / BEAT;
rt0 = lambda t: END + (t - N0 / 30) / BEAT       # seconds -> beats of the story, without slow motion (sign bake, phone pictures)
tr0 = lambda r: N0 / 30 + (r - END) * BEAT
SLOW = [(-1, -1), (5, 5), (7, 6), (11, 10), (12, 10.6), (15, 11), (16, 12.5), (17, 13), (30, 26)]   # (beat of the song, beat of the story). Half speed when he sees the kiss, nearly still on his face after NO, fast into the boot on beat 16 and half speed out of it. Every change of speed is a cut on a beat
def pl(x, L, a, b): i = max(0, min(len(L) - 2, sum(q[a] <= x for q in L) - 1)); p, q = L[i], L[i + 1]; return p[b] + (x - p[a]) * (q[b] - p[b]) / (q[a] - p[a])
RB = lambda t: END + 4 + (t - N / 30) / BEAT       # seconds -> beats of the song
tb = lambda R: N / 30 + (R - END - 4) * BEAT
rt = lambda t: pl(RB(t), SLOW, 0, 1)       # seconds -> beats of the story
tr = lambda r: tb(pl(r, SLOW, 1, 0))
