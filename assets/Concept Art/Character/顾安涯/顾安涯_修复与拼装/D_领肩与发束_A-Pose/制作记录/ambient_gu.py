from palette import *
from scipy.ndimage import gaussian_filter
def ao(m):
 # Orthographic hemisphere integration. No UV dependency, so a seam cannot create a shadow line.
 v,q,tag=m.flatten();t=tris(q)
 n=norm(v,t)
 centre=(v.max(0)+v.min(0))*.5
 cnt=78
 rays=[(137.507764*i,np.degrees(np.arcsin((i+.5)/cnt*2-1))) for i in range(cnt)]
 key=[(52+i/2,36+j/2) for i,j in [(-8,-5),(9,-5),(-7,6),(8,6),(0,0)]]
 acc=np.zeros(len(v));weight=acc.copy();main=acc.copy()
 for i,(az,el) in enumerate(rays+key):
  k=mat(az,el)
  h=(v-centre)@k
  r=2.25 if i<cnt else 3.1
  h[:,:2]=(h[:,:2]-h[:,:2].min(0))*r+2
  w,H=(h[:,:2].max(0)+3).astype(int)
  ix,z,wt=zrender(np.ascontiguousarray(h),t,w,H);del ix,wt
  ix,iy=np.round(h[:,:2]).astype(int).T
  cos=(n@k[:,2])
  d=z[iy,ix]-h[:,2]
  if i<cnt:
   w=np.clip(cos-.04,0,1)
   delta=d-1./(r*np.maximum(cos,.17))
   acc+=w*R(delta,0.,.8)*(.35+.65/R(1.0,0,1)/(1+(np.maximum(0,d)/51.)**1.65))
   weight+=w
  else:
   main+=R(d-.65/np.maximum(abs(cos),.32),.12,1.1)/len(key)
 ambient=np.clip(acc/np.maximum(weight,.001),0,1)
 full=lap(np.stack([ambient,main],1),q,.46,2)
 for i,(name,a) in enumerate(m.items()):
  a['ao']=full[tag==i].astype('f')
  a['shadeNormal']=unit(lap(n[tag==i],a['q'],.46,4)).astype('f')
  if i<11:print(name,np.percentile(a['ao'][:,0],[0,50,90,100]).round(2),np.mean(a['ao'][:,1]).round(2))
 return m
def surface_lookup(m):
 size=1536
 axis=(np.arange(size)+.5)/size
 x,z=np.meshgrid((axis-.5)*298,589+(1-axis)*310)
 def sdf(x):
  # Horizontal distance to an artist-shaped shadow frontier, in the head's local coordinates.
  span=interp(z,[588,617,632,658,688,716,747,777,819,882],[31,27,45,72,91,108,116,116,119,117])
  d=x/span
  nose=gauss(z-698,11.)*gauss(x+5.,5.)*.235+.073*gauss(z-710.,19.)*gauss(x+4.,4.1)
  d+=.062*gauss(z-712,20)*gauss(x+64.,31)-.114*gauss(z-747,17)*gauss(x+62.,40)
  d+=.058*gauss(z-656,11)*gauss(x+36,42)
  return np.clip(.61+.475*d-nose,0,1)
 select=[k for k,a in m.items() if a.get('kind') in ['bang','temple','sidelock','accent','sidefine']]
 v,q,_=m.flatten(select);v=unplace(v,'h')
 # Project both sides of the fringe. Keep both occlusion masks in the same UV tile as the facial SDF.
 def fringe(s):
  copy=v.copy();copy[:,0]-=6.18*s;copy[:,2]-=7.24
  p=np.c_[copy[:,0]/298+.5,1-(copy[:,2]-589)/310,-copy[:,1]]*[size,size,1]-.5
  si,zz,b=zrender(np.ascontiguousarray(p),tris(q),size,size)
  mask=(si>=0)&(zz>47.)
  cast=gaussian_filter(mask.astype('f'),4.6)
  return cast*R(z,667,756)
 values=np.stack([sdf(x),sdf(-x),fringe(1.),fringe(-1.)],2)
 Image.fromarray(np.clip(values*255+.5,0,255).astype('u1')).save(TX/'I_面部光影.png')
 # Periodic rectangular strand detail, shared by all the separate strips.
 U,T=np.meshgrid((np.arange(512)+.5)/512,1.-(np.arange(1024)+.5)/1024)
 u=U+.00223*np.sin(T*2*pi+2*pi*U)
 t=u*pi*2
 fiber=.5+.19*np.sin(19*t+T*1.2)+.13*np.sin(47*t+.09)+.08*np.sin(69*t+T*2.3)+.07*np.cos(91*t)
 center=.5+np.sin(2*t-pi/2)*.5
 tip=R(T,.22,.01)
 Image.fromarray(np.clip(np.stack([fiber,center,tip],2)*255+.5,0,255).astype('u1')).save(TX/'J_顺发笔触.png')
 if True:
  s=768;u,t=np.meshgrid((np.arange(s)+.5)/s,1-(np.arange(s)+.5)/s)
  m1=gauss(length2((u-.5)*2.75,(t-.36)*4.4),1.)*R(t,.05,.21)
  Image.fromarray((m1*255+.5).astype('u1')).save(TX/'K_虹膜下光.png')
if __name__=='__main__':
 m=Model().load('maps')
 surface_lookup(m);ao(m);m.dump('painted',False)
