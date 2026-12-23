"""Store actions separately from the final scene. Units match Blender local channels."""
from clearance_h import *
from packet_h import meta
def expression_at(which,n):
 # Original illustration controls are reached at the end of the gesture.
 if which==1:
  return dict(轻眨眼=motion(n,(1,.045),(14,.065),(17,.32),(19,1.),(20,1.),(22,.51),(27,0.),(39,.0),(61,.058),(71,.021),(81,.0),(108,.0),(137,.0)),
      笑意=motion(n,(1,.14),(19,.10),(36,.31),(70,.54),(78,.62),(96,1.),(137,1.)),
      微露齿=motion(n,(1,.0),(68,0.),(78,.162),(94,1.),(137,1.)),
      眉梢=motion(n,(1,.26),(20,.14),(32,.43),(61,.55),(75,.76),(88,1.),(137,1.)))
 return dict(轻眨眼=motion(n,(1,.0),(45,0.),(52,.088),(55,.96),(56,1.),(59,.26),(61,.036),(64,0.),(145,.0)),
    笑意=motion(n,(1,.72),(36,.87),(53,.52),(79,.98),(109,.72),(145,.72)),
    微露齿=motion(n,(1,.24),(32,.58),(52,.0),(69,.6),(82,.92),(118,.24),(145,.24)),
    眉梢=motion(n,(1,.77),(38,1.),(55,.49),(79,.9),(109,.77),(145,.77)))
def action_packet(i,seq,b,grid):
 Q=[p.angles()for p in seq];U=[p.locations()for p in seq];expression=[expression_at(i,f+1)for f in range(len(seq))]
 qkeys=[k for k in b.names if k not in grid.springs]
 lkeys=['root','hips']+list(grid.springs)
 q=np.array([[e.get(k,[1.,0.,0.,0.])for k in qkeys]for e in Q])
 for j in range(1,len(q)):
  flip=np.sum(q[j-1]*q[j],axis=1)<0;q[j,flip]*=-1.
 t=np.array([[e.get(k,[0.,0.,0.])for k in lkeys]for e in U])
 expr=np.array([list(e.values())for e in expression])
 ans=solve(grid.springs,world(seq),30.,i==2)
 np.savez(TMP/f'act{i}.npz',qkeys=qkeys,lkeys=lkeys,q=q,t=t,expressions=list(expression[0]),exp=expr,answer=ans)
 print(i,'samples',len(seq),'cycle q,t end difference',abs(q[0]-q[-1]).max(),abs(t[0]-t[-1]).max())
 if i==2:assert max(abs(q[0]-q[-1]).max(),abs(t[0]-t[-1]).max(),abs(expr[0]-expr[-1]).max())<.000001
def record():
 m,b,d,p,g,c=data()
 c=corrections(d,p,True)
 meta(m,b,d,p,g,c)
 save_f(b,d)
 for i,a in enumerate([clip1(p,g),clip2(b,g)],1):action_packet(i,a,b,g)
if __name__=='__main__':record()
