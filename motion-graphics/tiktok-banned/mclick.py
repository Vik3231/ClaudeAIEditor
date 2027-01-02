import numpy as np
from scipy.signal import butter,sosfilt
SR=44100;rng=np.random.default_rng(7)
def bp(x,lo,hi,o=4):return sosfilt(butter(o,[lo,hi],btype='band',fs=SR,output='sos'),x)
def tick(dur,lo,hi,dec,thump,tf):
    n=int(SR*dur);t=np.arange(n)/SR
    x=bp(rng.normal(0,1,n),lo,hi)*np.exp(-t*dec)
    x+=thump*np.sin(2*np.pi*tf*t)*np.exp(-t*600)
    x[:int(SR*.0004)]*=np.linspace(0,1,int(SR*.0004))
    return x/np.abs(x).max()
def mouse_click():
    press=tick(.03,1800,7000,900,.5,190)
    rel=tick(.025,2500,9000,1100,.3,240)*.45
    gap=np.zeros(int(SR*.065))
    return np.concatenate([press,gap,rel])
