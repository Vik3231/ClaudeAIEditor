import subprocess
IN="/tmp/claude-0/s/841126699235/scratchpad/tt/full.mp4";OUT="/home/user/ClaudeAIEditor/output/TikTok_Banned_AI_Guy_edited.mp4"
D=56.44;PAD=.1
S=[tuple(map(float,l.split())) for l in open('sil.txt') if l.strip()]
cuts=[]
for a,b in S:
  if a<0.01: cuts.append((0,b-PAD));continue
  if b>D-1.2: cuts.append((a+0.9,D));continue
  if b-a-2*PAD>.12: cuts.append((a+PAD,b-PAD))
keep=[];p=0
for a,b in cuts:
  if a>p: keep.append((p,a))
  p=b
if p<D: keep.append((p,D))
print('removed',round(D-sum(b-a for a,b in keep),2),'s; new',round(sum(b-a for a,b in keep),2))
n=len(keep);fc=["[0:v]split=%d%s"%(n,''.join(f'[v{i}]' for i in range(n))),"[0:a]asplit=%d%s"%(n,''.join(f'[a{i}]' for i in range(n)))];L=''
for i,(a,b) in enumerate(keep):
  fc.append(f"[v{i}]trim={a:.3f}:{b:.3f},setpts=PTS-STARTPTS[V{i}]")
  fc.append(f"[a{i}]atrim={a:.3f}:{b:.3f},asetpts=PTS-STARTPTS,afade=t=in:d=0.015,afade=t=out:st={b-a-0.015:.3f}:d=0.015[A{i}]");L+=f"[V{i}][A{i}]"
fc.append(L+f"concat=n={n}:v=1:a=1[v][a]")
subprocess.run(["ffmpeg","-v","error","-y","-i",IN,"-filter_complex",";".join(fc),"-map","[v]","-map","[a]","-c:v","libx264","-crf","20","-maxrate","7.5M","-bufsize","15M","-preset","slow","-pix_fmt","yuv420p","-c:a","aac","-b:a","192k","-movflags","+faststart",OUT],check=True);print('done')
