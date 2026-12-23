from ink import *
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from collections import Counter
def reopened(kind='main'):
    full=Model.read('dressed')
    m=game_model(kind,m=full)
    spec=json.loads((D/('package_'+kind+'.json')).read_text('utf8'))
    npz=dict(np.load(D/('reopened_'+kind+'.npz')))
    assert len(spec)==len(m.parts)
    for p,row in zip(m.parts,spec):
        a=str(row['id'])+'_'
        assert p.name==row['orig']
        p.params['outname']=row['name']
        p.v=npz[a+'V'].astype('d')/.00135
        p.q=npz[a+'Q'].astype('i')
        p.uv=npz[a+'uv'].astype('d')
        p.params['split']=npz[a+'loops'].astype('i')
        assert np.array_equal(p.params['split'][:,0]//4,np.repeat(np.arange(len(p.q)),2))
    return m
def dot(a,b):return np.einsum('ij,ij->i',a,b)
def wedge(v,f):
    # Two incident triangles can still overlap along a segment other than their shared vertex.
    # Intersect their tangent cones; a positive combination on both sides implies a crossover.
    pairs=np.concatenate([np.roll(f,-k,axis=1) for k in range(3)])
    order=np.argsort(pairs[:,0])
    t=pairs[order,0]
    tri=np.arange(len(pairs))[order]%len(f)
    t1,t2=[],[]
    for d in range(1,np.max(np.bincount(t))):
        ids=np.flatnonzero(t[:-d]==t[d:])
        t1.append(ids);t2.append(ids+d)
    a=np.concatenate(t1);b=np.concatenate(t2)
    lo=pairs[order[a]];hi=pairs[order[b]]
    left=lo[:,1:];right=hi[:,1:]
    adj=(left[:,:,None]==right[:,None,:]).any((1,2))
    P=unit(v[lo[:,1]]-v[lo[:,0]])
    Q=unit(v[lo[:,2]]-v[lo[:,0]])
    R=unit(v[hi[:,1]]-v[hi[:,0]])
    S=unit(v[hi[:,2]]-v[hi[:,0]])
    A=unit(np.cross(P,Q));B=unit(np.cross(R,S))
    X=np.cross(A,B);flat=lens(X)<1.e-10
    X=unit(X)
    def inside(U,V,N,X):
        return (dot(np.cross(U,X),N)>1.e-10)&(dot(np.cross(X,V),N)>1.e-10)
    cross=np.zeros(len(adj),bool)
    for vec in [X,-X]:
        cross|=(~adj)&(~flat)&inside(P,Q,A,vec)&inside(R,S,B,vec)
    plane=flat&(inside(P,Q,A,R)|inside(P,Q,A,S)|inside(R,S,B,P)|inside(R,S,B,Q)|inside(P,Q,A,unit(R+S))|inside(R,S,B,unit(P+Q)))
    hit=cross|plane
    return np.c_[tri[a[hit]],tri[b[hit]],lo[hit,0]]
def partcheck(p):
    from inter import info
    f=p.q.ravel()[p.params['split']]
    e=np.c_[p.q.ravel(),np.roll(p.q,-1,1).ravel()]
    graph=coo_matrix((np.ones(len(e)),e.T),shape=(len(p.v),)*2)
    count,cc=connected_components(graph,directed=False)
    uv,count2=np.unique(np.sort(e,1),axis=0,return_counts=True);u=uv[count2==1]
    if len(u):
        ids,reindex=np.unique(u,return_inverse=True)
        bound=coo_matrix((np.ones(len(u)),reindex.reshape(-1,2).T),shape=(len(ids),)*2)
        n,co=connected_components(bound,directed=False)
        cycles=sorted(np.bincount(co).tolist())
        diameter=[float(np.max(np.ptp(p.v[ids[co==k]],axis=0))*1.35) for k in range(n)]
    else:cycles=[];diameter=[]
    W=wedge(p.v,f)
    bad,hit=info(p)
    nt=0;neg=[]
    for a in range(count):
        idx=f[cc[f[:,0]]==a]
        V=p.v[idx]
        mid=V.mean((0,1));A,B,H=(V-mid).transpose(1,0,2)
        vol=np.sum(dot(A,np.cross(B,H)))/6.
        if len(u) and (cc[u[:,0]]==a).any():continue
        nt+=1
        if vol<0:neg.append((a,len(V),round(float(vol),4)))
    if len(W) or len(neg) or len(hit) or count>1 or (cycles and min(cycles)<11):
        print(p.name,'wedges',len(W),'neg',neg[:5],'alt diag hits',len(hit),'bad',len(bad),'CC',count,'rims',cycles[:12],'min',round(min(diameter),1) if diameter else '-')
    return dict(components=count,closed=nt,negative=neg,cycles=cycles,min_span_mm=min(diameter) if diameter else None,wedge=W.tolist(),both_cuts=hit.tolist(),slender=len(bad))
def check(kind):
    m=reopened(kind)
    parts={p.params['outname']:partcheck(p) for p in m.parts}
    pts=np.vstack([p.v for p in m.parts])
    uniq,start,j,c=np.unique(pts,axis=0,return_index=True,return_inverse=True,return_counts=True)
    i=np.repeat(np.arange(len(m.parts)),[len(p.v) for p in m.parts])
    places=Counter(' / '.join(m.parts[x].params['outname'] for x in i[j==k]) for k in np.where(c>1)[0])
    counts={}
    for surf in [True,False]:
        ids=[];faces=[];typ=[]
        for p in m.parts:
            if 'TripoID' in p.attrs and bool(p.params.get('headpart',False))==surf:
                v=p.attrs['TripoID'].ravel().astype(int)
                ids+=list(v[v>0]);n=p.params['native']
                if 'TripoJoin' in p.attrs:
                    join=p.attrs['TripoJoin'][:,0].astype(int);ids+=list(join[join>0])
                orig=n['kept_faces'];t=n['edits'];faces+=list(orig[orig>=0]);typ+=list(t)
        counts['head' if surf else 'body']=dict(ids=len(set(ids)),occurrences=len(ids),Faces=len(set(faces)),edit_types={str(int(k)):int(c) for k,c in Counter(typ).items()})
    total={k:sum(a[k] if type(a[k])==int else len(a[k]) for a in parts.values()) for k in ['components','closed','negative','cycles','wedge','both_cuts','slender']}
    print(kind,total,counts)
    print('coords shared',sum(places.values()),'extra verts',len(pts)-len(uniq))
    savejson(C/('seams_'+kind+'.json'),dict(objects=parts,total=total,provenance=counts,positions=len(uniq),repeated_locations=sum(places.values()),bounds_m=(np.vstack([pts.min(0),pts.max(0)])*.00135).tolist(),seam_points=places))
if __name__=='__main__':
    for k in sys.argv[1:] or ['main','alt']:check(k)