from artsuite import *
from collections import Counter
import csv,math
def desc(pair):
    a,b=sorted([int(s[:2]) for s in pair])
    if a==1 and b==1:return '唇线贴合'
    if b<=2:return '眼眶与眼部叠层'
    if a==1:return '颈部与衣领'
    if b==6:return '发饰固定位置'
    if b==5 and a==5:return '马尾卷束交接'
    if b<=5:return '发根与发片交接'
    if a==7:return '袖口与手腕'
    if a==8:return '短袜进入鞋口'
    if a==13:return '鞋面与鞋底附件'
    if b==12:return '披肩与蝴蝶结'
    if a==10 and b==10:return '外套扣饰与口袋'
    return '领口、前襟与饰带'
def dot(a,b):return np.sum(a*b,axis=-1)
def between(A,B):
    N=unit(np.cross(A[:,1]-A[:,0],A[:,2]-A[:,0]))
    M=unit(np.cross(B[:,1]-B[:,0],B[:,2]-B[:,0]))
    D=unit(np.cross(N,M))
    Q=M-dot(M,N)[:,None]*N
    origin=A[:,0]+Q*(dot(B[:,0]-A[:,0],M)/np.maximum(dot(Q,Q),1.e-28))[:,None]
    # Project the finite plane sections onto the shared intersection line.
    def cut(x,n,o):
        z=dot(x-o[:,None],n[:,None]);z[abs(z)<1.e-9]=0.
        t=dot(x-origin[:,None],D[:,None])
        v=np.roll(z,-1,1);w=np.roll(t,-1,1)
        j=(np.sign(v)*np.sign(z)<=0)
        with np.errstate(divide='ignore',invalid='ignore'):r=np.where(z==v,t,(v*t-z*w)/(v-z))
        return np.where(j,r,1.e6).min(1),np.where(j,r,-1.e6).max(1)
    a,b=cut(A,M,B[:,0]);c,d=cut(B,N,A[:,0]);L=np.maximum(a,c);H=np.minimum(b,d)
    valid=(H>=L-1.e-7)&(lens(Q)>1.e-9)
    pos=origin[:,None]+D[:,None]*np.stack([L,H],1)[:,:,None]
    # Rare single-precision BVH boundary contacts are reported separately.
    if np.any(~valid):
        source=A[~valid];target=B[~valid]
        d=lens(source[:,:,None]-target[:,None])
        flat=np.argmin(d.reshape(-1,9),axis=1)
        it=np.arange(len(flat))
        pos[~valid]=((source[it,flat//3]+target[it,flat%3])*.5)[:,None]
    return pos,valid
def collect(tag):
    rows=json.loads((D/f'package_{tag}.json').read_text('utf8'))
    q=datum('reopen_'+tag+'_qc')
    m=reopened(tag)
    triangles=[]
    for p in m.parts:triangles.append(p.v[p.q.ravel()[p.params['split']]]*1.35)
    cuts=np.load(D/f'contact_pairs_{tag}.npz')
    report=[];table=[];vv=[]
    for key,pairs in cuts.items():
        a,b=map(int,key.split('_'))
        xa,xb=pairs.T
        pos,valid=between(triangles[a][xa],triangles[b][xb])
        pieces=[rows[o]['name'] for o in (a,b)]
        assert len(pairs)==q['cross'][' / '.join(pieces)]
        sel=pos[valid];vv.append((len(pos),sum(valid)))
        if not len(sel):sel=pos
        pts=sel.reshape(-1,3)
        lo=pts.min(0);hi=pts.max(0)
        small=lens(sel[:,1]-sel[:,0])<.0003
        areaA=np.unique(xa//2);areaB=np.unique(xb//2)
        report.append(dict(objects=pieces,category=desc(pieces),hits=len(pairs),short=int(small.sum()),tol_only=int((~valid).sum()),segment_um=np.rint(sel*1000).astype('i').ravel().tolist(),bounds_mm=[lo.tolist(),hi.tolist()],quads=[len(areaA),len(areaB)]))
        table.append([*pieces,desc(pieces),len(pairs),len(areaA),len(areaB),int((~valid).sum()),*[float(round(t,4)) for t in np.r_[lo,hi]]])
    print(tag,len(table),np.sum(vv,axis=0),Counter(v['category'] for v in report),[(r['objects'],r['hits'],r['tol_only']) for r in report if r['tol_only']][:3])
    savejson(D/f'contact_{tag}.json',report)
    with (A/('主版' if tag=='main' else '对照版')).with_name(('主版' if tag=='main' else '对照版')+'_跨物件接触.csv').open('w',encoding='utf-8-sig',newline='') as f:
        writer=csv.writer(f);writer.writerow(['物件 A','物件 B','检查部位','BVH 三角接触对','A 涉及四边面','B 涉及四边面','仅浮点容差命中','最小 X (mm)','最小 Y (mm)','最小 Z (mm)','最大 X (mm)','最大 Y (mm)','最大 Z (mm)']);writer.writerows(table)
if __name__=='__main__':
    collect('main');collect('alt')