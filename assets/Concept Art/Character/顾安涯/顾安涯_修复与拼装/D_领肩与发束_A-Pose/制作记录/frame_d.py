from portrait_d import *
def frames(p,k):
 x,d,t=proj(p).T;X=abs(x);s=-1. if k.endswith('.R') else 1.
 if k.startswith(('23 ','26 ')):
  # Her right ear sits behind a lock. The lighter opening is on her left.
  weight=R(t,181.,218.)*R(t,293.,230.)
  x-=s*weight*(7.33 if s<0 else .11)
  d-=weight*(1.64 if s<0 else .37)
  x+=s*G(t-277.,31.)*R(t,350.,299.)*(-1.81 if s<0 else .24)
 if k.startswith('22 贴脸'):
  pull=R(t,154.,207.)*R(t,244.,214.)
  x-=s*pull*(1.82 if s<0 else .89)
  d-=pull*1.64
  # Turn the slender point across the cheekbone.
  x-=s*R(t,221.,244.)*(3.13 if s<0 else 1.07)
  t-=R(t,211.,242.)*(2.52 if s<0 else 1.93)
 if k.startswith('24 '):
  run=R(t,220.,258.)
  x+=s*run*(4.28*G(t-239.,19.)+.69)
  t-=R(t,229.,274.)*2.42
  d-=run*1.05
 if k.startswith('22 刘海 01'):
  run=R(t,108.,188.)
  x+=run*(2.55+.13*(x+54.))
  d+=run*1.36
  t+=R(t,164.,200.)*3.0
 if k.startswith('22 刘海 05') or k.startswith('22 眉梢细缕.L'):
  u=R(t,143.,185.)
  x+=u*(1.07+1.61*R(t,178.,201.))
  d-=u*1.41
  t-=R(t,185.,202.)*2.54
 if k.startswith('22 刘海 06'):
  u=R(t,140.,188.)
  x-=u*(2.61+.98*R(t,174.,197.))
  t+=R(t,159.,194.)*3.36
  d-=1.1*u
 if k.startswith('22 刘海 07'):
  u=R(t,141.,188.)
  x-=1.2*u;d-=u*2.61
  t+=4.81*R(t,161.,194.)
 return fromproj(xyz(x,d,t))
def attention(m):
 for k,a in m.items():
  if k.startswith(('22 ','23 ','24 ','26 ')):vary(a,k,frames)
 return m
def custom():
 m=attention(portrait(allshape()))
 return m
def ck():
 m=custom(); test(m)
 alt=Model({k:{'v':a['v'],'q':np.roll(a['q'],1,axis=1)} for k,a in m.items()})
 print('other',len(test(alt,False)))
 m.dump('expression',False)
if __name__=='__main__':ck()
