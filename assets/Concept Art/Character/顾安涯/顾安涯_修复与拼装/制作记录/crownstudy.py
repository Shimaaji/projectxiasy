from fit_gu import *
def compress(m,variant):
 # Retract the front part into the cap. Let it fall into the forward locks at the temples.
 for k,a in list(m.items()):
  if a.get('kind')!='top':continue
  i=a['stripe'];v=a['v'];x,y,z=v.T
  if variant in (1,2):
   if not i:del m[k];continue
  if variant==2 and i==1:
   z-=(np.maximum(-y-11,0.)*.12)
   y-=7.8*ramp(-y,4,29)+5.*ramp(abs(x),4,48)
  if variant in (3,4):
   if i<=1:
    d=12*ramp(-y,4,44)
    y+=d
    z+=d*ramp(-y,9,32)*.5
   if i==0 and variant==4:
    x*=1.17
    z-=ramp(abs(x),0.,51.)*(3.8+2.*ramp(-y,28.,35.))
def temper(m,amp):
 for k,a in m.items():
  if a.get('mat')!='hair':continue
  v=a['v'];x,y,z=v.T
  z-=amp*np.exp(-((x-.71)/14.2)**2)*ramp(z,1148.,1177.)
def main():
 pics=[]
 for var in [0,2,3,4]:
  m=Model().load("native")
  compress(m,var)
  top(m);temper(m,2.13)
  print('variant',var,flush=True)
  test(m)
  v,q,c=m.flatten()
  pics.append(np.vstack([show(v,tris(q),362,243,0,b,center=(0,-12,1148),height=121) for b in [0,19]]))
 save("capcomp",np.hstack(pics))
if __name__=='__main__':main()
