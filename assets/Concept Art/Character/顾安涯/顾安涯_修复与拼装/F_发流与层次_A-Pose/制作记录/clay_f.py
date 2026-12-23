"""Fast previews for evaluating the geometry and visibility order, no atlas sampled."""
from flow_core import *
from scipy.ndimage import gaussian_filter
def clay(m,az=90,el=0,mode=0,box=(0,43,440,853,620,1000),ids=False,include=True):
 keys=[k for k,a in m.items() if a['mat']=='hair' or include]
 v,q,tag=m.flatten(keys)
 x,d,y,span,w,h=box
 p=project(v,w,h,az,el,inv(np.array([x,d,y])),span/KX)
 f=tris(q)
 idx,z,b=zrender(p,f,w,h)
 sel=idx!=-1;fi=idx[sel];ti=tag[f[fi,0]]
 n=norm(v,f)
 N=unit(np.einsum('ijk,ij->ik',n[f[fi]],b[sel]))@mat(az,el)
 if ids:return np.where(sel,tag[f[idx,0]],-1),keys,z
 cloth=np.array([m[k]['mat']!='hair'for k in keys])[ti]
 vdot=np.maximum(0.,N@unit(np.array([-.65,-.72,.92])))
 ao=0.
 # Neighbourhood screen-space visibility cue for neutral clay evaluation only.
 for r,r2,gain in [(2,2.,.126),(5,4.,.06),(18,15.,.07)]:
  for ax in [0,1]:
   Z0=np.clip(np.roll(z,r,ax)[sel]-z[sel],-r2,r2)
   Z1=np.clip(np.roll(z,-r,ax)[sel]-z[sel],-r2,r2)
   ao+=gain*np.maximum(0.,.5*(Z0+Z1)/r2)
 f0=(.739+.283*vdot+.048*vdot**13-ao)
 if mode==1:
  from colorsys import hsv_to_rgb
  palette=np.array([hsv_to_rgb((i*.381966+.25)%1.,.39+.08*(i%3),.943-.042*(i%2)) for i in range(len(keys))])*255.
  col=palette[ti]
  col[cloth]=[192.,188.,172.]
 elif mode==2:
  col=(N+.99)*124;f0=np.ones_like(f0)
 elif mode==3:
  col=np.broadcast_to(np.array([48.,55.,39.]),N.shape).copy()
  col[cloth]=[181.,178.,163.];f0=np.ones_like(f0)
 else:
  col=np.broadcast_to(np.array([212.,204.,182.]),N.shape).copy()
  col[cloth]=[157.,164.,151.]
 pix=np.full((h,w,3),[240,239,234],'u1')
 pix[sel]=np.clip(f0[:,None]*col,0,255).astype('u1')
 return pix
def viewcrop(tag,mode=0,saveas=None,angles=(0,90,180,128),include=True):
 m=load() if tag=='E' else Model().load(tag)
 save(saveas or ('clay'+tag+str(mode)),np.hstack([clay(m,a,0,mode,(0,45.,440,850,506,923),include=include)for a in angles]))
def pairs(tag,n='base'):
 before=load();after=Model().load(tag)
 for label,a,e,b0 in [('face',0,0,(0,-22.,256.,497.,554,870)),('flank',90,0,(0.,42.,429.,855.,539,870)),('rear',180,0,(0.,42.,441.,855.,548,870)),('rear3',-121,0,(0.,48.,442.,855.,551,870)),('up',18,68,(0.,15.,210.,452.,664,785))]:
  save(n+'_'+label,np.hstack([clay(m,a,e,0,b0) for m in [before,after]]))
if __name__=='__main__':
 if 'pair' in sys.argv:pairs(sys.argv[1],sys.argv[2])
 else:viewcrop(sys.argv[1],int(sys.argv[2]))
