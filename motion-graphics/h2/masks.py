import glob,os,numpy as np
from PIL import Image, ImageFilter
from rembg import remove,new_session
s=new_session("u2net");prev=None
for f in sorted(glob.glob("src/*.jpg")):
  m=np.asarray(remove(Image.open(f),session=s,only_mask=True),dtype=np.float32)
  if prev is not None: m=0.75*m+0.25*prev
  prev=m
  Image.fromarray(m.clip(0,255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1)).save("mask/"+os.path.basename(f).replace("jpg","png"))
  print(f,flush=True)
