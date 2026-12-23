"""Sculpt a small number of tapered ridges and valleys in garment coordinates.
The garment uses interleaved strip subdivision with face-varying UVs."""
from weave_g import *
from shadefields_g import faces_normal
from functools import lru_cache
def pleat(t,w,roll=1.):
 u=t*roll/w
 return 1.03*ga(u+.43,.88)-.877*ga(u-.867,.722)+.115*ga(u-2.2,1.21)
def arms(v):
 x,y,z=v.T;X=abs(x);sg=np.sign(x)
 u=(X-240)*.48-(z-651)*.877
 h=(X-240)*.877+(z-651)*.48
 locs=[-320.,-285.,-254.,-225.,-191.,-164.,-139.,-105.,-72.,-42.,-21.,9.]
 h0=curve(u,locs,[-3.,-3.05,-4.02,-5.,-4.91,-4.06,-3.32,-2.05,-1.2,-.58,-.34,-.2])-sg*curve(u,locs,[.2,.2,.28,.67,.94,1.15,1.12,.82,.6,.54,.51,.51])
 y0=curve(u,locs,[15.,17.1,18.91,19.65,20.56,21.94,22.37,19.43,14.87,10.,7.6,6.14])
 r=np.maximum(np.hypot(h-h0,y-y0),.00001)
 H=(h-h0)/r;B=(y-y0)/r
 W=curve(u,locs,[29.5,28.9,26.66,26.37,25.54,25.87,25.51,25.68,25.76,25.49,25.15,24.88])
 D=curve(u,locs,[40.1,36.78,33.37,31.23,28.04,27.21,26.7,26.21,25.92,26.82,26.53,26.3])
 ell=1./np.sqrt((H/W)**2+(B/D)**2)
 return u,h,r,H,B,ell,sg
def dress(v):
 u,h,r,H,B,ell,sg=arms(v)
 t=26.*H
 front=R(B,.04,-.72)
 rear=R(B,-.25,.81)
 inside=R(H,-.12,-.76);outside=R(H,.43,1.)
 weight=R(u,-313.+46.*inside,-277.+42.*inside)*R(u,-27.,-61.)*R(abs(v[:,0]),88.,109.)
 weight*=R(r,46.,37.7)*R(r,14.5,21.25)
 weight*=1.-R(B,.31,.75)*R(u,-118.,-60.)
 # Two creases open at the armscye. The elbow is compressed diagonally from the opposite side.
 a=u+281.2-1.39*t+.0045*t*t-2.1*sg
 b=u+244.8-2.16*t+.008*t*t+1.86*sg
 c=u+190.-1.65*t+.009*t*t-2.27*sg
 e=u+158.3+.56*t+.009*t*t-3.13*sg
 raised=4.88*pleat(a,11.96)*ga(t-6.,19.2)*front
 raised+=4.96*pleat(b,13.89)*ga(t-7.,21.43)*front
 raised+=2.99*pleat(c,11.1)*ga(t-7.,18.5)*front
 raised+=3.64*pleat(e,9.04,-1.)*ga(t+6.5,18.)*front
 raised+=1.69*pleat(u+136.+.11*t-.023*t*t+2.*sg,8.6,-1.)*ga(t+12.,13.6)*front
 raised+=1.28*pleat(u+51.+.82*t+3.*sg,7.64)*ga(t+11.,17.2)*front
 raised+=1.88*pleat(u+168.+14.*B-3.6*sg,9.2)*inside
 raised+=1.22*pleat(u+138.-16.*B+4.7*sg,8.7)*inside
 raised+=1.19*pleat(u+192.-32.*B+7.*sg,12.5,-1.)*outside
 raised+=1.36*pleat(u+249.-1.24*t-3.*sg,11.,-1.)*ga(t+6.,23.)*rear
 raised+=1.76*pleat(u+212.-.68*t+2.45*sg,13.61)*ga(t+9.,19.)*rear
 raised+=2.26*pleat(u+155.+1.1*t+1.82*sg,11.4,-1.)*ga(t-3.,23.4)*rear
 raised+=1.44*pleat(u+135.+.86*t-4.*sg,9.9)*ga(t+11.,19.37)*rear
 raised+=1.05*pleat(u+71.-1.17*t-2.*sg,12.)*ga(t+3.,19.)*rear
 raised+=1.42*pleat(26.*B-.062*(u+95.)+5.,6.21,-1.)*outside*ga(u+145.,88.)
 raised+=.71*ga(u+136.,21.)*(rear+.56*outside)-.59*ga(u+122.,30.)*front
 # A longer, quieter plane along the forearm.
 raised-=.73*ga(u+69.,48.)*ga(t+3.,15.)*front
 return 5.04*np.tanh((ell+(1.+.037*sg)*raised-r)/5.27),weight
def armrelief(v):
 u,h,r,H,B,ell,sg=arms(v)
 d,weight=dress(v)
 gradient=np.zeros_like(v)
 i=weight>1.e-6
 if i.any():
  gradient[i]=unit(np.stack([dress(v[i]-e)[0]-dress(v[i]+e)[0] for e in np.eye(3)*.27],1))
 dv=xyz(.877*sg*H,B,.48*H)*d[:,None]
 return dv,weight,gradient
def lapelpath(X,z):
 lapX=curve(z,[826,837,859,876,895,917,937,956,973,983],[0.,3.84,9.2,14.1,18.37,23.52,27.1,30.1,31.8,29.1])
 outer=np.interp(z,[817,823,830,840,851,869,889,910,919,921,932,933.4,939,941,954,964,969,982],
    [1.,4.1,9.,16.1,23.54,35.6,48.3,60.2,65.2,64.3,47.1,46.3,64.6,64.9,56.1,45.,39.4,29.5])
 return X-lapX,outer-X
def frontpanel(p):
 x,y,z=p.T;X=abs(x-.37);sg=np.sign(x-.37)
 waist=R(X,2.84,19.1)*R(X,92.,73.)*R(z,742.,756.)*R(z,842.,816.)
 front=R(y,6.,-34.);back=R(y,10.,49.)
 # Diagonal tension from both buttons and the side dart.
 a=z-803.4+.43*(X-6.)-.0028*(X-31.)**2-3.4*sg
 g1=1.58*pleat(a,7.4)*ga(X-39.,26.)
 g1+=1.52*pleat(z-741.54-.472*X+.82*sg,6.45,-1.)*ga(X-32.,26.51)
 g1+=1.04*pleat(z-784.-.286*(X-46.)-5.73*sg,5.56,-1.)*ga(X-63.,18.1)
 g1+=.69*pleat(z-790.-.426*(X-35.)-3.42*sg,9.76)*ga(X-58.,24.)
 g1-=.94*ga(X-curve(z,[641,683,719,741,786,821,887],[66,59,53,50,47,49,58]),3.51)*R(z,857.,811.)
 g1*=front*waist
 side=R(X,46.,72.)*R(X,103.,81.)*R(z,743.,756.)*R(z,903.,842.)*ga(y-16.,53.4)
 g1+=1.84*pleat(z-811.-.396*(y-11.)-3.14*sg,11.5,-1.)*side
 g1+=1.95*pleat(z-774.+.27*(y-16.)+.002*(y-16.)**2+5.2*sg,8.23)*side
 g1+=.77*pleat(z-760.-.302*y-3.1*sg,7.3)*side
 # The short horizontal breaks on either side of the back seam are not symmetrical.
 mid=R(z,740.,758.)*R(z,925.,887.)*R(X,99.,73.)
 g2=2.42*pleat(z-771.-.0049*(x+7.)**2+.042*x,8.69,-1.)*ga(x+2.,62.)
 g2+=1.87*pleat(z-793.-.0019*x*x-.154*x,9.12,-1.)*ga(x-6.,50.)
 g2+=.89*pleat(z-806.-.25*x,9.31)*ga(x+37.,25.)
 g2+=1.56*pleat(z-868.+.95*(X-56.)-.111*x,13.1)*ga(X-53.,37.)
 g2+=1.49*pleat(z-871.-1.27*(X-61.)+.046*x,12.76)*ga(X-63.,28.)
 g2+=.79*pleat(X-39.+.081*(z-818.),9.,-1.)*ga(z-804.,74.)
 g2-=.53*ga(X,2.24)
 g1+=g2*back*mid
 return g1
def trimF(p):
 x,y,z=p.T;X=abs(x-.37);sg=np.sign(x-.37)
 face=R(y,11.,-4.)
 # Roll the notched lapel out and compress the coat in the groove below it.
 inside,outer=lapelpath(X,z)
 end=R(z,819.,836.)*R(z,978.,950.)*face
 roll=R(inside,.11,7.68)*R(outer,-.25,3.26)
 v=.874*roll+.89*ga(outer-3.4,3.42)*R(inside,.22,3.5)
 v+=.419*ga(inside-3.7,6.4)*R(outer,1.,9.)+.8*ga(inside-14.3,14.62)*ga(z-896.,46.)*roll
 v-=.46*ga(outer+1.,2.02)*R(inside,.41,9.)
 # Rib-knit V and tucked placket.
 b=curve(X,[0,4,10,16,22,26,33],[891.,893.4,898.2,903.1,910.9,918.5,932.])
 a=curve(X,[0,4,10,16,22,26,33],[905.,909.1,916.3,925.3,936.4,944.1,958])
 ring=R(z-b,-1.34,3.74)*R(z-a,3.69,-1.1)*R(inside,-.14,-5.6)
 v+=.86*ring-.47*ga(z-b+1.2,2.02)*R(inside,0.,-5.)
 v+=.67*ga(z-932.,10.4)*ga(X-18.73,7.96)
 # The flap is molded into the existing jacket. Lift its lower lip progressively.
 top=740.3+(X-47.)*.09
 low=716.7+(X-50.)*.135
 side=X-(48.-.174*(z-739.))
 flap=R(side,-.12,2.57)*R(top-z,-1.14,2.72)*R(z-low,-1.63,1.18)*R(X,98.,88.)*R(y,1.36,-8.2)
 out=flap*(.98+1.57*R(top-z,2.6,21.)+.435*ga(z-low-3.47,2.4))
 out-=.44*ga(z-low+2.5,2.34)*R(side,-.22,4.)*R(X,92.,84.)*R(y,3.,-17.)
 out+=.39*ga(X-65.,13.6)*ga(z-728.,14.)*flap
 out-=.25*ga(side+1.54,1.9)*R(z,716.,720.)*R(z,743.,738.)*face
 return end*v,out,flap,roll*end,ring*end

def base(m,thresh=.819):
 origin=m[COAT];b=refine(origin,thresh)
 v=b['v'];q=b['q']
 # Curve the new edges along their end tangents and leave the existing points fixed.
 idx=b['source'];gain=b['coeff']
 N=faces_normal(origin['v'],origin['q'])[idx]
 dv=np.sum((origin['v'][idx]-v[:,None,:])*N,axis=2)
 inc=.46*np.einsum('ij,ijk->ik',dv*gain,N)
 align=R(length(np.einsum('ij,ijk->ik',gain,N)),.895,.979)
 dv=inc*align[:,None]
 b['dr']=dv
 interest=[k for k,a in m.items() if k!=COAT and a['mat'] not in ('skirt','legs') and (a['v'][:,2].min()<1010.) and a['v'][:,2].max()>636.]
 d,ix,pts=dist_to(m,interest,v)
 b['dist']=d
 m[COAT]=b
 b['before']=v.copy()
 b['original']=b['attrs']['柔化法线'].copy()
 return m
def adjust(a,gain=1.):
 v=a['before'];p=a['org']['paintRest'];q=a['q']
 d=a['dist']
 skin=R(d,.55,5.9)
 # Prevent the jacket from cutting through the long hair, pocket, buttons or cuffs.
 limit=d*.594*R(d,.16,1.14)
 u,h,r,H,B,ell,sg=arms(v)
 x,y,z=p.T;X=abs(x-.37)
 dv,w,tangent=armrelief(v)
 w*=.978-.12*R(B,.29,.79);w*=R(d,.2,5.1)
 center=frontpanel(p)
 lapel,pocket,flap,roll,ring=trimF(p)
 N=unit(lap(faces_normal(v,q),q,.57,6))
 # Broad darts are pushed along the local cloth surface. Small trims use one consistent axis across each edge.
 P=xyz(0.,-1.,0.)
 lapel*=.715
 # This band turns under itself at the lapel roll. Move both surfaces together.
 safety=ga(X-38.,15.)*ga(z-874.,19.)
 lapel=lapel*(1.-.938*safety)+.381*safety*R(y,1.,-30.)
 coat=N*center[:,None]+P*lapel[:,None]
 pocket*=R(X,40.,51.)
 bottom=unit(xyz(.857*x,-117.+.009*x*x,-5.6))
 coat+=bottom*pocket[:,None]
 crest=a['dr']*(1.-w[:,None])*skin[:,None]*R(abs(x),241.,123.)[:,None]
 crest*= (1.-.93*R(z,804.,842.)*R(X,89.,65.))[:,None]
 coat*=R(X,126.,83.)[:,None]
 delta=coat*(1.-w[:,None])+dv*w[:,None]+crest
 delta*=gain
 cap=np.minimum(1.,limit/np.maximum(1.e-7,length(delta)))
 delta*=cap[:,None]
 # Distance-weighted smoothing with a shared field across both sides of the notched seam.
 s=cKDTree(v)
 dd,ix=s.query(v,18,workers=4)
 for j in [1,2]:
  sd=1.38+1.34*w+.56*R(z,800.,833.)
  smooth=np.exp(-(dd/sd[:,None])**2)*.72
  d2=np.einsum('ij,ijk->ik',smooth,delta[ix])/smooth.sum(1)[:,None]
  delta=blend(delta,d2,.55)
 # Protect unusually close layers and any narrow borders after averaging.
 delta*=np.minimum(1.,limit/np.maximum(1.e-7,length(delta)))[:,None]
 base=shapeq(v,q)
 allowed=np.minimum(.56,.74*base)
 factor=np.ones(len(v))
 for j in range(60):
  trial=v+delta*factor[:,None]
  score=shapeq(trial,q)
  bad=score<allowed
  if not bad.any():break
  if j%8==0:print('safety',j,bad.sum(),flush=True)
  ids=np.unique(q[bad])
  factor[ids]*=.699
  factor=np.minimum(factor,lap(factor[:,None],q,.61,2).ravel())
 else:raise ValueError(('faces',np.where(bad)[0]))
 a['v']=trial
 active=length(trial-v)
 print('jacket',len(q),'faces, reduced',np.sum(factor<.999),'disp mm',np.percentile(active*K*1000,[50,90,95,99,100]).round(3))
 a['sel'].update({'袋盖外翻':flap,'翻领滚边':roll,'背心罗纹':ring,'袖面褶线':w*.98,'后腰褶':R(y,14.,48.)*R(z,746.,764.)*R(z,844.,798.)*R(X,92.,72.)})
 norms=faces_normal(trial,q)
 armslope=unit(blend(norms,tangent,w*.77))
 n0=a['original']
 amount=R(active,.066,1.3)
 soft=unit(lap(armslope,q,.33,1))
 clean=unit(blend(n0,soft,np.maximum(amount*.73,w)))
 a['attrs']['柔化法线']=clean
 a['attrs']['光色参考位置']=proj(trial)
 a['attrs']['缝制服装']=np.stack([roll,flap,ring],axis=1)
 a['attrs']['制服褶面']=np.stack([w,center,active],axis=1)
 return a
def testboth(m):
 print('collision main')
 test(m)
 print('collision alt')
 test(Model({k:dict(v=a['v'],q=np.roll(a['q'],1,1)) for k,a in m.items()}))
def first(gain=1.):
 m=rigged()
 base(m)
 a=adjust(m[COAT],gain)
 summary(a)
 testboth(m)
 return m
if __name__=='__main__':
 m=first()
 m.dump('tailored',False)
 claytop(m,'dress3')
