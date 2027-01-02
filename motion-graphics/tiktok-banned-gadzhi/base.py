import subprocess,json
SRC="/mnt/user-data/uploads/f3fd9bf9-cee5-4c66-b269-52e9e62f6029/TikTok Banned the AI Celebrity Insurance Guy_1080p.mp4"
D=56.44;OUT="base.mp4"
BR=[(1.05,3.0,'tv'),(17.6,19.2,'quiz'),(24.6,26.4,'car'),(28.9,30.9,'ring'),(31.7,33.3,'agent'),(37.2,39.3,'bills'),(51.6,53.4,'call')]
SHAKE=[(7.04,7.4),(12.32,12.6),(31.12,31.35),(50.08,50.3)]
BW=[(7.0,8.7),(12.3,13.4),(39.4,40.5)]
FX,FY=540,520
w=json.load(open('words.json'))
cuts=[w[0][1]]
for a,b in zip(w,w[1:]):
  if a[0][-1] in '.?!,' and b[1]-cuts[-1]>1.1: cuts.append(b[1])
  elif b[1]-cuts[-1]>2.2: cuts.append(b[1])
Z=[(0,1.0)];k=0
for s in cuts[1:]:
  k+=1;Z.append((round(s-0.04,2),[1.0,1.12,1.05,1.2][k%4]))
n=len(Z);fc=["[0:v]split=%d%s"%(n,''.join(f'[i{j}]' for j in range(n)))];L=[]
for j,(s,z) in enumerate(Z):
  e=Z[j+1][0] if j+1<n else D;W=int(round(1080*z/2)*2);H=int(round(1920*z/2)*2)
  x=min(max(0,int(FX*z-FX)),W-1080);y=min(max(0,int(FY*z-FY)),H-1920)
  sh=[(a-s,b-s) for a,b in SHAKE if a<e and b>s]
  if sh and z<1.02: W=int(round(1080*1.06/2)*2);H=int(round(1920*1.06/2)*2);x=(W-1080)//2;y=(H-1920)//2
  xe=str(x);ye=str(y)
  for a,b in sh:
    xe+=f"+if(between(t,{a:.2f},{b:.2f}),14*sin(t*95)*(1-(t-{a:.2f})/{b-a:.2f}),0)";ye+=f"+if(between(t,{a:.2f},{b:.2f}),10*cos(t*83)*(1-(t-{a:.2f})/{b-a:.2f}),0)"
  fc.append(f"[i{j}]trim=start={s}:end={e},setpts=PTS-STARTPTS,scale={W}:{H},crop=1080:1920:'{xe}':'{ye}',setsar=1[s{j}]");L.append(f"[s{j}]")
fc.append("".join(L)+f"concat=n={n}:v=1:a=0[b0]")
cur="b0";inputs=["-i",SRC]
for j,(a,b,nm) in enumerate(BR):
  inputs+=["-i",f"broll/n_{nm}.mp4"]
  fc.append(f"[{j+1}:v]trim=0:{b-a+0.05},setpts=PTS-STARTPTS,fps=25,zoompan=z='if(lte(on,8),1.32-0.32*pow(on/8,0.5),1+0.0025*(on-8))':d=1:s=1080x1920:fps=25:x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)',gblur=sigma=18:enable='lt(t,0.12)',setpts=PTS+{a}/TB[bb{j}]")
  fc.append(f"[{cur}][bb{j}]overlay=0:0:eof_action=pass:enable='between(t,{a},{b})'[o{j}]");cur=f"o{j}"
bw="+".join(f"between(t,{a},{b})" for a,b in BW)
fc.append(f"[{cur}]curves=all='0/0 0.07/0.025 0.5/0.47 0.9/0.93 1/1',colorbalance=rs=-0.03:gs=-0.01:bs=0.05:rh=0.05:gh=0.01:bh=-0.04,eq=contrast=1.08:saturation=0.88,hue=s=0:enable='{bw}',eq=contrast=1.15:enable='{bw}',vignette=PI/4.5,format=yuv420p[v]")
subprocess.run(["ffmpeg","-v","error","-y"]+inputs+["-filter_complex",";".join(fc),"-map","[v]","-an","-c:v","libx264","-crf","16","-preset","fast","-t",str(D),OUT],check=True)
print('done',len(Z))
