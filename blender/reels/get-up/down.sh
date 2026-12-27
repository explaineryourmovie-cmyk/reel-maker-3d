#!/bin/bash
# ./down.sh rs spp shot shot ...  -> stills/SHOT.png
r=$1; s=$2; shift 2; cd "$(dirname "$0")"; mkdir -p /tmp/s; for n in "$@"; do timeout 280 python3 down.py $n /tmp/s/$n.png --rs $r --spp $s > /tmp/s/$n.log 2>&1 || { echo "== $n"; grep -B6 "^[A-Za-z]*Error" /tmp/s/$n.log | tail -9; } & done; wait; date -u +%T
