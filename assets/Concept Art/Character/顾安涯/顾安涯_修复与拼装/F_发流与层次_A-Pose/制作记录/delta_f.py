"""Calculate E/F deltas from saved mesh vertices and UV loops."""
from charts_f import *
from final_shape import arcstat
from root_check import root_stats
import sys
def run():
 e,f=load(),load('F')
 assert set(e)==set(f) and len(e)==101
 changed=[];static=[];original_nonhair=[]
 for k,a in f.items():
  b=e[k];assert np.array_equal(a['q'],b['q']) and a['mat']==b['mat'] and list(a['uvs'])==list(b['uvs']),k
  same=np.array_equal(a['v'],b['v'])
  (static if same else changed).append(k)
  if a['mat']!='hair':
   assert same and all(np.array_equal(a['uvs'][t],b['uvs'][t]) for t in a['uvs']),k
   original_nonhair.append(k)
 assert len(original_nonhair)==49
 q0,q1=qstats(e),qstats(f)
 assert not q1['negative_strip'] and q1['primary']['nonpositive']==0
 assert q1['strip_max_arclength_error']<.00001
 raw=root_stats(f,report=False)
 dn={k:v[1]*MM for k,v in raw.items()}
 for side,parent in zip('LR',['22 刘海 07','22 刘海 01 · 分梢A']):
  a='22 贴脸弧.'+side;b='24 鬓角.'+side
  assert raw[a][2]==parent and raw[b][2]==a,(raw[a],raw[b])
 def smooth(m,k):return np.array(arcstat(proj(rings(m[k]))))
 per={k:{'E':smooth(e,k).round(6).tolist(),'F':smooth(f,k).round(6).tolist(),'rootNeighbour':raw[k][2],'rootDistanceMM':round(dn[k],5)} for k in paths(f)}
 crit=np.array([[v['E'][0],v['F'][0]]for v in per.values()])
 summary=dict(fixedMeshes=len(static),movedMeshes=len(changed),nonHairIdenticalPositionIndicesUV=len(original_nonhair),sameConnectivity=len(f),lessVariation=int(np.sum(crit[:,1]<crit[:,0])),medianVariation=np.median(crit,axis=0).round(5).tolist(),maxNearestRootMM=round(max(dn.values()),5))
 print(summary)
 print(q0['primary'],q1['primary'],q1['strip_max_arclength_error'])
 for k in sorted([k for k in per if k.startswith(('24 ','22 贴','23 '))]):print(k,per[k]['rootNeighbour'],per[k]['rootDistanceMM'])
 out=dict(summary=summary,criterion='Resample centres at ~3 mm by cubic spline. Report p95(norm(second difference of segment unit tangents)) x 1000 away from root and tip, p95 angles along edges, p95 centre angles in degrees. Lower first value is smoother locally, not a visual score. Root distance is the minimum over the first ring to any other lock or hair base triangle.',meshSHA=[readj(TMP/('read'+tag+'.json'))['sha256'] for tag in ['E','F']],E=q0,F=q1,curves=per,fixed=static)
 writej(D/'07_发流保存比较.json',out)
if __name__=='__main__':run()
