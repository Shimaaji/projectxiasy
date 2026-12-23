from meshlib import *
tmp=D/'交换检查'
def read(tag):
    d=dict(np.load(tmp/(tag+'.npz')))
    return {str(n):(d[str(j)+'.a'],d[str(j)+'.k']) for j,n in enumerate(d['names'])}
def canon(Q,U):
    ix=Q.argmin(1)[:,None]+np.arange(Q.shape[1])[None,:]
    ii=np.arange(len(Q))[:,None],ix%Q.shape[1]
    A=Q[ii];j=np.lexsort(A.T[::-1])
    return A[j],U[ii][j]
def check(kind):
    pack=dict(np.load(D/'package.npz'))
    meta=json.loads((D/'package.json').read_text('utf8'))
    entries={r['name']:r['key'] for r in meta['entries']+meta['portrait']}
    a=read(kind+'_original')
    report=json.loads((tmp/(kind+'.json')).read_text('utf8'))
    for fmt in ['fbx','glb']:
        b=read(kind+'_'+fmt)
        assert set(a)==set(b)
        byname={}
        for name,(r,ir) in a.items():
            f,jf=b[name]
            key=entries[name.removeprefix('试背 · ')]
            v=pack[key+'v'].astype(float)
            if kind=='wear' and name.startswith('试背 · '):
                v[:,0]*=-1;v[:,1]=.00134*(149.+306.*.108*.401)-v[:,1]-.108*v[:,2];v[:,2]+=.00134*602.
            q=pack[key+'q'];u=pack[key+'uv.UVMap']
            assert abs(r[:,:3]-v[q.ravel()]).max()<1.e-6 and abs(r[:,3:]-u.reshape(-1,2)).max()<1.e-7,name
            delta,verts=cKDTree(v).query(f[:,:3])
            assert len(np.unique(verts))==len(v),(name,len(v),len(np.unique(verts)))
            if fmt=='fbx':
                A,U=canon(q,u);B,V=canon(verts.reshape(-1,4),f[:,3:].reshape(-1,4,2))
            else:
                A,U=canon(q.ravel()[ir],u.reshape(-1,2)[ir]);B,V=canon(verts[jf],f[:,3:][jf])
            err=float(abs(U-V).max());mx=float(max(delta))
            assert np.array_equal(A,B) and err<1.e-6 and mx<1.e-6,(fmt,name,(A!=B).sum(),mx,err)
            byname[name]=dict(max_distance_mm=mx*1000,max_uv=err,faces=len(A))
        record=dict(verified=len(byname),max_distance_mm=max(a['max_distance_mm'] for a in byname.values()),max_uv=max(a['max_uv'] for a in byname.values()),details=byname)
        report[fmt]['verified']=record
        print(kind,fmt,record['verified'],record['max_distance_mm'],record['max_uv'],flush=True)
    return report
if __name__=='__main__':
    result={k:check(k) for k in ['body','wear','bag','folio','case','head']}
    savejson(C/'交换文件_逐面回读.json',result)
