from parts import *
from scale_gu import *
def render(v,f,tag):
 n=norm(v,f)
 for code,h,w,center,span,angles in [('all',717,405,(0,18,942),533,[0,90,180,-54]),('face',552,485,(0,4,1092),203,[0,45,90])]:
  plots=[]
  for az in angles:
   P=project(v,w,h,az,0.,center,span)
   idx,d,b=zrender(P,f,w,h)
   sel=idx>=0;M=(n[f[idx[sel]]]*b[sel,:,None]).sum(1)@mat(az)
   T=M@unit(np.array([-.608,-.78,.63]))
   color=np.full((h,w,3),[243,243,240],np.uint8)
   br=np.clip(.6+.4*T+.093*np.maximum(T,0)**14+.025*(1-abs(M[:,2])),.15,1.33)
   color[sel]=np.clip(br[:,None]*np.array([216,207,194]),0,255).astype('u1')
   plots.append(color)
  save(tag+'_'+code,np.hstack(plots))
def headview(tag):
 m=Model().load(tag)
 keys=[k for k,a in m.items() if a['mat'] in ['hair','face','iris','lash','brow','lid','smile','smalllash','tear']]
 v,q,t=m.flatten(keys)
 render(v,tris(q),tag)
def high():
 a=np.load(TMP/'h_high.npz');print(a.files,flush=True)
 v=place(a['v'].astype(float),'h');f=a['f']
 render(v,f,'hi')
if __name__=='__main__':
 for k in sys.argv[1:]:
  if k=='hi':high()
  else:headview(k)

