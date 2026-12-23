"""Match the small ridge silhouette and the return at the ear with both locks separate."""
from final_shape import *
from marks_f import *
from sky_f import detail
def shape(m,amount=1.):
 ret={}
 for sd,sg in zip('LR',[1.,-1.]):
  k='23 耳前长束.'+sd
  g=proj(rings(m[k]));x,d,t=np.moveaxis(g,-1,0)
  contour=cs([52.,58.,64.,68.,71.,75.,78.,82.,90.],[0.,.26,1.59,2.24,1.96,1.19,.54,.14,0.],t)
  lip=R(abs(x),2.,13.)*R(abs(x),62.,40.)*R(d,-58.,-81.)
  g[:,:,1]+=amount*contour*lip
  s=np.arange(24)[None,:]
  drop=np.exp(-((s-12.)/1.01)**2)*R(abs(x),.44,9.)*R(abs(x),44.,28.)*R(t,83.,72.)
  g[:,:,1]+=amount*.38*drop
  g[:,:,2]+=amount*.18*drop
  # Keep the inner ear visible between the temple and the adjacent long sweep.
  u=(abs(x)-abs(x).min(1)[:,None])/np.ptp(abs(x),axis=1)[:,None]
  e=cs([162.,178.,189.,204.,218.,232.,258.,280.],[.0,.05,.19,.71,1.36,1.12,.4,.0] if sg>0 else [.0,.02,.22,1.71,2.05,1.27,.31,.0],t)
  g[:,:,0]+=sg*e*(1.-u)**.96
  ret[k]=g
  # Tangent at the ear, close the narrow slit in the section without welding meshes.
  side='25 外弧细束.'+sd
  r=proj(rings(m[side]));x0,d0,t0=np.moveaxis(r,-1,0)
  f=1.-(d0-d0.min(1)[:,None])/np.ptp(d0,axis=1)[:,None]
  ww=cs([100,122,145,164,177,183,192,201,222,254,291],
       [.0,.07,.3,.22,.12,.214,.46,.42,.3,.06,.0]if sg>0 else[.0,.05,.24,.326,.258,.164,.267,.128,.22,.08,.0],t0)
  r[:,:,0]-=sg*.64*f*ww
  r[:,:,1]-=.83*f*ww
  ret[side]=r
  # End of the drawn line turns into the descending curve at the collar.
  for name in ['26 拂肩外丝.','26 耳前细束.','26 掠肩短梢.']:
   if name+sd in m:ret[name+sd]=proj(rings(m[name+sd]))
  for name,g1 in ret.items():
   if name[-1]!=sd or name.startswith('25 '):continue
   a=g1[:,:,2];q=cs([189.,211.,242.,268.,291.,309.,331.,357.,386.],[.0,.21,1.1,1.31,1.91,1.63,.83,.21,.0],a)
   g1[:,:,1]+=amount*q
   if name.startswith('26 耳前'):
    e2=cs([162.,178.,189.,204.,218.,232.,258.,280.],[.0,.05,.19,.71,1.36,1.12,.4,.0] if sg>0 else [.0,.02,.22,1.71,2.05,1.27,.31,.0],a)
    g1[:,:,0]+=sg*e2*.826
  if sg<0:
   k='26 耳前细束.R';z=ret[k];n=len(z)
   station=np.linspace(0.,1.,n);cut=6.92
   z1=CubicSpline(np.arange(n),z)(cut+(n-1.-cut)*station+cut*station**2*(station-1.))
   c=z1.mean(1);h=arc(c);s=.09+.91*R(h,-3.,26.)
   ret[k]=c[:,None,:]+(z1-c[:,None,:])*s[:,None,None]
 apply(m,ret)
 edits={}
 for k in [k for k in paths(m) if k.startswith('26 ')]:
  g=proj(rings(m[k]));s=arc(g.mean(1))
  delta=pull(m,k,g,['23 耳前长束.'+k[-1]])
  offset=delta[0]-unit(delta[0])*.225
  if k=='26 耳前细束.R':
   dt=unit(delta)*np.maximum(0.,length(delta)-.23)[:,None]*R(s[:,None],30.,2.)
   dt=solve_curve(dt,s,10.,1.+35.*R(s,6.,0.))
  else:dt=offset*R(s[:,None],17.,0.)
  edits[k]=g+dt[:,None,:]
 return apply(m,edits)
if __name__=='__main__':
 src,tag=sys.argv[1:3];m=shape(Model().load(src),float(sys.argv[3]))
 quality(m,True);stress(m,True)
 root_stats(m,.373)
 m.dump(tag,False)
 detail(m,[90,-90]);summary(m)
 if 'vis' in sys.argv:exam(m,tag,1);exam(m,tag,0)
