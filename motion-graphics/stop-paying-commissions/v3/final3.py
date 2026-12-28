import subprocess,sys
SRC="/mnt/user-data/uploads/5872e9af-e03c-4614-8df9-6a420cdbbcee/Stop Paying Insurance Agent Commissions_1080p.mp4"
D=63.16; OUT=sys.argv[1] if len(sys.argv)>1 else "/home/user/ClaudeAIEditor/output/Stop_Paying_Agent_Commissions_v3.mp4"
Z=[(0,1.0),(5.15,1.12),(9.63,1.0),(11.31,1.2),(13.87,1.0),(16.56,1.12),(21.04,1.22),(23.44,1.0),(28.72,1.12),(31.52,1.0),(34.70,1.25),(35.98,1.0),(40.86,1.2),(42.46,1.0),(46.32,1.12),(48.88,1.0),(51.44,1.12),(54.00,1.0),(55.76,1.2),(57.28,1.08),(61.04,1.0)]
FX,FY=560,600
SPLIT=[(1.9,5.1,'hq'),(21.0,23.4,'agent'),(38.2,40.85,'laptop')]
CY={'hq':480,'agent':380,'laptop':240}
FULL=[(6.6,9.5,'sitter'),(13.9,16.5,'bills'),(30.4,33.4,'tv'),(57.33,60.95,'couple')]
inputs=["-i",SRC]
fc=[];n=len(Z)
fc.append("[0:v]eq=contrast=1.05:saturation=1.1,split=2[za][sa]")
fc.append("[za]split=%d%s"%(n,''.join(f'[i{k}]' for k in range(n))))
labels=[]
for k,(s,z) in enumerate(Z):
    e=Z[k+1][0] if k+1<n else D
    W=int(round(1080*z/2)*2);H=int(round(1920*z/2)*2)
    x=min(max(0,int(FX*z-FX)),W-1080);y=min(max(0,int(FY*z-FY)),H-1920)
    fc.append(f"[i{k}]trim=start={s}:end={e},setpts=PTS-STARTPTS,scale={W}:{H},crop=1080:1920:{x}:{y},setsar=1[s{k}]");labels.append(f"[s{k}]")
fc.append("".join(labels)+f"concat=n={n}:v=1:a=0[b0]")
fc.append("[sa]crop=1080:960:0:150,split=%d%s"%(len(SPLIT),''.join(f'[t{k}]' for k in range(len(SPLIT)))))
cur="b0";idx=1;step=0
def slide(a): return f"'if(lt(t,{a}+0.25),1080*pow(1-(t-{a})/0.25,3),0)'"
for k,(a,b,nm) in enumerate(SPLIT):
    inputs+=["-i",f"broll/n_{nm}.mp4"]
    fc.append(f"[{idx}:v]trim=0:{b-a+0.1},setpts=PTS-STARTPTS+{a}/TB,crop=1080:960:0:{CY[nm]}[bb{k}]")
    step+=1;fc.append(f"[{cur}][t{k}]overlay=0:0:enable='between(t,{a},{b})'[x{step}]");cur=f"x{step}"
    step+=1;fc.append(f"[{cur}][bb{k}]overlay=x={slide(a)}:y=960:eof_action=pass:enable='between(t,{a},{b})'[x{step}]");cur=f"x{step}"
    idx+=1
for k,(a,b,nm) in enumerate(FULL):
    inputs+=["-i",f"broll/n_{nm}.mp4"]
    fc.append(f"[{idx}:v]trim=0:{b-a+0.1},setpts=PTS-STARTPTS+{a}/TB[fb{k}]")
    step+=1;fc.append(f"[{cur}][fb{k}]overlay=x={slide(a)}:y=0:eof_action=pass:enable='between(t,{a},{b})'[x{step}]");cur=f"x{step}"
    idx+=1
inputs+=["-framerate","25","-start_number","0","-i","v3/fo/%05d.png"]
fc.append(f"[{cur}][{idx}:v]overlay=0:0:eof_action=pass[v]")
cmd=["ffmpeg","-v","error","-y"]+inputs+["-filter_complex",";".join(fc),"-map","[v]","-map","0:a","-c:v","libx264","-crf","18","-preset","medium","-pix_fmt","yuv420p","-c:a","aac","-b:a","192k","-movflags","+faststart","-t",str(D),OUT]
subprocess.run(cmd,check=True);print('done')
