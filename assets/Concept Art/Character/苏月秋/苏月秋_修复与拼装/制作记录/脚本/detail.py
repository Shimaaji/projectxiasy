from measure import *
def resmooth(p,reps=8,zone=6,maxsteps=7):
    # Use the collision region as boundary conditions. Taper the motion outside it.
    M=adjmat(p.v,p.q)
    for k in range(reps):
        a,b=info(p)
        if not len(a)+len(b):return p
        marker=np.zeros(len(p.v));marker[p.q[np.r_[a,b.ravel()]]]=1.
        w=spread(M,marker,zone,.66)
        for _ in range(maxsteps):
            p.v+=.52*w[:,None]*(M@p.v-p.v)
        improve(p,bound=.060,passes=2)
    return p
def extra():
    m=Model.read('h0')
    s=getsrc('h');ss=np.load(D/'h-surfs.npy')
    p=part(s,6,'h5b','h','h',ml=.65,mask=ss==6)
    m.add(p)
    for name in ['h2','h5','h5b']:
        p=m.get(name);v=p.v.copy();resmooth(p)
        check(p,True)
        d=lens(p.v-v);print('mov',len(d[d>.5]),np.percentile(d,[50,95,99,100]))
    m.save('h1');qcache(m,'h1')
    resmooth(m.get('h2'),15,8,8);m.save('h2')
    m=Model.read('b0')
    for name in ['b4','b5','b6']:
        p=m.get(name);v=p.v.copy();resmooth(p)
        check(p,True)
        d=lens(p.v-v);print('mov',len(d[d>.5]),np.percentile(d,[50,95,99,100]))
    m.save('b1');qcache(m,'b1')
if __name__=='__main__':extra()
