"""Refine both front collar flaps on the existing connected jacket mesh."""
from fit_c import *
def roll_tip(p):
 x,d,t=proj(p).T
 side=np.sign(x);X=abs(x)
 # Let the turned edge lift away from the placket. The underside remains part of the original shell.
 active=R(X,6.,14.)*R(X,49.,33.)*R(t,306.,321.)*R(t,385.,365.)*R(d,2.,-14.)
 rise=G(t-354.,18.)*G(X-26.,17.)*active
 front_line=curve(t,[316.,327.,342.,350.,361.,369.,376.],[-12.,-15.,-16.,-18.,-23.,-27.,-34.])
 flap=R(d-front_line,2.,-4.)*rise
 d-=flap*3.22+rise*.765
 x+=side*(-3.13*G(t-340.,16.4)*G(X-17.,14.8)+2.82*G(t-367.,11.8)*G(X-27.,12.4))*active
 t-=active*3.48*G(t-366.,13.)
 t-=R(d,12.,-8.)*R(X,58.,21.)*2.36*G(t-397.,25.5)
 return fromproj(xyz(x,d,t))
def set_buttons(m):
 a=m[CNAME];a['v']=roll_tip(a['v'])
 crisp(a)
 field=surface_map(a['v'],a['q'],1275,1275,(0.,0.,coord(362)),127.)
 for i,t,scale in [(1,337.7,1.099),(2,383.9,1.074)]:
  a=m['08 衬衫瓷扣 '+str(i)]
  x=.41;z=coord(t);y=field(x,z).item()
  ax=unit(np.array(a['axis']));p=a['pigment']-a['base']
  h=1.68
  f=lambda z:field(x,z).item()
  tar=unit(np.array([0.,-1.,(f(z+h)-f(z-h))/(2*h)]))
  rot=Rotation.from_rotvec(unit(np.cross(ax,tar))*np.arccos(np.clip(ax@tar,-1.,1.)))
  p0=rot.apply(p*scale)
  raw=p0+[x,y,z]
  inset=np.max(raw[:,1]-field(raw[:,0],raw[:,2]))
  raw[:,1]-=inset+.083
  a['v']=raw
  update(a)
 return m
def testcollar(m):
 for k,a in m.items():
  if a['mat']=='porcelain':
   print(k,proj(a['v']).mean(0).round(2),np.ptp(proj(a['v']),0).round(2))
 inspect_all(m)
if __name__=='__main__':
 m=set_buttons(Model().load('current'))
 testcollar(m)
 m.dump('turned',False)

