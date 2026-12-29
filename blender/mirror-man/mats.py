from human import *
def tex(n,l,i,uv=None):
    t=n.new('ShaderNodeTexImage'); t.image=i
    return t
def skin(which='',tint=(.93,.80,.70),sat=1.05,bright=1.0):
    m,n,l,p=nt('skin')
    t=tex(n,l,img(D+f'skins/textures/young_lightskinned_male_diffuse{which}.png'))
    hs=n.new('ShaderNodeHueSaturation'); hs.inputs['Saturation'].default_value=sat; hs.inputs['Value'].default_value=bright
    l.new(t.outputs[0],hs.inputs['Color'])
    mx=n.new('ShaderNodeMix'); mx.data_type='RGBA'; mx.blend_type='MULTIPLY'; mx.inputs[0].default_value=1
    l.new(hs.outputs[0],mx.inputs[6]); mx.inputs[7].default_value=(*tint,1)
    l.new(mx.outputs[2],p.inputs['Base Color'])
    at=n.new('ShaderNodeAttribute'); at.attribute_name='scalpw'; sc=n.new('ShaderNodeMix'); sc.data_type='RGBA'
    ml=n.new('ShaderNodeMath'); ml.operation='MULTIPLY'; ml.inputs[1].default_value=.8; l.new(at.outputs['Fac'],ml.inputs[0]); l.new(ml.outputs[0],sc.inputs[0])
    l.new(mx.outputs[2],sc.inputs[6]); sc.inputs[7].default_value=(.05,.032,.022,1); l.new(sc.outputs[2],p.inputs['Base Color'])
    p.inputs['Subsurface Weight'].default_value=.22
    p.inputs['Subsurface Radius'].default_value=(1,.35,.2)
    p.inputs['Subsurface Scale'].default_value=.006
    p.inputs['Specular IOR Level'].default_value=.42
    co=n.new('ShaderNodeTexCoord')
    # pores + broad roughness variation
    vo=n.new('ShaderNodeTexVoronoi'); vo.inputs['Scale'].default_value=1100; vo.feature='F1'
    no=n.new('ShaderNodeTexNoise'); no.inputs['Scale'].default_value=420; no.inputs['Detail'].default_value=4
    l.new(co.outputs['Generated'] if 0 else co.outputs['Object'],vo.inputs[0]); l.new(co.outputs['Object'],no.inputs[0])
    ad=n.new('ShaderNodeMath'); ad.operation='ADD'; l.new(vo.outputs['Distance'],ad.inputs[0]); l.new(no.outputs[0],ad.inputs[1])
    bu=n.new('ShaderNodeBump'); bu.inputs['Strength'].default_value=.10; bu.inputs['Distance'].default_value=.0006
    l.new(ad.outputs[0],bu.inputs['Height'])
    b2=n.new('ShaderNodeBump'); b2.inputs['Strength'].default_value=.12; b2.inputs['Distance'].default_value=.0015
    l.new(t.outputs[0],b2.inputs['Height']); l.new(bu.outputs[0],b2.inputs['Normal'])
    l.new(b2.outputs[0],p.inputs['Normal'])
    n2=n.new('ShaderNodeTexNoise'); n2.inputs['Scale'].default_value=40; l.new(co.outputs['Object'],n2.inputs[0])
    mr=n.new('ShaderNodeMapRange'); mr.inputs[3].default_value=.42; mr.inputs[4].default_value=.62
    l.new(n2.outputs[0],mr.inputs[0]); l.new(mr.outputs[0],p.inputs['Roughness'])
    return m
def cutout(path,color=None,rough=.6,boost=1.0):
    m,n,l,p=nt(os.path.basename(path)); t=tex(n,l,img(path))
    if color: p.inputs['Base Color'].default_value=(*color,1)
    else: l.new(t.outputs[0],p.inputs['Base Color'])
    g=n.new('ShaderNodeMath'); g.operation='MULTIPLY'; g.use_clamp=True; g.inputs[1].default_value=boost; l.new(t.outputs[1],g.inputs[0])
    l.new(g.outputs[0],p.inputs['Alpha']); p.inputs['Roughness'].default_value=rough
    p.inputs['Specular IOR Level'].default_value=.2
    return m
def eye(c='brown'):
    m,n,l,p=nt('eye'); t=tex(n,l,img(D+f'eyes/materials/{c}_eye.png'))
    hs=n.new('ShaderNodeHueSaturation'); hs.inputs[0].default_value=.545; hs.inputs[1].default_value=.8; hs.inputs[2].default_value=1.15; l.new(t.outputs[0],hs.inputs['Color'])
    l.new(hs.outputs[0],p.inputs['Base Color']); l.new(t.outputs[1],p.inputs['Alpha'])
    p.inputs['Roughness'].default_value=.05; p.inputs['Coat Weight'].default_value=.6; p.inputs['Coat Roughness'].default_value=.02
    p.inputs['Subsurface Weight'].default_value=.05; p.inputs['Subsurface Scale'].default_value=.002
    return m
def cloth(name,col,scale=900,rough=.9,bump=.25,var=.12):
    m,n,l,p=nt(name); co=n.new('ShaderNodeTexCoord')
    w=n.new('ShaderNodeTexWave'); w.inputs['Scale'].default_value=scale/6; w.inputs['Distortion'].default_value=1.5; w.inputs['Detail Scale'].default_value=2
    w.bands_direction='X'
    w2=n.new('ShaderNodeTexWave'); w2.inputs['Scale'].default_value=scale/6; w2.bands_direction='Z'; w2.inputs['Distortion'].default_value=1.5
    no=n.new('ShaderNodeTexNoise'); no.inputs['Scale'].default_value=60; no.inputs['Detail'].default_value=6
    for x in (w,w2,no): l.new(co.outputs['Object'],x.inputs[0])
    mu=n.new('ShaderNodeMath'); mu.operation='MULTIPLY'; l.new(w.outputs[1],mu.inputs[0]); l.new(w2.outputs[1],mu.inputs[1])
    b=n.new('ShaderNodeBump'); b.inputs['Strength'].default_value=bump; b.inputs['Distance'].default_value=.0008
    l.new(mu.outputs[0],b.inputs['Height']); l.new(b.outputs[0],p.inputs['Normal'])
    mr=n.new('ShaderNodeMix'); mr.data_type='RGBA'; l.new(no.outputs[0],mr.inputs[0])
    mr.inputs[6].default_value=(*[c*(1-var) for c in col],1); mr.inputs[7].default_value=(*[min(1,c*(1+var)) for c in col],1)
    l.new(mr.outputs[2],p.inputs['Base Color'])
    p.inputs['Roughness'].default_value=rough; p.inputs['Specular IOR Level'].default_value=.15
    p.inputs['Sheen Weight'].default_value=.25; p.inputs['Sheen Roughness'].default_value=.5
    return m
def plain(name,col,rough=.5,metal=0,spec=.5):
    m,n,l,p=nt(name); p.inputs['Base Color'].default_value=(*col,1); p.inputs['Roughness'].default_value=rough
    p.inputs['Metallic'].default_value=metal; p.inputs['Specular IOR Level'].default_value=spec
    return m
def dress(P,eyec='brown',browc=(.022,.013,.008)):
    bd=P['body']; g=bd.vertex_groups['scalp'].index; a=bd.data.attributes.new('scalpw','FLOAT','POINT')
    for v in bd.data.vertices:
        for x in v.groups:
            if x.group==g and x.weight>.2: a.data[v.index].value=x.weight
    setmat(P['body'],skin()); setmat(P['eyes'],eye(eyec))
    b=P['brow'].name.split('.')[-1]
    setmat(P['brow'],cutout(D+f'eyebrows/{b}/{b}.png',browc,boost=1.25)); setmat(P['lash'],cutout(glob.glob(D+'eyelashes/eyelashes02/*.png')[0],(.02,.014,.01),boost=.75))
    for k,o in P.items():
        if k=='rig': continue
        for f in o.data.polygons: f.use_smooth=True
        s=o.modifiers.new('sub','SUBSURF'); s.levels=s.render_levels=2 if k!='lash' else 1
def light(name,loc,target,size,power,col=(1,1,1),sy=None):
    d=bpy.data.lights.new(name,'AREA'); d.energy=power; d.color=col; d.size=size
    if sy: d.shape='RECTANGLE'; d.size_y=sy
    o=bpy.data.objects.new(name,d); bpy.context.collection.objects.link(o); o.location=loc
    o.visible_camera=False; o.visible_glossy=False
    o.rotation_euler=(Vector(target)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); return o
def cam(loc,target,lens=50,dof=None,f=2.8,name='cam'):
    d=bpy.data.cameras.new(name); d.lens=lens; d.sensor_fit='VERTICAL'; d.sensor_height=36; d.clip_start=.01
    o=bpy.data.objects.new(name,d); bpy.context.collection.objects.link(o); o.location=loc
    o.rotation_euler=(Vector(target)-Vector(loc)).to_track_quat('-Z','Y').to_euler()
    if dof: d.dof.use_dof=True; d.dof.focus_distance=dof; d.dof.aperture_fstop=f
    bpy.context.scene.camera=o; return o
def render(path,w=1080,h=1920,pct=50,spp=48,view='AgX',look='AgX - Medium High Contrast',exp=0):
    s=bpy.context.scene; s.render.engine='CYCLES'; s.cycles.samples=spp; s.cycles.use_denoising=True; s.cycles.denoiser='OPENIMAGEDENOISE'
    s.cycles.use_adaptive_sampling=True; s.cycles.adaptive_threshold=.03; s.cycles.max_bounces=6; s.cycles.transparent_max_bounces=12
    s.render.resolution_x=w; s.render.resolution_y=h; s.render.resolution_percentage=pct
    s.view_settings.view_transform=view
    try: s.view_settings.look=look
    except Exception as e: print(e)
    s.view_settings.exposure=exp
    s.render.filepath=path; s.render.use_persistent_data=True; bpy.ops.render.render(write_still=True)
def world(col,st=1):
    w=bpy.data.worlds.new('w'); bpy.context.scene.world=w; w.use_nodes=True
    w.node_tree.nodes['Background'].inputs[0].default_value=(*col,1); w.node_tree.nodes['Background'].inputs[1].default_value=st
