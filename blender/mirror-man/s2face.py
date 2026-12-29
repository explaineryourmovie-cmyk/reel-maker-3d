import sys; sys.path.insert(0,'/tmp/work')
from room import *; from beard import *
start(); F=dict(FACE); F['caucasian/mouth-corner-puller']=.5
P=human(F,dict(muscle=.56,weight=.46),brow='eyebrow009'); dress(P); rig=P['rig']
m=cloth('tee',(.36,.37,.38),bump=.35); collar_mat(m); t=tee(P,mat=m,mat2=m); rework_tee(t,rig); t.modifiers.new('s','SUBSURF').render_levels=2
rota(rig,'head',(0,1,0),-3); rota(rig,'head',(0,0,1),4)
quiff(P); stubble(P)
W=wall('sage',(.235,.33,.275)); wd=wood('oak',(.42,.24,.11),(.26,.13,.055))
box('wb',(0,1.3,1.4),(5,.1,2.8),W,0); box('shelf',(.42,1.18,1.80),(.5,.16,.025),wd); cyl('a',(.33,1.18,1.88),.04,.13,plain('c',(.55,.27,.13)))
world((.62,.72,.78),.45); light('win',(1.1,-1.2,2.1),(0,-.1,1.65),.7,42,(1,.89,.77)); light('fill',(-1.3,-.6,1.9),(0,0,1.6),1,9,(.8,.9,1)); light('bk',(.3,.6,2.5),(0,1.3,1.5),1,14); light('rim',(-.8,.8,2.3),(0,0,1.65),.4,12)
z=head(rig,'head').z+.055
cam((0,-1.9,z),(0,0,z-.026),160,1.8,8); render('/tmp/work/face.png',1080,2340,65,56)
