#!/bin/bash
# usage: make_az.sh "<video>" "<State>" <PREFIX> [outdir]   -> <PREFIX>V1 headline panel, V2 chest sticker, V3 map card
set -e
VID="$1"; STATE="$2"; PFX="$3"; O="${4:-/home/user/ClaudeAIEditor/output/STATE Scotty}"; S=/tmp/claude-0/s/841126699235/scratchpad
# transcription + words.json via the original pipeline's python step
W=$S/states/${PFX}_new; mkdir -p $W; cp $S/az2/{comp.html,render.js,mont.woff2,anton.woff2} $W/; cd $W
DUR=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$VID"); FPS=$(ffprobe -v error -select_streams v -show_entries stream=r_frame_rate -of csv=p=0 "$VID")
ffmpeg -v error -y -i "$VID" -ac 1 -ar 16000 audio.wav
sed -n "/^python3 - \"\$DUR\" <<'PY'/,/^PY$/p" $S/pa/make_state.sh > tr.sh; DUR=$DUR bash tr.sh
python3 - <<'PY2'
import json;w=json.load(open('words.json'))
for i,x in enumerate(w):
  if x[0] in('340','59','59.','59,'): x[0]='$'+x[0]
  if i>0 and w[i-1][0][-1:] not in '.?!' and x[0] in('Two','It','Five','Like','And'): x[0]=x[0].lower()
json.dump(w,open('words.json','w'))
PY2
R=$(python3 -c "from fractions import Fraction as F;print(float(F('$FPS')))"); NF=$(python3 -c "print(int($DUR*$R)+1)")
sed -i "s#i/25#i/$R#g; s#\*25)#*$R)#g" render.js
echo "$(python3 -c "import json;print(' '.join(w[0] for w in json.load(open('words.json'))))")"
(for v in 1 2 3; do rm -rf ov$v; STATE="$STATE" node render.js $v 0-$NF ov$v & done; wait)
mkdir -p "$O"; ENC="-c:v libx264 -crf 18 -preset medium -pix_fmt yuv420p -c:a aac -b:a 192k -movflags +faststart"
ffmpeg -v error -y -i "$VID" -framerate $R -start_number 0 -i ov1/%05d.png -filter_complex "[0:v]scale=1080:1920,setsar=1,pad=1080:2350:0:430,crop=1080:1920:0:0[b];[b][1:v]overlay=0:0:eof_action=pass[v]" -map "[v]" -map 0:a $ENC -t $DUR "$O/${PFX}V1.mp4"
for v in 2 3; do ffmpeg -v error -y -i "$VID" -framerate $R -start_number 0 -i ov$v/%05d.png -filter_complex "[0:v]scale=1080:1920,setsar=1[b];[b][1:v]overlay=0:0:eof_action=pass[v]" -map "[v]" -map 0:a $ENC -t $DUR "$O/${PFX}V$v.mp4"; done
for v in 1 2 3; do ffmpeg -v error -y -ss 12 -i "$O/${PFX}V$v.mp4" -frames:v 1 -vf scale=300:-1 chk$v.jpg; done
ffmpeg -v error -y -i chk1.jpg -i chk2.jpg -i chk3.jpg -filter_complex hstack=3 check.jpg; echo DONE $PFX
