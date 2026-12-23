"""Relieve inner back-hair around the auricle. This stage changes vertex positions only."""
from base import *
from inter import pairs,info
from clearance import clearance
from meshlib import Model
def weight(a,b,x):
    s=np.clip((x-a)/(b-a),0.,1.)
    return s*s*(3-2*s)
def warp(v,up,bk):
    x,y,z=v.T;h=abs(x)
    # Local metric coordinates in mm, right and left remain asymmetric.
    reg=weight(88.,100.,x)*weight(123.,110.,x)*weight(-34.,-20.,y)*weight(6.,-10.,y)*weight(1394.,1416.,z)*weight(1444.,1425.,z)
    off=np.zeros_like(v)
    off[:,1]=reg*bk*(1.-.43*weight(1414.,1425.,z))*weight(-39.,-9.,y)
    off[:,2]=reg*up*weight(1396.,1420.,z)
    return off
def ear_face(v,f,sgn,threshold=98.):
    x,y,z=v.T
    mask=(x*sgn>=threshold)&(y>=-27.)&(y<=6.)&(z>=1369.)&(z<=1424.)
    return mask[f].any(1)
def passcheck(d,both=True,threshold=98.):
    scores={}
    for sg in [1,-1]:
        ids=[17] if not both else [i+1 for i,g in enumerate(json.loads((D/'package.json').read_text('utf8'))['entries']) if g['mat']=='Hair']
        temp={'pairs':[]}
        v=d['1v'];f=d['1f']
        patch=f[ear_face(v,f,sg,threshold)]
        u,k=np.unique(patch.ravel(),return_inverse=True)
        temp['1v']=v[u];temp['1f']=k.reshape(-1,3)
        cross=0;parts=[]
        for ix in ids:
            V=d[str(ix)+'v'];F=d[str(ix)+'f']
            bbox=(V[:,0]*sg>67.)&(V[:,1]>-55.)&(V[:,1]<35.)&(V[:,2]>1340)&(V[:,2]<1460)
            if not bbox.any():continue
            subset=F[bbox[F].any(1)]
            n,j=np.unique(subset.ravel(),return_inverse=True)
            V,F=V[n],j.reshape(-1,3)
            inter=pairs(np.vstack([temp['1v'],V]),np.vstack([temp['1f'],F+len(u)]),split=len(k)//3)
            cross+=len(inter)
            temp[str(ix)+'v']=V;temp[str(ix)+'f']=F
            parts.append(ix)
        measure=clearance(temp,[1],parts) if not cross else None
        scores['L' if sg==1 else 'R']=dict(faces=len(patch),points=len(u),hits=cross,closest=measure)
    return scores
def trial():
    d=dict(np.load(D/'contacts1.npz'))
    v=d['17v'].astype(float).copy()
    print('All hair',passcheck(d))
    for up,bk in [(0.,0.),(1.4,.5),(1.55,.5),(1.6,.6),(1.7,.65),(1.8,.7)]:
        shift=warp(v,up,bk);d['17v']=v+shift
        r=passcheck(d)
        s=passcheck(d,both=False,threshold=96.)
        def brief(x):return (x['hits'],None if x['hits'] else [x['closest']['b'],float(round(x['closest']['distance_mm'],3))])
        print(up,bk,'#',np.count_nonzero(np.linalg.norm(shift,axis=1)>1.e-4),'98mm',*(brief(o) for o in r.values()),'96mm',*(brief(o) for o in s.values()),flush=True)
if __name__=='__main__':trial()

def apply_layer():
    m=Model.read('ear-before/model')
    p=m.get('03 | 后发与右翘梢')
    v=p.v*1.34;up,bk=1.63,.6
    off=warp(v,up,bk)
    new=v+off;dif=np.linalg.norm(off,axis=1)
    p.v=new/1.34
    p.val('耳廓避让',off*.001)
    # Push the flow vector by the deformation gradient, preserving its magnitude.
    flow=p.attrs['Flow'].copy().astype(float)
    w=dif>0
    d=warp(v+flow*.01,up,bk)-warp(v-flow*.01,up,bk)
    flow[w]=unit(flow[w]+d[w]/.02)*np.linalg.norm(flow[w],axis=1)[:,None]
    p.val('Flow',flow)
    bad,hits=info(p)
    print('modification',w.sum(),'>0.01mm',(dif>.01).sum(),'max mm',dif.max(),'bad/self',len(bad),len(hits))
    assert len(hits)==len(bad)==0
    assert (p.v[~w]==(new/1.34)[~w]).all()
    m.save('model')
    from layout import validate
    report=validate(Model(m,Model.read('bag3'),Model.read('canvases'),Model.read('watercolor')),save=False)
    assert all(x['overlaps']==x['negative']==0 for x in report.values())
    savejson(C/'成品_八套UV.json',report)
def check_saved():
    start=dict(np.load(D/'ear-before/contacts1.npz'))
    final=dict(np.load(D/'contacts1.npz'))
    before=passcheck(start);after=passcheck(final)
    assert all(a['hits']==0 for a in after.values())
    a,b=np.load(D/'ear-before/package.npz'),np.load(D/'package.npz')
    for k in a.files:
        if k in ('p016.v','p016.attr.Flow'):continue
        assert np.array_equal(a[k],b[k]),k
    off=final['17v'].astype(float)-start['17v']
    diff=np.linalg.norm(off,axis=1)
    assert diff.max()<1.75 and (diff[start['17v'][:,0]<0]==0).all()
    check=np.linalg.norm(off-b['p016.attr.耳廓避让']*1000,axis=1).max()
    assert check<.0003
    out=dict(patch='03 | 后发与右翘梢',method='Ear region contains all triangles with at least one vertex in |x| >= 98 mm, -27 <= y <= 6 mm, 1369 <= z <= 1424 mm. Tested against all hair triangles in a larger region using Blender topology. Attachments on the surrounding scalp excluded.',before=before,after=after,actual_moved=int((diff>0).sum()),above_0_01mm=int((diff>.01).sum()),max_mm=diff.max(),attribute_error_mm=check,unchanged='all remaining mesh coordinates, topology and UV. Corresponding Flow vectors updated.')
    savejson(C/'耳廓避让.json',out)
    print(out,flush=True)

