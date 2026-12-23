"""Freeze the edited collar after local shape and colour approval. Uses working caches."""
from ink import *
from layout import validate
import shutil,hashlib
def digest(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def promote():
    m=Model.read('yoke')
    old=Model.read('before-collar/model').parts[51]
    p=m.parts[51];assert len(p.q)==672 and len(p.v)==740
    assert np.array_equal(p.q[:576],old.q) and np.array_equal(p.uv[:576],old.uv)
    frame=Model()
    frame.parts=[p for p in m.parts if sheet(p)=='Cloth']
    report=validate(Model(m,*[Model.read(s) for s in ['bag3','canvases','watercolor']]),save=False)
    assert len(report)==8 and all(d['overlaps']==d['negative']==0 and 0<=d['min_uv']<=d['max_uv']<=1 for d in report.values())
    validate(frame,save=True)
    savejson(C/'成品_八套UV.json',report)
    m.save('model')
    shutil.copy2(texfile('Cloth',D/'inner'),texfile('Cloth'))
    from pack import make
    make()
    A=dict(np.load(D/'before-collar'/'package.npz')); B=dict(np.load(D/'package.npz'))
    diff=[k for k in sorted(set(A)|set(B)) if k not in A or k not in B or not np.array_equal(A[k],B[k])]
    print('different',diff)
    assert len(diff)>0 and all(k.startswith('p051.') for k in diff)
    front='p051.'
    assert np.array_equal(A[front+'uv.UVMap'],B[front+'uv.UVMap'][:576])
    assert np.array_equal(A[front+'q'],B[front+'q'][:576])
    ext=B[front+'attr.领座补面'].ravel()
    assert ext.sum()==115 and not ext[:625].any()
    disp=np.linalg.norm(B[front+'v'][:625]-A[front+'v'],axis=1)*1000
    alt=[f.name for f in T.glob('*.png') if digest(f)!=digest(D/'before-collar'/'release'/'贴图'/f.name)]
    assert alt==[texfile('Cloth').name]
    change=dict(part=p.name,prior_faces=576,added_quads=96,new_vertices=115,points_adjusted=int(np.sum(disp>1.e-4)),max_shift_mm=float(disp.max()),original_face_indices_unchanged=True,original_uv_unchanged=True,new_UV_px_at_4096=[232,383,758,507],changed_maps=alt,changes=diff,other_mesh_arrays_unchanged=True)
    print(change)
    savejson(C/'衬衣领座.json',change)
if __name__=='__main__':promote()

