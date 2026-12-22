"""Check the FINISHED video (2026-12-22). Runs in the render workflow after the stitch; the video is always saved, a FAIL turns the run red.
usage: python3 video_check.py final.mp4 [--dump dump.json] [--post final_post.mp4] [--preview final_preview.mp4] [--plan plan.json]     exit 1 on FAIL
Codes: SIZE, SILENT START, LOUDNESS, SOUND LENGTH, FROZEN, BLACK, FLASHES, GLITCH FRAME, HERO UNCLEAR, TOO DARK, FILE.
Speed: about 15 s for a 40 s reel. Numbers only: it cannot tell if the story lands or if the music fits."""
import json, re, subprocess, sys, os
import numpy as np
from concurrent.futures import ThreadPoolExecutor
W, H = 216, 384
def ff(*a): return subprocess.run(['ffmpeg', '-hide_banner', '-nostats', *a], capture_output=True)
def frames(p):
    r = subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-vf', 'scale=%d:%d:flags=area' % (W, H), '-f', 'rawvideo', '-pix_fmt', 'gray', '-'], capture_output=True).stdout
    return np.frombuffer(r, np.uint8).reshape(-1, H, W)
def runs(fl):
    out, a = [], None
    for i, f in enumerate(list(fl) + [False]):
        if f and a is None: a = i
        if not f and a is not None: out.append((a, i)); a = None
    return out
def picture(pairs, plan):
    """pairs = [(grey image, dump frame)]. Is the hero readable and the picture bright enough, per place? Used on test stills before the render and on the final video"""
    from story_gates import proj
    F, N, con, dark = [], [], {}, {}; hn = plan.get('hero', 'hero')
    for g, fr in pairs:
        H_, W_ = g.shape; yy, xx = np.mgrid[0:H_, 0:W_]; dark.setdefault(fr['set'], []).append(float(np.percentile(g, 90)))
        if hn not in fr['figs'] or (fr.get('flash') or 0) > .1: continue
        q = proj(fr['figs'][hn]['head'], fr)
        if not q or not (.05 < q[0] < .95 and .05 < q[1] < .95): continue
        r = .155 * fr['lens'] / (24 * q[2]) * H_; ds = np.hypot(xx - q[0] * W_, yy - q[1] * H_); a, b = g[ds < r * .7], g[(ds > r * 1.25) & (ds < r * 2)]
        if len(a) and len(b): con.setdefault(fr['set'], []).append(float(a.mean()) - float(np.median(b)))
    lim = plan.get('min_contrast', 20)
    for k, c in con.items():
        N.append('hero head vs background in %s: %+.0f' % (k, np.median(c)))
        if np.median(c) < lim: F.append('HERO UNCLEAR in %s his head is only %.0f brighter than what is behind it, needs %d' % (k, np.median(c), lim))
    for k, c in dark.items():
        N.append('brightest tenth in %s: %.0f' % (k, np.median(c)))
        if np.median(c) < 45: F.append('TOO DARK %s: even the brightest tenth of the picture is only %.0f of 255' % (k, np.median(c)))
    return F, N
def check(mp4, dump=None, post=None, preview=None, plan=None):
    F, N = [], []; plan = plan or {}
    j = json.loads(subprocess.run(['ffprobe', '-v', 'error', '-show_streams', '-show_format', '-of', 'json', mp4], capture_output=True).stdout); v = next(s for s in j['streams'] if s['codec_type'] == 'video'); au = [s for s in j['streams'] if s['codec_type'] == 'audio']
    n, d = map(int, v['avg_frame_rate'].split('/')); fps = n / d; dur = float(v.get('duration') or j['format']['duration'])
    if (v['width'], v['height']) != (1080, 1920): F.append('SIZE is %dx%d, must be 1080x1920' % (v['width'], v['height']))
    with ThreadPoolExecutor(4) as ex:
        a0 = ex.submit(lambda: np.frombuffer(ff('-i', mp4, '-t', '1', '-ac', '1', '-ar', '16000', '-f', 's16le', '-').stdout, np.int16).astype(np.float32) / 32768) if au else None
        lu = ex.submit(lambda: ff('-i', mp4, '-vn', '-af', 'ebur128', '-f', 'null', '-').stderr.decode()) if au else None
        fz = ex.submit(lambda: ff('-i', mp4, '-an', '-vf', 'scale=540:-2,freezedetect=n=0.0003:d=0.5', '-f', 'null', '-').stderr.decode()); G = ex.submit(frames, mp4)
    if not au: F.append('SILENT START there is no sound track at all')
    else:
        s = a0.result(); on = np.nonzero(np.abs(s) > .004)[0]; t = on[0] / 16000 if len(on) else 1.0
        if t > .1: F.append('SILENT START the first sound comes at %.2f s, must be on frame 1' % t)
        I = float(re.findall(r'I:\s*(-?[\d.]+|-?inf) LUFS', lu.result())[-1]); N.append('loudness %.1f LUFS' % I)
        if not -19 <= I <= -11: F.append('LOUDNESS %.1f LUFS, keep it between -19 and -11' % I)
        if abs(float(au[0].get('duration', dur)) - dur) > .25: F.append('SOUND LENGTH sound %.2f s, picture %.2f s' % (float(au[0]['duration']), dur))
    st = [float(x) for x in re.findall(r'freeze_start: ([\d.]+)', fz.result())]; le = [float(x) for x in re.findall(r'freeze_duration: ([\d.]+)', fz.result())]
    for t, l in zip(st, le + [dur - st[-1]] if len(le) < len(st) else le):
        if t + l < dur - .1 or l > 1.2: F.append('FROZEN picture stands still %.2f-%.2f s' % (t, t + l))
    g = G.result(); m = g.reshape(len(g), -1).mean(1)
    for a, b in runs(m < 4):
        if a == 0 or b < len(m) - 1.2 * fps: F.append('BLACK picture %.2f-%.2f s' % (a / fps, b / fps))
    fl = [r for r in runs((m > 185)) if r[1] - r[0] < .7 * fps]
    if len(fl) > 1: F.append('FLASHES %d white flashes at %s s, max 1' % (len(fl), [round(a / fps, 2) for a, b in fl]))
    x = g.astype(np.int16)[:, ::4, ::4]; d1 = np.abs(np.diff(x, axis=0)).mean((1, 2)); d2 = np.abs(x[2:] - x[:-2]).mean((1, 2))   # one odd frame: far from both neighbours, which match each other
    bad = [i + 1 for i in range(len(d2)) if d1[i] > 12 and d1[i + 1] > 12 and d2[i] < .35 * min(d1[i], d1[i + 1])]
    if bad: F.append('GLITCH FRAME single odd frames at %s s' % [round(i / fps, 2) for i in bad[:6]])
    if dump:
        D = json.load(open(dump)) if isinstance(dump, str) else dump; k = [(g[int(round(fr['t'] * fps))], fr) for fr in D[::6] if int(round(fr['t'] * fps)) < len(g)]; f_, n_ = picture(k, plan); F += f_; N += n_
    for p, lim, what in ((post, 20.6, 'post copy'), (preview, 10.0, 'preview')):
        if p and os.path.exists(p) and os.path.getsize(p) / 1e6 > lim: F.append('FILE %s is %.1f MB, max %.0f so the phone plays it' % (what, os.path.getsize(p) / 1e6, lim))
    return F, N
if __name__ == '__main__':
    a = sys.argv; arg = lambda k: a[a.index(k) + 1] if k in a else None; pl = json.load(open(arg('--plan'))) if arg('--plan') else {}
    F, N = check(a[1], arg('--dump'), arg('--post'), arg('--preview'), pl)
    acc = {k: v for k, v in pl.get('accept', {}).items() if len(str(v).split()) >= 3}; ok = [(f, k) for f in F for k in acc if f.startswith(k)]; F = [f for f in F if f not in [o[0] for o in ok]]   # same rule as run_gates.py: a FAIL is only waved through with a written reason
    for l in N: print('    ', l)
    for f, k in ok: print('ACCEPTED %s  <- %s' % (f, acc[k]))
    for f in F: print('FAIL', f)
    print('VIDEO CHECK', 'FAIL' if F else 'PASS'); sys.exit(1 if F else 0)
