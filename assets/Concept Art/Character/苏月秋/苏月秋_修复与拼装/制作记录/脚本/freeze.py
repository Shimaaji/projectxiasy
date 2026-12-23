"""Snapshot the post-repair arrays and their schema for the offline Blender rebuild."""
from base import *
from packlayers import digest
import shutil
def seal():
    dst=W/'构建数据'
    dst.mkdir(exist_ok=True)
    model=O/'苏月秋_四边面修复.blend'
    verified=json.loads((C/'工程回读.json').read_text('utf8'))
    assert verified['sha256']==digest(model)
    copied=dst/'package.npz'
    d=dict(np.load(D/'package.npz',allow_pickle=False))
    assert all(t.dtype.kind in 'fiu' and np.isfinite(t).all() for t in d.values())
    np.savez_compressed(copied,**d)
    check=dict(np.load(copied,allow_pickle=False))
    assert set(check)==set(d) and all(a.dtype==check[k].dtype and np.array_equal(check[k],a) for k,a in d.items())
    assert (C/'网格索引.json').read_bytes()==(D/'package.json').read_bytes()
    shutil.copy2(D/'package.json',dst/'package.json')
    assets=[copied,dst/'package.json',*sorted(T.glob('*.png'))]
    assert len(assets)==11
    savejson(dst/'manifest.json',dict(format='numeric npz + utf8 json + 9 PNG',blender=verified['blender'],source_sha256=digest(model),arrays=len(d),hashes={p.relative_to(O).as_posix():digest(p) for p in assets}))
    print(len(d),'numeric arrays,',copied.stat().st_size,'bytes. Hashes verified.')
if __name__=='__main__':seal()

