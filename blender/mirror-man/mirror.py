import sys,time; sys.path.insert(0,'/tmp/work')
from act import *
import argparse
start(); T0=time.time(); P=human(FACE,dict(muscle=.51,weight=.45),brow=os.environ.get('BROW','eyebrow009')); dress(P); rig=P['rig']
m=cloth('tee',(.36,.37,.38) if (sys.argv[3] if len(sys.argv)>3 else 'open') in('open','hero') else (.66,.62,.54),bump=.35); collar_mat(m); pm=cloth('pants',(.035,.038,.045))
t=tee(P,mat=m,mat2=pm); rework_tee(t,rig)
MY=-.82

MODE=sys.argv[3] if len(sys.argv)>3 else 'open'; N_=int(sys.argv[1]); OUT=sys.argv[2]
expr(P); from lid import lidfix; lidfix(P)
for o in P.values():
    if o.type=='MESH': pass
quiff(P); stubble(P); follow(P)
def poser(r,t):
    # looks at one side of his jaw, then turns to check the other
    a=ease(t,.95,1.65); b=ease(t,1.60,2.30); z_=ease(t,.28,.92); sw=math.sin(math.pi*min(1,max(0,(t-.95)/.7)))
    yaw=6-36*z_+a*60-b*22+noise(t,1)*.8; tilt=-3+10*z_-13*a+4*b+noise(t,2)*.5; pit=3-3*z_-5*sw+b*2.5+noise(t,3)*.5
    br=math.sin(2*math.pi*t/3.2)
    rota(r,'spine03',(1,0,0),-3+.5*br); rota(r,'spine02',(0,0,1),(yaw)*.16); rota(r,'spine01',(1,0,0),-.6*br)
    rota(r,'neck01',(1,0,0),-4); rota(r,'neck01',(0,0,1),yaw*.35); rota(r,'head',(0,0,1),yaw*.65); rota(r,'head',(0,1,0),tilt); rota(r,'head',(1,0,0),2+pit)
    gaze(r,max(-30,min(30,9.5-yaw*1.16)),-1-pit*.8)
    rota(r,'clavicle.L',(0,1,0),-4)
    M=pbm(r,'head').to_3x3()@r.data.bones['head'].matrix_local.to_3x3().inverted(); J=tail(r,'jaw')
    s=.010*math.sin(2*math.pi*(t-.2)/1.5)*(1-b)         # thumb and finger stroke the jaw
    h=ease(t,.42,.98); J0=J+M@Vector((.112-.012*b,-.066-.01*b,-.092+s)); TW=Vector((.195,-.30,1.50+.012*math.sin(5*t))); mx=lambda u,v:Vector(u)*(1-h)+Vector(v)*h
    w_=TW*(1-h)**2+Vector((.21,-.30,1.42))*2*h*(1-h)+J0*h*h; k_=ease(t,1.50,2.10); w_=w_*(1-k_)**2+Vector((.27,-.36,1.33))*2*k_*(1-k_)+Vector((.30,-.27,1.03))*k_*k_; dn=lambda u,v:Vector(u)*(1-k_)+Vector(v)*k_
    arm(r,'L',w_,dn(mx((.35,.3,-1),(.05,.10,-1)),(.6,.6,-.3)),dn(mx((-.10,.02,1),M@Vector((-.55,.08,.80))),(-.20,-.80,-.50)),dn(mx((-.12,-1,0),M@Vector((-.50,.86,.10))),(-.6,.25,-.9)),quiet=True)
    c=6*math.sin(2*math.pi*(t-.1)/1.5)*(1-b); hh=ease(t,.36,.80); fm=lambda u,v:[p_*(1-hh)+q_*hh for p_,q_ in zip(u,v)]
    for f,u,g in((2,(-4,4,3),(10+c,24,16)),(3,(-2,5,4),(16+c,30,20)),(4,(74,96,62),(24+c,36,24)),(5,(78,96,62),(30+c,40,26))): curl(r,'L',f,fm(u,g),spread=(-7 if f==2 else 6 if f==3 else 0)*(1-hh))
    curl(r,'L',1,(4+34*(1-hh),12+30*(1-hh),16+34*(1-hh)))
    arm(r,'R',Vector((-.31,-.30,1.03)),(-.6,.6,-.1),(.15,-.85,-.45),(.2,-.3,-1),quiet=True)
    for f in(2,3,4,5): curl(r,'R',f,(14,18,10))
camx=lambda t: math.degrees(math.atan2(( .42-.42*ease(t,-.4,3.2)),2.2))   # where the lens is, seen from him
def poser_end(r,t):
    # hand drops, chest opens, chin up, he likes what he sees
    a=ease(t,.10,1.0); b=ease(t,.75,1.45); nod=math.sin(math.pi*min(1,max(0,(t-1.55)/.5)))
    c_=ease(t,1.70,2.05)*(1-.5*ease(t,2.3,2.8)); yaw=2-20*math.sin(math.pi*min(1,max(0,(t-.18)/.85)))**2+15*math.sin(math.pi*min(1,max(0,(t-.85)/.85)))**2+3*b-7*c_+noise(t,1)*.6; tilt=5-6*a-2*b+7*c_+noise(t,2)*.5; pit=4*(1-a)-3.2*b+3.2*nod+noise(t,3)*.4; br=math.sin(2*math.pi*t/3.2)
    rota(r,'spine03',(1,0,0),-3-2.0*b+.5*br); rota(r,'spine01',(1,0,0),-1.6*b-.5*br)
    rota(r,'neck01',(1,0,0),-4+1.5*b); rota(r,'neck01',(0,0,1),yaw*.35); rota(r,'head',(0,0,1),yaw*.65); rota(r,'head',(0,1,0),tilt); rota(r,'head',(1,0,0),2+pit)
    gaze(r,max(-30,min(30,camx(t)-yaw)),-1-pit*.9)
    rota(r,'clavicle.L',(0,1,0),-4)
    M=pbm(r,'head').to_3x3()@r.data.bones['head'].matrix_local.to_3x3().inverted(); J=tail(r,'jaw')
    a=ease(t,.66,1.15); p=ease(t,1.22,1.62); bob=.012*math.sin(math.pi*min(1,max(0,(t-1.62)/.35)))
    A0=Vector((.215,-.30,1.50+.012*math.sin(5*t))); A1=Vector((.22,-.30,1.33)); A2=Vector((.18,-.36-bob,1.425+bob)); w=(A0*(1-a)+A1*a)*(1-p)+A2*p
    m3=lambda u,v,z:(Vector(u)*(1-a)+Vector(v)*a)*(1-p)+Vector(z)*p
    arm(r,'L',w,m3((.35,.3,-1),(.45,.35,-1),(.55,.30,-1)),m3((-.10,.02,1),(-.35,-.50,.70),(-.92,-.45,.38)),m3((-.12,-1,0),(-1,-.10,-.10),(.35,1,0)),quiet=True)
    q3=lambda u,v:[x*(1-a)+y*a for x,y in zip(u,v)]     # two fingers close to a fist, then the thumb comes up
    for f,g,h_ in((2,(-4,4,3),(80,98,66)),(3,(-2,5,4),(80,100,66)),(4,(74,96,62),(82,100,66)),(5,(78,96,62),(84,100,66))): curl(r,'L',f,q3(g,h_),spread=(-7 if f==2 else 6 if f==3 else 0)*(1-a))
    u=ease(t,.72,1.35); curl(r,'L',1,[x*(1-u)+y*u for x,y in zip((38,42,50),(-10,-8,-6))])
    arm(r,'R',Vector((-.31,-.30,1.03)),(-.6,.6,-.1),(.15,-.85,-.45),(.2,-.3,-1),quiet=True)
    for f in(2,3,4,5): curl(r,'R',f,(14,18,10))
def poser_hero(r,t):
    # stands tall and open, looks straight at you, raises one finger, then the second
    h=ease(t,-.16,.40); i1=ease(t,.10,.36); i2=ease(t,.36,.60); g=ease(t,.95,1.40); b=ease(t,1.45,2.10); br=math.sin(2*math.pi*t/3.2); nod=math.sin(math.pi*min(1,max(0,(t-1.62)/.45)))
    yaw=5-4*h-8*g+9*b+noise(t,1)*.6; tilt=2-3*h+5*g-5*b+noise(t,2)*.4; pit=3.0*(1-h)-2.6*g+1.2*b+2.6*nod+noise(t,3)*.4
    rota(r,'spine03',(1,0,0),-4.5-1.2*g+.5*br); rota(r,'spine02',(0,0,1),yaw*.12+3); rota(r,'spine01',(1,0,0),-3.0-.6*br)
    rota(r,'neck01',(1,0,0),-1.5); rota(r,'neck01',(0,0,1),yaw*.35); rota(r,'head',(0,0,1),yaw*.65-3); rota(r,'head',(0,1,0),tilt); rota(r,'head',(1,0,0),3+pit)
    gaze(r,max(-30,min(30,camx_h(t)-yaw)),-2-pit*.9)
    rota(r,'clavicle.L',(0,1,0),-5*h)
    W0=Vector((.315,-.05,.925)); Wm=Vector((.36,-.33,1.16)); W1=Vector((.225,-.29,1.485+.010*math.sin(4*t)-.012*nod)); w=W0*(1-h)**2+Wm*2*h*(1-h)+W1*h*h; m2=lambda u,v:Vector(u)*(1-h)+Vector(v)*h
    arm(r,'L',w,m2((.5,1,-.1),(.45,.25,-1)),m2((-.04,-.22,-1),(-.08+.05*g,.02,1)),m2((-1,.15,.05),(-.10,-1,0)),quiet=True)
    c=lambda u,v,k:[x*(1-k)+y*k for x,y in zip(u,v)]; rel=((2,(12,16,10)),(3,(16,20,12)),(4,(20,24,14)),(5,(24,26,16))); fist={2:(76,96,62),3:(78,98,62),4:(74,96,62),5:(78,96,62)}; up={2:(-4,4,3),3:(-2,5,4)}; f_=ease(t,-.16,.12)
    for f,a in rel:
        q=c(a,fist[f],f_); k=i1 if f==2 else i2 if f==3 else 0; curl(r,'L',f,c(q,up[f],k) if f in up else q,spread=(-7*i2 if f==2 else 6*i2 if f==3 else 0))
    curl(r,'L',1,c((6,8,8),(38,42,50),f_))
    arm(r,'R',Vector((-.325,-.04+.004*br,.925)),(-.5,1,-.1),(.04,-.22,-1),(1,.15,.05),quiet=True)
    for f,a in rel: curl(r,'R',f,a)
    curl(r,'R',1,(6,8,8))
camx_h=lambda t: math.degrees(math.atan2(.16*(1-ease(t,-.4,2.9)),2.2))
if MODE=='end': poser=poser_end
if MODE=='hero': poser=poser_hero
animate(P,poser,N_)
WK=(1.80,.24,.40,.60)   # wink: closes, stays shut, opens
wink=lambda t: ease(t,WK[0],WK[0]+.13)*(1-ease(t,WK[0]+WK[2],WK[0]+WK[3]))
for f in range(1,N_+1):
    t=(f-1-OFF)/30; k=blink(t,(.52,1.72)); w=ease(t,.3,.9)*(1-ease(t,1.6,2.2)); hi=1-ease(t,.35,.8)
    if MODE=='end':
        k=blink(t,(.30,)); s_=ease(t,.55,1.45); wk=wink(t); u=ease(t,.9,1.4)
        face(P,f,blinkL=max(k,1.0*wk),blinkR=max(k,-.18*wk),smile=.25+.70*s_+.08*wk,browR=.45*u+.55*wk+.5*(1-s_),browL=.35*u*(1-wk)+.4*(1-s_)-.35*wk,inL=.3*(1-s_),inR=.3*(1-s_),press=.2*(1-s_)); continue
    if MODE=='hero':
        k=blink(t,(.66,)); g=ease(t,.9,1.4); u=ease(t,.05,.4); face(P,f,blinkL=k,blinkR=k,smile=.22+.30*u+.38*g,browR=.35*u*(1-g)+.55*g,browL=.25*u*(1-g)+.15*g,press=.15*(1-u),inL=.05,inR=.05); continue
    face(P,f,blinkL=k,blinkR=k,smile=.40*(1-ease(t,.3,.8))+.62*ease(t,1.5,2.2),inL=.12,inR=.12,browL=.15*w+.15*hi,browR=.5*w+.75*hi,press=.35*w,slitL=.12*w,slitR=.12*w)
print('ANIM',time.time()-T0); C_=bake(P,N_,mix=(lambda f: ease((f-1-OFF)/30,.70,1.55)) if MODE=='end' else (lambda f: ease((f-1-OFF)/30,-.10,.45)) if MODE=='hero' else (lambda f: ease((f-1-OFF)/30,1.45,2.15))); print('BAKE',time.time()-T0,C_.shape)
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
cam((.4,.74,1.67),V,52,2,4); c=bpy.data.objects['cam']; LM=[]; import json; from bpy_extras.object_utils import world_to_camera_view as W2C; D_=(N_-2*OFF)/30
for f in range(1,N_+1):
    t=(f-1-OFF)/30
    if MODE=='open': u=ease(t,-.8,D_+.5); L=Vector((.405-.012*u,.80-.15*u,1.675)); A=V+Vector((-.060+.005*u,0,-.110+.03*u)); lens=70+8*u
    elif MODE=='hero': u=ease(t,-.5,2.9); L=Vector((.16*(1-u),-2.45+.80*u,1.40+.12*u)); A=Vector((.055+.025*u,-.05,1.275+.225*u)); lens=58+2*u
    else: u=ease(t,-.4,3.2); L=Vector((.42-.42*u,-2.35+.85*u,1.52+.10*u)); A=Vector((.035-.01*u,-.05,1.50+.075*u)); lens=58+2*u
    if 0: L=Vector((.40-.10*u,.70-.62*u,1.675+.0*u)); A=V+Vector((-.035+.010*u,0,-.095+.02*u)); lens=74+26*u
    L=L+Vector((0,0,.004*noise(t,4,.4))); A=A+Vector((.003*noise(t,5,.35),0,.003*noise(t,6,.4)))
    c.location=L; c.rotation_mode='QUATERNION'; c.rotation_quaternion=(A-L).to_track_quat('-Z','Y'); c.data.lens=lens; c.data.dof.focus_distance=(V-L).length if MODE=='open' else (H-L).length-.05
    for p in('location','rotation_quaternion'): c.keyframe_insert(p,frame=f)
    c.data.keyframe_insert('lens',frame=f); c.data.dof.keyframe_insert('focus_distance',frame=f)
sc=bpy.context.scene; sc.render.resolution_x=1080; sc.render.resolution_y=1920
for f in range(1,N_+1):
    sc.frame_set(f); q=[W2C(sc,c,Vector((v.x,2*MY-v.y,v.z)) if MODE=='open' else v) for v in((head(rig,'eye.L')+head(rig,'eye.R'))/2,tail(rig,'jaw'))]; LM.append([[q[0].x,1-q[0].y],[q[1].x,1-q[1].y]])
json.dump(LM,open(OUT+'.face.json','w')); sc.frame_set(1)
for q_ in(P.values() if MODE=='open' else []): q_.visible_camera=False   # only his reflection shows, no blurry shoulder in front
bpy.context.scene['tee']=P['tee'].name; save(OUT,C_); print('SAVED',time.time()-T0)
