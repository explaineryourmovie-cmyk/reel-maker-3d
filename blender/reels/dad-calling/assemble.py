"""Joins the three parts into the finished reel: python3 assemble.py <song.mp3> <out folder> <opening frames|mp4> <opening sfx.wav> <dad ..> <dad sfx.wav> <end ..> <end sfx.wav>
One song bed under everything (no gap at the joins), every part's sounds on top, then full_1080.mp4 / _post.mp4 / _preview.mp4. r = beats, 0 = dad's grab = song 35.135 s."""
import os, subprocess, sys, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mix import SR, BEAT, rd, song_at, lp, master, save, song_shape
PARTS = (275, 320, 800); START, CUT, SKIP = 18.868, 55.455, 8.128   # song second of frame 0; at CUT the song jumps SKIP seconds ahead (16 beats)
TOT = sum(PARTS) / 30
def bed(song):
    """the song with its one splice, 8 ms cross-fade on the beat"""
    n1 = CUT - START; a, c = song_at(song, START, n1 + .008), song_at(song, CUT + SKIP - .0, TOT - n1); k = int(.008 * SR); N = int(round(TOT * SR)); o = np.zeros((N, 2), np.float32); i = int(round(n1 * SR)); a = a[:i + k]; w = np.ones(len(a)); w[-k:] = np.linspace(1, 0, k); o[:len(a)] += a * w[:, None]; w = np.ones(len(c)); w[:k] = np.linspace(0, 1, k); c = (c * w[:, None])[:N - i]; o[i:i + len(c)] += c; return o
def shape(r):
    """dull share and volume of the song by story beat"""
    d, v = song_shape(np.where(r < 7, r, 7.)); d2 = np.interp(r, [25.6, 26.4, 31.6, 32, 45.4, 45.9, 47.9, 48], [0, .55, .55, 0, 0, .7, .7, 0]); v2 = np.interp(r, [25.6, 26.4, 31.75, 31.8, 31.99, 32, 47.72, 47.78, 47.99, 48, 58.6, 60], [1, .8, .8, .06, .06, 1, 1, .06, .06, 1, 1, .0]); return np.maximum(d, d2), v * v2
def main():
    song, out = sys.argv[1:3]; V_ = sys.argv[3::2]; X = sys.argv[4::2]; os.makedirs(out, exist_ok=True); s = bed(song) * .8; N = len(s); r = (np.arange(N) / SR + START - 35.135) / BEAT; d, v = shape(r); s = (s * (1 - d)[:, None] + lp(s, 900) * .85 * d[:, None]) * v[:, None]; fx = np.zeros_like(s); at = 0; GAIN = (1.40, 1.67, 1.)   # stored divided by the peak; dad's sfx.wav is stored 1.67 below its mix level
    for p, x, g in zip(PARTS, X, GAIN): q = rd(x) * g; n = int(p / 30 * SR); q = q[:n + int(.15 * SR)]; f = int(.15 * SR); len(q) > n and q.__setitem__(slice(n, None), q[n:] * np.linspace(1, 0, len(q) - n)[:, None]); i = int(at / 30 * SR); q = q[:N - i]; fx[i:i + len(q)] += q; at += p
    save(out + '/full_audio.wav', master(s + fx)); L = []
    for i, p in enumerate(V_): L += ['-framerate', '30', '-start_number', '0', '-i', p + '/f%05d.png'] if os.path.isdir(p) else ['-i', p]
    ff = lambda *a: subprocess.run(['ffmpeg', '-v', 'error', '-y', *a], check=True); k = len(V_)
    ff(*L, '-i', out + '/full_audio.wav', '-filter_complex', ''.join('[%d:v]fps=30,scale=1080:1920,trim=end_frame=%d,setpts=PTS-STARTPTS,setsar=1[v%d];' % (i, PARTS[i], i) for i in range(k)) + ''.join('[v%d]' % i for i in range(k)) + 'concat=n=%d:v=1,unsharp=5:5:0.4[v]' % k, '-map', '[v]', '-map', '%d:a' % k, '-c:v', 'libx264', '-preset', 'slow', '-crf', '16', '-tune', 'animation', '-maxrate', '16M', '-bufsize', '32M', '-pix_fmt', 'yuv420p', '-af', 'loudnorm=I=-14:TP=-1:LRA=11', '-ar', '48000', '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', out + '/full_1080.mp4')
    ff('-i', out + '/full_1080.mp4', '-vf', 'scale=540:960', '-c:v', 'libx264', '-preset', 'slow', '-b:v', '1200k', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '128k', '-movflags', '+faststart', out + '/full_540.mp4')
if __name__ == '__main__': main()
