import bpy, sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from base import *
from mathutils import Vector,Matrix,Quaternion
args=sys.argv[sys.argv.index('--')+1:]if '--' in sys.argv else []
"""Saved file validation. Reference is the unchanged Blender garment master, not the generated rig cache."""
import csv
def field(block,tag,shape=3,dt=np.float32):
    buf=np.empty(shape*len(block),dt)
    block.foreach_get(tag,buf)
    return buf.reshape(-1,shape)
def collect(ob,which=None):
    m=ob.data
    h=hashlib.sha256()
    def add(b):h.update(np.ascontiguousarray(b).tobytes())
    add(field(m.vertices,'co'));add(field(m.loops,'vertex_index',1,np.int32))
    for uv in m.uv_layers:
        h.update(uv.name.encode());add(field(uv.uv,'vector',2))
    groups=[(grp.index,grp.name)for grp in ob.vertex_groups if which is None or grp.name in which]
    for i,name in groups:h.update(name.encode())
    use={j for j,name in groups}
    rows=np.array([(v.index,g.group,g.weight)for v in m.vertices for g in v.groups if g.group in use])
    add(rows)
    return {'fingerprint':h.hexdigest(),'groups':[name for _,name in groups],'uv':list(m.uv_layers.keys()),'vertices':len(m.vertices),'quads':len(m.polygons)}
def packcheck():
    return {x.name:hashlib.sha256(x.packed_file.data).hexdigest()for x in bpy.data.images if x.packed_file}
if 'baseline'in args:
    final=[collect(bpy.data.objects[r['name']])for r in spec]
    savejson(D/'source_matches.json',dict(parts=final,maps=packcheck(),hash=sha(bpy.data.filepath)))
    print('direct reference:',len(final),sum(len(row['groups'])for row in final),sum(len(row['uv'])for row in final))
else:
    from real_scan import *
    from take import *
    meta=js(D/'rig.json')
    label=args[0]
    data=js(D/'source_matches.json')
    print('saved',label,bpy.data.filepath,len(objs),len(rig.pose.bones),len(bpy.data.actions),flush=True)
    file=Path(bpy.data.filepath)
    assert not [o for o in sc.objects if o.type=='ARMATURE'and o!=rig]
    assert sc.render.fps==30 and not bpy.data.libraries
    names={b.name for b in rig.data.bones if b.use_deform}
    assert names=={b['name']for b in meta['bones']if b['skin']}
    assert all(not a.constraints or all(c.is_valid for c in a.constraints)for a in rig.pose.bones)
    assert rig.data.pose_position=='POSE'and all(p.get('IK',0.)==0. for p in rig.pose.bones)
    U=packcheck();assert len(U)==9 and all(U[k]==val for k,val in data['maps'].items())
    assert all(sha(T/k)==val for k,val in U.items())
    log=dict(filename=file.name,sha256=sha(file),source=data['hash'],blender=bpy.app.version_string,frames=(sc.frame_start,sc.frame_end),fps=sc.render.fps,active_object=bpy.context.view_layer.objects.active.name,active_action=(rig.animation_data.action.name if rig.animation_data and rig.animation_data.action else None),scenes=[s.name for s in bpy.data.scenes],maps=U,bones=len(rig.pose.bones),deform=len(names),control_layers=[r.name for r in rig.data.collections],armatures=1)
    r0=js(D/'rig.json')['rows'];report=[];hist=Counter();ng=nl=nv=nq=0;allused=set()
    err=0.;geodrift=0.
    src=np.load(V/'制作记录'/'缓存'/'reopened_main.npz')
    vbind,ff,hh=rest();assert set(hh).issubset(approved())
    for i,o in sorted(objs.items()):
        m=o.data;weights=[];lens=[];groups=[];deform=set()
        assert o.parent==rig
        mods=[mod for mod in o.modifiers if mod.type=='ARMATURE']
        assert len(mods)==1 and mods[0].object==rig and mods[0].show_render and mods[0].show_viewport
        for g in o.vertex_groups:
            if g.name in names:deform.add(g.index)
            else:groups.append(g.name)
        assert len(m.loops)==4*len(m.polygons)
        assert all(p.loop_total==4 for p in m.polygons)
        assert len(m.uv_layers)>0 and len(m.vertices)==len(vbind[i])
        deformed=[o.vertex_groups[j].name for j in sorted(deform)]
        assert set(deformed)==set(r0[i]['used']),(i,deformed,r0[i]['used'])
        allused.update(deformed)
        for v in m.vertices:
            v_w=[g.weight for g in v.groups if g.group in deform]
            assert 1<=len(v_w)<=4 and min(v_w)>0. and max(v_w)<=1.0000003
            lens.append(len(v_w));weights.append(sum(v_w))
        hist.update(lens)
        e=float(abs(np.array(weights)-1).max());err=max(e,err)
        nv+=len(lens);nq+=len(m.polygons)
        assert e<1.e-6
        v=field(m.vertices,'co')*1000.
        d=float(np.max(slen(vbind[i]-v)));geodrift=max(geodrift,d)
        assert d<.001
        if i<85:
            ref=data['parts'][i];assert collect(o,ref['groups'])==ref,(i,ref['groups'])
            assert groups==ref['groups']
            ng+=len(groups);nl+=len(ref['uv'])
            assert np.array_equal(v,src[f'{i}_V']*1000.)
        tri=v[ff[i]];aa=slen(np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0]))*.5
        assert np.min(aa)>0.
        edge=field(m.loops,'edge_index',1,np.int32).ravel()
        counts=np.bincount(edge,minlength=len(m.edges))
        if i>=85:
            assert np.all(counts==2)
            uv=field(m.uv_layers.active.uv,'vector',2)
            assert np.isfinite(uv).all() and uv.min()>=0 and uv.max()<=1.
        report.append([i,o.name,len(lens),len(m.polygons),len(m.uv_layers),len(groups),len(deform),min(lens),max(lens),round(e,10),float(aa.min()),int(np.sum(counts==1)),int(np.sum(counts>2)),d,' '.join(deformed)])
    log.update(vertices=nv,quads=nq,additional_quads=sum(r[3]for r in report[85:]),influences=hist,normalization_error=err,matched_original_objects=len(spec),matched_selection_groups=ng,matched_uv_layers=nl,bind_drift_mm=geodrift,unused_bones=sorted(names-allused),rest_baseline=serial(hh),extra_at_rest=[],driver_count=len(rig.animation_data.drivers)if rig.animation_data else 0)
    if label=='master':
        with (A/'逐件权重与拓扑.csv').open('w',encoding='utf-8-sig',newline='')as f:
            w=csv.writer(f);w.writerow(['编号','物件','顶点','四边面','UV层','非变形组','使用骨骼','最少影响','最多影响','最大权重和误差','最小三角面积 mm²','边界边','多面共边','静置偏差 mm','蒙皮骨骼']);w.writerows(report)
    v,f,R=capture();hits=bvh(v,f)
    assert not set(hits).difference(approved())
    if label=='master':
        import real_scan
        diff=abs(R-real_scan.ref).max((1,2))
        print('pose diff',[(real_scan.keys[j],float(diff[j]))for j in np.argsort(-diff)[:4]],'surface',max(float(slen(v[i]-vbind[i]).max())for i in v))
        log['max_rest_matrix_delta']=float(diff.max());assert not bpy.data.actions and diff.max()<1.e-5
        log['neutral_vertex_error_mm']=max(float(slen(v[i]-vbind[i]).max())for i in v);assert log['neutral_vertex_error_mm']<.003
    if label=='stand':
        assert not bpy.data.actions
        np.savez(D/'stand_match.npz',full=np.vstack(list(v.values())))
    if label=='motion':
        assert len(bpy.data.actions)==len(CLIPS)and log['active_action']==CLIPS['show']and sc.frame_current==1
        out={}
        for key,title in CLIPS.items():
            act=bpy.data.actions[title];group=act.layers[0].strips[0].channelbags[0]
            out[key]=dict(label=title,range=list(act.frame_range),curves=len(group.fcurves),keys=sum(len(q.keyframe_points)for q in group.fcurves),loop=act.use_cyclic)
        log['clips']=out;log['timeline']=js(D/'timeline.json')
        log['stand_match_mm']=float(slen(np.vstack(list(v.values()))-np.load(D/'stand_match.npz')['full']).max())
        assert log['stand_match_mm']<.005
    log['initial_pose_pairs']=serial(hits)
    print('geometry',nv,nq,'weights',round(err,9),hist,'selection groups',ng,'uv layers',nl,'rest or bind',geodrift,log.get('neutral_vertex_error_mm'),log.get('stand_match_mm'),'unused',log['unused_bones'],'act',log['active_action'],flush=True)
    savejson(A/('工程核对_'+label+'.json'),log)
