import subprocess,re
SIL=[(3.315,3.943),(7.393,8.119),(8.898,10.056),(11.861,12.221),(19.149,19.602),(22.653,23.326),(28.218,29.038),(33.306,33.712),(34.539,35.182),(38.024,38.592),(42.501,43.271),(43.441,44.068),(45.627,45.951),(47.159,47.609),(48.866,49.564)]
PAD=.1;D=53.72
cuts=[(a+PAD,b-PAD) for a,b in SIL if b-a-2*PAD>.12]
keep=[];p=0
for a,b in cuts: keep.append((p,a));p=b
keep.append((p,D))
print('removed',round(sum(b-a for a,b in cuts),2),'s; new length',round(sum(b-a for a,b in keep),2))
fc=["[0:v]scale=1080:1920:flags=lanczos,format=yuv420p,split=%d%s"%(len(keep),''.join(f'[v{i}]' for i in range(len(keep)))),
    "[2:a]volume=0.55[s];[1:a][s]amix=inputs=2:normalize=0:duration=first,asplit=%d%s"%(len(keep),''.join(f'[a{i}]' for i in range(len(keep))))]
L=''
for i,(a,b) in enumerate(keep):
  fc.append(f"[v{i}]trim={a:.3f}:{b:.3f},setpts=PTS-STARTPTS[V{i}]")
  fc.append(f"[a{i}]atrim={a:.3f}:{b:.3f},asetpts=PTS-STARTPTS,afade=t=in:d=0.015,afade=t=out:st={b-a-0.015:.3f}:d=0.015[A{i}]")
  L+=f"[V{i}][A{i}]"
fc.append(L+f"concat=n={len(keep)}:v=1:a=1[v][a]")
O="/home/user/ClaudeAIEditor/output/SD_reference_style.mp4"
subprocess.run(["ffmpeg","-v","error","-y","-framerate","25","-i","out/%05d.jpg","-i","merged.mp4","-i","sfx.wav","-filter_complex",";".join(fc),"-map","[v]","-map","[a]","-c:v","libx264","-crf","18","-preset","medium","-c:a","aac","-b:a","192k","-movflags","+faststart",O],check=True)
print('done')
