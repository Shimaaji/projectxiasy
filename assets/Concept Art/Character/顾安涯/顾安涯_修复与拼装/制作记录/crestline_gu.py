from fit_gu import *
def impulse(m,amount):
 for k,a in m.items():
  if a['mat']!='hair':continue
  v=a['v'];x,y,z=v.T
  z+=amount*np.exp(-((x+.64)/13.)**2)*np.tanh((2.-y)*.109)*ramp(z,1150.,1178.)
def side(m,amp):
 for k,a in m.items():
  if a['mat']!='hair':continue
  x,y,z=a['v'].T
  z+=amp*np.exp(-((np.abs(x)-53.)/10.)**2)*np.tanh((y-1.)*.128)*ramp(z,1145.,1169.)
def temple(m,dist,yr=.49):
 for k,a in m.items():
  if k.startswith('24 耳侧碎发.'):
   x,y,z=a['v'].T;sgn=a['side'];f=ramp(z,1126,1162.)
   x-=dist*sgn*f*.64
   y+=dist*f*yr
   z-=dist*f*.39
   z-=1.26*ramp(z,1154.,1164.)
def study():
 for c in [.56,1.13,1.67,2.05]:
  m=Model().load('fitted')
  impulse(m,.72);side(m,1.23);temple(m,c)
  print(c);test(m);holecheck(m,'islands'+str(c))
if __name__=='__main__':study()
