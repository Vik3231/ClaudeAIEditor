import numpy as np, soundfile as sf, subprocess, sys
sys.path.insert(0,'.')
SRC="/mnt/user-data/uploads/5872e9af-e03c-4614-8df9-6a420cdbbcee/Stop Paying Insurance Agent Commissions_1080p.mp4"
D=63.16
Z=[(0,1.0),(5.15,1.12),(9.63,1.0),(11.31,1.2),(13.87,1.0),(16.56,1.12),(21.04,1.22),(23.44,1.0),(28.72,1.12),(31.52,1.0),(34.70,1.25),(35.98,1.0),(40.86,1.2),(42.46,1.0),(46.32,1.12),(48.88,1.0),(51.44,1.12),(54.00,1.0),(55.76,1.2),(57.28,1.08),(61.04,1.0)]
FX,FY=560,600
parts=[];labels=[]
for k,(s,z) in enumerate(Z):
    e=Z[k+1][0] if k+1<len(Z) else D
    W=int(round(1080*z/2)*2);H=int(round(1920*z/2)*2)
    x=min(max(0,int(FX*z-FX)),W-1080);y=min(max(0,int(FY*z-FY)),H-1920)
    parts.append(f"[0:v]trim=start={s}:end={e},setpts=PTS-STARTPTS,scale={W}:{H},crop=1080:1920:{x}:{y},setsar=1[s{k}]");labels.append(f"[s{k}]")
fc=";".join(parts)+";"+"".join(labels)+f"concat=n={len(Z)}:v=1:a=0[base];[base][1:v]overlay=0:0:eof_action=pass[v];[0:a]aresample=44100,aformat=channel_layouts=stereo[va];[2:a]volume=1.0[fx];[va][fx]amix=inputs=2:normalize=0:duration=first[a]"
# --- sfx
SR=44100;N=int(SR*D);fx=np.zeros(N);rng=np.random.default_rng(3)
from scipy.signal import butter,sosfilt
def bp(x,lo,hi): return sosfilt(butter(2,[lo,hi],btype='band',fs=SR,output='sos'),x)
def hp(x,f): return sosfilt(butter(2,f,btype='high',fs=SR,output='sos'),x)
def lpf(x,f): return sosfilt(butter(2,f,btype='low',fs=SR,output='sos'),x)
def tt(d): return np.arange(int(SR*d))/SR
def add(sig,at,g):
    i=int(max(0,at)*SR);n=min(len(sig),N-i)
    if n>0: fx[i:i+n]+=sig[:n]*g
def swoosh(d=.25,up=True):
    t=tt(d);n=rng.normal(0,1,len(t));hi=bp(n,3500,12000);mid=bp(n,1200,4000);lo=bp(n,300,1200)
    p=t/d;p=p if up else 1-p
    o=lo*np.clip(1-2*p,0,1)+mid*(1-abs(2*p-1))+hi*np.clip(2*p-1,0,1)
    o*=np.sin(np.pi*np.clip(t/d,0,1))**1.5;return o/np.abs(o).max()
def riser(d=1.2):
    t=tt(d);n=rng.normal(0,1,len(t));p=t/d
    # filtered noise sweep + rising tone, cinematic
    noise=np.zeros(len(t));seg=int(SR*.05)
    for i in range(0,len(t),seg):
        f=400+6000*p[i]**2;noise[i:i+seg]=bp(n[i:i+seg],max(200,f*.6),min(18000,f*1.6))
    f=120+500*p**2;tone=np.sin(2*np.pi*np.cumsum(f)/SR)*.35+np.sin(2*np.pi*np.cumsum(f*2.01)/SR)*.15
    o=(noise*.7+tone)*p**2.2;return o/np.abs(o).max()
def soft_hit():
    t=tt(.9);f=70*np.exp(-t*6)+45;s=np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-t*4.5);n=lpf(rng.normal(0,1,len(t)),1800)*np.exp(-t*18)*.4
    y=s+n;return y/np.abs(y).max()
cuts=[s for s,_ in Z[1:]]
for i,c in enumerate(cuts):
    if c in (35.98,57.28): continue
    add(swoosh(.24 if i%2 else .2,up=True),c-.17,.22 if i%2 else .16)
add(riser(1.15),35.98-1.15,.35);add(soft_hit(),35.98,.45)
add(riser(1.2),57.28-1.2,.32);add(soft_hit(),57.28,.4)
add(swoosh(.3,up=False),60.95,.28)
fx=np.clip(fx,-1,1);sf.write('sfx.wav',np.stack([fx,fx],1),SR)
open('fc.txt','w').write(fc)
