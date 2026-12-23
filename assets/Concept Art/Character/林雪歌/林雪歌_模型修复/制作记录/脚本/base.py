from pathlib import Path
import json,numpy as np,sys,math
from PIL import Image,ImageDraw,ImageFont
W=Path(__file__).resolve().parents[1]
D=W/'缓存'
C=W/'检查'
O=W.parent; T=O/'贴图'
L=O.parent
R=L.parent/'基础校服_建模参考'/'林雪歌'
def load(s,ids=None):
    f=np.load(D/(('low_' if s.islower() else 'high_')+s.lower()+'.npz'))
    keys=sorted([int(k[1:-1]) for k in f if k.endswith('v')])
    g={}
    for i in (keys if ids is None else ids):
        k=s+str(i)
        v=f[k+'v'][:,[1,0,2]].copy()
        v[:,1]*=-1
        g[i]=(v,f[k+'f'],f.get(k+'u'))
    return g
def unit(a,axis=-1):
    return a/np.maximum(np.linalg.norm(a,axis=axis,keepdims=True),1.e-14)
def norm(v,f):
    n=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]])
    k=f.ravel()
    return unit(np.stack([np.bincount(k,z.repeat(3),minlength=len(v)) for z in n.T],-1)).astype('f')
def view(az=0,el=0):
    t,b=np.deg2rad([az,el])
    return np.array([[np.cos(t),np.sin(t),0],[-np.sin(t)*np.sin(b),np.cos(t)*np.sin(b),np.cos(b)],[np.sin(t)*np.cos(b),-np.cos(t)*np.cos(b),np.sin(b)]])
def grid(ims,cols=2,bg=(255,255,255),gap=0):
    w,h=np.max([im.size for im in ims],axis=0)
    out=Image.new('RGB',((w+gap)*cols-gap,(h+gap)*math.ceil(len(ims)/cols)-gap),bg)
    for i,im in enumerate(ims):out.paste(im,((i%cols)*(w+gap),(i//cols)*(h+gap)))
    return out
def listing(store):
    for k,(v,f,u) in store.items():
        print(k,len(v),len(f),np.round([v.min(0),v.max(0)],4).tolist())
def cvfont(px,b=False):
    return ImageFont.truetype('C:/Windows/Fonts/msyh'+('bd' if b else '')+'.ttc',px)
def title(im,txt,size=24):
    im=im.copy()
    d=ImageDraw.Draw(im)
    d.text((8,4),str(txt),(38,52,62),font=cvfont(size,True),stroke_width=2,stroke_fill=(245,245,240))
    return im
def btex(i):
    return Image.open(next((D/'body').rglob('*_part_'+str(i)+'_basecolor.png'))).convert('RGB')
def ctex(i=2):
    return Image.open(next((D/'costume').rglob('*_basecolor.jpg'))).convert('RGB')
def bodyref(group,side='正面'):
    return Image.open(next(R.glob(str(group).zfill(2)+'_*/*_'+side+'.png'))).convert('RGB')
def tris(q):
    return q.copy() if q.shape[1]==3 else np.concatenate([q[:,[0,1,2]],q[:,[0,2,3]]])
def cat(g,which=None):
    v=[];f=[];n=0
    for i in g if which is None else which:
        a,b=g[i][:2]; v.append(a);f.append(tris(b)+n);n+=len(a)
    return np.vstack(v),np.vstack(f)
def savejson(p,d):
    Path(p).write_text(json.dumps(d,ensure_ascii=False,indent=1,default=lambda x:x.tolist() if hasattr(x,'tolist') else str(x)),'utf8')
