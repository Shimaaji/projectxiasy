"""Retain a narrow projected band at the two ends of each lower lash during a full blink."""
import numpy as np
def protect(ob):
 results={}
 for sgn,side in [(1,'L'),(-1,'R')]:
  name='18 下眼线.'+side
  d=ob[name].data
  rest,key=d.shape_keys.key_blocks
  def load(block):
   a=np.empty((4,57,3),'f')
   block.data.foreach_get('co',a.ravel());return a.astype(float)*1.e3
  base,shut=load(rest),load(key)
  x=shut[...,0]*sgn
  # Broaden the closed shape only. The open eyelid, fitting and lash direction are untouched.
  extra=(.052*np.exp(-((x-27.)/3.2)**2)+.044*np.exp(-((x-64.)/2.8)**2))
  dz=extra*np.linspace(-.5,.5,4)[:,None]
  shut[...,2]+=dz;shut[...,1]-=.15*dz
  key.data.foreach_set('co',np.ascontiguousarray(shut*.001,'f').ravel());d.update()
  shut=load(key)
  # All x coordinates are fixed. Cell orientations are then affine in the blink value.
  assert np.max(abs(base[...,0]-shut[...,0]))<1.e-5
  def area(v):
   a,b,c,e=(q[...,[0,2]]for q in (v[:-1,:-1],v[:-1,1:],v[1:,1:],v[1:,:-1]))
   def tri(a,b,c):
    u=b-a;w=c-a
    return (u[...,0]*w[...,1]-u[...,1]*w[...,0])*sgn
   return np.stack((tri(a,b,c),tri(c,e,a),tri(a,b,e),tri(b,c,e)))
  lo=float(min(area(shut).min(),area(base).min()))
  print('blink margin',side,lo,'mm^2 (twice area)',flush=True)
  assert lo>0.
  results[side]=lo
 return results
