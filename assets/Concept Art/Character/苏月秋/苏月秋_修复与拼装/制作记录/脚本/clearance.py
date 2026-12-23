from base import *
from numba import njit
from scipy.spatial import cKDTree
import csv
@njit(cache=True)
def dot(a,b):
    return a[0]*b[0]+a[1]*b[1]+a[2]*b[2]
@njit(cache=True)
def point_project(p,t):
    a,b,c=t
    u=b-a;v=c-a;q=p-a
    uu=dot(u,u);uv=dot(u,v);vv=dot(v,v)
    uq=dot(u,q);vq=dot(v,q)
    denom=uu*vv-uv*uv
    if denom>0.:
        s=(uq*vv-vq*uv)/denom
        if 0<=s<=1:
            j=(vq*uu-uq*uv)/denom
            if 0<=j<=1-s:
                k=a+u*s+v*j
                return dot(k-p,k-p),k
    return 1e30,a
@njit(cache=True)
def edge_edge(a,b,c,d):
    u=b-a;v=d-c;w=a-c
    A=dot(u,u);B=dot(u,v);E=dot(v,v);C=dot(u,w);F=dot(v,w)
    delta=A*E-B*B
    s=min(1.,max(0.,(B*F-C*E)/delta)) if delta>0. else 0.
    r=(B*s+F)
    if r<0.:
        t=0.
        s=min(1.,max(0.,-C/A))
    elif r>E:
        t=1.
        s=min(1.,max(0.,(B-C)/A))
    else:t=r/E
    l=a+s*u;m=c+t*v
    return dot(l-m,l-m),l,m
@njit(cache=True)
def closest(A,B,la,ha,lb,hb,ia,ib):
    best=1e28;v0=A[0,0];v1=B[0,0]
    pa=pb=-1
    for idx in range(len(ia)):
        i=ia[idx];j=ib[idx]
        d=0.
        for axis in range(3):
            s=max(0.,la[i,axis]-hb[j,axis],lb[j,axis]-ha[i,axis])
            d+=s*s
        if d>best:continue
        t=A[i];r=B[j]
        for k in range(3):
            dal,z=point_project(t[k],r)
            if dal<best:best,v0,v1,pa,pb=dal,t[k],z,i,j
            db,z=point_project(r[k],t)
            if db<best:best,v0,v1,pa,pb=db,z,r[k],i,j
            for h in range(3):
                dd,x,y=edge_edge(t[k],t[(k+1)%3],r[h],r[(h+1)%3])
                if dd<best:best,v0,v1,pa,pb=dd,x,y,i,j
    return np.sqrt(best),v0,v1,pa,pb
def gather(data,ids):
    vv=np.vstack([data[str(i)+'v'] for i in ids]).astype(float)
    faces=np.vstack([data[str(i)+'v'][data[str(i)+'f']] for i in ids]).astype(float)
    ln=np.array([len(data[str(i)+'f']) for i in ids])
    owner=np.repeat(ids,ln);index=np.arange(len(owner))-np.repeat(np.cumsum(np.r_[0,ln[:-1]]),ln)
    return vv,faces,owner,index
def clearance(data,a,b):
    assert not set(a)&set(b)
    assert all(not (i in a and j in b or j in a and i in b) for i,j,n in data['pairs']),'Intersecting pairs must be reviewed as lines.'
    av,A,ao,ai=gather(data,a);bv,B,bo,bi=gather(data,b)
    upper=float(cKDTree(bv).query(av,k=1,workers=5)[0].min())+.0000001
    la,ha=A.min(1),A.max(1);lb,hb=B.min(1),B.max(1)
    # Broad phase. AABB lower bound and centroid spheres contain each complete triangle.
    ca=A.mean(1);cb=B.mean(1)
    ra=np.linalg.norm(A-ca[:,None,:],axis=2).max(1);rb=np.linalg.norm(B-cb[:,None,:],axis=2).max(1)
    good=(la<=hb.max(0)+upper).all(1)&(ha>=lb.min(0)-upper).all(1)
    ia=np.flatnonzero(good)
    tree=cKDTree(cb)
    found=tree.query_ball_point(ca[ia],ra[ia]+rb.max()+upper,workers=4)
    ax=np.repeat(ia,list(map(len,found)));bx=np.concatenate(found).astype(np.int64)
    keep=np.linalg.norm(ca[ax]-cb[bx],axis=1)<=upper+ra[ax]+rb[bx]
    ax,bx=ax[keep],bx[keep]
    d,x,y,j,k=closest(A,B,la,ha,lb,hb,ax,bx)
    assert d<=upper
    return dict(a=int(ao[j]),b=int(bo[k]),triangle_a=int(ai[j]),triangle_b=int(bi[k]),start_mm=x,end_mm=y,distance_mm=d)
def run():
    e=json.loads((D/'package.json').read_text('utf8'))['entries']
    names={i+1:g['name'] for i,g in enumerate(e)}
    body=list(range(1,85))
    bag=[i+1 for i,g in enumerate(e) if g['kind']=='bag' and g['strap']!='solo']
    hair=[i+1 for i,g in enumerate(e) if g['mat']=='Hair']
    lashes=[2,8]
    clothing=[i+1 for i,g in enumerate(e) if g['group'][:2] in ('05','06','07','08')]
    jobs=[('全部发束与衣物',hair,clothing),('鬓发左与毛领',[19],[76]),('鬓发右与毛领',[20],[76]),('后发与毛领',[17],[76]),('全发与上睫',hair,lashes),('全发与眼白虹膜',hair,[3,4,9,10]),('双腿与短袜',[70],[71,72]),('开衫与百褶裙',[75],[69]),('毛领与蝴蝶结',[76],[62,63,64,65]),('长鬓发与领结',[19,20],[62,63,64,65]),('开衫与背心',[75],[51]),('腰腿与百褶裙',[70],[69]),('整个书包与人物',bag,body),('主仓与开衫',[85],[75]),('贴肩衬带左与开衫',[129],[75]),('贴肩衬带右与开衫',[133],[75]),('调节织带左与人物',[130],body),('调节织带右与人物',[134],body),('肩带与毛领',[129,133],[76]),('书包与头发',bag,hair),('书包与双手',bag,[67,68])]
    data=dict(np.load(D/'contacts3.npz'));rows=[]
    for name,a,b in jobs:
        hit=clearance(data,a,b)
        rows.append(dict(test=name,name_a=names[hit['a']],name_b=names[hit['b']],ids_a=a,ids_b=b,**hit))
        print(name,round(hit['distance_mm'],5),hit['a'],hit['b'],flush=True)
    savejson(C/'装配间距_静态.json',dict(scene='03 · 书包试背',unit='mm',method='Blender loop triangles at rest, only nonoverlapping mesh pairs. Exact closest feature search via vertex-face projection and edge-edge distance with conservative culling. Triangle indices start at zero. Coordinates in scene space.',measures=rows))
    with (C/'装配间距_静态.csv').open('w',encoding='utf-8-sig',newline='') as f:
        wr=csv.writer(f);wr.writerow(['范围','最近部件 A','最近部件 B','最短距离 mm','A X','A Y','A Z','B X','B Y','B Z'])
        for row in rows:wr.writerow([row[k] for k in ('test','name_a','name_b')]+np.round(np.r_[row['distance_mm'],row['start_mm'],row['end_mm']],6).tolist())
if __name__=='__main__':run()
