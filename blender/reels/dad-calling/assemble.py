"""Joins the three parts into the finished reel (version 2): python3 assemble.py <song.mp3> <out folder> <opening frames|mp4> <opening sfx.wav>:<gain> <dad ..> <dad sfx.wav>:<gain> <end ..> <end sfx.wav>:<gain>
gain = the "sfx peak" that part's mix.py prints (sfx.wav is stored divided by it when it is above 1). One song bed runs under everything, every part shapes its own stretch (song_shape), then full_1080.mp4 / full_540.mp4. r = beats, 0 = dad's grab = song 35.135 s.
The hug's words are not in the dad pictures: run words.py on a COPY of his frames folder first."""
import importlib.util, os, subprocess, sys, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from mix import SR, BEAT, rd, song_at, lp, master, save, song_shape
def load(name, path): q = importlib.util.spec_from_file_location(name, path); m = importlib.util.module_from_spec(q); q.loader.exec_module(m); return m
def frames(p): return len([f for f in os.listdir(p) if f[0] == 'f' and f.endswith('.png')]) if os.path.isdir(p) else int(subprocess.check_output(['ffprobe', '-v', 'error', '-count_packets', '-select_streams', 'v', '-show_entries', 'stream=nb_read_packets', '-of', 'csv=p=0', p]).decode().strip().strip(','))
def main():
    song, out = sys.argv[1:3]; V_ = sys.argv[3::2]; X = [q.rsplit(':', 1) for q in sys.argv[4::2]]; os.makedirs(out, exist_ok=True); PARTS = [frames(p) for p in V_]; OP = load('opmix', HERE + '/../dad-calling-opening/mix.py'); EN = load('endbed', HERE + '/../dad-calling-end/songbed.py')
    n = [int(round(sum(PARTS[:i + 1]) / 30 * SR)) - int(round(sum(PARTS[:i]) / 30 * SR)) for i in range(3)]; t0 = 35.135 - 213 / 30 - PARTS[0] / 30; t2 = t0 + (PARTS[0] + PARTS[1]) / 30; slip = t2 - (35.135 + 16 * BEAT); print('frames', PARTS, 'song from %.3f, end part %.1f ms after its beat' % (t0, slip * 1000))
    a = song_at(song, t0, (n[0] + n[1]) / SR + .1); c = EN.song_bed(lambda p, t, d: song_at(p, t + slip, d), song, n[2] / SR + .02, SR)[:n[2]]; N = sum(n); s = np.concatenate([a[:n[0] + n[1]], c]) * .8
    r = (np.arange(n[0] + n[1]) / SR + t0 - 35.135) / BEAT; e = 16 + slip / BEAT + np.arange(n[2]) / SR / BEAT; e = np.where(e < EN.CA, e, e + EN.CB - EN.CA); D = [OP.song_shape(r[:n[0]]), song_shape(r[n[0]:]), EN.song_shape(e)]; cut = [320, 900, 900]; o = np.zeros_like(s); at = 0
    for i in range(3): d, v = [np.asarray(q, np.float32)[:, None] for q in D[i]]; g = s[at:at + n[i]]; o[at:at + n[i]] = (g * (1 - d) + (lp(s, cut[i])[at:at + n[i]] * (1.15 if i == 0 else .8) * d if d.any() else 0)) * v; at += n[i]
    s, fx, at = o, np.zeros_like(o), 0
    for k, (x, g) in enumerate(X): q = rd(x) * float(g); f = int(.15 * SR); q = q[:n[k] + f]; len(q) > n[k] and q.__setitem__(slice(n[k], None), q[n[k]:] * np.linspace(1, 0, len(q) - n[k])[:, None]); q = q[:N - at]; fx[at:at + len(q)] += q; at += n[k]
    save(out + '/full_audio.wav', master(s + fx)); L = []
    for i, p in enumerate(V_): L += ['-framerate', '30', '-start_number', '0', '-i', p + '/f%05d.png'] if os.path.isdir(p) else ['-i', p]
    ff = lambda *a: subprocess.run(['ffmpeg', '-v', 'error', '-y', *a], check=True); k = len(V_)
    ff(*L, '-i', out + '/full_audio.wav', '-filter_complex', ''.join('[%d:v]fps=30,scale=1080:1920,trim=end_frame=%d,setpts=PTS-STARTPTS,setsar=1[v%d];' % (i, PARTS[i], i) for i in range(k)) + ''.join('[v%d]' % i for i in range(k)) + 'concat=n=%d:v=1,unsharp=5:5:0.4[v]' % k, '-map', '[v]', '-map', '%d:a' % k, '-c:v', 'libx264', '-preset', 'slow', '-crf', '16', '-tune', 'animation', '-maxrate', '16M', '-bufsize', '32M', '-pix_fmt', 'yuv420p', '-af', 'loudnorm=I=-14:TP=-1:LRA=11', '-ar', '48000', '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', out + '/full_1080.mp4')
    ff('-i', out + '/full_1080.mp4', '-vf', 'scale=540:960', '-c:v', 'libx264', '-preset', 'slow', '-b:v', '1200k', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '128k', '-movflags', '+faststart', out + '/full_540.mp4')
if __name__ == '__main__': main()
