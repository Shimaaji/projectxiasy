"""Segment intersection traces for offline review. The source of the pair list is Blender's BVH."""
from base import *
import gzip,csv,collections
LIVE=D/'livegeom.npz'
def cut_through(F,O):
    # Intersect each triangle's edges with the other's plane, limiting to the other triangle.
    u=O[:,1]-O[:,0];v=O[:,2]-O[:,0]
    n=unit(np.cross(u,v))
    delta=F-O[:,:1]
    dist=(delta*n[:,None,:]).sum(-1)
    denom=dist-np.roll(dist,-1,axis=1)
    p=dist/np.where(abs(denom)<1.e-14,np.inf,denom)
    points=F+p[:,:,None]*(np.roll(F,-1,axis=1)-F)
    valid=(abs(denom)>1.e-14)&(p>=-1.e-8)&(p<=1.+1.e-8)
    for j in range(3):
        q=O[:,j];e=O[:,(j+1)%3]-q
        toward=unit(np.cross(n,e))
        signed=((points-q[:,None,:])*toward[:,None,:]).sum(-1)
        valid&=signed>-1.e-7
    return points,valid
def segments(A,B):
    x,y=cut_through(A,B);v,w=cut_through(B,A)
    valid=np.c_[y,w]
    pts=np.concatenate((x,v),1)
    d=unit(np.cross(np.cross(A[:,1]-A[:,0],A[:,2]-A[:,0]),np.cross(B[:,1]-B[:,0],B[:,2]-B[:,0])))
    t=(pts*d[:,None,:]).sum(-1)
    hi=np.where(valid,t,-np.inf).argmax(1);lo=np.where(valid,t,np.inf).argmin(1)
    segs=pts[np.arange(len(A))[:,None],np.column_stack([lo,hi])]
    mask=(valid.sum(1)>=2)&(np.linalg.norm(segs[:,0]-segs[:,1],axis=1)>1.e-7)
    return segs[mask],mask
def generate():
    entries=json.loads((D/'package.json').read_text('utf8'))['entries']
    parts={j+1:g for j,g in enumerate(entries)}
    mesh=dict(np.load(LIVE))
    points={i:mesh[p['key']+'p'].astype(float)*1000 for i,p in parts.items()}
    allseg=[];traces=[]
    cursor=0
    for number,scene in [(1,'body'),(3,'wear'),(4,'props')]:
        d=dict(np.load(D/f'contacts{number}.npz'))
        missing=0
        for a,b,n in d['pairs']:
            if number==3 and max(a,b)<=84:continue
            ix=d[f'{a}_{b}']
            def faces(i,k):return points[i][d[f'{i}f'][ix[:,k]]]
            lines,ok=segments(faces(a,0),faces(b,1))
            missing+=len(ix)-len(lines)
            entry=dict(scene=scene,a=a,b=b,start=cursor,n=len(lines),tested=int(n),length_mm=np.linalg.norm(lines[:,0]-lines[:,1],axis=1).sum())
            if a==1 and 17<=b<=20:
                h=(lines-[0,-16.08,1136.32])/.46364
                ear=(abs(h[:,:,0])>195)&(h[:,:,1]>-72)&(h[:,:,2]>503)&(h[:,:,2]<631)
                print(parts[b]['name'],'near ear approx',ear.sum(),h[ear].min(0).astype(int) if ear.any() else '',h[ear].max(0).astype(int) if ear.any() else '')
            if not len(lines):print('No visible trace',scene,a,b,n)
            traces.append(entry)
            allseg.append(lines)
            cursor+=len(lines)*2
        print('mesh set',number,'point or numeric contacts omitted',missing,flush=True)
    expected=sum(len(np.load(D/f'contacts{n}.npz')['pairs']) for n in [3,4])
    assert len(traces)==expected and all(row['n'] for row in traces)
    arr=np.concatenate(allseg).reshape(-1,3)
    savejson(D/'web'/'cuts.json',traces)
    (D/'web'/'cuts.gz').write_bytes(gzip.compress((arr*.001).astype('<f4').tobytes(),mtime=0))
    np.save(D/'cuts_mm.npy',arr)
    with (C/'分件交线.csv').open('w',encoding='utf-8-sig',newline='') as file:
        wr=csv.writer(file);wr.writerow(['几何组','部件 A','部件 B','相交三角面配对','可绘制线段','累计线长 mm'])
        for r in traces:
            wr.writerow([{'body':'校服人物','wear':'试背肩带与包件','props':'独立道具'}[r['scene']],parts[r['a']]['name'],parts[r['b']]['name'],r['tested'],r['n'],round(r['length_mm'],4)])
    print('total',len(arr)//2,len(traces))
if __name__=='__main__':generate()
