# cam3d/cam3d_all.py - whole ref video: find cuts, VGGT camera path + lens for EVERY shot (CPU). Output cam3d/out/<video>.all.json
# Model: facebook/VGGT-1B (non-commercial weights; used only to MEASURE reference camera moves).
import sys, os, re, glob, json, subprocess, tempfile, numpy as np, torch
from vggt.models.vggt import VGGT
from vggt.utils.load_fn import load_and_preprocess_images
from vggt.utils.pose_enc import pose_encoding_to_extri_intri
vid = sys.argv[1]
dur = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', vid], capture_output=True, text=True).stdout)
log = subprocess.run(['ffmpeg', '-i', vid, '-vf', "select='gt(scene,0.3)',showinfo", '-f', 'null', '-'], capture_output=True, text=True).stderr
cuts = [float(x) for x in re.findall(r'pts_time:([0-9.]+)', log)]
edges = [0.0] + cuts + [dur]; shots = []
for a, b in zip(edges, edges[1:]):
    a2, b2 = a + (0.25 if a > 0 else 0), b - 0.1     # skip dissolve frames at both ends
    if b2 - a2 >= 0.4: shots.append((round(a2, 2), round(b2, 2)))
print('cuts', cuts); print('shots', shots)
torch.set_num_threads(os.cpu_count())
model = VGGT.from_pretrained('facebook/VGGT-1B').eval()
res = []
for t0, t1 in shots:
    FPS = min(12.0, 24 / (t1 - t0)); d = tempfile.mkdtemp()
    subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(t0), '-t', str(t1 - t0), '-i', vid, '-vf', f'fps={FPS}', f'{d}/%04d.png'], check=True)
    names = sorted(glob.glob(f'{d}/*.png'))
    if len(names) < 3: continue
    imgs = load_and_preprocess_images(names)
    with torch.no_grad():
        agg, _ = model.aggregator(imgs[None]); pose = model.camera_head(agg)[-1]
    E, K = pose_encoding_to_extri_intri(pose, imgs.shape[-2:]); E, K = E[0].numpy(), K[0].numpy(); h = imgs.shape[-2]
    R0 = E[0][:, :3]; C0 = -R0.T @ E[0][:, 3]; rows = []
    for i in range(len(names)):
        R, t = E[i][:, :3], E[i][:, 3]; C = -R.T @ t; c = R0 @ (C - C0); fw = R0 @ R[2]
        rows.append(dict(t=round(t0 + i / FPS, 3), right=float(c[0]), down=float(c[1]), fwd=float(c[2]),
                         yaw=float(np.degrees(np.arctan2(fw[0], fw[2]))), tilt_up=float(np.degrees(np.arcsin(-fw[1]))),
                         vfov=float(np.degrees(2 * np.arctan(h / 2 / K[i][1, 1])))))
    res.append(dict(start=t0, end=t1, fps=FPS, frames=rows)); print('shot', t0, t1, 'done', flush=True)
os.makedirs('cam3d/out', exist_ok=True)
json.dump(dict(video=vid, cuts=cuts, shots=res), open(f"cam3d/out/{os.path.splitext(os.path.basename(vid))[0]}.all.json", 'w'), indent=1)
