# builds all eight shots with the approved light: loft = side sun, terrace = violet evening, beach = sun behind
cd /tmp/work
export SDY=.12 SUN=12 SIDE_W=.5 EYES=.8 AMB=.10
b(){ LOC=$3 EXP=$4 python3 set.py $1 g_$1 $2 >g_$1.log 2>&1; tail -1 g_$1.log; [ -f $1.npz ] && cp $1.npz g_$1.npz; }
b mopen direct loft -.14 & b mend direct beach -.25 & b nose face loft -.15 & b plate face loft -.12 & wait
b even face terrace -.10 & b plate2 face terrace -.08 & b pz phone loft -.15 & b pf phone terrace -.10 & wait
R=/home/user/reel-maker-3d/blender/mirror-man; for s in mopen mend nose even plate plate2; do cp g_$s.blend $R/shots/$s.blend; cp $s.npz $R/shots/$s.npz; done; cp g_pz.blend g_pf.blend /tmp/ ; cp g_pz.blend $R/shots/pz.blend; cp g_pf.blend $R/shots/pf.blend
cp s2.py all3.sh act.py mirror.py face3.py phone.py screens.py set.py hair.py post.py build.sh lid.py $R/; cp s2.py all3.sh act.py mirror.py face3.py phone.py screens.py set.py hair.py post.py build.sh lid.py /mnt/project-files/reels/looksguruu/src/
