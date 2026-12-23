from heal import *
from survey import cc
def shells(a):
    ind=np.cumsum(a.sizes)-a.sizes;ii=np.arange(len(a.ix))+1;ii[ind+a.sizes-1]=ind
    e=np.column_stack([a.ix,a.ix[ii]])
    h=np.sort(e,axis=1).astype('int64')@np.array([len(a.v),1])
    O=np.argsort(h);u,v=O[:-1],O[1:]
    valid=(h[u]==h[v])&(e[u,0]==e[v,1])
    fi=np.arange(len(a.sizes)).repeat(a.sizes)
    lab=cc(fi[u[valid]],fi[v[valid]],len(a.faces))
    return lab
def report(s,show=True):
    a=Source(s);lab=shells(a)
    ic=incidence([q.tolist() for q in a.faces])
    e=np.array([t for t in ic.values() if len(t)==2])
    np.save(D/(s+'-surfs.npy'),cc(e[:,0],e[:,1],len(a.faces)))
    rows=[]
    for i in np.unique(lab):
        mask=lab==i
        ix=np.unique(a.ix[mask.repeat(a.sizes)])
        v=a.v[ix]
        rows.append(f"{i:3} ({a.vcomp[ix[0]]:2}) {len(v):4} {str(np.rint(np.r_[v.min(0),v.max(0)]).astype(int).tolist()):32} {sorted(np.unique(a.labels[mask]).tolist())[:5]}")
    (D/(s+'s.txt')).write_text('\n'.join(rows),'utf8')
    np.save(D/(s+'_shells.npy'),lab)
    if show:print(s,len(rows));print('\n'.join(rows[:30]))
if __name__=='__main__':
    for s in 'hbkpa':report(s,s in 'hbk')

