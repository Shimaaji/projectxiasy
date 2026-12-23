from paths import *
from angle_list import VIEWS
import numpy as np,cv2
from PIL import Image
from hashlib import sha256
def get(p):
 return cv2.imdecode(np.fromfile(p,'u1'),cv2.IMREAD_COLOR)
def qa():
 res={}
 for label,base in [('G',PIC)]:
  for k,(_,__,___,sz) in VIEWS.items():
   imgs=[];hashes=set();pads=[];areas=[]
   for deg in range(0,360,5):
    p=base/'转面'/k/('%03d.webp'%deg)
    im=get(p);hashes.add(sha256(p.read_bytes()).digest());h,w=im.shape[:2]
    assert (w,h)==sz and im.std()>23
    bgr=cv2.absdiff(im,tuple(im[0,0].tolist())+(0,))
    m=np.max(bgr,axis=2)>54
    ys,xs=np.nonzero(m);pads.append([int(v) for v in [xs.min(),ys.min(),w-1-xs.max(),h-1-ys.max()]])
    areas.append(len(xs))
    imgs.append(cv2.resize(im,(192,192),interpolation=cv2.INTER_AREA))
   frame_delta=np.mean(np.abs(np.diff(np.stack(imgs+[imgs[0]]).astype('i2'),axis=0)),axis=(1,2,3))
   min_margins=np.min(pads,axis=0).tolist()
   assert len(hashes)==72 and min(areas)>50000
   if k!='面容':assert min(min_margins)>0,min_margins
   else:assert min_margins[1]>0,min_margins
   res[label+' '+k]=dict(frames=len(imgs),differentSHA=len(hashes),dimension=sz,minMargins=min_margins,foreground=[min(areas),max(areas)],max_change=round(float(frame_delta.max()),3),max_change_from_degree=int(frame_delta.argmax())*5)
   print(label,k,min_margins,res[label+' '+k]['max_change_from_degree'],flush=True)
 writej(D/'10_转面复验.json',dict(note='Each viewpoint was decoded, measured and compared with its neighbours. Face images include neck and hair extending through the frame at the bottom. Manual spot checks on key views.',data=res))
if __name__=='__main__':qa()