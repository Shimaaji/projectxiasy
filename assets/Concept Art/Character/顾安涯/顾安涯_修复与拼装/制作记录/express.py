from testgeo import *
from ophtha import *
from scipy.ndimage import gaussian_filter1d
def expression(m,core):
 a=core['01 头型与颈部']
 v=unplace(a['v'],'h');q=a['q']
 sd=surface_map(v,q,2110,2110,(0,0,730),252)
 for s,start,end in a['eyeids']:
  suffix='.L' if s>0 else '.R'
  b=boundary(q[start:end])[0];p=v[b]*[s,1,1]
  i=p[:,0].argmin();j=p[:,0].argmax()
  k=np.roll(p,-i,axis=0);idx=(j-i)%len(p)
  paths=[k[:idx+1],np.vstack([k[idx:],k[:1]])[::-1]];paths.sort(key=lambda r:r[:,2].mean())
  lo,hi=[PchipInterpolator(w[:,0],w[:,2]) for w in paths]
  # iris trimmed at the actual lid edges
  xi=61.2;zi=741.4
  R=18.58;ax=np.linspace(-1.518,1.518,40);x=xi+R*np.sin(ax)
  mn=np.maximum(zi-R*1.09*np.cos(ax),lo(x)+.18);mx=np.minimum(zi+R*1.09*np.cos(ax),hi(x)-.24)
  X=np.broadcast_to(x[None,:],(22,len(x)));Z=mn+(mx-mn)*np.linspace(0,1,22)[:,None]
  d=((X-xi)/R)**2+((Z-zi)/(R*1.09))**2
  Y=sd(s*X,Z)-.13-.34*np.clip(1-d,0,1)
  g=xyz(s*X,Y,Z)
  vv,qq=squaremesh(g,wrap=False,reverse=(s<0))
  coords=np.c_[.5+s*(X.ravel()-xi)/(2*R),.5+(Z.ravel()-zi)/(2.18*R)]
  m.add('16 虹膜'+suffix,'iris',place(vv,'h'),qq,art=coords,eye=s)
  def ink(name,material,t,xx,zz,wd,depth=.48,count=52,orient=1,smooth=.45,mode='vertical'):
   p=np.linspace(t[0],t[-1],count)
   x=curve(p,t,xx);z=curve(p,t,zz);width=curve(p,t,wd)
   tangent=unit(np.c_[np.gradient(x),np.gradient(z)])
   n=np.stack([-tangent[:,1],tangent[:,0]],1) if mode=='normal' else np.array([[0,1]]*count)
   f=np.linspace(-1,1,7 if max(wd)>1 else 4)[:,None]
   X=x+width*n[:,0]*f;Z=z+width*n[:,1]*f
   Y=sd(s*X,Z)
   if smooth>0:Y=gaussian_filter1d(Y,smooth,axis=1,mode='nearest')
   Y=np.minimum(Y-depth,sd(s*X,Z)-.18)
   Y-=.17*(1-f*f)*np.minimum(width,1)
   vv,qq=squaremesh(xyz(s*X,Y,Z),wrap=False,reverse=(s*orient<0))
   m.add(name+suffix,material,place(vv,'h'),qq)
  xx=[30.1,34,40,53,66.7,80,88,90,91.4,93.1,95.5,98,103,108.5]
  x=np.linspace(30.1,108.5,96)
  top=curve(x,xx,[737.91,744.35,751.85,758.83,761.04,760.42,758.2,757.62,757.03,756.7,755.9,754.8,752.54,750.6])
  bottom=curve(x,xx,[737.75,741.38,745.99,751.59,753.11,751.38,747.81,746.0,744.55,742.82,741.8,742.42,746.08,750.48])
  p=np.linspace(0,1,10)[:,None];X=x+0*p;Z=top*p+bottom*(1-p)
  Y0=sd(s*X,Z)
  Y=np.minimum(Y0-.45,gaussian_filter1d(Y0,1.46,axis=1)-1.84-.47*np.sin(pi*p))
  vv,qq=squaremesh(xyz(s*X,Y,Z),wrap=False,reverse=(s<0))
  m.add('17 上眼线'+suffix,'lash',place(vv,'h'),qq)
  ink('17 眼尾','lash',[0,.34,.75,1],[88.9,92.25,94.3,97.55],[734.1,738.3,743.7,748.1],[.06,1.06,1.77,.15],depth=3.9,count=33,mode='normal')
  ink('17 睫羽','lash',[0,.35,.74,1],[77.5,81.9,86.6,89],[757.3,758.1,760.7,763.3],[1.35,1.20,.56,.034],depth=1.,count=20,mode='normal')
  ink('17 上睑褶','lid',[0,.17,.4,.71,1],[34,43,56,72,89],[748,755.7,762,764,761.4],[.055,.44,.54,.64,.061],depth=.29,count=42)
  ink('18 下眼线','tear',[0,.16,.4,.64,.84,.94,1],[40,48,61,73.5,83,88,91.8],[728.6,725.3,723.9,726.1,730.6,734.6,739.2],[.064,.31,.51,.64,.73,.64,.117],depth=.43,count=57,mode='normal')
  for j,(xx,length) in enumerate([(67.1,2.44),(74.4,3.8),(80.7,3.6),(85.4,2.95)]):
   z=lo(xx)-.31
   ink('18 下睫 '+str(j+1),'smalllash',[0,.41,1],[xx,xx+1.41,xx+length],[z,z-1.46,z-2.89+.31*j],[.52,.42,.048],depth=.94,count=10,mode='normal')
  ink('19 眉','brow',[0,.15,.38,.62,.81,1],[28.85,36,53,72,90,108],[787.1,790.1,792.4,792.6,791.1,785.4],[.11,1.56,1.88,1.7,1.11,.07],depth=.55,count=51)
 # Mouth and the pin-point nose line sit on the locally reflowed skin.
 x=np.linspace(-24.6,24.6,92)
 z=657.79+4.78*(x/24.6)**4+.4*(x/24.6)**2+.62*(x/24.6)
 w=curve(abs(x/24.6),[0,.21,.70,.82,.931,.98,1],[.29,.35,.52,.68,1.02,.78,.12])
 f=np.linspace(-1,1,5)[:,None]
 X=x+np.zeros_like(f);Z=z+w*f;Y=sd(X,Z)-.39-.12*(1-f**2)
 vv,qq=squaremesh(xyz(X,Y,Z),wrap=False)
 m.add('15 微笑','smile',place(vv,'h'),qq)
 z=np.linspace(685.6,693.8,19)
 X=.25+np.sin(np.linspace(0,pi,len(z)))*.29+(.08+np.sin(np.linspace(0,pi,len(z)))*.36)*f
 Z=z+0*f;Y=sd(X,Z)-.30
 vv,qq=squaremesh(xyz(X,Y,Z),wrap=False,reverse=True)
 m.add('15 鼻尖','nose',place(vv,'h'),qq)
if __name__=='__main__':
 m=Model();core=Model().load('core')
 expression(m,core);m.dump('express',False);m.update(core);test(m)
 v,q,cc=m.flatten()
 colors={'face':[251,211,178],'brow':[63,47,38],'smile':[123,50,31],'nose':[187,110,77],'iris':[132,99,127],'lash':[51,37,37],'lid':[189,120,98],'smalllash':[102,61,43],'tear':[161,86,59]}
 rgb=np.array([colors.get(a['mat'],[89,94,70]) for a in m.values()],float)[cc]
 for s,u,w in core['01 头型与颈部']['eyeids']:
  rgb[np.where(cc==(len(m)-1))[0][np.unique(core['01 头型与颈部']['q'][u:w])]]=[255,252,236]
 save('ex',np.hstack([show(v,tris(q),720,710,a,center=(0,-38,1049),height=141,color=rgb) for a in [0,51]]))
