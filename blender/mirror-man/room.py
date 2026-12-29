from pose import *
def box(name,c,s,m,bev=.004,rot=None):
    bpy.ops.mesh.primitive_cube_add(size=1,location=c); o=bpy.context.object; o.name=name; o.scale=s; bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
    if rot: o.rotation_euler=rot
    setmat(o,m)
    if bev: b=o.modifiers.new('b','BEVEL'); b.width=bev; b.segments=4; [setattr(f,'use_smooth',True) for f in o.data.polygons]; b.harden_normals=True
    return o
def cyl(name,c,r,h,m,rot=None,v=48,r2=None,bev=.003):
    bpy.ops.mesh.primitive_cone_add(vertices=v,radius1=r,radius2=r if r2 is None else r2,depth=h,location=c,rotation=rot or (0,0,0)); o=bpy.context.object; o.name=name; setmat(o,m)
    for f in o.data.polygons: f.use_smooth=len(f.vertices)<5
    if bev: b=o.modifiers.new('b','BEVEL'); b.width=bev; b.segments=3; b.limit_method='ANGLE'
    return o
def tube(name,pts,r,m):
    c=bpy.data.curves.new(name,'CURVE'); c.dimensions='3D'; c.bevel_depth=r; c.bevel_resolution=8; s=c.splines.new('BEZIER'); s.bezier_points.add(len(pts)-1)
    for p,q in zip(s.bezier_points,pts): p.co=q; p.handle_left_type=p.handle_right_type='AUTO'
    o=bpy.data.objects.new(name,c); bpy.context.collection.objects.link(o); c.materials.append(m); c.use_fill_caps=True; return o
def wall(name,col,b=.12):
    m,n,l,p=nt(name); p.inputs['Base Color'].default_value=(*col,1); p.inputs['Roughness'].default_value=.75; p.inputs['Specular IOR Level'].default_value=.25
    co=n.new('ShaderNodeTexCoord'); no=n.new('ShaderNodeTexNoise'); no.inputs['Scale'].default_value=90; no.inputs['Detail'].default_value=5; l.new(co.outputs['Object'],no.inputs[0])
    bu=n.new('ShaderNodeBump'); bu.inputs['Strength'].default_value=b; bu.inputs['Distance'].default_value=.002; l.new(no.outputs[0],bu.inputs['Height']); l.new(bu.outputs[0],p.inputs['Normal']); return m
def tiles(name,col,w=.15,h=.075):
    m,n,l,p=nt(name); co=n.new('ShaderNodeTexCoord'); mp=n.new('ShaderNodeMapping'); mp.inputs[2].default_value=(math.pi/2,0,0); l.new(co.outputs['Object'],mp.inputs[0])
    b=n.new('ShaderNodeTexBrick'); b.inputs['Scale'].default_value=1; b.inputs['Brick Width'].default_value=w; b.inputs['Row Height'].default_value=h; b.inputs['Mortar Size'].default_value=.002; b.inputs['Mortar Smooth'].default_value=.4
    b.inputs['Color1'].default_value=(*col,1); b.inputs['Color2'].default_value=(*[c*.93 for c in col],1); b.inputs['Mortar'].default_value=(.55,.55,.52,1)
    l.new(mp.outputs[0],b.inputs[0]); l.new(b.outputs[0],p.inputs['Base Color']); p.inputs['Roughness'].default_value=.12
    bu=n.new('ShaderNodeBump'); bu.invert=True; bu.inputs['Distance'].default_value=.002; bu.inputs['Strength'].default_value=.6; l.new(b.outputs['Fac'],bu.inputs['Height']); l.new(bu.outputs[0],p.inputs['Normal']); return m
def wood(name,a=(.30,.15,.065),b_=(.17,.078,.032),sc=2.2):
    m,n,l,p=nt(name); co=n.new('ShaderNodeTexCoord'); mp=n.new('ShaderNodeMapping'); mp.inputs[3].default_value=(1.2,14,14); l.new(co.outputs['Object'],mp.inputs[0])
    no=n.new('ShaderNodeTexNoise'); no.inputs['Scale'].default_value=sc; no.inputs['Detail'].default_value=9; no.inputs['Distortion'].default_value=.7; l.new(mp.outputs[0],no.inputs[0])
    r=n.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].position=.35; r.color_ramp.elements[1].position=.68; r.color_ramp.elements[0].color=(*b_,1); r.color_ramp.elements[1].color=(*a,1)
    l.new(no.outputs[0],r.inputs[0]); l.new(r.outputs[0],p.inputs['Base Color']); p.inputs['Roughness'].default_value=.42
    bu=n.new('ShaderNodeBump'); bu.inputs['Strength'].default_value=.12; bu.inputs['Distance'].default_value=.001; l.new(no.outputs[0],bu.inputs['Height']); l.new(bu.outputs[0],p.inputs['Normal']); return m
