from meshlib import *
import locks
rows={}
def test(p):
    n,m=p.params['shape'];v=p.v[:n*m].reshape(n,m,3)
    arc=lens(np.diff(v,axis=0))
    # Distribution of lengths around the bend, relative to each rail's mean.
    dt=arc/arc.mean(0,keepdims=True)
    a,b,c,d=p.v[p.q[p.ids==0]].transpose(1,0,2)
    V=np.stack([a,b,c,d],1)
    u=unit(np.roll(V,-1,axis=1)-V)
    angles=np.degrees(np.arccos(np.clip(-np.sum(u*np.roll(u,1,axis=1),axis=2),-1,1)))
    return dict(rings=n,sides=m,steps=np.percentile(dt,[2,5,50,95,98]),min_angle=float(angles.min()),p05_angle=float(np.percentile(angles,5)),area_ratio=float(np.percentile(dt,95)/np.percentile(dt,5)))
for flag in [False,True]:
    locks.GUIDED=flag
    m=Model();locks.tail(m)
    for p in m.parts:
        if p.name.startswith(('05 | 01','05 | 02','05 | 03','05 | 10')):
            rows.setdefault(p.name,{})['rails' if flag else 'base']=test(p)
savejson(C/'03_rail_test.json',rows)
print(json.dumps(rows,default=lambda x:x.tolist(),ensure_ascii=False))
d=json.loads((C/'head_qc.json').read_text('utf8'))
for k,(n,a,b) in d['cross_extents'].items():
 if ('02 |' in k and '03 |' in k) or ('06 |' in k or '耳廓.' in k and '04' in k):print(k,np.array([a,b]).round().astype(int).ravel())