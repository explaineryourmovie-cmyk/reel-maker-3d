#!/bin/bash
# sheet.sh out.jpg spp beat beat ...   renders these beats on 4 processes and makes one contact sheet
OUT=$1; SPP=$2; shift 2; B=("$@"); D=/tmp/g/$(basename $OUT .jpg); rm -rf $D; mkdir -p $D; cd /home/user/reel-maker-3d/blender/reels/all-good
N=${#B[@]}; P=4; [ $N -lt 4 ] && P=$N
for ((p=0;p<P;p++)); do L=""; for ((i=p*N/P;i<(p+1)*N/P;i++)); do L="$L,${B[$i]}"; done; (python3 ${SCENE:-scene_grind.py} --beats=${L:1} --rs 1 --spp $SPP --out $D > $D/log$p.txt 2>&1) & done; wait
grep -h -A12 "Traceback" $D/log*.txt | head -40
python3 - $D $OUT <<'P'
import sys,glob; from PIL import Image, ImageDraw
F=sorted(glob.glob(sys.argv[1]+'/f*.png')); 
if F:
    n=len(F); c=min(n,6); r=(n+c-1)//c; w,h=(360,640) if n>3 else (540,960); S=Image.new('RGB',(c*w,r*h))
    for i,f in enumerate(F): im=Image.open(f).convert('RGB').resize((w,h),Image.LANCZOS); ImageDraw.Draw(im).text((6,6),'%.2f'%((int(f[-9:-4])/30-12.129)/.50538),fill=(255,255,0)); S.paste(im,((i%c)*w,(i//c)*h))
    S.save(sys.argv[2],quality=88)
P
