import subprocess
ev=[("whoosh",t-0.2) for t in [8.9,12.05,15.75,17.35,19.75,20.45,28.2,29.4,32.85,38.6]]
ev+=[("pop",t) for t in [2.4,3.9,7.7,10.3,15.93,18.57,19.7,20.75,21.78,24.74,25.94,27.14,28.3,31.0,34.14,35.66,36.38,37.5,40.22,42.45]]
ev+=[("tick",-0.3+i*.12) for i in range(3,10)]+[("tick",39.0+i*.12) for i in range(10)]+[("tick",25.0+i*.06) for i in range(15)]
ev+=[("thud",t) for t in [9.05,18.1,14.6,33.02,34.38]]+[("ding",13.45),("ding",30.3)]
inp=[];flt=[]
for i,(n,t) in enumerate(ev):
  inp+=["-i",f"sfx/{n}.wav"];d=int(max(0,t)*1000);flt.append(f"[{i}]adelay={d}|{d}[a{i}]")
flt.append("".join(f"[a{i}]" for i in range(len(ev)))+f"amix=inputs={len(ev)}:normalize=0,apad=whole_dur=43.2[o]")
subprocess.run(["ffmpeg","-v","error","-y",*inp,"-filter_complex",";".join(flt),"-map","[o]","-t","43.2","sfx_track.wav"],check=True)
