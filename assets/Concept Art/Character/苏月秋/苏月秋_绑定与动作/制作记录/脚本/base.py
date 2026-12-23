from pathlib import Path
import json,os,sys,math,numpy as np
W=Path(__file__).resolve().parents[1];O=W.parent
C=W/'验收';P=O/'预览';D=Path(os.environ.get('SYQA_TMP',W/'重建数据'))
S=O.parent/'苏月秋_修复与拼装';SRC=S/'苏月秋_四边面修复.blend'
def jread(p):return json.loads(p.read_text('utf-8-sig'))
def write(p,a):p.write_text(json.dumps(a,ensure_ascii=False,indent=1,default=lambda x:x.tolist()),'utf8')
def H(x,a=0.,b=1.):
    t=np.clip((x-a)/(b-a),0.,1.)
    return t*t*(3.-2.*t)
def unit(v):
    return v/np.maximum(1.e-15,np.linalg.norm(v,axis=-1,keepdims=True))
def getdata():
    meta={int(k):v for k,v in jread(D/'objects.json').items()}
    with np.load(D/'origin.npz',allow_pickle=False) as f:
        vs,qs,es,ts=[{i:f[str(i)+s] for i in sorted(meta)} for s in ['v','q','e','f']]
    return meta,vs,qs,es,ts
if __name__=='__main__':
    meta,V,Q,E,F=getdata()
    for i,v in V.items():
        if i>93 and i<119 and i!=114:continue
        print(i,meta[i]['name'].replace('试背 · ',''),len(v),*(str(round(a))+'~'+str(round(b)) for a,b in zip(v.min(0),v.max(0))),meta[i]['mods'] if meta[i]['mods'] else '')
    print('META',len(meta),sum(map(len,V.values())))
MASTER=O/'苏月秋_A-Pose_绑定母版.blend';STAND=O/'苏月秋_放松站姿.blend';ANIM=O/'苏月秋_动作检查.blend'
def view(az,up=0.):
    az,up=np.deg2rad([az,up])
    z=np.array([np.sin(az)*np.cos(up),-np.cos(az)*np.cos(up),np.sin(up)])
    x=np.array([np.cos(az),np.sin(az),0.])
    return np.stack((x,np.cross(z,x),z))
def vbuf(a,k,n=3,t='f'):
    v=np.empty((len(a),n),t);a.foreach_get(k,v.ravel());return v
def data_o(sc):return {int(o['SYQ_ID']):o for o in sc.objects if o.get('SYQ_ID')}
