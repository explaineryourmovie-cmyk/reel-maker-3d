"""python3 rend.py shot(.blend/.npz without ext) outdir pct spp frames(e.g. 1-78 or 1,20,40)"""
import bpy,sys,os,numpy as np
S,O,pct,spp,fr=sys.argv[1:6]; os.makedirs(O,exist_ok=True); bpy.ops.wm.open_mainfile(filepath=os.path.abspath(S+'.blend'))
z=np.load(S+'.npz') if os.path.exists(S+'.npz') else None; sc=bpy.context.scene; t=bpy.data.objects.get(sc.get('tee','')) if z is not None else None
F=list(range(int(fr.split('-')[0]),int(fr.split('-')[1])+1)) if '-' in fr else [int(x) for x in fr.split(',')]
sc.render.engine='CYCLES'; c=sc.cycles; c.device='CPU'; c.samples=int(spp); c.use_denoising=True; c.denoiser='OPENIMAGEDENOISE'; c.denoising_input_passes='RGB_ALBEDO_NORMAL'; c.denoising_prefilter='ACCURATE'
c.use_adaptive_sampling=True; c.adaptive_threshold=.02; c.max_bounces=6; c.transparent_max_bounces=12; c.use_animated_seed=False
sc.render.resolution_x=1080; sc.render.resolution_y=sc.get('ry',1920); sc.render.resolution_percentage=int(pct); sc.render.use_persistent_data=False
sc.view_settings.view_transform='AgX'; sc.view_settings.look='AgX - Medium High Contrast'; sc.render.image_settings.file_format='PNG'
B,D=(z['base'],z['d']) if z is not None else (0,0)
for f in F:
    p=f'{O}/f{f:05d}.png'
    if os.path.exists(p): continue
    if t is not None: t.data.vertices.foreach_set('co',(B+D[min(f-1,len(D)-1)].astype(np.float32)).ravel()); t.data.update()
    j=os.path.join(os.path.dirname(os.path.abspath(S)),'..','screens',os.path.basename(S),f'f{f:05d}.jpg')
    if os.path.exists(j) and 'SCREEN' in bpy.data.images:
        im=bpy.data.images['SCREEN']
        if im.packed_file: im.unpack(method='REMOVE')
        im.filepath=os.path.abspath(j); im.reload()
    sc.frame_set(f); sc.render.filepath=p; bpy.ops.render.render(write_still=True)
