import subprocess
ev=[("whoosh",t-0.2) for t in [7.2,16.1,19.5,22.15,24.75,25.95,35.15,37.2,42.15,49.45]]
ev+=[("pop",t) for t in [0.1,5.55,7.6,10.05,17.85,19.7,25.0,26.3,35.85,42.35,43.86,45.6,46.55,47.85,51.45,54.15]]
ev+=[("tick",-0.3+i*.12) for i in range(3,10)]+[("tick",49.9+i*.12) for i in range(10)]
ev+=[("whoosh",t-0.2) for t in [9.95,30.75,32.3]]
ev+=[("thud",t) for t in [13.4,23.4,40.3,44.2]]+[("ding",38.95)]
inp=[];flt=[]
for i,(n,t) in enumerate(ev):
  inp+=["-i",f"sfx/{n}.wav"];d=int(max(0,t)*1000);flt.append(f"[{i}]adelay={d}|{d}[a{i}]")
flt.append("".join(f"[a{i}]" for i in range(len(ev)))+f"amix=inputs={len(ev)}:normalize=0,apad=whole_dur=55.1[o]")
subprocess.run(["ffmpeg","-v","error","-y",*inp,"-filter_complex",";".join(flt),"-map","[o]","-t","55.1","sfx_track.wav"],check=True)
