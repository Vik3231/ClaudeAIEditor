import sys,numpy as np
from PIL import Image, ImageFilter
from rembg import remove,new_session
s=new_session("u2net_human_seg")
a,b=int(sys.argv[1]),int(sys.argv[2])
import os
for n in range(a,b+1):
  if os.path.exists(f"raw/{n:05d}.png"): continue
  m=np.asarray(remove(Image.open(f"msrc/{n:05d}.jpg"),session=s,only_mask=True),dtype=np.uint8)
  Image.fromarray(m).save(f"mask_raw_{n:05d}.png".replace("mask_raw_","raw/"))
  print(n,flush=True)
