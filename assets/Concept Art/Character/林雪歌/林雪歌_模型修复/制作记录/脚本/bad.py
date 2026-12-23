from meshlib import *
def bad(p,limit=20):
    P=p.v[p.q];n=np.cross(P[:,2]-P[:,0],P[:,3]-P[:,1])
    k=np.roll(P,-1,axis=1)-P
    a=np.sum(unit(n[:,None,:])*np.cross(k,np.roll(k,-1,axis=1)),axis=2)
    f=np.where(a.min(1)<1.e-6)[0]
    if len(f):
        print(p.name,len(f),'worst',a.min().round(4))
        nc=p.params.get('shape',[0,1])[1]-int(not p.params.get('wrap'))
        for i in f[:limit]:print(i,divmod(i,max(nc,1)),p.q[i],P[i].mean(0).round(2),a[i].round(4))
if __name__=='__main__':
    g=Model.read(sys.argv[1])
    for p in g.parts:
        if '.R' not in p.name:bad(p)
