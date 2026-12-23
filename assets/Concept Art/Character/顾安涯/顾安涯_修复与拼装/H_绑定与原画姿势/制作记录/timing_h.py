"""Timeline design for the chin gesture and a second planted weight transfer."""
from gesture_h import *
from scipy.interpolate import PchipInterpolator
from functools import lru_cache
@lru_cache(None)
def path(seq):return PchipInterpolator(np.asarray(seq).T[0],np.asarray(seq).T[1:].T,axis=0,extrapolate=False)
def motion(t,*keys):
 a=path(keys)(max(keys[0][0],min(keys[-1][0],t)))
 return float(a[0]) if len(a)==1 else a
def gather_fields(p,g):
 a=initial(p,g,x=225.,y=-49,z=851.,spin=9.)
 a.set('upper_arm.R',euler(-.82,4.3,0.)@p.L['upper_arm.R'])
 a.sets()
 fingers(a,'L',[(12,5,12,-4),(11,15,9,5),(15,23,12,2),(19,29,13,-2),(23,33,16,-7)])
 return a.sets()
def tween(a,b,t):return a@rs(a.T@b,t)
def curve_at(i,p,a,g):
 body=motion(i,(1,.06),(14,0.),(44,.62),(70,1.05),(95,1.),(145,1.))
 arm=motion(i,(1,.009),(17,0.),(24,.032),(42,.411),(56,.789),(68,.914),(82,1.),(146,1.))
 wrist=motion(i,(1,.0),(23,.0),(37,.152),(51,.703),(68,.961),(82,1.))
 index=motion(i,(1,.0),(17,.0),(36,.463),(55,.92),(80,1.))
 curl=motion(i,(1,.0),(19,.016),(39,.43),(51,.88),(71,1.))
 head=motion(i,(1,.011),(12,0.),(32,.69),(55,1.1),(73,1.),(134,1.))
 nod=motion(i,(1,.02),(9,-.5),(22,1.67),(40,-1.24),(56,-.29),(71,0.))
 shift,turn,sink=motion(i,(1,18.,3.35,-2.6),(14,22.,5.,-3.1),(21,15.,3.,-5.15),(39,-17.,-4.,-4.),(53,-21.,-5.2,-2.),(76,2.,.36,-.69),(101,0.,0.,0.),(144,0.,0.,0.))
 q=p.copy()
 for k in p.L:
  if k.startswith(('hips','thigh','shin','foot','toe')):continue
  f=body
  if k in ['head','neck']:f=head
  if k.endswith('.L'):
   f=arm if k.startswith(('clavicle','upper_arm','forearm.L')) else wrist if k in ('hand.L','forearm.roll.L') else index if k.startswith('index.') else curl
  q.set(k,tween(a.L.get(k,E),p.L[k],f))
 q.set('head',q.L['head']@euler(nod,-.35*nod,.14*nod))
 q.set('spine',q.L['spine']@euler(0,-.035*shift,-.51*turn))
 move_legs(q,euler(0.,-.45+.018*shift,-.8+turn),[shift,0,-1.05+sink])
 # The main locks open into the illustration's silhouette as the shoulders settle.
 f=motion(i,(1,.28),(23,.26),(57,.87),(83,1.032),(108,1.))
 spread(q,g,f)
 return q.sets()
def clip1(p,g,n=137):
 a=gather_fields(p,g)
 return [curve_at(i,p,a,g) for i in range(1,n+1)]
def floor(seq):
 feet=[f'foot.{q}'for q in SIDE]
 for k in feet:
  diff=np.stack([p.at(k)for p in seq])-seq[-1].at(k)
  print(k,'Δ',bounds(diff).round(3))
def stats(seq,g,A):
 floor(seq)
 for word in ('locks','cascadeL','cascadeR','pleat','jacket'):
  z=length(A[:,[k.startswith(word)for k in g.springs]])*1000
  mx=np.argmax(z.max(1))+1
  print(word,round(z.max(),3),mx,'last',round(z[-1].max(),3))
def test():
 m,b,d,p,g,c=data();n=int(sys.argv[1]);seq=clip1(p,g)
 y,A=with_motion(g,seq)
 stats(seq,g,A);detail(d,y,c,n,label='dur' if 'save'in sys.argv else '',showp='all'in sys.argv)
if __name__=='__main__':test()
