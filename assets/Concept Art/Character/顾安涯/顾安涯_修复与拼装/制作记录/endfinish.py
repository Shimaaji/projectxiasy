from testgeo import *
from endshots import getshot
def fine(m):
 furthest=0.
 for k,a in m.items():
  if not a.get('native'):continue
  v=a['v'];q=a['q'];h,w=a['rows'],a['cols'];old=v.copy()
  rings=v[:h*w].reshape(h,w,3);cent=rings.mean(1);flow=a['flowfield']
  target=a['kind'] in ['fall','bang','temple','sidelock','wisp','top','tip','thread','accent','sidefine']
  if target:
   j=(flow[:,1]<.0015)
   v[j]=cent[-1]+.158*(v[j]-cent[-1])
   rings[-2]=cent[-2]+.91*(rings[-2]-cent[-2])
  p=v[q];e=np.cross(np.roll(p,-1,1)-p,np.roll(p,1,1)-p);d=(unit(e)*unit(e.sum(1))[:,None]).sum(2)
  if d.min()<0:
   print('retaining original cap for',k)
   v[:]=old
  else:
   furthest=max(furthest,np.max(np.linalg.norm(old-v,axis=1)))
  a['shadeNormal']=unit(lap(norm(v,tris(q)),q,.46,4)).astype('f')
 print('max tweak',furthest*K*1000,'mm')
 return m
if __name__=='__main__':
 m=fine(Model().load('painted'))
 m.dump('sharpened',False);getshot(m,'fine',colorize=True)
 assert not test(m)
