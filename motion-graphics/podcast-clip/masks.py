import sys,os,numpy as np
from PIL import Image
from rembg import remove,new_session
s=new_session("u2net_human_seg")
a,b=int(sys.argv[1]),int(sys.argv[2])
for n in range(a,b):
  if os.path.exists(f"raw/{n:05d}.png"): continue
  m=remove(Image.open(f"msrc/{n:05d}.jpg"),session=s,only_mask=True);m.save(f"raw/{n:05d}.png")
