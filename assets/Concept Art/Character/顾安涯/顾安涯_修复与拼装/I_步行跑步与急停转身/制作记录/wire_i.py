"""Extract the actual triangle-triangle intersection segments of the H rig for two diagnostic stills."""
from pathlib import Path
import os,sys
W=Path(__file__).resolve().parent
sys.path.insert(0,str(Path(os.environ.get("GU_H",W.parent.parent/"H_绑定与原画姿势"))/"制作记录"))
from intersect_h import *
def sections(tri,ref,tan):
 n=np.cross(ref[:,1]-ref[:,0],ref[:,2]-ref[:,0])
 offset=((tri-ref[:,0:1])*n[:,None]).sum(-1)
 n0=np.roll(offset,-1,axis=1)
 valid=offset*n0<=0.
 u=offset/np.where(abs(offset-n0)>1.e-15,offset-n0,1.)
 p=tri+(np.roll(tri,-1,axis=1)-tri)*u[...,None]
 t=(p*tan[:,None]).sum(-1)
 lo=np.where(valid,t,1.e30).argmin(1)
 hi=np.where(valid,t,-1.e30).argmax(1)
 I=np.arange(len(p))
 return np.stack([p[I,lo],p[I,hi]],1),np.stack([t[I,lo],t[I,hi]],1),valid.sum(1)>1
def wires(k,t,tag):
 d=np.load(TMP/f'wires_{k}{t}.npz')
 v=d['v'].astype('d')*1000.;f=d['f'];starts=d['starts']
 J=hits(v,f);parts=np.searchsorted(starts,f[J,0],side='right')-1
 fl=parts[:,0]>parts[:,1];parts[fl]=parts[fl,::-1];J[fl]=J[fl,::-1]
 if tag=='sleeve':mask=(parts[:,0]==5)&(parts[:,1]>=63)
 else:mask=(parts[:,0]==1)&(parts[:,1]==6)
 pair=J[mask]
 a,b=(v[f[i]] for i in pair.T)
 normal=lambda t:np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0])
 x=np.cross(normal(a),normal(b))
 e=x/(1.e-20+np.linalg.norm(x,axis=-1,keepdims=True))
 A,u,va=sections(a,b,e);B,w,vb=sections(b,a,e)
 choose=np.column_stack([u[:,0]>w[:,0],u[:,1]<w[:,1]])
 X=np.where(choose[:,:,None],A,B)
 valid=va&vb&((X[:,1]-X[:,0])*e).sum(1).__gt__(1.e-5)
 X=X[valid];assert len(X)>len(pair)*.95
 np.save(TMP/f'lines_{k}_{tag}.npy',X/1000.)
 info=dict(clip=k,frame=t,zone=tag,triangle_pairs=len(pair),segments=len(X),sum_length_mm=float(length(X[:,0]-X[:,1]).sum()))
 writej(TMP/f'lines_{k}_{tag}.json',info);print(info,flush=True)
if __name__=='__main__':
 wires('run',15,'sleeve');wires('run',7,'hem')
