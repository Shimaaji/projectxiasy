"""Sleeve cap and inside bend shaping in bind space. Lengths in mm."""
from direct_h import *
def new_weights(d,protect=.72):
 v=d.m[COAT]['v'];x,y,z=v.T;q=d.m[COAT]['q'];X=abs(x)
 w=d.weights[COAT]
 # The tailored outer cap stands above the humeral head.
 protect=protect*R(z,1196.,1330.)*R(X,54.,114.)
 for n in ['upper_arm.L','upper_arm.R','clavicle.L','clavicle.R']:
  cut=w[n]*protect;w['upper_chest']+=cut;w[n]-=cut
 d.store(COAT,w)
 return d
def bent(bd,ss):
 v=bd.m[COAT]['v'];q=bd.m[COAT]['q'];w=bd.weights[COAT]
 s='.'+ss;f='forearm'+s;u='upper_arm'+s;b=bd.b
 arm=w[u]+w[f]+w['forearm.roll'+s]
 a=v-b.a[f]
 t=a@unit(unit(b.d(u))+unit(b.d(f)))
 radius=unit(b.B[u][:,2]+b.B[f][:,2])
 l,m,h1=(a@b.B[u]).T
 l2,m2,h2=(a@b.B[f]).T
 h=h1+(h2-h1)*R(t,-45.,48.)
 l+=R(t,-45.,48.)*(l2-l)
 r=length(np.c_[l,h])
 # Short interrupted folds shallow into the sleeve as the elbow closes. The little offset at the valley keeps the two sides apart.
 flex=R(h,2.,-30.)
 rise=R(t,-164.,-79.)*R(t,142.,74.)
 H=R(h,1.,-38.)*(.675+R(abs(t),35.,77.)*.325)
 depth=arm*rise*H
 n=unit(l[:,None]*b.B[u][:,0]+h[:,None]*radius)
 folds=(ga(t+.34*l+52.,8.6)*2.85-ga(t+.28*l+38.,11.)*2.29+ga(t-.31*l-31,10.)*2.98-ga(t-.36*l-49,11.)*2.44+ga(t-.1*l-79.,12.6)*1.6)
 act=n*(arm*rise*R(h,22.,-19.)*R(r,10.,26.)*folds)[:,None]
 return depth[:,None]*radius,act
def adjust(sk,p,L=31.,Q=24.,bend=10.,fold=.75):
 v=sk.v.copy()
 q=v[sk.s[COAT]]
 S,E=bent(sk.bd,'L')
 q+=L*shoulder('L',q,sk.bd)+Q*shoulder('R',q,sk.bd)+S*bend+fold*E
 return sk.warp(p,v)
def final_init(u=None):
 m,b,d,k=sample();st=setup(m,b,d);p=stance0(b)
 p.set('clavicle.R',euler(0.,-.5,1.4));p.sets();low(p,'R',206,93,845,-24);fold_R(p)
 if u is None:u=np.array([-29.20387854361729,14.,22.82599189705234,14.174724840545219,-166.75106407495394,1297.2804066211572,.2795499526477269,.28434012642737805,56.471407621191084,12.007277425200774,18.220771093359343,46.25089494676753,-8.880197802961915,-8.0035818263413])
 arm(p,u);fold_L(p)
 return m,b,d,p,u
if __name__=='__main__':
 for h in [.35,.68,.9]:
  m,b,d,p,u=final_init();new_weights(d,h);st=Skin(d)
  for bend in [7.,11.,16.]:
   T=adjust(st,p,bend=bend)
   print(h,bend)
   r=inspect(st.model(T),0,False)
   print([(list(m).index(k),list(m).index(j),len(X),X.mean(0).round().astype(int).tolist())for (k,j),(X,_,_)in r.items()])
  save_v(st,T,'cap'+str(int(h*100)))
