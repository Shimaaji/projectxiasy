"""Standing gesture design, anchored ankle targets and fading detail change."""
from drape_h import *
from inertia_h import solve,SENSORS
def world(seq):
 out={}
 for n in SENSORS:
  a=np.broadcast_to(np.eye(4),(len(seq),4,4)).copy()
  a[:,:3,:3]=[p.M[n] for p in seq];a[:,:3,3]=[p.T[n]*.001 for p in seq]
  out[n]=a
 return out
def with_motion(g,seq,cyc=False):
 A=solve(g.springs,world(seq),30.,cyc)
 return [nudge(g,p,d) for p,d in zip(seq,A)],A
def nudge(g,p,d):
 t=p.copy()
 for (k,data),u in zip(g.springs.items(),d):
  if not (u==0.).all():t.set(k,D=t.D.get(k,np.zeros(3))+1000.*p.M[data['base']].T@u)
 return t
def move_legs(p,hip,delta):
 p.set('hips',hip,np.asarray(delta,float))
 # Maintain knee spacing as the pelvis travels. Select the front solution on each reach circle.
 for side,ank,x0,yaw in [('L',[55.,18.,95.],43.94290587,-8.1),('R',[-58.,50.,95.],-53.87065894,.7)]:
  u='thigh.'+side;v='shin.'+side
  p.set(u);a=p.at(u);c=np.asarray(ank);ell=length(c-a);ax=(c-a)/ell
  l=length(p.b.d(u));h=(l*l-length(p.b.d(v))**2+ell*ell)/(2*ell)
  base=a+ax*h;radius=math.sqrt(max(0.,l*l-h*h))
  i=unit(X-ax*(X@ax));j=unit(np.cross(ax,i))
  t=np.clip((x0+delta[0]*.55-base[0])/max(.00001,i[0]*radius),-.95,.95)
  pole=base+100.*(t*i+math.sqrt(max(0.,1.-t*t))*j)
  p.leg_ik(side,c,pole,rot(Z,yaw))
 return p.sets()
def initial(p,g,x=218,y=-65,z=849,sp=0,ang=0.,spin=12.):
 q=p.copy()
 q.set('spine',euler(.7,-.35,1.5))
 q.set('chest',euler(-.67,1.17,1.64))
 q.set('upper_chest',euler(-.27,-.72,ang+1.56))
 q.set('neck',euler(-.7,.64,.18))
 q.set('head',euler(.14,1.44,4.68))
 q.set('clavicle.L',euler(0,1.1,-.72))
 q.sets()
 low(q,'L',x,y,z,spin);q.sets()
 spread(q,g,.55)
 return q
def data():
 m,b,d,p,g=make();s=corrections(d,p)
 return m,b,d,p,g,s
def detail(d,seq,c,every=1,label='',keys=None,showp=False):
 st=Skin(d,keys);mis=0;total=0
 for i,p in enumerate(seq):
  if i%every>0:continue
  t=bound(st,p,c)
  if label:save_v(st,t,label+str(i))
  r=status(st,t)
  if r or showp:
   j=shape_weights(p);print(i,p.at('hand.L').round().astype(int),p.at('forearm.L').round().astype(int),round(float(j['gather.L']*40),1),r,flush=True)
  if r:mis+=1
  total+=1
 print(mis,'of',total,'problem samples',flush=True)
def outline(d,p,c,g):
 for A in [(221,-65,849,17),(220,-18,844,15),(205,-91,848,-9),(216,-130,878,18),(231,-33,865,24),(220,34,839,-18),(225,66,842,5)]:
  a=initial(p,g,*A[:3],spin=A[3])
  st=Skin(d)
  print(A,'init offsets',a.at('hand.L').round(),a.at('forearm.L').round(),shape_weights(a)['gather.L']*40,status(st,bound(st,a,c)))
 a=initial(p,g)
 seq=[a.mix(p,r)for r in np.linspace(0,1,21)]
 detail(d,seq,c,showp=True)
if __name__=='__main__':
 m,b,d,p,g,c=data();outline(d,p,c,g)
