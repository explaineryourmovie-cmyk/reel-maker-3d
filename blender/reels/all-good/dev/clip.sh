#!/bin/bash
# clip.sh frames_dir first last out.mp4 [folder with sfx.py] : a small clip with the song and the sounds of the grind, for the phone
set -e; D=$1; A=$2; B=$3; O=$4; S=${5:-/tmp/lead/blender/reels/all-good}; G=/mnt/project-files/reels/all-good; H=$(cd "$(dirname "$0")/.." && pwd); T=$(mktemp -d)
python3 $H/sfx_grind.py $S $G/sound $G/song/all_good_song_v1.wav $T/s.wav $(python3 -c "print('%.5f %.5f'%($A/30,($B+1)/30))")
ffmpeg -nostdin -v error -y -framerate 30 -start_number $A -i $D/f%05d.png -i $T/s.wav -frames:v $((B-A+1)) -vf "scale=540:-2:flags=lanczos,format=yuv420p" -c:v libx264 -preset slow -crf 17 -colorspace bt709 -color_primaries bt709 -color_trc bt709 -af alimiter=limit=.84:level=false -c:a aac -b:a 192k -shortest -movflags +faststart $O; ls -la $O; rm -rf $T
