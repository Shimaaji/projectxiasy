from testgeo import *
def skirt_design(z,t,fold=0):
 a=np.array([480,510,555,602,630,651,675,691,705,716,727])
 W=curve(z,a,[151,145.7,135.5,123.5,115.4,108,99.6,94.3,88.2,83.6,80.4])
 front=curve(z,a,[76.6,74,70.5,66,64,62,59,57,55,53,51])
 back=curve(z,a,[103,100,94,90,85,79,72,65,57,52,48])
 dep=curve(z,a,[10,10,8.3,6.3,5,3.6,2,1.5,.8,.6,.2])
 D=(back+front)/2;cy=(back-front)/2
 X=np.sin(t);Y=-np.cos(t)
 power=2.3+.16*ramp(z,680,560)
 r=1/(abs(X)**power+abs(Y)**power)**(1/power)
 dx=W*X*r;dy=D*Y*r
 n=unit(np.stack([np.sign(X)*abs(X)**(power-1)/W,np.sign(Y)*abs(Y)**(power-1)/D],-1))
 return xyz(dx-dep*fold*n[...,0],cy+dy-dep*fold*n[...,1],z)
def skirt(m):
 # eighteen knife folds. The leading turn is double-backed, with a rolled hem.
 U=np.array([0,.034,.24,.5,.732,.9,.954,.971,.975,.964,.918,.909,.925,.976])
 folds=np.array([.045,.018,0,.04,.074,.104,.11,.129,.30,.48,.86,.977,1,.91])
 per=len(U)
 count=18
 a=(np.arange(count)[:,None]+U[None,:]).reshape(-1)
 t=(a+.006)*2*pi/count
 f=np.tile(folds,count)
 hem=485.3+20.4*np.sin(t)**2+6.5*(1-np.cos(t))+1.1*np.sin(2*t-.21)+3*f
 rows=np.r_[0,.003,.009,.024,.05,.095,.16,.23,.31,.39,.46,.52,.58,.631,.68,.726,.772,.819,.86,.9,.94,.97,1]
 z=(1-rows[:,None])*hem+rows[:,None]*708.
 # ease the under-fold to a near-flat crease at the waistband
 u=a[None,:]+np.tile(np.linspace(0,1,per,endpoint=False)-U,count)[None,:]*.70*ramp(z,597,696)
 T=(u+.006)*2*pi/count
 g=skirt_design(z,T,f)
 v,q=squaremesh(g)
 b=boundary(q)
 for loop in b:
  p=v[loop];c0=p.mean(0)
  if c0[2]>600: continue
  u=unit(np.roll(p,-1,0)-p);u=unit(u+np.roll(u,1,axis=0))
  # normal tracks each folded turn, even on the inside of a pleat
  along=unit(v[loop+g.shape[1]]-p)
  inner=unit(np.cross(u,along))
  # a stitched hem return, inset at the thin pleat turns
  j=loop%g.shape[1]
  h0=.45-.25*f[j]
  v,q,l=tail(v,q,loop,[p-inner*h0[:,None]*.56-[0,0,.12],p-inner*h0[:,None]+[0,0,.06],p-inner*h0[:,None]+along*.53])
 v,q=formfix(v,q);m.add('06 百褶裙 · 18 道','skirt',v,q,per=per,count=count,flute=np.r_[np.tile(f,len(g)),np.tile(f[j],3)],hem=np.r_[np.tile(hem,len(g)),np.tile(hem[j],3)])
def cuffs(m):
 for s,key in ((-1,'R'),(1,'L')):
  P=np.array([240*s,14,651])
  A=np.array([.877*s,0,.48]);B=np.array([0.,1,0]);N=unit(np.array([.48*s,0,-.877]))
  t=np.arange(48)*(2*pi/48)
  # radial and axial dimensions in sleeve space
  sec=[(18.3,-5),(18.7,-4),(19,0),(19.25,4),(19.75,8),(20.5,10),(20.65,12),(20.7,15.7),(20.58,16.9),(20.36,17.24),(19.9,17.49),(19.2,17.45),(18.87,17.2),(18.65,16.9),(18.6,9),(18.5,6),(18.22,3),(18.12,-4),(18.16,-5)]
  g=np.stack([P+N*z+(A*np.sin(t)[:,None]-B*np.cos(t)[:,None])*r for r,z in sec])
  v,q=squaremesh(g,loop=True,reverse=(s==1))
  m.add('07 衬衣袖口.'+key,'ivory',v,q)
if __name__=='__main__':
 m=Model();skirt(m);cuffs(m)
 m.dump('cloth');m.load('core');r=test(m)
 v,q,c=m.flatten()
 save('pleat',np.hstack([show(v,tris(q),675,725,a,center=(0,0,614),height=337) for a in (0,110,180)]))
