#!/bin/bash
# re-render only layout 1 for an existing state dir: v1only.sh <video> <State> <PFX>
set -e; VID="$1"; STATE="$2"; PFX="$3"; S=/tmp/claude-0/s/841126699235/scratchpad; W=$S/states/$PFX; mkdir -p $W
cp $S/pa/comp.html $W/; cd $W
[ -f words.json ] || cp $S/pa/words.json .; [ -f render.js ] || cp $S/pa/render.js .; cp -n $S/pa/*.woff2 .
DUR=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$VID"); FPS=$(ffprobe -v error -select_streams v -show_entries stream=r_frame_rate -of csv=p=0 "$VID")
R=$(python3 -c "from fractions import Fraction as F;print(float(F('$FPS')))"); NF=$(python3 -c "print(int($DUR*$R)+1)")
rm -rf ov1; STATE="$STATE" node render.js 1 0-$NF ov1
ffmpeg -v error -y -i "$VID" -framerate $R -start_number 0 -i ov1/%05d.png -filter_complex "[0:v]scale=1080:1920,setsar=1,split[a][b];[a]boxblur=30:3,eq=brightness=-0.12[bg];[b]scale=810:1440[fg];[bg][fg]overlay=135:480[v0];[v0][1:v]overlay=0:0:eof_action=pass[v]" -map "[v]" -map 0:a -c:v libx264 -crf 18 -preset medium -pix_fmt yuv420p -c:a aac -b:a 192k -movflags +faststart -t $DUR /home/user/ClaudeAIEditor/output/${PFX}V1.mp4
echo DONE $PFX
