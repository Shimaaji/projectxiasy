"""Two perspective-consistent iris print blocks with a separately sampled reflection layer. Horizontal coordinates are shared across eyes."""
from work_g import *
def iris(uv,s):
 x=(uv[:,0]-.5)*2;z=(uv[:,1]-.505)*2
 r=np.hypot(x,z);a=np.arctan2(x,-z)
 ring=R(r,.871,.969);low=R(z,.17,-.58)
 # dusk above, smoky mulberry in the center, warm violet near the lower lid
 base=tone(z,[-1.,-.77,-.58,-.39,-.14,.02,.21,.43,.62,1.],
  ['975972','996c7c','9b758b','906f82','796574','6b5965','594a53','48363c','392c31','35262a'])
 def tint(rgb,f):base[:]+=np.asarray(rgb)*f[:,None]
 def wash(c,f):base[:]=blend(base,rgb(c) if isinstance(c,str) else c,np.clip(f,0,1))
 def spot(h,k,w,d):return ga(x-h,w)*ga(z-k,d)
 # Broken, hand-placed iris planes. Only the lower arc collects the indirect light.
 phi=a+.03*np.sin(3.*a+.1*s)
 shadow=R(z+.09*x*x-.081*s*x,.145,.176)
 wash('433442',.19*shadow)
 tint([8.,13.,20.],spot(-.506,.036,.227,.416)+.44*spot(.37,-.014,.361,.256))
 tint([15.,8.,16.],spot(.093,-.644,.477,.269))
 tint([-12.,-9.,-14.],ga(r-.68,.19)*R(z,-.039,.169))
 spokes=.58*np.sin(14*phi+.51*s)+.39*np.cos(28*phi+.42)+.3*np.sin(45*phi-.1*s)+.19*np.cos(72*phi+.51*s)+.107*np.cos(112*phi-.52)
 support=R(r,.35,.58)*R(r,.94,.768)*R(z,.215,-.234)
 tint([8.5,6.4,8.],spokes*support)
 for angle,width,start,stop,delta in [(-1.24,.135,.66,.896,10.),(-1.08,.026,.54,.79,-14.),(-.94,.05,.56,.83,12.),(-.88,.018,.66,.77,14.),(-.71,.018,.57,.85,18.),(-.55,.16,.71,.79,9.),(-.42,.062,.52,.763,-12.),(-.19,.025,.52,.83,14.),(.09,.143,.43,.89,9.),(.45,.024,.54,.76,17.),(.62,.066,.56,.84,-14.),(.7,.016,.55,.89,13.),(1.06,.084,.5,.89,10.),(1.27,.11,.63,.82,-19.)]:
  span=R(r,start-.08,start+.06)*R(r,stop+.018,stop-.12)
  tint([.69,.51,.79],delta*R(abs(phi-angle-.004*s),width+.012,width*.47)*span)
 track=r+.022*np.cos(2.2*a+.4*s)
 glint=R(z,-.22,-.67)*R(np.cos(a*3.61+.19),-.84,.22)
 tint([25.,15.,25.],ga(track-.741,.067)*glint)
 tint([24.,13.,31.],ga(track-.762,.012)*glint)
 tint([24.,15.,19.],ga(r-.831,.018)*R(z,-.142,-.602)*R(np.cos(5.32*phi+.8*s),.26,.73))
 wash(tone(z,[-.83,-.38,.19,.62],['955966','794453','4b2d37','32242c']),R(r,.858,.968)*.83)
 wash('452939',R(r,.949,.986)*(.63+.33*R(z,-.72,-.19)))
 tint([15.,8.,15.],ga(r-.935,.015)*R(z,-.17,-.689))
 # An upright oval with a mildly tapered lower end. The under-rim is lit by the iris.
 xp=x+.012*s-.008*z
 q=np.hypot(xp/(.294+.026*z),(z-.123)/.425)
 wash('533148',R(q,1.38,1.025)*.37)
 tint([25.,8.,25.],ga(q-1.076,.078)*R(z,-.07,-.32))
 wash(tone(z,[-.334,-.238,.085,.257,.57],['623b48','563f46','443b40','3d3337','30272b']),R(q,1.041,.981))
 wash('413339',R(q,.984,.931)*R(z,-.19,.028)*.51)
 tint([16.,9.,16.],ga(q-.939,.023)*R(z,-.118,-.343))
 tint([13.,14.,15.],spot(-.09,.107,.408,.18))
 tint([7.,12.,16.],spot(-.54,.121,.204,.153))
 # Only a few tiny lozenges and edge specks, at different heights on the two irises.
 for h,k,w,d,clr,opacity in [(-.54,-.441,.026,.021,'eac1b7',.78),(-.601,-.414,.008,.012,'ffecda',.58),(.513,-.466,.017,.027,'f1bbe0',.74),(.313,-.639,.011,.013,'ffd7ef',.83),(-.271,-.654,.014,.012,'f7bcc9',.5)]:
  f=np.hypot((x-h+.014*s)/w,(z-k-.02*s)/d)
  wash(clr,R(f,1.125,.67)*opacity)
 return np.clip(base,0,255)
def sparkle(u,v):
 x=(u-.5)*2;z=(v-.505)*2
 def stone(h,k,w,d,p=2,tilt=0.,trans=.17):
  dx=x-h;dz=z-k
  rr=(np.abs((dx+tilt*dz)/w)**p+abs((dz-tilt*dx)/d)**p)**(1./p)
  return R(rr,1.+trans,1.-trans)
 low=stone(.064,-.625,.178,.12,2.17,.225,.214)*.692
 low+=.089*stone(.012,-.667,.132,.065,2.8,.033,.19)
 low+=.067*stone(.12,-.604,.064,.062,2.6,.4,.311)
 low+=.32*stone(.175,-.57,.031,.031,2.,.02,.16)
 low+=.186*stone(-.021,-.69,.038,.019,2.,.138,.37)
 low+=.122*stone(-.046,-.579,.029,.028,2.,.64,.23)
 fog=ga(x-.056,.246)*ga(z+.632,.158)
 low+=.089*fog
 # a tiny window reflection above the pupil, and an offset companion
 xg=.106;yg=.314
 glint=.37*stone(xg,yg,.066,.056,2.6,-.14,.41)
 glint+=.68*stone(xg+.003,yg,.044,.048,2.4,-.1,.126)
 glint+=.59*stone(xg+.009,yg+.01,.023,.023,2.,.13,.12)
 glint+=.42*stone(xg+.081,yg-.053,.014,.013)
 glint+=.28*stone(xg-.112,yg+.018,.016,.017)
 glint+=.089*ga(x-xg,.117)*ga(z-yg,.135)
 wave=R(z-.054*x+.17*x*x,.081,.097)*R(z,.32,.145)
 halo=wave*R(abs(x),.851,.541)*(.43+.31*R(x,.11,-.33))*R(np.cos(7.*x+z*2.),-.99,-.49)
 sheen=.31*stone(-.589,.084,.135,.036,2.53,.35)+.22*stone(-.436,.137,.040,.031,2.7,.35)
 sheen+=.18*stone(.629,.034,.183,.036,2.2,-.397)
 return q8(np.stack([low,glint,.37*halo+.74*sheen,fog],axis=-1))
def lashcolor(k,g):
 u,z=g.T
 if '上眼线' in k:
  # Smooth line weight and a break in the top edge keep the eyelid from reading as flat brown tape.
  x=u+.053*(.5-z)*R(u,.2,.84)
  k0=ga(x-.53,.31)*ga(z-.6,.49)
  c=tone(u,[0.,.056,.168,.466,.734,.908,1.],['996042','684630','3b2b23','30231f','2d201c','3a2822','37211c'])
  c+=np.array([34.,34.,19.])*k0[:,None]*(.71+.29*np.cos(7.*x)[:,None]**2)
  brush=(R(z,.79,.931)*R(u,.16,.335)*R(u,.74,.58))
  c+=np.array([17.,14.,10.])*brush[:,None]
  for mid,w,level in [(.226,.012,-16.),(.27,.018,5.),(.316,.013,10.),(.338,.012,-7.),(.383,.049,13.),(.496,.022,-14.),(.60,.01,9.),(.677,.017,-9.),(.75,.022,6.)]:
   c+=np.array([1.,.94,.69])*(ga(x-mid,w)*level*ga(z-.636,.286))[:,None]
  c+=np.array([27.,22.,12.])*(ga(z-.583,.073)*R(x,.364,.377)*R(x,.426,.413))[:,None]
  return c
 return tone(u,[.0,.33,.77,1.],['8a5840','4b3229','3c2922','3b2822']) if '眼尾' in k else tone(u,[0.,.8,1.],['392720','38241e','50342c'])
def build(m,size=1536):
 # Preserve all UVs. Rebuild just the two iris islands. Keep the other facial parts at their original texels.
 tex=np.array(Image.open(F_DIR/'贴图'/'B_眉眼与表情.png'))
 res=len(tex);vis=np.zeros((res,res),'u1');guard=np.zeros_like(vis)
 for k,a in m.items():
  if a['mat']=='lash':
   v=world(a);w=a['q'][0].max()-1
   h=len(v)//w
   us,zs=np.meshgrid(np.linspace(0.,1.,w),np.linspace(0.,1.,h))
   for y,x,dat in raster(a,[np.c_[us.ravel(),zs.ravel()]],res):
    tex[y,x]=np.rint(lashcolor(k,dat)).astype('u1');vis[y,x]=1
   continue
  if a['mat']!='iris':
   if a['mat'] in ('brow','smalllash','lash','tear','lid','nose','smile'):
    for y,x,_ in raster(a,[a['v']],res):guard[y,x]=1
   continue
  f=a['uvs']['draw'].reshape(-1,2)
  s=1. if k.endswith('.L') else -1.
  for y,x,dat in raster(a,[f],res):
   tex[y,x]=np.rint(iris(dat,s)).astype('u1');vis[y,x]=1
 assert not np.any((cv2.dilate(vis,np.ones((15,15),'u1'))==1)&(guard>0))
 write_maps({'B_眉眼与表情':tex},7.,vis)
 t=(np.arange(size)+.5)/size
 u,v=np.meshgrid(t,1.-t)
 write_maps({'K_虹膜下光':sparkle(u,v)})
 print('Iris samples:',vis.sum(),'reflection',size)
if __name__=='__main__':build(read_m())
