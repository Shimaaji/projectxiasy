from parts import *
from ophtha import *
def hand(d,m):
 v,q,_=d.get(6)
 q=q[~np.isin(q,1298).any(1)&~((q==171).any(1)&(q==172).any(1)&(q[:,2]==q[:,3]))]
 q=np.vstack([q,[[170,171,172,173],[170,173,176,176]]])
 v,q=clean(v,q)
 x,y,z=v.T
 msk=np.maximum(ramp(np.linalg.norm(v-[-242,-8,571.5],axis=1),4,1),ramp(np.linalg.norm(v-[-308.2,37.5,580.4],axis=1),4,1))
 v=lap(v,q,.53*msk,9)
 loop=boundary(q)[0]
 p=v[loop];ctr=p.mean(0)
 direction=unit(np.array([.48,.01,.877]))
 v,q,a=tail(v,q,loop,[p+direction*9,ctr+direction*13+(p-ctr)*.93])
 v,q=close_center(v,q,a)
 v,q=quadrify(v,q,.42,2)
 x,y,z=v.T
 # soften faceted ends and ease the scanned knuckles
 v=lap(v,q,.37*ramp(z,607,577),6)
 v,q=formfix(v,q)
 for s,xside in ((1,'R'),(-1,'L')):
  m.add('03 手.'+xside,'hands',v*[s,1,1],q if s==1 else flip(q),side=xside)
 ring(m,v*[-1,1,1],flip(q))
def ring(m,v,q):
 o=np.array([297.0,32.15,594.0]);N=unit(np.array([.80,.526,-1.0]))
 A=unit(np.cross(N,[0,0,1]));B=np.cross(N,A);basis=np.array([A,B,N])
 p=(v-o)@basis.T
 def section(z):
  pc=slice3(p,tris(q),z)[:,:2]
  ps=pc[np.linalg.norm(pc,axis=1)<8]
  return ps
 cen=section(0).mean(0)
 t=np.arange(44)*2*pi/44;a=np.array([np.cos(t),np.sin(t)]).T
 def rad(z):
  w=section(z)-cen
  return np.interp(t,np.arctan2(w[:,1],w[:,0]),np.linalg.norm(w,axis=1),period=2*pi)
 r=np.max([rad(z) for z in np.linspace(-1.2,1.2,17)],0)
 from scipy.ndimage import gaussian_filter1d
 r=gaussian_filter1d(r,2.3,mode='wrap')+.18
 r+=max(0,np.max(np.array([rad(z) for z in [-1,0,1]])-r)+.055)
 sec=[(.17,-1.19),(.50,-1.19),(.75,-1.08),(.82,-.89),(.82,-.68),(.76,-.60),(.76,-.49),(.82,-.43),(.84,.61),(.84,.88),(.76,1.09),(.52,1.19),(.17,1.19),(.033,1.10),(0,.88),(0,-.86),(.038,-1.1)]
 g=np.stack([xyz(*(cen+(r[:,None]+w)*a).T,z)@basis+o for w,z in sec])
 rv,rq=squaremesh(g,True,True)
 m.add('04 暗银戒 · 左手小指','silver',rv,rq,uv2=uvgrid(*g.shape[:2],loop=1),ringCenter=(o+cen@basis[:2]).tolist(),axis=N.tolist())
def legs(d,m):
 v,q,_=d.get(2);loops=boundary(q)
 for b in loops[3:]:
  assert len(b)==4
  q=np.vstack([q,b[::-1]])
 for i,b in enumerate(loops[:3]):
  p=v[b];cen=p.mean(0)
  if i==2:
   v,q,l=tail(v,q,b,[cen+(p-cen)*.98+[0,0,6],cen+(p-cen)*.83+[0,0,10]])
  else:
   # keep the foot continuous into the shoe
   s=np.sign(cen[0]);ang=np.unwrap(np.arctan2((p[:,1]-20)/39,(p[:,0]-cen[0])/25))
   ang2=np.linspace(0,np.sign(np.mean(np.diff(ang)))*2*pi,len(b),endpoint=False)
   ang2+=np.median(ang-ang2)
   r=np.c_[np.cos(ang2),np.sin(ang2),np.zeros(len(b))]
   target=np.array([86*s,14,43])+r*[23,42,0]
   target[:,2]+=9*r[:,1]
   v,q,l=tail(v,q,b,[p*.52+target*.48,target,np.array([86*s,12,37])+r*[20,39,0]+r[:,1:2]*[0,0,10]])
  v,q=close_center(v,q,l)
 v,q=quadrify(v,q,.34,2)
 x,y,z=v.T
 v[:,0]-=np.sign(x)*(abs(x)-86)*.072*ramp(z,84,64)
 # Remove the buried waist protrusions while preserving scan leg contours.
 v[:,1]-=ramp(z,594,713)*ramp(y,20,60)*7.5
 v[:,1]+=ramp(z,651,735)*ramp(y,-20,-45)*4
 v=lap(v,q,.24*ramp(z,490,660),2)
 v,q=formfix(v,q)
 m.add('02 腰腿与短袜','legs',v,q)
def jacket(d,m):
 v,q,_=d.get(8);x,y,z=v.T
 mask=lambda s:((x*s>30+(s==1))&(x*s<82+(s==1))&(y<-21)&(z>831)&(z<910))[q].any(1)
 r=q[~mask(1)];p=flip(q[mask(-1)])
 a=boundary(r)[0];b=boundary(p)[0]
 cost=cdist(v[a]*[-1,1,1]+[1.2,0,0],v[b]);ai,bi=linear_sum_assignment(cost)
 assert len(a)==len(b)==54 and len(np.unique((ai+bi)%len(a)))==1
 j=np.arange(len(v))+len(v)
 j[b[bi]]=a[ai]
 v=np.vstack([v,v*[-1,1,1]+[1.35,0,0]])
 q=np.vstack([r,j[p]])
 # remove the hidden sleeve caps
 x,y,z=v.T;cc=(abs(x)>200)&(np.hypot((abs(x)-240)*.877+(z-651)*.48,y-14)<8)&(z<675)
 q=q[~cc[q].any(1)&(q!=26).all(1)];v,q=clean(v,q)
 for b in boundary(q):
  p=v[b];cen=p.mean(0);s=np.sign(cen[0])
  if abs(cen[0])<150:continue
  direction=unit(np.array([.48*s,0,-.877]))
  c0=np.array([240*s,14,651])
  r=p-c0;z0=r@direction;perp=r-z0[:,None]*direction
  r1=unit(perp)*20.45
  v,q,a=tail(v,q,b,[p*.63+(c0+r1-4*direction)*.37,c0+r1-4*direction,c0+unit(perp)*19.4-7*direction])
 v,q=quadrify(v,q,.31,2)
 x,y,z=v.T
 # Reduce voxel pattern on the broad panels, retaining seam and lapel edges.
 limb=ramp(abs(x),104,140)*ramp(z,675,715)
 v=lap(v,q,.21*limb,3)
 for xyz0,r0 in [((0,-12.6,959),7),((25,-70,851),8),((-25,-70,851),8),((2,-65.5,695),2.7),((46,-16.6,932.3),3.5)]:
  w=ramp(np.linalg.norm(v-xyz0,axis=1),r0,r0*.45)
  v=lap(v,q,.46*w,11)
 v=fair(v,q)
 v,q=formfix(v,q)
 m.add('05 西装与衬衫领','coat',v,q)
def neck_face(d,m):
 v,q,_=d.get(2);x,y,z=v.T
 r=q[~((abs(x)<27)&(z>649)&(z<670)&(y<-65))[q].any(1)]
 c=comp(to_tri(r));q=r[c[r[:,0]]==np.argmax(np.bincount(c))]
 loops=boundary(q)
 for b in loops[2:]:q=np.vstack([q,b[::-1]])
 # ring of orbicularis; preserve the cheek and jaw. Closed lips, lifted corners.
 b=loops[0];a=v[b]
 t=np.arange(56)
 angle=np.interp(t,[0,3,9,18,27,33,36,46,56],[-.17,0,.69,pi/2,pi-.69,pi,pi+.17,1.5*pi,2*pi-.17])
 C=-np.cos(angle);S=np.sin(angle)
 rows=[]
 for rad,h,bias,forward in [(27,9,658.7,0),(25,5.1,658.7,1.45),(23.7,2.7,658.3,2.0),(23.1,1.2,658.,1.7),(22.7,.36,658.,.6)]:
  xx=rad*C
  zz=bias+4.*C**4+h*S
  yy=-145.3+6.65*(xx/24)**2-(zz-658.)*.62-forward*(1-C**2)
  rows.append(xyz(xx,yy,zz))
 # The cut has dense lateral poles. Distribute its vertices tangentially before bridging.
 v[b]=a*.48+(v[np.roll(b,1)]+v[np.roll(b,-1)])*.26
 v,q,l=tail(v,q,b,rows)
 # bridge the slit, two triangle corners absorbed in corner subdivision
 j1=(np.arange(29)+3)%56;j2=(3-np.arange(29))%56
 for i in range(28):
  face=list(dict.fromkeys([l[j1[i+1]],l[j1[i]],l[j2[i]],l[j2[i+1]]]))
  q=np.vstack([q,face+[face[-1]]*(4-len(face))])
 b=loops[1]
 # a two-edge pinch in the source nape loop is relaxed into an evenly spaced oval
 a=v[b].copy();t=(np.arange(24)-1)*2*pi/24
 e=xyz(53*np.sin(t),-52*np.cos(t)-4,656-18*np.cos(t)+8*np.sin(t)**2)
 v[b]=(a*.25+e*.75)
 rows=[]
 for z0,w,h,cy,j in [(644,54,53,3,16),(632,55,53,6,11),(617,55,52,10,6),(598,55.4,51.5,13,2),(578,56,51.5,14,0),(558,56,51,15,0),(537,54,51,16,0),(513,51,48,17,0),(493,46,43,17,0)]:
  rows.append(xyz(w*np.sin(t),cy-h*np.cos(t),z0-j*np.cos(t)))
 v,q,l=tail(v,q,b,rows)
 v,q=close_center(v,q,l)
 v,q,eyeids=eye_rings(v,q)
 v,q=clean(v,q)
 x,y,z=v.T
 # low frequency forehead and cheek corrections are calculated in the next pass
 v,q=quadrify(v,q,.36,2)
 x,y,z=v.T
 v=lap(v,q,.29*ramp(z,680,635)*ramp(y,-102,-60),4)
 v[:,1]+=ramp(v[:,2],910,943)*ramp(v[:,2],972,961)*ramp(v[:,1],-59,-112)*ramp(abs(v[:,0]),57,15)*14
 v=place(guided_face(v),'h')
 x,y,z=v.T
 v[:,0]*=1-.119*ramp(z,1004,988)
 v[:,1]+=(17-y)*.054*ramp(z,1004,979)
 for xyz0,r0 in [((0,33,1024),16),((58.6,1,1065),6),((-58.6,1,1065),6)]:
  w=ramp(np.linalg.norm(v-xyz0,axis=1),r0,r0*.48)
  v=lap(v,q,w*.57,10)
 v,q=formfix(v,q)
 mouth_r=ramp(abs(v[:,2]-1018.7),4,1.8)*ramp(abs(abs(v[:,0])-10.55),3.6,.6)*ramp(v[:,1],-54,-58)
 v=lap(v,q,mouth_r*.52,8)
 v=fair(v,q)
 m.add('01 头型与颈部','face',v,q,eyeids=eyeids)
if __name__=='__main__':
 b=Scan('b0');h=Scan('h0')
 m=Model();hand(b,m);legs(b,m);jacket(b,m);neck_face(h,m)
 m.dump('core')
