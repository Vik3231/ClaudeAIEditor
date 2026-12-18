import os,numpy as np
from PIL import Image, ImageFilter
from rembg import remove,new_session
s=new_session("u2net")
R=[(0,7.7),(14.3,19.5),(19.5,22.4),(22.1,25.1),(25.8,35.5),(37.1,42.5),(49.3,55.2)]
need=sorted({n for a,b in R for n in range(max(1,int(a*30)),min(1652,int(b*30))+1)})
white=Image.new("L",(720,1282),255)
for n in range(1,1653):
  if n not in need: white.save(f"mask/{n:05d}.png")
prev=None;last=None
for n in need:
  m=np.asarray(remove(Image.open(f"src/{n:05d}.jpg"),session=s,only_mask=True),dtype=np.float32)
  if prev is not None and last==n-1: m=0.75*m+0.25*prev
  prev=m;last=n
  Image.fromarray(m.clip(0,255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1)).save(f"mask/{n:05d}.png")
  print(n,flush=True)
