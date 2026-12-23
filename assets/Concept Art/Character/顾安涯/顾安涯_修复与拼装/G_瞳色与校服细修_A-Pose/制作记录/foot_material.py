"""Color and stitch designs in material space on the new UV islands."""
from shadefields_g import *
from functools import lru_cache
def dash(s,step,fill=.59):return R(abs((s/step+.5)%1.-.5),fill*.5+.064,fill*.5-.066)
def dye(base,rgb,f):base+=np.array(rgb)*f[:,None]
def tint(base,hex,f):base[:]=blend(base,rgb(hex),np.clip(f,0.,1.))
def arc_lookup(pt):
 d=arc(pt);dnew=np.linspace(0.,d[-1],round(d[-1]*5)+1)
 aug=CubicSpline(d,pt,bc_type='natural')(dnew)
 tree=cKDTree(aug)
 def distance(p):
  dd,j=tree.query(p,workers=4)
  return dd,dnew[j]
 return distance
def measures(a):
 h,w=a['grid'];q=a['q'];k=a['mat']
 # Angular coordinates are unwrapped inside each face so the knit or stitching crosses the seam.
 p=a['p'];ids=np.arange(len(p));flag=np.ones(len(ids))
 row=ids//w;col=ids%w
 if k in ['sock','moc']:
  row[-2:]=[0,h-1];col[-2:]=0
 if k=='saddle':
  j=a['vids'];row=(j//w)%h;col=j%w;flag[j>=h*w]=0.
 if k=='stay':
  row=row%h;flag[ids>=h*w]=0.
 u=col[q].astype(float)
 if k not in ['saddle','stay']:
  u=np.where((np.ptp(u,axis=1)>w*.5)[:,None]&(u<w*.5),u+w,u)
 v=row[q].astype(float)
 if k=='rib':v=np.where((np.ptp(v,axis=1)>h*.5)[:,None]&(v<h*.5),v+h,v)
 z=np.zeros(len(p));st=z.copy()
 if k=='leather':
  g=p.reshape(h,w,3)
  n=a['outer']
  dz=length(np.diff(g,axis=0))
  z[:n*w]=np.vstack([dz[:n-1][::-1].cumsum(0)[::-1],np.zeros(w)]).ravel()
  st[:n*w]=np.tile(arc(g[n-1]),n)
  flag[n*w:]=0
 if k=='sock':
  n=a['half']
  f=arcrows(p[:n*w].reshape(n,w,3))
  z[:-2]=np.repeat(np.r_[f[::-1],f],w)
  flag[n*w:]=0
 if k=='moc':st[:-2]=np.repeat(a['span'],w)
 return [p,a['attrs']['柔化法线'],np.stack([u,v],2).reshape(-1,2),np.c_[z,st,flag]]
def knit(a,dat,k):
 x,y,z,dx,dy,dz,col,row,dist,st,out=dat.T
 w=a['grid'][1]
 theta=TWOPI*col/w
 cuff=a['mat']=='rib'
 # Ribbing fades into a finer knit around the ankle, not into the shoe's color.
 phase=theta*32.+.16*np.sin(theta*4.+dist*.029)+.08*np.sin(theta*3.-dist*.034)
 z0=z if cuff else dist
 strand=np.sin(z0*3.91+np.cos(phase*3.4)*.761)
 c=tone(z,[0.,34.,73.,124.,198.,225.,238.,255.],
  ['e6e3dd','f4f0e9','fbf8f0','faf7ef','f6f5ef','f2f1ec','faf8f2','f6f5f1'])
 ripple=1.-.6*np.cos(phase)
 basic=.92*np.cos(phase)-.34*np.cos(2.*phase)+.19*np.sin(3.*phase)
 if cuff:
  amt=R(row,1.,4.)*R(row,17.,13.)
  dye(c,[6.,5.9,5.4],basic*amt)
  dye(c,[-19.,-17.,-14.],ga(row-5.,.75))
  dye(c,[6.,6.,6.],ga(row-3.,.81))
  dye(c,[-11.,-10.,-8.],ga(row-11.,.32)*dash(theta*32.,2.7,.56))
  dye(c,[-22.,-22.,-21.],R(row,15.,19.))
 else:
  amt=R(z,115.,224.)
  dye(c,[4.4,4.3,4.],basic*(.22+.85*amt))
  dye(c,[1.6,1.58,1.43],np.cos(phase*2.25)*ripple*R(z,95.,170.))
  dye(c,[-11.,-12.,-13.],R(z,208.,222.))
  # The color break beneath each compression fold follows the actual knit.
  side=R(np.sin(theta),.73,-.81)
  shift=.64 if k.endswith('.L') else -.27
  crease=z-127.-10.2*np.sin(theta+shift)-3.85*np.sin(3.*theta)
  higher=z-147.-13.6*np.cos(theta-.26*shift)
  for ax,loud,span in [(crease,1.,4.81),(higher,.22+.78*side,6.11)]:
   weight=loud*(.61+.39*side)*R(z,95.,131.)
   active=R(abs(ax/float(span)+.933),.898,.086)
   dye(c,[-24.,-25.,-23.],weight*(active*.67+.5*ga(ax+.739*span,.568*span)))
   dye(c,[6.7,6.5,6.5],weight*ga(ax-1.49,.63*span))
  dye(c,[-7.,-7.9,-8.],ga(z-193.+4.*np.sin(theta+.55),29.)*(.54+.55*np.sin(theta*12.)**2))
  toe=y+109.6-.035*x
  cap=R(toe,.98,-.43)
  heel=R(y,.0,35.)*R(z-.55*y,45.,25.)
  dye(c,[-6.,-6.,-5.],cap+heel)
  dye(c,[-15.,-16.,-15.],ga(toe-.03,.78)*R(z,25.,37.))
  dye(c,[-21.,-20.,-16.],ga(toe-1.8,.39)*dash(x,2.32,.6)*R(z,28.,41.))
  dye(c,[-8.,-9.,-8.],ga(z-.55*y-35.,.87)*R(y,3.,25.))
  dye(c,[-9.,-10.,-9.],R(z,28.,12.))
 dye(c,[1.63,1.47,1.32],strand+.31*np.sin(phase*6.+z0*.61))
 return np.clip(c,171,254)
def paint_shoe(a,g,guide):
 x,y,z,dx,dy,dz,col,row,dist,st,out=g.T;p=g[:,:3]
 mat=a['mat'];h,w=a['grid']
 grain=np.sin(x*4.1+.91*z)*np.cos(y*3.16+x)*np.sin(z*5.7-y)+.37*np.sin(6.1*z+1.64*x)+.29*np.cos(x*4.5-y*3.4)
 X=abs(x)
 if mat=='leather':
  # A very dark green-brown leather. No window reflections are baked into the base color.
  c=tone(z,[0.,12.,23.,45.,68.,91.,112.],['21211d','292721','36332b','36352d','323128','32332a','444236'])
  upper=R(row,a['outer']+3.,a['outer']-2.)
  rim=R(row,a['outer']-4.,a['outer'])*R(row,a['outer']+7.,a['outer']+4.)
  collar=R(dist,7.1,4.48)
  dye(c,[-6.1,-5.7,-5.6],R(X,25.,45.)*R(y,-118.,-47.))
  dye(c,[12.,9.,6.],R(z-baseplate(y),14.,18.)*R(z-baseplate(y),32.,17.))
  dye(c,[4.1,3.6,1.3],ga(y+129.,15.)*R(dz,.3,.9))
  # Stamped toe apron with fine thread inside the raised welt.
  sel=(y<-65.)&(z>37.)&(row<a['outer']+1.)
  if sel.any():
   dd,along=guide(p[sel]);v=c[sel]
   above=R(dz[sel],.57,.88)
   dye(v,[-23.,-20.,-16.],ga(dd,2.21))
   dye(v,[-13.,-10.,-8.],ga(dd-3.18,.38)*(.34+.66*above))
   tint(v,'907b57',ga(dd-3.17,.31)*dash(along,3.62,.67)*(.24+.58*above))
   dye(v,[5.,5.,3.],ga(dd-4.03,.42))
   c[sel]=v
  # Welt at the collar, heel seam and the two curved side panels.
  taper=R(z,34.,44.)*R(z,94.,84.)
  stay=y-62.1-11.*R(z,34.,94.)
  arch=y+42.1-.52*(z-25.)
  for edge in [arch,stay]:
   fade=R(X,15.,27.)*R(z-deck(y),1.,5.)*R(dist,5.,9.)
   dye(c,[-25.,-22.,-16.],ga(edge,.66)*fade)
   dye(c,[11.,9.,7.],ga(edge-.96,.55)*fade)
   dye(c,[-11.,-11.,-9.],ga(edge-2.62,.52)*fade)
   tint(c,'837154',ga(edge-2.71,.252)*fade*dash(z,3.4,.63)*.79)
  tint(c,'29251f',.54*collar)
  dye(c,[-24.,-21.,-14.],ga(dist-5.41,.47))
  dye(c,[21.,19.,14.],ga(dist-4.69,.59))
  dye(c,[-14.,-12.,-10.],ga(dist-3.24,.36))
  tint(c,'806c4a',ga(dist-3.19,.273)*dash(st,3.57,.61)*.86)
  tint(c,'302920',R(row,a['outer']+3.,a['outer']+7.))
  tint(c,'2b211d',R(row,a['outer']+6.,a['outer']+16.))
  dye(c,[13.,12.,8.],rim)
 elif mat=='saddle':
  c=tone(z,[36.,46.,63.,75.,95.],['28241e','353228','3b392f','39372d','3f3b31'])
  pts=g[:,6:8];u=pts[:,0];v=pts[:,1]
  r=np.minimum(u,w-1.-u);d=np.minimum(v,h-1.-v)
  shade=ga(d-1.45,.97)+ga(r-.54,1.04)
  dye(c,[-16.,-15.,-11.],shade)
  dye(c,[13.,12.,9.],ga(d-2.28,.51))
  # A short slit in the saddle and burnished, stitched edges.
  line=ga(d-3.,.29)*R(r,1.,3.)*dash(u+.06*v-.2,1.5,.72)
  tint(c,'967950',line*.771)
  dye(c,[-12.,-12.,-11.],ga(r-2.,.54))
  tint(c,'8c7858',ga(r-2.,.261)*dash(v-.86,1.9,.68))
  den=np.maximum(abs(u-w//2)-6.7,abs(v-11.)-2.37)
  dye(c,[-21.,-19.,-17.],ga(den,.63))
  dye(c,[9.,8.,7.],ga(den-.79,.57))
  tint(c,'2e251e',R(out,.81,.18)*.97)
 elif mat=='moc':
  c=np.zeros_like(p)+[50.,47.,36.]
  theta=col*TWOPI/w
  dye(c,[17.,16.,12.],R(np.sin(theta),.1,.91))
  dye(c,[-10.,-10.,-8.],ga(np.cos(theta),.26))
  tint(c,'8f784b',ga(np.cos(theta)-.13,.17)*dash(st,3.64,.66)*.61)
 elif mat=='stay':
  c=np.zeros_like(p)+[46.,42.,35.]
  d=np.minimum(col,w-1-col)
  dye(c,[8.,6.,6.],ga(d-.9,.66))
  dye(c,[-15.,-12.,-9.],ga(d-2.34,.53))
  dye(c,[-9.,-8.,-7.],ga(col-5.,.39))
  tint(c,'917a58',ga(d-2.26,.31)*dash(z,3.42)*.66)
 elif mat=='rubber':
  d=z-baseplate(y)
  c=tone(d,[0.,.58,2.,4.63,5.88,8.45,9.,9.86,11.6,12.36,13.],
   ['28251f','302d28','302e28','201e1b','322f29','36332a','262019','4c4233','4c4538','372d22','27231e'])
  dye(c,[18.,14.,9.],ga(d-10.62,.44))
  dye(c,[-9.,-7.,-4.],ga(d-7.7,.36))
  dye(c,[11.,10.,7.],ga(d-5.1,.31))
  # Wavy diagonal grooves, two inset rails under the ball and a toe pad.
  underside=R(dz,-.29,-.77)
  pattern=(y-.39*X+.005*x*x)%6.2
  pads=R(y,-144.,-124.)*R(y,-34.,-52.)*R(X,42.,31.)
  dye(c,[-14.,-13.,-12.],ga(pattern-2.,1.12)*pads*underside)
  dye(c,[9.,9.,8.],ga(pattern-3.12,.55)*pads*underside)
  dye(c,[-5.,-5.,-4.],ga((y+3.)%4.-2.,.5)*R(y,-114.,-138.)*underside)
 elif mat=='lowheel':
  c=tone(z,[0.,.61,1.21,4.6,5.12,5.96,14.7,18.,19.],['26241f','312e26','292621','322f29','1f1c19','3c3429','473b2e','332c25','211a14'])
  dye(c,[7.,6.,5.],np.sin(z*5.8+.15*np.sin(x*.7))*R(z,5.34,7.1))
  dye(c,[-12.,-10.,-10.],R(dz,-.3,-.77)*ga((y+.34*X)%5.2-2.6,.96))
 else:raise ValueError(mat)
 dye(c,[2.85,2.6,2.02],grain)
 return np.clip(c,8.,180.)
def skin(m):
 a=m[NEWLEG]
 name='F_手足与短袜'
 tex=np.array(Image.open(F_DIR/'贴图'/(name+'.png')))
 vis=np.zeros(tex.shape[:2],'u1')
 v=a['v']
 # Repaint only the replaced section. Above the ribbed hem the old leg and the old hand atlas stay in place.
 for y,x,p in raster(a,[v],len(tex),np.where(v[a['q']][:,:,2].min(1)<265.)[0]):
  X,Y,Z=p.T
  col=tone(Z,[15.,30.,60.,90.,109.,157.,212.,240.,264.],['e79c7f','f3b28e','f7b993','f9c19b','f4b890','fbc99d','fbca9d','f9c79a','fbce9e'])
  dye(col,[3.,-8.,3.],R(Y,-79.,-141.)*R(Z,70.,37.))
  change=R(Z,263.,249.)
  tex[y,x]=np.rint(blend(tex[y,x].astype(float),col,change)).astype('u1')
  vis[y,x]=(Z<254.)
 write_maps({'F_手足与肤色':tex},8.,vis)
def main(res=4096):
 m=Model().load('footao')
 guide=arc_lookup(next(a['center'] for a in m.values() if a['mat']=='moc'))
 for key,name in [('P','P_白棉短袜'),('G','G_乐福鞋')]:
  start=time.time()
  tex=np.full((res,res,3),[39,36,32] if key=='G' else [244,241,235],'u1')
  vis=np.zeros((res,res),'u1')
  for k,a in m.items():
   if a['atlas']!=key:continue
   vals=measures(a)
   for patch in a['charts']:
    for y,x,g in raster(a,vals,res,patch):
     colors=knit(a,g,k) if key=='P' else paint_shoe(a,g,guide)
     assert np.all(np.isfinite(colors)),k
     tex[y,x]=np.rint(colors).astype('u1');vis[y,x]=1
  write_maps({name:tex},round(15.*res/4096.),vis)
  print(name,vis.sum(),round(time.time()-start,2),flush=True)
 skin(m)
if __name__=='__main__':main(int(sys.argv[1]) if len(sys.argv)>1 else 4096)
