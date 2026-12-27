#!/bin/bash
# rough film of the walk: ./draft.sh OUTDIR [spp]. Even frames first (12 fps clip exists early), then the odd ones
d=$1; s=${2:-4}; for k in 0 1 2 3; do (python3 walk.py $d $k 4 2 $s; python3 walk.py $d $k 4 1 $s) > $d.$k.log 2>&1 & done; wait
