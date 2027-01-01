#!/bin/bash
# draft.sh outdir spp rs first last [first last ...]   renders these frames on 4 processes, interleaved
OUT=$1; SPP=$2; RS=$3; shift 3; mkdir -p $OUT; cd /home/user/reel-maker-3d/blender/reels/all-good; L=()
while [ $# -gt 0 ]; do for ((f=$1; f<=$2; f++)); do [ -f $OUT/$(printf f%05d.png $f) ] || L+=($f); done; shift 2; done
cp scene_grind.py /tmp/g/scene_grind_run_$$.py
for p in 0 1 2 3; do T=""; for ((i=p;i<${#L[@]};i+=4)); do T="$T,$(python3 -c "print('%.4f'%(${L[$i]}/30))")"; done; [ -n "$T" ] && (python3 scene_grind.py --times ${T:1} --rs $RS --spp $SPP --out $OUT > $OUT/log$p.txt 2>&1) & done; wait
