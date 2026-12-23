"""Seam topstitch, compression, twill and knitted details in the original, untwisted pattern."""
from drape_g import *
from cuff_pattern import CUFF_TURN,CUFF_CENTER
from palette import path,edge
from foot_material import dash,dye,tint
def woven(c,p,strength=1.):
 x,y,z=p.T
 weave=x*2.82-1.51*y+z*2.51
 cross=x*3.13+y*.81-z*2.31
 pigment=(np.sin(weave*2.68+.43*np.sin(cross*2.5))+.51*np.sin(weave+.53*z)*np.sin(cross*4.69)+.38*np.sin(.85*cross))
 # Shallow twill visible in a close-up but quiet at the full A-Pose scale.
 dye(c,[1.84,1.79,1.52],strength*pigment)
def sewn(c,d,ar,amp,thread=.309,step=2.339,light=1.,dec=1.):
 g=amp*ga(d,thread)
 dye(c,[-17.,-18.,-12.],g*dec)
 dye(c,[6.,6.,4.],ga(d+.327,thread*.92)*amp)
 dye(c,[24.,23.,14.],light*g*dash(ar,step,.63))
def suit_tint(c,p,v):
 x,y,z=p.T;X=abs(x-.37)
 face=R(y,16.,-6.)
 X0=abs(x)
 back=R(y,19.,45.)
 torso=R(X,107.,84.)
 S=np.sign(x)
 # Follow concealed garment darts, not the perspective of the view.
 soft=frontpanel(p)
 truefold=np.clip(1.19*soft,-3.3,4.2)
 dye(c,[3.66,3.656,2.42],truefold*torso*(.66+.94*back))
 tR=R(z,640.,682.)*R(z,912.,846.)
 dart=X-curve(z,[641,683,719,741,786,821,887],[66,59,53,50,47,49,58])
 fade=tR*face*(1.-R(z,705.,719.)*R(z,745.,737.))
 dye(c,[-14.,-14.,-8.],ga(dart+.44,1.12)*fade)
 sewn(c,dart-1.45,z-X*.091,fade*.59)
 # Side seam, rear darts, small bar tack above the vent.
 backdart=X-curve(z,[649.,708.,760.,807.,844.,902.],[61.,55.,46.,43.,48.,64.])
 patch=back*R(z,882.,810.)*R(z,645.,659.)*torso
 dye(c,[-17.,-19.,-11.],ga(backdart,.486)*patch)
 dye(c,[10.,11.,6.],ga(backdart-.794,.533)*patch)
 sewn(c,backdart+1.44,z-X*.093,patch*.39)
 seam=x-.4
 yin=back*R(z,957.,928.)*R(z,707.,738.)
 dye(c,[-9.,-10.,-8.],ga(seam,1.15)*yin)
 sewn(c,seam+1.84,z,yin*.747)
 dart=abs(x)-.29*(715.-z)
 slit=R(z,720.,708.)*back*R(z,640.,650.)
 dye(c,[-14.,-14.,-9.],ga(dart,1.32)*slit)
 dye(c,[21.,21.,13.],ga(dart-1.54,1.61)*slit)
 sewn(c,dart-4.,z,slit*.8)
 flap=R(X,115.,97.)
 trim=R(z,709.,690.)*flap
 bottom=curve(X,[0,23,33,53,77,100,111],[649.,648.45,648.3,650.,653.1,657.6,660.5])
 st=z-bottom
 sewn(c,st-5.24,x-.84*y,trim*R(X,26.,38.)*.83)
 dye(c,[-12.,-12.,-6.],ga(st-3.94,.447)*trim*R(X,25.,39.))
 dye(c,[7.,8.,4.],ga(st-2.28,.913)*trim)
 # Slight roll, channel and topstitch on the real pocket flap.
 side=X-(48.-.174*(z-739.))
 top=740.3+(X-47.)*.09-z
 low=z-716.7-(X-50.)*.135
 inside=np.minimum.reduce([top,low,side])
 patch=R(y,2.,-10.)*R(X,96.,86.)
 dside=R(side,-.79,2.52)*patch
 dye(c,[-25.,-24.,-18.],ga(low+2.28,1.63)*dside)
 dye(c,[-14.,-15.,-11.],ga(inside+.24,.774)*patch)
 dye(c,[12.,12.,7.],R(inside,.35,2.62)*patch*R(low,23.,5.))
 dye(c,[-13.,-14.,-7.],ga(low-2.88,.47)*patch*R(side,.2,3.))
 sewn(c,inside-3.01,np.where(side<np.minimum(top,low),z+side*.166,x+.351*y*S),patch,thread=.37,step=2.18,light=1.32)
 # Button loop edges and shadows anchored to their two buttons.
 line=np.interp(z,[647,656,665,674,690,699,717,734,774,805,813,819,824,830],[27.9,13.2,8.3,5.7,3.2,3.8,6.1,6.8,6.6,5.9,5.5,3.1,1.,1.])
 border=R(z,826.,815.)*R(z,684.,704.)*R(y,-2.,-46.)
 sewn(c,x-line+3.22,z,border*.92,step=2.59)
 dye(c,[-12.,-12.,-9.],ga(x-line-.89,1.13)*border)
 for z0 in (805.,741.):
  axis=z-z0
  radial=np.hypot(x+3.87,axis+.84)
  eye=R(x,-3.,-6.)*R(x,-15.,-13.)*face
  dye(c,[-14.,-16.,-9.],ga(radial-5.86,2.59)*face)
  dye(c,[-27.,-27.,-18.],ga(axis,.44)*eye)
  dye(c,[16.,17.,11.],ga(abs(axis)-.76,.35)*eye*(.84+.38*np.cos(x*11.)))
  dye(c,[-21.,-21.,-14.],ga(axis,1.01)*ga(x+13.74,.391)*face)
 # Sleeve vent and buttonhole stitch. The cuff has been rotated into camera since this pattern was cut.
 u=(X0-240.)*.48-(z-651.)*.877
 h=(X0-240.)*.877+(z-651.)*.48
 s=np.arctan2(y-14.,h+2.)*25.-CUFF_TURN
 wrist=R(X,155.,208.)*R(u,-72.,-34.)
 dye(c,[2.,2.,2.],R(u,-45.,-38.)*wrist)
 amp=wrist*R(u,-53.,-44.)
 line=s-7.14-u*.015
 dye(c,[-39.,-41.,-23.],ga(line,.626)*amp)
 dye(c,[13.,15.,8.],ga(line-1.,.49)*amp)
 sewn(c,line+1.42,u,amp*.97)
 sewn(c,u+5.26,s,wrist*.86)
 dye(c,[-19.,-21.,-12.],ga(u+45.,.598)*ga(line,1.91)*wrist)
 for pos,phi in CUFF_CENTER:
  s1=s-phi
  g=u-pos-.045*s1
  rad=np.hypot(g-.66,s1-.82)
  zone=R(s1,-.5,1.)*R(s1,7.04,5.83)*wrist
  dye(c,[-38.,-41.,-23.],ga(g,.354)*zone)
  dye(c,[21.,22.,13.],ga(abs(g)-.694,.351)*(.81+.27*np.sin(s1*8.9))*zone)
  dye(c,[-24.,-23.,-13.],ga(rad-4.86,2.04)*wrist)
 # Upper armscye.
 armhole=X-np.interp(z,[862.,902.,941.,959.],[82.,87.,96.,99.])
 topweight=R(z,851.,878.)*R(z,951.,938.)*R(y,28.,-4.)
 dye(c,[-18.,-19.,-12.],ga(armhole,.839)*topweight)
 dye(c,[11.,12.,7.],ga(armhole-1.07,.55)*topweight)
 sewn(c,armhole+1.76,z-y*.17,topweight*.77)
 # Inner shoulder seam, inside of the sleeve and long tailored edge.
 under=R(h,-6.,-22.)*R(u,-3.,-12.)*R(u,-272.,-220.)*R(X,95.,111.)
 inner=y-curve(u,[-280.,-235.,-204.,-161.,-128.,-84.,-27.,-2.],[18.,21.,21.,22.,20.,17.,15.,14.])
 dye(c,[-21.,-22.,-14.],ga(inner,.46)*under)
 sewn(c,inner-1.14,u,under*.66)
 dye(c,[-17.,-18.,-11.],ga(inner-1.62,.46)*under)
 return c
def collars(c,p,v):
 x,y,z=p.T;X=abs(x-.37)
 # The two halves of the welt turn rather than meeting with a hard mitre.
 face=R(y,13.,-1.3)*R(z,815.,826.)*R(X,74.,67.)
 inside,outer=lapelpath(X,z)
 line=path(X,z,[(2.5,823.),(8.,830.3),(15.15,840.21),(29.,860.37),(41.25,880.18),(52.25,900.6),(62.,919.94),(45.92,932.25)])
 upper=path(X,z,[(46.,934.24),(62.45,940.71),(54.64,953.77),(45.,963.01),(39.7,967.96)])
 dl=np.minimum(line,upper)
 trim=face*R(z,820.,828.)*R(z,968.,955.)
 body=face*R(inside,-.11,1.77)*R(outer,.6,3.6)
 dye(c,[-16.,-16.,-8.],ga(dl-2.34,.993)*trim)
 dye(c,[-16.,-15.,-12.],ga(dl-3.48,1.41)*trim*R(outer,2.,-2.))
 dye(c,[23.,25.,13.],R(dl,1.785,1.24)*trim)
 dye(c,[11.,12.,9.],ga(dl-1.05,.331)*trim)
 dye(c,[7.,7.,3.],R(dl,5.67,11.6)*body)
 sewn(c,dl-3.451,z*.88+X*.56,body*.99,thread=.36,step=2.064)
 sewn(c,inside-1.42,z,face*R(z,830.,853.)*R(z,961.,938.)*.76)
 # Notch seam and the small, still closed, buttonhole near the button side.
 notch=path(X,z,[(29.,950.2),(48.,932.3)])
 dye(c,[-12.,-13.,-8.],ga(notch,.75)*body)
 sewn(c,notch-1.26,X*.707-z*.707,body*.66)
 eye=R(x,34.7,36.3)*R(x,46.7,45.2)*face
 slit=(z-912.)+.19*(x-41.)
 old=ga(X-42.2+.65*(z-916.),.493)*face*R(z,906,911)*R(z,913,911)*R(x,24,34)
 dye(c,[21.,22.,14.],old)
 dye(c,[-35.,-36.,-19.],ga(slit,.394)*eye)
 dye(c,[21.,21.,13.],ga(abs(slit)-.63,.31)*eye*(.79+.32*np.cos(x*10.36)))
 dye(c,[-17.,-18.,-11.],ga(slit,.75)*ga(x-35.68,.32)*eye)
 # Vest, with a shallow rib that follows each arm of the V.
 a=curve(X,[0,4,10,16,22,26,33],[905.,909.1,916.3,925.3,936.4,944.1,958])
 b=curve(X,[0,4,10,16,22,26,33],[891.,893.4,898.2,903.1,910.9,918.5,932.])
 top=a-z;low=z-b
 knit=R(inside,.41,-.37)*face*R(z,829.,837.)
 rib=knit*R(low,-.41,.21)*R(top,.15,.73)
 warp=X+.32*top
 yarn=np.sin(2.05*warp)
 dye(c,[4.92,5.05,3.8],rib*(yarn+.38*np.cos(4.10*warp)))
 dye(c,[-13.,-13.,-9.],ga(low+.85,1.61)*knit)
 dye(c,[8.,8.,5.],ga(low-1.4,.59)*rib)
 dye(c,[-11.,-13.,-9.],ga(top-.52,.617)*knit)
 dye(c,[7.,10.,.4],knit*R(top,.43,3.))
 dye(c,[3.,3.,1.93],knit*np.sin(x*4.-.018*z+.15*np.sin(z*3.21))*R(low,0.,-5.))
 sewn(c,top-1.7,warp,rib*.562)
 # Front placket and subtle pearl-white seam. Keep the cast under each collar point.
 strip=curve(z,[908,923,944,958],[5.65,5.69,6.06,7.14])
 shirt=knit*R(top,1.,-.731)
 dye(c,[-13.,-13.,-11.],shirt*ga(X-strip-.32,.74)*R(z,957.,947.))
 sewn(c,X-strip+1.34,z,shirt*.89)
 dye(c,[5.,6.,10.],R(c[:,1],135.,214.)*R(z,894.,938.))
 for pos in [952.457,919.124]:
  dye(c,[-26.,-24.,-18.],ga(np.hypot(x+.01,z-pos+.8)-2.69,1.53)*shirt)
 x0,d,t=proj(v).T
 folded=path(X,z,[(7.25,959.8),(10.3,954.),(12.32,945.8),(13.2,938.1),(13.6,933.36),(14.36,932.7),(15.25,933.27),(19.93,939.5),(24.64,946.3),(29.02,954.87),(30.,962.)])
 mask=R(z,926.,934.)*R(y,19.,5.)*R(c[:,1],141.,204.)*R(X,7.,12.)
 sewn(c,folded-1.47,z+.18*X,mask*.629,thread=.353,step=1.81,light=1.19)
 dye(c,[-11.,-13.,-12.],mask*ga(folded,.73))
 return c
def apply_coat():
 m=rigged()
 a=m[COAT];name='D_制服上装'
 tex=np.asarray(Image.open(F_DIR/'贴图'/(name+'.png'))).copy();res=len(tex)
 vis=np.zeros((res,res),'u1')
 for y,x,g in raster(a,[a['org']['paintRest'],a['v']],res):
  p=g[:,:3];v=g[:,3:];c=tex[y,x].astype(float)
  suit_tint(c,p,v)
  mask=(p[:,2]>805.)&(abs(p[:,0])<80.)
  if mask.any():c[mask]=collars(c[mask],p[mask],v[mask])
  woven(c,p,.512)
  tex[y,x]=np.clip(np.rint(c),14,255).astype('u1')
  vis[y,x]=1
 write_maps({name:tex},11.,vis)
 print('jacket atlas',vis.sum())
if __name__=='__main__':apply_coat()
