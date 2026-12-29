import bpy,sys,math,glob,os
import numpy as np
from mathutils import Vector,Matrix,Euler
D='/tmp/mhd/d/usr/share/makehuman/data/'
def start():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.preferences.addon_enable(module='bl_ext.user_default.mpfb')
def svc():
    from bl_ext.user_default.mpfb.services.humanservice import HumanService as H
    from bl_ext.user_default.mpfb.services.targetservice import TargetService as T
    return H,T
TD='/tmp/mpfb/x/data/targets/'
def human(targets={}, macro={}, clothes=('clothes/male_casualsuit04/male_casualsuit04',), rig=True, brow='eyebrow008'):
    H,T=svc()
    m=T.get_default_macro_info_dict()
    m.update(dict(gender=1.0,age=.5,muscle=.62,weight=.48,proportions=.8,height=.55))
    m['race']=dict(caucasian=.7,african=.12,asian=.18)
    m.update(macro)
    b=H.create_human(macro_detail_dict=m,scale=.1)
    for k,v in targets.items():
        g=glob.glob(TD+'**/'+k+'.target.gz',recursive=True)
        assert g,k
        T.load_target(b,g[0],weight=v,name=k.split('/')[-1])
    parts={}
    r=H.add_builtin_rig(b,'default') if rig else None
    A=[('eyes','eyes/high-poly/high-poly','Eyes'),('brow',f'eyebrows/{brow}/{brow}','Eyebrows'),('lash','eyelashes/eyelashes02/eyelashes02','Eyelashes')]
    A+=[('cl%d'%i,c,'Clothes') for i,c in enumerate(clothes)]
    for n,p,t in A:
        parts[n]=H.add_mhclo_asset(D+p+'.mhclo',b,asset_type=t,subdiv_levels=0,material_type='NONE')
    parts['body']=b; parts['rig']=r
    return parts
def nt(name):
    m=bpy.data.materials.new(name); m.use_nodes=True
    n=m.node_tree.nodes; l=m.node_tree.links
    return m,n,l,n['Principled BSDF']
def img(p,noncolor=False):
    i=bpy.data.images.load(p,check_existing=True)
    if noncolor: i.colorspace_settings.name='Non-Color'
    return i
def setmat(o,m):
    o.data.materials.clear(); o.data.materials.append(m)
