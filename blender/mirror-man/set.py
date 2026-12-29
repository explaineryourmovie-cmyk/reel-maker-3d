"""golden-hour loft built around a finished shot. python3 set.py in(.blend no ext) out kind(mirror|face|phone)  -> swaps room + lights, keeps man, camera, mirror wall"""
import sys; sys.path.insert(0,'/tmp/work'); IN,OUT_,KIND=sys.argv[1:4]
from act import *
import re
bpy.ops.wm.open_mainfile(filepath=os.path.abspath(IN+'.blend')); sc=bpy.context.scene
KILL={'mirror':r'(wf|wb|wl|wr|fl|ce|splash|door|panel|knob|rail|towel|shelf|bot|lf|win|fill|back|rim)(\.\d+)?$','direct':r'(wf|wb|wl|wr|fl|ce|splash|door|panel|knob|rail|towel|shelf|bot|lf|win|fill|back|rim|mirror|fr|counter|basin|tap)(\.\d+)?$','face':r'(wb|shelf|a|b2|pot|lf|art|art2|sun|win|fill|bk|rim)(\.\d+)?$','phone':r'(w|fl|shelf|v1|art|art2|pot|lf|win|fill|bg|rim)(\.\d+)?$'}[KIND]
for o in list(bpy.data.objects):
    if re.match(KILL,o.name) and o.type in('MESH','CURVE','LIGHT'): bpy.data.objects.remove(o)
print('KEPT',[o.name for o in bpy.data.objects])
S=-1 if KIND=='phone' else 1; Y=lambda y:S*y
def bx(n,c,s,m,bev=.004,rot=None): return box(n,(c[0],Y(c[1]),c[2]),s,m,bev,rot and (rot[0],rot[1],S*rot[2]))
def cy_(n,c,*a,**k): return cyl(n,(c[0],Y(c[1]),c[2]),*a,**k)
def tb(n,p,r,m): return tube(n,[(q[0],Y(q[1]),q[2]) for q in p],r,m)
rg=np.random.default_rng(5)
W=wall('sage2',(.20,.30,.245)); CE=plain('ceil',(.74,.68,.58),.8); FL=wood('floor2',(.36,.19,.085),(.21,.10,.042)); WD=wood('oak2',(.40,.22,.10),(.24,.12,.05)); FRM=plain('winframe',(.70,.64,.54),.45); BR=plain('brass2',(.75,.5,.22),.25,1); DK=plain('dark',(.03,.028,.026),.5)
X0,X1,Yb=-3.1,1.9,5.0
bx('S_floor',(-.6,2.0,-.05),(6,7,.1),FL,0); bx('S_ceil',(-.6,2.0,2.78),(6,7,.1),CE,0); bx('S_right',(X0-.05,2,1.35),(.1,7,2.8),W,0)
if KIND=='mirror': bx('S_front',(-.6,-.88,1.35),(6,.1,2.8),W,0); bx('S_splash',(0,-.824,.98),(3.4,.012,.18),tiles('tile2',(.78,.74,.66)),.002)
# window side (his left): opening y -.8..1.35, z .75..2.5
bx('S_l1',(X1+.05,2,.375),(.1,7,.75),W,0); bx('S_l2',(X1+.05,2,2.63),(.1,7,.26),W,0); bx('S_l3',(X1+.05,3.45,1.62),(.1,4.2,1.76),W,0); bx('S_l4',(X1+.05,-1.15,1.62),(.1,.7,1.76),W,0)
for y in(-.8,.10,1.35): bx('S_lm',(X1+.05,y,1.62),(.05,.035,1.76),FRM,.003)
for z in(.77,1.60,2.48): bx('S_lh',(X1+.05,.27,z),(.05,2.15,.035),FRM,.003)
# back wall with a wide window x -2.15..0.42, z .55..2.45
bx('S_b1',(-.6,Yb+.05,.275),(6,.1,.55),W,0); bx('S_b2',(-.6,Yb+.05,2.6),(6,.1,.3),W,0); bx('S_b3',(-2.7,Yb+.05,1.5),(1.1,.1,1.9),W,0); bx('S_b4',(1.2,Yb+.05,1.5),(1.56,.1,1.9),W,0)
for x in(-2.15,-1.29,-.43,.42): bx('S_bm',(x,Yb+.03,1.5),(.05,.07,1.9),FRM,.004)
for z in(.56,1.86,2.44): bx('S_bh',(-.865,Yb+.03,z),(2.6,.07,.05),FRM,.004)
bx('S_sill',(-.865,Yb-.06,.55),(2.8,.24,.035),WD,.004)
# sunset outside: sky card, sun glow, hills, palms
def emi(name,build,glossy=True):
    m=bpy.data.materials.new(name); m.use_nodes=True; n=m.node_tree.nodes; l=m.node_tree.links; n.clear(); o=n.new('ShaderNodeOutputMaterial'); build(n,l,o); return m
def sky(n,l,o):
    co=n.new('ShaderNodeTexCoord'); sp=n.new('ShaderNodeSeparateXYZ'); l.new(co.outputs['Object'],sp.inputs[0]); r=n.new('ShaderNodeValToRGB'); mr=n.new('ShaderNodeMapRange'); mr.inputs[1].default_value=-3; mr.inputs[2].default_value=4; l.new(sp.outputs['Z'],mr.inputs[0]); l.new(mr.outputs[0],r.inputs[0])
    e=r.color_ramp.elements; e[0].position=.30; e[0].color=(1,.30,.03,1); e[1].position=.95; e[1].color=(.72,.62,.52,1); q=e.new(.45); q.color=(1,.47,.09,1); q=e.new(.66); q.color=(1,.66,.26,1)
    vd=n.new('ShaderNodeVectorMath'); vd.operation='DISTANCE'; vd.inputs[1].default_value=(-1.2,0,-.75); l.new(co.outputs['Object'],vd.inputs[0]); g=n.new('ShaderNodeMapRange'); g.interpolation_type='SMOOTHERSTEP'; g.inputs[1].default_value=2.6; g.inputs[2].default_value=.15; g.inputs[4].default_value=2.6; l.new(vd.outputs['Value'],g.inputs[0])
    ad=n.new('ShaderNodeMath'); ad.inputs[1].default_value=.34; l.new(g.outputs[0],ad.inputs[0]); em=n.new('ShaderNodeEmission'); l.new(r.outputs[0],em.inputs[0]); l.new(ad.outputs[0],em.inputs[1]); l.new(em.outputs[0],o.inputs[0])
SK=emi('skycard',sky); s_=bx('S_sky',(-.8,14,2),(26,.02,14),SK,0); s_.visible_shadow=False
HL=plain('hill',(.16,.075,.04),1); PM=plain('palm',(.05,.03,.018),1)
for x,w,h in((-6,7,2.1),(-1.5,6,1.5),(3.5,7,1.9)):
    o=cy_('S_hill',(x,13,-.4),w*.6,h*1.5,HL,r2=.4,bev=0)
def palm(x,y,h,s=1):
    tb('S_tr',[(x,y,-1),(x+.12*s,y,h*.5),(x+.05*s,y,h)],.055*s,PM)
    for i in range(22):
        a=2*math.pi*i/22+.2; L=s*rg.uniform(.75,1.2); K_=rg.uniform(.15,.95); J_=K_+rg.uniform(.25,.7); d=(math.cos(a),math.sin(a)); pts=[(x+.05*s+d[0]*L*u,y+d[1]*L*u,h+s*(K_*u-J_*u*u)) for u in(0,.35,.7,1)]
        me=bpy.data.meshes.new('fr'); V_=[];
        for u in np.linspace(0,1,25):
            c=np.array([x+.05*s+d[0]*L*u,Y(y+d[1]*L*u),h+s*(K_*u-J_*u*u)]); w=.062*s*math.sin(math.pi*min(1,u*.9+.1))*(1.35 if int(round(u*24))%2 else .35); p_=np.array([-d[1],d[0],0]); V_+= [c+p_*w-np.array([0,0,w*.6]),c,c-p_*w-np.array([0,0,w*.6])]
        F_=[(3*i,3*i+1,3*i+4,3*i+3) for i in range(24)]+[(3*i+1,3*i+2,3*i+5,3*i+4) for i in range(24)]; me.from_pydata([tuple(v) for v in V_],[],F_); o=bpy.data.objects.new('S_frond',me); bpy.context.collection.objects.link(o); setmat(o,PM)
for a in((-1.95,9,2.75,1.0),(-.35,9.6,2.35,.9),(.45,10.5,3.1,1.0),(-3.6,10,2.6,1),(1.8,9.5,2.6,1)): palm(*a)
# sheer curtains at the back window
CU=plain('sheer',(.86,.74,.58),.9); p=CU.node_tree.nodes['Principled BSDF']; p.inputs['Transmission Weight'].default_value=0; p.inputs['Subsurface Weight'].default_value=0
def curtain(x0,x1,y,z0,z1,folds,axis='x'):
    n=160; me=bpy.data.meshes.new('cu'); V_=[]; 
    for i in range(n+1):
        u=i/n; w=.045*math.sin(2*math.pi*folds*u+.6*math.sin(5*u)); q=x0+(x1-x0)*u
        for z in(z0,(z0+z1)/2,z1): V_.append((q,Y(y+w*(1.15-.3*(z-z0)/(z1-z0))),z) if axis=='x' else (y+w,Y(q),z))
    me.from_pydata(V_,[],[(3*i+j,3*i+j+1,3*i+j+4,3*i+j+3) for i in range(n) for j in(0,1)]); o=bpy.data.objects.new('S_curt',me); bpy.context.collection.objects.link(o)
    for f in me.polygons: f.use_smooth=True
    setmat(o,CUM); return o
def sheer(n,l,o):
    d=n.new('ShaderNodeBsdfDiffuse'); d.inputs[0].default_value=(.85,.72,.55,1); t=n.new('ShaderNodeBsdfTranslucent'); t.inputs[0].default_value=(.95,.70,.42,1); tr=n.new('ShaderNodeBsdfTransparent'); a=n.new('ShaderNodeMixShader'); a.inputs[0].default_value=.6; b=n.new('ShaderNodeMixShader'); b.inputs[0].default_value=.72; l.new(d.outputs[0],a.inputs[1]); l.new(t.outputs[0],a.inputs[2]); l.new(tr.outputs[0],b.inputs[1]); l.new(a.outputs[0],b.inputs[2]); l.new(b.outputs[0],o.inputs[0])
CUM=emi('sheerm',sheer)
curtain(-2.55,-1.85,Yb-.16,.03,2.56,7); curtain(.18,.86,Yb-.16,.03,2.56,7); tb('S_rod',[(-2.7,Yb-.16,2.6),(-.8,Yb-.16,2.6),(1.0,Yb-.16,2.6)],.012,BR); curtain(1.30,1.95,X1-.10,.03,2.62,6,'y')
# bookcase on the right, art, lamp, plants, bed, armchair
def shelf_unit(x,y,w,h,d):
    for z in np.linspace(.05,h,6): bx('S_sh',(x,y,z),(w,d,.03),WD,.003)
    for q in(-1,1): bx('S_sv',(x+q*w/2,y,h/2),(.03,d,h),WD,.003)
    cols=[(.50,.20,.10),(.14,.22,.20),(.70,.60,.44),(.10,.12,.16),(.55,.38,.16),(.62,.52,.42)]
    zs=np.linspace(.05,h,6)
    for z in zs[:-1]:
        q=x-w/2+.05
        while q<x+w/2-.08:
            if rg.random()<.14: cy_('S_vase',(q+.05,y,z+.085),.045,.14,plain('v%.3f'%q,cols[rg.integers(6)],.5),r2=.03); q+=.14; continue
            t_=rg.uniform(.02,.045); hh=rg.uniform(.17,.27); bx('S_bk',(q+t_/2,y,z+.015+hh/2),(t_*.94,.17,hh),plain('bk%d'%rg.integers(1e6),cols[rg.integers(6)],.7),.002); q+=t_
shelf_unit(-2.72,3.6,.66,2.15,.28)
AR=plain('artp',(.70,.60,.46),.7); bx('S_af',(1.25,Yb-.02,1.62),(.52,.04,.70),WD,.004); bx('S_ap',(1.25,Yb-.045,1.62),(.45,.01,.63),AR,0); cy_('S_as',(1.22,Yb-.052,1.70),.12,.006,plain('as',(.72,.26,.09),.7),(math.pi/2,0,0),bev=0)
bx('S_af',(X0+.03,1.5,1.62),(.04,.62,.82),WD,.004); bx('S_ap',(X0+.055,1.5,1.62),(.01,.54,.74),AR,0)
LEAF=plain('leaf2',(.055,.13,.035),.4); LEAF.node_tree.nodes['Principled BSDF'].inputs['Subsurface Weight'].default_value=.0
def leafm(base,d,L,w):
    me=bpy.data.meshes.new('lf'); V_=[]; d=np.array(d)/np.linalg.norm(d); si=np.cross(d,[0,0,1]); si/=max(1e-6,np.linalg.norm(si)); base=np.array(base,float)
    for u in np.linspace(0,1,8):
        c=base+d*L*u+np.array([0,0,-.35*L*u*u]); ww=w*math.sin(math.pi*(u*.92+.04))**.8; V_+=[c+si*ww+np.array([0,0,ww*.25]),c,c-si*ww+np.array([0,0,ww*.25])]
    F_=[(3*i+j,3*i+j+1,3*i+j+4,3*i+j+3) for i in range(7) for j in(0,1)]; me.from_pydata([(v[0],Y(v[1]),v[2]) for v in V_],[],F_); o=bpy.data.objects.new('S_leaf',me); bpy.context.collection.objects.link(o); setmat(o,LEAF)
    for f in me.polygons: f.use_smooth=True
def plant(x,y,h,n,L,pot=.17):
    cy_('S_pot',(x,y,.18),pot,.36,plain('potc',(.60,.42,.28),.7),r2=pot*1.12); tb('S_stem',[(x,y,.3),(x+.03,y+.02,h*.6),(x-.02,y,h)],.012,WD)
    for i in range(n):
        z=.55+(h-.5)*i/n; a=i*2.4; leafm((x,y,z),(math.cos(a),math.sin(a),rg.uniform(.35,1.0)),L*rg.uniform(.8,1.15),L*.30)
plant(.95,3.7,1.95,26,.36); plant(-1.55,4.35,1.75,22,.34)
SHD=emi('shade',lambda n,l,o:(lambda e:(e.inputs[0].default_value.__setitem__(slice(0,4),(1,.62,.30,1)),e.inputs[1].__setattr__('default_value',4.2),l.new(e.outputs[0],o.inputs[0])))(n.new('ShaderNodeEmission')))
tb('S_lampp',[(-2.15,2.7,.02),(-2.15,2.7,.8),(-2.15,2.7,1.5)],.012,BR); cy_('S_shade',(-2.15,2.7,1.62),.17,.26,SHD,r2=.12,bev=0)
LIN=cloth('linen2',(.66,.55,.42),bump=.4); bx('S_bed',(-.6,3.6,.30),(1.7,1.9,.42),LIN,.08); bx('S_head',(-.6,4.62,.62),(1.8,.08,.9),WD,.02); bx('S_pil',(-1.0,4.3,.62),(.62,.42,.18),plain('pil',(.78,.70,.58),.9),.08); bx('S_pil',(-.2,4.3,.62),(.62,.42,.18),plain('pil2',(.62,.30,.13),.9),.08)
for y in(1.2,2.6,4.0): bx('S_beam',(-.6,y,2.68),(6,.14,.12),WD,.006)
LOC=os.environ.get('LOC','loft')
for o in bpy.data.objects:      # the sun may pass here, the camera never sees it
    if re.match(r'S_(l4|front|splash)(\.\d+)?$',o.name): o.visible_shadow=False
OPEN=LOC in('terrace','beach')
if OPEN:     # sign two happens outside: open terrace, sea and string lights at sunset
    for o in list(bpy.data.objects):
        if re.match(r'S_(ceil|right|front|l1|l2|l3|l4|lm|lh|b1|b2|b3|b4|bm|bh|sill|curt|rod|sh|sv|bk|vase|af|ap|as|lampp|shade|bed|head|pil|beam)(\.\d+)?$',o.name): bpy.data.objects.remove(o)
    SEA,n,l,p=nt('sea'); p.inputs['Base Color'].default_value=(.10,.13,.15,1); p.inputs['Roughness'].default_value=.16; no=n.new('ShaderNodeTexNoise'); no.inputs['Scale'].default_value=3.2; no.inputs['Detail'].default_value=8; co=n.new('ShaderNodeTexCoord'); mp=n.new('ShaderNodeMapping'); mp.inputs[3].default_value=(.6,3,1); l.new(co.outputs['Object'],mp.inputs[0]); l.new(mp.outputs[0],no.inputs[0]); bu=n.new('ShaderNodeBump'); bu.inputs['Strength'].default_value=.8; bu.inputs['Distance'].default_value=.25; l.new(no.outputs[0],bu.inputs['Height']); l.new(bu.outputs[0],p.inputs['Normal'])
    bx('S_sea',(-.6,10.3,-.4),(30,7.4,.1),SEA,0)
    if LOC=='beach':
        for o in list(bpy.data.objects):
            if re.match(r'S_(floor|pot|stem|leaf)(\.\d+)?$',o.name): bpy.data.objects.remove(o)
        SA=wall('sand',(.62,.42,.25),.8); SA.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value=.95; bx('S_sand',(-.6,2.6,-.08),(30,11,.1),SA,0)
        WT_=plain('hut',(.62,.50,.38),.7); HR=plain('hutr',(.55,.14,.06),.6)
        hx,hy=1.75,7.2
        for dx in(-.55,.55):
            for dy in(-.4,.4): bx('S_hleg',(hx+dx,hy+dy,.6),(.07,.07,1.3),WD,.004)
        bx('S_hdeck',(hx,hy,1.25),(1.7,1.3,.07),WD,.004); bx('S_hbox',(hx,hy+.1,1.75),(1.05,.85,.95),WT_,.01); bx('S_hwin',(hx-.1,hy-.34,1.85),(.55,.03,.36),DK,.004); bx('S_hroof',(hx,hy,2.28),(1.6,1.35,.08),HR,.01,(.10,0,0)); bx('S_hramp',(hx-1.5,hy,.62),(1.9,.5,.05),WD,.004,(0,-.66,0))
        for k_ in range(9): bx('S_hrl',(hx-.85+k_*.21,hy-.62,1.45),(.03,.03,.36),WT_,.002)
        bx('S_hrt',(hx,hy-.62,1.64),(1.75,.04,.04),WT_,.002)
        palm(-1.5,5.4,2.9,1.15); palm(-2.3,6.6,3.3,1.2)
    else: LEAF=LEAF
    for x in (np.arange(-4,4,.13) if LOC=='terrace' else []): bx('S_rb',(x,4.6,.55),(.018,.018,1.0),DK,.002)
    if LOC=='terrace': bx('S_rail',(0,4.6,1.07),(8.4,.07,.045),WD,.006)
    BU=emi('bulb',lambda n,l,o:(lambda e:(e.inputs[0].default_value.__setitem__(slice(0,4),(1,.66,.30,1)),e.inputs[1].__setattr__('default_value',26.0),l.new(e.outputs[0],o.inputs[0])))(n.new('ShaderNodeEmission')))
    for y,z,ph in(((3.3,2.42,0),(4.3,2.30,.4),(2.4,2.62,.2)) if LOC=='terrace' else ()):
        pts=[]
        for i in range(23):
            x=-4+i*.36+ph; q=((x+4)/1.8)%1; zz=z-.22*4*q*(1-q); pts.append((x,y,zz)); bpy.ops.mesh.primitive_uv_sphere_add(segments=12,ring_count=8,radius=.020,location=(x,Y(y),zz-.04)); b_=bpy.context.object; b_.name='S_bulb'; setmat(b_,BU); b_.visible_shadow=False
        tb('S_wire',pts,.004,DK)
# ---- light: low sun through the side window, glowing window behind, cool shadow side
world((.36,.46,.74),float(os.environ.get('AMB','.15')))
d=bpy.data.lights.new('S_sun','SUN'); d.energy=float(os.environ.get('SUN','11')); d.angle=math.radians(3); d.color=(1,.66,.34); so=bpy.data.objects.new('S_sun',d); bpy.context.collection.objects.link(so)
sd=Vector((-1,S*(float(os.environ.get('SDY','.5')) if KIND!='phone' else -.1),-.30)); so.rotation_euler=sd.to_track_quat('-Z','Y').to_euler()
light('S_eyes',(.15,Y(-.74 if KIND=='mirror' else -1.3),1.72),(0,Y(-.1),1.66),.7,float(os.environ.get('EYES','1.0')) if KIND=='mirror' else 1.0,(1,.80,.60)); light('S_side',(X1-.05,Y(.1),1.75),(0,Y(0),1.55),1.2,float(os.environ.get('SIDE_W','4')),(1,.70,.44)); light('S_back',(-.7,Y(4.75),1.7),(0,Y(0),1.5),1.9,42,(1,.66,.32)); light('S_hair',(-1.2,Y(1.5),2.45),(0,Y(0),1.65),.5,34,(1,.66,.38)); light('S_cool',(-1.9,Y(-.3),1.9),(0,Y(0),1.5),1.2,5,(.60,.72,1)); light('S_bounce',(0,Y(-.5),.55),(0,Y(0),1.6),.9,1.6,(1,.70,.44))
# ---- haze: thin glowing veils in depth + slanted sun shafts, only seen by the camera and the mirror
def veil(st,shaft=False):
    def b(n,l,o):
        co=n.new('ShaderNodeTexCoord'); sp=n.new('ShaderNodeSeparateXYZ'); l.new(co.outputs['UV'],sp.inputs[0]); tr=n.new('ShaderNodeBsdfTransparent'); em=n.new('ShaderNodeEmission'); em.inputs[0].default_value=(1,.66,.26,1)
        def rng(s,a,b_,c=0,d_=1): m=n.new('ShaderNodeMapRange'); m.interpolation_type='SMOOTHSTEP'; m.inputs[1].default_value=a; m.inputs[2].default_value=b_; m.inputs[3].default_value=c; m.inputs[4].default_value=d_; l.new(sp.outputs[s],m.inputs[0]); return m.outputs[0]
        def mul(a,b_): m=n.new('ShaderNodeMath'); m.operation='MULTIPLY'; l.new(a,m.inputs[0]); (l.new(b_,m.inputs[1]) if not isinstance(b_,float) else m.inputs[1].__setattr__('default_value',b_)); return m.outputs[0]
        f=mul(mul(rng('Y',0,.35),rng('Y',1,.65)),mul(rng('X',1,.0),rng('X',0,.05))) if shaft else rng('X',-.1,1.0,.45,1.0)
        no=n.new('ShaderNodeTexNoise'); no.inputs['Scale'].default_value=2.2; l.new(co.outputs['UV'],no.inputs[0]); f=mul(f,no.outputs[0]); f=mul(f,float(st*2)); l.new(f,em.inputs[1]); a=n.new('ShaderNodeAddShader'); l.new(tr.outputs[0],a.inputs[0]); l.new(em.outputs[0],a.inputs[1]); l.new(a.outputs[0],o.inputs[0])
    return b
def quad(name,P4,m):
    me=bpy.data.meshes.new(name); me.from_pydata([(q[0],Y(q[1]),q[2]) for q in P4],[],[(0,1,2,3)]); u=me.uv_layers.new(); 
    for i,c in enumerate(((0,0),(1,0),(1,1),(0,1))): u.data[i].uv=c
    o=bpy.data.objects.new(name,me); bpy.context.collection.objects.link(o); setmat(o,m); o.visible_diffuse=False; o.visible_shadow=False; o.visible_transmission=False; return o
HZ=float(os.environ.get('HAZE','.011'))
for i,y in enumerate((1.0,1.9,2.9,4.1)): quad('S_veil%d'%i,((X0,y,0),(X1,y,0),(X1,y,2.75),(X0,y,2.75)),emi('veil%d'%i,veil(HZ)))
for i,(y,z,w) in enumerate(((.75,2.35,.42),(1.5,2.2,.5),(2.3,2.4,.4),(1.15,1.45,.34),(3.2,2.1,.6))):
    L=4.4; quad('S_shaft%d'%i,((X1,y,z-w),(X1-L,y+.3,z-w-L*.30),(X1-L,y+.3,z-L*.30),(X1,y,z)),emi('shaft%d'%i,veil(HZ*11,True)))
if OPEN:
    for m_ in bpy.data.materials:
        if m_.name.startswith('tee') and m_.node_tree and LOC=='terrace':
            for n_ in m_.node_tree.nodes:
                if n_.type=='MIX': n_.inputs[6].default_value=(.016,.032,.060,1); n_.inputs[7].default_value=(.024,.044,.080,1)
        if m_.name.startswith('skycard'):
            for n_ in m_.node_tree.nodes:
                if n_.type=='MATH': n_.inputs[1].default_value=1.25
                if n_.type=='VALTORGB':
                    for e_,c_ in zip(n_.color_ramp.elements,((1,.26,.08,1),(1,.34,.17,1),(.88,.34,.34,1),(.30,.24,.48,1)) if LOC=='terrace' else ((1,.40,.05,1),(1,.56,.14,1),(1,.70,.36,1),(.42,.58,.78,1))): e_.color=c_
    for o in list(bpy.data.objects):
        if o.name.startswith('S_shaft') or o.name=='S_back': bpy.data.objects.remove(o)
    light('S_skyback',(-.9,Y(4.0),2.5),(0,Y(0),1.55),2.4,120,(1,.62,.34))
if KIND=='phone' and 'S_eyes' in bpy.data.objects: bpy.data.objects.remove(bpy.data.objects['S_eyes'])
if KIND=='phone':
    for m_ in bpy.data.materials:
        if m_.name.startswith('screen'):
            for n_ in m_.node_tree.nodes:
                if n_.type=='BSDF_PRINCIPLED': n_.inputs['Emission Strength'].default_value=.92
if KIND=='phone':      # calmer skin on the hand
    for m_ in bpy.data.materials:
        if m_.name.startswith('skin'):
            for n_ in m_.node_tree.nodes:
                if n_.type=='HUE_SAT': n_.inputs['Saturation'].default_value=.78
                if n_.type=='BSDF_PRINCIPLED': n_.inputs['Subsurface Weight'].default_value=.10
    d.energy*=.55; d.color=(1,.78,.55)
if LOC=='terrace':    # just after sunset: pink and violet sky, string lights do the work
    d.energy=6; d.color=(1,.50,.34); world((.36,.32,.72),.55)
    for m_ in bpy.data.materials:
        if m_.name.startswith('veil'):
            for n_ in m_.node_tree.nodes:
                if n_.type=='EMISSION': n_.inputs[0].default_value=(.62,.34,.62,1)
        if m_.name.startswith('skycard'):
            for n_ in m_.node_tree.nodes:
                if n_.type=='VALTORGB':
                    for e_,c_ in zip(n_.color_ramp.elements,((1,.20,.07,1),(.95,.22,.20,1),(.52,.18,.42,1),(.12,.12,.40,1))): e_.color=c_
                if n_.type=='MATH': n_.inputs[1].default_value=.75
    bpy.data.objects['S_skyback'].data.color=(.95,.40,.62); bpy.data.objects['S_hair'].data.color=(.70,.50,1); bpy.data.objects['S_cool'].data.color=(.50,.52,1); bpy.data.objects['S_cool'].data.energy=26
if LOC=='beach':      # sun low behind him, big soft bounce in front
    d.energy=8; d.angle=math.radians(14); so.rotation_euler=Vector((-.80,-.52,-.26)).to_track_quat('-Z','Y').to_euler(); bpy.data.objects.remove(bpy.data.objects['S_side']); light('S_refl',(-.7,-2.0,1.5),(0,0,1.5),1.8,32,(1,.76,.52))
if KIND in('face','direct'):   # spark in the eyes, does not light the face
    CM=emi('catch',lambda n,l,o:(lambda e:(e.inputs[0].default_value.__setitem__(slice(0,4),(1,.92,.82,1)),e.inputs[1].__setattr__('default_value',float(os.environ.get('CATCH','24'))),l.new(e.outputs[0],o.inputs[0])))(n.new('ShaderNodeEmission')))
    bpy.ops.mesh.primitive_plane_add(size=.20,location=(-.24,Y(-.74 if KIND=='mirror' else -1.0),float(os.environ.get('CZ','1.90')))); q_=bpy.context.object; q_.name='S_catch'; q_.rotation_euler=(Vector((0,Y(-.1),1.68))-q_.location).to_track_quat('-Z','Y').to_euler(); setmat(q_,CM); q_.visible_camera=False; q_.visible_diffuse=False; q_.visible_transmission=False; q_.visible_shadow=False
# dust in the sun
DU=emi('dust',lambda n,l,o:(lambda e:(e.inputs[0].default_value.__setitem__(slice(0,4),(1,.72,.42,1)),e.inputs[1].__setattr__('default_value',5.0),l.new(e.outputs[0],o.inputs[0])))(n.new('ShaderNodeEmission')))
bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1,radius=.0016,location=(0,0,-9)); d0=bpy.context.object; setmat(d0,DU); d0.name='S_dust'
for i in range(70):
    o=d0.copy(); bpy.context.collection.objects.link(o); a=np.array([rg.uniform(-1.6,1.2),rg.uniform(.35,2.6),rg.uniform(1.1,2.3)]); v=np.array([rg.uniform(-.12,.02),rg.uniform(-.04,.04),rg.uniform(-.02,.07)]); o.scale=[rg.uniform(.5,1.3)]*3
    for f in(1,150): q=a+v*(f/30); o.location=(q[0],Y(q[1]),q[2]); o.keyframe_insert('location',frame=f)
    for q in(o,): q.visible_shadow=False
sc.view_settings.exposure=float(os.environ.get('EXP','.05')); bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(OUT_+'.blend'),compress=True); print('SET SAVED')
