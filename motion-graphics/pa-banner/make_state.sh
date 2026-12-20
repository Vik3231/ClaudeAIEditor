#!/bin/bash
# usage: make_state.sh "<video path>" "<State Name>" <PREFIX>   e.g. ... "New Jersey" NJ
set -e
VID="$1"; STATE="$2"; PFX="$3"; S=/tmp/claude-0/s/841126699235/scratchpad
W=$S/states/$PFX; mkdir -p $W; cp $S/pa/{comp.html,render.js,mont.woff2,anton.woff2} $W/
cd $W
DUR=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$VID"); FPS=$(ffprobe -v error -select_streams v -show_entries stream=r_frame_rate -of csv=p=0 "$VID")
ffmpeg -v error -y -i "$VID" -ac 1 -ar 16000 audio.wav
python3 - "$DUR" <<'PY'
import sherpa_onnx,soundfile as sf,json,sys,numpy as np
D=float(sys.argv[1]);d="/tmp/claude-0/s/841126699235/scratchpad/sherpa-onnx-nemo-parakeet-tdt-0.6b-v2-int8/"
rec=sherpa_onnx.OfflineRecognizer.from_transducer(encoder=d+"encoder.int8.onnx",decoder=d+"decoder.int8.onnx",joiner=d+"joiner.int8.onnx",tokens=d+"tokens.txt",model_type="nemo_transducer",num_threads=4)
a,sr=sf.read("audio.wav",dtype="float32")
n=max(1,int(np.ceil(D/16)));B=[D*i/n for i in range(n+1)]
# snap inner bounds to quietest 50ms within +-1.5s
def quiet(t):
  best=t;bv=9
  for c in np.arange(t-1.5,t+1.5,.05):
    s=a[int(c*sr):int((c+.05)*sr)]
    if len(s) and np.abs(s).mean()<bv: bv=np.abs(s).mean();best=c
  return best
B=[B[0]]+[quiet(b) for b in B[1:-1]]+[B[-1]]
words=[]
for s,e in zip(B,B[1:]):
  st=rec.create_stream();st.accept_waveform(sr,a[int(s*sr):int(e*sr)]);rec.decode_stream(st);r=st.result;cur=None
  for tok,ts in zip(r.tokens,r.timestamps):
    t=s+ts
    if tok.startswith(" ") or cur is None:
      if cur: words.append(cur)
      cur=[tok.strip(),round(t,2),round(t+0.2,2)]
    else: cur[0]+=tok;cur[2]=round(t+0.2,2)
  if cur: words.append(cur)
for i in range(len(words)-1): words[i][2]=round(min(words[i][2]+0.15,words[i+1][1]),2) if words[i+1][1]-words[i][1]<1 else words[i][2]
for w in words:
  if w[0] in ("$59.59.","$59,59."): w[0]="$59."
  if w[0]=="$3.40": w[0]="$340"
json.dump(words,open("words.json","w"));print(" ".join(w[0] for w in words))
PY
R=$(python3 -c "from fractions import Fraction as F;print(float(F('$FPS')))"); NF=$(python3 -c "print(int($DUR*$R)+1)")
sed -i "s#i/25#i/$R#g; s#\*25)#*$R)#g" render.js
(for v in 1 2 3; do STATE="$STATE" node render.js $v 0-$NF ov$v & done; wait)
O=/home/user/ClaudeAIEditor/output; ENC="-c:v libx264 -crf 18 -preset medium -pix_fmt yuv420p -c:a aac -b:a 192k -movflags +faststart"
ffmpeg -v error -y -i "$VID" -framerate $R -start_number 0 -i ov1/%05d.png -filter_complex "[0:v]scale=1080:1920,setsar=1,split[a][b];[a]boxblur=30:3,eq=brightness=-0.12[bg];[b]scale=810:1440[fg];[bg][fg]overlay=135:440[v0];[v0][1:v]overlay=0:0:eof_action=pass[v]" -map "[v]" -map 0:a $ENC -t $DUR $O/${PFX}V1.mp4
for v in 2 3; do ffmpeg -v error -y -i "$VID" -framerate $R -start_number 0 -i ov$v/%05d.png -filter_complex "[0:v]scale=1080:1920,setsar=1[b];[b][1:v]overlay=0:0:eof_action=pass[v]" -map "[v]" -map 0:a $ENC -t $DUR $O/${PFX}V$v.mp4; done
for v in 1 2 3; do ffmpeg -v error -y -ss 3 -i $O/${PFX}V$v.mp4 -frames:v 1 -vf scale=300:-1 chk$v.jpg; done
ffmpeg -v error -y -i chk1.jpg -i chk2.jpg -i chk3.jpg -filter_complex hstack=3 check.jpg
echo DONE $PFX
