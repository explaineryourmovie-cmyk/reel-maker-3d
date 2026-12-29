"""animated man: expressions that move lashes/brows too, per-frame posing, cloth baked per frame"""
from room import *; from beard import *
EX={'blinkL':'caucasian/eye-left-closure','blinkR':'caucasian/eye-right-closure','smile':'caucasian/mouth-corner-puller','browL':'caucasian/eyebrows-left-up','browR':'caucasian/eyebrows-right-up',
 'inL':'caucasian/eyebrows-left-inner-up','inR':'caucasian/eyebrows-right-inner-up','open':'caucasian/mouth-open','press':'caucasian/mouth-compression','slitL':'caucasian/eye-left-slit','slitR':'caucasian/eye-right-slit'}
def expr(P,names=EX):
    """call BEFORE rig animation; adds key blocks to body and matching ones to eyelashes, brows"""
    from bl_ext.user_default.mpfb.services.clothesservice import ClothesService as CS
    from bl_ext.user_default.mpfb.entities.clothes.mhclo import Mhclo
    _,T=svc(); b=P['body']; parts=[P['lash'],P['brow']]; bw=P['brow'].name.split('.')[-1]; MH=[]
    for o,q in zip(parts,('eyelashes/eyelashes02/eyelashes02',f'eyebrows/{bw}/{bw}')): m=Mhclo(); m.load(D+q+'.mhclo'); m.clothes=o; MH.append(m)
    def co(o): a=np.zeros(len(o.data.vertices)*3); o.data.vertices.foreach_get('co',a); return a
    base=[co(o) for o in parts]; D_={}
    for k,p in names.items():
        g=glob.glob(TD+'**/'+p+'.target.gz',recursive=True); T.load_target(b,g[0],weight=1.0,name='x_'+k)
        kb=b.data.shape_keys.key_blocks['x_'+k]; kb.slider_max=1.5; kb.slider_min=-1
        out=[]
        for o,m in zip(parts,MH): CS.fit_clothes_to_human(o,b,m); out.append(co(o))
        D_[k]=out; kb.value=0
    for i,o in enumerate(parts):
        o.data.vertices.foreach_set('co',base[i]); o.data.update(); o.shape_key_add(name='Basis')
        for k in names:
            s=o.shape_key_add(name='x_'+k); s.slider_max=1.5; s.slider_min=-1; s.data.foreach_set('co',D_[k][i])
def face(P,f,**v):
    for o in(P['body'],P['lash'],P['brow']):
        kb=o.data.shape_keys.key_blocks
        for k,x in v.items(): kb['x_'+k].value=x; kb['x_'+k].keyframe_insert('value',frame=f)
def ease(t,a,b): t=min(1,max(0,(t-a)/(b-a))); return t*t*t*(t*(6*t-15)+10)
def blink(t,times,d=.20):
    v=0
    for a in times:
        x=(t-a)/d
        if 0<x<1: v=max(v,1-abs(x-.38)/.38 if x<.38 else 1-ease(x,.42,1))
    return v
def noise(t,s=0,f=.6): return .5*math.sin(2*math.pi*f*t+s*1.7)+.32*math.sin(2*math.pi*f*1.83*t+s*2.9)+.18*math.sin(2*math.pi*f*3.1*t+s*.7)
def gaze(rig,yaw,pitch):
    for s in 'LR': rota(rig,'eye.'+s,(0,0,1),yaw); rota(rig,'eye.'+s,(1,0,0),pitch)
def animate(P,poser,n,fps=30,pre=28):
    """poser(rig,t) poses from rest; frames 1..n ; frames 1-pre..0 blend rest->first pose for the cloth"""
    rig=P['rig']; hide=[o for o in bpy.data.objects if o.type in('MESH','CURVES')]; st=[o.hide_viewport for o in hide]
    for o in hide: o.hide_viewport=True
    for b in rig.pose.bones: b.rotation_mode='QUATERNION'
    used=set(); prev={}
    for f in range(1,n+1):
        for b in rig.pose.bones: b.matrix_basis=Matrix()
        upd(); poser(rig,(f-1)/fps)
        for b in rig.pose.bones:
            if f==1 and b.matrix_basis!=Matrix(): used.add(b.name)
            if b.name in used:
                q=b.rotation_quaternion.copy()
                if b.name in prev and prev[b.name].dot(q)<0: q.negate(); b.rotation_quaternion=q
                prev[b.name]=q; b.keyframe_insert('rotation_quaternion',frame=f); b.keyframe_insert('location',frame=f)
    for b in rig.pose.bones:
        if b.name in used:
            b.matrix_basis=Matrix(); b.keyframe_insert('rotation_quaternion',frame=1-pre-0); b.keyframe_insert('location',frame=1-pre)
    for o,s in zip(hide,st): o.hide_viewport=s
def bake(P,n,pre=28,q=6,settle=14):
    """cloth over the whole move -> float array [n,verts,3] in object space + static mesh"""
    t=P['tee']; body=P['body']; sc=bpy.context.scene
    subs=[(m,m.show_viewport) for o in P.values() if o.type=='MESH' for m in o.modifiers if m.type=='SUBSURF']
    for m,_ in subs: m.show_viewport=False
    # hold the first pose for `settle` frames: shift the pre-roll earlier
    a=P['rig'].animation_data.action
    from bpy_extras import anim_utils
    fc=anim_utils.action_get_channelbag_for_slot(a,P['rig'].animation_data.action_slot).fcurves
    for c in fc:
        k=[x for x in c.keyframe_points if x.co.x<1]
        for x in k: x.co.x=1-pre-settle
        v=c.evaluate(1); c.keyframe_points.insert(1-settle,v); c.update()
    st0=1-pre-settle
    c=body.modifiers.new('col','COLLISION'); body.collision.thickness_outer=.004; body.collision.cloth_friction=8
    for k_,q_ in P.items():
        if k_.startswith('pants'): q_.modifiers.new('col','COLLISION'); q_.collision.thickness_outer=.005
    s=t.modifiers.new('s1','SUBSURF'); s.levels=s.render_levels=2
    k=t.modifiers.new('cloth','CLOTH'); st=k.settings; st.quality=q; st.mass=.22; st.tension_stiffness=st.compression_stiffness=18; st.shear_stiffness=8; st.bending_stiffness=.12; st.air_damping=2
    st.vertex_group_mass='pin'; st.pin_stiffness=1; st.shrink_min=-.04
    k.collision_settings.collision_quality=3; k.collision_settings.distance_min=.003; k.collision_settings.use_self_collision=False
    k.point_cache.frame_start=st0; k.point_cache.frame_end=n; out=[]
    for f in range(st0,n+1):
        sc.frame_set(f)
        if f>=1:
            dg=bpy.context.evaluated_depsgraph_get(); e=t.evaluated_get(dg); m=e.data; v=np.zeros(len(m.vertices)*3,np.float32); m.vertices.foreach_get('co',v); out.append(v.reshape(-1,3))
    dg=bpy.context.evaluated_depsgraph_get(); me=bpy.data.meshes.new_from_object(t.evaluated_get(dg),preserve_all_data_layers=True,depsgraph=dg)
    mw=t.matrix_world.copy(); t.modifiers.clear(); t.data=me; t.parent=None; t.matrix_world=mw
    for f in me.polygons: f.use_smooth=True
    so=t.modifiers.new('sol','SOLIDIFY'); so.thickness=.0022; so.offset=1
    s=t.modifiers.new('s2','SUBSURF'); s.levels=0; s.render_levels=1
    for o in P.values():
        if o.type=='MESH':
            for m in list(o.modifiers):
                if m.type=='COLLISION': o.modifiers.remove(m)
    for m,v in subs:
        try: m.show_viewport=v
        except ReferenceError: pass
    A=np.stack(out)
    # light smoothing in time takes out cloth jitter
    K=np.array([1,2,3,2,1])/9; pad=np.concatenate([A[:1],A[:1],A,A[-1:],A[-1:]]); return sum(K[i]*pad[i:i+len(A)] for i in range(5)).astype(np.float32)
def follow(P,names=('hair','stubble')):
    """hair rides on the head bone. make hair while the rig is in rest pose"""
    rig=P['rig']
    for k in names:
        if k in P: 
            o=P[k]; mw=o.matrix_world.copy(); o.parent=rig; o.parent_type='BONE'; o.parent_bone='head'; upd(); o.matrix_world=mw
def save(path,cloth):
    np.savez_compressed(path+'.npz',base=cloth[0],d=(cloth-cloth[0]).astype(np.float16)); bpy.ops.file.pack_all(); bpy.ops.wm.save_as_mainfile(filepath=path+'.blend',compress=True)
