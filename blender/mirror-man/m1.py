import sys,time; sys.path.insert(0,'/tmp/work')
from act import *
import argparse
start(); T0=time.time(); P=human(FACE,dict(muscle=.56,weight=.46),brow=os.environ.get('BROW','eyebrow009')); dress(P); rig=P['rig']
m=cloth('tee',(.36,.37,.38),bump=.35); collar_mat(m); pm=cloth('pants',(.035,.038,.045))
t=tee(P,mat=m,mat2=pm); rework_tee(t,rig)
MY=-.82

N_=int(sys.argv[1]); OUT=sys.argv[2]
expr(P)
for o in P.values():
    if o.type=='MESH': pass
quiff(P); stubble(P); follow(P)
def poser(r,t):
    # looks at one side of his jaw, then turns to check the other
    a=ease(t,.55,1.45); b=ease(t,1.75,2.5)
    yaw=-15+a*21-b*7+noise(t,1)*.7; tilt=6-7*a+2*b+noise(t,2)*.5; pit=1-3.5*math.sin(math.pi*min(1,max(0,(t-.55)/.9)))+b*2+noise(t,3)*.5
    br=math.sin(2*math.pi*t/3.2)
    rota(r,'spine03',(1,0,0),-3+.5*br); rota(r,'spine02',(0,0,1),(yaw)*.10); rota(r,'spine01',(1,0,0),-.6*br)
    rota(r,'neck01',(1,0,0),-4); rota(r,'neck01',(0,0,1),yaw*.35); rota(r,'head',(0,0,1),yaw*.65); rota(r,'head',(0,1,0),tilt); rota(r,'head',(1,0,0),2+pit)
    gaze(r,-yaw*.75-2,-1-pit*.6)
    rota(r,'clavicle.L',(0,1,0),-4)
    M=pbm(r,'head').to_3x3()@r.data.bones['head'].matrix_local.to_3x3().inverted(); J=tail(r,'jaw')
    s=.010*math.sin(2*math.pi*(t-.2)/1.5)*(1-b)         # thumb and finger stroke the jaw
    arm(r,'L',J+M@Vector((.112-.012*b,-.066-.01*b,-.092+s-.03*b)),(.05,.10,-1),M@Vector((-.55,.08,.80)),M@Vector((-.50,.86,.10)),quiet=True)
    c=6*math.sin(2*math.pi*(t-.1)/1.5)*(1-b)
    for f,g in((2,(10+c,24,16)),(3,(16+c,30,20)),(4,(24+c,36,24)),(5,(30+c,40,26))): curl(r,'L',f,g)
    curl(r,'L',1,(4,12,16))
    arm(r,'R',Vector((-.31,-.30,1.03)),(-.6,.6,-.1),(.15,-.85,-.45),(.2,-.3,-1),quiet=True)
    for f in(2,3,4,5): curl(r,'R',f,(14,18,10))
animate(P,poser,N_)
for f in range(1,N_+1):
    t=(f-1)/30; k=blink(t,(.42,1.62)); w=ease(t,.6,1.3)*(1-ease(t,1.9,2.5))
    face(P,f,blinkL=k,blinkR=k,smile=.12*ease(t,1.9,2.6),inL=.35-.2*w,inR=.35-.2*w,browL=.25*w,browR=.55*w,press=.35*w,slitL=.12*w,slitR=.12*w)
print('ANIM',time.time()-T0); C_=bake(P,N_); print('BAKE',time.time()-T0,C_.shape)
bpy.context.scene.frame_set(1)
# ---- room
W=wall('sage',(.235,.33,.275)); WT=tiles('tile',(.80,.80,.76)); TR=plain('trim',(.8,.79,.75),.4); br=plain('brass',(.75,.5,.22),.22,1); ch=plain('chrome',(.85,.85,.85),.08,1); cer=plain('ceramic',(.86,.86,.84),.08); wd=wood('oak',(.42,.24,.11),(.26,.13,.055))
box('wf',(0,MY-.06,1.4),(5,.1,2.8),W,0)            # wall with the mirror
box('wb',(0,1.9,1.4),(5,.1,2.8),W,0)
box('wl',(1.75,.5,1.4),(.1,4,2.8),W,0); box('wr',(-1.75,.5,1.4),(.1,4,2.8),W,0)
box('fl',(0,.5,-.05),(5,4,.1),tiles('floor',(.55,.55,.52)),0); box('ce',(0,.5,2.65),(5,4,.1),TR,0)
box('splash',(0,MY-.004,.98),(3.4,.012,.18),WT,.002)
mm=plain('mirror',(.93,.95,.94),0.0,1); box('mirror',(.29,MY+.004,1.525),(1.02,.008,.89),mm,0)
for c,s in(((.29,MY+.012,1.98),(1.07,.028,.022)),((.29,MY+.012,1.07),(1.066,.028,.022)),((-.231,MY+.012,1.525),(.022,.0285,.932)),((.811,MY+.012,1.525),(.022,.0285,.932))): box('fr',c,s,br,.004)
box('counter',(0,MY+.24,.86),(2.4,.5,.05),wd,.006); cyl('basin',(0,MY+.25,.93),.2,.1,cer,r2=.23)
tube('tap',[(0,MY+.05,.9),(0,MY+.05,1.02),(0,MY+.10,1.065),(0,MY+.17,1.03)],.011,ch)
# behind him (seen in the mirror): door, shelf, towel, frame
box('door',(.62,1.84,1.05),(.86,.03,2.1),TR,.004)
for z in(.55,1.5): box('panel',(.62,1.822,z),(.6,.012,.74 if z>1 else .7),TR,.006)
cyl('knob',(.26,1.79,1.05),.022,.05,br,(math.pi/2,0,0))
tube('rail',[(-.95,1.80,1.42),(-.62,1.80,1.42),(-.30,1.80,1.42)],.008,br)
tw=box('towel',(-.62,1.79,1.17),(.42,.03,.52),cloth('tw',(.72,.66,.55),bump=.8),.012)
box('shelf',(-.62,1.76,1.80),(.62,.16,.025),wd,.003)
for x,r,h,c in((-.42,.035,.13,(.55,.27,.13)),(-.52,.028,.17,(.8,.78,.72)),(-.80,.045,.10,(.82,.8,.75))): cyl('bot',(x,1.75,1.8125+h/2),r,h,plain('b%f'%x,c,.35))
leaf=plain('leaf',(.07,.17,.05),.45); rg=np.random.default_rng(2)
for i in range(16):
    a=rg.uniform(0,6.28); e=rg.uniform(.05,.15); tube('lf',[(-.80,1.75,1.90),(-.80+math.cos(a)*e*.4,1.75+math.sin(a)*e*.4,1.97+rg.uniform(0,.05)),(-.80+math.cos(a)*e,1.75+math.sin(a)*e,1.95+rg.uniform(-.04,.1))],.006,leaf)
# ---- light: soft window from his left, warm; cool fill
world((.62,.72,.78),.35)
light('win',(1.45,-.62,2.1),(0,-.1,1.6),.7,56,(1,.88,.74),1.0); light('fill',(-1.5,.2,2.2),(0,0,1.4),1.2,9,(.8,.9,1)); light('back',(.6,1.0,2.55),(0,1.9,1.3),1.2,26,(1,.95,.88)); light('rim',(-.9,1.2,2.4),(0,0,1.6),.5,16,(1,.95,.9))

H=Vector((0,-.0632,1.7036)); V=Vector((H.x,2*MY-H.y,H.z))
cam((.35,.62,1.67),V+Vector((-.155,0,-.10)),60,(V-Vector((.35,.62,1.67))).length,4); c=bpy.data.objects['cam']
for f in range(1,N_+1):
    t=(f-1)/30; u=ease(t,-.6,N_/30+.6); L=Vector((.36-.03*u,.66-.16*u,1.67+.004*noise(t,4,.4))); A=V+Vector((-.165+.03*u+.003*noise(t,5,.35),0,-.115+.03*u+.003*noise(t,6,.4)))
    c.location=L; c.rotation_mode='QUATERNION'; c.rotation_quaternion=(A-L).to_track_quat('-Z','Y'); c.data.lens=60; c.data.dof.focus_distance=(V-L).length
    for p in('location','rotation_quaternion'): c.keyframe_insert(p,frame=f)
    c.data.dof.keyframe_insert('focus_distance',frame=f)
bpy.context.scene['tee']=P['tee'].name; save(OUT,C_); print('SAVED',time.time()-T0)
