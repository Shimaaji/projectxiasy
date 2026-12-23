"""Compare actual saved triangles of the loose strands to the full Tripo head scan."""
from base import *
from render import Preview
from lockprofile import sections,IDS
from clearance import clearance
from ink import Model
from boards import *
import csv
def root_test():
    a=dict(np.load(D/'contacts1.npz'));b=dict(np.load(D/'contacts5.npz'))
    root={}
    for i,j,n in b['pairs']:
        key=f'{i}_{j}'
        def tris(d):
            ids=d[key];ind=np.lexsort(ids.T[::-1])
            return np.stack([d[str(k)+'v'][d[str(k)+'f'][ids[ind,l]]]for l,k in enumerate((i,j))])
        m=tris(a);w=tris(b)
        assert m.shape==w.shape and np.array_equal(m,w),(key,m.shape,w.shape)
        if i in [19,20] or j in [19,20]:root[key]=len(m[0])
    assert len(root)==8
    checks=[]
    for r in json.loads((C/'装配间距_静态.json').read_text('utf8'))['measures']:
        if max(r['ids_a']+r['ids_b'])>50:continue
        q=clearance(b,r['ids_a'],r['ids_b'])
        assert abs(r['distance_mm']-q['distance_mm'])<1.e-6 and all(np.allclose(q[k],r[k],atol=1.e-5)for k in ('start_mm','end_mm'))
        checks.append([r['test'],q['distance_mm']])
    return dict(contacts_identical=len(b['pairs']),long_lock_root_triangle_pairs=root,head_clearance_match=checks)
def read():
    d=np.load(D/'lock-measure.npz')
    data=dict(np.load(D/'contacts5.npz'))
    # 0..1000 corresponds to 463.64 mm. Original Blender loop triangles in world coordinates.
    v=(np.r_[data['19v'],data['20v']].astype(float)-[0.,-16.08,1136.32])/.46364
    f=np.vstack((data['19f'],data['20f']+len(data['19v'])))
    m=Model.read('portrait')
    p,q=m.parts[18:20]
    t=(np.r_[p.v,q.v]-[0.,-12.,848.])/.346
    tri=np.vstack([p.q.ravel()[p.params['split']],q.q.ravel()[q.params['split']]+len(p.v)])
    h=np.load(D/'Hhigh.npz');points=h['v']*1000.+d['shift'];hf=h['tri']
    hf=hf[(points[:,2]<440.)[hf].all(1)]
    return d,[(points,hf),(t,tri),(v,f)]
def measure():
    report=root_test()
    d,geo=read();H=d['H']
    result=sections(*geo[2],H)
    report['alignment']=dict(mm_per_unit=.46364,normalized_head_height=1000.,high_shift=d['shift'].tolist(),midline='Nasal ridge, near normalized Z 529 to 540, front quintile. Height relative to the lowest tip.')
    report['sample_planes']=dict(z=H,landmarks='For each side, x minimum, x maximum, y minimum and y maximum of triangle edges cut by each horizontal plane. Height in normalized head units. Lateral X measured outwards. Not a 3D surface distance.')
    for stage,arr in [('initial',d['base']),('final',result)]:
        a=np.abs(arr-d['high'])*.46364
        report[stage]=dict(bounds_count=a.size,boundary_mean_mm=float(np.mean(a)),boundary_p50_95_99_max_mm=np.percentile(a,[50,95,99,100]),center_xy_mae_mm=np.mean(np.abs(arr.mean(2)-d['high'].mean(2)),axis=(0,1))*.46364)
        print(stage,report[stage])
    with (C/'垂发与高模_截面.csv').open('w',newline='',encoding='utf-8-sig') as f:
        out=csv.writer(f)
        out.writerow(['距发梢底部 mm','所在侧','外包络位置','高模 mm','贴合前 mm','贴合后 mm','贴合后绝对差 mm'])
        for idx,z in enumerate(H):
            for side in range(2):
                for j,(edge,col,name) in enumerate([(0,0,'向内 X'),(1,0,'向外 X'),(0,1,'前部 Y'),(1,1,'后部 Y')]):
                    a,b,c=[float(q[idx,side,edge,col])*.46364 for q in [d['high'],d['base'],result]]
                    out.writerow([round(z*.46364,5),['左','右'][side],name,*[round(t,6)for t in (a,b,c,abs(c-a))]])
    # Hold the same scale and center for all masks and do not angle-fit on these views.
    angles=[0,20,45,72,90,-33,-60];masks=[]
    for v,f in geo:
        r=Preview({0:(v*.001,f)})
        masks.append([])
        for az in angles:
            _,depth=r.draw(az,0,(2560,1600),.400,(0.,-.075,.19),mode='clay',shade=0,aa=1,depth=True)
            a=depth>-2.
            assert not a[:,0].any() and not a[:,-1].any()
            a=a[8:,:]
            masks[-1].append(a)
        r.close()
    report['masks']=dict(method='Orthographic silhouette, full-scan triangles and Blender saved mesh at the same scale. Z from -10 to 388 / 1000 of head height. Angles in degrees. No post-warp or per-view fitting.',mm_per_pixel=.46364/4,views=[])
    for j,az in enumerate(angles):
        high,prev,cur=[a[j] for a in masks]
        def iou(a,b):return float((a&b).sum()/(a|b).sum())
        row=dict(az=az,high_pixels=int(high.sum()),edit_pixels=int(cur.sum()),intersection=int(np.sum(cur&high)),union=int(np.sum(cur|high)),initial_iou=iou(high,prev),final_iou=iou(high,cur))
        report['masks']['views'].append(row)
        print(az,round(row['initial_iou'],5),round(row['final_iou'],5))
        if az in [0,45,90]:
            col=np.array([[252,251,248],[223,127,74],[88,135,175],[54,90,79]],'u1')
            idx=high.astype('u1')+cur.astype('u1')*2
            xs=np.where(idx>0)[1];mid=int((xs.min()+xs.max())*.5)
            im=Image.fromarray(col[idx]);out=Image.new('RGB',(2136,1760),tuple(col[0]))
            out.paste(im,(1068-mid,84));out.save(D/('match'+str(az)+'.png'))
    savejson(C/'垂发与高模_轮廓.json',report)
    return report
if __name__=='__main__':measure()

