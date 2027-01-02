import sys,os,numpy as np
from PIL import Image
from rembg import remove,new_session
s=new_session("u2net_human_seg")
fs=sorted(os.listdir('src'));k,K=int(sys.argv[1]),int(sys.argv[2])
for f in fs[k::K]:
  m=remove(Image.open('src/'+f),session=s,only_mask=True)
  m.save('raw/'+f.replace('.jpg','.png'))
