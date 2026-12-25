"""python3 join.py <sound folder> <song.wav> <out.mp4> [first frame] [last frame] [--size 540|1080] [--mb 28] [--mute]
Puts the finished parts into one video: pictures from PARTS (later lines win where they overlap, so a fix is one more line; small drafts and full parts may be mixed), song + sounds from sfx.py. The song itself never goes into the repo.
--mb = biggest file size in megabytes (two passes); without it: quality 17."""
import os, subprocess, sys, tempfile
HERE = os.path.dirname(os.path.abspath(__file__)); FPS = 30
PARTS = [('out/open_draft.mp4', 0, 393), ('out/open_fix_a.mp4', 60, 93), ('out/open_fix_b.mp4', 205, 232), ('out/open_fix_c.mp4', 364, 393), ('out/open_smoke_a.mp4', 22, 62), ('out/open_smoke_b.mp4', 222, 250),
         ('out/open_boy.mp4', 324, 363), ('out/open_burst.mp4', 364, 393), ('out/open_hits.mp4', 336, 393),   # the opening (scene_open.py)
         ('out/h_draft2.mp4', 394, 833),                                         # the grind (scene_grind.py)
         ('pay/out/pay_full.mp4', 834, 1121), ('pay/out/pay_859.mp4', 859, 859),   # payday; pay_859 = one cleaned picture
         ('out/home_full.mp4', 1122, 1427), ('out/home_in.mp4', 1156, 1188), ('out/home_hand.mp4', 1282, 1298)]  # dinner; no rain indoors, nobody vanishes at the edge
def pieces(a, b):
    """[(file, first picture in the file, how many)] for the pictures a to b of the reel"""
    who = {}
    for f, x, y in PARTS:
        if os.path.exists(os.path.join(HERE, f)): who.update({k: (f, k - x) for k in range(x, y + 1)})
    miss = [k for k in range(a, b + 1) if k not in who]; assert not miss, 'no picture for frames %d to %d (%d missing)' % (miss[0], miss[-1], len(miss)); out = []
    for k in range(a, b + 1):
        f, i = who[k]
        if out and out[-1][0] == f and out[-1][1] + out[-1][2] == i: out[-1][2] += 1
        else: out.append([f, i, 1])
    return out
if __name__ == '__main__':
    av = sys.argv[1:]; opt = lambda k, d=None: av[av.index(k) + 1] if k in av else d; pos = [v for i, v in enumerate(av) if not v.startswith('--') and (i == 0 or av[i - 1] not in ('--size', '--mb'))]
    fo, song, out = pos[:3]; a, b = (int(v) for v in (pos[3:5] or (0, 1427))); P = pieces(a, b); W = int(opt('--size', 1080)); n = b - a + 1; tmp = tempfile.mkdtemp(); wav = tmp + '/s.wav'; print('%d pictures from %d pieces' % (n, len(P)), P)
    for f, i, k in P:   # every part must really hold the pictures it promises
        c = int(subprocess.run(['ffprobe', '-v', 'error', '-count_packets', '-select_streams', 'v:0', '-show_entries', 'stream=nb_read_packets', '-of', 'csv=p=0', os.path.join(HERE, f)], capture_output=True, text=True, check=True).stdout.strip().strip(',')); assert i + k <= c, '%s has %d pictures, needs %d' % (f, c, i + k)
    subprocess.run([sys.executable, HERE + '/sfx.py', fo, song, wav, '%.5f' % (a / FPS), '%.5f' % ((b + 1) / FPS)], check=True)
    fl = ''.join('[%d:v]trim=start_frame=%d:end_frame=%d,setpts=PTS-STARTPTS,scale=%d:%d:flags=lanczos,setsar=1,format=yuv420p[v%d];' % (j, i, i + k, W, W * 16 // 9, j) for j, (f, i, k) in enumerate(P)) + ''.join('[v%d]' % j for j in range(len(P))) + 'concat=n=%d:v=1:a=0,setpts=N/(%d*TB),fps=%d[v]' % (len(P), FPS, FPS)
    base = ['ffmpeg', '-nostdin', '-v', 'error', '-y'] + sum((['-i', os.path.join(HERE, f)] for f, _, _ in P), []) + ['-i', wav, '-filter_complex', fl, '-map', '[v]', '-c:v', 'libx264', '-preset', 'slow', '-pix_fmt', 'yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-r', str(FPS)]; snd = ['-map', '%d:a' % len(P), '-af', 'aresample=192000,alimiter=level=false:limit=0.74:attack=1.5:release=60,aresample=48000', '-c:a', 'aac', '-b:a', '256k', '-movflags', '+faststart', '-t', '%.5f' % (n / FPS)]
    if opt('--mb'):
        br = '%dk' % int(float(opt('--mb')) * 8000 / (n / FPS) - 270); q = ['-b:v', br, '-maxrate', '%dk' % (int(br[:-1]) * 2), '-bufsize', '%dk' % (int(br[:-1]) * 4), '-passlogfile', tmp + '/p']
        subprocess.run(base + q + ['-pass', '1', '-an', '-f', 'null', '-'], check=True); subprocess.run(base + q + ['-pass', '2'] + snd + [out], check=True)
    else: subprocess.run(base + ['-crf', '17' if W == 1080 else '19'] + snd + [out], check=True)
    c = int(subprocess.run(['ffprobe', '-v', 'error', '-count_packets', '-select_streams', 'v:0', '-show_entries', 'stream=nb_read_packets', '-of', 'csv=p=0', out], capture_output=True, text=True, check=True).stdout.strip().strip(',')); assert c == n, '%d pictures came out instead of %d' % (c, n)   # a piece of one single picture once swallowed its neighbour
    print(out, '%.1f MB, %.2f s' % (os.path.getsize(out) / 1e6, n / FPS))
