import subprocess,json
SRC="/mnt/user-data/uploads/f3fd9bf9-cee5-4c66-b269-52e9e62f6029/TikTok Banned the AI Celebrity Insurance Guy_1080p.mp4"
D=56.44;OUT="/tmp/claude-0/s/841126699235/scratchpad/tt/full.mp4"
SPLIT=[(0.9,4.4,"tv"),(14.9,19.2,"quiz"),(24.6,28.8,"car"),(28.88,31.6,"ring"),(31.68,36.95,"agent"),(37.2,40.5,"bills"),(51.5,55.4,"call")]
CY={"tv":0,"quiz":420,"car":620,"ring":440,"agent":380,"bills":400,"call":120}
FX,FY=540,480
# zoom punch at sentence starts (alternating), outside splits
w=json.load(open('words.json'));starts=[w[0][1]]+[b[1] for a,b in zip(w,w[1:]) if a[0][-1] in '.?!:']
Z=[(0,1.0)];k=0
for s in starts[1:]:
  k+=1;Z.append((round(s-0.05,2),[1.0,1.14,1.06,1.2][k%4]))
n=len(Z);fc=["[0:v]split=2[za][sa]","[za]split=%d%s"%(n,''.join(f'[i{j}]' for j in range(n)))];L=[]
for j,(s,z) in enumerate(Z):
  e=Z[j+1][0] if j+1<n else D;W=int(round(1080*z/2)*2);H=int(round(1920*z/2)*2)
  x=min(max(0,int(FX*z-FX)),W-1080);y=min(max(0,int(FY*z-FY)),H-1920)
  fc.append(f"[i{j}]trim=start={s}:end={e},setpts=PTS-STARTPTS,scale={W}:{H},crop=1080:1920:{x}:{y},setsar=1[s{j}]");L.append(f"[s{j}]")
fc.append("".join(L)+f"concat=n={n}:v=1:a=0[b0]")
fc.append("[sa]crop=1080:960:0:60,split=%d%s"%(len(SPLIT),''.join(f'[t{j}]' for j in range(len(SPLIT)))))
cur="b0";idx=1;st=0;inputs=["-i",SRC]
sl=lambda a:f"'if(lt(t,{a}+0.22),1080*pow(1-(t-{a})/0.22,3),0)'"
for j,(a,b,nm) in enumerate(SPLIT):
  inputs+=["-i",f"broll/n_{nm}.mp4"]
  fc.append(f"[{idx}:v]trim=0:{b-a+0.1},setpts=PTS-STARTPTS+{a}/TB,crop=1080:960:0:{CY[nm]}[bb{j}]")
  st+=1;fc.append(f"[{cur}][t{j}]overlay=0:0:enable='between(t,{a},{b})'[x{st}]");cur=f"x{st}"
  st+=1;fc.append(f"[{cur}][bb{j}]overlay=x={sl(a)}:y=960:eof_action=pass:enable='between(t,{a},{b})'[x{st}]");cur=f"x{st}"
  st+=1;fc.append(f"[{cur}]drawbox=x=0:y=952:w=1080:h=16:color=0xffd23f@1:t=fill:enable='between(t,{a},{b})'[x{st}]");cur=f"x{st}"
  idx+=1
inputs+=["-framerate","25","-start_number","0","-i","fo/%05d.png","-i","clicks.wav"]
fc.append(f"[{cur}][{idx}:v]overlay=0:0:eof_action=pass,format=yuv420p[v]")
fc.append(f"[{idx+1}:a]volume=0.6[c];[0:a][c]amix=inputs=2:normalize=0:duration=first[a]")
subprocess.run(["ffmpeg","-v","error","-y"]+inputs+["-filter_complex",";".join(fc),"-map","[v]","-map","[a]","-c:v","libx264","-crf","18","-preset","medium","-c:a","aac","-b:a","192k","-movflags","+faststart","-t",str(D),OUT],check=True);print('done')
