#!/bin/bash
# Fill missing frames fNNNNN.png in a folder with RIFE v4.6 (rife-ncnn-vulkan, MIT) on CPU (Vulkan lavapipe).
# Lets a reel render only every 2nd frame (FRAME_STEP=2) = ~half the runner time. ~14 s per 1080x1920 frame on 4 CPUs.
# Usage: bash rife_fill.sh FRAMES_DIR TOTAL_FRAMES       (frames 0..TOTAL-1; a gap with no next frame copies the previous)
# Tested 2026-12-20 on the crowd-cliff hall shot (dense crowd): in-between vs real frame PSNR 28 dB (copying = 20.8 dB).
# Don't use across a camera cut or on 1-frame flashes/impact frames: render those frames for real.
set -e; D=$1; N=$2
miss=0; for ((f=0; f<N; f++)); do [ -f "$(printf "%s/f%05d.png" "$D" $f)" ] || miss=$((miss+1)); done
[ $miss -eq 0 ] && { echo "rife_fill: no gaps"; exit 0; }
command -v vulkaninfo >/dev/null || sudo apt-get install -y -qq mesa-vulkan-drivers libvulkan1 libgomp1 > /dev/null
export VK_ICD_FILENAMES=/usr/share/vulkan/icd.d/lvp_icd.json
R=/tmp/rife-ncnn; if [ ! -x $R/rife-ncnn-vulkan ]; then
  curl -sfL -o /tmp/rife.zip https://github.com/nihui/rife-ncnn-vulkan/releases/download/20221029/rife-ncnn-vulkan-20221029-ubuntu.zip
  rm -rf /tmp/rife_x && unzip -q /tmp/rife.zip -d /tmp/rife_x && mv /tmp/rife_x/* $R && chmod +x $R/rife-ncnn-vulkan; fi
p() { printf "%s/f%05d.png" "$D" "$1"; }
filled=0
for ((f=0; f<N; f++)); do
  [ -f "$(p $f)" ] && continue
  a=$((f-1)); b=$((f+1)); while [ $b -lt $N ] && [ ! -f "$(p $b)" ]; do b=$((b+1)); done
  if [ $a -ge 0 ] && [ $b -lt $N ] && [ $((b-a)) -eq 2 ]; then
    $R/rife-ncnn-vulkan -0 "$(p $a)" -1 "$(p $b)" -o "$(p $f)" -m $R/rife-v4.6 > /dev/null 2>&1
  elif [ $a -ge 0 ] && [ $b -lt $N ]; then   # wider gap: timestep in-between
    t=$(python3 -c "print(($f-$a)/($b-$a))"); $R/rife-ncnn-vulkan -0 "$(p $a)" -1 "$(p $b)" -o "$(p $f)" -m $R/rife-v4.6 -s $t > /dev/null 2>&1
  else cp "$(p $a)" "$(p $f)"; fi
  filled=$((filled+1))
done
echo "rife_fill: filled $filled of $N frames"
