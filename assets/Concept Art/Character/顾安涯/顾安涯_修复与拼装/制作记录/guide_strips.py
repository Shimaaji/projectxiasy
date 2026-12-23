"""Long-form high poly partitions in registered head units. Angles and guide
boundaries follow measured furrows, with x corrections at overhanging tips."""
from high_routes import *
from scipy.interpolate import CubicSpline
# One row per transverse cut through the registered high head. In order:
# crown centre to fall 1..6, temple, cheek, fringe.
CUTS=np.array([
 [965,22,34.8,48,62,89,111,141.9,156.6,167.],
 [950,20.9,33,46.2,60,86,108.3,134.8,150.1,161],
 [935,19.6,32.4,45.6,59,84,109,130.5,145.8,155.3],
 [905,18.5,31,45.1,59,82,105.6,125,142.,151],
 [870,18.1,30.2,45.2,59.1,80,101.5,121,135.6,147.],
 [842,18.2,30.1,45.,59.2,78.6,99,118.75,132.1,145.],
 [802,18.4,30.2,44.8,59.8,77,95.5,115.5,128.1,141.6],
 [762,18.9,30.2,45,60.1,76,93,111,123,138.5],
 [740,19.3,30.1,45,60.2,75.1,91.4,108,119.7,133.],
 [700,19.6,30,44.2,60.5,73.8,88.4,102,113,131.],
 [655,19.8,29.,42.8,60.2,72.3,85.2,96.2,106.2,131.],
 [610,20.,28.,42.2,59.6,70,82.6,92,99.4,131.],
 [560,19.,25.1,41.9,59.,69.6,80.4,88.,95.6,131.],
 [480,16.,24.8,40.2,57.8,69.2,78,85.2,94,131.],
 [411,13.8,24.2,38.5,56.8,69,75,81.5,100,133.],
 [330,12.8,23.4,36.2,50.,56,69.,79,104,133.],
 [245,11.9,22.5,33.5,46.1,55.7,68.5,78.8,114,144],
 [150,13,21.2,32.2,44.2,55.2,69,79,130,155],
 [70,13.75,19,30.8,42.,55,67,79,140,155]],float)
# The lower folds fan from subdominant grooves on the broad rear arc.
CUTS[8:15,4:7]=np.array([[59.7,74.3,91.4],[58.7,71.9,88.4],
 [57.,70.4,85.2],[55.8,68.,82.6],[53.8,65.,80.4],
 [52.4,61.,75.1],[51.6,57.6,69.6]])
cutsfn=PchipInterpolator(CUTS[::-1,0],CUTS[::-1,1:],axis=0)
def cuts(z):return cutsfn(np.clip(z,70.,965.))
# Points in the sagittal part, in depth order. Their X rises on one side only.
ROOTS=np.array([47.,29.,12.,-6.,-38.,-65.,-102.,-131.])
TOP=np.array([[0.,*ROOTS],
 [14.,51.,35.,17.,-1.,-37.,-66.,-103.,-132.],
 [31.,60.,43.,24.,6.,-38.,-68.,-104.,-134.],
 [50.,80.,52.,34.,14.,-34.,-66.,-104.,-136.],
 [82.,116.,74.,51.,26.,-21.,-57.,-104.,-137.],
 [135.,158.,112.,85.,56.,0.,-42.,-102.,-137.]])
topfn=CubicSpline(TOP[:,0],TOP[:,1:],axis=0,bc_type='natural')
# Front parting and the asymmetrical opening of the eyebrow. The two cheeks
# flank a smaller fan of independent locks swept from behind the part.
FRINGE=np.array([
 [958.,-12,-9,-6,-3,-1.5,1.9,4.,6.8,9.,12.],
 [946.,-38.,-26.,-17.,-10.,-5.,6.,14.,20.,29.,38.],
 [935.,-58.,-40.,-31.,-20.,-9.,12.,23.,32.,44.,58.],
 [919.,-79.,-57.,-44.,-28.,-13.,18.,34.,42.,59.,79.],
 [900.,-98.,-73.,-54.,-33.,-17.,22.,42.,53.,71.,100.],
 [870.,-113.,-85.,-66.,-39.,-21.,28.,53.,64.,84.,115.],
 [840.,-122.,-94.,-73.,-43.,-23.,31.,59.,74.,92.,124.],
 [813.,-126.,-98.,-77.,-46.,-23.,31.,61.,82.,96.,127.],
 [793.,-129.,-99.,-78.,-46.,-22.,30.,60.,86.,99.,128.],
 [777.,-130.,-100.,-75.,-43.,-20.,27.,58.,91.,102.,130.],
 [758.,-129.,-96.,-75.,-40.,-15.5,22.,54.,96.,105.,129.],
 [740.,-123.,-95.,-75.,-40.,-15.,21.,54.,96.,103.,125.]],float)
def tabinterp(tab):return PchipInterpolator(-tab[:,0],tab[:,1:],axis=0)
fringefn=tabinterp(FRINGE)
def fringe(z):return fringefn(-np.clip(z,740.,958.))
# Lower outer and interior turns read from axial sections of the high FBX.
# Values are (z, posterior edges, lateral turning edge).
LOWER=np.array([
 [650,55,86,120,158,185,190],
 [590,58,83,120,161,189,198],
 [534,56,76,121,161,188,205],
 [480,50,76,122,161,185,212],
 [420,45,78,122,166,188,221],
 [335,42,80,122,174,202,233],
 [250,40,81,119,178,213,242],
 [190,43,81,118,177,215,247],
 [148,45,80,117,170,212,246],
 [110,45,82,113,160,207,241],
 [74,44,83,107,147,193,222],
 [46,40,80.5,101,139,181,214],
 [21,32,80,122,162,189,202],
 [0.,20,66,96,133,160,194],
 [-15,8,39,72,102,138,170]],float)
lowfn=tabinterp(LOWER)
def low(z):return lowfn(-np.clip(z,-15,650))
def classes(p):
 xx,y,z=p.T;x=abs(xx);theta=np.degrees(np.arctan2(x,y+15.));d=np.hypot(x,y+15.)
 id=np.zeros(len(z),'i2')
 # Work around the crown. Use angle high on the cranium and follow x on
 # the lower fall, avoiding collapse to a point where the staff passes inside.
 C=cuts(z);T=topfn(np.minimum(x,135.))
 rear=np.zeros(len(z),'i2')
 for j in range(8):
  score=(theta-C[:,j])*2.4
  line=T[:,j]-y
  w=R(z,935.,970.)
  if j==0:line=x-curve(y,[41,47,56,69,86,105,128,152],[0.,.1,12,24,39.7,44,48,52])
  elif j in (1,2,3):line=np.where(x<.05,score,line)
  a=score*(1.-w)+line*w
  if j<6:
   xout=low(z)[:,j]
   thick=curve(z,[18,100,290,441,552,655],[140.,149.,143.,127.,112.,112.])
   k=[.03,.04,.04,-.025,-.32,-.05][j]
   alt=x-xout-k*(y-thick)
   if j==4:alt=np.maximum(alt, (curve(z,[0,50,120,240,340,450,585],[109,106,103,101,91,66,47])-y)*1.25+(x-xout)*.38)
   if j==5:alt=np.minimum(alt+2.,curve(z,[10,95,203,328,425,568,632],[107.,90,86,74,68,43,14])-y)
   wt=R(z,647.,403.) if j<3 else R(z,624.,407.)
   a=a*(1.-wt)+alt*wt
  rear+=(a>0).astype('i2')
 # On the underside of the fall, follow a common longitudinal frame.
 inner=(z<659)&(x<175)&(y>10)
 B=low(z)
 narrow=curve(z,[-15,84,209,348,481,566,666],[.99,.99,.97,.94,.92,.89,.91])
 b=(x[:,None]>B*narrow[:,None]).sum(1)
 use=inner&(y<curve(z,[0,196,382,483,578,660],[122,139,112,94,62,48])-x*.11)
 rear[use]=b[use]
 rear[(z<579)&(y>0)&(rear>6)]=6
 rear[(z<572)&(y<-5)]=7
 rear[(z<395)&(y>=0)&(x>low(z)[:,-1]+4)]=6
 rear[(z<605)&(x<145)&(y<-16)]=7
 # The nape joins the glTF face in the source. It remains a neutral label.
 face0=(z<823.)&(z>587.)&(x<141.)&(y<25.)&(d<radial(z,theta,'skull')+4.9)
 face0|=(z>575.)&(z<687.)&(x<95)&(y<10.)
 face0|=(z>618.)&(z<768.)&(x<104)&(y<0.)&(y>-face(xx,z,'head_f')-4.9)
 face0|=(z>692)&(z<764)&(y>=-68)&(x<148)&(y<=25)&(d<radial(z,theta,'skull')+7.)
 # Lateral return where an angular cut no longer follows an overhang.
 # Each physical ring below its separation height stays in the same strip.
 h0=curve(z,[0,98,195,298,348,420,494,547,609,664,710],[81,77,82,79,74,65,54,34,7,-8,-15])
 xc=curve(z,[0,92,205,295,382,448,510,574,612,665,713],[118,170,202,197,184,171,155,144,140,138,123])
 h1=curve(z,[40,108,185,291,362,426,496,553,600,660,710],[113,128,133,121,114,105,93,86,81,79,80])
 x0=curve(z,[-15,0,21,42,67,95,147,185,240,300,360,451,530,610,685],[145,151,164,174,187,199,213,216,214,208,199,183,176,165,162])
 x1=x0+.37*(h1-y)
 w=R(z,447.,607.)
 x1=(1.-w)*x1+w*(186.+.38*(y-54.))
 under=z<617
 rear[under&(rear>=4)]=4
 rear[under&(x>x1)]=5
 rear[under&(x>xc)&(y<h0)]=6
 rear[(z<530)&(z>365)&(x>xc-10)&(y<curve(z,[355,418,489,536],[75,70,55,36]))]=6
 rear[under&(z<353)&(x>xc-25)&(y<h0+3.)]=6
 rear[(z<699.)&(z>225.)&(x<xc)&(y<-4.)]=7
 rear[(z<700.)&(z>=610.)&(y<0.)&(x>=xc)&(theta>cuts(z)[:,6])&((x<168.)|(y<-35.))]=7
 rear[(z<727.)&(z>623.)&(x>85.)&(x<curve(z,[621,659,683,709,736],[144,144,146,144,141]))&(y<5.)]=7
 rear[(z<580.)&(x<144.)&(y<-16.)]=7
 rear[(z<492.)&(y<0.)&(x<153)]=7
 acrit=curve(z,[262,324,358,390,428,464,512,565,606,637,664,677,688,699,710,720],[233,223,217,211,202,192,177,163,146,143,142,144,147,152,159,166])
 hh=curve(z,[264,344,387,425,460,513,557,626,681,708],[77,73,66,61,52,43,27,2,-10,-14])
 active=(z>237.)&(z<711.)&(y<hh)&(x>95.)
 rear[active&(x>acrit)]=6
 rear[active&(x<=acrit)&(y<-2.)]=7
 rear[active&(x<=acrit)&(y>=0.)&(x>x0-4)&(z<519)]=5
 rear[(z<671)&(z>627)&(x<142.)&(x>100)&(y<8.)]=7
 # Remove forehead and facial cues from the colour readout.
 face0|=(z>619.)&(z<742.)&(x<65)&(y<0.)
 face0|=(z>619.)&(z<741.)&(x<109.)&(y<-59)&(y>-face(xx,z,'head_f')-7.8)
 face0|=(z>680.)&(z<773.)&(x>87)&(x<144.)&(y<27)&(y>-72.)&(theta>89.)&(x<112.+19.*G(z-721,35.))&(y>-47.)
 face0|=(z>673.)&(z<765.)&(x<90)&(y<0.)&(y>-face(xx,z,'head_f')-8.5)
 # Front fan starting behind the two sweeping locks at the part.
 f=fringe(z);side=np.where(xx<0,-1,1);s=side<0
 front=((x<np.where(s,-f[:,0],f[:,-1]))&(y<-76.)&(z>735.)&(z<951.))
 front|=(z>=681.)&(z<759.)&(y<-117.)&(x>62.)&(x<131.)
 front&=(z<925.)|(y<-np.interp(z,[925,940,958],[135.,140.,144.]))
 front&=~((z<772.)&(y>-116.)&(x>91.))
 front&=z>=755.
 cheeks=(z>=681.)&(z<768.)&(x>73.)&(y<-119.)&(x<132.)
 label=1+rear*side
 label=label.astype('i2')
 label[front]=20+(xx[front,None]>f[front,1:-1]).sum(1)
 cheeks&=(z<756.)|(x>99.)
 label[cheeks]=np.where(s[cheeks],20,28)
 temple=(z<824.)&(z>643.)&(x>86)&(x<134.)&(y<-85)&(y>-118)&(theta>119.)
 label[temple]=np.where(s[temple],30,31)
 label[face0]=40
 label[(x<78.)&(y<0.)&(z<742.)&(z>606)]=40
 # Remaining fringe points, below the brow arch.
 fringe0=(z<755.)&(z>=741.)&(y<-149.)&(x<70.)&(-y>face(xx,z,'head_f')+5.8)
 label[fringe0]=20+(xx[fringe0,None]>f[fringe0,1:-1]).sum(1)
 for sideid in [9,-7]:label[label==sideid]=28 if sideid==9 else 20
 return label
PALETTE=['#f3ad73','#53bfa7','#919de8','#dc7990','#85ae77','#debe59','#6aaccf','#d185bb',
 '#f4c084','#82b9d4','#cd8796','#89c686','#8c9bdd','#50bbab','#e88f72','#7badc8','#bccf88']
def rgb(hexcol):return [int(hexcol[j:j+2],16) for j in (1,3,5)]
def tint(L):
 m=np.full((len(L),3),[216,206,194],dtype='u1')
 for i in range(-7,10):m[L==i]=rgb(PALETTE[i+7])
 for i,j in enumerate([0,1,2,3,5,6,4,2,0,9,13,12]):m[L==i+20]=rgb(PALETTE[j])
 return m
def partition(force=False):
 v,f=scan()
 pth=TMP/'guide_ids.npy'
 if force or not pth.exists():
  codes=np.concatenate([classes(v[p].mean(1)) for p in np.array_split(f,18)])
  np.save(pth,codes)
 else:codes=np.load(pth)
 return v,f,codes
def plot(force=False):
 v,f,c=partition(force)
 n=norm(v,f);col=tint(c)
 for p,angles,w,h,mid,H in [('assign',[(0,0),(78,0),(180,0),(-143,0)],426,744,(0.,0.,496.),1044.),('part',[(0,0),(51,0),(0,90)],478,476,(0,-8.,826.),420.)]:
  pix=[ridges(v,f,n,a,e,w,h,mid,H,col) for a,e in angles]
  save(p,np.hstack(pix))
if __name__=='__main__':plot(True)

