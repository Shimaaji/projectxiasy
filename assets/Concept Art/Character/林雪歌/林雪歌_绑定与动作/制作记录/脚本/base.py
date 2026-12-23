from pathlib import Path
import sys,math,numpy as np,json,os,time,hashlib
from collections import defaultdict,Counter
W=Path(__file__).resolve().parents[1];O=W.parent;L=O.parent
A=Path(os.environ.get('LXG_AUDIT',W/'验收'));C=W/'检查';T=O/'贴图';P=O/'预览'
D=Path(os.environ.get('LXG_RIG_CACHE',W/'重建数据'))
V=L/'林雪歌_模型修复';B=V/'林雪歌_四边面精修.blend';U=L/'林雪歌_Tripo直出';R=L.parent/'基础校服_建模参考'/'林雪歌'
XS=L.parent/'夏拾言（主角）'/'夏拾言_修复与拼装'/'I_服装物理'
MASTER=O/'林雪歌_A-Pose_绑定母版.blend';ANIM=O/'林雪歌_动作检查.blend';STAND=O/'林雪歌_放松站姿.blend';TEST=D/'try.blend'
if 'bpy' not in sys.modules:
    from PIL import Image, ImageDraw,ImageFont,ImageOps
def unit(x):
    x=np.array(x,dtype=float)
    return x/np.maximum(1e-12,np.linalg.norm(x,axis=-1,keepdims=True))
def mix(a,b,t):return np.array(a)+(np.array(b)-a)*t
def sat(x):return np.clip(x,0.,1.)
def ease(a,b,x):
    f=sat((x-a)/(b-a));return f*f*(3.-2.*f)
def slen(x):return np.linalg.norm(x,axis=-1)
def savejson(path,data):
    Path(path).write_text(json.dumps(data,indent=1,ensure_ascii=False,default=lambda x:x.tolist() if hasattr(x,'tolist') else str(x)),'utf8')
def js(path):return json.loads(Path(path).read_text('utf-8-sig'))
def doc(name):return js(C/(name+'.json'))
def sha(p):
    with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def grid(ims,cols=2,bg=(247,248,245),gap=3):
    w,h=np.max([im.size for im in ims],axis=0); out=Image.new('RGB',((w+gap)*cols-gap,(h+gap)*math.ceil(len(ims)/cols)-gap),bg)
    for i,im in enumerate(ims):out.paste(im,(int((w+gap)*(i%cols)),int((h+gap)*(i//cols))))
    return out
def mesh(k):
    y=next(x for x in spec if x['name'].startswith(k)) if isinstance(k,str) else spec[k]
    return y
spec=js(W/'重建数据'/'package_main.json')

def tris(q):
    return q.copy() if q.shape[1]==3 else np.concatenate((q[:,[0,1,2]],q[:,[0,2,3]]))
def norm(v,f):
    n=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]])
    k=f.ravel()
    return unit(np.stack([np.bincount(k,z.repeat(3),minlength=len(v)) for z in n.T],-1)).astype('f')
def view(az=0,el=0):
    t,b=np.deg2rad([az,el])
    return np.array([[np.cos(t),np.sin(t),0],[-np.sin(t)*np.sin(b),np.cos(t)*np.sin(b),np.cos(b)],[np.sin(t)*np.cos(b),-np.cos(t)*np.cos(b),np.sin(b)]])
def raw(key):
    d=dict(np.load(D/(key+'.npz')));r={k[2:]:v for k,v in d.items()}
    v=r['v'][:,[1,0,2]].copy();v[:,1]*=-1
    if key=='high':v[:,2]+=.500016
    r['v']=v
    return r
def oldpreview():
    sys.path.insert(1,str(V/'制作记录'/'脚本'));from render import Preview
    return Preview
def posed():
    file=np.load(V/'制作记录'/'缓存'/'package_main.npz')
    return {r['id']:tuple(file[str(r['id'])+'_'+name] for name in ('V','Q','uvUVMap'))for r in spec}
