"""Read actual Blender loop triangles over a binary pipe. The character is a disjoint union;
adjacent triangles are skipped, both inter- and intra-part intersections are tested."""
from intersect_h import *
from collections import Counter
import struct
def once(v,f,starts,names):
 p=hits(v,f)
 outcomes=[]
 if len(p):
  group=np.searchsorted(starts,f[p,0],side='right')-1
  rev=group[:,0]>group[:,1];group[rev]=group[rev,::-1];p[rev]=p[rev,::-1]
  for a,b in np.unique(group,axis=0):
   j=np.flatnonzero((group[:,0]==a)&(group[:,1]==b));ff=f[p[j]]
   pos=v[ff].mean((1,2))
   outcomes.append(dict(a=names[a],b=names[b],n=len(pos),xyz_mm=matlit(pos.mean(0)),bounds=matlit(bounds(pos)),faces=(ff[:4]-starts[[a,b]][None,:,None]).tolist()))
 return outcomes
def process(output):
 inp=sys.stdin.buffer
 header=readj(output.parent/(output.stem.split('_node')[0]+'.cfg'))
 cuts0=header['ranges'];names=list(cuts0)
 starts=np.array([k[0]for k in cuts0.values()])
 V=header['nv'];F=header['nf']
 assert V==list(cuts0.values())[-1][1]
 info=[]
 with output.open('w',encoding='utf-8')as fp:
  while True:
   raw=inp.read(8)
   if not raw:break
   t=struct.unpack('d',raw)[0]
   v=np.frombuffer(inp.read(V*12),np.float32).reshape(V,3)*1000.
   f=np.frombuffer(inp.read(F*12),np.int32).reshape(F,3)
   assert np.isfinite(v).all()
   outcome=once(v,f,starts,names)
   if outcome:np.savez(TMP/(output.stem+'_'+str(t)+'.npz'),v=v,f=f)
   rec=dict(frame=t,contacts=outcome)
   fp.write(json.dumps(rec,ensure_ascii=False)+'\n');fp.flush()
if __name__=='__main__':process(Path(sys.argv[-1]))
