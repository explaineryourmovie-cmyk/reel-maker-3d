# VGGT camera for every shot of a ref; cut list = measured (agents analysis.json) + frame-jump spikes.
import sys, os, glob, json, subprocess, tempfile, numpy as np, torch
from vggt.models.vggt import VGGT
from vggt.utils.load_fn import load_and_preprocess_images
from vggt.utils.pose_enc import pose_encoding_to_extri_intri
CUTS = {"ref-ricks-clips-railroads.mp4": [2.1, 3.83, 7.7, 8.47, 10.1, 11.67, 13.5, 17.07, 21.73, 24.13, 26.77, 28.47, 29.13, 31.2, 36.17, 44.53, 47.97, 50.57, 51.2, 54.43, 59.43, 62.97, 64.5], "ref-ricks-clips-crash-instinct.mp4": [1.23, 3.5, 5.47, 9.5, 11.07, 12.13, 17.3, 22.0, 22.87, 24.3, 25.7, 27.2, 28.53, 32.33, 35.57, 37.47, 40.1, 43.43, 45.6, 47.5, 49.2, 51.67, 52.97, 54.7, 58.57], "ref-ricks-clips-samurai-thunder.mp4": [0.8, 4.6, 6.5, 8.97, 12.53, 15.87, 18.17, 19.17, 19.73, 32.4, 35.3, 38.23, 39.03, 40.1, 40.77, 41.37, 43.97, 48.27, 49.47, 53.13, 54.17, 57.53], "ref-ricks-clips-japan-job.mp4": [0.13, 1.1, 2.3, 4.63, 7.43, 7.87, 9.47, 10.3, 13.77, 16.23, 17.4, 19.3, 20.1, 21.47, 24.53, 25.7, 28.73, 29.5, 33.4, 36.47, 39.53, 41.4, 42.6, 47.57, 49.53], "ref-ricks-clips-grave-bell.mp4": [0.8, 2.23, 3.3, 4.47, 10.1, 13.37, 17.23, 18.9, 21.97, 23.73, 27.33, 29.07, 37.33, 39.2, 40.2, 41.3, 46.37, 47.93, 52.17], "ref-ricks-clips-storm-oil.mp4": [0.93, 3.4, 6.0, 11.87, 12.67, 16.47, 18.8, 20.53, 26.6, 27.67, 28.73, 29.13, 29.9, 31.33, 32.3, 34.57, 36.7, 39.0, 39.6, 40.53, 42.83, 49.9, 52.5], "ref-ricks-clips-mirror-race.mp4": [3.5, 5.43, 12.87, 15.47, 18.3, 19.03, 19.73, 20.23, 22.07, 27.33, 34.97, 36.63, 39.23, 43.23, 46.67, 47.4, 48.13, 48.97, 50.87, 52.73, 54.2, 55.6, 56.1, 58.13], "ref-ricks-clips-cashier-lottery.mp4": [1.4, 2.43, 5.97, 10.63, 12.37, 14.3, 16.37, 17.1, 21.87, 23.0, 24.47, 25.7, 32.6, 43.7, 51.33, 52.53, 53.9, 54.4, 55.8]}
vid = sys.argv[1]; name = os.path.basename(vid)
dur = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', vid], capture_output=True, text=True).stdout)
raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', vid, '-vf', 'fps=15,scale=64:114,format=gray', '-f', 'rawvideo', '-'], capture_output=True).stdout
g = np.frombuffer(raw, np.uint8).reshape(-1, 114, 64).astype(np.int16)
dif = np.abs(np.diff(g, axis=0)).mean((1, 2)); thr = max(12.0, float(np.median(dif)) * 6)
jumps = [(i + 1) / 15 for i in range(len(dif)) if dif[i] > thr]
cuts = sorted(CUTS.get(name, []) + jumps); merged = []
for c in cuts:
    if not merged or c - merged[-1] > 0.3: merged.append(round(c, 2))
edges = [0.0] + merged + [dur]; shots = []
for a, b in zip(edges, edges[1:]):
    a2, b2 = a + (0.25 if a > 0 else 0), b - 0.1
    if b2 - a2 >= 0.4: shots.append((round(a2, 2), round(b2, 2)))
print('cuts', merged); print(len(shots), 'shots', flush=True)
torch.set_num_threads(os.cpu_count())
model = VGGT.from_pretrained('facebook/VGGT-1B').eval(); res = []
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
    res.append(dict(start=t0, end=t1, fps=FPS, frames=rows)); print('shot', t0, t1, flush=True)
os.makedirs('cam3d/out', exist_ok=True)
json.dump(dict(video=vid, cuts=merged, shots=res), open(f"cam3d/out/{os.path.splitext(name)[0]}.v2.json", 'w'), indent=1)
