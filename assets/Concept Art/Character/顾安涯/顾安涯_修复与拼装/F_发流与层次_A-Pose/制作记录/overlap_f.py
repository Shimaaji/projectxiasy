"""Front and three-quarter overlap tests, with space at the ear."""
from anchors_f import *
from parting_eval import *
def lens(a,b,c,d,t):
 return R(t,a,b)*R(t,d,c)
def wrap(m):
 out={}
 for sg,sd in [(1,'L'),(-1,'R')]:
  # Widen toward the trailing (hidden) edge, not the edge defining the cheek.
  k='22 贴脸弧.'+sd
  g=proj(rings(m[k]));t=g[:,:,2]
  x=sg*g[:,:,0];d=g[:,:,1]
  f=(x-x.min(1)[:,None])/np.ptp(x,axis=1)[:,None]
  power=lens(123.,161.,166.,201.,t)
  g[:,:,0]+=sg*2.0*f*power
  g[:,:,1]+=4.14*f*lens(119.,151.,168.,203.,t)
  out[k]=g
  k='24 鬓角.'+sd
  g=proj(rings(m[k]));t=g[:,:,2]
  x=sg*g[:,:,0];d=g[:,:,1]
  f=(x-x.min(1)[:,None])/np.ptp(x,axis=1)[:,None]
  g[:,:,0]-=sg*(1.07 if sg>0 else .34)*(1.-f)*lens(138.,155.,166.,190.,t)
  g[:,:,1]-=(1.77 if sg>0 else 1.05)*(1.-f)*lens(139.,157.,171.,195.,t)
  out[k]=g
  # Let the rear temple plane fall behind the ear, without slicing through the leading lock.
  k='25 外弧细束.'+sd
  g=proj(rings(m[k]));t=g[:,:,2]
  d=g[:,:,1];f=(d-d.min(1)[:,None])/np.ptp(d,axis=1)[:,None]
  dy=cs([108.,126.,141.,151.,161.,170.,182.,199.,216.,240.,272.,306.],
        [0.,.13,.29,.39,.65,1.11,2.24,3.23,3.83,5.6,2.81,0.]if sg>0 else
        [0.,.09,.22,.55,1.16,2.04,3.41,4.78,6.22,6.35,3.43,0.],t)
  g[:,:,1]-=dy*(1.-.59*f)
  if sg<0:g[:,:,0]+=cs([151.,176.,193.,221.,243.,277.,303.],[0.,.13,.65,2.71,3.2,1.8,0.],t)*(1.-.74*f)
  out[k]=g
 return apply(m,out)
def pan(m,tag):
 box=(0,-42.,183.,207.,454,471)
 save(tag+'pan',np.vstack([np.hstack([region(m,az,1,params=box)for az in row])for row in [[40,90,-54],[0,-90,64]]]))
if __name__=='__main__':
 m=wrap(Model().load('root3'));name=sys.argv[1]
 quality(m,True);stress(m,True)
 m.dump(name,False);pan(m,name)
