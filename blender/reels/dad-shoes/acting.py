# acting v3 (33-fix pass, FIXES_v3.md): shots on HIS real cuts, eased spline cameras with 3/4 angle + roll + footfall shake,
# bloom push-in/pull-out transitions, depth motion blur in post (hero stays crisp), bigger pop-in captions with no overlap.
GX, KX, HX, SX = 1000, 2000, 3000, 4000
VS = run_speed(0.92); VR = run_speed(0.95)
CUTS_REF = [5.467, 9.33, 10.9, 13.433, 14.4, 18.0, 21.0, 23.93, 24.0, 33.0, 33.43, 33.5]   # measured with ABSOLUTE times; impacts are 2 frames (23.93, 33.43) checked frame by frame
BLOOMS = [(5.467, 0.30, 0.6), (9.33, 0.12, 0.3), (10.9, 0.12, 0.35), (13.433, 0.15, 0.35), (14.4, 0.25, 0.55), (18.0, 0.25, 0.55), (21.0, 0.25, 0.55), (24.0, 0.05, 0.7), (33.5, 0.0, 0.6)]   # no pre-glow: it washed out the 2-frame FINISH impact
def ss(x): x = max(0.0, min(1.0, x)); return x * x * (3 - 2 * x)
def lerp(a_, b_, w): return a_ + (b_ - a_) * w
def keyv(t, keys):   # smoothstep between two keys (holds at the ends)
    if t <= keys[0][0]: return keys[0][1]
    if t >= keys[-1][0]: return keys[-1][1]
    for (ta, va), (tb, vb) in zip(keys, keys[1:]):
        if ta <= t <= tb:
            w = ss((t - ta) / (tb - ta)); return tuple(x + (y - x) * w for x, y in zip(va, vb))
def spl(t, keys, w=0.25):   # Catmull-Rom, then a +-w s box average: kills the accel kinks at uneven keys (camera-smoothness gate)
    if w <= 0 or len(keys) < 3: return _spl(t, keys)
    a_, b_ = keys[0][0], keys[-1][0]; S = [_spl(min(b_, max(a_, t + w * (k / 4 - 1))), keys) for k in range(9)]
    return tuple(sum(v) / 9 for v in zip(*S))
def _spl(t, keys):    # Catmull-Rom through keys: continuous speed (no stop-start at every key = his smooth zooms)
    n = len(keys)
    if t <= keys[0][0]: return keys[0][1]
    if t >= keys[-1][0]: return keys[-1][1]
    for i in range(n - 1):
        if keys[i][0] <= t <= keys[i + 1][0]: break
    t0, t1 = keys[i][0], keys[i + 1][0]; u = (t - t0) / (t1 - t0)
    P0 = keys[max(0, i - 1)][1]; P1 = keys[i][1]; P2 = keys[i + 1][1]; P3 = keys[min(n - 1, i + 2)][1]
    return tuple(0.5 * (2 * b + (-a + c) * u + (2 * a - 5 * b + 4 * c - d) * u * u + (-a + 3 * b - 3 * c + d) * u ** 3) for a, b, c, d in zip(P0, P1, P2, P3))
BLURP = [None]   # (focus distance m, gaussian px, horizontal streak px) for the post depth blur
FGO = [(o, o.location.y + 0.62) for o in FGC.objects]

CAMB = [None]   # camera path BEFORE the deliberate footfall shake (the smoothness gate checks this)
def setcam(loc, tgt, fov, roll=0.0, blur=None, base=None):
    CAMB[0] = list(base or loc)
    for o, ry in FGO: o.location.y = ry - 1.6 * math.tan(math.radians(fov) / 2) + 0.035
    cam.location = loc; q = (Vector(tgt) - Vector(loc)).to_track_quat('-Z', 'Y')
    from mathutils import Quaternion
    q = q @ Quaternion((0, 0, 1), math.radians(roll)); cam.rotation_mode = 'QUATERNION'; cam.rotation_quaternion = q
    cd.lens = 12 / math.tan(math.radians(fov) / 2); cd.dof.use_dof = False; BLURP[0] = blur
def shake(t, amp):   # footfall kick: camera dips + rolls a touch on every foot strike (strikes on the beat / half beat)
    hb = bphase(t) * 2; dt = (hb % 1) * BEAT / 2; k = math.exp(-dt / 0.07); side = 1 if int(math.floor(hb)) % 2 else -1
    return -amp * k, amp * 9 * k * side
def rcam(t, tgt, dist, ang, h, roll, fov, lookz, amp=0.0, blur=(0, 10, 40)):
    """runner camera: ang = degrees toward the front (0 = pure side view from -Y), h = camera height."""
    a = math.radians(ang); dz, dr = shake(t, amp) if amp else (0, 0)
    loc = (tgt[0] + math.sin(a) * dist, tgt[1] - math.cos(a) * dist, h + dz)
    setcam(loc, (tgt[0], tgt[1], lookz + dz * 0.5), fov, roll + dr, (dist, blur[1], blur[2]), base=(loc[0], loc[1], h))
def world(col, k=1.0): BG.inputs[0].default_value = (*col, 1); BG.inputs[1].default_value = k
YAW_R, YAW_L, YAW_IN, YAW_OUT = 0.0, math.pi, math.pi / 2, -math.pi / 2
def pose_fig(name, p, root, yaw, rz=None, lift=0.0, **kw):
    fg = F[name]; J = fk(p, root, yaw, fg.sc, rz, lift); fg.place(J, yaw, **kw); SHOWN.add(name); return J
# poses
STAND = P(); KNEEL = P(lean=6, nth=88, nkn=88, fth=-5, fkn=95, nsh=55, nel=25, fsh=50, fel=25)
SHOW_SHOE = P(nsh=75, nel=35, fsh=20, fel=60, nk=-8, lean=-3)
SHOULDERS = P(lean=10, nth=88, nkn=88, fth=-5, fkn=95, nsh=72, nel=10, fsh=70, fel=12, nk=-5)
WALLET = P(lean=12, nk=22, nsh=30, nel=85, fsh=28, fel=88)
WALLET_TIP = P(lean=14, nk=28, nsh=38, nel=60, fsh=26, fel=95)
LOOK_SLEEVE = P(lean=4, nk=32, nsh=-35, nel=95, fsh=10, fel=20)
REACH_UP = P(lean=-6, nk=-30, nsh=15, nel=10, fsh=170, fel=8)
POUR = P(lean=10, nk=24, nsh=40, nel=95, fsh=55, fel=60)
PRESENT = P(lean=8, nth=88, nkn=88, fth=-5, fkn=95, nsh=80, nel=5, fsh=78, fel=5, nk=-4)
LIFT = P(lean=-4, nk=-28, nsh=168, nel=6, fsh=168, fel=6)
HUGK = P(lean=12, nth=88, nkn=88, fth=-5, fkn=95, nsh=85, nel=75, fsh=85, fel=75, nk=8)
KID_REACH = P(nsh=80, nel=20, fsh=80, fel=20, nk=-10)
KID_UP = P(nsh=170, nel=10, fsh=165, fel=15, nk=-25, nth=10, nkn=25, fth=-5, fkn=40)
KID_HUG = P(lean=8, nsh=85, nel=70, fsh=85, fel=70, nk=6)
SIT = P(lean=4, nth=88, nkn=88, fth=86, fkn=86, nsh=40, nel=70, fsh=40, fel=70)
SIT_UP = P(lean=0, nk=-18, nth=88, nkn=88, fth=86, fkn=86, nsh=30, nel=60, fsh=30, fel=60)
CARRY = P(nsh=45, nel=55, fsh=45, fel=55)
SERVE = P(lean=22, nk=10, nsh=62, nel=20, fsh=60, fel=22)
HAND_CHEST = P(lean=-2, nk=-4, nsh=30, nel=120, fsh=5, fel=10)
AHUG = P(lean=4, nk=10, nsh=80, nel=95, fsh=80, fel=95)
PEEK = P(lean=12, nk=10, nsh=40, nel=70, fsh=10, fel=20)
ARMS_UP = P(nsh=165, nel=15, fsh=160, fel=20, nk=-22, lean=-4)
LEAN_OVER = P(lean=35, nk=-10, nsh=110, nel=20, fsh=108, fel=22)
ARMS_DAD = P(lean=-2, nk=-25, nsh=150, nel=10, fsh=150, fel=10)
CAPS = []   # (text, anchor xyz or None (screen pos), size, style)
CRY = lambda t, k=1.0: math.sin(t * 2 * math.pi * 3.2) * k   # sob shake
CAPS = []
def cap(txt, J, t, t0, t1, big=False):
    if t0 <= t < t1: CAPS.append((txt, tuple(Vector(J['head']) + Vector((0, 0, 0.42))), 1.35 if big else 1.0, min(1, (t - t0) / 0.1, (t1 - t) / 0.08), t - t0))
def capscreen(txt, xy, t, t0, t1, size=1.0):
    if t0 <= t < t1: CAPS.append((txt, ('S', xy), size, min(1, (t - t0) / 0.15, (t1 - t) / 0.15), t - t0))
def runner(name, t, x, y, amp=1.0, lean=18, off=0.0):
    return pose_fig(name, run_pose(t + off, amp, lean), (x, y, 0), YAW_R, rz=run_root(t + off, F[name].sc, amp))
def bloom_fx(t):
    for c, pre, post_ in BLOOMS:
        if c - pre <= t < c and pre > 0.05: FX.append(('bloom', 0.85 * ss((t - (c - pre)) / pre)))
        if c <= t < c + post_: FX.append(('bloom', 1.0 - ss((t - c) / post_)))
def shot(t):
    SHOWN.clear(); CAPS.clear(); FX.clear(); BLURP[0] = None; bloom_fx(t)
    for k in PROPS: HIDE[k] = True
    F['kid'].shoes[0].data.materials[0] = OLDSHOE if t < 13.6 else ORANGE
    if t < 5.467:   # S1 cold open: side-tracking sprint, rival pulls level "I WANT TO WIN!", then the push into his face -> bloom -> past
        xs = VS * t; xr = xs + spl(t, [(0, (-0.3,)), (1.5, (0.3,)), (2.3, (1.4,)), (3.5, (3.6,)), (5.5, (6.0,))])[0]
        Js = runner('son', t, xs, 0.55); Jr = runner('rival', t, xr, -0.65, off=BEAT * 0.5)
        d, ang, h, roll, lz = spl(t, [(0, (10.0, 8, 1.8, 0, 0.92)), (1.6, (9.6, 12, 1.75, -1, 0.95)), (3.33, (9.2, 14, 1.7, -2, 0.98)),   # ReelMimic shot 1: hold, main push 3.33-4.21, face push at 5.2
                                      (4.21, (4.6, 20, 1.4, -5, 1.1)), (4.6, (3.6, 22, 1.35, -6, 1.15)), (5.05, (1.7, 16, 1.32, -4, 1.32)), (5.467, (0.95, 8, 1.45, -2, 1.45))])
        rcam(t, (xs + 0.25, 0.55), d, ang, h, roll, 32, lz, amp=0.035 if d > 2 else 0.012, blur=(0, 6, 46))
        cap('I WANT TO WIN!', Jr, t, 2.0, 3.75); return 'stadium', 'race'
    if t < 9.33:   # S2 garage (pull-out from the bloom): torn shoe, dad kneels "DON'T WORRY, SON."
        Jk = pose_fig('kid', keyed(t, [(5.5, STAND), (5.85, SHOW_SHOE), (7.3, SHOW_SHOE), (7.6, KID_REACH)]), (GX + 0.42, 0.6, 0), YAW_L)
        Jd = pose_fig('dad', keyed(t, [(5.5, STAND), (beat(11) - 0.15, STAND), (beat(12), KNEEL), (beat(12) + 0.25, SHOULDERS)]), (GX - 0.5 + 0.22 * ss((t - beat(11)) / 0.6), 0.6, 0), YAW_R, tear=0.25)
        h = Vector(Jk['nlh']); HIDE['oshoe'] = not (t < 7.45)
        oshoe[0].location = h + Vector((-0.11, -0.03, 0.02)); oshoe[0].rotation_euler = (0, -0.25, 0); oshoe[1].location = h + Vector((-0.2, -0.08, 0.01))
        d = spl(t, [(5.467, (7.2,)), (6.2, (9.2,)), (9.33, (8.4,))])[0]   # bloom pull-out then a slow push
        setcam((GX - 0.05, 0.6 - d, 1.3), (GX - 0.05, 0.6, 1.18), 30)
        cap('MY SHOES TORE.\nI NEED NEW ONES.', Jk, t, 5.7, 7.35); cap("DON'T WORRY, SON.", Jd, t, 7.65, 9.25); return 'garage', 'warm'
    if t < 10.9:   # wallet: open, tip, coins drop on the beats
        Jd = pose_fig('dad', keyed(t, [(9.33, WALLET), (9.9, WALLET_TIP), (10.9, WALLET_TIP)]), (GX - 0.3, 0.6, 0), YAW_R, tear=0.3)
        hn, hf = Vector(Jd['nlh']), Vector(Jd['flh']); c = (hn + hf) / 2 + Vector((0.04, 0, 0.0))
        HIDE['wallet'] = False; wallet.location = c; wallet.rotation_euler = (0, lerp(0.2, 1.1, ss((t - 9.7) / 0.3)), 0); HIDE['coins'] = False
        for i, o in enumerate(coins):
            if i > 1: o.hide_render = True; continue
            tb = beat(16 + i); o.hide_render = t < tb - 0.45; dt = max(0, t - (tb - 0.45))
            o.location = (c.x + 0.08 + i * 0.06, 0.55, max(0.012, c.z - 4.9 * dt * dt)); o.rotation_euler = (dt * 9, 0, 0)
        d = spl(t, [(9.33, (6.6,)), (10.9, (5.4,))])[0]; setcam((GX - 0.2, 0.6 - d, 1.2), (GX - 0.2, 0.6, 1.02), 30); return 'garage', 'warm'
    if t < 13.433:   # TWIST 1: torn sleeve -> NEW SHIRT jar -> pours it out
        Jd = pose_fig('dad', keyed(t, [(10.9, LOOK_SLEEVE), (11.35, LOOK_SLEEVE), (11.55, P(lean=-3, nk=-25, nsh=30, nel=20, fsh=150, fel=15)), (11.72, REACH_UP),
                                        (12.0, P(lean=6, nk=14, nsh=40, nel=95, fsh=62, fel=50)), (13.433, POUR)]), (GX - 0.75, 0.75, 0), YAW_R, tear=0.35)
        hf, hn = Vector(Jd['flh']), Vector(Jd['nlh']); jl = Vector(SHELFJ[0]) if t < 11.72 else hf + Vector((0.06, -0.05, -0.04))
        HIDE['jar'] = False; jar.location = jl; jar.rotation_euler = (0, 1.0 * ss((t - beat(20) + 0.15) / 0.25), 0); jlab.location = jl + Vector((0, -0.158, 0)); jlab.rotation_euler = jar.rotation_euler
        HIDE['jcoins'] = False
        for i, o in enumerate(jcoins):
            dt = t - (beat(20) + i * BEAT / 3); o.hide_render = dt < 0
            if dt >= 0: o.location = (lerp(jl.x + 0.12, hn.x, min(1, dt / 0.25)), 0.67, max(hn.z + 0.02 + 0.012 * i, jl.z - 4.9 * dt * dt))
        w = ss((t - 10.917) / 2.4); tg = Vector((GX - 0.8, 0.75, 1.55)).lerp(Vector((GX - 0.55, 0.75, 1.15)), w)   # ReelMimic shot 4: his camera PULLS OUT here (power2.inOut from 10.92)
        setcam((tg.x + 0.15 * w, 0.75 - lerp(3.4, 6.0, w), lerp(1.55, 1.3, w)), tuple(tg), 30); return 'garage', 'warm'
    if t < 14.4:   # lift with the new shoes (rip widens = TWIST 2), then the hug; push in -> bloom -> kitchen
        Jd = pose_fig('dad', keyed(t, [(13.433, LIFT), (13.85, LIFT), (14.1, HUGK)]), (GX - 0.35, 0.6, 0), YAW_R, tear=0.4 + 0.6 * ss((t - 13.433) / 0.3))
        up = 1 - ss((t - 13.85) / 0.25); hn, hf = Vector(Jd['nlh']), Vector(Jd['flh']); mid = (hn + hf) / 2
        kp = keyed(t, [(13.433, KID_UP), (13.85, KID_UP), (14.1, KID_HUG)])
        Jk0 = fk(kp, (0, 0, 0), YAW_L, F['kid'].sc); ground = fk(kp, (GX + 0.0, 0.6, 0), YAW_L, F['kid'].sc)['hip'].z
        Jk = pose_fig('kid', kp, (lerp(GX + 0.14, mid.x + 0.05, up), 0.6, 0), YAW_L, rz=lerp(ground, mid.z - Jk0['hip'].z - 0.05, up))
        HIDE['newsh'] = t > 13.9; src = (Vector(Jk['nlh']) + Vector(Jk['flh'])) / 2
        for i, o in enumerate(newsh): o.location = src + Vector((-0.1, -0.05 + i * 0.1, 0.03))
        d = spl(t, [(13.433, (6.8,)), (14.4, (4.6,))])[0]; setcam((GX - 0.15, 0.6 - d, 1.45), (GX - 0.15, 0.6, 1.35), 30); return 'garage', 'warm'
    if t < 18.0:   # kitchen: mom serves HER food, watches him eat; "AREN'T YOU EATING?" / "I'M NOT HUNGRY..."
        eat = 0.5 + 0.5 * math.sin((t - 15.6) * 2 * math.pi / 1.1) if 15.6 < t < 16.9 else 0
        kp = keyed(t, [(14.4, SIT), (15.6, SIT), (16.9, SIT), (17.0, SIT_UP)]); kp = dict(kp); kp['nsh'] += 30 * eat; kp['nel'] += 50 * eat; kp['nk'] += 8 * eat
        Jk = pose_fig('kid', kp, (KX + 1.2, 0.95, 0), YAW_L, rz=0.66)
        mx = spl(t, [(14.4, (KX - 1.4,)), (15.25, (KX + 0.5,))])[0]; walking = t < 15.25
        if walking: mp = mix(walk_pose(t, 0.4, 2.0), CARRY, 0.0); mp.update({k: CARRY[k] for k in ('nsh', 'nel', 'fsh', 'fel')})
        else: mp = keyed(t, [(15.25, CARRY), (15.55, SERVE), (15.85, STAND), (16.3, P(lean=2, nk=14)), (16.95, P(lean=2, nk=14)), (17.15, HAND_CHEST)])
        Jm = pose_fig('mom', mp, (mx, 1.6, 0), YAW_R)
        HIDE['plate'] = False; hm = (Vector(Jm['nlh']) + Vector(Jm['flh'])) / 2
        pl = hm + Vector((0.12, 0, 0)) if t < 15.55 else Vector((KX + 0.95, 0.9, 0.82)); plate.location = pl; food.location = pl + Vector((0, 0, 0.04))
        d = spl(t, [(14.4, (6.4,)), (15.2, (8.6,)), (18.0, (7.6,))])[0]; setcam((KX + 0.35, 0.9 - d, 1.35), (KX + 0.35, 0.9, 1.22), 30)
        cap("AREN'T YOU EATING?", Jk, t, 15.75, 16.9); cap("I'M NOT HUNGRY.\nYOU NEED ENERGY TO TRAIN.", Jm, t, 17.0, 18.0); return 'kitchen', 'warm'
    if t < 21.0:   # TWIST 3: parents hug and CRY; dad's back (with the hole) faces the door; son watches, it hits him
        sob = CRY(t, 1.0)
        dp = dict(AHUG); dp['lean'] += 1.8 * sob; dp['nk'] = 22 + 2 * sob
        mp = dict(AHUG); mp['lean'] = 7 + 1.5 * sob; mp['nk'] = 18; mp['fsh'] = 120; mp['fel'] = 60   # her face on his chest, hand on his back
        Jd = pose_fig('dad', dp, (HX + 0.1, 0.6, 0), YAW_L, tear=-1, btear=1.0)
        Jm = pose_fig('mom', mp, (HX - 0.36, 0.76, 0), YAW_R)   # head beside his, not through it (overlap gate)
        pk = keyed(t, [(18.0, PEEK), (19.4, PEEK), (19.9, P(lean=18, nk=18, nsh=60, nel=60, fsh=10, fel=20)), (20.5, P(lean=-4, nk=-10, nsh=5, nel=10, fsh=5, fel=10))])
        Jk = pose_fig('kid', pk, (HX + 1.62 - 0.15 * ss((t - 20.3) / 0.5), 1.7, 0), math.pi + 0.3)
        d = lerp(7.4, 8.8, 1 - 2 ** (-10 * max(0.0, min(1.0, (t - 18.79) / 1.69)))); setcam((HX + 0.5, 0.9 - d, 1.3), (HX + 0.5, 0.9, 1.15), 30); return 'hallway', 'warm'   # ReelMimic shot 7: hold, then expo.out pull-out 18.79-20.47
    if t < 23.93:   # rain road at night: footfalls splash on the beat; his old torn shoes hang from the lamp (TWIST 4); push in at the end
        xs = SX + 2 + VS * 0.95 * (t - 21.0); Js = runner('son', t, xs, 1.3, 0.95, 16)
        hx, hy, hz = STREETSHOE[0]; HIDE['hang'] = False; sw = 0.08 * math.sin(t * 2.1)
        for i in range(2):
            top = Vector((hx - 0.05 + i * 0.1, hy - 0.25, hz + 0.5)); bot = top + Vector((math.sin(sw + i * 0.2) * 0.5, 0, -math.cos(sw) * 0.5))
            hang[2 + i].location = top; hang[2 + i].rotation_euler = (0, math.pi - (sw + i * 0.2), 0); hang[i].location = bot + Vector((-0.1, 0, -0.03)); hang[i].rotation_euler = (0, 0.4 * (i - 0.5), 0)
        HIDE['splash'] = False; hb = bphase(t) * 2; ph = (hb % 1) * BEAT / 2; nf = Js['nf'] if int(math.floor(hb)) % 2 == 0 else Js['ff']
        for i, o in enumerate(splash):
            a = i / len(splash) * math.pi; sp = 1.6 + (i % 3) * 0.5
            o.location = (nf.x + math.cos(a) * sp * ph * 0.6, nf.y + math.sin(a * 2) * 0.1, max(0.0, sp * math.sin(a) * ph * 1.2 - 4.9 * ph * ph)); o.hide_render = ph > 0.22
        d, lz = spl(t, [(21.0, (6.5, 1.6)), (21.6, (7.5, 1.7)), (23.1, (7.0, 1.6)), (23.93, (3.2, 1.3))]); cx = xs - 0.5   # hero centred + readable like his (v3 still 22.5 s: he was tiny, bottom-right)
        setcam((cx, 1.3 - d, lz - 0.1), (cx + 0.5, 1.3, lz), 34, blur=(d, 2, 0))
        cap('I NEED TO WIN', Js, t, 21.6, 23.93); FX.append(('rain', 1.0)); return 'street', 'rain'
    if t < 24.0:   # impact frame right before the DROP
        Js = runner('son', t, SX, 0, 1.15, 22); setcam((SX + 0.4, -2.4, 0.75), (SX + 0.1, 0, 0.78), 42)
        cap('I NEED TO WIN', Js, t, 23.93, 24.0); FX.append(('impact', 0)); return 'street', 'impact'
    if t < 33.43:   # THE DROP: back on the track at full speed, he catches the rival and wins
        xs = FINX + 0.3 - VS * 1.08 * (33.1 - t)   # chest on the tape at 33.1 like his
        gap = spl(t, [(24.0, (9.0,)), (26.0, (4.5,)), (28.0, (1.2,)), (29.5, (0.3,)), (30.8, (0.0,)), (31.8, (-0.9,)), (33.43, (-1.6,))])[0]   # rival ahead -> level -> hero pulls away
        Js = runner('son', t, xs, 0.55, 1.05, 20); Jr = runner('rival', t, xs + gap, -1.85, 1.0, 17, off=BEAT * 0.5)
        if t < 33.0:
            mid = lerp(xs + min(0.0, gap) * 0.5 if t > 28 else xs, xs + 0.3, ss((t - 31.9) / 0.6))   # late push lands on HIM (rival falls out of frame)
            d, ang, h, roll, lz = spl(t, [(24.0, (2.4, 25, 1.0, -3, 1.0)), (24.7, (5.5, 28, 1.25, -6, 0.95)), (26.0, (6.5, 30, 1.35, -8, 0.95)), (27.4, (6.5, 36, 1.25, -10, 1.0)),
                                          (28.6, (6.8, 40, 1.2, -8, 1.0)), (29.8, (6.2, 34, 1.15, -6, 1.0)), (30.8, (6.0, 28, 1.15, -4, 1.0)), (31.6, (6.0, 26, 1.15, -4, 1.0)), (32.09, (6.0, 26, 1.15, -4, 1.0)), (32.7, (4.6, 24, 1.3, -6, 1.08)), (33.0, (4.3, 24, 1.32, -6, 1.1))])
            rcam(t, (mid, lerp(0.55, 0.0, ss((t - 27.0) / 1.0))), d, ang, h, roll, 34, lz, amp=0.03 if d > 3 else 0.015, blur=(0, 6, 52))
        else:   # 33.0-33.43 the tape: close 3/4 like his, FINISH sign behind him, breaking it a body ahead
            setcam((FINX + 1.9, -3.3, 1.15), (xs + 0.35, 0.55, 1.45), 34, blur=(4.5, 6, 18))   # from ahead of the line (his angle): hero nearest, rival behind   # whole FINISH sign in frame
        cap('I NEED TO WIN', Js, t, 24.5, 33.43); cap('I WANT TO WIN', Jr, t, 26.0, 33.43); return 'stadium', 'race'
    if t < 33.5:   # FINISH impact frame
        xs = FINX + 0.3 - VS * 1.08 * (33.1 - t); runner('son', t, xs, 0.3, 1.05, 22); runner('rival', t, xs - 1.6, -0.3, 1.0, 17, off=BEAT * 0.5)
        setcam((xs - 0.4, -5.6, 1.4), (xs - 0.4, 0, 1.2), 40); FX.append(('impact', 1)); capscreen('FINISH', (0.5, 0.16), t, 33.43, 33.5, 3.2); return 'stadium', 'impact'
    # the high wide: he slows, arms up on the bar, MOM + DAD run onto the track and hug him (his ending); CTA
    xs0 = FINX + 1.2 + VS * 1.08 * 0.4; tu = beat(60)
    sl = ss((t - 33.5) / 1.6); x = xs0 + VS * 1.08 * 1.6 * (1 - 0.5 * min(1, (t - 33.5) / 1.6)) * min(1, (t - 33.5) / 1.6) if t < 35.1 else xs0 + VS * 1.08 * 0.8
    if t < 35.1: Js = runner('son', t, x, 0.55, lerp(1.05, 0.35, sl), lerp(20, 4, sl))
    else:
        x = xs0 + VS * 1.08 * 0.8 + 0.45 * min(t - 35.1, tu - 0.4 - 35.1)
        sp = keyed(t, [(35.1, STAND), (tu - 0.4, STAND), (tu, ARMS_UP), (37.3, ARMS_UP), (37.8, STAND), (39.0, STAND), (39.35, AHUG)])
        Js = pose_fig('son', walk_pose(t, 0.35) if t < tu - 0.4 else sp, (x, 0.55, 0), YAW_R if t < 38.6 else lerp(YAW_R, YAW_OUT, ss((t - 38.6) / 0.4)))
    xe = xs0 + VS * 1.08 * 0.8 + 0.45 * (tu - 0.4 - 35.1)
    for nm, side, dy in (('dad', -1, 0.0), ('mom', 1, 0.3)):   # parents run in from the left, colourful, then hug from both sides
        if t > 37.4:
            px = spl(t, [(37.4, (xe - 9.0 + dy,)), (39.0, (xe + side * 0.42,))])[0]
            if t < 39.0: pose_fig(nm, run_pose(t, 0.6, 9), (px, 0.55 + dy, 0), YAW_R, rz=run_root(t, F[nm].sc, 0.6))
            else:
                hp = dict(AHUG); hp['nk'] = 14; hp['lean'] = 8
                pose_fig(nm, keyed(t, [(39.0, STAND), (39.35, hp)]), (px, 0.55 + dy, 0), YAW_R if side < 0 else YAW_L, tear=1.0) if nm == 'dad' else pose_fig(nm, keyed(t, [(39.0, STAND), (39.35, hp)]), (px, 0.55 + dy, 0), YAW_L)
    if t > 38.4: runner('rival', t, xe - 7 + 0.5 * (t - 38.4), -0.8, 0.3, 3)
    d, h, lz, fov = spl(t, [(33.5, (9.5, 1.5, 1.6, 30)), (38.04, (9.8, 1.55, 1.65, 30)), (39.93, (13.0, 2.2, 1.95, 30)), (41.9, (13.6, 2.3, 2.0, 30))])   # ReelMimic shot 10: hold, then sine pull-out + rise 38.04-39.93   # ReelMimic shot 10: his ending PULLS OUT + rises
    cxx = spl(t, [(33.5, (x - 0.2,)), (38.0, (xe - 0.6,)), (41.9, (xe,))])[0]
    setcam((cxx, 0.55 - d, h), (cxx, lerp(0.55, 6.0, ss((d - 11.0) / 4.0)), lz), fov, blur=(d, 1, 0) if t > 39 else None)
    if 'dad' in SHOWN: cap('WORTH EVERY THREAD.', F['dad'].J, t, 39.8, 41.5)
    capscreen('TAG THE PERSON WHO\nSACRIFICED FOR YOU.', (0.5, 0.2), t, 40.2, 41.9, 1.6)
    FX.append(('fade', ss((t - 41.55) / 0.35)))
    return 'stadium', 'race'
SHOWN = set(); HIDE = {}; FX = []
PROPS = dict(splash=splash, wallet=[wallet], jar=[jar, jlab, jtxt], oshoe=oshoe, newsh=newsh, plate=[plate, food], hang=hang, coins=coins, jcoins=jcoins, medal=[medal, ribbon])
SETS_LOOK = {'stadium': ((0.004, 0.006, 0.014), 1.0), 'garage': ((0.03, 0.02, 0.012), 1.0), 'kitchen': ((0.03, 0.02, 0.012), 1.0), 'hallway': ((0.03, 0.02, 0.012), 1.0), 'street': ((0.002, 0.003, 0.008), 1.0)}
WHITE_OV = mat('impactwhite', (1, 1, 1), emit=3.0)
def apply(t):
    setname, mode = shot(t)
    for k, col in SETS.items(): col.hide_render = not (k == setname or (k == 'finish' and setname == 'stadium'))
    if mode == 'impact':
        for k, col in SETS.items(): col.hide_render = not (k == 'finish' and setname == 'stadium')
    for k, col in FIGC.items(): col.hide_render = k not in SHOWN
    FGC.hide_render = not (setname == 'stadium' and mode == 'race')
    FINPOLE.hide_render = 33.0 <= t < 33.5
    for k, obs in PROPS.items():
        for o in obs:
            if k not in ('coins', 'jcoins', 'splash'): o.hide_render = HIDE.get(k, True)
            elif HIDE.get(k, True): o.hide_render = True
    VL.material_override = WHITE_OV if mode == 'impact' else None
    if mode == 'impact': world((0, 0, 0), 0)
    else: world(*SETS_LOOK[setname])
    return setname, mode
# ======================= post (PIL): glow, captions, rain, impact lines, flashes, grade =======================
# ======================= post (PIL/numpy): depth motion blur, bloom transitions, rain, impact, captions =======================
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import OpenEXR
def proj(p):
    from bpy_extras.object_utils import world_to_camera_view
    v = world_to_camera_view(S, cam, Vector(p)); return v.x, 1 - v.y, v.z
def depth(exr):
    f = OpenEXR.File(exr); P_ = {}
    for p in f.parts:
        for k, c in p.channels.items(): P_[k] = c.pixels
    return np.minimum(np.asarray(P_['ViewLayer.Depth.Z'], np.float32), 1e4)
def qblur(a, g, streak):   # quarter-size gaussian + horizontal streak (camera tracking blur), back to full size
    H_, W_ = a.shape[:2]; im = Image.fromarray(a.astype(np.uint8)).resize((W_ // 4, H_ // 4), Image.BILINEAR)
    if g: im = im.filter(ImageFilter.GaussianBlur(g / 4))
    q = np.asarray(im, np.float32)
    if streak:
        n = max(1, int(streak / 4)); acc = np.zeros_like(q)
        for k in range(-n, n + 1): acc += np.roll(q, k, 1)
        q = acc / (2 * n + 1)
    return np.asarray(Image.fromarray(q.astype(np.uint8)).resize((W_, H_), Image.BILINEAR), np.float32)
FNT = {}
def font(px):
    if px not in FNT: FNT[px] = ImageFont.truetype(FONTB, px)
    return FNT[px]
def post(png, t, setname, mode, z):
    im = Image.open(png).convert('RGB'); Wd, Ht = im.size; a = np.asarray(im).astype(np.float32); rnd = random.Random(int(t * 1000))
    if mode == 'impact':
        g = a.mean(2); m = g > 60; a[:] = 255; a[m] = 0   # his impact: BLACK silhouette on WHITE, black speed lines
        ov = Image.new('L', (Wd, Ht), 0); dr = ImageDraw.Draw(ov); cx, cy = Wd * 0.5, Ht * 0.48
        for i in range(70):
            ang = rnd.uniform(0, 2 * math.pi); r0 = rnd.uniform(0.3, 0.44) * Ht; r1 = Ht * 1.2
            dr.line([(cx + r0 * math.cos(ang), cy + r0 * math.sin(ang)), (cx + r1 * math.cos(ang), cy + r1 * math.sin(ang))], fill=255, width=rnd.choice([2, 3, 5, 8]))
        o = np.asarray(ov, np.float32); bg = ~m; a[bg] = np.minimum(a[bg], 255 - o[bg][:, None])
    else:
        bp = BLURP[0]
        if bp and z is not None and z.shape[:2] == a.shape[:2]:   # background only: hero (focus plane) stays crisp
            fz = bp[0] if bp[0] else float(np.percentile(z[z < 1e3], 5)) + 0.5
            m = np.clip((z - fz * 1.35) / max(0.5, fz * 0.9), 0, 1)[..., None]
            a = a * (1 - m) + qblur(a, bp[1], bp[2]) * m
        hi = (a.min(2) > 235).astype(np.uint8) * 255
        q = Image.fromarray(hi).resize((Wd // 4, Ht // 4), Image.BILINEAR); gl = Image.blend(q.filter(ImageFilter.GaussianBlur(3)), q.filter(ImageFilter.GaussianBlur(10)), 0.5).resize((Wd, Ht), Image.BILINEAR)
        a = a + 0.45 * np.asarray(gl, np.float32)[..., None] * np.array([1.0, 0.97, 0.9])
        if mode == 'rain':
            ov = Image.new('L', (Wd // 2, Ht // 2), 0); dr = ImageDraw.Draw(ov)
            for i in range(420):
                x = rnd.uniform(0, Wd / 2); y = rnd.uniform(-40, Ht / 2); L_ = rnd.uniform(18, 46); dr.line([(x, y), (x - L_ * 0.12, y + L_)], fill=rnd.randint(60, 150), width=1)
            r = np.asarray(ov.resize((Wd, Ht), Image.BILINEAR), np.float32)[..., None] / 255; a = a + r * (np.array([190, 200, 225]) - a) * 0.5
            for i in range(5):   # drops on the lens
                x, y, rr = rnd.uniform(0, Wd), rnd.uniform(0, Ht), rnd.uniform(6, 16) * Wd / 1080
                yy, xx = np.ogrid[max(0, int(y - rr)):min(Ht, int(y + rr)), max(0, int(x - rr)):min(Wd, int(x + rr))]
                mm = ((yy - y) ** 2 + (xx - x) ** 2) < rr * rr; sl = a[max(0, int(y - rr)):min(Ht, int(y + rr)), max(0, int(x - rr)):min(Wd, int(x + rr))]; sl[mm] = sl[mm] * 0.7 + 60
        if setname == 'stadium':   # ReelMimic look check v3: stadium was ~40% darker than his, 18-46% crushed black (his <7%), less colour
            g_ = a.mean(2, keepdims=True); a = g_ + (a - g_) * 1.35; a = a * 1.35 + 16
        if setname == 'kitchen': a = a * 0.66   # v3b look check: kitchen L .37 vs his .22
        vg = 0.2 if setname == 'stadium' else 0.32
        yy, xx = np.mgrid[0:Ht:8, 0:Wd:8]; v = 1 - vg * (((xx / Wd - 0.5) * 1.3) ** 2 + ((yy / Ht - 0.48) * 1.0) ** 2) * 2.2
        v = np.asarray(Image.fromarray((np.clip(v, 0, 1) * 255).astype(np.uint8)).resize((Wd, Ht), Image.BILINEAR), np.float32)[..., None] / 255; a = a * v
        if mode == 'warm': a = a * np.array([1.04, 1.0, 0.93])
    for k, v_ in FX:
        if k == 'bloom' and v_ > 0:   # his transition: everything glows and washes to warm white, then settles
            v_ = max(0, min(1, v_)); g = qblur(np.clip(a, 0, 255), 40, 0)
            a = a + g * 0.9 * v_; a = a + (250 - a) * 0.75 * v_ ** 1.5
        if k == 'fade': a = a * (1 - v_)
    a += np.random.default_rng(int(t * 30)).normal(0, 1.0, a.shape[:2])[..., None]
    im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)); boxes = []
    for txt, anc, size, alpha, age in CAPS:   # his captions: bold white caps over the speaker, soft shadow, pop-in, never overlapping
        if alpha <= 0: continue
        if anc[0] == 'S': x, y = anc[1][0] * Wd, anc[1][1] * Ht
        else:
            x, y, zz = proj(anc); x *= Wd; y *= Ht
            if zz <= 0: continue
        pop = 0.8 + 0.2 * ss(age / 0.12) + 0.06 * math.sin(min(1, age / 0.2) * math.pi)
        fs = int(Ht * 0.021 * size * pop); fnt = font(fs); lines = txt.split('\n'); lh = fs * 1.18
        wmax = max(ImageDraw.Draw(im).textlength(l, font=fnt) for l in lines); x = min(max(x, wmax / 2 + Wd * 0.04), Wd - wmax / 2 - Wd * 0.04)
        top = y - len(lines) * lh
        for bx in boxes:   # push up until it clears every caption already placed
            if abs(x - bx[0]) < (wmax + bx[2]) / 2 + 8 and top < bx[1] + bx[3] and top + len(lines) * lh > bx[1]: top = bx[1] - len(lines) * lh - 6
        boxes.append((x, top, wmax, len(lines) * lh))
        sh = Image.new('L', im.size, 0); ds = ImageDraw.Draw(sh)
        for i, ln in enumerate(lines): ds.text((x - ImageDraw.Draw(im).textlength(ln, font=fnt) / 2 + 2, top + i * lh + 3), ln, font=fnt, fill=int(210 * alpha))
        sh = sh.filter(ImageFilter.GaussianBlur(4)); im.paste(Image.new('RGB', im.size, (0, 0, 0)), (0, 0), sh)
        tl = Image.new('L', im.size, 0); dt_ = ImageDraw.Draw(tl)
        for i, ln in enumerate(lines): dt_.text((x - dt_.textlength(ln, font=fnt) / 2, top + i * lh), ln, font=fnt, fill=int(255 * alpha))
        im.paste(Image.new('RGB', im.size, (0, 0, 0) if mode == 'impact' else (255, 255, 255)), (0, 0), tl)
    im.save(png)
# ======================= render loop (every frame real; no RIFE: it ghosted the captions in v2) =======================
S.render.image_settings.media_type = 'MULTI_LAYER_IMAGE'; S.render.image_settings.file_format = 'OPEN_EXR_MULTILAYER'; S.render.image_settings.color_depth = '32'
dump = []
ONLY = [float(x) for x in os.environ.get('TIMES', '').split(',') if x.strip()]
frames = [int(round(x * FPS)) for x in ONLY] if ONLY else range(F0, F1 + 1)
for f in frames:
    t = f / FPS; setname, mode = apply(t)
    if DUMP:
        dump.append({'f': f, 't': t, 'cam': list(cam.location), 'camb': CAMB[0], 'set': setname, 'lens': cd.lens, 'caps': [c[0] for c in CAPS], 'figs': {k: {j: list(v) for j, v in F[k].J.items()} for k in SHOWN}}); continue
    bpy.context.view_layer.update()
    exr = os.path.join(OUT, 'tmp_%05d.exr' % f); S.render.filepath = exr; S.cycles.samples = 4 if mode == 'impact' else SPP; bpy.ops.render.render(write_still=True)
    im = bpy.data.images['Render Result']; st = S.render.image_settings; st.media_type = 'IMAGE'; st.file_format = 'PNG'; st.color_depth = '8'
    png = exr.replace('.exr', '.png'); im.save_render(png, scene=S); st.media_type = 'MULTI_LAYER_IMAGE'; st.file_format = 'OPEN_EXR_MULTILAYER'; st.color_depth = '32'
    dst = os.path.join(OUT, 'f%05d.png' % f); far = setname in ('stadium', 'street')
    subprocess.run([sys.executable, os.path.join(KIT, 'ink.py'), exr, png, dst, '30' if far else '9', '--ink', '3' if RS == 1 else '5', '--inkz', '6', '--inkc', '14,12,14' if mode == 'warm' else '10,12,20',
                    '--hz', '60' if far else '12', '--haze', '8,10,18,0.3' if far else '20,14,10,0.2', '--size', '%dx%d' % (540 * RS, 960 * RS)], check=True)
    try: z = depth(exr)
    except Exception: z = None
    post(dst, t, setname, mode, z); os.remove(exr); os.remove(png)
if DUMP: json.dump(dump, open(DUMP, 'w'))
