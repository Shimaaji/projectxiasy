from pathlib import Path
import os,json,numpy as np,sys,math
from PIL import Image,ImageDraw,ImageFont
W=Path(__file__).resolve().parents[1]
D=Path(os.environ.get('SYQ_CACHE',W/'缓存'))
C=W/'检查'
O=W.parent; T=O/'贴图'; P=O/'预览'
L=O.parent; R=L.parent/'基础校服_建模参考'/'苏月秋'
RAW=L/'苏月秋校服_Tripo直出'
keys=dict(zip('hbkpa',['头部','身体','书包','画夹','颜料盒']))
def tex(s):
    if s=='h':return None
    if s.isupper():return Image.open(D/(s+'high.png')).convert('RGB')
    return Image.open(next((D/'raw').rglob('*'+keys[s]+'*_basecolor.jpg'))).convert('RGB')
def ref(i,side='正面'):
    return Image.open(next(R.glob(str(i).zfill(2)+'_*/*_'+side+'.png'))).convert('RGB')
def raw(s):
    d={k[2:]:a for k,a in np.load(D/(s+'.npz')).items()}
    d['v']=d['v'][:,[1,0,2]].astype(float)
    d['v'][:,1]*=-1
    return d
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
def tris(q):
    return q.copy() if q.shape[1]==3 else np.concatenate([q[:,[0,1,2]],q[:,[0,2,3]]])
def cat(g,which=None):
    v=[];f=[];n=0
    for i in g if which is None else which:
        a,b=g[i][:2]; v.append(a);f.append(tris(b)+n);n+=len(a)
    return np.vstack(v),np.vstack(f)
def savejson(p,d):
    Path(p).write_text(json.dumps(d,ensure_ascii=False,indent=1,default=lambda x:x.tolist() if hasattr(x,'tolist') else str(x)),'utf8')

