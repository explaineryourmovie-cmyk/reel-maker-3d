# cam3d/cam3d_vggt.py - VGGT camera path + lens for ONE ref shot, CPU. Output: cam3d/out/*.json
# Model: facebook/VGGT-1B (non-commercial weights; used only to MEASURE reference camera moves).
import sys, os, glob, json, subprocess, tempfile, numpy as np, torch
from vggt.models.vggt import VGGT
from vggt.utils.load_fn import load_and_preprocess_images
from vggt.utils.pose_enc import pose_encoding_to_extri_intri
vid, t0, t1 = sys.argv[1], float(sys.argv[2]), float(sys.argv[3])
FPS = min(12.0, 24 / max(t1 - t0, 0.1))          # at most ~24 frames per shot (CPU RAM)
d = tempfile.mkdtemp()
subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(t0), '-t', str(t1 - t0), '-i', vid, '-vf', f'fps={FPS}', f'{d}/%04d.png'], check=True)
names = sorted(glob.glob(f'{d}/*.png'))
torch.set_num_threads(os.cpu_count())
model = VGGT.from_pretrained('facebook/VGGT-1B').eval()
imgs = load_and_preprocess_images(names)
with torch.no_grad():
    agg, ps = model.aggregator(imgs[None])
    pose = model.camera_head(agg)[-1]
E, K = pose_encoding_to_extri_intri(pose, imgs.shape[-2:])
E, K = E[0].numpy(), K[0].numpy(); h, w = imgs.shape[-2:]
R0 = E[0][:, :3]; C0 = -R0.T @ E[0][:, 3]; rows = []
for i in range(len(names)):
    R, t = E[i][:, :3], E[i][:, 3]; C = -R.T @ t; c = R0 @ (C - C0); fw = R0 @ R[2]
    rows.append(dict(t=round(t0 + i / FPS, 3), right=float(c[0]), down=float(c[1]), fwd=float(c[2]),
                     yaw=float(np.degrees(np.arctan2(fw[0], fw[2]))), tilt_up=float(np.degrees(np.arcsin(-fw[1]))),
                     vfov=float(np.degrees(2 * np.arctan(h / 2 / K[i][1, 1])))))
os.makedirs('cam3d/out', exist_ok=True)
out = f"cam3d/out/{os.path.splitext(os.path.basename(vid))[0]}_{t0}-{t1}.json"
json.dump(dict(video=vid, start=t0, end=t1, fps=FPS, frames=rows), open(out, 'w'), indent=1)
print(out); [print(r) for r in rows[::4]]
