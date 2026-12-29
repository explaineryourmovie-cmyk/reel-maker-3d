"""close face shots. mode: plate (phone screen, 1080x2340) | nose (dolly zoom) | even (balance shot)"""
import sys,time,json; sys.path.insert(0,'/tmp/work')
from act import *
from bpy_extras.object_utils import world_to_camera_view as W2C
mode=sys.argv[1]; LOOK=mode; mode='plate' if mode=='plate2' else mode; OUT=sys.argv[2]; T0=time.time()
N_={'plate':98,'nose':139,'even':84}[mode]
start(); P=human(FACE,dict(muscle=.51,weight=.45),brow='eyebrow009'); dress(P); rig=P['rig']
m=cloth('tee',(.045,.075,.125) if LOOK in('even','plate2') else (.36,.37,.38),bump=.35); collar_mat(m); t=tee(P,mat=m,mat2=cloth('pants',(.035,.038,.045))); rework_tee(t,rig)
expr(P); from lid import lidfix; lidfix(P); quiff(P); stubble(P); follow(P); FPS=30
def head_(t):
    if mode=='nose':
        # curious lean to the lens, small pull back when the lens corrects
        a=ease(t,.1,1.5); b=ease(t,1.75,2.8); w=math.sin(math.pi*2*min(1,max(0,(t-2.25)/1.55))); return (4-6*a+2*b+15*w*(1 if t<3.03 else .8)+noise(t,1)*.8, 3*a-4*b+noise(t,2)*.6, -1.5*a+.5*b+noise(t,3)*.6)
    if mode=='even':
        y=27*ease(t,-.12,.46)-51*ease(t,.42,1.02)+24*ease(t,.98,1.44); return (y+noise(t,1)*.4,-y*.13+noise(t,2)*.3,-abs(y)*.10+noise(t,3)*.4)
    a=ease(t,.75,1.4); y=9*(1-a)-15*math.sin(math.pi*min(1,max(0,(t-1.25)/.95)))**2; return (y+noise(t,1)*.7,-4+3*a-y*.1+noise(t,2)*.5,noise(t,3)*.5)
def poser(r,t):
    y,z,p=head_(t); br=math.sin(2*math.pi*t/3.2)
    rota(r,'spine01',(1,0,0),-.5*br); rota(r,'neck01',(0,0,1),y*.35); rota(r,'head',(0,0,1),y*.65); rota(r,'head',(0,1,0),z); rota(r,'head',(1,0,0),p)
    gaze(r,max(-22,min(22,-y))+(1.2*noise(t,9,1.1)),-p*.7+(-1 if mode=='plate' else 0))
    for s in 'LR':                     # arms hang down
        sx=1 if s=='L' else -1; arm(r,s,Vector((sx*.30,-.06,.93)),(sx*.3,1,0),(sx*.05,-.12,-1),(-sx,.1,0),quiet=True)
animate(P,poser,N_)
BL={'plate':(.35,1.95),'nose':(.95,3.0),'even':(.44,)}[mode]
for f in range(1,N_+1):
    t=(f-1-OFF)/FPS; k=blink(t,BL)
    if mode=='nose': w=ease(t,.5,1.3)*(1-ease(t,1.75,2.4)); s=ease(t,2.2,3.0); face(P,f,blinkL=k,blinkR=k,inL=.85*w+.1,inR=.85*w+.1,browL=.25*w+.3*s*(1-ease(t,3.2,3.9)),browR=.1*w+.3*s*(1-ease(t,3.2,3.9)),press=.55*w,open=.10*w,smile=.12-.25*w+.80*s)
    elif mode=='even': s=ease(t,1.1,1.7); face(P,f,blinkL=k,blinkR=k,smile=.50*(1-ease(t,.1,.45))+.15+.75*s,browL=.65*ease(t,.1,.45)*(1-ease(t,.9,1.3))+.2*s,browR=.2*s,inL=.1,inR=.1)
    else: s=ease(t,1.0,1.9); face(P,f,blinkL=k,blinkR=k,smile=.1+.45*s,inL=.3*(1-s),inR=.3*(1-s),browL=.2*s,browR=.2*s)
C_=bake(P,N_); print('BAKE',time.time()-T0)
W=wall('sage',(.235,.33,.275)); wd=wood('oak',(.42,.24,.11),(.26,.13,.055)); TR=plain('trim',(.8,.79,.75),.4)
box('wb',(0,1.3,2.0),(8,.1,4.4),W,0); box('shelf',(.62,1.17,1.70),(.7,.18,.026),wd); cyl('a',(.45,1.17,1.78),.045,.13,plain('c1',(.55,.27,.13))); cyl('b2',(.60,1.17,1.80),.03,.17,plain('c2',(.8,.78,.72)))
cyl('pot',(.85,1.17,1.765),.055,.1,plain('pw',(.82,.8,.75))); leaf=plain('leaf',(.07,.17,.05),.45); rg=np.random.default_rng(2)
for i in range(18):
    a=rg.uniform(0,6.28); e=rg.uniform(.06,.17); tube('lf',[(.85,1.17,1.80),(.85+math.cos(a)*e*.4,1.17+math.sin(a)*e*.4,1.90),(.85+math.cos(a)*e,1.17+math.sin(a)*e,1.88+rg.uniform(-.05,.12))],.007,leaf)
box('art',(-.62,1.235,1.78),(.44,.03,.58),TR); box('art2',(-.62,1.215,1.78),(.36,.01,.49),plain('ar',(.62,.38,.2),.7)); cyl('sun',(-.62,1.208,1.83),.09,.006,plain('ar2',(.85,.68,.42),.7),(math.pi/2,0,0),bev=0)
world((.62,.72,.78),.45); light('win',(1.1,-1.2,2.1),(0,-.1,1.65),.7,42,(1,.89,.77)); light('fill',(-1.3,-.6,1.9),(0,0,1.6),1,9,(.8,.9,1)); light('bk',(.3,.6,2.5),(0,1.3,1.5),1,14); light('rim',(-.8,.8,2.3),(0,0,1.65),.4,12)
z=1.692; c=cam((0,-2,z),(0,0,z),100); c.data.dof.use_dof=True; sc=bpy.context.scene
if mode=='plate': sc['ry']=2340
LM={k:[] for k in('eyeL','eyeR','nose','chin','mouL','mouR','brow')}
for f in range(1,N_+1):
    t=(f-1-OFF)/FPS; ey=-.13                      # face plane that keeps its size
    if mode=='nose':
        g=ease(t,1.75,2.8); d0=.50-.325*ease(t,-.3,1.6); d=math.exp(math.log(d0)*(1-g)+math.log(2.3)*g); hgt=.43-.02*ease(t,3.0,4.2); x=.0; zz=z-.008
    elif mode=='even': d=2.2-.35*ease(t,-.8,3.2); hgt=.41*d/2.2; x=0; zz=z-.012
    else: g=ease(t,.75,1.45); d=math.exp(math.log(.24)*(1-g)+math.log(2.2)*g); hgt=(.62*(1-g)+.50*g); x=0; zz=z-.035
    L=Vector((x+.002*noise(t,5,.5),ey-d,zz+.002*noise(t,6,.5))); A=Vector((0,ey,zz)); c.location=L; c.rotation_mode='QUATERNION'; c.rotation_quaternion=(A-L).to_track_quat('-Z','Y'); c.data.lens=36*d/hgt; c.data.dof.focus_distance=max(.12,d-.01); c.data.dof.aperture_fstop=max(.6,min(11,2.2*c.data.lens/36*(1.4 if d>1 else 3)))
    for p in('location','rotation_quaternion'): c.keyframe_insert(p,frame=f)
    c.data.keyframe_insert('lens',frame=f); c.data.dof.keyframe_insert('focus_distance',frame=f); c.data.dof.keyframe_insert('aperture_fstop',frame=f)
sc.render.resolution_x=1080; sc.render.resolution_y=2340 if mode=='plate' else 1920
body=P['body']; vs={}
sc.frame_set(1)
for f in range(1,N_+1):
    sc.frame_set(f); pr=lambda v:[round(q,4) for q in W2C(sc,c,v)[:2]]
    for k,v in(('eyeL',head(rig,'eye.L')),('eyeR',head(rig,'eye.R')),('nose',tail(rig,'special03')),('chin',tail(rig,'jaw')),('mouL',tail(rig,'oris03.L')),('mouR',tail(rig,'oris03.R')),('brow',(head(rig,'eye.L')+head(rig,'eye.R'))/2+Vector((0,-.03,.03)))): LM[k].append(pr(v))
json.dump(LM,open(OUT+'.json','w')); sc['tee']=P['tee'].name; sc.frame_set(1); save(OUT,C_); print('SAVED',time.time()-T0)
