import numpy as np,os
from PIL import Image
os.makedirs('mask',exist_ok=True)
prev=None
for n in range(0,1579):
    f=f'raw/{n:05d}.png'
    m=np.asarray(Image.open(f).convert('L')).astype(float)/255
    m=np.clip((m-.15)*1.4,0,1)
    if prev is not None: m=.7*m+.3*prev
    prev=m
    Image.fromarray((m*255).astype(np.uint8)).save(f'mask/{n:05d}.png')
print('masks done')
