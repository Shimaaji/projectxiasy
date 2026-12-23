from wisps_c import *
from ambient_gu import ao,surface_lookup
def relight(m,base):
 surface_lookup(m)
 ao(m)
 a=m[CNAME];b=base[CNAME]
 # Rotate the cloth's normal field in the same frame as its buttons and cuffs.
 real=unit(norm(a['v'],tris(a['q'])))
 raw=unit(norm(b['v'],tris(b['q'])))
 detail=b['drape']-raw
 rot=Rotation.from_rotvec(a['coatAngle'])
 a['drape']=unit(real+rot.apply(detail)).astype('f')
 a['shadeNormal']=unit(a['shadeNormal']+rot.apply(b['shadeNormal']-unit(lap(raw,b['q'],.46,4)))).astype('f')
 for k,a in m.items():
  if a['mat']=='hair':
   # Keep the brow projection in the space of the soft forehead deformation.
   v=a['v'];p=v.copy();x,d,t=proj(v).T
   s=R(t,130.,172.)*R(t,270.,212.)
   p[:,2]-=s*4.98/KX
   a['browRest']=p
 return m
if __name__=='__main__':
 m=relight(Model().load("locks"),source())
 m.dump("current",False)
