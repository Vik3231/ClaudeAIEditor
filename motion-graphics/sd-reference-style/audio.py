import numpy as np, soundfile as sf
exec(open('../g/audio.py').read().split('C=click()')[0].replace('D=41.8','D=53.74'))
C=click()
for b in [9.75,14.1,19.32,23.0,33.5,42.4]: add(swoosh(.24),b-.14,.55)
for a in [3.9,23.25,28.95,49.3,43.6,9.85,19.42,33.55,35.4]: add(swoosh(.2,up=True),a-.05,.38)
TT=[4.85,6.4,7.9,12.06,14.22,15.74,17.5,25.18,26.46,32.3,35.42,38.38,40.8,43.66,45.82,50.0,51.66]
for a in TT: add(swoosh(.16,up=True),a-.08,.28); add(C,a+.07,.2)
for i in range(8): add(C,10.3+i*.18,.28)
for a in [11.0,34.0,34.55,36.95,47.35,.75,27.6]: add(C,a,.45)
for i in range(7): add(C,19.9+i*.14,.2)
add(C,53.15,.6)
for i in range(25): add(key(),52.55+i*.018,.18)
fx=fx/np.abs(fx).max()*.5
sf.write('sfx.wav',np.stack([fx,fx],1),SR); print('ok')
