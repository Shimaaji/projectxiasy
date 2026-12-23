"""Measure material widths from evaluated skirt vertices, once per row and per crease.
Lengths are three-dimensional polylines. The secondary SVG view is their tangential/normal projection only.
"""
from fold_j import *
from catalog_j import KEYS,NFR,stage
import csv
import numpy as np
N={**NFR,'run':21}
FOCUS={'hop':45,'leap':39,'side':49,'repeat':63,'sit':78,'run':7}
def track(X,j,n):
 v=bundle(X)
 a,b,M=frame(v)
 aa=coord(shape(v)-a,M)[:,j,n]
 g=geom(v)
 traces=[]
 for i,p in enumerate(aa):
  traces.append(dict(points=p[:,:2].round(3).tolist(),**{k:round(float(g[k][i,j,n]),4)for k in ['exterior','length','gap','span','depth']}))
 return traces
def percentiles(a):
 x=(np.asarray(a)-1.)*100.
 return np.percentile(x,[0.,2.,50.,98.,100.]).round(5).tolist()
def values(rest,u,V,V0):
 def vert(v):return length(np.diff(bundle(v)[:,11:],axis=1))
 d=vert(V);d0=vert(V0)
 return dict(leaf=percentiles(u['exterior'][:,11:]/rest['exterior'][:,11:]),
             whole=percentiles(u['length'][:,11:]/rest['length'][:,11:]),
             vertical=percentiles(d.sum(1)/d0.sum(1)),
             local_vertical=percentiles(d/d0),
             edge=percentiles(u['h'][:,11:,:,:10]/rest['h'][:,11:,:,:10]),
             all_edges=percentiles(u['h']/rest['h']))
def measure(kind):
 z=np.load(ROOT/('ab_'+kind+'.npz'))
 V0=load0();A=geom(V0);v=z['a'].astype('d');w=z['b'].astype('d')
 B,C=geom(v),geom(w)
 i=FOCUS[kind]-1
 j,n=12,14 if kind=='run'else 3
 idx=(i,j,n)
 raw=B['exterior'][:,11:]/A['exterior'][:,11:]
 high=np.unravel_index(raw.argmax(),raw.shape)
 it,r,k=map(int,high);r+=11
 rows=[track(o,j,n)for o in (V0,v,w)]
 traces=dict(frame=i+1,row=j,pleat=n+1,rest=rows[0][0],raw=rows[1],opened=rows[2])
 err=np.abs(C['span'][:,11:]-B['span'][:,11:]).max()
 totals=dict(n=len(v),peak_at=[it+1,r,k+1],span_error_mm=float(err),
             off=values(A,B,v,V0),on=values(A,C,w,V0))
 # Verify the sampled vertices against an independent numerical implementation.
 T=Table(V0)
 keep=[]
 for lo in range(0,len(v),15):
  a,b=v[lo:lo+15],w[lo:lo+15]
  keep.append(float(length(T.open(a)-b).max()))
 totals['solver_mm']=max(keep)
 assert err<.002 and max(keep)<.006,(kind,err,max(keep))
 print(kind,'peak raw',totals['peak_at'],'leaf max % off/on',totals['off']['leaf'][-1],totals['on']['leaf'][-1],'vertical %',totals['on']['vertical'],'solver',round(max(keep),5),flush=True)
 return dict(summary=totals,strip=traces)
def summaries():
 ledger={k:measure(k)for k in N}
 (ROOT/'fold_metrics.json').write_text(json.dumps(ledger,ensure_ascii=False,separators=(',',':')),encoding='utf-8')
 return ledger
if __name__=='__main__':summaries()