# enc.sh A B : encode pictures A..B-1 as three silent pieces
A=$1; N=$(($2-$1)); mkdir -p /tmp/seg; V="scale=out_color_matrix=bt709"
C="-pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 -video_track_timescale 15360"
ffmpeg -v error -y -framerate 30 -start_number $A -i /tmp/jf/%04d.png -frames:v $N -filter_complex "[0:v]split=3[a][b][c];[a]$V[x];[b]$V[y];[c]scale=540:960:flags=lanczos:out_color_matrix=bt709[z]" \
 -map '[x]' -frames:v $N -c:v libx264 -crf 17 -preset medium $C /tmp/seg/hi_$A.mp4 \
 -map '[y]' -frames:v $N -c:v libx264 -crf 22 -maxrate 6M -bufsize 12M -preset medium $C /tmp/seg/mid_$A.mp4 \
 -map '[z]' -frames:v $N -c:v libx264 -crf 21 -preset medium $C /tmp/seg/lo_$A.mp4 && echo ok $A
