"""Small-scale palm forms, the thumb pad and finger joints. All dimensions in F garment units."""
from drape_g import *
from transfer_g import encode
from fabric_g import dye,tint
SIDE=np.array([1.,1.,1.])
def handframe(s):
 forward=unit(np.array([.471,-.107,-.881]))
 down=unit(np.cross(forward,np.array([.651,.685,.48])))
 lateral=unit(np.cross(down,forward))
 return np.array([245.61,.622,652.45]),np.stack([lateral,forward,down])
def position(v,s):
 o,rot=handframe(s)
 return (v*[s,1,1]-o)@rot.T

def thumb_arc(x,y):
 # Broad metacarpal arc and two short, offset transverse creases on an open hand.
 a=(x-curve(y,[10.,15.,21.,27.,32.,38.,42.,46.],[-6.,-1.4,.87,.48,-.74,-4.4,-9.7,-14.4]))
 b=y-curve(x,[-17.,-10.,-4.,0.,6.,14.],[43.64,42.5,40.25,37.7,33.8,30.43])
 c=y-curve(x,[-13.,-6.,-1.,6.,12.,19.],[53.22,52.59,49.74,47.,46.8,46.43])
 return a,b,c
def profile(x,y,z):
 tilt=z-.273*x
 palm=R(tilt,.54,-4.76)
 top=R(tilt,.28,5.98)
 area=R(y,-2.,14.)*R(y,74.,51.)*R(x,26.,17.)*R(x,-24.,-17.)
 a,b,c=thumb_arc(x,y)
 thumb=R(y,46.,39.)*R(y,8.,20.)
 f=1.09*ga(x+10.,10.7)*ga(y-25.,13.)
 f+=1.26*ga(x-12.,7.49)*ga(y-30.,18.)
 f-=.91*ga(x-3.7,9.68)*ga(y-33.,9.1)
 f-=.69*ga(a,2.5)*thumb
 f-=.352*ga(b,2.13)*ga(x+3.,9.9)
 f-=.479*ga(c,2.86)*ga(x-5.,12.3)
 bones=0.
 for i,(x0,y0,r) in enumerate([(-13.67,58.,5.16),(-2.05,58.1,5.33),(9.43,54.8,4.93),(18.83,50.69,4.49)]):
  d=x-x0*(1.-.00945*(y0-y))
  bones+=.669*ga(d,r*.747)*ga(y-y0,5.32)
  bones+=.456*ga(d,2.04)*ga(y-y0+14.,13.61)
  f+=.75*ga(d,r)*ga(y-y0+3.,5.76)
 bones-=.413*ga(x-4.,7.18)*ga(y-32.,14.7)
 return (palm*f+top*bones)*area
def nails(v):
 # Match each short clear nail to its original nail bed in pattern space.
 x,y,z=v.T
 X=abs(x);nailX=X.copy()
 for _ in range(4):nailX=X+R(nailX,237,282)*R(z,634,573)*2.48
 pts=np.stack([nailX,y,z],1)
 ends=[([240.43,-6.91,571.13],[.353,.33,.87],[-.6,-.7,.14],4.35,5.2),([284.1,-13.46,543.81],[-.245,.29,.91],[.55,-.81,.26],3.26,4.75),([304.7,4.31,546.21],[-.35,.14,.95],[.55,-.804,.26],3.27,4.8),([310.6,26.4,562.86],[-.435,-.056,.89],[.59,-.79,.26],3.16,4.5),([308.2,38.1,580.67],[-.44,-.199,.88],[.72,-.67,.3],2.53,3.79)]
 r=np.full(len(pts),7.)
 inner=np.zeros(len(pts));lateral=inner.copy();along=inner.copy()
 for o,axis,normal,wd,ht in ends:
  axis=unit(np.asarray(axis));normal=unit(np.asarray(normal)-axis*np.dot(normal,axis))
  P0=pts-o
  t=P0@axis;s=P0@np.cross(axis,normal);dep=P0@normal
  d=(abs(s/wd)**2.35+abs((t-ht-2.35)/ht)**2.35)**(1/2.35)
  j=d<r;r[j]=d[j]
  inner[j]=R(dep[j],.35,1.92)
  along[j]=(t[j]-ht-2.35)/ht
  lateral[j]=s[j]/wd
 return r,inner,along,lateral
def tipfields(a,s):
 v=a['v']
 ft=np.zeros((len(v),5))
 ids=np.zeros(len(v),int)
 n=faces_normal(v,a['q'])
 for j,(key,w) in enumerate(a['sel'].items()):
  p1,p2,p3=[(14.98,30.8,5.6),(14.84,31.88,5.68),(15.46,34.62,5.88),(14.44,31.24,5.35),(12.11,25.61,4.56)][j]
  active=w>.5;ids[active]=j+1
  pv=v[active];c=pv.mean(0)
  axis=np.linalg.svd(pv-c,full_matrices=False)[2][0];axis*=-np.sign(axis[2])
  t=(pv-c)@axis
  depth=handframe(s)[1][2]*[s,1.,1.]
  if j==0:depth=np.array([-.657*s,-.754,0.])
  depth=unit(depth-axis*np.dot(depth,axis))
  width=unit(np.cross(depth,axis))*s
  nt=n[active]@depth
  d=pv@width-np.median(pv@width)
  ft[active]=np.c_[max(t)-t,d,nt,np.full(len(pv),p1),np.full(len(pv),p2)]
 return ft
def sculpt(m,s):
 key=GLOVE+sockside(s)
 a=m[key];v=a['v'];q=a['q']
 p=position(v,s)
 x,y,z=p.T
 n=faces_normal(v,q)
 origin=handframe(s)[1]
 base=profile(x,y,z)
 a['tips']=tips=tipfields(a,s)
 f,arc,facing,p1,p2=tips.T
 depth=R(facing,.02,-.63);up=R(facing,-.24,.51)
 place=R(p1,7.,10.)
 top=ga(f-p1,1.01)+.93*ga(f-p2,1.26)
 lower=ga(f-p1-1.61,1.29)+.88*ga(f-p2+1.21,1.46)
 dim=ga(arc,4.23)
 tongue=ga(f-6.1,3.22)*.21+.23*ga(f-.53*(p1+p2),4.47)
 d=dim*place*((.28*lower-.148*top)*up+(-.224*top+tongue)*depth)
 r,clear,along,width=nails(a['org']['paintRest'])
 nail=clear*R(r,1.01,.75)
 d+=clear*(.174*ga(r,.838)-.095*ga(r-.98,.188))
 dv=(base+d)[:,None]*n
 gaps,_,_=dist_to(m,'07 衬衣袖口.'+sockside(s),v)
 ring=np.full(len(v),60.)
 if s==1:ring,_,_=dist_to(m,RING,v)
 fade=R(gaps,.56,6.5)*R(ring,.612,2.81)
 dv=lap(dv,q,.38,2)*fade[:,None]
 trial=v+dv
 f=shapeq(trial,q);assert f.min()>.38,f.min()
 print(key,'max motion',length(dv).max().round(3),'min shape',f.min().round(3))
 a['ring']=ring
 a['v']=trial
 T=faces_normal(trial,q)
 N=(T*[s,1,1])@origin.T
 pal=R(N[:,2],.28,-.63)*R(y,111.,91.)
 a['attrs']['柔化法线']=unit(blend(a['attrs']['柔化法线'],unit(lap(T,q,.46,2)),.688))
 a['attrs']['手掌与甲面']=np.stack([pal,nail,R(ring,1.494,.034)],1)
 a['attrs']['光色参考位置']=proj(trial)
 a['sel']['指甲']=nail
 a['sel']['掌心']=pal*R(y,69.,48.)*R(y,5.,16.)
 a['sel']['指节']=place*R(top,.073,.87)
 a['handloc']=p
 a['orientation']=N
def bright(c,loc,normal,ft,old,ring):
 x,y,z=loc.T;n=normal[:,2]
 f,width,face,p1,p2=ft.T
 r,clear,along,across=nails(old)
 pal=R(n,.05,-.56);outer=R(n,-.05,.57)
 skin=pal*R(y,73.,49.)*R(y,-6.,13.)*R(x,-26.,-13.)*R(x,25.,17.)
 a,b,k=thumb_arc(x,y)
 # Two palm pads and broken, low contrast creases on the palm side.
 dye(c,[5.,-8.,-6.],skin*(ga(x+11.,10.7)*ga(y-24.,13.5)+.87*ga(x-14.,8.5)*ga(y-29.,17.6)))
 dye(c,[5.,4.,4.],skin*ga(y-41.,12.16)*ga(x-2.51,14.8))
 for dt,weight in [(a,.88*R(y,44.,35.)*R(y,8.,18.)),(b,.87*ga(x+2.,10.11)),(k,.74*ga(x-6.,13.2))]:
  w=.713*skin*weight
  dye(c,[-17.,-26.,-16.],ga(dt,.584)*w)
  dye(c,[-4.,-9.,-6.],ga(dt,1.85)*w)
  dye(c,[8.,12.,9.],ga(dt-1.111,.782)*w)
 for j,(x0,y0,r0) in enumerate([(-13.67,58.,5.16),(-2.05,58.1,5.33),(9.43,54.8,4.93),(18.83,50.69,4.49)]):
  d=x-x0*(1.-.00945*(y0-y))
  web=ga(d,r0)*ga(y-y0,4.)
  dye(c,[2.,-10.,-7.],web*(outer+.813*pal))
  dye(c,[3.,9.,9.],ga(d-.71,1.73)*ga(y-y0+1.,2.39)*outer)
  dye(c,[3.,4.,2.],ga(d,1.82)*ga(y-y0+16.,13.)*outer)
  dye(c,[-9.,-17.,-12.],ga(y-y0-3.2-.16*d,.612)*ga(d,3.49)*pal)
 palmTop=pal*R(y,-6.,3.)*R(y,22.,8.)
 dye(c,[-11.,-17.,-10.],ga(y-8.6+.181*x,1.12)*palmTop)
 dye(c,[4.,7.,6.],ga(y-9.73+.181*x,1.53)*palmTop)
 place=R(p1,5.,10.)
 inner=R(face,.13,-.56)
 fmask=place*ga(width,4.)
 joint=p1+.104*width+.034*width**2
 upper=p2-.157*width+.046*width**2
 for i,axis in enumerate((joint,upper)):
  zc=f-axis
  p=fmask*(inner+.27*outer)
  dye(c,[1.,-11.7,-6.4],ga(zc,3.07)*p)
  dye(c,[-17.,-22.,-15.],ga(zc,.436)*p)
  dye(c,[-8.,-12.,-7.],ga(zc-1.18,.41)*p*ga(width-.31,2.63))
  dye(c,[9.,10.,7.],ga(zc+1.37,.831)*p)
 dye(c,[5.,-12.,-6.],ga(f-5.,6.)*fmask*inner)
 dye(c,[4.,9.,7.],ga(f-6.,2.7)*ga(width-.44,2.31)*fmask*inner)
 # Nail bed and free edge. The gloss is view-dependent in the material.
 hue=R(r,1.01,.739)*clear
 dye(c,[-9.,-15.,-10.],ga(r-.966,.141)*clear)
 tint(c,'ffe8d4',R(along,-.48,-.844)*hue*.791)
 dye(c,[4.,-10.,-4.],hue*R(along,-.36,.41))
 dye(c,[8.,14.,12.],hue*ga(across-.38,.21)*ga(along+.03,.47))
 dye(c,[-34.,-37.,-28.],R(ring,1.37,.056))
 dye(c,[0.,-12.,-5.],R(ring,2.4,.672)*R(ring,.13,.67))
 return c
def tint_hand(m):
 a=next(TX.glob('F_*.png'))
 # The new arm colors come from the F original. Never accumulate edits on rerun.
 start=np.array(Image.open(F_DIR/'贴图'/'F_手足与短袜.png'))
 tex=np.array(Image.open(a));vis=np.zeros(tex.shape[:2],'u1')
 for side in ['L','R']:
  b=m[GLOVE+side]
  for y,x,t in raster(b,[b['handloc'],b['orientation'],b['tips'],b['org']['paintRest'],b['ring']],len(tex)):
   c=bright(start[y,x].astype(float),t[:,:3],t[:,3:6],t[:,6:11],t[:,11:14],t[:,14])
   tex[y,x]=np.clip(np.rint(c),8,255).astype('u1')
   vis[y,x]=1
 write_maps({a.stem:tex},6.,vis)
def hands():
 m=Model().load('pleats')
 for s in [1,-1]:sculpt(m,s)
 testboth(m)
 encode(m,[GLOVE+'L',GLOVE+'R'],'hands')
 tint_hand(m)
 m.dump('palm',False)
if __name__=='__main__':hands()