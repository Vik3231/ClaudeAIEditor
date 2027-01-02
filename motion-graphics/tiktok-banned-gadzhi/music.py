import numpy as np,soundfile as sf
from scipy.signal import butter,sosfilt
SR=44100;D=50.5;N=int(SR*D);t=np.arange(N)/SR;rng=np.random.default_rng(11)
hz=lambda m:440*2**((m-69)/12)
chords=[[45,52,57,60,64],[41,48,53,57,60],[43,50,55,59,62],[40,47,52,55,59]]
pad=np.zeros(N);L=4.0
for k in range(int(D/L)+2):
  c=chords[k%4];s0=k*L-.6;seg=(t>=s0)&(t<s0+L+1.2);tt=t[seg]-s0
  env=np.clip(tt/1.0,0,1)*np.clip((L+1.2-tt)/1.0,0,1)
  for m in c:
    for det in(-.1,.1):pad[seg]+=np.sin(2*np.pi*hz(m)*(1+det/100)*tt+rng.random()*6)*env*(.5 if m<48 else .3)
pad=sosfilt(butter(2,1800,fs=SR,output='sos'),pad);pad/=np.abs(pad).max()
sub=np.zeros(N);beat=60/84
for k in range(int(D/beat)):
  if k%2==0:
    i=int(k*beat*SR);n=int(.5*SR);tt=np.arange(n)/SR;s=np.sin(2*np.pi*(48*np.exp(-tt*3)+38)*tt)*np.exp(-tt*7)
    sub[i:i+n]+=s[:N-i]
pl=np.zeros(N)
for k in range(int(D/(beat/2))):
  if rng.random()<.35:
    c=chords[int(k*beat/2/L)%4];m=rng.choice(c)+24;i=int(k*beat/2*SR);n=int(SR*.9);tt=np.arange(n)/SR
    pl[i:i+n]+=(np.sin(2*np.pi*hz(m)*tt)*np.exp(-tt*5))[:N-i]*.18
mus=pad*.7+sub*.35+pl;mus/=np.abs(mus).max()
fade=np.minimum(1,np.minimum(t/1.0,(D-t)/1.5));mus*=fade*.5
sf.write('music.wav',np.stack([mus,mus],1),SR);print('ok')
