"""re-renders only a small box around the eyes. eyefix.py blend npz face.json outdir frames(a-b or list) mode[:x,z] spp"""
import bpy,sys,os,json,numpy as np
from mathutils import Vector
b,z,j,o,fr,mode,spp=sys.argv[1:8]; bpy.ops.wm.open_mainfile(filepath=os.path.abspath(b)); sc=bpy.context.scene; Z=np.load(z); t=bpy.data.objects[sc['tee']]; J=json.load(open(j)); os.makedirs(o,exist_ok=True)
c=bpy.data.objects['S_catch']
if mode=='off': c.hide_render=True
elif mode!='same':
    x,h=map(float,mode.split(',')); c.location=(x,c.location.y,h); c.rotation_euler=(Vector((0,-.1,1.68))-c.location).to_track_quat('-Z','Y').to_euler()
F=range(int(fr.split('-')[0]),int(fr.split('-')[1])+1) if '-' in fr else map(int,fr.split(','))
r=sc.render; sc.render.engine='CYCLES'; sc.cycles.samples=int(spp); sc.cycles.use_denoising=True; r.resolution_x=1080; r.resolution_y=1920; r.resolution_percentage=100; r.use_border=r.use_crop_to_border=True; r.use_persistent_data=True
sc.view_settings.view_transform='AgX'; sc.view_settings.look='AgX - Medium High Contrast'; B={}
for f in F:
    if os.path.exists(f'{o}/f{f:05d}.png'): continue
    ex,ey=J[f-1][0]; cx,cy=round(ex*1080),round(ey*1920); W,H=112,48
    x0,x1,y0,y1=cx-W,cx+W,cy-H,cy+H; r.border_min_x,r.border_max_x,r.border_min_y,r.border_max_y=x0/1080,x1/1080,1-y1/1920,1-y0/1920
    t.data.vertices.foreach_set('co',(Z['base']+Z['d'][f-1].astype(np.float32)).ravel()); t.data.update(); sc.frame_set(f); r.filepath=os.path.abspath(f'{o}/f{f:05d}.png'); bpy.ops.render.render(write_still=True)
