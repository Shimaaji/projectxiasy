from plates import *
import csv,hashlib,zipfile,re
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def doc(name):
    return json.loads((C/(name+'.json')).read_text('utf8'))
main=O/'林雪歌_四边面精修.blend';alt=O/'对照版本'/'林雪歌_原马尾精修对照.blend'
viewer=O/'林雪歌_审模.html'
def raw():
    orig=json.loads((W/'原件校验.json').read_text('utf-8-sig'))
    res=[]
    for raw in orig:
        p=Path(raw['Path']);digest=sha(p)
        assert digest.upper()==raw['Hash'].upper()
        res.append({'文件':p.name,'字节':p.stat().st_size,'SHA256':digest,'与开始时一致':True})
    assert len(res)==8
    savejson(A/'原件复核.json',res)
    jk={}
    top=doc('02_新四边面来源')
    for code,label in [('j','头部'),('k','身体')]:
        records=[v for k,v in top.items() if k.startswith(code)]
        total={k:sum(v[k] for v in records) for k in records[0]}
        totals=doc('native_'+code+'_raw')['totals']
        jk[label]=dict(points=total['source_points'],triangles=total['start_triangles'],quads=total['start_quads'],direct_pair_quads=total['paired'],intact_quads=total['intact'],after=total['final'],original_self_hits=totals['si'])
    return dict(files=len(orig),inputs=jk,quad_before_clean=doc('newbase_qc')['totals'])
def renderer(tag):
    q=doc('reopen_'+tag+'_qc');step=doc('seams_'+tag)
    file=main if tag=='main' else alt
    saved=doc('verify_'+tag)
    detail=doc('audit_'+tag)
    assert saved['quads']==q['totals']['quads']
    for k,v in q['totals'].items():
        if k not in ['vertices','quads','boundary']:assert v==0,k
    for k in ['negative','wedge','both_cuts','slender']:assert not step['total'][k]
    assert len(saved['images'])==7 and all(v[1] for v in saved['images'].values())
    pack=detail['packed']
    for k,v in pack.items():
        assert v['equal_to_png'] and v['sha256']==sha(T/k)
    assert saved['diagonal_change']==saved['max_offset']==0
    assert all(t['restored']==0. and len(t['probes'])==4 for t in saved['curve_tests'])
    cross=doc('crosscert_'+tag)
    assert cross['object_pairs']==len(q['cross'])
    assert cross['bvh_pairs']==sum(q['cross'].values())
    assert all('09 | ' not in k for k in q['cross'])
    for k in q['cross']:
        ns=sorted([int(part[:2]) for part in k.split(' / ')])
        assert not (ns[0]<=2 and ns[1] in [3,4,5] or ns[0] in [3,4,5] and ns[1]>=7 or ns==[10,12]),k
    plane=doc(tag+'_coincident')
    assert plane['exact']['total']==0 and plane['near']['total']==0
    portable=doc('portable_single_'+tag)
    assert portable['hash']==sha(file) and portable['controllers']==saved['controllers'] and portable['external_files']==0
    assert len(portable['scenes'])==2 and all(k['ok'] for k in portable['scenes'])
    s=detail['topology']
    check=dict(marked_seams=sum(k['marked_seams'] for k in s.values()),nonmanifold_vertices=sum(len(k['non_manifold_points']) for k in s.values()),loose_points=sum(k['loose_points'] for k in s.values()),unused_edges=sum(k['unused_edges'] for k in s.values()),branching_boundaries=sum(len(k['branching_boundary']) for k in s.values()))
    assert not any(v for k,v in check.items() if k!='marked_seams')
    label='主版' if tag=='main' else '对照版'
    rows=json.loads((D/f'package_{tag}.json').read_text('utf8'))
    with (A/(label+'_物件索引.csv')).open('w',encoding='utf-8-sig',newline='') as f:
        writer=csv.writer(f)
        writer.writerow(['集合','物件','顶点数','四边面数','边界环','内部自交对','三角形退化','跨物件接触组数','UV 层','基础色','发束引导线','可选顶点组'])
        for row in rows:
            name=row['name'];x=q['objects'][name]
            contact=sum(name in t.split(' / ') for t in q['cross'])
            writer.writerow([row['group'],name,x['vertices'],x['quads'],len(step['objects'][name]['cycles']),x['self_intersections'],x['degenerate'],contact,' / '.join(row['uvs']),row['image'],('4 × '+str(row['guide'])) if 'guide' in row else '',' / '.join(row['groups'])])
    return dict(file=file.name,sha256=sha(file),blender=saved['version'],mesh_objects=saved['objects'],render_triangles=saved['triangles'],topology=q['totals'],registry=check,bounds_m=step['bounds_m'],components=step['total'],retained_ids=step['provenance'],coincidence_test=dict(equal_positions_across_objects=step['repeated_locations'],extra_vertices_at_joints=saved['vertices']-step['positions'],coplanar=plane['exact']['total'],near_2deg_002mm=plane['near']['total'],broad_5deg_005mm=plane['broader']['total']),contacts=cross,guide_count=saved['controllers'],trials=saved['curve_tests'],outline=detail['outline'],packed=pack,isolated_test=dict(external_files=portable['external_files'],scenes=portable['scenes'],controllers=portable['controllers']))

def compare():
    summary={}
    with (A/'轮廓采样.csv').open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.writer(f)
        w.writerow(['比较部位','参照','水平角度','俯仰角度','外轮廓交并比','保留孔隙交并比','投影裁切'])
        for mode,part,refs in [('head','头部',['j','H']),('body','身体',['k','B'])]:
            data=doc('final_'+mode+'_cmp')
            for key in refs:
                title='高模' if key.isupper() else '补充四边面'
                rec=data[key]
                assert len(rec['views'])==37 and not any(a['clipped'] for a in rec['views'])
                summary[part+' / '+title]=dict(mean_outer_iou=rec['silhouette_mean'],front_outer_iou=rec['views'][0]['iou_outer'],views=37)
                for x in rec['views']:w.writerow([part,title,x['az'],x['el'],round(x['iou_outer'],7),round(x['iou'],7),x['clipped']])
    for mode,part in [('head','头部'),('full','全身')]:
        shots=doc('artcheck_'+mode)
        assert not any(q['clipped'] for q in shots.values())
        summary[part+' / 三视图']={key:r['iou_outer'] for key,r in shots.items()}
    return summary
def deliver():
    movie=doc('movie')
    out={key:movie[key] for key in ['width','height','frames','fps']}
    assert movie['degrees']==list(range(360)) and movie['frames']==360
    out['seconds']=movie['frames']/movie['fps']
    reimport=doc('reimport');exchange={}
    for ext in ['fbx','glb']:
        record=reimport[ext];verify=doc(f'reimport_{ext}_coordinates')
        assert verify['verified']==record['meshes']==85
        assert record['sha256']==sha(O/'交换文件'/record['name'])
        assert all(packed for _,size,packed in record['images'])
        exchange[ext]=dict(file=record['name'],sha256=record['sha256'],meshes=record['meshes'],faces=record['faces'],quads=record['quads'],triangles=record['triangles'],max_distance_mm=verify['max_distance_mm'],max_uv_delta=verify['max_uv'],images=len(record['images']))
    web=doc('review_test')
    web2=doc('review_contacts')
    assert sha(viewer)==web['hash']==web2['sha256']
    assert not web['errors'] and not web['external'] and not web2['errors'] and not web2['external']
    assert all(not v['overflow'] and v['bodyW']<=v['w'] for v in web['layout'])
    page=dict(file=viewer.name,sha256=sha(viewer),edge_version=web['browser'],click_return=web['mesh_uv_roundtrip'],pixel_checks=web['clicks'],checked_contacts=web2['checks'],browser_widths=[v['w'] for v in web['layout']],external_requests=web['external'])
    check=doc('uv_paint')
    for tag,item in check.items():
        size=item['res']
        assert item['overlap']==item['wrong_winding']==0 and 0<item['range'][0]<item['range'][1]<1
        for path in [T/item['path']]+[O/'UV参考'/(item['name']+suffix+'.png') for suffix in ['_UV','_ID']]:
            with Image.open(path) as image:assert image.size==(size,size);image.verify()
    report=dict(raw=raw(),main=renderer('main'),alt=renderer('alt'),silhouette=compare(),uv=check,pose=doc('guideprobe'),exports=exchange,movie=out,browser=page)
    savejson(A/'检测摘要.json',report)
    print('PASS',report['main']['sha256'],report['alt']['sha256'],flush=True)
if __name__=='__main__':deliver()