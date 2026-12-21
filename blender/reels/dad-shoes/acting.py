# acting + cameras + render loop (exec'd from scene.py; shares its globals). Times = ref timeline (sound from frame 1).
GX, KX, HX, SX = 1000, 2000, 3000, 4000
VS = run_speed(0.92); VR = run_speed(0.95)
def ss(x): x = max(0.0, min(1.0, x)); return x * x * (3 - 2 * x)
def lerp(a_, b_, w): return a_ + (b_ - a_) * w
def keyv(t, keys):   # piecewise smooth over (t, value-tuple)
    if t <= keys[0][0]: return keys[0][1]
    if t >= keys[-1][0]: return keys[-1][1]
    for (ta, va), (tb, vb) in zip(keys, keys[1:]):
        if ta <= t <= tb:
            w = ss((t - ta) / (tb - ta)); return tuple(x + (y - x) * w for x, y in zip(va, vb))
FGO = [(o, o.location.y + 0.62) for o in FGC.objects]
def setcam(loc, tgt, fov, focus=None, fstop=2.8):
    for o, ry in FGO: o.location.y = ry - 1.6 * math.tan(math.radians(fov) / 2) + 0.035
    cam.location = loc; cam.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    cd.lens = 12 / math.tan(math.radians(fov) / 2); cd.dof.use_dof = focus is not None
    if focus is not None: cd.dof.focus_distance = focus; cd.dof.aperture_fstop = fstop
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
def cap(txt, J, t, t0, t1, big=False):
    if t0 <= t < t1: CAPS.append((txt, tuple(Vector(J['head']) + Vector((0, 0, 0.42 * (1.25 if big else 1)))), 1.0 if not big else 1.35, min(1, (t - t0) / 0.08, (t1 - t) / 0.08)))
def capscreen(txt, xy, t, t0, t1, size=1.0):
    if t0 <= t < t1: CAPS.append((txt, ('S', xy), size, min(1, (t - t0) / 0.15, (t1 - t) / 0.15)))
def stadium_runners(t, x_son, x_riv, ys=0.55, yr=-0.65, amp=1.0, ramp=1.0):
    Js = pose_fig('son', run_pose(t, amp), (x_son, ys, 0), YAW_R, lift=run_bob(t) * amp)
    Jr = pose_fig('rival', run_pose(t + BEAT * 0.37, ramp, 12), (x_riv, yr, 0), YAW_R, lift=run_bob(t + BEAT * 0.37) * ramp)
    return Js, Jr
def shot(t):
    """-> (set name, mode). Poses every actor for time t, sets camera, captions."""
    SHOWN.clear(); CAPS.clear(); FX.clear()
    for k in ('wallet', 'jar', 'oshoe', 'newsh', 'plate', 'hang', 'coins', 'jcoins', 'medal'): HIDE[k] = True
    if t < 5.467:   # S1 stadium cold open: side tracking, rival pulls level ("I WANT TO WIN!"), push to the hero's face
        xs = VS * t; xr = xs + keyv(t, [(0, (-0.4,)), (1.6, (0.25,)), (2.4, (1.3,)), (3.6, (3.4,)), (5.5, (5.5,))])[0]
        Js, Jr = stadium_runners(t, xs, xr)
        d, dz, ahead, fov = keyv(t, [(0, (12.5, 2.3, 0.2, 32)), (1.3, (10.0, 2.0, 0.6, 32)), (2.0, (6.2, 1.55, 1.0, 32)), (2.7, (10.5, 2.0, 0.9, 32)),
                                     (3.7, (8.0, 1.8, 0.5, 32)), (4.3, (4.0, 1.4, 0.35, 32)), (5.0, (1.9, 1.3, 0.15, 32)), (5.467, (1.2, 1.42, 0.05, 32))])
        hz = lerp(0.8, Js['head'].z - 0.05, ss((t - 4.2) / 1.0))
        setcam((xs + ahead, 0.55 - d, dz), (xs + ahead * 0.6, 0.55, hz), fov, focus=d, fstop=0.4)
        cap('I WANT TO WIN!', Jr, t, 2.0, 3.75); return 'stadium', 'race'
    if t < 10.90:   # S2 garage: kid shows the torn shoe, dad kneels "DON'T WORRY, SON.", then close on the empty wallet
        if t < 9.33:
            Jk = pose_fig('kid', keyed(t, [(5.5, STAND), (5.85, SHOW_SHOE), (7.3, SHOW_SHOE), (7.6, KID_REACH)]), (GX + 0.42, 0.6, 0), YAW_L)
            Jd = pose_fig('dad', keyed(t, [(5.5, STAND), (beat(11) - 0.15, STAND), (beat(12), KNEEL), (beat(12) + 0.25, SHOULDERS)]), (GX - 0.5 + 0.22 * ss((t - beat(11)) / 0.6), 0.6, 0), YAW_R, tear=0.25)
            h = Vector(Jk['nlh']); HIDE['oshoe'] = not (t < 7.45)
            for i, o in enumerate(oshoe): o.location = h + Vector((-0.11, -0.03, 0.02 + i * 0.0)); o.rotation_euler = (0, -0.25, 0) if i == 0 else (0, 0, 0)
            oshoe[1].location = h + Vector((-0.2, -0.08, 0.01))
            push = ss((t - 5.467) / 3.8)
            setcam((GX - 0.05, 0.6 - lerp(9.6, 8.6, push), 1.3), (GX - 0.05, 0.6, lerp(1.25, 1.15, push)), 30)
            cap('MY SHOES TORE. I NEED NEW ONES.', Jk, t, 5.7, 7.35); cap("DON'T WORRY, SON.", Jd, t, 7.65, 9.25)
            if t < 5.62: FX.append(('flash', 1 - (t - 5.467) / 0.155))
        else:   # wallet close-up: open, tip, coins drop on the beats
            Jd = pose_fig('dad', keyed(t, [(9.33, WALLET), (9.9, WALLET_TIP), (10.9, WALLET_TIP)]), (GX - 0.3, 0.6, 0), YAW_R, tear=0.3)
            hn, hf = Vector(Jd['nlh']), Vector(Jd['flh']); c = (hn + hf) / 2 + Vector((0.04, 0, 0.0))
            HIDE['wallet'] = False; wallet.location = c; wallet.rotation_euler = (0, lerp(0.2, 1.1, ss((t - 9.7) / 0.3)), 0)
            for i, tb in enumerate((beat(16), beat(17))):   # 2 coins, each lands ON a beat
                o = coins[i]; o.hide_render = t < tb - 0.45
                dt = max(0, t - (tb - 0.45)); z = max(0.012, c.z - 4.9 * dt * dt)
                o.location = (c.x + 0.08 + i * 0.06, 0.55, z); o.rotation_euler = (dt * 9, 0, 0)
            HIDE['coins'] = False
            setcam((GX - 0.2, 0.6 - lerp(6.4, 5.6, ss((t - 9.33) / 1.5)), 1.2), (GX - 0.2, 0.6, lerp(1.1, 1.0, ss((t - 9.33) / 1.5))), 30)
            if t < 9.48: FX.append(('flash', 1 - (t - 9.33) / 0.15))
        return 'garage', 'warm'
    if t < 13.433:   # S3 TWIST 1: dad sees his torn sleeve, takes the NEW SHIRT jar, pours it out for the shoes
        Jd = pose_fig('dad', keyed(t, [(10.9, LOOK_SLEEVE), (11.35, LOOK_SLEEVE), (11.55, P(lean=-3, nk=-25, nsh=30, nel=20, fsh=150, fel=15)), (11.72, REACH_UP),
                                        (12.0, P(lean=6, nk=14, nsh=40, nel=95, fsh=62, fel=50)), (13.433, POUR)]), (GX - 0.75, 0.75, 0), YAW_R, tear=0.35)
        jx = Vector(SHELFJ[0]); hf = Vector(Jd['flh']); hn = Vector(Jd['nlh'])
        jl = Vector(jx) if t < 11.72 else hf + Vector((0.06, -0.05, -0.04))
        HIDE['jar'] = False; jar.location = jl; jar.rotation_euler = (0, 1.0 * ss((t - beat(20) + 0.15) / 0.25), 0); jlab.location = jl + Vector((0, -0.158, 0)); jlab.rotation_euler = jar.rotation_euler
        HIDE['jcoins'] = False
        for i, o in enumerate(jcoins):
            tb = beat(20) + i * BEAT / 3; dt = t - tb
            o.hide_render = dt < 0
            if dt >= 0: o.location = (lerp(jl.x + 0.12, hn.x, min(1, dt / 0.25)), 0.75 - 0.08, max(hn.z + 0.02 + 0.012 * i, jl.z - 4.9 * dt * dt)); o.rotation_euler = (0, 0, 0)
        w = ss((t - 11.6) / 0.8)   # push in to the NEW SHIRT jar for the pour
        tg = Vector((GX - 0.75, 0.75, 1.45)).lerp(Vector((jl.x - 0.15, 0.75, jl.z)), w)
        setcam((tg.x, 0.75 - lerp(6.0, 3.6, w), lerp(1.45, tg.z + 0.05, w)), tuple(tg), 30)
        if t < 11.05: FX.append(('flash', 1 - (t - 10.9) / 0.15))
        return 'garage', 'warm'
    if t < 18.20:   # S4: kneel, present orange shoes, LIFT (rip widens = TWIST 2), hug
        tl = beat(24)   # 14.81 lift on the bar
        Jd = pose_fig('dad', keyed(t, [(13.433, PRESENT), (beat(23), PRESENT), (tl - 0.15, P(lean=8, nth=40, nkn=60, fth=-5, fkn=40, nsh=80, nel=40, fsh=80, fel=40)), (tl + 0.25, LIFT), (16.0, LIFT), (16.6, HUGK), (18.2, HUGK)]),
                      (GX - 0.35, 0.6, 0), YAW_R, tear=0.35 + 0.65 * ss((t - tl - 0.1) / 0.35))
        up = ss((t - tl + 0.1) / 0.45) * (1 - ss((t - 16.0) / 0.55))
        hn, hf = Vector(Jd['nlh']), Vector(Jd['flh']); mid = (hn + hf) / 2
        kp = keyed(t, [(13.433, STAND), (beat(22), KID_REACH), (tl - 0.1, KID_REACH), (tl + 0.3, KID_UP), (16.0, KID_UP), (16.6, KID_HUG)])
        if up > 0.01:
            Jk0 = fk(kp, (0, 0, 0), YAW_L, F['kid'].sc); rz_target = mid.z - (Jk0['hip'].z + 0.05) + 0.0
            ground = fk(kp, (GX + 0.3, 0.6, 0), YAW_L, F['kid'].sc)['hip'].z
            Jk = pose_fig('kid', kp, (lerp(GX + 0.3, mid.x + 0.05, up), 0.6, 0), YAW_L, rz=lerp(ground - 0.0, rz_target, up) if up < 1 else rz_target)
        else: Jk = pose_fig('kid', kp, (GX + 0.3, 0.6, 0), YAW_L)
        # shoes: in dad's hands, then the kid's hands (held up high during the lift), then on his feet
        HIDE['newsh'] = t > 16.0
        src = mid if t < beat(23) + 0.2 else (Vector(Jk['nlh']) + Vector(Jk['flh'])) / 2
        for i, o in enumerate(newsh): o.location = src + Vector((-0.1, -0.05 + i * 0.1, 0.03)); o.rotation_euler = (0, 0, 0)
        F['kid'].shoes[0].data.materials[0] = ORANGE if t > 16.0 else OLDSHOE
        w = ss((t - 13.433) / 4.7)
        setcam((GX - 0.1, 0.6 - lerp(7.6, 6.6, w), lerp(1.4, 1.5, w)), (GX - 0.1, 0.6, lerp(1.3, 1.35, w)), 30)
        if t < 13.58: FX.append(('flash', 1 - (t - 13.433) / 0.15))
        return 'garage', 'warm'
    if t < 21.0:   # S5 kitchen: mom serves her own food, "AREN'T YOU EATING?" / "I'M NOT HUNGRY..."
        F['kid'].shoes[0].data.materials[0] = ORANGE
        Jk = pose_fig('kid', keyed(t, [(18.2, SIT), (18.95, SIT), (19.1, SIT_UP)]), (KX + 1.2, 0.95, 0), YAW_L, rz=0.66)
        mx = keyv(t, [(18.2, (KX - 1.2,)), (beat(30) + BEAT, (KX + 0.45,))])[0]
        walking = t < beat(30) + BEAT
        mp = walk_pose(t) if walking else keyed(t, [(beat(31) - 0.1, SERVE), (beat(31) + 0.35, STAND), (beat(32) + 0.05, HAND_CHEST), (21.0, HAND_CHEST)])
        if walking: mp = mix(mp, CARRY, 0.8); mp['nth'] = walk_pose(t)['nth']; mp['fth'] = walk_pose(t)['fth']; mp['nkn'] = walk_pose(t)['nkn']; mp['fkn'] = walk_pose(t)['fkn']
        elif t < beat(31) + 0.1: mp = mix(CARRY, SERVE, (t - beat(30) - BEAT) / 0.35)
        Jm = pose_fig('mom', mp, (mx, 0.75, 0), YAW_R)
        HIDE['plate'] = False; hm = (Vector(Jm['nlh']) + Vector(Jm['flh'])) / 2
        pl = hm + Vector((0.12, 0, 0)) if t < beat(31) + 0.05 else Vector((KX + 0.95, 0.9, 0.82))
        plate.location = pl; food.location = pl + Vector((0, 0, 0.04))
        w = ss((t - 18.2) / 2.8); setcam((KX + 0.3, 0.8 - lerp(9.0, 8.2, w), 1.3), (KX + 0.3, 0.8, 1.2), 30)
        cap("AREN'T YOU EATING?", Jk, t, 19.15, 20.0); cap("I'M NOT HUNGRY.", Jm, t, 20.05, 21.0); cap('YOU NEED ENERGY TO TRAIN.', dict(head=Vector(Jm['head']) - Vector((0, 0, 0.12))), t, 20.25, 21.0)
        if t < 18.35: FX.append(('flash', 1 - (t - 18.2) / 0.15))
        return 'kitchen', 'warm'
    if t < 23.6:   # S6 TWIST 3: parents hug, dad's back to us, mom's hand on the hole; son peeks from the door and SEES it
        Jd = pose_fig('dad', AHUG, (HX + 0.05, 0.55, 0), YAW_IN, tear=-1, btear=1.0)
        Jm = pose_fig('mom', keyed(t, [(21.0, AHUG), (22.2, AHUG), (22.6, P(lean=4, nk=12, nsh=80, nel=95, fsh=95, fel=70)), (23.6, P(lean=4, nk=12, nsh=80, nel=95, fsh=95, fel=70))]), (HX + 0.05, 0.98, 0), YAW_OUT)
        F['kid'].shoes[0].data.materials[0] = ORANGE
        pk = keyed(t, [(21.0, PEEK), (22.4, PEEK), (22.9, P(lean=2, nk=-6, nsh=5, nel=10, fsh=5, fel=10))])
        Jk = pose_fig('kid', pk, (HX + 1.62, 1.75, 0), math.pi + 0.35)
        w = ss((t - 21.0) / 2.6)
        setcam((HX + lerp(0.8, 0.85, w), 0.9 - lerp(8.6, 7.4, w), 1.3), (HX + lerp(0.8, 0.85, w), 1.0, 1.15), 30)
        if t < 21.15: FX.append(('flash', 1 - (t - 21.0) / 0.15))
        return 'hallway', 'warm'
    if t < 24.0:   # impact frame before the DROP: white silhouette sprinting on black, speed lines
        Js = pose_fig('son', run_pose(t, 1.1, 18), (SX, 0, 0), YAW_R); setcam((SX + 0.4, -2.4, 0.75), (SX + 0.1, 0, 0.75), 42)
        cap('I NEED TO WIN', Js, t, 23.6, 24.0); FX.append(('impact', 0)); return 'street', 'impact'
    if t < 27.867:   # S7 rain night street, footfalls on the beat after the drop; old torn shoes hang from the lamp (TWIST 4)
        xs = SX + 2 + VS * 0.9 * (t - 24.0); Js = pose_fig('son', run_pose(t, 0.9, 12), (xs, 1.3, 0), YAW_R, lift=run_bob(t) * 0.9)
        hx, hy, hz = STREETSHOE[0]; HIDE['hang'] = False; sw = 0.08 * math.sin(t * 2.1)
        for i in range(2):
            top = Vector((hx - 0.05 + i * 0.1, hy - 0.25, hz + 0.5)); bot = top + Vector((math.sin(sw + i * 0.2) * 0.5, 0, -math.cos(sw) * 0.5))
            hang[2 + i].location = top; hang[2 + i].rotation_euler = (0, math.pi - (sw + i * 0.2), 0); hang[i].location = bot + Vector((-0.1, 0, -0.03)); hang[i].rotation_euler = (0, 0.4 * (i - 0.5), 0)
        cx = xs - 0.3 - 0.5 * ss((t - 24.0) / 3.8)
        setcam((cx, 1.3 - 11.5, 2.0), (cx + 0.6, 1.3, 2.2), 34, focus=11.5, fstop=4.0)
        cap('I NEED TO WIN', Js, t, 24.45, 27.8); FX.append(('rain', 1.0)); return 'street', 'rain'
    if t < 33.2:   # S8 the final: neck and neck, "I NEED" vs "I WANT", pushes in and out on the bars
        xs = FINX - VS * (33.36 - t); xr = xs + keyv(t, [(27.867, (1.5,)), (29.0, (0.9,)), (30.5, (0.2,)), (31.5, (-0.1,)), (33.2, (-0.35,))])[0]
        Js, Jr = stadium_runners(t, xs, xr, 0.55, -0.65)
        mid = (xs + xr) / 2
        d, ahead, dz, side, fov = keyv(t, [(27.867, (11.0, 2.5, 2.1, 0, 32)), (29.0, (7.5, 1.6, 1.7, 0.0, 32)), (30.0, (5.2, 1.2, 1.5, 0, 32)),
                                           (31.0, (4.6, 0.4, 1.45, 0, 32)), (31.7, (11.0, 0.6, 2.0, 0, 32)), (32.6, (12.5, 1.5, 2.2, 0, 32)), (33.2, (12.5, 2.0, 2.2, 0, 32))])
        setcam((mid + ahead, -0.05 - d, dz), (mid + ahead * 0.4, 0, 0.85), fov, focus=d + 0.3, fstop=0.4)
        cap('I NEED TO WIN', Js, t, 27.95, 33.2); cap('I WANT TO WIN', Jr, t, 27.95, 33.2)
        return 'stadium', 'race'
    if t < 33.5:   # FINISH impact frame (music dips here)
        xs = FINX - VS * (33.36 - t); Js, Jr = stadium_runners(t, xs, xs - 0.35, 0.3, -0.3)
        setcam((FINX - 0.8, -6.8, 1.6), (FINX - 0.4, 0, 1.6), 40); FX.append(('impact', 1)); capscreen('FINISH', (0.5, 0.17), t, 33.2, 33.5, 3.2); return 'stadium', 'impact'
    # S10 the high wide: he slows, arms up on the bar, runs to dad at the barrier, dad lifts him (callback), "WORTH EVERY THREAD."
    tu = beat(60)   # 36.27 arms up
    xs0 = FINX + 1.5
    dec = keyv(t, [(33.5, (0.0,)), (35.0, (1.0,))])[0]
    if t < 35.0:
        amp = lerp(1.0, 0.35, dec); x = xs0 + VS * ((t - 33.5) - 0.5 * (t - 33.5) * dec)
        Js = pose_fig('son', run_pose(t, amp, lerp(13, 4, dec)), (x, 0.55, 0), YAW_R, lift=run_bob(t) * amp)
    X0 = xs0 + VS * (1.5 - 0.75); XD = X0 + 2.2   # dad stands in the front row at XD
    dad_y = 6.95
    if 35.0 <= t < 40.0:
        if t < tu - 0.4: Js = pose_fig('son', walk_pose(t, 0.35), (X0 + 0.5 * (t - 35.0), 0.55, 0), YAW_R)
        elif t < 37.4: Js = pose_fig('son', keyed(t, [(tu - 0.4, STAND), (tu, ARMS_UP), (37.1, ARMS_UP), (37.4, STAND)]), (X0 + 0.5 * (tu - 0.4 - 35.0), 0.55, 0), YAW_R)
        else:   # turns, jogs to the barrier, lifted over it on beat 64 (38.71)
            xa = X0 + 0.5 * (tu - 0.4 - 35.0); w = ss((t - 37.4) / 1.1)
            tl = beat(64); up = ss((t - tl) / 0.5)
            Jd0 = fk(ARMS_DAD, (XD, dad_y, 0), YAW_OUT, 1.0)
            if t < tl: Js = pose_fig('son', walk_pose(t, 0.5, 1.0) if w < 1 else KID_REACH, (lerp(xa, XD, w), lerp(0.55, 5.75, w), 0), lerp(0, YAW_IN, ss((t - 37.4) / 0.4)))
            else:
                Js = pose_fig('son', KID_HUG, (XD, lerp(5.75, dad_y - 0.4, up), 0), YAW_IN, rz=lerp(0.62, 0.92, up))
    if t >= 40.0:   # closer: the hug over the barrier, torn sleeve in view
        Js = pose_fig('son', KID_HUG, (XD, dad_y - 0.4, 0), YAW_IN, rz=0.92)
    HOLD = P(lean=-6, nk=-8, nsh=85, nel=70, fsh=85, fel=70)
    dp = keyed(t, [(33.5, STAND), (beat(56), STAND), (beat(57), ARMS_DAD), (37.6, ARMS_DAD), (38.4, LEAN_OVER), (beat(64), LEAN_OVER), (beat(64) + 0.45, HOLD), (41.9, HOLD)])
    dp = dict(dp); dp.update(nth=2, nkn=3, fth=-2, fkn=3)
    Jd = pose_fig('dad', dp, (XD, dad_y, 0), YAW_OUT, rz=None, tear=1.0)
    pose_fig('mom', keyed(t, [(33.5, STAND), (36.0, STAND), (36.4, ARMS_UP), (37.4, ARMS_UP), (37.9, HAND_CHEST), (41.9, HAND_CHEST)]), (XD - 0.75, dad_y + 0.1, 0), YAW_OUT + 0.3)
    for i, nm in enumerate(('r3', 'r4')):   # the others walk in at the end (ref 40-42 s)
        if t > 38.5: pose_fig(nm, walk_pose(t + i * 0.3, 0.35), (FINX - 4 + 0.6 * (t - 38.5) - i * 1.2, -0.6 - i * 1.0, 0), YAW_R)
    if t < 40.0:
        setcam((XD - 1.5, -15.0, 1.7), (XD - 1.5, 8.0, 2.4), 30, focus=15.5, fstop=1.0)
    else:
        w = ss((t - 40.0) / 1.9); setcam((XD - 5.6 + 0.6 * w, dad_y - 2.8, 1.55), (XD, dad_y - 0.25, 1.35), 30, focus=6.2, fstop=1.2)
        cap('WORTH EVERY THREAD.', Jd, t, 40.15, 41.9, big=True); capscreen('What did your parents give up for you?', (0.5, 0.80), t, 40.5, 41.9, 1.35)
        FX.append(('fade', ss((t - 41.35) / 0.55)))
    return 'stadium', 'race'
SHOWN = set(); HIDE = {}; FX = []
PROPS = dict(wallet=[wallet], jar=[jar, jlab, jtxt], oshoe=oshoe, newsh=newsh, plate=[plate, food], hang=hang, coins=coins, jcoins=jcoins, medal=[medal, ribbon])
SETS_LOOK = {'stadium': ((0.004, 0.006, 0.014), 1.0), 'garage': ((0.03, 0.02, 0.012), 1.0), 'kitchen': ((0.03, 0.02, 0.012), 1.0), 'hallway': ((0.03, 0.02, 0.012), 1.0), 'street': ((0.002, 0.003, 0.008), 1.0)}
WHITE_OV = mat('impactwhite', (1, 1, 1), emit=3.0)
def apply(t):
    setname, mode = shot(t)
    for k, col in SETS.items(): col.hide_render = not (k == setname or (k == 'finish' and setname == 'stadium'))
    if mode == 'impact':
        for k, col in SETS.items(): col.hide_render = not (k == 'finish' and setname == 'stadium')
    for k, col in FIGC.items(): col.hide_render = k not in SHOWN
    FGC.hide_render = not (setname == 'stadium' and mode == 'race')
    for k, obs in PROPS.items():
        for o in obs:
            if k not in ('coins', 'jcoins'): o.hide_render = HIDE.get(k, True)
            elif HIDE.get(k, True): o.hide_render = True
    VL.material_override = WHITE_OV if mode == 'impact' else None
    if mode == 'impact': world((0, 0, 0), 0)
    else: world(*SETS_LOOK[setname])
    return setname, mode
# ======================= post (PIL): glow, captions, rain, impact lines, flashes, grade =======================
from PIL import Image, ImageDraw, ImageFont, ImageFilter
def proj(p):
    from bpy_extras.object_utils import world_to_camera_view
    v = world_to_camera_view(S, cam, Vector(p)); return v.x, 1 - v.y, v.z
def post(png, t, setname, mode):
    im = Image.open(png).convert('RGB'); Wd, Ht = im.size; a = np.asarray(im).astype(np.float32)
    rnd = random.Random(int(t * 1000))
    if mode == 'impact':   # black/white manga impact: figure white, ink black, radial speed lines
        g = a.mean(2); m = g > 60; a[:] = 0; a[m] = 255; ink_ = (g > 8) & (g <= 60); a[ink_] = 0
        ov = Image.new('L', (Wd, Ht), 0); dr = ImageDraw.Draw(ov); cx, cy = Wd * 0.5, Ht * 0.48
        for i in range(70):
            ang = rnd.uniform(0, 2 * math.pi); r0 = rnd.uniform(0.28, 0.42) * Ht; r1 = Ht * 1.2
            dr.line([(cx + r0 * math.cos(ang), cy + r0 * math.sin(ang)), (cx + r1 * math.cos(ang), cy + r1 * math.sin(ang))], fill=255, width=rnd.choice([2, 3, 5, 8]))
        o = np.asarray(ov, np.float32) / 255; bg = ~m
        a[bg] = np.maximum(a[bg], (o[bg] * 255)[:, None])
        for i in range(8):   # flecks
            x, y = rnd.uniform(0.1, 0.9) * Wd, rnd.uniform(0.1, 0.9) * Ht; s_ = rnd.uniform(6, 14) * Wd / 1080
            a[int(y):int(y + s_), int(x):int(x + s_)] = 255
    else:
        m = (a.min(2) > 235).astype(np.uint8) * 255   # bloom on whites (hero, bulbs, floods)
        q = Image.fromarray(m).resize((Wd // 4, Ht // 4), Image.BILINEAR); gl = Image.blend(q.filter(ImageFilter.GaussianBlur(3)), q.filter(ImageFilter.GaussianBlur(10)), 0.5).resize((Wd, Ht), Image.BILINEAR)
        a = a + 0.45 * np.asarray(gl, np.float32)[..., None] * np.array([1.0, 0.97, 0.9])
        if mode == 'rain':
            ov = Image.new('L', (Wd // 2, Ht // 2), 0); dr = ImageDraw.Draw(ov)
            for i in range(420):
                x = rnd.uniform(0, Wd / 2); y = rnd.uniform(-40, Ht / 2); L_ = rnd.uniform(18, 46); dr.line([(x, y), (x - L_ * 0.12, y + L_)], fill=rnd.randint(60, 150), width=1)
            r = np.asarray(ov.resize((Wd, Ht), Image.BILINEAR), np.float32)[..., None] / 255; a = a + r * (np.array([190, 200, 225]) - a) * 0.55
        yy, xx = np.mgrid[0:Ht:8, 0:Wd:8]; v = 1 - 0.38 * (((xx / Wd - 0.5) * 1.3) ** 2 + ((yy / Ht - 0.48) * 1.0) ** 2) * 2.2
        v = np.asarray(Image.fromarray((np.clip(v, 0, 1) * 255).astype(np.uint8)).resize((Wd, Ht), Image.BILINEAR), np.float32)[..., None] / 255; a = a * v
        if mode == 'warm': a = a * np.array([1.04, 1.0, 0.92])
    for k, v_ in FX:
        if k == 'flash': a = a + (255 - a) * max(0, min(1, v_)) * 0.85
        if k == 'fade': a = a * (1 - v_)
    a += np.random.default_rng(int(t * 30)).normal(0, 2.2, a.shape[:2])[..., None]   # fine grain
    im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)); dr = ImageDraw.Draw(im)
    for txt, anc, size, alpha in CAPS:   # his caption style: small white bold caps over the speaker's head, dark soft shadow
        if alpha <= 0: continue
        if anc[0] == 'S': x, y = anc[1][0] * Wd, anc[1][1] * Ht
        else:
            x, y, z = proj(anc); x *= Wd; y *= Ht
            if z <= 0: continue
        fs = int(Ht * 0.0155 * size); fnt = ImageFont.truetype(FONT, fs)
        try: fnt.set_variation_by_name('ExtraBold')
        except Exception: pass
        lines = [txt]
        if len(txt) > 20 and anc[0] != 'S':
            cut = txt.find('. ') + 1 if '. ' in txt else len(txt) // 2; lines = [txt[:cut].strip(), txt[cut:].strip()]
        lh = fs * 1.15; x = min(max(x, Wd * 0.2), Wd * 0.8)
        for i, ln in enumerate(lines):
            w_ = dr.textlength(ln, font=fnt); yy_ = y - (len(lines) - 1 - i) * lh - lh
            sh = Image.new('L', im.size, 0); ImageDraw.Draw(sh).text((x - w_ / 2 + 2, yy_ + 3), ln, font=fnt, fill=int(200 * alpha))
            sh = sh.filter(ImageFilter.GaussianBlur(3)); im.paste(Image.new('RGB', im.size, (0, 0, 0)), (0, 0), sh)
            dr = ImageDraw.Draw(im); dr.text((x - w_ / 2, yy_), ln, font=fnt, fill=tuple(int(255 * alpha + c * (1 - alpha)) for c in (0, 0, 0)) if alpha < 1 else (255, 255, 255))
    im.save(png)
# ======================= render loop =======================
STEP = int(os.environ.get('FRAME_STEP', '1') or 1); KEEP = set(int(x) for x in (os.environ.get('FRAME_KEEP', '') or '').split(',') if x.strip())
for c in CUTS: KEEP |= {int(c * FPS) - 1, int(c * FPS), int(c * FPS) + 1, int(c * FPS) + 2}
KEEP |= set(range(int(23.6 * FPS), int(24.0 * FPS) + 2)) | set(range(int(33.2 * FPS), int(33.5 * FPS) + 2)) | {int(9.33 * FPS), int(9.33 * FPS) + 1}
S.render.image_settings.media_type = 'MULTI_LAYER_IMAGE'; S.render.image_settings.file_format = 'OPEN_EXR_MULTILAYER'; S.render.image_settings.color_depth = '32'
dump = []
ONLY = [float(x) for x in os.environ.get('TIMES', '').split(',') if x.strip()]   # test stills at given seconds
frames = [int(round(x * FPS)) for x in ONLY] if ONLY else range(F0, F1 + 1)
for f in frames:
    if not ONLY and STEP > 1 and f % STEP and f not in KEEP: continue
    t = f / FPS; setname, mode = apply(t)
    if DUMP:
        dump.append({'f': f, 'cam': list(cam.location), 'figs': {k: {j: list(v) for j, v in F[k].J.items()} for k in SHOWN}}); continue
    bpy.context.view_layer.update()
    exr = os.path.join(OUT, 'tmp_%05d.exr' % f); S.render.filepath = exr; S.cycles.samples = 4 if mode == 'impact' else SPP; bpy.ops.render.render(write_still=True)
    im = bpy.data.images['Render Result']; st = S.render.image_settings; st.media_type = 'IMAGE'; st.file_format = 'PNG'; st.color_depth = '8'
    png = exr.replace('.exr', '.png'); im.save_render(png, scene=S); st.media_type = 'MULTI_LAYER_IMAGE'; st.file_format = 'OPEN_EXR_MULTILAYER'; st.color_depth = '32'
    dst = os.path.join(OUT, 'f%05d.png' % f)
    far = setname in ('stadium', 'street')
    subprocess.run([sys.executable, os.path.join(KIT, 'ink.py'), exr, png, dst, '30' if far else '9', '--ink', '3' if RS == 1 else '5', '--inkz', '6', '--inkc', '14,12,14' if mode == 'warm' else '10,12,20',
                    '--hz', '60' if far else '12', '--haze', '8,10,18,0.35' if far else '20,14,10,0.25', '--size', '%dx%d' % (540 * RS, 960 * RS)], check=True)
    post(dst, t, setname, mode); os.remove(exr); os.remove(png)
if DUMP: json.dump(dump, open(DUMP, 'w'))
