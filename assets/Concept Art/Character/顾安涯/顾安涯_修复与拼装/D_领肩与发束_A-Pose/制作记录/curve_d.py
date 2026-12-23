from depth_d import *
def front(p,k):
 x,d,t=proj(p).T;X=abs(x);s=np.sign(x)
 bend=curve(t,[222.,251.,284.,309.,334.,355.,377.,401.,427.,440.,453.,465.,481.,494.,509.],
              [0.,1.1,7.6,15.8,22.85,25.7,27.4,30.1,31.15,30.5,27.,22.,16.2,12.34,8.4])
 # Slide the complete forelocks, preserving their overlaps in front of the lapels.
 center=curve(t,[210.,258.,300.,342.,365.,395.,422.,446.,468.,486.,501.],
            [-38.,-29.,-30.,-43.,-58.,-83.,-106.,-120.,-123.,-118.,-116.])
 w=R(t,310.,381.)*R(t,503.,460.)
 bend+=w*.38*np.maximum(0.,center-d-3.2)
 bend-=w*.17*np.maximum(0.,d-center-4.)
 x-=s*R(t,342,458)*(2.53+1.2*R(t,460,493))*R(X,35.,68.)
 return fromproj(xyz(x,d+bend,t))
def vary(a,k,func):
 p=a['v']
 if 'tan' in a:
  v=a['tan']*.075
  a['tan']=unit(func(p+v,k)-func(p-v,k))
 a['v']=func(p,k);update(a)
def mainlocks(m):
 for k,a in m.items():
  if k.startswith(('23 ','26 ')):vary(a,k,front)
 return m
def thickness(m,show=True):
 for k in [k for k in m if k.startswith(('23 ','26 '))]:
  a=m[k]
  v=a['v'];b=m.flatten([k for k,r in m.items() if r['mat'] in ['coat','crest','brass','porcelain','pocket']])
  p=proj(v);d=nearest(v,b[0],tris(b[1]))[0]*K*1000
  if show:print(k,'min',round(d.min(),2), 'distance:',np.round([d[(p[:,2]>q)&(p[:,2]<q+28)].min(initial=500)for q in [336.,368.,400.,430.,460.]],2))
def v0():
 m=mainlocks(Model().load('fineline'))
 thickness(m)
 test(m)
 m.dump('curved',False)
if __name__=='__main__':v0()
