"""Small dynamic clearances for heavy hair under yaw, rearward swings and torso extension."""
from exercise_h import *
def reserve(m,g):
 keys=list(m);initial={}
 for i,ref,scale,direction in [(97,1337.,42.,[.394,-.206,-.097]),(110,1370.,54.,[.437,-.04,.0]),(106,1361.,43.,[-.032,-.197,-.034]),(111,1367.,49.,[-.082,-.223,-.011])]:
  k=keys[i]
  initial[k]=ga(m[k]['v'][:,2,None]-ref,scale)*np.array(direction)
 terms={}
 for key in keys:
  if key[:2] not in ('21','25','27','28'):continue
  x,y,z=m[key]['v'].T
  back=np.maximum(0.,1246.-z)*1.98
  # Slide the layered curtain as a unit without reducing inter-layer depth.
  arm=2.82*np.clip(1348.-z,0.,182.)*R(z,716.,1040.)
  for name,weight in [('lean',back),('left',arm*R(x,18.,157.)),('right',arm*R(-x,18.,157.))]:
   if np.max(weight)>.0001:terms.setdefault(key,{})[name]=weight
 return initial,terms
def amount(p,K):
 u=p.angles()
 def val(k,id=1):
  v=u.get(k,[1.,0.,0.,0.]);return v[0]*v[id]
 yaw=min(1.,max(0.,(abs(val('head',2)+val('neck',2))-.044)*6.95))
 shift=min(.17,max(0.,val('upper_chest')+.64*val('chest')+.42*val('spine')-.0115))
 arm={s:min(.23,max(0.,val('upper_arm.'+s)-.058-.34*abs(u.get('upper_arm.'+s,[0]*4)[3])))for s in SIDE}
 return yaw,dict(lean=shift,left=arm['L'],right=arm['R'])
def reserved(st,p,c,F,K):
 w,tram=amount(p,K);v=st.v.copy();q=p
 for k,terms in K[1].items():
  if k in st.s:
   a=v[st.s[k],1]
   for which,h in terms.items():
    if tram[which]:a+=tram[which]*h
 for k,D in K[0].items():
  if k in st.s:v[st.s[k]]+=w*D
 for block,shapes,factors in [(COAT,c,shape_weights(p)),(SKIRT,F,used(F,p))]:
  if block not in st.s:continue
  for k,x in factors.items():
   if x<=0:continue
   v[st.s[block]]+=x*(shapes[k] if block==COAT else 1000.*shapes[k]['delta'])
 return st.warp(q,v)
def extended():
 m,b,d,p,g,c=data();st=Skin(d);F=dress(b,d);K=reserve(m,g)
 np.savez(TMP/'reserve.npz',**{k:v*.001 for k,v in K[0].items()})
 np.savez(TMP/'guard.npz',**{k+'|'+part:a*.001 for k,fields in K[1].items()for part,a in fields.items()})
 q=Pose(b)
 check=ranges()
 check['head']['z']=[-35.,-30.,-25.,-19.,-16.,-12.,12.,16.,19.,25.,30.,35.]
 for s,sg in zip(SIDE,[1,-1]):check['upper_arm.'+s]['x']=[-55,-45,-35,-25,-14,12,15,20,25]
 issues=[];n=0
 for k,angles in check.items():
  for axis,seq in angles.items():
   for deg in seq:
    u=exercise(q,k,axis,deg);T=reserved(st,u,c,F,K);n+=1
    h=status(st,T)
    if h:print(k,axis,deg,[(i,j,y)for i,j,y,x in h],flush=True);issues.append([k,axis,deg,h])
 print(n,'checks',len(issues),'failures')
 writej(TMP/'reserve_probe.json',dict(cases=check,total=n,issues=issues))
if __name__=='__main__':extended()
