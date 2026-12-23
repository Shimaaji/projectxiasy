from testgeo import *
def shoes(m):
 # The last is sampled with paired angular rings so that the curved outsole closes across its width.
 n=96;t=np.arange(n)*2*pi/n
 s=np.sin(t);c=np.cos(t);a=np.degrees(np.arccos(np.round(c,10)))
 degrees=[0,12,22,34,48,60,78,92,105,118,135,150,166,180]
 def profile(y):return curve(a,degrees,y)
 def mir(w):return profile(w)*np.sign(s)
 X=mir([0,10,17,23.6,30,33.6,36,35.6,33,30.7,27.9,24.3,15.6,0])
 Y=profile([-101,-99,-94,-85,-71,-59,-41,-22,-5,15,36,55,69,73.5])
 off=profile([-1.6,-1.5,-1.4,-1.1,-.8,-.4,.1,.6,1.4,1.6,1.1,.9,.8,.6])
 def bottom(y):
  return curve(y,[-110,-100,-84,-68,-56,-39,-15,5,24,45,68,76],[3.2,2.4,.09,0,.12,2.8,10.5,17.1,21.25,21.9,21.9,21.8])
 def planar(xscale,yscale):
  return X*xscale+off,(Y+12)*yscale-12
 def lay(sn,b):
  x,y=planar(sn,(sn-1)*.44+1)
  return xyz(x,y,bottom(y)+b)
 rows=[lay(k,h) for k,h in [(.945,0),(.976,.17),(.995,.84),(1.,1.8),(1.,5.9),(.996,6.5),(.973,7.1),(.972,7.65),(1.008,8.15),(1.015,8.62),(1.015,9.92),(1.005,10.55),(.972,10.89),(.927,11.24),(.911,11.86)]]
 ankle=xyz(mir([0,6,11,15.5,19.6,22.1,24.6,25.2,24.9,24.4,23.4,19.8,12.9,0])+.2,profile([-12.7,-12.1,-10.8,-9.4,-7,-4.5,4,12,23,35,44,55.3,63.5,66]),profile([91.2,90.5,89.3,85.9,79.5,69.7,62.8,65,69,75,83.7,95.3,105.3,109.2]))
 ridge=xyz(mir([0,7,13.7,17.9,21.2,24.6,27.6,27.7,27.8,27.5,26.8,23.1,15,0])+off*.35,profile([-86.4,-85.6,-82.6,-77,-68,-56,-40,-24,-6,15,38,55,68,72]),profile([35.1,35.3,35.8,36.7,39.8,43,47.5,52.7,58,63,70,78,82.4,85]))
 start=rows[-1];bulge=unit(xyz(X,Y+12,0)*[1,.38,0])
 for f,h in [(.08,.73),(.27,1.65),(.55,2.35),(.78,1.87),(.92,.89),(.98,.34),(1,0)]:
  row=start*(1-f)+ridge*f+bulge*h
  rows.append(row)
 ridgen=len(rows)-1
 seamweight=ramp(a,72,36)
 for f,r,z in [(.009,-.16,.46),(.02,-.25,.64),(.034,.25,1.22),(.06,.5,2.16),(.115,.65,3.04),(.19,.7,3.36),(.30,.57,3.43),(.43,.49,3.16),(.56,.43,2.21),(.68,.34,1.3),(.78,.23,.6),(.86,.19,.21),(.93,.13,0),(.968,.086,0),(.991,.04,0),(1,0,0)]:
  row=ridge*(1-f)+ankle*f+bulge*(r*seamweight[:,None])
  # convex upper, sloping tongue and soft rise at the quarters 
  row[:,2]+=seamweight*(z-13.5*np.sin(pi*f)*np.cos(np.minimum(a,95)*pi/200))
  row[:,0]+=(1-seamweight)*.13*s*np.sin(pi*f)
  row[:,1]+=(1-seamweight)*.38*ramp(a,156,180)*np.sin(pi*f)
  rows.append(row)
 ann=unit(xyz(ankle[:,0],(ankle[:,1]-27)*.52,0))
 for d,h in [(.28,.47),(.95,.48),(1.43,-.35),(1.53,-2.35),(1.5,-4.8)]:
  rows.append(ankle-ann*d+[0,0,h])
 g=np.stack(rows)
 v,q=squaremesh(g)
 # inset sole, pair the left and right edges of the last with broad curved strips 
 b=boundary(q)[0]
 if v[b,2].mean()>40:b=boundary(q)[1]
 p=v[b]
 v,q,l=tail(v,q,b,[xyz((p[:,0]-off[b])*k+off[b],(p[:,1]+12)*ky-12,bottom((p[:,1]+12)*ky-12)) for k,ky in [(.82,.972),(.62,.955),(.38,.941),(.17,.926)]])
 ia=np.argsort(b);l=l[ia]
 mid=(v[l[1:n//2]]+v[l[-1:n//2:-1]])*.5;mid[:,2]=bottom(mid[:,1])
 mid[0,1]=mid[0,1]*.73+mid[1,1]*.27;mid[-1,1]=mid[-1,1]*.73+mid[-2,1]*.27
 rr=np.arange(len(mid))+len(v);v=np.vstack([v,mid])
 faces=[[l[0],l[-1],rr[0],l[1]],[rr[-1],l[-(n//2-1)],l[n//2],l[n//2-1]]]
 for i in range(1,n//2-1):
  faces.extend([[l[i],rr[i-1],rr[i],l[i+1]],[rr[i-1],l[-i],l[-i-1],rr[i]]])
 q=np.vstack([q,faces])
 v,q=formfix(v,q)
 v=fair(v,q)
 # build a rounded heel block conforming to the exact outsole rise
 t2=np.arange(48)*2*pi/48
 x0=np.sign(np.sin(t2))*abs(np.sin(t2))**.75
 y0=np.sign(-np.cos(t2))*abs(np.cos(t2))**.7
 heel=[]
 for k,h in [(.91,0),(.965,0),(.99,.53),(1,1.34),(1,2.34),(.988,2.98),(.987,3.45),(1,3.93),(1,6),(1.003,16),(1.012,19),(1.02,20.2),(1,20.58),(.93,20.77)]:
  heel.append(xyz(1+x0*k*(25.3-1.61*y0),48+y0*22.8*k,h*((bottom(48+y0*22.8*k)-.22)/20.77)))
 hv,hq=squaremesh(np.stack(heel),caps=(True,True))
 # saddle strap follows the gridded vamp. Its sides turn down with the leather.
 strip=g[ridgen+2:ridgen+17]
 T=unit(np.cross(np.roll(strip,-1,axis=1)-np.roll(strip,1,axis=1),np.gradient(strip,axis=0)))
 from scipy.ndimage import gaussian_filter
 T=unit(gaussian_filter(T,(1.15,2.3,0),mode=('nearest','wrap','nearest')))
 def lookup(ix,k):
  i=np.floor(ix).astype(int);j=i+1;w=(ix-i)[:,None]
  return (1-w)*strip[i,k]+w*strip[j,k],unit((1-w)*T[i,k]+w*T[j,k])
 def crossrow(eta,th):
  k=np.arange(-21,22)
  deg=a[k]
  ctr=np.interp(deg,[0,34,60,78,92,105],[8.2,8.1,7.4,5.33,3.65,2.91])
  span=np.interp(deg,[0,34,60,78,92,105],[1.05,1.13,1.44,1.62,1.75,1.62])
  p,nr=lookup(ctr+eta*span,k)
  return p+nr*th
 strap=[crossrow(i,j) for i,j in [(-.95,.48),(-1,.68),(-1.02,1.25),(-1,1.82),(-.91,2.14),(-.8,2.29),(-.69,2.31),(-.3,2.34),(0,2.46),(.3,2.45),(.69,2.31),(.8,2.29),(.91,2.14),(1,1.85),(1.02,1.28),(1,.64),(.95,.52)]]
 sv,sq=squaremesh(gaussian_filter(np.stack(strap),(0,1.38,0),mode='nearest'),wrap=False)
 sv=fair(sv,sq)
 for sign,key in ((1,'L'),(-1,'R')):
  for name,mat0,vv,ff in [('11 乐福鞋','loafer',v,q),('12 叠跟','heel',hv,hq),('13 鞋面横带','strap',sv,sq)]:
   nv=vv.copy()
   nv[:,0]=(86+nv[:,0])*sign
   nq=ff.copy() if sign>0 else flip(ff)
   m.add(name+'.'+key,mat0,nv,nq,ncols=n,ridge=ridgen)
if __name__=='__main__':
 m=Model();shoes(m);m.dump('foot')
 m.load('core');test(m)
 v,q,c=m.flatten()
 save('pair',np.hstack([show(v,tris(q),430,535,a,el=e,center=(86,-12,56),height=206) for a,e in [(0,25),(49,31),(90,0),(165,30)]]))
