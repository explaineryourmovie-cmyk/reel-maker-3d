import sys,time; sys.path.insert(0,'/tmp/work')
from room import *
pct=int(sys.argv[1]); spp=int(sys.argv[2]); out=sys.argv[3]
start(); P=human(FACE,dict(muscle=.56,weight=.46)); dress(P); rig=P['rig']
m=cloth('tee',(.36,.37,.38),bump=.35); t=tee(P,mat=m,mat2=m); 
C=Vector((.20,-.43,1.44)); N=Vector((.10,1,.16)).normalized(); U=(Vector((-.13,0,1))-N*Vector((-.13,0,1)).dot(N)).normalized(); X=U.cross(N).normalized()
# viewer looks along -N ; X is to the viewer's right
if X.dot(Vector((-1,0,0)))<0: X=-X
p=lambda x,u,n: C+X*x+U*u+N*n
G=eval(os.environ.get('G','{}'))
g=dict(tt=(-.031,-.016,.013),w=(-.040,-.112,-.036),h=(.66,.74,-.02),pal=(-.12,.10,1),f=[(2,(30,38,30)),(3,(34,44,32)),(4,(38,48,34)),(5,(42,52,36))],th=(-10,10,15),thx=0); g.update(G)
v=lambda a: X*a[0]+U*a[1]+N*a[2]
rota(rig,'clavicle.L',(0,0,1),-6)
arm(rig,'L',p(*g['w']),(.35,.1,-1),v(g['h']),v(g['pal']))
print('wrist err',(head(rig,'wrist.L')-p(*g['w'])).length)
rgx=np.random.default_rng(1)
def fit(f):
    bs=[f'finger{f}-{j}.L' for j in(1,2,3)]; _,_,nn=frame(rig,'L'); L_=lambda q:np.array([q.dot(a) for a in(X,U,N)])
    P0=L_(head(rig,bs[0])-C); D0=[L_(tail(rig,b)-head(rig,b)) for b in bs]; nl=L_(nn); ax=np.cross(D0[0]/np.linalg.norm(D0[0]),nl); ax/=np.linalg.norm(ax); nl/=np.linalg.norm(nl)
    def R(v,a,t): return v*math.cos(t)+np.cross(a,v)*math.sin(t)+a*np.dot(a,v)*(1-math.cos(t))
    best=(1e9,None)
    for it in range(9000):
        if it<3000: q=np.array([rgx.uniform(-5,75),rgx.uniform(5,95),rgx.uniform(5,65),rgx.uniform(-14,14)])
        else: q=np.clip(best[1]+rgx.normal(0,6*(1-it/9500),4),[-8,2,2,-15],[80,100,70,15])
        a=np.radians(q); p=P0.copy(); pts=[]; t=0; axs=R(ax,nl,a[3])
        for j in range(3):
            t+=a[j]; d=R(R(D0[j],nl,a[3]),axs,t); pts+= [p+d*k for k in(.25,.5,.75,1.)]; p=p+d
        r=.0078; pen=0
        for z in pts:
            e=np.array([.0372+r-abs(z[0]),.079+r-abs(z[1]),.0041+r-abs(z[2])]); 
            if (e>0).all(): pen+=e.min()**2
        tip=pts[-1]; tgt=np.array([.0385,tip[1],.0118])
        c=pen*60+((tip-tgt)**2).sum()+2e-9*((q[1]-1.5*q[2])**2)+1e-9*(q[3]**2*3)
        if c<best[0]: best=(c,q)
    q=best[1]; print('fit',f,np.round(q),best[0]*1e6); W_=lambda a: X*float(a[0])+U*float(a[1])+N*float(a[2]); rota(rig,bs[0],W_(nl),q[3]); wa=W_(R(ax,nl,math.radians(q[3])))
    for j in range(3): rota(rig,bs[j],wa,q[j])
if g.get('fit',1):
    for f in(2,3,4,5): fit(f)
    pass
else:
    for f,a in g['f']: curl(rig,'L',f,a)
def thumb(tgt):
    # aim thumb bones at a point on the front of the phone
    for b,k in(('finger1-1.L',.75),('finger1-2.L',.8),('finger1-3.L',.8)):
        h0=head(rig,b); d=(tail(rig,'finger1-3.L')-h0); q=d.rotation_difference(tgt-h0); rotw(rig,b,Quaternion().slerp(q,k).to_matrix())
from mathutils import Quaternion
if g.get('tt'): thumb(p(*g['tt']))
bd=P['body']; vg=bd.vertex_groups.new(name='armonly'); keep={g.index for g in bd.vertex_groups if g.name.endswith('.L') and any(k in g.name for k in('finger','wrist','metacarpal','lowerarm'))}
ids=[v.index for v in bd.data.vertices if sum(x.weight for x in v.groups if x.group in keep)>.5]; vg.add(ids,1,'REPLACE'); mk=bd.modifiers.new('mk','MASK'); mk.vertex_group='armonly'; bd.modifiers.move(len(bd.modifiers)-1,0)
for k in('eyes','brow','lash'): P[k].hide_render=True
for k in P:
    if k.startswith('pants'): P[k].hide_render=True
for f in (2,3,4,5): 
    q=tail(rig,f'finger{f}-3.L')-C; print('tip',f,[round(q.dot(a)*1000) for a in(X,U,N)])
q=tail(rig,'finger1-3.L')-C; print('tip',1,[round(q.dot(a)*1000) for a in(X,U,N)])
# phone
PW,PH,PT=.0745,.158,.0082
def rr(w,h,r,z,n=14):
    o=[]
    for cx,cy,a0 in((w/2-r,h/2-r,0),(-w/2+r,h/2-r,90),(-w/2+r,-h/2+r,180),(w/2-r,-h/2+r,270)):
        for i in range(n+1): a=math.radians(a0+90*i/n); o.append((cx+r*math.cos(a),cy+r*math.sin(a),z))
    return o
M=Matrix((X,U,X.cross(U))).transposed().to_4x4(); 
if X.cross(U).dot(N)<0: print('FLIPPED')
M.translation=C
def slab(name,w,h,r,z0,z1,mat,bev=0,uv=False):
    a=rr(w,h,r,z0); b=rr(w,h,r,z1); n=len(a); me=bpy.data.meshes.new(name)
    me.from_pydata(a+b,[],[list(range(n))[::-1],list(range(n,2*n))]+[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)]); o=bpy.data.objects.new(name,me); bpy.context.collection.objects.link(o); o.matrix_world=M; setmat(o,mat)
    if uv:
        u=me.uv_layers.new()
        for l_ in me.loops: c=me.vertices[l_.vertex_index].co; u.data[l_.index].uv=(c.x/w+.5,c.y/h+.5)
    if bev: q=o.modifiers.new('b','BEVEL'); q.width=bev; q.segments=4; q.limit_method='ANGLE'; q.angle_limit=.9
    for f in me.polygons: f.use_smooth=len(f.vertices)==4
    return o
fr=plain('frame',(.06,.062,.07),.28,.9); gl=plain('glass',(.004,.004,.005),.05,0,.5)
slab('phone',PW,PH,.0125,-PT/2,PT/2,fr,.0016); slab('glass',PW-.0022,PH-.0022,.0115,PT/2-.0002,PT/2+.0002,gl)
sm,n,l,pr=nt('screen'); 
if os.path.exists('/tmp/work/ui.png'):
    te=n.new('ShaderNodeTexImage'); te.image=img('/tmp/work/ui.png'); l.new(te.outputs[0],pr.inputs['Emission Color']); 
pr.inputs['Emission Strength'].default_value=1.55; pr.inputs['Base Color'].default_value=(.01,.01,.01,1); pr.inputs['Roughness'].default_value=.08; pr.inputs['Specular IOR Level'].default_value=.4
slab('screen',PW-.0052,PH-.0052,.0100,PT/2+.00021,PT/2+.0003,sm,uv=True)
cyl('btn',p(PW/2+.0006,.028,0),.0016,.016,fr,U.to_track_quat('Z','Y').to_euler())
# room he is standing in: seen past the phone, out of focus
W=wall('sage',(.235,.33,.275)); wd=wood('oak',(.42,.24,.11),(.26,.13,.055)); TR=plain('trim',(.8,.79,.75),.4)
box('w',(0,-2.3,1.4),(6,.1,2.8),W,0); box('fl',(0,-1,-.05),(6,4,.1),wd,0)
box('shelf',(-.28,-2.15,1.62),(.6,.2,.03),wd); cyl('v1',(-.15,-2.15,1.70),.05,.14,plain('c',(.55,.27,.13)))
box('art',(.55,-2.23,1.72),(.42,.03,.56),TR); box('art2',(.55,-2.21,1.72),(.34,.01,.47),plain('ar',(.62,.38,.2),.7))
leaf=plain('leaf',(.07,.17,.05),.45); rg=np.random.default_rng(2); cyl('pot',(-.42,-2.15,1.685),.055,.1,plain('pw',(.82,.8,.75)))
for i in range(18):
    a=rg.uniform(0,6.28); e=rg.uniform(.08,.2); tube('lf',[(-.42,-2.15,1.72),(-.42+math.cos(a)*e*.4,-2.15+math.sin(a)*e*.4,1.84),(-.42+math.cos(a)*e,-2.15+math.sin(a)*e,1.82+rg.uniform(-.05,.12))],.008,leaf)
world((.62,.72,.78),.4); light('win',(1.2,-.3,2.2),C,.7,26,(1,.88,.76)); light('fill',(-1,.1,1.9),C,1,6,(.8,.9,1)); light('bg',(.6,-1.3,2.4),(0,-2.3,1.5),1,34,(1,.93,.84)); light('rim',(-.6,-1.5,2.2),C,.4,9)
P['tee'].hide_render=True
E_=C+N*.40+U*.012+X*.02; cam(E_,C+U*-.020+X*.010,60,.39,2.8); bpy.data.objects['cam'].data.dof.aperture_fstop=5.6
if os.environ.get('SIDE'): cam(C+X*.33+N*.12+U*-.05,C+U*-.04,45); 
render(out,pct=pct,spp=spp)
