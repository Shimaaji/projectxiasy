from base import *
from scipy.spatial import cKDTree
from collections import Counter
a=dict(np.load(D/'newbase_qc.npz'))
b=dict(np.load(D/'newbase_stage.npz'))
reports={}
for k,s in [('j','j66'),('k','k141')]:
    model=dict(np.load(D/f'low_{k}.npz'))
    def triples(index,uv):
        return np.column_stack((index.ravel()*4.,uv.reshape(-1,2)))
    raw=triples(model[s+'faces']+1,model[s+'uvs'])
    after=np.vstack([triples(b[name+'id'][a[name+'q']],b[name+'uv']) for name in a['names'] if name.startswith(k)])
    after=after[after[:,0]>0]
    d0=cKDTree(after).query(raw)[0];d1=cKDTree(raw).query(after)[0]
    rec={'source':s,'raw_uv_loops':len(raw),'after_uv_loops_at_source_ids':len(after),'raw_distinct_uv_per_id':len(np.unique(raw,axis=0)),'after_distinct_uv_per_id':len(np.unique(after,axis=0)),'max_raw_to_stage':float(d0.max()),'max_stage_to_raw':float(d1.max()),'raw_mismatch_over_1e-6':int(np.sum(d0>1.e-6)),'stage_mismatch_over_1e-6':int(np.sum(d1>1.e-6))}
    print(rec);reports[k]=rec
savejson(C/'checkpoint_02_originalUV.json',reports)
