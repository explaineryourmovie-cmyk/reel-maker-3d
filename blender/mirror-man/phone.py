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
rest=(-.034,-.030,.0165); tap=(-.017,-.0455,.0122); up=(-.018,-.044,.021)
def mixp(a,b,t): return tuple(x*(1-t)+y*t for x,y in zip(a,b))
prev={}
for f in range(1,N_+1):
    t=(f-1)/30; q=mixp(rest,up,ease(t,TAP-.42,TAP-.10)); q=mixp(q,tap,ease(t,TAP-.10,TAP)); q=mixp(q,up,ease(t,TAP+.05,TAP+.16)); q=mixp(q,rest,ease(t,TAP+.14,TAP+.55)); q=(q[0]+.0006*noise(t,3),q[1]+.0008*noise(t,4),q[2])
    for b in fr_: rig.pose.bones[b].matrix_basis=base[b]
    upd(); thumb(p(*q))
    for b in fr_:
        pb=rig.pose.bones[b]; r=pb.rotation_quaternion.copy()
        if b in prev and prev[b].dot(r)<0: r.negate(); pb.rotation_quaternion=r
        prev[b]=r; pb.keyframe_insert('rotation_quaternion',frame=f)
for o in bpy.data.objects:
    if o.type in('MESH','CURVE','CURVES'): o.hide_viewport=False
c=bpy.data.objects['cam']; c.rotation_mode='QUATERNION'
for f in range(1,N_+1):
    t=(f-1)/30; u=ease(t,-.6,N_/30+.6)
    if MODE=='zoom': d=.385-.050*u; off=(.03-.02*u,.02-.006*u)
    else: d=.345-.030*u; off=(-.015+.03*u,.012+.004*u)
    L=C+N*d+U*(off[1]+.0014*noise(t,1,.5))+X*(off[0]+.0014*noise(t,2,.45)); A=C+U*(-.016+.0009*noise(t,3,.5))+X*(.008+.0009*noise(t,4,.5))
    qq=(A-L).to_track_quat('-Z','Y'); roll=Quaternion((0,0,1),math.radians(.5*noise(t,5,.4))); c.location=L; c.rotation_quaternion=qq@roll; c.data.dof.focus_distance=d-.006
    c.keyframe_insert('location',frame=f); c.keyframe_insert('rotation_quaternion',frame=f); c.data.dof.keyframe_insert('focus_distance',frame=f)
bpy.context.scene.frame_set(1); bpy.ops.file.pack_all(); bpy.ops.wm.save_as_mainfile(filepath=OUT+'.blend',compress=True); print('SAVED')
