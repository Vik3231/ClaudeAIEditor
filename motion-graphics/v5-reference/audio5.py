import numpy as np, soundfile as sf, json
from scipy.signal import butter, sosfilt
SR=44100; D=55.2; N=int(SR*D)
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
BOUNDS=[19.55,22.2,25.8,35.3,37.35,42.2]
for b in BOUNDS: add(swoosh(.24),b-.14,.6)
for a in [7.6,19.6,19.8,26.3,30.95,35.5,37.5,43.86,49.65,49.85]: add(swoosh(.2,up=True),a-.05,.4)
for a in [7.3,9.95,32.55,37.2,45.5]: add(swoosh(.18),a,.25)
TT=[6.08,13.0,22.28,23.4,24.6,26.08,40.32,45.62,46.58,47.86,49.78,51.46,52.66,54.18]
for a in TT: add(swoosh(.16,up=True),a-.08,.3); add(C,a+.07,.22)
for i in range(10): add(C,.1+i*.15,.3); add(C,50.0+i*.08,.25)
for a in [27.2,30.88,32.16,33.76,39.6,44.18,28.4,42.32]: add(C,a,.45)
add(C,33.9,.6); add(C,54.95,.6)
for i in range(17): add(key(),31.2+i*.05,.25)
for i in range(28): add(key(),54.3+i*.021,.18)
add(recv(),10.75,.35); add(recv(),17.85,.35); add(sent(),14.25,.35)
for a in [20.28,20.68,21.16,21.6]: add(recv(),a,.22)
add(chime(),39.15,.4); add(impact(),40.32,.35); add(swoosh(.25,up=True),12.85,.35)
fx=fx/max(1,np.abs(fx).max()/0.9)
sf.write("sfx.wav",np.stack([fx,fx],1),SR)
print('ok')
