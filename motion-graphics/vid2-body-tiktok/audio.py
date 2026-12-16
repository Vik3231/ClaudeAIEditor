import numpy as np, soundfile as sf, json
from scipy.signal import butter, sosfilt
SR=44100; D=42.3; N=int(SR*D)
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
def mouse():
    t=tt(.025); a=(hp(rng.normal(0,1,len(t)),2500)*.7+np.sin(2*np.pi*4200*t)*.5+np.sin(2*np.pi*900*t)*.4)*np.exp(-t*380)
    r=a*.45; out=np.concatenate([a,np.zeros(int(SR*.055)),r]); return out/np.abs(out).max()
M=mouse()
SCB=[5.6,13.9,18.9,22.6,28.4,35.1]
for b in SCB: add(swoosh(.3),b-.18,.7)
PZ=[1.84,2.64,4.24,7.52,10.56,15.76,17.12,20.16,21.6,23.44,26.8,30.88,33.84,36.72,39.76]
for p in PZ: add(swoosh(.16,up=True),p-.12,.28)
TT=[1.3,2.62,5.9,14.0,17.0,19.36,20.7,26.3,35.25]
for a in TT: add(M,a,.55)
for a in [1.84,7.5,10.4,10.56,15.76,22.7,23.44,30.7,33.7,37.15,40.5]: add(M,a,.5)
add(M,39.72,.9)
for s,e in [(12.9,13.9),(18.1,18.9),(27.5,28.4),(34.2,35.1)]: add(riser(e-s),s,.55)
for a in [14.0,19.36,28.4,30.88,33.84]: add(impact(),a,.45)
add(glitch(.3),14.0,.35); add(glitch(.25),15.76,.3)
add(cash(),30.95,.3); add(cash(),33.9,.3)
fx=fx/max(1,np.abs(fx).max()/0.9)
sf.write("sfx.wav",np.stack([fx,fx],1),SR)
print('ok')
