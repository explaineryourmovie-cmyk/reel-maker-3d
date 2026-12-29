"""phone.py out mode(zoom|flip) frames tap_time"""
import sys; sys.path.insert(0,'/tmp/work'); OUT,MODE,N_,TAP=sys.argv[1],sys.argv[2],int(sys.argv[3]),float(sys.argv[4])
src=open('/tmp/work/s2.py').read(); i=src.index("start();"); j=src.index("if os.environ.get('SIDE')")
from act import *
src=src[i:j].replace("if os.path.exists('/tmp/work/ui.png'):\n    te","if 1:\n    te").replace("img('/tmp/work/ui.png')","img('/tmp/work/ui.png'); te.image.name='SCREEN'")
exec(src)
fr_=[b for b in('finger1-1.L','finger1-2.L','finger1-3.L')]
used=[b for b in rig.pose.bones if b.matrix_basis!=Matrix()]
for b in rig.pose.bones: b.rotation_mode='QUATERNION'
# thumb: rest beside the screen -> tap the pill -> back
g2=dict(g); base={}
for b in fr_: base[b]=None
# undo thumb: rebuild from the relaxed pose
for b in fr_: rig.pose.bones[b].matrix_basis=Matrix()
upd(); base={b:rig.pose.bones[b].matrix_basis.copy() for b in fr_}
for o in bpy.data.objects:
    if o.type in('MESH','CURVE','CURVES'): o.hide_viewport=True

# --- thumb solver: base joint swings freely, the two outer joints only bend like real ones, pad faces the glass
L_=lambda q:np.array([q.dot(a) for a in(X,U,N)]); W_=lambda a: X*float(a[0])+U*float(a[1])+N*float(a[2])
J=[L_(head(rig,b)-C) for b in fr_]+[L_(tail(rig,fr_[2])-C)]; Dv=[J[i+1]-J[i] for i in range(3)]; un=lambda v:v/np.linalg.norm(v)
hx=un(np.cross(Dv[1],Dv[2])); ax1=un(Dv[0])
def Rm(v):
    a=np.linalg.norm(v)
    if a<1e-9: return np.eye(3)
    k=v/a; K=np.array([[0,-k[2],k[1]],[k[2],0,-k[0]],[-k[1],k[0],0]]); return np.eye(3)+math.sin(a)*K+(1-math.cos(a))*K@K
def chain(q):
    R1=Rm(q[:3]); R2=R1@Rm(hx*q[3]); R3=R2@Rm(hx*q[4]); a=J[0]+R1@Dv[0]; b=a+R2@Dv[1]; c=b+R3@Dv[2]; return R1,R2,R3,a,b,c
def solve(T,q0,pad,seed):
    rg=np.random.default_rng(seed); T=np.array(T)
    def cost(q):
        R1,R2,R3,a,b,c=chain(q); pd=un(np.cross(R3@hx,R3@Dv[2])); pen=0
        for A,B,r in((a,b,.0095),(b,c,.0085)):
            for k in(0,.2,.4,.6,.8,1):
                z=A+(B-A)*k; e=np.array([.0372+r-abs(z[0]),.079+r-abs(z[1]),.0041+r-abs(z[2])]); e[2]=.0041+r-z[2] if z[2]>-.004 else e[2]
                if (e>0).all() and not(k==1 and B is c): pen+=e.min()**2
        tw=float(np.dot(q[:3],ax1)); sw=np.linalg.norm(q[:3]-tw*ax1); lim=lambda v,lo,hi: max(0,lo-v,v-hi)**2
        return ((c-T)**2).sum()*4e5+pen*3e5+lim(q[3],-.05,.75)*60+lim(q[4],-.12,.55)*60+.35*q[3]**2+.5*q[4]**2+.9*sw**2+.5*tw**2+pad*(1-np.dot(pd,[0,0,-1]))+.0
    best=(cost(q0),np.array(q0,float))
    for it in range(14000):
        s_=.5*(1-it/14000)**2+.004; q=best[1]+rg.normal(0,s_,5)*(rg.random(5)<.6); c_=cost(q)
        if c_<best[0]: best=(c_,q)
    q=best[1]; R1,R2,R3,a,b,c=chain(q); print('THUMB',T*1000,'tip err mm',round(np.linalg.norm(c-T)*1000,2),'bend',np.round(np.degrees(q[3:])),'swing',np.round(np.degrees(q[:3])),'cost',round(best[0],2)); return q
K_=dict(rest=(-.031,-.004,.0145),up=(.0,-.034,.0215),tap=(.001,-.040,.0125))
Qr=solve(K_['rest'],[0]*5,.3,1); Qu=solve(K_['up'],Qr,.6,2); Qt=solve(K_['tap'],Qu,.6,3)
prev={}; Mw=Matrix((X,U,N)).transposed()
def app(q):
    R1,R2,R3,*_=chain(q)
    for b in fr_: rig.pose.bones[b].matrix_basis=base[b]
    upd(); m=lambda R:Mw@Matrix(R.tolist())@Mw.inverted(); done=Matrix.Identity(3)
    for b,R in zip(fr_,(R1,R2,R3)): r=m(R); rotw(rig,b,r@done.inverted()); done=r
for f in range(1,N_+1):
    t=(f-1-OFF)/30; mx=lambda a,b,e:a*(1-e)+b*e
    q=mx(Qr,Qu,ease(t,TAP-.42,TAP-.10)); q=mx(q,Qt,ease(t,TAP-.10,TAP)); q=mx(q,Qu,ease(t,TAP+.05,TAP+.16)); q=mx(q,Qr,ease(t,TAP+.12,TAP+.55)); q=q+np.array([.010*noise(t,3),.010*noise(t,4),0,.012*noise(t,6),0])
    app(q)
    for b in fr_:
        pb=rig.pose.bones[b]; r=pb.rotation_quaternion.copy()
        if b in prev and prev[b].dot(r)<0: r.negate(); pb.rotation_quaternion=r
        prev[b]=r; pb.keyframe_insert('rotation_quaternion',frame=f)
for o in bpy.data.objects:
    if o.type in('MESH','CURVE','CURVES'): o.hide_viewport=False
c=bpy.data.objects['cam']; c.rotation_mode='QUATERNION'
for f in range(1,N_+1):
    t=(f-1-OFF)/30; u=ease(t,-.6,(N_-2*OFF)/30+.6)
    if MODE=='zoom': d=.385-.050*u; off=(.03-.02*u,.02-.006*u)
    else: d=.345-.030*u; off=(-.015+.03*u,.012+.004*u)
    L=C+N*d+U*(off[1]+.0014*noise(t,1,.5))+X*(off[0]+.0014*noise(t,2,.45)); A=C+U*(-.016+.0009*noise(t,3,.5))+X*(.008+.0009*noise(t,4,.5))
    qq=(A-L).to_track_quat('-Z','Y'); roll=Quaternion((0,0,1),math.radians(.5*noise(t,5,.4))); c.location=L; c.rotation_quaternion=qq@roll; c.data.dof.focus_distance=d-.006
    c.keyframe_insert('location',frame=f); c.keyframe_insert('rotation_quaternion',frame=f); c.data.dof.keyframe_insert('focus_distance',frame=f)
import json; from bpy_extras.object_utils import world_to_camera_view as W2C
sc=bpy.context.scene; sc.render.resolution_x=1080; sc.render.resolution_y=1920; o=[q for q in bpy.data.objects if q.type=='MESH' and any(m and m.name=='screen' for m in q.data.materials)][0]; uv=o.data.uv_layers[0].data; K=[]
z_=max(v.co.z for v in o.data.vertices); pts={}
for l_ in o.data.loops:
    v=o.data.vertices[l_.vertex_index].co
    if abs(v.z-z_)<1e-5: pts[l_.vertex_index]=(tuple(uv[l_.index].uv),v.copy())
A_=np.array([[a[0],a[1],1] for a,_ in pts.values()]); V_=np.array([v[:] for _,v in pts.values()]); S_=np.linalg.lstsq(A_,V_,rcond=None)[0]
for f in range(1,N_+1):
    sc.frame_set(f); r=[]
    for a,b in((0,0),(1,0),(1,1),(0,1)): w=W2C(sc,c,o.matrix_world@Vector(np.array([a,b,1.])@S_)); r.append([w.x,1-w.y])
    K.append(r)
json.dump(K,open(OUT+'.quad.json','w')); print('QUAD',K[0])
bpy.context.scene.frame_set(1); bpy.ops.file.pack_all(); bpy.ops.wm.save_as_mainfile(filepath=OUT+'.blend',compress=True); print('SAVED')
