from tailor_b import *
R=ramp
def G(x,w):return np.exp(-(x/w)**2)
def pleat(d,w,turn=1.):
 return .82*G(d+turn*w*1.16,w*1.17)-.91*G(d-.33*turn*w,w*.89)+.12*G(d-turn*1.65*w,w*1.6)

def armsection(v):
 x,y,z=v.T;X=abs(x);S=np.sign(x)
 u=(X-240)*.48-(z-651)*.877
 h=(X-240)*.877+(z-651)*.48
 h0=curve(u,[-302,-263,-238,-200,-142,-77,-24,0],[-8,-10.4,-10.44,-9.95,-7.84,-6.55,-4.92,-3.94])
 y0=curve(u,[-302,-253,-229,-190,-156,-130,-109,-79,-39,-8],[15,19.44,20.13,21.62,21.76,20.8,19.29,16.9,12.24,8.29])
 a=h-h0;b=y-y0
 r=np.maximum(np.hypot(a,b),.0001);H=a/r;B=b/r
 w=R(u,-303+41*R(H,.7,-1.),-247+17*R(H,.6,-1.))*R(u,-24,-62)*R(X,83,103)*R(r,43,34.5)
 return u,r,H,B,S,w
def fluting(u,H,B,S):
 dx=26*H
 # Two long creases fanning from the armhole and a separate broken fold just above the elbow
 front=R(B,.23,-.72);rear=R(B,-.28,.59)
 side=R(H,-.08,.81);inside=R(H,.07,-.68)
 k=u+253.-(1.58+.05*S)*dx+.0075*dx**2+S*1.62
 k2=u+212.-(2.04+.08*S)*dx+.0105*dx**2-S*3.12
 k3=u+168.-(.987-.09*S)*dx+.012*dx**2+S*3.43
 # Sharper along the outer edge. The two ridges run into the wider, sunlit sleeve plane.
 d=3.91*pleat(k,10.2)*front*G(dx-4.7,21.)
 d+=3.64*pleat(k2,12.3)*front*G(dx-3.,23.3)
 d+=1.3*pleat(u+275.-1.19*dx-4*S,11.)*front*G(dx-9.,18.)
 d+=1.5*pleat(u+242.-1.64*dx+4*S,13.,-1.)*rear*G(dx+4,24)
 d+=1.36*pleat(u+206.-.84*dx+2.*S,12.4)*rear*G(dx+7,26)
 # More slack at the inside of the elbow. The outer panel remains relatively straight.
 d+=3.67*pleat(k3,9.98)*front*G(dx-3.,21.)
 d+=1.68*pleat(u+140.+.48*dx-.114*S*dx+S*3.,8.94,-1)*front*G(dx-1.,18.5)
 d+=2.08*pleat(u+166.+.36*26*B+5.4*S,8.36)*inside
 d+=1.39*pleat(u+139.-.64*26*B+3.54*S,9.8)*inside
 d+=2.16*pleat(u+151.+.73*dx+3*S,11.3,-1)*rear*G(dx+7.,23.)
 d+=1.48*pleat(u+58+.64*dx+4*S,9.4,-1)*front*G(dx+15.,25.)
 d+=.86*pleat(u+82-.93*dx+S*5,13.5)*rear*G(dx-3,25)
 d+=.9*pleat(26*B+3.1-.065*(u+90),5.5)*side*G(u+104,57)
 d+=curve(u,[-306,-265,-230,-201,-177,-156,-136,-115,-80,-41,-20],[0,.6,1.16,.43,-.2,.75,.93,.05,-1.17,-.89,0])
 d+=1.17*G(u+156.,33)*rear-1.13*G(u+136.,28)*front
 return d*(1.+S*.046)
def ideal(v):
 u,r,H,B,S,w=armsection(v)
 W=curve(u,[-270,-253,-230,-197,-140,-90,-40],[28.,26.1,25.42,25.23,25.5,25.5,25.44])
 D=curve(u,[-270,-253,-230,-197,-167,-132,-85,-40],[35.,32.9,30.45,27.84,26.48,26.36,26.43,26.93])
 ell=1/np.sqrt((H/W)**2+(B/D)**2)
 return r-ell-fluting(u,H,B,S)
def sleeve(v):
 u,r,H,B,S,w=armsection(v)
 d=-ideal(v)
 w*=1.-R(B,.38,.85)*R(u,-96,-61)
 # Keep a narrow channel next to the two long locks falling behind her arm.
 w*=1.-R(B,.38,.86)*R(u,-270,-238)*R(u,-103,-166)*R(H,.62,-.21)*.96
 w*=R(r,20,24)
 return xyz(.877*S*H*d,B*d,.48*H*d)*w[:,None]

def tailor_normal(a):
 v=a['v'];q=a['q']
 u,r,H,B,S,w=armsection(v)
 w*=1.-R(B,.38,.85)*R(u,-96,-61)
 w*=1.-R(B,.34,.87)*R(u,-275,-238)*R(u,-97,-166)*R(H,.84,-.21)
 w*=R(r,15,23)
 i=np.where(w>.0001)[0]
 g=np.stack([ideal(v[i]+d)-ideal(v[i]-d) for d in np.eye(3)*.83],1)
 raw=norm(v,tris(q));targ=raw.copy()
 targ[i]=unit(g)
 a['drape']=unit(raw+(targ-raw)*w[:,None]).astype('f')
 a['shadeNormal']=unit(a['shadeNormal']+(targ-a['shadeNormal'])*w[:,None]).astype('f')
def waist(v,n):
 x,y,z=v.T;X=abs(x);S=np.sign(x)
 # The side dart is under tension from the two centre buttons.
 front=R(y,21,-14);back=R(y,3,30);side=R(X,50,78)*G(y-15.,45)
 mid=R(z,740,764)*R(z,913,867)
 w=R(X,103,90)*R(z,726,749)*R(z,924,905)
 c=R(z,752,766)*R(z,828,809)*R(X,11,41)
 a=(z-803.+X*.315+.0038*(X-41)**2-S*2.91)
 d=1.74*pleat(a,8.7)*c*G(X-47,34)*front
 d+=1.36*pleat(z-753.-.215*X+1.7*S,6.9,-1)*G(X-33,24)*c*front
 d+=1.32*pleat(z-786.+.39*(X-43.)+5.7*S,6.2)*front*G(X-64,18)*c
 d+=1.84*pleat(z-805.-.73*y+1.45*S,13.4)*side*front*mid
 # controlled ease around the armscye, keep the pockets and breast patch anchored
 d+=1.53*pleat(z-830.-.95*(X-65.)+4.*S,9.75)*front*G(X-78,19)*R(X,66,88)*R(z,875,851)
 d+=2.04*pleat(z-830.+.63*y+.004*(y-18)**2+2.61*S,10.2)*side*mid
 d+=1.77*pleat(z-776.-.28*y+7.*S,7.5)*side*mid
 d+=1.21*pleat(z-766.+.13*y+4.9*S,8.2)*side*mid
 y0=z-771.-.065*x
 d+=1.94*pleat(y0+.25*X-.003*(X-15.)**2,10.5,-1)*back*G(x+12,68)*mid
 d+=1.23*pleat(y0-24.+.24*x,9.4)*back*G(x-35.,45)*mid
 d+=1.23*pleat(z-863.+.77*(X-56.)-.12*x,12.)*back*G(X-58,33)
 d+=1.66*pleat(z-868.-.9*(X-59.)-.06*x,12.7)*back*G(X-61,28)
 d+=1.04*pleat(X-39.+.13*(z-827.),8.1)*back*G(z-813.,66)
 d*=w*R(z,876,832)*R(X,86,74)
 return n*d[:,None]
def coat(a,amp=1.):
 v,q=a['v'],a['q']
 n=unit(lap(norm(v,tris(q)),q,.45,5))
 f=sleeve(v);g=waist(v,n)
 dv=lap(f+g,q,.23,1)
 a['v']=v+dv*amp
 update(a)
 tailor_normal(a)
 return a

def viewcoat(m,suffix=''):
 a=m["05 西装与衬衫领"];v,q=a['v'],a['q']
 for k,az in [('cut',0),('cutback',180),('cut45',55)]:
  save(k+suffix,show(v,tris(q),1012,725,az,3,(0,0,812),390,normal=a["drape"]))
if __name__=='__main__':
 m=Model().load('cut')
 coat(m["05 西装与衬衫领"])
 inspect_all(m)
 viewcoat(m)
 m.dump('suit',False)
