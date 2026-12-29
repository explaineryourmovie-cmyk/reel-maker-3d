import os
from mats import *
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree
def nrm(a): return a/np.maximum(np.linalg.norm(a,axis=-1,keepdims=True),1e-9)
def ss(x,a,b): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
def scalp(P):
    b=P['body']; rig=P['rig']
    rp=rig.data.pose_position; rig.data.pose_position='REST'; bpy.context.view_layer.update()
    dg=bpy.context.evaluated_depsgraph_get(); e=b.evaluated_get(dg); me=e.to_mesh(); me.calc_loop_triangles()
    g=b.vertex_groups['scalp'].index
    w=np.zeros(len(me.vertices))
    for v in me.vertices:
        for x in v.groups:
            if x.group==g: w[v.index]=x.weight
    co=np.array([ (b.matrix_world@v.co)[:] for v in me.vertices]); no=np.array([v.normal[:] for v in me.vertices])
    T=np.array([t.vertices[:] for t in me.loop_triangles]); bvh=BVHTree.FromPolygons([Vector(c) for c in co],[tuple(t) for t in T])
    e.to_mesh_clear(); rig.data.pose_position=rp; bpy.context.view_layer.update()
    return co,no,T,w,bvh
def hairmat(col=(.030,.016,.009),rough=.36,name='hair'):
    m,n,l,p=nt(name); hi=n.new('ShaderNodeHairInfo'); mx=n.new('ShaderNodeMix'); mx.data_type='RGBA'; l.new(hi.outputs['Random'],mx.inputs[0])
    mx.inputs[6].default_value=(*[c*.55 for c in col],1); mx.inputs[7].default_value=(*[c*1.8 for c in col],1)
    l.new(mx.outputs[2],p.inputs['Base Color']); p.inputs['Roughness'].default_value=rough; p.inputs['Specular IOR Level'].default_value=.28
    p.inputs['Anisotropic'].default_value=.6
    return m
def hairmat_old(col=(.045,.024,.013),rough=.32,name='hair'):
    m=bpy.data.materials.new(name); m.use_nodes=True; n=m.node_tree.nodes; l=m.node_tree.links
    n.remove(n['Principled BSDF']); h=n.new('ShaderNodeBsdfHairPrincipled'); h.parametrization='COLOR'
    h.inputs['Color'].default_value=(*col,1); h.inputs['Roughness'].default_value=rough; h.inputs['Radial Roughness'].default_value=.4
    h.inputs['Random Roughness'].default_value=.2
    hi=n.new('ShaderNodeHairInfo'); mx=n.new('ShaderNodeMix'); mx.data_type='RGBA'; l.new(hi.outputs['Random'],mx.inputs[0])
    mx.inputs[6].default_value=(*[c*.65 for c in col],1); mx.inputs[7].default_value=(*[c*1.6 for c in col],1)
    l.new(mx.outputs[2],h.inputs['Color']); l.new(h.outputs[0],n['Material Output'].inputs[0]); return m
def curves(name,S,r0,r1,mat):
    N,K,_=S.shape; h=bpy.data.hair_curves.new(name); h.add_curves([K]*N)
    h.points.foreach_set('position',S.reshape(-1).astype(np.float32))
    r=np.broadcast_to(np.linspace(1,0,K)**.6*(r0-r1)+r1,(N,K)).reshape(-1).astype(np.float32); h.points.foreach_set('radius',r)
    o=bpy.data.objects.new(name,h); bpy.context.collection.objects.link(o); h.materials.append(mat); return o
def tobone(o,rig,bone='head'):
    """o is modelled in rest world space; make it follow the posed bone"""
    pb=rig.pose.bones[bone]; bpy.context.view_layer.update()
    o.matrix_world=rig.matrix_world@pb.matrix@rig.data.bones[bone].matrix_local.inverted()@rig.matrix_world.inverted()
def quiff(P,N=52000,seed=3,K=12,mat=None,Ltop=.056,side=.010):
    rg=np.random.default_rng(seed); co,no,T,w,bvh=scalp(P)
    ok=w[T].min(1)>.02; T=T[ok]; A=np.linalg.norm(np.cross(co[T[:,1]]-co[T[:,0]],co[T[:,2]]-co[T[:,0]]),axis=1)
    f=rg.choice(len(T),N,p=A/A.sum()); u=rg.random((N,2)); u=np.where(u.sum(1,keepdims=True)>1,1-u,u); W=np.stack([1-u.sum(1),u[:,0],u[:,1]],1)
    p=(co[T[f]]*W[:,:,None]).sum(1); n=nrm((no[T[f]]*W[:,:,None]).sum(1)); ww=(w[T[f]]*W).sum(1)
    top=co[w>.5][:,2].max(); front=co[w>.5][:,1].min(); back=co[w>.5][:,1].max()
    h=top-p[:,2]                         # depth under crown
    y=(p[:,1]-front)/(back-front)        # 0 front .. 1 back
    # drop strands at the ragged hairline edge
    keep=ww>.35+.3*rg.random(N)
    p,n,h,y=p[keep],n[keep],h[keep],y[keep]; N=len(p)
    topf=1-ss(h+.012*np.sin(y*9),.030,.066)       # 1 on top, 0 on sides
    L=side+(Ltop*(1.05-.45*ss(y,.15,.85))-side)*topf**1.3
    L*=1-.75*ss(h,.09,.15)*(1-topf)               # fade towards the neck/ears
    L*=rg.uniform(.78,1.08,N)
    L=np.maximum(L,.0016)
    # clumps
    C=700; ci=rg.choice(N,C,replace=False); kd=KDTree(C)
    for i,c in enumerate(ci): kd.insert(p[c],i)
    kd.balance(); own=np.array([kd.find(Vector(q))[1] for q in p])
    cj=rg.normal(0,1,(C,3)); cl=rg.uniform(.85,1.12,C); L*=1+(cl[own]-1)*topf
    ph=rg.uniform(0,6.28,(C,2))
    sidew=np.array([.0,.75,-.65]); 
    flow_side=nrm(np.stack([np.zeros(N),np.full(N,.55),np.full(N,-.85)],1)+.05*rg.normal(0,1,(N,3)))
    # top: rises, sweeps back and to his left (+x)
    flow_top=nrm(np.stack([.62+0*y,.66+.2*y,.02-.55*y],1)+.24*cj[own]+.05*rg.normal(0,1,(N,3)))
    start_top=nrm(n*.55+np.array([.30,-.12,.62])*(1-y)[:,None]+np.array([.25,.45,.05])*y[:,None]+.14*cj[own])
    start_side=nrm(n*.42+flow_side)
    tf=topf[:,None]
    d=nrm(start_top*tf+start_side*(1-tf)); fl=nrm(flow_top*tf+flow_side*(1-tf))
    S=np.zeros((N,K,3)); S[:,0]=p-n*.0008; st=(L/(K-1))[:,None]
    for k in range(1,K):
        a=(k/(K-1))
        d=nrm(d+(fl-d)*(.12+.22*a)+.05*tf*np.stack([np.sin(ph[own,0]+a*5),np.cos(ph[own,1]+a*4),0*y],1))
        S[:,k]=S[:,k-1]+d*st
    # pull to clump centre strand
    cs=S[ci][own]; off=(S[:,:1]-cs[:,:1]); 
    a=np.linspace(0,1,K)[None,:,None]**1.4; amt=(.62*topf*rg.uniform(.6,1.1,N))[:,None,None]
    S=S+(cs+off*.25-S)*a*amt
    # keep outside of head
    for i in range(N):
        for k in range(2,K):
            q=Vector(S[i,k]); hit=bvh.find_nearest(q)
            if hit[0] is not None:
                dd=(q-hit[0]).dot(hit[1]); m_=.0009+.0006*k/K
                if dd<m_: S[i,k]=(hit[0]+hit[1]*m_)[:]
    o=curves('hair',S,.00007,.00003,mat or hairmat()); P['hair']=o; tobone(o,P['rig']); return o
FACE={'chin-bones-incr':.55,'chin-prominent-incr':.3,'chin-jaw-drop-incr':.05,'chin-height-incr':.15,'l-cheek-bones-incr':.45,'r-cheek-bones-incr':.45,
 'l-cheek-volume-decr':.45,'r-cheek-volume-decr':.45,'nose-width1-decr':.3,'nose-width3-decr':.25,'nose-hump-incr':.15,
 'l-eye-scale-incr':.12,'r-eye-scale-incr':.12,'l-eye-height2-decr':.15,'r-eye-height2-decr':.15,'mouth-upperlip-volume-decr':.45,'mouth-upperlip-height-decr':.3,'mouth-scale-horiz-incr':.25,'mouth-lowerlip-volume-decr':.1,'head-rectangular':0,'head-oval':.30,'head-invertedtriangular':float(os.environ.get('JAW','.6')),'neck-scale-horiz-decr':1.0,'neck-scale-depth-decr':.5,'measure-neck-circ-decr':.8,'chin-width-decr':float(os.environ.get('CHW','.5')),
 'l-hand-fingers-diameter-decr':.85,'r-hand-fingers-diameter-decr':.85,'l-hand-fingers-length-incr':.25,'r-hand-fingers-length-incr':.25,
 'forehead-scale-vert-decr':.55,'forehead-trans-forward':.15,'eyebrows-trans-down':.1,'eyebrows-angle-down':.25,
 'caucasian/eyebrows-left-inner-up':.5,'caucasian/eyebrows-right-inner-up':.5,'caucasian/mouth-corner-puller':.25}
def fuzz(P,N,reg,L,r,mat,seed=5,down=(0,.1,-1),lift=.5,name='stubble'):
    '''short hairs where reg(p,n) in 0..1'''
    rg=np.random.default_rng(seed); co,no,T,w,bvh=scalp(P); c=co[T].mean(1); ok=c[:,2]>1.52; T=T[ok]
    q=reg(co[T].mean(1),no[T].mean(1)); T=T[q>0]; A=np.linalg.norm(np.cross(co[T[:,1]]-co[T[:,0]],co[T[:,2]]-co[T[:,0]]),axis=1)
    f=rg.choice(len(T),N,p=A/A.sum()); u=rg.random((N,2)); u=np.where(u.sum(1,keepdims=True)>1,1-u,u); W=np.stack([1-u.sum(1),u[:,0],u[:,1]],1)
    p=(co[T[f]]*W[:,:,None]).sum(1); n=nrm((no[T[f]]*W[:,:,None]).sum(1)); k=reg(p,n)>rg.random(N); p,n=p[k],n[k]
    d=nrm(n*lift+np.array(down)+.25*rg.normal(0,1,p.shape)); ll=L*rg.uniform(.6,1.2,(len(p),1))
    S=np.stack([p-n*.0002,p+d*ll*.5,p+nrm(d-n*.2)*ll],1); o=curves(name,S,r,r*.5,mat); P[name]=o; tobone(o,P['rig'],'jaw' if name=='x' else 'head'); return o
