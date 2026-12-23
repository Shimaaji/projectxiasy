from ink import *
import shutil
def compare_export(s):
    baseline=dict(np.load(D/'reopened_main.npz'));data=dict(np.load(D/f'reimport_{s}.npz'))
    spec=json.loads((D/'package_main.json').read_text('utf8'))
    names=list(data['names']);result={}
    def canonical(A,U):
        n,m=A.shape
        off=np.argmin(A,1)
        ix=np.arange(n)[:,None],(np.arange(m)[None,:]+off[:,None])%m
        a=A[ix]
        i=np.lexsort(a.T[::-1])
        return a[i],U[ix][i]
    for row in spec:
        k=row['name'];a=str(row['id'])+'_';b=str(names.index(k))+'_'
        v=baseline[a+'V'];q=baseline[a+'Q'];f=baseline[a+'loops'];u=baseline[a+'uv']
        t=data[b+'v']
        dist,ids=cKDTree(v).query(t)
        assert len(np.unique(ids))==len(ids)==len(v)
        if s=='fbx':
            A,U=canonical(q,u)
            B,V=canonical(ids[data[b+'q']].reshape(-1,4),data[b+'uv'].reshape(-1,4,2))
        else:
            A,U=canonical(q.ravel()[f],u.reshape(-1,2)[f])
            B,V=canonical(ids[data[b+'f']],data[b+'u'])
        err=float(abs(U-V).max())
        assert np.array_equal(A,B) and err<1.0e-6 and np.max(dist)<.000001,(s,k,int((A!=B).sum()),err)
        result[k]=[float(dist.max())*1000,err]
    report=dict(verified=len(result),max_distance_mm=float(np.max(list(result.values()),axis=0)[0]),max_uv=float(np.max(list(result.values()),axis=0)[1]),details=result)
    savejson(C/f'reimport_{s}_coordinates.json',report)
    print(s,report['verified'],report['max_distance_mm'],report['max_uv'])
if __name__=='__main__':
    for s in ['fbx','glb']:compare_export(s)
    out=O/'交换文件';out.mkdir(exist_ok=True)
    for ext in ['fbx','glb']:
        f=next((D/'交换检查').glob('*.'+ext));shutil.copy2(f,out/f.name)
