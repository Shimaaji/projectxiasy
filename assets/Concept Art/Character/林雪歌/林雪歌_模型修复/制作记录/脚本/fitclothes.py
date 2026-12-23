from ink import *
import assemble
def refine_tie(p):
    x,y,z=p.v.T
    dx=np.zeros_like(x)
    # Return the base of the knot above the blade, draw its shoulders up to the collar.
    w=ease(887.,916.,z)
    y-=w*3.1+ease(915.,928.,z)*1.45
    z+=ease(917.,942.,z)*4.
    # Sweep the stray point on the front of the tie back into its fold.
    from heal import adjmat,finish
    strength=ease(895.,906.,z)*ease(922.,913.,z)*ease(-46.,-60.,y)
    for _ in range(5):
        p.v+=strength[:,None]*(adjmat(p.v,p.q)@p.v-p.v)*.46
    finish(p,steps=6)
def refine_yoke(p):
    P=p.v
    Q=P[:560].reshape(10,56,3)
    back=Q[:,0,1,None]+5.
    t=ring_points(56,-pi)[None,:]
    front=np.array([26.55,27.01,27.51,28.01,28.55,29.25,30.25,31.5,32.8,34.16])[:,None]
    S=Q.copy()
    S[:,:,1]=-5.-np.where(cos(t)>0,front,back)*cos(t)
    w=np.arange(10)[:,None]
    S[:,:,2]-=(ease(27.,51.,abs(Q[:,:,0]-3.5))*ease(-.80,.02,cos(t)))*11.65
    tip=np.array([963.,961.,958.,952.,946.,939.,931.,921.,911.,901.])[:,None]
    S[:,:,2]=mix(S[:,:,2],tip,ease(.28,-.22,cos(t)))
    S[:,:,1]-=np.minimum(8.,ease(3.,9.,w)*9.)*ease(-.12,-.9,cos(t))
    S[:,:,1]+=ease(14.,27.,abs(S[:,:,0]-3.5))*ease(-7.,-29.,S[:,:,1])*1.9
    P[560:]+=S.reshape(-1,3)-Q.reshape(-1,3)
    P[:560]=S.reshape(-1,3)
def cheek_contour(p):
    # The two long rows from cheek to jaw switch their projected outline at 3/4.
    # Even the turn over a 0.85 mm band. Ears, eyes, lips, neck and chin stay fixed.
    from scipy.interpolate import PchipInterpolator
    V=(p.v-[.8,-15.,939.])/.286
    x,y,z=V.T;l=abs(x)
    knots=[0.,5.,20.,79.,116.,139.,157.,172.,190.,202.]
    Z=PchipInterpolator(knots,[132.9,133.6,139.,169.,188.85,203.55,220.55,242.,282.,320.])
    Y=PchipInterpolator(knots,[-215.,-215.,-211.,-181.,-158.,-136.,-121.,-108.,-82.,-67.])
    dz=Z.derivative()(l);r=np.sqrt(1.+dz**2)
    e=(z-Z(l))/r;depth=(y-Y(l))
    active=ease(67.,113.,l)*ease(190.,165.,l)*ease(-56.,-96.,y)*ease(9.,2.,abs(e))*ease(70.,41.,abs(depth))
    active*=np.isin(np.arange(len(V)),p.q[p.ids==2])
    d=np.clip((e-.00124*depth**2)*active*.88,-2.18,2.18)
    print('Jaw',np.count_nonzero(d),np.max(abs(d))*.286*1.35,'mm',flush=True)
    V[:,0]+=np.sign(x)*dz*d/r
    V[:,2]-=d/r
    p.v[:]=V*.286+[.8,-15.,939.]
    if '头部坐标' in p.attrs:p.attrs['头部坐标'][:]=V
def refine(m):
    cheek_contour(next(p for p in m.parts if p.mat=='Face'))
    refine_yoke(m.get('Yoke'));refine_tie(m.get('Tie'))
    p=m.get('Shirt')
    x,y,z=p.v.T
    cut=ease(901.,931.,z)*ease(20.,36.,abs(x-3.65))
    x+=np.sign(x-3.65)*cut*.52
    y+=cut*(1.5+13.8*ease(915.,945.,z))
    z+=2.4*cut
    from cobbler import newfoot
    from closehair import fix_cap
    from lining import hem_return
    return hem_return(fix_cap(newfoot(m)))
def test():
    m=refine(game_model())
    qcache(m,'clothfit')
    frameset(m,'withyoke',[0,55,(0,25),(145,-5)],(501,417),(0.,-.018,.931),.159,shade=.32,subset=lambda p:sheet(p) in ['Face','Cloth'] and p.name not in ['Cape','BowL','BowR','Buckle'])
    frameset(m,'withyokeall',[0,45,(-62,25),(177,-5)],(456,425),(0.,-.026,.935),.193,shade=.3)
if __name__=='__main__':test()