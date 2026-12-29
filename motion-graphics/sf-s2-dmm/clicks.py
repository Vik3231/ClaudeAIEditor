import numpy as np,soundfile as sf
exec(open('../g/audio.py').read().split('C=click()')[0].replace('D=41.8','D=92.12'))
C=click()
for a in [1.0,14.3,21.1,27.5,36.6,45.0,57.5,63.35,75.8,83.0]: add(C,a,.6)
for b in [6.9,18.7,26.8,33.2,41.2,49.6,67.6,82.3,88.6]: add(C,b,.3)
G=[1.2,7.1,7.4,10.55,14.4,28.3,37.3,41.2,47.5,49.6,59.9,63.0,63.44,64.88,66.0,69.6,72.3,76.4,80.0,88.0,89.3]+[16.3+i*.45 for i in range(4)]+[60.9+i*.2 for i in range(6)]
for a in G: add(C,a,.42)
fx=fx/np.abs(fx).max()*.45;sf.write('clicks.wav',np.stack([fx,fx],1),SR);print('ok')
