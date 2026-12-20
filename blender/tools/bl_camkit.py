"""Blender camera solver from a ref camera plan (ref_camplan.py). Import inside a bpy scene script.
solve(cam_obj, plan_shot, hero_fn, yaw0, pitch0, vfov=50, fig_h=1.9, aspect=9/16, fps=30)
  hero_fn(t) -> mathutils.Vector of the hero's FEET in world space (Z up).
  Per key: distance from hero_h (his framing size), screen offset from hero_x/hero_y, yaw/pitch integrated from his
  measured rates (deg/s). Keys get Bezier auto-clamped interpolation (smooth, no hard stops). Cuts = constant keys.
Returns [(t, loc, (pitch_deg, yaw_deg))] so bl_gate.py can check camera clearance without rendering."""
import math
from mathutils import Vector, Euler
def frame_basis(yaw, pitch):
    e = Euler((math.radians(90 + pitch), 0, math.radians(yaw)), 'XYZ')
    m = e.to_matrix(); fwd = m @ Vector((0, 0, -1)); right = m @ Vector((1, 0, 0)); up = m @ Vector((0, 1, 0)); return e, fwd, right, up
def solve(cam, shot, hero_fn, yaw0, pitch0, vfov=50, fig_h=1.9, aspect=9 / 16, fps=30, min_dist=2.5):
    th = math.tan(math.radians(vfov) / 2); yaw, pitch = yaw0, pitch0; out = []; last = None
    cam.data.sensor_fit = 'VERTICAL'; cam.data.lens = cam.data.sensor_height / (2 * th)
    for k in shot['keys']:
        t = max(k['t'], shot['from']); hh = k.get('hero_h') or (last or {}).get('hero_h') or 0.2
        hx = k.get('hero_x', (last or {}).get('hero_x', 0.5)); hy = k.get('hero_y', (last or {}).get('hero_y', 0.55))
        d = max(fig_h / (2 * th * hh), min_dist)
        e, fwd, right, up = frame_basis(yaw, pitch)
        feet = hero_fn(t); centre = feet + Vector((0, 0, fig_h / 2))
        fh = 2 * d * th; fw = fh * aspect
        aim = centre - right * (hx - 0.5) * fw + up * (hy - 0.5) * fh
        loc = aim - fwd * d
        f = int(round(t * fps)) + 1
        cam.location = loc; cam.rotation_euler = e
        cam.keyframe_insert('location', frame=f); cam.keyframe_insert('rotation_euler', frame=f)
        out.append((t, tuple(loc), (pitch, yaw)))
        yaw += k['yaw_dps'] * 0.5; pitch += k['pitch_dps'] * 0.5; last = {'hero_h': hh, 'hero_x': hx, 'hero_y': hy}
    if cam.animation_data and cam.animation_data.action:
        try: fcs = cam.animation_data.action.fcurves
        except AttributeError: fcs = [fc for l in cam.animation_data.action.layers for s in l.strips for cb in s.channelbags for fc in cb.fcurves]
        for fc in fcs:
            for kp in fc.keyframe_points: kp.interpolation = 'BEZIER'; kp.handle_left_type = kp.handle_right_type = 'AUTO_CLAMPED'
    return out
