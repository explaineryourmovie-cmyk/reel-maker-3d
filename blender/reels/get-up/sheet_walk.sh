#!/bin/bash
# look at chosen frames of the walk: ./sheet_walk.sh DIR frame frame ... -> DIR/sheet.jpg
d=$1; shift; rm -f $d/f*.png; half=$(( ($#+1)/2 )); python3 walk.py $d at ${@:1:$half} > $d.a.log 2>&1 & 
d=$d; half=$(( ($#+1)/2 )); python3 walk.py $d at ${@:$((half+1))} > $d.b.log 2>&1 & wait
grep -h -A3 "Error" $d.a.log $d.b.log; python3 - $d <<'P'
import sys, glob
from PIL import Image
f = sorted(glob.glob(sys.argv[1] + '/f???.png')); w = 330; o = Image.new('RGB', (w * len(f), w * 16 // 9)); [o.paste(Image.open(q).convert('RGB').resize((w, w * 16 // 9)), (w * i, 0)) for i, q in enumerate(f)]; o.save(sys.argv[1] + '/sheet.jpg', quality=88)
P
