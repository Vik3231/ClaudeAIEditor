import numpy as np,soundfile as sf
exec(open('mclick.py').read())
D=56.44;fx=np.zeros(int(SR*D)+SR)
def add(c,t,v):
    i=int(t*SR);fx[i:i+len(c)]+=c[:len(fx)-i]*v
C=mouse_click()
S=[0.9,14.9,24.6,28.88,31.68,37.2,51.5];E=[4.4,19.2,28.8,36.95,40.5,55.4]
for a in S: add(C,a,.6)
G=[6.2,7.04,19.36,43.85,50.08]
for a in G: add(C,a,.45)
fx=fx/np.abs(fx).max()*.5;sf.write('clicks.wav',np.stack([fx,fx],1),SR);print('ok')
