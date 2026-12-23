"""Contact and grain dye on the embroidered patch and the shirt cuffs."""
from insignia_g import *
from fabric_g import woven,sewn,dye,tint,dash
def woven_crest(a,x,b):
 u,t=x.T
 s=2.*u-1.;X=abs(s)
 margin=np.minimum.reduce([.5-.5*X,t,1-t])
 c=tone(t,[-.02,.02,.17,.58,.92,1.02],['292e22','374326','495734','52613a','55613a','444f32'])
 dye(c,[-19.,-18.,-9.],ga(margin,.027))
 # Pressed tracks on the felt, including the small areas where the stem changes direction.
 edges=b['金边']['art'].reshape(-1,12,2).mean(1)*[11.,29.]
 from scipy.interpolate import CubicSpline
 points=np.vstack([edges,edges[0]])
 line=np.c_[s*11.,29.*t]
 d,ix=cKDTree(CubicSpline(arc(points),points,bc_type='periodic')(np.linspace(0.,arc(points)[-1],1901))).query(line)
 dye(c,[-21.,-22.,-12.],ga(d-.356,.613))
 dye(c,[74.,57.,24.],ga(d,.363))
 dye(c,[-21.,-17.,-9.],ga(d-1.076,.19)*R(margin,.046,.093))
 dye(c,[117.,90.,41.],ga(d-.887,.111)*R(margin,.056,.094))
 # Raised ears of wheat cast a small soft shadow on the green thread.
 dist=np.full_like(u,1.e3)
 for k,v in b.items():
  if v['mat']!='embroidery' or k=='金边':continue
  center=v['art'][:-2].reshape(-1,10,2).mean(1)*[11.,29.]
  fine=CubicSpline(arc(center),center)(np.linspace(0.,arc(center)[-1],222))
  d,ix=cKDTree(fine).query(line+[.093,.18])
  dist=np.minimum(dist,d)
 dye(c,[-34.,-32.,-16.],ga(dist,.82))
 tint(c,'a47f3b',ga(dist,.298)*.89)
 dye(c,[3.6,3.7,2.1],np.cos(t*419.+s*63.4)*np.sin(s*219.-t*383.))
 return c
def cuffDye(p,w):
 x,y,z=p.T
 u=(abs(x)-240.)*.48-(z-651.)*.877
 s=(w-13.)*2.648
 c=tone(u,[-7.,1.,5.,11.,15.8,17.46],['aaa17d','bdba9d','e7dfc5','f5f1df','f6eed1','ddd6be'])
 spot=ga(np.hypot(s+.42,u-9.37)-2.31,1.24)
 dye(c,[-44.,-42.,-37.],spot)
 edge=s-4.13+.08*(u-10.)
 dye(c,[-49.,-48.,-36.],ga(edge,.422))
 dye(c,[13.,13.,11.],ga(edge-.65,.491))
 sewn(c,edge-1.22,u,.81,thread=.29,step=1.64)
 dye(c,[-12.,-13.,-10.],ga(u-14.81,.4))
 sewn(c,u-14.1,s,.92,thread=.289,step=1.73)
 dye(c,[-51.,-47.,-37.],ga(u-9.05,.48)*ga(s-2.51,1.11))
 dye(c,[11.,11.,14.],ga(u-9.55,.305)*ga(s-2.82,1.21))
 woven(c,p,.61)
 return c
def old_dye(m,b):
 name='H_校徽与配件'
 old=np.array(Image.open(F_DIR/'贴图'/(name+'.png')))
 res=len(old);tex=old.copy()
 vis=np.zeros((res,res),'u1')
 for k in [CHEST,CREST]+[k for k in m if k.startswith('07 衬衣袖口')]:
  a=m[k]
  if k.startswith('07 '):
   j=np.arange(len(a['v']))%48;col=j[a['q']]
   col=np.where((col<20)&(np.ptp(col,axis=1)>29)[:,None],col+48,col)
   vals=[a['org']['paintRest'],col.ravel()]
  else:vals=[a['org']['art'],a['v']]
  for y,x,t in raster(a,vals,res):
   if k==CREST:c=woven_crest(a,t[:,:2],b)
   if k==CHEST:
    c=old[y,x].astype(float);u,g=t.T[:2];w=abs(u-.5)
    edge=np.minimum.reduce([.5-w,g,1-g])
    dye(c,[-11.,-12.,-6.],ga(g-.822,.021))
    dye(c,[-16.,-17.,-11.],ga(edge-.013,.041))
    # A seam around the top and a pocket-line below the welt.
    sewn(c,(g-.875)*45.,u*31.,.87)
    sewn(c,(edge-.065)*33.,w*28.+g*41.,.88)
    dye(c,[-13.,-13.,-8.],ga(((u-.474)/.287)**2+((g-.475)/.33)**2,.98))
    woven(c,t[:,2:],.84)
   if k.startswith('07 '):c=cuffDye(t[:,:3],t[:,3])
   tex[y,x]=np.clip(np.rint(c),10,255).astype('u1')
   vis[y,x]=1
 write_maps({name:tex},4.,vis)
def cord_colors(k,s):
 if k.startswith('07 '):
  x,y,z=s.T;r=np.hypot(x,y)/2.69
  c=tone(r,[0.,.46,.715,.752,.78,.84,.871,.967,1.],
     ['e2dec7','e4ddc3','c7bf99','b1a580','d1c4a0','f0e8c8','f5efd6','ede9d8','b6a781'])
  dye(c,[-23.,-18.,-6.],R(z,.44,.19))
  end=R(z,.165,.275)
  d=np.hypot(abs(x)-.763,y)
  tint(c,'827861',R(d,.359,.241)*end)
  dye(c,[-17.,-16.,-12.],ga(d-.331,.111)*end)
  dye(c,[21.,24.,17.],ga(d-.409,.098)*end)
  dye(c,[11.,14.,14.],ga(x+.79,.47)*R(z,.47,.72))
  tint(c,'b1ab97',R(abs(y),.212,.155)*R(abs(x),.719,.611)*end)
  tint(c,'fbf4df',R(abs(y-.048),.132,.047)*R(abs(x),.711,.519)*end)
  return c
 row,amp,side=s.T
 shade=(1.-amp)*.5
 c=tone(shade,[0.,.33,.56,.78,.934,1.],['74572a','916d31','b48232','cfa447','e4b355','f2c96b'])
 teeth=np.sin(row*19.6+1.243*side)+.36*np.sin(row*32.1-4.11*side)
 dye(c,[10.,9.,6.],teeth)
 dye(c,[-21.,-22.,-12.],ga(side-.391,.12))
 dye(c,[18.,14.,11.],ga(side+.43,.17))
 if k=='金边':
  dye(c,[-9.,-7.,-11.],ga(side-.787,.17))
  dye(c,[-6.,-5.,-2.],ga(row%1.52-.14,.11))
 return c
def glaze(m,b):
 res=1024;tex=np.full((res,res,3),[150,122,59],'u1');vis=np.zeros((res,res),'u1')
 for k,a in b.items():
  for y,x,t in raster(a,[a['pr']],res):
   c=cord_colors(k,t)
   tex[y,x]=np.clip(np.rint(c),10,255).astype('u1')
   vis[y,x]=1
 write_maps({'Q_麦穗与贝母':tex},9.,vis)
 old_dye(m,b)
if __name__=='__main__':glaze(Model().load('tailored'),Model().load('cords'))