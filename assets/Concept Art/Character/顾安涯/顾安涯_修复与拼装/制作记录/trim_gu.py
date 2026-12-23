from testgeo import *
from scipy.ndimage import gaussian_filter
def button(m,name,o,radius,N,coat,mat0):
 v,q=coat['v'],coat['q'];o=np.asarray(o);N=unit(np.array(N));A=unit(np.cross([0,0,1],N));B=np.cross(N,A)
 t=np.arange(28)*2*pi/28
 g=np.stack([o+radius*((np.cos(t)[:,None]*A+np.sin(t)[:,None]*B)*r+N*h) for r,h in [(.28,.0),(.7,.0),(.89,.014),(.97,.068),(1,.12),(1,.244),(.97,.302),(.924,.34),(.871,.354),(.84,.352),(.79,.313),(.7,.329),(.48,.363),(.24,.381)]])
 vv,ff=squaremesh(g,caps=(True,True))
 p=v-o;basis=np.stack([A,-N,B])
 p=p@basis.T
 sd=surface_map(p,q,280,280,(0,0,0),radius*3.1)
 w=(vv-o)@basis.T;depth=-sd(w[:,0],w[:,2])
 # curve the foot of the button to the local cloth rather than floating on a tangent plane
 tangent=np.quantile(depth,.82)
 follow=1-.64*ramp(-w[:,1],.03*radius,.30*radius)
 vv+=((depth*follow+tangent*(1-follow))+.085)[:,None]*N
 vv=fair(vv,ff)
 m.add(name,mat0,vv,ff,base=o,axis=N)
def patch(m,sd,name,mat0,x0,y0,w,h,front):
 U=np.linspace(0,1,23)
 L=np.array([0,.009,.022,.045,.08,.14,.21,.29,.38,.48,.58,.68,.77,.85,.89,.91,.94,.97,.987,.995,1])
 X,T=np.meshgrid(2*U-1,L)
 if mat0=='crest':
  X=X*(1-.11*(1-T)-.062*ramp(T,.3,.01))
  y=y0+h*(T-.5)+5.18*abs(X)*ramp(T,.28,0)+3.6*((1-abs(X))**3-.37)*ramp(T,.8,1)
 else:
  X*=1-.08*(1-T)
  y=y0+h*(T-.5)+7.7*abs(X)*ramp(T,.27,0)-1.25*X
 x=x0+w*X*.5+.027*(y-y0)
 x+=.35*ramp(y,875,885)
 d=sd(x,y)
 if mat0=='pocket':
  d=gaussian_filter(d,.7)
  d=np.minimum(d,sd(x,y)+.16)
 else:
  d=gaussian_filter(d,.45)
 dep=front+.35*np.cos(X*pi*.41)+.21*(1-(T-.5)**2*4)
 if mat0=='pocket':dep+=.3*ramp(T,.83,.89)*ramp(T,1,.98)
 g=xyz(x,d-dep,y)
 v,q=squaremesh(g,wrap=False)
 br=boundary(q)[0];b=v[br]
 v,q,l=tail(v,q,br,[b+[0,.21,0],b+[0,(front-.43 if mat0=='pocket' else .91),0]])
 # UV0 for textile artwork, including the turned edge lying outside the motif
 pp=np.stack([X*.5+.5,T],-1).reshape(-1,2)
 rr=pp[br]-.5;pp=np.vstack([pp,.5+rr*1.016,.5+rr*1.04])
 m.add(name,mat0,v,q,art=pp)
def details(m,core):
 coat=core['05 西装与衬衫领']
 v,q=coat['v'],coat['q']
 sd=surface_map(v,q,1520,1520,(0,0,855),299)
 for j,(x,z,n) in enumerate([(-3.3,805,[0,-1,-.14]),(-3.3,741,[0,-1,.14])]):
  button(m,f'08 黄铜校扣 {j+1}',[x,sd(x,z).item(),z],6.57,n,coat,'brass')
 for j,z in enumerate([949,914]):
  x=.5;button(m,f'08 衬衫瓷扣 {j+1}',[x,sd(x,z).item(),z],2.93,[0,-1,.25 if z>930 else .55],coat,'porcelain')
 for s,key in ((-1,'R'),(1,'L')):
  # Two cuff buttons on one outward-facing placket per sleeve.
  A=unit(np.array([.877*s,0,.48]));B=np.array([0.,1,0]);N=unit(np.array([.48*s,0,-.877]))
  for j,z in enumerate([-9.9,-22.7]):
   C=np.array([240*s,14,651])+N*z
   n0=unit(A-.45*B)
   button(m,f'09 袖扣 {j+1}.'+key,C+n0*23,4.94,n0,coat,'brass')
 patch(m,sd,'10 左胸袋','pocket',60.9,860.7,29.1,46.9,1.04)
 patch(m,sd,'10 麦穗盾徽','crest',60.9,859,21.5,29.8,2.75)
if __name__=='__main__':
 m=Model();core=Model().load('core','cloth','foot');details(m,core);m.dump('trim')
 m.update(core);test(m)
 v,q,c=m.flatten()
 save('torso',np.hstack([show(v,tris(q),720,845,a,center=(0,0,833),height=339) for a in [0,55]]))
 save('cuffs',np.hstack([show(v,tris(q),475,605,a,center=(244,14,660),height=130) for a in [0,68,154]]))
