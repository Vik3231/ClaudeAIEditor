import numpy as np,soundfile as sf,sys,json
from scipy.signal import butter,sosfilt
SR=44100;D=float(sys.argv[1]);out=sys.argv[2];pops=json.loads(sys.argv[3]) if len(sys.argv)>3 else []
N=int(SR*D);t=np.arange(N)/SR;m=np.zeros(N)
def note(f,at,dur,g):
  n=int(dur*SR);tt=np.arange(n)/SR;env=np.exp(-tt*2.2)*np.minimum(1,tt/0.01)
  s=(np.sin(2*np.pi*f*tt)+.35*np.sin(4*np.pi*f*tt)+.1*np.sin(6*np.pi*f*tt))*env*g
  i=int(at*SR);j=min(N,i+n)
  if j>i: m[i:j]+=s[:j-i]
def pad(fs,at,dur,g):
  n=int(dur*SR);tt=np.arange(n)/SR;env=np.minimum(1,tt/0.8)*np.minimum(1,(dur-tt)/0.8)
  s=sum(np.sin(2*np.pi*f*tt+k)for k,f in enumerate(fs))*env*g/len(fs)
  i=int(at*SR);j=min(N,i+n)
  if j>i: m[i:j]+=s[:j-i]
# C  G  Am F  at 70 bpm, 2 bars-ish each (3.43s)
ch=[[261.6,329.6,392.0],[196.0,246.9,293.7],[220.0,261.6,329.6],[174.6,220.0,261.6]]
bass=[130.8,98.0,110.0,87.3];L=60/70*4
k=0;at=0
while at<D:
  c=ch[k%4];pad([f/2 for f in c]+[bass[k%4]],at,L+0.6,.10)
  for b in range(8):
    note(c[(b*2+(b//4))%3]*(2 if b%4==2 else 1),at+b*L/8,1.2,.06)
  k+=1;at+=L
m=sosfilt(butter(2,4500,btype='low',fs=SR,output='sos'),m)
fade=np.minimum(1,np.minimum(t/1.0,(D-t)/1.5));m*=fade
# soft pop for card entrances
for p in pops:
  n=int(.12*SR);tt=np.arange(n)/SR;s=np.sin(2*np.pi*(900-3000*tt)*tt)*np.exp(-tt*40)*.10
  i=int(p*SR);j=min(N,i+n);m[i:j]+=s[:j-i]
sf.write(out,np.stack([m,m],1),SR);print('ok',np.abs(m).max())
