import numpy as np,soundfile as sf
SR=44100;D=56.44;N=int(SR*D)+SR;fx=np.zeros(N);rng=np.random.default_rng(5)
from scipy.signal import butter,sosfilt
def bp(x,lo,hi):return sosfilt(butter(2,[lo,hi],btype='band',fs=SR,output='sos'),x)
def whoosh(d=.45):
    n=int(SR*d);tt=np.arange(n)/n;x=rng.normal(0,1,n)
    lo=bp(x,300,1500);hi=bp(x,1500,7000);env=np.sin(np.pi*tt)**2
    y=(lo*(1-tt)+hi*tt)*env;return y/np.abs(y).max()
def boom():
    n=int(SR*1.3);tt=np.arange(n)/SR;f=60*np.exp(-tt*2)+36;y=np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-tt*3.2)
    y+=bp(rng.normal(0,1,n),80,600)*np.exp(-tt*30)*.3;return y/np.abs(y).max()
exec(open('mclick.py').read().split('SR=44100')[1].split('\n',1)[1])
def add(s,t,g):i=int(max(0,t)*SR);fx[i:i+len(s)]+=s[:N-i]*g
for a in [1.05,17.6,24.6,28.9,31.7,37.2,51.6]: add(whoosh(),a-.3,.33)
for a in [7.04,15.76,50.08]: add(boom(),a,.55)
add(mouse_click(),50.08,.35)
sf.write('sfx.wav',np.stack([fx,fx],1),SR);print('ok')
