"""Near-field self shading from the actual layered footwear. No input clothing scan colors are used for the stockings."""
from shoe_uv import *
from embreex.rtcore_scene import EmbreeScene
from embreex.mesh_construction import TriangleMesh
def faces_normal(p,q):
 a=p[q]
 n=np.zeros_like(p)
 v=unit(np.cross(np.roll(a,-1,1)-a,np.roll(a,1,1)-a))
 np.add.at(n,q.ravel(),v.reshape(-1,3))
 return unit(n)
def ambient(m,samples=196):
 keys=[k for k in m if k!=NEWLEG]+[NEWLEG]
 v,q,ids=m.flatten(keys);f=tris(q)
 sc=EmbreeScene();geo=TriangleMesh(sc,np.ascontiguousarray(v,dtype='f'),np.ascontiguousarray(f,dtype='i'))
 use=ids<len(keys)-1
 p=v[use];N=faces_normal(v,q)[use];org=np.ascontiguousarray(p+.013*N,dtype='f')
 data=np.zeros((len(p),5));idF=ids[f[:,0]];id0=ids[use]
 t0=time.time()
 for j in range(samples):
  z=2.*(j+.5)/samples-1.;d=sqrt(1.-z*z);a=j*2.399963229728653
  direction=np.array([d*cos(a),d*sin(a),z]);ci=N@direction
  jj=np.flatnonzero(ci>.041)
  ray=sc.run(np.ascontiguousarray(org[jj]),np.asarray([direction],dtype='f'),output=1)
  ix=ray['primID'];D=ray['tfar'].astype(float)
  active=(ix>=0);height=idF[ix];same=height==id0[jj]
  hit=ci[jj]**.97
  data[jj]+=hit[:,None]*np.stack([np.ones(len(ix)),active*np.exp(-D/4.1),active*np.exp(-D/21.),active*same*np.exp(-D/6.4),active*~same*np.exp(-D/13.)],1)
 print('AO',len(data),samples,round(time.time()-t0,1),'seconds',flush=True)
 for j,k in enumerate(keys[:-1]):
  u=ids[use]==j
  vals=data[u,1:]/data[u,:1]
  a=m[k]
  a['attrs']={'柔化法线':unit(lap(N[u],a['q'],.41,3)),
              '鞋袜遮光':vals[:,[0,1,3]],'接触遮蔽':vals[:,2]}
  a['attrs']['光色参考位置']=proj(a['v']/(K*1000.))
  if a['mat'] not in ['sock','rib']:
   x,y,z=a['p'].T
   g=np.ones_like(x)
   if a['mat']=='leather':
    h,w=a['grid'];co=np.arange(h).repeat(w);g=R(co,a['outer']+6.,a['outer']+1.)
   power=dict(leather=1.,moc=.74,saddle=.93,stay=.76,lowheel=.077,rubber=.17)[a['mat']]
   if a['mat']=='rubber':g=.64+R(z-baseplate(y),7.,10.3)*.92
   a['attrs']['皮革区']=g*power
   a['attrs']['鞋面坐标']=a['p']
def leg_data(m,source):
 b=source[SHIN]
 a=m[NEWLEG];v=a['v'];x,y,z=v.T
 A={};n=a['n0']
 for name,arr in b['attrs'].items():
  u=np.zeros((len(v),*arr.shape[1:]),float)
  u[:n]=arr[a['ids']]
  A[name]=u
 f=R(z,262.,239.)
 A['手部']*=0;A['袜子']*=0
 A['接触遮蔽']=(1.-f)*A['接触遮蔽']+.017*f
 A['窗边投影']*=1.-f
 A['窗光切面']=(1.-f)*A['窗光切面']+f*1.
 A['柔化法线']=unit(blend(A['柔化法线'],unit(lap(faces_normal(v,a['q']),a['q'],.44,3)),f))
 A['光色参考位置']=proj(v/(1000.*K))
 a['attrs']=A
def arrays(m,path):
 out={}
 keys=list(m);mats=[];attrs=[]
 for j,k in enumerate(keys):
  a=m[k];mats.append(a['mat'])
  attrs.append(' '.join(a['attrs']))
  for h,arr in dict(v=a['v']*.001,q=a['q'],uv=a['uv'],**a['attrs']).items():
   out[str(j)+'_'+h]=np.ascontiguousarray(arr,dtype='i' if h=='q' else 'f')
 np.savez(path,keys=keys,kinds=mats,attrs=attrs,**out)
def bake(n=240):
 m=Model().load('footuv')
 ambient(m,n)
 leg_data(m,read_m())
 arrays(m,TMP/'feet.npz')
 m.dump('footao',False)
if __name__=='__main__':bake(int(sys.argv[1]) if len(sys.argv)>1 else 240)
