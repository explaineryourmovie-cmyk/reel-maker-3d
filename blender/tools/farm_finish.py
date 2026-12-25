"""Raw farm pictures (EXR) -> finished pictures, no rendering here: our own ink, light, mist, captions. python farm_finish.py <reel dir> <folder with raw_0162.exr ..> <out dir> [frames]"""
import sys, os, glob, re, subprocess
R, IN, OUT = map(os.path.abspath, sys.argv[1:4]); FR = [int(x) for x in sys.argv[4:]]; sys.argv = sys.argv[:1]
os.chdir(R); TOOLS = os.path.abspath(os.path.join(R, '../../tools')); sys.path[:0] = [R, TOOLS]
import numpy as np, OpenEXR, reelkit, scene
from PIL import Image
files = {int(re.findall(r'(\d+)\.exr$', p)[0]): p for p in glob.glob(IN + '/*.exr')}; cur = [0]; os.makedirs(OUT, exist_ok=True)
def shoot(dst, ink=9, inkz=8, inkc='8,8,14', haze='10,11,17,0.0', thin=3):
    import bpy; bpy.context.view_layer.update()   # a render does this by itself; without it mist and halos sit where the camera was before
    P = {k: c.pixels for p in OpenEXR.File(files[cur[0]]).parts for k, c in p.channels.items()}; k = [k for k in P if 'Combined' in k]
    a = P[k[0]] if len(k) == 1 else np.stack([P['ViewLayer.Combined.' + q] for q in 'RGB'], -1); a = np.clip(a[..., :3], 0, 1); a = np.where(a <= .0031308, a * 12.92, 1.055 * a ** (1 / 2.4) - .055)
    png = dst + '.raw.png'; Image.fromarray((a * 255 + .5).astype(np.uint8)).save(png); h, w = a.shape[:2]
    subprocess.run([sys.executable, TOOLS + '/ink.py', files[cur[0]], png, dst, '30', '--ink', str(ink), '--inkz', str(inkz), '--inkc', inkc, '--haze', haze, '--thin', str(thin), '--zout', dst + '.z.npy', '--size', '%dx%d' % (w, h)], check=True); os.remove(png)
reelkit.shoot = shoot
for f in FR or sorted(files): cur[0] = f; scene.R.frame(f / 30, int(os.environ.get('RS', 2)), 20, OUT + '/f%05d.png' % f); print('finished', f, flush=True)
