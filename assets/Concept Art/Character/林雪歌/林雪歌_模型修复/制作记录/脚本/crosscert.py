from trackcontact import *
from trimesh.triangles import closest_point
def certificate(tag):
    table=json.loads((D/f'contact_{tag}.json').read_text('utf-8'))
    m=reopened(tag)
    ns=[p.params['outname'] for p in m.parts]
    T=[p.v[p.q.ravel()[p.params['split']]]*1.35 for p in m.parts]
    samples=np.load(D/f'contact_pairs_{tag}.npz')
    e=[];tol=[]
    for row in table:
        i,j=map(ns.index,row['objects'])
        ab=samples[f'{i}_{j}']
        A,B=T[i][ab[:,0]],T[j][ab[:,1]]
        loc,sel=between(A,B)
        v=np.array(row['segment_um']).reshape(-1,3)*.001
        assert len(v)==2*sel.sum()
        for xyz in (A,B):
            points=xyz[sel].repeat(2,axis=0)
            q=closest_point(points,v)
            e.extend(lens(q-v))
        if not sel.all():tol.append([*row['objects'],int((~sel).sum())])
    print(tag,len(e),'endpoint deviations (mm)',np.percentile(e,[50,95,100]),'tolerance contacts',tol,flush=True)
    assert np.max(e)<.001
    out=dict(object_pairs=len(table),bvh_pairs=sum(len(a) for a in samples.values()),contact_traces=len(e)//4,nonprojected=tol,endpoint_distance_max_mm=float(np.max(e)),grouping=Counter(row['category'] for row in table))
    savejson(C/f'crosscert_{tag}.json',out)
if __name__=='__main__':
    certificate('main');certificate('alt')