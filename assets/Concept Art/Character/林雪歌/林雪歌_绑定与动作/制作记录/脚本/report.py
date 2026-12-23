"""Collate saved-blend measurements. CSV and displayed frame numbers are one-based."""
from base import *
import csv,gzip,io
def csvwrite(file,head,rows):
    with (A/file).open('w',encoding='utf-8-sig',newline='')as f:
        tab=csv.writer(f);tab.writerow(head);tab.writerows(rows)
def original_files():
    files=[]
    for item in js(W/'原文件基线.json'):
        p=Path(item['Path'])
        if not p.exists():
            p=L.parent/Path(*p.parts[p.parts.index('Character')+1:])
        v=sha(p);ok=v==item['Hash'].lower()
        files.append(dict(path=str(p.relative_to(L.parent)),original=item['Hash'].lower(),current=v,unchanged=ok))
    savejson(A/'原始文件核对.json',files)
    assert len(files)==15 and all(q['unchanged']for q in files)
    return len(files)
def distill():
    rec=js(D/'ribbonFinal_result.json')+js(D/'filmHalf_result.json')
    motion=js(A/'工程核对_motion.json');main=js(A/'工程核对_master.json');stand=js(A/'工程核对_stand.json')
    for path,meta in [(ANIM,motion),(MASTER,main),(STAND,stand)]:
        assert meta['sha256']==sha(path) and not meta['extra_at_rest']and not meta['unused_bones']
        for k,a in meta['maps'].items():assert sha(T/k)==a
    clips=motion['clips']
    rec.sort(key=lambda v:(clips[v['action']]['label'],v['t']))
    by_name={b['name']:b['id']for b in js(D/'rig.json')['rows']};names={v:k for k,v in by_name.items()}
    support={};h0={}
    with (V/'制作记录'/'验收'/'主版_跨物件接触.csv').open('r',encoding='utf-8-sig')as f:
        it=csv.reader(f);next(it)
        for row in it:
            a,b=sorted((by_name[row[0]],by_name[row[1]]))
            support[f'{a}-{b}']=(names[a],names[b],row[2]);h0[f'{a}-{b}']=int(row[3])
    known=set(support);assert len(known)==120
    keys=[(v['action'],v['t'])for v in rec]
    assert len(rec)==len(set(keys))==3124
    assert {t for k,t in keys if k=='show'}==set(np.arange(0.,620.,.5))
    for k in clips:
        if k=='show':continue
        step=.5 if k in ('idle','walk_rm','run_rm')else .25
        assert {t for act,t in keys if act==k}==set(np.arange(0.,clips[k]['range'][1]-.99,step))
    expected=Counter(k for k,t in keys)
    per=[];allcontacts=set()
    for row in rec:
        allcontacts.update(row['hits'])
        items=list(row['hits'])
        new=sorted(set(items)-known)
        selfhits=[k for k in items if k.split('-')[0]==k.split('-')[1]]
        assert not new and not row['new']and not selfhits and row['seat_switch_ok']and not row.get('seat_hits')
        assert all(int(k.split('-')[1])<85 for k in items)
        per.append([clips[row['action']]['label'],row['t']+1,len(items),len(new),len(selfhits),int(row['seat_on']),len(row.get('seat_hits',{})),row.get('support',''),*np.round(row['feet'],5),*[round(row['limits'].get(k,0.),6)for k in ['62','63','69','70']]])
    csvwrite('动作逐帧.csv',['动作','Blender帧','原有接触组合','新增接触组合','单件自交','坐凳可见','坐凳交叠','裙底高于凳面 mm','左鞋底最低点 mm','右鞋底最低点 mm','带尾L范围 mm','带尾R范围 mm','袖口L手指权重上限','袖口R手指权重上限'],per)
    summary=[]
    for k,(name0,name1,where) in support.items():
        hist=np.asarray([q['hits'].get(k,0)for q in rec]);idx=hist.argmax()
        summary.append([name0,name1,where,h0[k],main['rest_baseline'].get(k,0),sum(hist>0),min(hist),max(hist),clips[rec[idx]['action']]['label'],rec[idx]['t']+1])
    csvwrite('接触部位.csv',['物件A','物件B','静态版分类','静态版三角对','母版REST三角对','检出采样数','动作最少三角对','动作最多三角对','最多时的动作','Blender帧'],summary)
    stretch=[]
    for i in rec[0]['metrics']:
        r=np.array([q['metrics'][i]for q in rec]);imin=r[:,0].argmin();imax=r[:,3].argmax()
        stretch.append([i,names[int(i)],r[:,0].min(),r[:,1].min(),r[:,2].max(),r[:,3].max(),int(r[:,4].max()),int(r[:,5].max()),clips[rec[imin]['action']]['label'],rec[imin]['t']+1,clips[rec[imax]['action']]['label'],rec[imax]['t']+1])
    csvwrite('形变范围.csv',['编号','物件','最小边长比','各采样P01的最小值','各采样P99的最大值','最大边长比','单采样小于0.5最多边数','单采样大于1.8最多边数','压缩峰值所在动作','峰值帧','拉伸峰值所在动作','峰值帧'],stretch)
    with gzip.GzipFile(str(A/'BVH_评估结果.jsonl.gz'),'wb',compresslevel=5,mtime=0)as log:
        for r in rec:log.write((json.dumps(r,separators=(',',':'),allow_nan=False)+'\n').encode())
    audit=js(A/'步态与握持.json')
    check=js(A/'母版控制器试摆.json');assert not any(r['hits']for r in check.values())
    assert len(allcontacts)==len(known)
    gaps=[v for _,a in audit['grip']for v in a.values()]
    seat=min([q for q in rec if q['seat_on']],key=lambda v:v['support'])
    meta={'source_files_unchanged':original_files(),'blender':main['blender'],'sha256':{x['filename']:x['sha256']for x in [main,stand,motion]},
        'geometry':{k:main[k]for k in ['vertices','quads','additional_quads','matched_original_objects','matched_selection_groups','matched_uv_layers','neutral_vertex_error_mm','bind_drift_mm']},
        'prop_sources':{k:doc(k+'_raw')[0] for k in ['cam','id','high']},'prop_uv':doc('paint'),
        'binding':{k:main[k] for k in ['bones','deform','influences','normalization_error','unused_bones']},
        'samples_by_action':dict(expected),'samples':len(rec),'show_sample_frames':[1,620.5,.5],'source_contact_pairs':len(support),'rest_pairs':len(main['rest_baseline']),
        'union_pairs':len(allcontacts),'new_contact_pairs':0,'self_intersections_excluding_shared_vertices':0,'visible_stool_samples':sum(q['seat_on']for q in rec),'stool_pairs':0,'skirt_to_seat_min_vertical_mm':seat['support'],'gap_frame':[seat['action'],seat['t']+1],
        'ribbon_limit_mm':[max(q['limits'].get(k,0)for q in rec)for k in ['62','63']],
        'cuff_digit_weight_peaks':[max(q['limits'].get(k,0)for q in rec)for k in ['69','70']],
        'min_sole_z_mm':round(min(min(q['feet'])for q in rec),6),
        'peak_loaded_slip_mm':max(r['slip_mm']for k in ('walk','run')for r in audit['accuracy'][k]['loaded'].values()),
        'grip_sample_count':len(audit['grip']),'digit_count':len(gaps),'grip_range_mm':[min(gaps),max(gaps)],
        'manual_controls':len(check),'distinct_controls':len(set(json.dumps(v['transforms_mm_deg'])for v in check.values())),'tested_new_contacts':0}
    savejson(A/'验收摘要.json',meta)
    print(meta['samples'],meta['gap_frame'],meta['distinct_controls'],meta['grip_range_mm'],len(stretch),len(support),flush=True)
if __name__=='__main__':distill()
