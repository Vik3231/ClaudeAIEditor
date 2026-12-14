import numpy as np, soundfile as sf, json
from scipy.signal import butter, sosfilt
SR=44100; D=41.8; N=int(SR*D)
rng=np.random.default_rng(7)
def bp(x,lo,hi): return sosfilt(butter(2,[lo,hi],btype='band',fs=SR,output='sos'),x)
def hp(x,f): return sosfilt(butter(2,f,btype='high',fs=SR,output='sos'),x)
def lpf(x,f): return sosfilt(butter(2,f,btype='low',fs=SR,output='sos'),x)
fx=np.zeros(N)
def add(sig,at,g=1.0):
    i=int(max(0,at)*SR); n=min(len(sig),N-i)
    if n>0: fx[i:i+n]+=sig[:n]*g
def tt(d): return np.arange(int(SR*d))/SR
def click():
    t=tt(.04); a=np.sin(2*np.pi*3200*t)*np.exp(-t*220); b=hp(rng.normal(0,1,len(t)),3000)*np.exp(-t*300)*.5
    c=np.concatenate([a+b,np.zeros(int(SR*.012)),(a+b)*.5]); return c/np.abs(c).max()
def swoosh(d=.22,up=False):
    t=tt(d); n=rng.normal(0,1,len(t)); hi=bp(n,3500,12000); mid=bp(n,1200,4000); lo=bp(n,300,1200)
    p=t/d; p=p if up else 1-p
    out=lo*np.clip(1-2*p,0,1)+mid*(1-abs(2*p-1))+hi*np.clip(2*p-1,0,1)
    env=np.sin(np.pi*np.clip(t/d,0,1))**1.5*(1-.6*(t/d)); out=out*env; return out/np.abs(out).max()
def impact():
    t=tt(.6); f=80*np.exp(-t*8)+42; s=np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-t*6); n=lpf(rng.normal(0,1,len(t)),2500)*np.exp(-t*25)*.6
    y=s+n; return y/np.abs(y).max()
def cash():
    t=tt(1.0); bell=sum(np.sin(2*np.pi*f*t)*np.exp(-t*k) for f,k in [(2093,4),(2637,5),(3136,6)]); dr=hp(rng.normal(0,1,int(SR*.08)),2000)*np.exp(-tt(.08)*40)
    y=bell/3; y[:len(dr)]+=dr*.8; y2=np.zeros(len(y)); y2[int(SR*.07):]=y[:len(y)-int(SR*.07)]; y=y*0+y2; y[:len(dr)]+=dr; return y/np.abs(y).max()
def chime():
    out=np.zeros(int(SR*1.2))
    for i,f in enumerate([1318.5,1046.5,1568]):
        t=tt(.6); s=(np.sin(2*np.pi*f*t)+.3*np.sin(2*np.pi*2*f*t))*np.exp(-t*7); a=int(i*.13*SR); out[a:a+len(s)]+=s
    return out/np.abs(out).max()
def glitch(d=.22):
    t=tt(d); sq=np.sign(np.sin(2*np.pi*(120+80*np.floor(t*40%3))*t)); n=rng.normal(0,1,len(t)); y=(sq*.6+n*.4)*(np.floor(t*60)%2)
    return bp(y,300,6000)*.9
def riser(d=1.0):
    t=tt(d); f=200+1800*(t/d)**2; s=np.sin(2*np.pi*np.cumsum(f)/SR)*.5+hp(rng.normal(0,1,len(t)),1500)*.4*(t/d); return s*(t/d)**1.5
def popper():
    t=tt(.3); y=hp(rng.normal(0,1,len(t)),800)*np.exp(-t*18); return y/np.abs(y).max()

def recv():
    out=np.zeros(int(SR*.5))
    for i,f in enumerate([1568,2093]):
        t=tt(.3); s=np.sin(2*np.pi*f*t)*np.exp(-t*14); a=int(i*.09*SR); out[a:a+len(s)]+=s
    return out/np.abs(out).max()
def sent():
    t=tt(.22); f=500+1800*(t/.22)**1.5; s=np.sin(2*np.pi*np.cumsum(f)/SR)*np.sin(np.pi*t/.22); return s/np.abs(s).max()
def key():
    t=tt(.03); return hp(rng.normal(0,1,len(t)),2500)*np.exp(-t*250)
C=click()
BOUNDS=[11.15,17.35,21.95,30.2]
for b in BOUNDS: add(swoosh(.24),b-.14,.6)
for a in [11.25,22.6,26.95,31.44,37.04,37.2]: add(swoosh(.2,up=True),a-.05,.4)
for a in [7.7,28.2,32.65,17.25]: add(swoosh(.18),a,.25)
TT=[2.24,7.84,9.2,15.44,19.36,20.16,19.4,21.28,22.0,33.04,34.08,35.28,37.04,38.56,39.6,40.96]
for a in TT: add(swoosh(.16,up=True),a-.08,.3); add(C,a+.07,.22)
for i in range(10): add(C,.1+i*.15,.3); add(C,37.3+i*.08,.25)
for a in [23.2,23.92,25.84,26.72,28.08,29.12,14.2,31.76,30.3,10.1]: add(C,a,.45)
add(C,29.8,.6); add(C,41.5,.6)
for i in range(17): add(key(),27.0+i*.04,.25)
for i in range(28): add(key(),41.0+i*.014,.18)
add(recv(),18.15,.35); add(sent(),18.95,.35)
add(chime(),14.5,.4); add(impact(),13.5,.35); add(swoosh(.25,up=True),12.45,.35)
fx=fx/max(1,np.abs(fx).max()/0.9)
sf.write("sfx.wav",np.stack([fx,fx],1),SR)
print('ok')
