from hair import *
def upd(): bpy.context.view_layer.update()
def pbm(rig,b): return rig.matrix_world@rig.pose.bones[b].matrix
def head(rig,b): return pbm(rig,b).translation.copy()
def tail(rig,b): return rig.matrix_world@rig.pose.bones[b].tail
def rotw(rig,b,R):
    pb=rig.pose.bones[b]; M=pbm(rig,b); h=M.translation.copy()
    pb.matrix=rig.matrix_world.inverted()@(Matrix.Translation(h)@R.to_4x4()@Matrix.Translation(-h)@M); upd()
def rota(rig,b,ax,deg): rotw(rig,b,Matrix.Rotation(math.radians(deg),3,Vector(ax)))
def frame(rig,s):
    w=head(rig,'wrist.'+s); d=(head(rig,'finger3-1.'+s)-w).normalized(); a=head(rig,'finger2-1.'+s)-head(rig,'finger5-1.'+s)
    n=d.cross(a).normalized()
    if s=='R': n=-n
    return w,d,-n if FLIP else n
FLIP=False
def arm(rig,s,target,pole,hdir,palm,twist=.6,quiet=False):
    t=Vector(target); U=head(rig,'upperarm01.'+s); E=head(rig,'lowerarm01.'+s); W=head(rig,'wrist.'+s)
    a=(E-U).length; b=(W-E).length; v=t-U; c=min(v.length,(a+b)*.999); v.normalize()
    x=(a*a-b*b+c*c)/(2*c); y=math.sqrt(max(a*a-x*x,0)); p=Vector(pole); p=(p-v*p.dot(v)).normalized()
    E2=U+v*x+p*y
    rotw(rig,'upperarm01.'+s,(E-U).rotation_difference(E2-U).to_matrix())
    E=head(rig,'lowerarm01.'+s); W=head(rig,'wrist.'+s); rotw(rig,'lowerarm01.'+s,(W-E).rotation_difference(t-E).to_matrix())
    def want():
        w,d,n=frame(rig,s); d2=Vector(hdir).normalized(); n2=Vector(palm); n2=(n2-d2*n2.dot(d2)).normalized()
        F=lambda d,n: Matrix((d,n,d.cross(n))).transposed()
        n=(n-d*n.dot(d)).normalized(); return F(d2,n2)@F(d,n).inverted()
    ax=(head(rig,'wrist.'+s)-head(rig,'lowerarm01.'+s)).normalized()
    q=want().to_quaternion(); tw=2*math.atan2(Vector((q.x,q.y,q.z)).dot(ax),q.w); tw=(tw+math.pi)%(2*math.pi)-math.pi
    if not quiet: print('twist',s,round(math.degrees(tw)))
    rotw(rig,'lowerarm01.'+s,Matrix.Rotation(tw*twist*.4,3,ax)); rotw(rig,'lowerarm02.'+s,Matrix.Rotation(tw*twist*.6,3,ax)); rotw(rig,'wrist.'+s,want())
def curl(rig,s,f,angs,spread=0):
    ax0=None
    for j,a in enumerate(angs):
        b=f'finger{f}-{j+1}.{s}'; _,_,n=frame(rig,s); d=(tail(rig,b)-head(rig,b)).normalized()
        if f==1:
            w,hd,_=frame(rig,s); ax=(hd*.8+n*-.2) if 0 else None
        ax=ax0=(ax0 or d.cross(n))
        if ax.length>1e-4: rota(rig,b,ax.normalized(),a)
    if spread: _,_,n=frame(rig,s); rota(rig,f'finger{f}-1.{s}',n,spread)
def tee(P,sim=True,frames=40,poser=None,mat=None,mat2=None,grow=.03):
    """split tee / trousers, optional cloth sim while moving rest->pose; poser(rig) sets final pose"""
    o=P['cl0']; rig=P['rig']
    for m in list(o.modifiers):
        if m.type=='SUBSURF': o.modifiers.remove(m)
    bpy.ops.object.select_all(action='DESELECT'); bpy.context.view_layer.objects.active=o; o.select_set(True)
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.mesh.remove_doubles(threshold=1e-5); bpy.ops.mesh.separate(type='LOOSE'); bpy.ops.object.mode_set(mode='OBJECT')
    L=list(bpy.context.selected_objects); z=lambda q: max((q.matrix_world@v.co).z for v in q.data.vertices)
    L.sort(key=z,reverse=True); print('PARTS',[(len(q.data.vertices),round(z(q),2)) for q in L])
    T=[q for q in L if z(q)>1.2]; R=[q for q in L if z(q)<=1.2]
    P.pop('cl0'); P['tee']=T[0]; 
    for i,q in enumerate(R): P['pants%d'%i]=q; setmat(q,mat2); q.modifiers.new('s','SUBSURF').render_levels=2
    for i,q in enumerate(T[1:]): P['teex%d'%i]=q; q.hide_render=True
    t=T[0]; setmat(t,mat); return t
import bmesh
def loops(b):
    adj={}
    for e in b.edges:
        if e.is_boundary:
            a,c=e.verts; adj.setdefault(a,[]).append(c); adj.setdefault(c,[]).append(a)
    seen=set(); out=[]
    for s in adj:
        if s in seen: continue
        st=[s]; comp=[]
        while st:
            q=st.pop()
            if q in seen: continue
            seen.add(q); comp.append(q); st+=adj[q]
        out.append(comp)
    return out
def rework_tee(t,rig,sleeve=.085,hem=.075):
    b=bmesh.new(); b.from_mesh(t.data); mw=t.matrix_world; inv=mw.inverted().to_3x3()
    def ext(comp,vec,n):
        S=set(comp); ed=[e for e in b.edges if e.is_boundary and e.verts[0] in S and e.verts[1] in S]
        for i in range(n):
            r=bmesh.ops.extrude_edge_only(b,edges=ed); vs=[g for g in r['geom'] if isinstance(g,bmesh.types.BMVert)]
            ed=[g for g in r['geom'] if isinstance(g,bmesh.types.BMEdge)]; ed=[e for e in ed if e.is_boundary and all(v in vs for v in e.verts)]
            for v in vs: v.co+=inv@(vec/n)
    for c in loops(b):
        m=mw@(sum((v.co for v in c),Vector())/len(c))
        if m.z<1.1: ext(c,Vector((0,0,-hem)),2)
        elif abs(m.x)>.15:
            s='L' if m.x>0 else 'R'; d=(rig.data.bones['lowerarm01.'+s].head_local-rig.data.bones['upperarm01.'+s].head_local).normalized(); ext(c,d*sleeve,2)
    b.normal_update(); bmesh.ops.recalc_face_normals(b,faces=b.faces)
    neck=max(loops(b),key=lambda c:sum((mw@v.co).z for v in c)/len(c)); N=[mw@v.co for v in neck]
    b.verts.index_update(); d=np.array([min((mw@v.co-q).length for q in N) for v in b.verts])
    b.to_mesh(t.data); b.free()
    for f in t.data.polygons: f.use_smooth=True
    g=t.vertex_groups.new(name='pin')
    for i,x in enumerate(d): g.add([i],pinw(t.matrix_world@t.data.vertices[i].co,x),'REPLACE')
    a=t.data.attributes.new('collar','FLOAT','POINT'); a.data.foreach_set('value',d.astype(np.float32))
def pinw(c,x):
    base,sl=[float(q) for q in os.environ.get('PIN','.12,.6').split(',')]
    e=float(np.clip((abs(c.x)-.15)/.07,0,1)); return max(max(0,1-x/.05)**.7,base+(sl-base)*e)
def collar_mat(m,width=.017):
    n=m.node_tree.nodes; l=m.node_tree.links; p=n['Principled BSDF']
    at=n.new('ShaderNodeAttribute'); at.attribute_name='collar'
    c=n.new('ShaderNodeMapRange'); c.inputs[1].default_value=width; c.inputs[2].default_value=width+.0015; c.inputs[3].default_value=1; c.inputs[4].default_value=0
    l.new(at.outputs['Fac'],c.inputs[0])
    co=n.new('ShaderNodeTexCoord'); g=n.new('ShaderNodeTexGradient'); g.gradient_type='RADIAL'
    mp=n.new('ShaderNodeMapping'); l.new(co.outputs['Object'],mp.inputs[0]); mp.inputs[1].default_value=(0,.026,0); l.new(mp.outputs[0],g.inputs[0])
    mu=n.new('ShaderNodeMath'); mu.operation='MULTIPLY'; mu.inputs[1].default_value=2*math.pi*130; l.new(g.outputs[1],mu.inputs[0])
    si=n.new('ShaderNodeMath'); si.operation='SINE'; l.new(mu.outputs[0],si.inputs[0])
    ma=n.new('ShaderNodeMath'); ma.operation='MULTIPLY'; l.new(si.outputs[0],ma.inputs[0]); l.new(c.outputs[0],ma.inputs[1])
    sm=n.new('ShaderNodeMath'); sm.operation='MULTIPLY_ADD'; l.new(ma.outputs[0],sm.inputs[0]); sm.inputs[1].default_value=.35; l.new(c.outputs[0],sm.inputs[2])
    b=n.new('ShaderNodeBump'); b.inputs['Strength'].default_value=.8; b.inputs['Distance'].default_value=.002; l.new(sm.outputs[0],b.inputs['Height'])
    old=p.inputs['Normal'].links[0].from_socket; l.new(old,b.inputs['Normal']); l.new(b.outputs[0],p.inputs['Normal'])
def sim(P,poser,mv=34,end=52,q=6):
    t=P['tee']; rig=P['rig']; body=P['body']; sc=bpy.context.scene
    poser(rig); fin={b.name:b.matrix_basis.copy() for b in rig.pose.bones}
    for b in rig.pose.bones:
        b.rotation_mode='QUATERNION'; b.matrix_basis=Matrix(); 
        if fin[b.name]!=Matrix():
            for pth in('rotation_quaternion','location'): b.keyframe_insert(pth,frame=1)
            b.matrix_basis=fin[b.name]
            for pth in('rotation_quaternion','location'): b.keyframe_insert(pth,frame=mv)
    sub=[(m,m.show_viewport) for m in body.modifiers if m.type=='SUBSURF']
    for m,_ in sub: m.show_viewport=False
    c=body.modifiers.new('col','COLLISION'); body.collision.thickness_outer=.004; body.collision.cloth_friction=8
    for k_,q_ in P.items():
        if k_.startswith('pants'): q_.modifiers.new('col','COLLISION'); q_.collision.thickness_outer=.005
    s=t.modifiers.new('s1','SUBSURF'); s.levels=s.render_levels=2
    k=t.modifiers.new('cloth','CLOTH'); st=k.settings; st.quality=q; st.mass=.22; st.tension_stiffness=st.compression_stiffness=18; st.shear_stiffness=8; st.bending_stiffness=.12
    st.vertex_group_mass='pin'; st.pin_stiffness=1; st.shrink_min=-.04
    k.collision_settings.collision_quality=3; k.collision_settings.distance_min=.003; k.collision_settings.use_self_collision=False
    k.point_cache.frame_start=1; k.point_cache.frame_end=end
    for f in range(1,end+1): sc.frame_set(f)
    dg=bpy.context.evaluated_depsgraph_get(); me=bpy.data.meshes.new_from_object(t.evaluated_get(dg),preserve_all_data_layers=True,depsgraph=dg)
    mw=t.matrix_world.copy(); t.modifiers.clear(); t.data=me; t.matrix_world=mw
    for f in me.polygons: f.use_smooth=True
    so=t.modifiers.new('sol','SOLIDIFY'); so.thickness=.0022; so.offset=1
    s=t.modifiers.new('s2','SUBSURF'); s.levels=0; s.render_levels=1
    body.modifiers.remove(c)
    for m,v in sub: m.show_viewport=v
