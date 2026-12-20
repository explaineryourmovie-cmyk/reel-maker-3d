"""Blindfold hall set (the person-approved hall2 look) as a builder: build(origin_y=-600) maps hall2 local coords to the
three.js engine layout: queue along +x at three z=HZ (blender y=-600), machine clamp at x=0, back lanes away from camera.
Lane 0 figures are NOT built (the motion engine supplies them). Returns (root_empty, arm_empty)."""
import bpy, math, random
from mathutils import Vector, Matrix
def build(origin_y=-600.0, RS=2):
    C = bpy.context; S = C.scene; random.seed(3); ARM0 = []
    before = set(bpy.data.objects)
    def mat(name, col, emit=0.0, rough=0.55, metal=0.0):
        m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']
        b.inputs['Base Color'].default_value = (*col, 1); b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metal
        if emit: b.inputs['Emission Color'].default_value = (*col, 1); b.inputs['Emission Strength'].default_value = emit
        return m
    def onlycam(ob):
        ob.visible_diffuse = False; ob.visible_glossy = False; ob.visible_transmission = False; ob.visible_shadow = False; ob.visible_volume_scatter = False
    def cyl(a, b, r, m, v=16):
        a, b = Vector(a), Vector(b); d = b - a
        bpy.ops.mesh.primitive_cylinder_add(vertices=v, radius=r, depth=max(d.length, 1e-3), location=(a + b) / 2)
        ob = C.object; ob.rotation_mode = 'QUATERNION'; ob.rotation_quaternion = d.to_track_quat('Z', 'Y'); ob.data.materials.append(m); bpy.ops.object.shade_smooth(); return ob
    def sph(c, r, m, sc=(1, 1, 1), seg=20):
        bpy.ops.mesh.primitive_uv_sphere_add(segments=seg, ring_count=seg // 2 + 2, radius=r, location=c); ob = C.object; ob.scale = sc; ob.data.materials.append(m); bpy.ops.object.shade_smooth(); return ob
    def box(c, s, m, rot=(0, 0, 0)):
        bpy.ops.mesh.primitive_cube_add(size=1, location=c, rotation=rot); ob = C.object; ob.scale = s; ob.data.materials.append(m); return ob
    def tube(a, b, r, m):  # capsule limb: cylinder + ball ends
        cyl(a, b, r, m); sph(a, r, m, seg=16); sph(b, r, m, seg=16)
    # ---------- materials ----------
    FRONT = mat('front', (0.5, 0.5, 0.7), rough=0.45); BACK = mat('back', (0.13, 0.13, 0.19), rough=0.5)
    WHITE = mat('white', (0.92, 0.92, 0.95), emit=0.35, rough=0.4)
    RED = mat('cloth', (1.0, 0.05, 0.05), rough=0.85)
    PIPE = mat('pipe', (0.55, 0.56, 0.62), rough=0.35, metal=0.5); METAL = mat('metal', (0.22, 0.23, 0.27), rough=0.4, metal=0.7); DARKM = mat('dark', (0.035, 0.038, 0.05), rough=0.6, metal=0.3)
    FLOOR = mat('floor', (0.05, 0.052, 0.062), rough=0.5, metal=0.3); WALL = mat('wall', (0.06, 0.062, 0.075), rough=0.85)
    PANEL = mat('panel', (0.75, 0.78, 0.85), emit=1.6); REDL = mat('redl', (1.0, 0.04, 0.05), emit=10); LAMP = mat('lamp', (0.85, 0.9, 1.0), emit=40)
    def beam_mat(k):
        m = bpy.data.materials.new('beam'); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
        o = nt.nodes.new('ShaderNodeOutputMaterial'); add = nt.nodes.new('ShaderNodeAddShader'); tr = nt.nodes.new('ShaderNodeBsdfTransparent')
        em = nt.nodes.new('ShaderNodeEmission'); em.inputs['Color'].default_value = (0.75, 0.82, 1.0, 1)
        lw = nt.nodes.new('ShaderNodeLayerWeight'); lw.inputs['Blend'].default_value = 0.5
        inv = nt.nodes.new('ShaderNodeMath'); inv.operation = 'SUBTRACT'; inv.inputs[0].default_value = 1.0; nt.links.new(lw.outputs['Facing'], inv.inputs[1])
        pw = nt.nodes.new('ShaderNodeMath'); pw.operation = 'POWER'; pw.inputs[1].default_value = 2.6; nt.links.new(inv.outputs[0], pw.inputs[0])
        tc = nt.nodes.new('ShaderNodeTexCoord'); sx = nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(tc.outputs['Generated'], sx.inputs[0])
        # fade toward the floor: generated Z = 1 at top (apex) -> 0 bottom
        pz = nt.nodes.new('ShaderNodeMath'); pz.operation = 'POWER'; pz.inputs[1].default_value = 2.0; nt.links.new(sx.outputs['Z'], pz.inputs[0])
        mu = nt.nodes.new('ShaderNodeMath'); mu.operation = 'MULTIPLY'; nt.links.new(pw.outputs[0], mu.inputs[0]); nt.links.new(pz.outputs[0], mu.inputs[1])
        mk = nt.nodes.new('ShaderNodeMath'); mk.operation = 'MULTIPLY'; mk.inputs[1].default_value = k; nt.links.new(mu.outputs[0], mk.inputs[0])
        nt.links.new(mk.outputs[0], em.inputs['Strength']); nt.links.new(tr.outputs[0], add.inputs[0]); nt.links.new(em.outputs[0], add.inputs[1]); nt.links.new(add.outputs[0], o.inputs[0])
        return m
    BEAM = beam_mat(0.3)
    INKC = bpy.data.collections.new('ink'); S.collection.children.link(INKC)
    def use_ink(on):
        C.view_layer.active_layer_collection = C.view_layer.layer_collection.children['ink'] if on else C.view_layer.layer_collection
    def build(fn, *a, **k):
        before = set(bpy.data.objects); r = fn(*a, **k); new = [o for o in bpy.data.objects if o not in before]
        with C.temp_override(active_object=new[0], selected_editable_objects=new, selected_objects=new):
            bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
        with C.temp_override(active_object=new[0], selected_editable_objects=new, selected_objects=new):
            bpy.ops.object.join()
        ob = new[0]; return ob, r
    TPL = {}
    def place(key, fn, args, loc, coll):
        if key not in TPL:
            ob, _ = build(fn, *args); ob.location = (0, 0, 0)  # template built at origin
            for c in list(ob.users_collection): c.objects.unlink(ob)
            TPL[key] = ob.data
        o = bpy.data.objects.new(key, TPL[key]); o.location = loc; coll.objects.link(o); return o
    # ---------- stickman (Z up, faces +X, feet at z=0) ----------
    def skin_fig(pts, edges, radii, m):
        me = bpy.data.meshes.new('fig'); me.from_pydata([tuple(p) for p in pts], edges, []); ob = bpy.data.objects.new('fig', me); C.collection.objects.link(ob)
        sk = ob.modifiers.new('sk', 'SKIN'); ob.modifiers.new('sub', 'SUBSURF').levels = 2
        for i, r in enumerate(radii): me.skin_vertices[0].data[i].radius = (r, r)
        me.skin_vertices[0].data[0].use_root = True
        ob.data.materials.append(m)
        C.view_layer.objects.active = ob; ob.select_set(True)
        for md in list(ob.modifiers): bpy.ops.object.modifier_apply(modifier=md.name)
        bpy.ops.object.shade_smooth(); ob.select_set(False); return ob
    def figure(x, y, m, pose='stand', band=False):
        hip = 0.95; nk = 1.5; lean = 0.05 if pose == 'blind' else 0.0
        hd = Vector((x + lean + (0.06 if pose == 'blind' else 0), y, nk + 0.21)); R = 0.068
        P = [Vector((x, y, hip)), Vector((x + lean, y, nk)), hd + Vector((0, 0, -0.1))]; E = [(0, 1), (1, 2)]; Rr = [0.085, 0.08, 0.055]
        for sd in (1, -1):
            hy = y + sd * 0.075; kx = x + 0.025
            i0 = len(P); P += [Vector((x, hy, hip - 0.03)), Vector((kx, hy, 0.5)), Vector((x - 0.01, hy, 0.07)), Vector((x + 0.13, hy, 0.05))]
            E += [(0, i0), (i0, i0 + 1), (i0 + 1, i0 + 2), (i0 + 2, i0 + 3)]; Rr += [R, R, R * 0.95, R * 0.8]
            sh = Vector((x + lean + 0.02, y + sd * 0.13, nk - 0.05))
            if pose == 'blind': el = sh + Vector((0.04, sd * 0.03, -0.3)); ha = el + Vector((0.05, 0, -0.28))
            else: el = sh + Vector((0.03, sd * 0.04, -0.3)); ha = el + Vector((0.04, 0, -0.28))
            i1 = len(P); P += [sh, el, ha]; E += [(1, i1), (i1, i1 + 1), (i1 + 1, i1 + 2)]; Rr += [R, R, R * 1.15]
        skin_fig(P, E, Rr, m)
        sph(hd, 0.165, m, seg=32)
        if band: cloth_band(hd)
        return hd
    def ribbon(c, r, h, tilt=-12):
        bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=r, depth=h, location=c, end_fill_type='NOTHING', rotation=(0, math.radians(tilt), 0)); b = C.object
        b.data.materials.append(RED); sl = b.modifiers.new('s', 'SOLIDIFY'); sl.thickness = 0.014; sl.offset = 1; bpy.ops.object.shade_smooth(); return b
    def cloth_band(hd, s=1.0):
        ribbon(hd + Vector((0, 0, 0.02)), 0.168, 0.1)
        sph(hd + Vector((-0.178, 0, 0.04)), 0.038, RED, sc=(0.6, 1.3, 1.0))
        for sd in (1, -1):
            a = hd + Vector((-0.18, sd * 0.02, 0.035)); c = cyl(a, a + Vector((-0.1, sd * 0.07, -0.17)), 0.02, RED); c.scale = (1.8, 0.4, 1)
    # ---------- room ----------
    NL = 8; LZ = 1.35  # lanes along X, depth spacing (lane i at y = -i*LZ)
    MX = 0.8           # machine column x
    use_ink(True)
    box((0, 0.75, -0.45), (40, 0.12, 0.9), DARKM)            # front face of the platform
    box((0, 0.68, 0.005), (40, 0.18, 0.01), PIPE)           # front lip
    for i in range(-60, 61): place('grat', lambda: box((0, 0.55, 0.01), (0.012, 0.3, 0.012), DARKM), (), (i * 0.15, 0, 0), INKC)
    box((-0.3, 0.6, -0.5), (0.25, 0.2, 0.9), METAL)          # support leg
    use_ink(False)
    box((0, -NL * LZ / 2 + 0.4, -0.02), (40, NL * LZ + 1.2, 0.04), FLOOR)   # platform top
    box((0, 3, -0.92), (60, 20, 0.04), mat('ground', (0.02, 0.021, 0.026), rough=0.7, metal=0.1))
    for i in range(NL):  # conveyor rows with rollers
        y = -i * LZ - 0.55
        box((0, y, 0.03), (40, 0.5, 0.05), DARKM)
        for j in range(-25, 26): place('roll', lambda: cyl((0, 0.26, 0), (0, 0.27, 0), 0.04, METAL, v=10), (), (j * 0.8, y, 0.03), S.collection)
    D = NL * LZ + 1.5
    box((0, -D, 3.5), (60, 0.2, 9), WALL)                                     # back wall
    for j in range(0, 16):  # lit vertical panels + red dots on the right of the machine
        px = MX + 0.9 + j * 0.42
        box((px, -D + 0.12, 1.7), (0.2, 0.03, 2.6), PANEL)
    for j in range(0, 22): sph((MX + 0.8 + j * 0.32, -D + 0.12, 3.3), 0.05, REDL, seg=10)
    for side in (-1,):  # dark side wall far left with small windows
        pass
    box((0, -D / 2, 7.2), (60, D + 6, 0.2), WALL)                             # ceiling
    for i in range(-8, 9): box((i * 2.5, -D / 2, 6.9), (0.25, D + 6, 0.35), DARKM)  # ceiling trusses
    for k in range(0, NL + 2): box((0, -k * LZ, 6.65), (40, 0.12, 0.12), DARKM)
    # ---------- machine column (one housing per lane) ----------
    use_ink(True)
    for i in range(NL):
        y = -i * LZ
        hb = box((MX, y, 3.0), (1.0, LZ * 0.92, 1.1), METAL); bv = hb.modifiers.new('b', 'BEVEL'); bv.width = 0.04; bv.segments = 2
        tube((MX + 0.3, y + LZ * 0.47, 3.4), (MX + 0.3, y + LZ * 0.47, 2.6), 0.035, PIPE); tube((MX + 0.3, y + LZ * 0.47, 2.6), (ax0 := MX - 0.15, y + LZ * 0.3, 2.5), 0.035, PIPE)
        bpy.ops.mesh.primitive_cylinder_add(vertices=3, radius=0.62, depth=LZ * 0.92, location=(MX, y, 3.72), rotation=(math.radians(90), 0, math.radians(90)))
        C.object.scale = (1, 0.9, 1); C.object.data.materials.append(METAL)
        box((MX + 0.05, y + LZ * 0.47, 3.15), (0.42, 0.02, 0.38), DARKM)       # panel on the face
        for j, dz in enumerate((0.0, 0.0)):
            dy = (0.18, -0.25)[j]
            bpy.ops.mesh.primitive_cylinder_add(vertices=28, radius=0.15, depth=0.04, location=(MX - 0.52, y + dy, 3.05), rotation=(0, math.radians(90), 0)); C.object.data.materials.append(REDL)
            bpy.ops.mesh.primitive_cylinder_add(vertices=28, radius=0.045, depth=0.05, location=(MX - 0.53, y + dy, 3.05), rotation=(0, math.radians(90), 0)); C.object.data.materials.append(DARKM)
        # arm: rod from the housing down, elbow, U clamp at head height over x=MX-0.25
        ax = MX - 0.15
        _b4 = set(bpy.data.objects)
        tube((ax, y, 2.45), (ax, y, 2.15), 0.045, PIPE); tube((ax, y, 2.15), (ax - 0.12, y, 2.06), 0.04, PIPE)
        cx = ax - 0.12
        box((cx, y, 2.06), (0.06, 0.34, 0.05), PIPE)
        for sd in (1, -1):  # two thin fingers pinching the cloth band at the temples
            tube((cx, y + sd * 0.17, 2.06), (cx, y + sd * 0.25, 1.98), 0.018, METAL); tube((cx, y + sd * 0.25, 1.98), (cx + 0.03, y + sd * 0.235, 1.95), 0.016, METAL)
        ribbon((cx + 0.01, y, 1.9), 0.22, 0.08, tilt=-16)
        if i == 0: ARM0.extend(o for o in bpy.data.objects if o not in _b4)
        L = bpy.data.lights.new('r', 'POINT'); L.energy = 2.5; L.color = (1, 0.08, 0.08); L.shadow_soft_size = 0.2
        o = bpy.data.objects.new('r', L); o.location = (MX - 0.8, y, 3.0); C.collection.objects.link(o)
    # ---------- people ----------
    SP = 1.0
    def fig_at(x, y, m, mn, pose, band):
        if abs(y) < 0.01: return None  # lane 0 comes from the motion engine
        o = place(mn + pose + str(band), lambda: figure(0, 0, m, pose, band), (), (x, y, 0), INKC); return o
    for i in range(NL):
        y = -i * LZ; m = FRONT if i == 0 else BACK; mn = 'F' if i == 0 else 'B'
        for k in range(-14, 13):
            x = MX - 0.27 + k * SP + (random.uniform(-0.08, 0.08) if i else 0)
            if k == 0: fig_at(x, y, m, mn, 'standb', False)
            elif k > 0: fig_at(x, y, m, mn, 'blind', True)
            elif i == 0 and k == -2: fig_at(x, y, WHITE, 'W', 'stand', False)
            else: fig_at(x, y, m, mn, 'stand', False)
    use_ink(False)
    # ---------- lights + fake beams ----------
    def spot(x, y, z, e, ang=38, beam=True, bk=1.0):
        L = bpy.data.lights.new('s', 'SPOT'); L.energy = e; L.spot_size = math.radians(ang); L.spot_blend = 0.6; L.color = (0.8, 0.86, 1.0); L.shadow_soft_size = 0.1
        o = bpy.data.objects.new('s', L); o.location = (x, y, z); C.collection.objects.link(o)
        sph((x, y, z + 0.1), 0.07, LAMP)
        if beam:
            h = z - 0.0; r = h * math.tan(math.radians(ang) / 2) * 0.85
            bpy.ops.mesh.primitive_cone_add(vertices=48, radius1=r, radius2=0.08, depth=h, location=(x, y, h / 2), end_fill_type='NOTHING')
            c = C.object; c.data.materials.append(BEAM if bk == 1.0 else beam_mat(0.22 * bk)); bpy.ops.object.shade_smooth(); onlycam(c)
    for i in range(NL + 1):
        spot(MX + 0.9, -i * LZ + 0.3, 6.5, 600)                    # column over the machines
        spot(-5.0, -i * LZ - 0.6, 6.5, 350, bk=0.45) if i % 2 == 0 else None          # far-left column
    spot(-2.2 + 0.95, 0.2, 6.5, 700, ang=34, bk=0.8)
    L = bpy.data.lights.new('k', 'SPOT'); L.energy = 260; L.spot_size = math.radians(28); L.spot_blend = 0.5; L.color = (0.9, 0.93, 1.0)
    o = bpy.data.objects.new('k', L); o.location = (MX - 2.0, 2.8, 3.2); o.rotation_euler = (Vector((MX - 0.4, 0, 1.9)) - o.location).to_track_quat('-Z', 'Y').to_euler(); C.collection.objects.link(o)
    # soft fill so the room reads (walls/floor/ceiling)
    for loc, e, c in [((-3, 9, 4.5), 260, (0.55, 0.6, 0.85)), ((6, -4, 6.0), 150, (0.6, 0.65, 0.9))]:
        L = bpy.data.lights.new('a', 'AREA'); L.energy = e; L.size = 8; L.color = c; o = bpy.data.objects.new('a', L); o.location = loc
        o.rotation_euler = (Vector((0, -4, 1.0)) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); C.collection.objects.link(o)
    W = bpy.data.worlds.new('w'); W.use_nodes = True; W.node_tree.nodes['Background'].inputs[0].default_value = (0.002, 0.002, 0.003, 1); S.world = W
    new = [o for o in bpy.data.objects if o not in before]
    root = bpy.data.objects.new('hall_root', None); S.collection.objects.link(root)
    root.matrix_world = Matrix(((1, 0, 0, -(MX - 0.27)), (0, -1, 0, origin_y), (0, 0, 1, 0), (0, 0, 0, 1)))
    arm = bpy.data.objects.new('hall_arm', None); S.collection.objects.link(arm); arm.parent = root
    for o in new:
        if o.parent is None: o.parent = arm if o in ARM0 else root
    for n, o in enumerate(INKC.objects): o.pass_index = n + 1
    return root, arm
