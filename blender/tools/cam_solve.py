# Camera SOLVE from a reference video (matchmove-lite, 2026-11-30).
# usage: python3 -I cam_solve.py ref.mp4 out.json [--vfov 55] [--capband 0.64,0.77]
# Per frame pair: tracked features (LK, forward-backward checked, caption band masked) ->
#   rotation (homography->K^-1 H K when the move is a pure rotation, else essential matrix + recoverPose),
#   translation DIRECTION (camera-local, three.js axes: x right, y up, -z forward) and a parallax size (px) as speed proxy.
# Output feeds CAM.replay (agents/bible/camlib.js / scene code): orientation = start orientation * cumulative dq;
# position = sum(dir * parallax * k) re-scaled per segment to land on the scene's anchor keyframes.
import cv2, numpy as np, json, sys
args = sys.argv[1:]; src, out = args[0], args[1]
vfov = float(args[args.index('--vfov') + 1]) if '--vfov' in args else 55.0
cb = [float(v) for v in args[args.index('--capband') + 1].split(',')] if '--capband' in args else [0.64, 0.77]
W, H = 360, 640; f = (H / 2) / np.tan(np.radians(vfov) / 2); K = np.array([[f, 0, W / 2], [0, f, H / 2], [0, 0, 1.0]]); Ki = np.linalg.inv(K)
F = np.diag([1.0, -1.0, -1.0])   # OpenCV cam axes -> three.js cam axes
mask = np.full((H, W), 255, np.uint8); mask[int(H * cb[0]):int(H * cb[1])] = 0
def orth(R): u, s, vt = np.linalg.svd(R); R = u @ vt; return R if np.linalg.det(R) > 0 else -R
def quat(R):
    t = np.trace(R)
    if t > 0: s = np.sqrt(t + 1) * 2; return [(R[2, 1] - R[1, 2]) / s, (R[0, 2] - R[2, 0]) / s, (R[1, 0] - R[0, 1]) / s, 0.25 * s]
    i = int(np.argmax(np.diag(R))); j, k = (i + 1) % 3, (i + 2) % 3; s = np.sqrt(1 + R[i, i] - R[j, j] - R[k, k]) * 2
    q = [0, 0, 0, 0]; q[i] = 0.25 * s; q[j] = (R[j, i] + R[i, j]) / s; q[k] = (R[k, i] + R[i, k]) / s; q[3] = (R[k, j] - R[j, k]) / s; return q
cap = cv2.VideoCapture(src); fps = cap.get(5) or 30; prev = None; rows = []
while True:
    ok, fr = cap.read()
    if not ok: break
    g = cv2.cvtColor(cv2.resize(fr, (W, H), interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2GRAY)
    if prev is None: rows.append({'dq': [0, 0, 0, 1], 'dl': [0, 0, 0], 'par': 0, 'n': 0, 'mode': 'start'}); prev = g; continue
    p0 = cv2.goodFeaturesToTrack(prev, 900, 0.004, 6, mask=mask)
    row = {'dq': [0, 0, 0, 1], 'dl': [0, 0, 0], 'par': 0, 'n': 0, 'mode': 'lost'}
    if p0 is not None and len(p0) > 30:
        p1, st, _ = cv2.calcOpticalFlowPyrLK(prev, g, p0, None, winSize=(21, 21), maxLevel=4)
        pb, st2, _ = cv2.calcOpticalFlowPyrLK(g, prev, p1, None, winSize=(21, 21), maxLevel=4)
        good = (st.ravel() == 1) & (st2.ravel() == 1) & (np.linalg.norm((pb - p0).reshape(-1, 2), axis=1) < 1.0)
        a, b = p0.reshape(-1, 2)[good], p1.reshape(-1, 2)[good]
        if len(a) > 25:
            u0 = np.c_[a, np.ones(len(a))] @ Ki.T; u0 /= np.linalg.norm(u0, axis=1, keepdims=True); u1 = np.c_[b, np.ones(len(b))] @ Ki.T; u1 /= np.linalg.norm(u1, axis=1, keepdims=True)
            def kabsch(A, B): u, s_, vt = np.linalg.svd(B.T @ A); d = np.sign(np.linalg.det(u @ vt)); return u @ np.diag([1, 1, d]) @ vt   # R with B ~ R A
            best, Rr = -1, np.eye(3); rng = np.random.default_rng(len(rows))
            for _ in range(60):
                idx = rng.choice(len(a), 3, replace=False); Rc = kabsch(u0[idx], u1[idx]); e = np.linalg.norm(u1 - u0 @ Rc.T, axis=1) * f
                c_ = int((e < 1.0).sum())
                if c_ > best: best, Rr, inl = c_, Rc, e < 1.0
            Rr = kabsch(u0[inl], u1[inl]); par = float(np.median(np.linalg.norm(u1 - u0 @ Rr.T, axis=1) * f))
            R, t, mode = Rr, np.zeros(3), 'rot'
            if par > 0.6:
                E, em = cv2.findEssentialMat(a, b, K, cv2.RANSAC, 0.999, 1.0)
                if E is not None and E.shape == (3, 3):
                    n, Re, te, pm = cv2.recoverPose(E, a, b, K, mask=em)
                    if n > 20:
                        R, t, mode = Re, te.ravel(), 'move'; par = float(np.median(np.linalg.norm(u1 - u0 @ Re.T, axis=1) * f))
            # x1 = R x0 + t (cv). cam1 orientation in cam0 = R^T ; cam1 centre in cam0 = -R^T t
            dq = quat(F @ R.T @ F); c = F @ (-R.T @ t); nrm = np.linalg.norm(c)
            row = {'dq': [round(v, 6) for v in dq], 'dl': [round(v, 4) for v in (c / nrm if nrm > 0 else c)], 'par': round(par, 3), 'n': int(len(a)), 'mode': mode}
    rows.append(row); prev = g
json.dump({'src': src, 'fps': fps, 'vfov': vfov, 'frames': rows}, open(out, 'w'))
# summary: cumulative yaw/pitch per second
from math import atan2, asin, degrees
Q = np.eye(3); yaw = []
for r in rows:
    x, y, z, w = r['dq']; Rm = np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)], [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)], [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]])
    Q = Q @ Rm; fwd = Q @ np.array([0, 0, -1.0]); yaw.append((degrees(atan2(-fwd[0], -fwd[2])), degrees(asin(np.clip(fwd[1], -1, 1)))))
for i in range(0, len(rows), int(fps / 5)): print(f"{i / fps:5.2f}s yaw {yaw[i][0]:7.1f} pitch {yaw[i][1]:6.1f} par {rows[i]['par']:5.2f} {rows[i]['mode']} n{rows[i]['n']}")
