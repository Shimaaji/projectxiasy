import os,sys
sys.path.insert(0,os.path.dirname(__file__))
from qcheck import *
R=180.-56.04
def check():
    f=np.load(D/'water_qc.npz');t=np.load(D/'water_split.npz')
    v1=[];v2=[];f1=[];f2=[]
    for n in f['names']:
        k=str(n)
        movable=k.startswith('18 | ') or '上' in k or '轴套 2' in k
        v,faces=(v1,f1) if movable else (v2,f2)
        pts=f[k+'v'];tris=f[k+'q'].ravel()[t[k]]
        faces.append(tris+sum(map(len,v)));v.append(pts)
    pivot=np.array([0.,0.,84.])
    v1=np.vstack(v1)-pivot;v2=np.vstack(v2)-pivot
    u=np.vstack(f1).tolist()
    body=BVHTree.FromPolygons(v2.tolist(),np.vstack(f2).tolist(),all_triangles=True)
    output={}
    for angle in sorted(set([float(i) for i in range(181)]+[R])):
        w=np.radians(R-angle);c,s=np.cos(w),np.sin(w)
        r=v1@np.array([[1.,0.,0.],[0.,c,s],[0.,-s,c]])
        a=BVHTree.FromPolygons(r.tolist(),u,all_triangles=True)
        output[str(angle)]=len(a.overlap(body))
    bad={k:v for k,v in output.items() if v>0}
    print('hinge samples',len(output),'collision positions',len(bad),'first',list(bad.items())[:12])
    (W/'检查'/'水彩盒_开合采样.json').write_text(json.dumps(dict(zero='0°=盖合，180°=摊平。仅比较转动组与底座组，分别按成品三角划分建 BVH。',default=R,count=len(output),fail=bad,pairs=output),ensure_ascii=False,indent=1),'utf8')
check()

