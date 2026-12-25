"""A render machine that crashed leaves holes. Then every later picture ran ahead of the song and nobody saw it (all-good grind, 2026-12-25: 430 of 440 pictures, the run was green).
usage: python3 clip_holes.py <folder with f%05d.png> <first> <last> <done/name>     fills every hole with the nearest picture, so the clip stays in time with the song, and writes <done/name>.missing.txt with the numbers to draw again"""
import os, shutil, sys
d, a, b, o = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]; p = lambda f: os.path.join(d, 'f%05d.png' % f); have = [f for f in range(a, b + 1) if os.path.exists(p(f))]; miss = [f for f in range(a, b + 1) if f not in have]
if not have: sys.exit('no picture at all in ' + d)
for f in miss: shutil.copy(p(min(have, key=lambda h: (abs(h - f), h))), p(f))
if miss: open(o + '.missing.txt', 'w').write('%d of %d pictures are missing (a machine crashed, look into its log for the reason). Each hole shows its neighbour. Draw again: %s\n' % (len(miss), b - a + 1, ','.join(map(str, miss))))
print('%d pictures, %d holes' % (len(have), len(miss)), miss[:20])
