"""Fit a dark lock bounded by two contrast extrema in each front illustration."""
from reference_f import *
def track(k,sg):
 # A corridor locates the correct lock. Values within it are solved jointly.
 img=readim(k);g=img[:,:,1]*.64+img[:,:,0]*.30+img[:,:,2]*.06
 xc=g.shape[1]*.5
 # Head sheet has a different scale and length. Calibrate at top, temples, jaw, and lock point.
 if k==1:
  yp=np.arange(237,489)
  xc0=np.interp(yp,[235,267,327,404,445,470,488],[87,82,74,70,69,65,53])
  width=np.interp(yp,[237,300,397,438,474,488],[21.,18.,16.,15.,10.,3.8])
  xm,scale=xc,1.
  ys=yp+.5
 else:
  yp=np.arange(514,1218)
  xc0=np.interp(yp,[514,663,824,1041,1134,1217],[196,176,167,169,166,140])
  width=np.interp(yp,[514,663,824,1041,1134,1217],[57,53,50,44,32,11])
  xm,scale=xc,.408
  ys=np.interp(yp,[514,651,964,1227],[237,291,394,493])
 x=np.arange(int(xc0.min()-16),int(xc0.max()+22),.5)
 G=gaussian_filter(g,[1./scale,.85/scale])[yp]
 # Horizontal dark-minus-light measure for the inside of each corridor.
 def signal(p):
  q=(xm+sg*p-.5)
  j=np.floor(q).astype(int);w=q-j
  return (1.-w)*G[np.arange(len(yp))[:,None],j]+w*G[np.arange(len(yp))[:,None],j+1]
 w=width[:,None]
 value=sum(signal(x+u*w) for u in [-.31,-.18,0,.18,.31])/5.
 border=(signal(x+.64*w)+signal(x-.64*w))*.5
 loss=value*.51+np.clip(value-border,-47.,45.)*.39+.18*((x-xc0[:,None])*scale)**2
 # Penalize abrupt changes of direction without locking the endpoints to a pixel column.
 cost=np.empty_like(loss);back=np.zeros_like(loss,int)
 cost[0]=loss[0]
 diff=x[:,None]-x[None,:]
 for i in range(1,len(loss)):
  sweep=cost[i-1][None,:]+8.4*diff**2
  back[i]=np.argmin(sweep,axis=1)
  cost[i]=loss[i]+np.min(sweep,axis=1)
 j=cost[-1].argmin()
 idx=[]
 for i in range(len(yp)-1,-1,-1):
  idx.append(j);j=back[i,j]
 q=x[idx[::-1]]
 f=make_smoothing_spline(ys,q*scale,lam=10.**4/scale)
 return np.c_[ys,sg*f(ys),yp+.5,xm+q*sg]
def outer1(side):
 img=threshold(readim(1),54.)
 rows=[]
 for y in range(40,812):
  if 349<=y<586:continue
  runs=strip(img,y,0,img.shape[1])-X0
  if y>560:
   runs=runs[(runs[:,0]>-242.)&(runs[:,1]<242.)]
   # exclude the arms, even near the shoulder
   runs=runs[np.abs(runs.mean(1))<220]
  if len(runs):
   x=runs[0,0] if side<0 else runs[-1,1]
   if y>550 and x*side<161.:continue
   rows.append([y+.5,x])
 return np.array(rows)
def guides():
 r=reg()
 for sg,n in [(1,'L'),(-1,'R')]:
  for j in (1,2):
   r[f'{j}{n}']=track(j,sg)
  r['edge'+n]=outer1(sg)
 np.savez_compressed(D/'设定投影.npz',**r)
 return r
if __name__=='__main__':
 r=guides()
 print(' A pose + head sheet, left of wearer above 0, right of wearer below')
 s=np.arange(240.,493.,12.)
 print(np.round(np.column_stack([s]+[np.interp(s,r[k][:,0],r[k][:,1])for k in ['1L','2L','1R','2R']]),1))
