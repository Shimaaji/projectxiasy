from base import *
from packlayers import digest
import csv
def index():
    src=W/'构建数据'
    data=dict(np.load(src/'package.npz',allow_pickle=False))
    meta=json.loads((src/'package.json').read_text('utf8'))
    base={r['key']:r for r in meta['entries']}
    with (T/'部件选区'/'部件与颜色.csv').open(encoding='utf-8-sig') as file:
        colors={row['网格名称']:row for row in csv.DictReader(file)}
    result=[]
    def scenes(r):
        key=r['key']
        if key[0]=='h':return [5]
        if r['kind']=='body':return ([1,2,3,5] if int(key[1:4])<50 and int(key[1:4]) not in (18,19) else [1,2,3])
        if r['kind']=='bag':return {'solo':[4],'wear':[3],None:[3,4]}[r['strap']]
        return [4]
    accum={s:[] for s in range(1,6)}
    for r in meta['entries']+meta['portrait']:
        k=r['key'];name=r['name'];look=base.get(r.get('equivalent'),r)
        link=colors[look['name']]
        uses=scenes(r)
        codes=data.get(k+'attr.补线',np.full(r['faces'],4)).ravel()
        source=int((data.get(k+'attr.TripoID',np.zeros(r['vertices']))>0).sum())
        counts=np.bincount(codes,minlength=5)
        assert len(counts)==5 and counts.sum()==r['faces']
        result.append([k[:-1],name,' / '.join(str(s).zfill(2) for s in uses),r['group'],r['vertices'],r['faces'],r['image'],link['PSD 图层组'],link['色值'],look['name'],r['source'],source,*counts.tolist(),'是' if r['guide'] else '','是' if r['hinge'] else ''])
        for s in uses:accum[s].append(r)
    with (W/'分件索引.csv').open('w',newline='',encoding='utf-8-sig') as fp:
        f=csv.writer(fp)
        f.writerow(['数据键','网格名（试背版另加前缀）','场景号','部件集合','顶点数','四边面数','使用贴图','PSD 图层组','ID 色值','UV 选区对应部件','来源记录','有源点号的顶点','沿用面','并三角成四边面','局部四边化','补片','独立造型或重建','发束引导线','随盒盖运动'])
        f.writerows(result)
    summary={s:[len(v),sum(r['vertices'] for r in v),sum(r['faces'] for r in v)] for s,v in accum.items()}
    assert summary=={1:[84,100739,98882],2:[84,100739,98882],3:[128,143835,141920],4:[114,70228,70048],5:[50,49351,48669]}
    print('index',len(result),summary)
    assert len(result)==len(set(r[0] for r in result))==208
    pics=[L/'苏月秋站姿设定.png',R/'00_原画.png']+sorted(R.glob('*_*/*.png'))
    with (C/'参考图来源.csv').open('w',newline='',encoding='utf-8-sig') as fp:
        f=csv.writer(fp);f.writerow(['相对 Character 的参考图路径','宽','高','文件大小','SHA256'])
        for p in pics:
            with Image.open(p) as img:size=img.size
            f.writerow([p.relative_to(L.parent).as_posix(),*size,p.stat().st_size,digest(p)])
    print('reference inventory',len(pics))
def recheck():
    before=json.loads((C/'原件SHA256.json').read_text('utf-8-sig'))
    assert len(before)==7
    report=[]
    for info in before:
        src=Path(info['Path'])
        assert src.parent.resolve()==RAW.resolve()
        sha=digest(src);assert sha==info['Hash'].lower()
        report.append(dict(file=src.name,bytes=src.stat().st_size,original=info['Hash'].lower(),current=sha,same=True))
    savejson(C/'原件复核.json',dict(checked=len(report),matches=len(report),files=report))
    print('Tripo originals match',len(report),flush=True)
if __name__=='__main__':index();recheck()

