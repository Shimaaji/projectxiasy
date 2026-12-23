from recut import *
from scipy.sparse.csgraph import dijkstra
from heal import rimloops
def addcuts(p,f,n=2,cost=0.):
    ids,q=loop_cut(p.q[f],p.uv[f],p.ids[f]);v=p.v[ids]
    i=q.ravel();j=np.roll(q,-1,axis=1).ravel()
    a=np.concatenate(rimloops(q))
    N=norm(v,tris(q))
    G=coo_matrix((lens(v[i]-v[j])*(1.+cost*(1-np.sum(N[i]*N[j],axis=1))),(i,j)),shape=(len(v),)*2).tocsr()
    cut=np.zeros(q.size,bool)
    for _ in range(n):
        t,k,_=dijkstra(G,directed=False,indices=a,min_only=True,return_predecessors=True)
        h=t.argmax()
        path=[h]
        while k[h]>=0:
            b=k[h]
            cut|=((i==h)&(j==b))|((i==b)&(j==h))
            path.append(b)
            h=b
        a=np.unique(np.r_[a,path])
    # Split seams along edges and solve again inside Blender.
    uq=np.zeros((*q.shape,2))
    sub,Q=loop_cut(q,uq,np.zeros(len(q),int),extra=lambda ii,jj:cut[ii])
    return v[sub],Q
def cases(m):
    for a in [47,85]:
        p=m.parts[a]
        f=max(islands(p),key=len)
        for cost in [0.,.6]:
            for n in [2,3,4]:
                v,Q=addcuts(p,f,n,cost)
                yield a,'Path%s_%s'%(n,cost),f,v,Q
        # Keep outer strips, merge small pieces with adjoining charts.
        for count in [12,20,32]:
            w=merged(p,f,a,count)
            for i in np.unique(w):
                ff=f[w==i]
                sub,Q=loop_cut(p.q[ff],np.zeros_like(p.uv[ff]),np.zeros(len(ff),int))
                yield a,'Region%d'%count,ff,p.v[sub],Q
def merged(p,f,ai,tgt):
    idx=np.zeros(len(p.q),int)
    for j,(a,me,k,us) in enumerate(options()):
        if a==ai and me=='chart':idx[k]=j
    lab=idx[f];q=p.q[f]
    i,j=edgepairs(q)
    a,b=i//4,j//4
    v=p.v[q];N=unit(np.cross(v[:,2]-v[:,0],v[:,3]-v[:,1]))
    A=quadarea(v)
    weight=lens((v-np.roll(v,-1,axis=1)).reshape(-1,3)[i])**.6*(.07+np.clip((N[a]*N[b]).sum(-1),0.,1.)**2)
    while len(np.unique(lab))>tgt:
        keep=lab[a]!=lab[b]
        h,k=np.r_[a[keep],b[keep]],np.r_[b[keep],a[keep]]
        w=np.bincount(lab,weights=A**.44)
        active=np.unique(lab[h]);u=active[np.argmin(w[active])]
        dest=lab[k[lab[h]==u]]
        val=np.bincount(dest,weights=np.tile(weight[keep],2)[lab[h]==u])
        lab[lab==u]=np.argmax(val)
    return lab
def save(tag,examples):
    data=[];v=[];q=[];n=0
    for a,method,f,V,Q in examples:
        q.append(Q+n);v.append(V);n+=len(V)
        data.append((a,method,f))
    np.savez(D/(tag+'.npz'),v=np.vstack(v),q=np.vstack(q))
    (D/(tag+'.pkl')).write_bytes(pickle.dumps(data))
def get(tag):
    data=pickle.loads((D/(tag+'.pkl')).read_bytes())
    d=[np.load(D/(tag+'_'+name+'.npy')).astype(float) for name in methods]
    j=0
    for i,method,idx in data:
        n=j+len(idx)
        yield i,method,idx,[u[j:n] for u in d]
        j=n
def testcut(tag='tipcut'):
    m=projects();out=defaultdict(list)
    for i,me,idx,us in get(tag):
        x=m.parts[i].v[m.parts[i].q[idx]]
        A=quadarea(x);c=[]
        for u in us:
            z=canon(u,A.sum());bc=sum(qa(z).min(1)<1e-8)
            pairs,ar=overlaps(z,1.e-9) if bc<max(15,.004*len(idx)) else (np.arange(1000),None)
            c.append((bc+len(np.unique(pairs%len(idx))),round(score(x,z),2),bc,len(pairs)))
        entry=min(c)
        out[(i,me)].append([len(idx),entry[0],entry[1]*A.sum(),A.sum(),entry[2],entry[3]])
    for k,r in out.items():
        h,b,s,w,t,z=np.array(r).sum(0)
        print(k,len(r),int(b),round(s/w,3),int(t),int(z))
if __name__=='__main__':save('tipcut',cases(projects()))