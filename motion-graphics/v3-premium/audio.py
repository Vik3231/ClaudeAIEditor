import numpy as np, soundfile as sf
SR=44100; D=55.2; N=int(SR*D); t=np.arange(N)/SR
rng=np.random.default_rng(3)
def hz(m): return 440*2**((m-69)/12)
def lp(x,a): # one-pole lowpass
    y=np.empty_like(x); s=0.
    for i in range(0,len(x)): s+=a*(x[i]-s); y[i]=s
    return y
# ---------- pad
chords=[[45,52,55,59,60],[41,48,52,57,64],[48,52,55,59,64],[43,50,52,59,62]]
pad=np.zeros(N); L=4.0
for k in range(int(D/L)+2):
    c=chords[k%4]; s0=k*L-0.8; seg=(t>=s0)&(t<s0+L+1.6); tt=t[seg]-s0
    env=np.clip(tt/1.2,0,1)*np.clip((L+1.6-tt)/1.4,0,1)
    for m in c:
        f=hz(m)
        for det in (-0.12,0,0.11):
            pad[seg]+=np.sin(2*np.pi*f*(1+det/100)*tt+rng.random()*6)*env*(0.5 if m<48 else 0.35)
pad=pad/np.abs(pad).max()
# gentle tremolo
pad*=0.85+0.15*np.sin(2*np.pi*0.25*t)
# sparkle plucks
sp=np.zeros(N)
for k in range(int(D/0.5)):
    if rng.random()<0.55:
        c=chords[int(k*0.5/L)%4]; m=rng.choice(c)+24+12*(rng.random()<.3); s0=k*0.5; n=int(SR*1.2); i0=int(s0*SR)
        if i0+n<N:
            tt=np.arange(n)/SR; sp[i0:i0+n]+=np.sin(2*np.pi*hz(m)*tt)*np.exp(-tt*4)*0.25
music=pad*0.8+sp
music=music/np.abs(music).max()*0.5
sf.write("music.wav",np.stack([music,music],1),SR)
# ---------- sfx
fx=np.zeros(N)
def add(sig,at,g=1.0):
    i=int(max(0,at)*SR); n=min(len(sig),N-i); fx[i:i+n]+=sig[:n]*g
def whoosh(d=0.7):
    n=int(SR*d); x=rng.normal(0,1,n); x=lp(x,0.08); tt=np.arange(n)/n; env=np.sin(np.pi*tt)**2
    return x*env/np.abs(x).max()
def shimmer():
    n=int(SR*1.6); tt=np.arange(n)/SR; s=sum(np.sin(2*np.pi*f*tt+i)*np.exp(-tt*(2.5+i*.3)) for i,f in enumerate([1760,2217,2637,3520,4186]))
    return s*np.clip(tt/0.02,0,1)/5
def click():
    n=int(SR*0.05); tt=np.arange(n)/SR; return np.sin(2*np.pi*2400*tt)*np.exp(-tt*120)
def boom():
    n=int(SR*1.4); tt=np.arange(n)/SR; f=55*np.exp(-tt*1.5)+38; return np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-tt*2.8)
def riser(d=1.1):
    n=int(SR*d); tt=np.arange(n)/SR; x=rng.normal(0,1,n); a=np.linspace(0.01,0.25,n); y=np.empty(n); s=0.
    for i in range(n): s+=a[i]*(x[i]-s); y[i]=s
    return y/np.abs(y).max()*(tt/d)**2
W=whoosh()
for w in [7.4,14.0,16.05,19.48,22.18,25.85,35.18,37.28,42.18,49.45]: add(W,w-0.45,0.35)
S=shimmer()
for a in [0.15,10.15,24.9,39.0,42.7,44.5,54.15]: add(S,a,0.22)
C=click()
for i in range(10): add(C,0.15+i*.13,0.18); add(C,49.95+i*.09,0.18)
for a in [27.2,30.88,32.16,33.76,45.62,46.58,47.86,14.55,20.3]: add(C,a,0.3)
for i in range(17): add(C,31.15+i*0.053,0.12)
add(riser(),36.3,0.3); add(boom(),37.45,0.55); add(boom(),40.3,0.4)
sf.write("sfx.wav",np.stack([fx,fx],1),SR)
print("ok",np.abs(fx).max())
