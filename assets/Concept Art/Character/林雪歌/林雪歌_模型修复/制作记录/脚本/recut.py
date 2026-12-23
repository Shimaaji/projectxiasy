from charts import *
from scipy.sparse.csgraph import maximum_flow
def pcost(p,idx,fld,r=12,edge_bias=None):
    q=p.q[idx]
    i,j=edgepairs(q)
    a,b=i//4,j//4
    # compact minimum cuts along deep fold or short rows
    x=p.v[q];l=lens((x-np.roll(x,-1,axis=1)).reshape(-1,3)[i])
    n=unit(np.cross(x[:,2]-x[:,0],x[:,3]-x[:,1]))
    weight=l*np.power(np.maximum((n[a]*n[b]).sum(-1),0.)+.155,.7)*(1.+.8*np.abs(fld[a]+fld[b])/r)
    if edge_bias is not None:weight*=edge_bias(i,j)
    k=len(fld)
    data=np.maximum(1,np.rint(120*np.r_[weight,weight,quadarea(x)*abs(fld)/r**2*1.6])).astype(int)
    left=np.where(fld>0,k,np.arange(k))
    right=np.where(fld>0,np.arange(k),k+1)
    net=coo_matrix((data,(np.r_[a,b,left],np.r_[b,a,right])),shape=(k+2,)*2,dtype=int).tocsr()
    result=maximum_flow(net,k,k+1)
    from scipy.sparse.csgraph import breadth_first_order
    g=net-result.flow
    g.eliminate_zeros()
    active=breadth_first_order(g,k,directed=True,return_predecessors=False)
    group=np.zeros(k+2,int);group[active]=1
    return group[:k]
def xcut(p,idx):
    import xatlas
    q=p.q[idx]; v=p.v
    x=xatlas.Atlas()
    x.add_mesh(v.astype('f'),tris(q).astype('u4'))
    c=xatlas.ChartOptions()
    c.max_iterations=3;c.max_cost=3.2;c.straightness_weight=8.
    x.generate(chart_options=c)
    k=x.get_mesh_vertex_assignment(0)[1][x[0][1][:,0]]
    print(Counter(k[:len(q)]))
    return k[:len(q)]
def fields(p,idx):
    x,y,z=p.v[p.q[idx]].mean(1).T
    if p.mat=='Face':
        yield 'Visage',pcost(p,idx,y+15+.48*np.maximum(z-1102,0.),r=13)
        yield 'Half',pcost(p,idx,y+5.,r=9.8)
    if p.params.get('tag') in ['TailCore','EntireTail']:
        y0=np.interp(z,[954,990,1050,1110,1160,1200],[25.,18.,17.,30.,21.,0.])
        f=y-y0
        g=x-np.interp(z,[954,990,1050,1110,1160,1200],[124.,106.,122.,120.,95.,70.])
        yield 'Along',pcost(p,idx,f,r=9)
        yield 'Across',pcost(p,idx,f-.45*g,r=9)
        yield 'Seam',pcost(p,idx,f+.4*g,r=12)
        yield 'Around',pcost(p,idx,f,r=9)*2+pcost(p,idx,z-1160+.5*(x-95),r=7)
        yield 'chart',xcut(p,idx)
def recut():
    m=projects()
    data=[];v=[];q=[];n=0
    for a,p in enumerate(m.parts):
        if p.mat!='Face' and p.params.get('tag') not in ['TailCore','EntireTail']:continue
        idx=max(islands(p),key=len)
        for method,lab in fields(p,idx):
            _,k=partition(p.q[idx],np.zeros_like(p.uv[idx]),lab)
            print(a,method,sorted(Counter(k).values(),reverse=True)[:12])
            for i in set(k):
                f=idx[k==i]
                ids,Q=loop_cut(p.q[f],np.zeros_like(p.uv[f]),np.zeros(len(f),int))
                q.append(Q+n);v.append(p.v[ids]);n+=len(ids)
                data.append((a,method,f))
    np.savez(D/'recut.npz',v=np.vstack(v),q=np.vstack(q))
    (D/'recut.pkl').write_bytes(pickle.dumps(data))
def options():
    data=pickle.loads((D/'recut.pkl').read_bytes())
    d=[np.load(D/('recut_'+name+'.npy')).astype(float) for name in methods]
    j=0
    for i,method,idx in data:
        n=j+len(idx)
        yield i,method,idx,[u[j:n] for u in d]
        j=n
def metrics():
    m=projects()
    for i,method,idx,us in options():
        if len(idx)<36:continue
        x=m.parts[i].v[m.parts[i].q[idx]]
        out=[]
        for u in us:
            z=canon(u,quadarea(x).sum())
            bc=sum(qa(z).min(1)<1e-8)
            pairs,ar=overlaps(z,1.e-9) if bc<max(12,.004*len(idx)) else (range(9999),None)
            out.append('%3d:%3d %.2f'%(bc,len(pairs),score(x,z)))
        print(i,method,len(idx),' '.join(out))
if __name__=='__main__':recut()