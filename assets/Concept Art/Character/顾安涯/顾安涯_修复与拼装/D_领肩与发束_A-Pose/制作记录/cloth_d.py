"""Material-space design of the long sleeve folds and the tapered shoulder reflection.
Red is the tone index, green is the influence, blue is the strength of the little sky reflection.
Use the actual final shirt geometry and its primary UVs. Never sample the artwork here."""
from frame_d import *
from paint_gu import tessel,padding
from palette import gauss,edge
def fac(x,a,b):return np.clip((x-a)/(b-a),0.,1.)
def palette(p,n):
 x,d,t=proj(p).T;X=abs(x)
 sg=np.sign(x);sun=(x>0).astype(float)
 # Across the front of the assembled sleeve, from inset seam to outside edge.
 upper=curve(t,[312,345,368,388,418,442,478,511,548,585,640,702,736,766],
   [145,147,154,161,172,183,199,215,238,259,292,329,344,356])
 width=curve(t,[312,345,365,405,441,469,540,616,666,706,725,757,775],
   [43,35,39,51,74,73,71,76,77,78,77,76,75])
 u=1.-(upper-X)/width
 v=R(d,50,8)
 # A quiet shadow on the underside. Keep the window reflection asymmetric.
 outer=R(u,.46,1.)
 light=R(t,727.,412.)
 elbow=R(t,392.,444.)*R(t,608.,545.)
 inner=R(u,.36,-.2)
 tone=81.+8.*sun+outer*(12.+16.*sun)-inner*(6.+3.*elbow)
 tone+=R(t,451.,396.)*(9.+14.*sun+6.*R(u,-.18,.7))
 tone-=R(t,397.,443.)*R(t,554.,485.)*(8.+9.*R(u,.82,.26))
 tone+=R(t,576.,726.)*(5.-8.*sun)
 # Planes and triangular cloth creases run continuously over the surface of the sleeve.
 def turn(x0,y0,x1,y1,w,bend,amount,shade):
  r=(X-x0)/(x1-x0)
  height=(1.-r)*y0+r*y1+r*(1.-r)*bend
  dist=t-height
  tail=R(r,-.06,.25)*R(r,1.21,.9)
  thick=w*(.11+.89*R(r,.0,.97))
  wedge=R(dist,-1.05,1.08)*R(dist-thick,1.3,-1.1)
  below=gauss(dist-thick-7.,6.8)
  # Small darker triangular facet opening with the fold.
  return tail*R(n[:,1],.19,-.53)*(amount*wedge+amount*.16*gauss(dist-thick*.53,thick+.7)-shade*below)
 tone+=turn(119.,420.,190.,454.,9.2,1.0,22.+48.*sun,15.)
 tone+=turn(137.,454.,228.,528.,10.5,-4.4,21.+42.*sun,13.)
 tone+=turn(201.,544.,257.,581.,11.6,-9.,9.+17.*sun,8.)
 tone+=turn(137.,426.,186.,487.,4.6,7.8,4.+5.*sun,4.)
 tone+=(6.+13.*sun)*R(u,.68,.86)*R(t,503.,473.)*R(t,428.,454.)
 tone+=sun*R(t,549.,602.)*R(.672*(t-590.)+234.-X,2.,-1.)*8.1
 tone+=R(u,.12,.52)*(gauss(u-.51,.097)*3.4+5.*R(t,661.,700.))
 tone-=7.*gauss(u-.06,.083)*R(t,557.,619.)
 # A bright sliver rotates away on the outside of the sleeve.
 back=R(n[:,1],.82,.06)
 tone+=R(u,.88,1.025)*(.29+.71*sun)*(33.+12.*R(t,580.,488.))
 mask=R(u,-.21,.162)*R(t,336.,380.)*R(t,765.,705.)*R(X,98.,135.)
 mask*=np.maximum(v,R(u,.69,1.)*R(d,59.,39.))*back
 cuff=(X-267.)*.498-(t-738.)*.866
 mask*=1.-.65*R(t,678.,719.)
 # The upper edge casts a triangular shadow next to a sliver of gold.
 capline=340.7+.282*(X-94.4)
 plane=t-capline
 cap=R(X,67.,99.)*R(t,414.,368.)*R(plane,53.,17.)*R(d,52.,4.)
 shadow=R(t-(.64*(X-122.)+365.),1.3,-2.3)
 rim=R(plane,9.,-1.3)
 vcap=88.+sun*(43.+15.*R(X,101,127))+12.*R(X,88.,165.)
 vcap+=(8.+33.*sun)*shadow+rim*28.
 vcap-=14.*gauss(X-138.+.3*(t-369.),1.8)
 tone=tone+(vcap-tone)*cap
 mask=np.maximum(mask,cap*.79)
 # Blue-green light placed across the left waist and blade of the hip.
 blue=R(-x,66.,103.)*R(t,472.,540.)*R(t,761.,696.)*R(d,5.,-31.)
 outside=curve(t,[478.,535.,576.,608.,658.,697.,750.],[112.,104.,92.,91.,109.,124.,145.])
 rim=R(-x-outside,-11.,-1.5)*R(-x-outside,7.,3.)
 blue*=np.maximum(rim*.79,R(X-.64*(t-589.)-73.,1.7,4.1)*R(t,620.,601.)*R(X,114.,100.))
 tone=np.clip(tone,33.,222.)
 return np.c_[tone/255.,np.clip(mask,0,1),np.clip(blue,0.,1.)]
def scarf(a,dim=2048):
 q=a['q'];uv=a['uv'];v=a['v']
 coords=tessel(uv).reshape(-1,2)*[dim,-dim]+[-.5,dim-.5]
 p=np.c_[coords,np.zeros(len(coords))];ix=np.arange(len(p),dtype='i').reshape(-1,3)
 idx,z,wt=zrender(p,ix,dim,dim);del z
 pix=np.zeros((dim,dim,3),'u1')
 tri=tris(q);nor=norm(v,tri)
 x,y,z=v.T
 valid=(np.abs(x)>35)&(z>586)&(z<994)
 ys,xs=np.nonzero((idx>=0)&valid[tri].any(1)[idx])
 for i in range(0,len(ys),165000):
  yy,xx=ys[i:i+165000],xs[i:i+165000]
  gather=tri[idx[yy,xx]];basis=wt[yy,xx,:,None]
  p=(v[gather]*basis).sum(1);n=unit((nor[gather]*basis).sum(1))
  f=palette(p,n)
  pix[yy,xx]=np.clip(f*255+.5,0.,255).astype('u1')
 pix=padding(pix,idx>=0,7)
 Image.fromarray(pix).save(TX/'M_制服明暗.png',compress_level=4)
if __name__=='__main__':
 m=Model().load('styled');scarf(m[CNAME])
