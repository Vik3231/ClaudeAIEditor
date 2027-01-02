import numpy as np,soundfile as sf
exec(open('mclick.py').read())
D=56.44;fx=np.zeros(int(SR*D)+SR)
def add(c,t,v):
    i=int(t*SR);fx[i:i+len(c)]+=c[:len(fx)-i]*v
C=mouse_click()
S=[0.9,14.9,24.6,28.88,31.68,37.2,51.5];E=[4.4,19.2,28.8,36.95,40.5,55.4]
for a in S: add(C,a,.6)
for b in E: add(C,b,.35)
G=[1.0,3.25,3.45,6.2,6.45,7.04,9.3,9.45,9.67,12.35,15.6,15.95,17.6,19.36,20.56,20.95,22.16,22.5,25.0,25.35,27.2,29.9,31.12,31.22,31.6,32.64,33.4,33.6,34.4,37.35,43.85,44.2,44.64,46.16,48.4,50.08,51.7,53.3]+[37.6+i*.25 for i in range(11)]
for a in G: add(C,a,.45)
fx=fx/np.abs(fx).max()*.5;sf.write('clicks.wav',np.stack([fx,fx],1),SR);print('ok')
