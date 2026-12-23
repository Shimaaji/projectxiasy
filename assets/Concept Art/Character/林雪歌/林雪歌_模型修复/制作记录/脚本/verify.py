import sys,bpy,numpy as np,json
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from build import *
from qcheck import qc,get
def integrity(rows,sc,imgs):
    import bmesh,hashlib
    res={}
    for row in rows:
        ob=sc.objects[row['name']]
        mesh=ob.data
        bm=bmesh.new();bm.from_mesh(mesh)
        nm=[a.index for a in bm.verts if not a.is_manifold]
        br=[a.index for a in bm.verts if a.is_boundary and sum(i.is_boundary for i in a.link_edges)!=2]
        data=dict(non_manifold_points=nm,branching_boundary=br,loose_points=sum(len(a.link_faces)==0 for a in bm.verts),unused_edges=sum(len(e.link_faces)==0 for e in bm.edges),marked_seams=sum(e.seam for e in bm.edges),uv_layers=[i.name for i in mesh.uv_layers],attributes=[i.name for i in mesh.attributes if not i.name.startswith('.')])
        bm.free()
        if nm or br:print('branch',ob.name,nm[:10],br[:10])
        res[ob.name]=data
    checksum={}
    for k,v in imgs.items():
        img=bpy.data.images[k]
        sha=hashlib.sha256(img.packed_file.data).hexdigest()
        path=Path(bpy.path.abspath(v[2]))
        checksum[k]=dict(dimensions=v[0],colorspace=img.colorspace_settings.name,packed_bytes=img.packed_file.size,sha256=sha,equal_to_png=sha==hashlib.sha256(path.read_bytes()).hexdigest())
        assert checksum[k]['equal_to_png'],k
    assert sc.name.startswith('01') and len(bpy.data.scenes)==2
    step=bpy.data.scenes['02 · 描边预览']
    a=set(sc.objects);b=set(step.objects);assert a.issubset(b) and len(b-a)==1
    line=next(iter(b-a))
    assert not len(line.data.vertices) and not len(line.data.polygons)
    bpy.context.window.scene=step
    bpy.context.view_layer.update()
    dg=bpy.context.evaluated_depsgraph_get()
    hull=line.evaluated_get(dg).data
    lines=dict(objects_shared=len(a),controller=line.name,source_faces=len(line.data.polygons),active_faces=len(hull.polygons),only_in_scene_02=line.name not in sc.objects,colors='描线色' in hull.attributes)
    assert lines['active_faces']>74000 and lines['colors']
    bpy.context.window.scene=sc
    print('Verification',sum(len(d['non_manifold_points']) for d in res.values()),'NM points,',sum(len(d['branching_boundary']) for d in res.values()),'branching boundary,',sum(d['marked_seams'] for d in res.values()),'seams. Preview only',lines)
    return dict(topology=res,outline=lines,packed=checksum)
def check(kind):
    sc=bpy.context.scene
    obs=[o for o in sc.objects if o.type=='MESH']
    obs.sort(key=lambda o:o.name)
    curves=[o for o in sc.objects if o.type=='CURVE']
    rows=json.loads((D/('package_'+kind+'.json')).read_text('utf8'))
    pkg=dict(np.load(D/('package_'+kind+'.npz')))
    imgs={img.name:[list(img.size),bool(img.packed_file),img.filepath] for img in bpy.data.images if img.type=='IMAGE' and img.source=='FILE'}
    assert len(imgs)==7 and all((h[1] and all(x>0 for x in h[0])) for h in imgs.values()),imgs
    print('Packed images',len(imgs),'missing file count',len([x for x in imgs.values() if not Path(bpy.path.abspath(x[2])).exists()]))
    assert len(obs)==len(rows)
    dg=bpy.context.evaluated_depsgraph_get()
    data={};metrics=[];fm=0;splitMismatch=0;allObj={}
    for row in rows:
        o=bpy.data.objects[row['name']];key=str(row['id'])+'_'
        m=o.data;ev=o.evaluated_get(dg)
        v=get(m.vertices,'co',3,'f')
        q=get(m.loops,'vertex_index',1,'i').reshape(-1,4)
        loops=get(m.loop_triangles,'loops',3,'i')
        u=get(m.uv_layers[0].uv,'vector',2,'f').reshape(-1,4,2)
        assert m.uv_layers[0].name=='UVMap' and m.uv_layers.active_index==0
        assert np.max(abs(v-pkg[key+'V']))<.00000051 and np.array_equal(q,pkg[key+'Q'])
        assert len(m.uv_layers)==len(row['uvs'])
        assert np.array_equal(u,pkg[key+'uvUVMap'])
        assert len(m.materials)>0 and m.materials[0].node_tree.nodes.active.image.name==row['image']
        assert np.isfinite(get(m.corner_normals,'vector',3,'f')).all()
        assert all(n.type!='TEX_IMAGE' or n.image is not None for n in m.materials[0].node_tree.nodes)
        assert not ev.is_evaluated or len(ev.data.polygons)==len(m.polygons)
        r=get(ev.data.vertices,'co',3,'f')
        err=np.max(abs(r-v))
        assert err<.00000051,(row['name'],err)
        fm=max(fm,float(err))
        splitMismatch+=int(np.any(loops!=pkg[key+'split'],1).sum())
        for suffix,entry in [('V',v),('Q',q),('uv',u),('loops',loops)]:
            data[key+suffix]=entry
        allObj[o.name]=o
    np.savez(D/('reopened_'+kind+'.npz'),**data)
    qc('reopen_'+kind,allObj,scale=1./.00135)
    print('Rest',fm,'different diagonal',splitMismatch)
    for o in obs:
        if '引导线' not in o:continue
        guide=bpy.data.objects[o['引导线']]
        assert guide in curves and guide.hide_render
        was=guide.hide_get();guide.hide_set(False)
        base=get(o.data.vertices,'co',3,'f')
        perturbed=[]
        for i,s in enumerate(guide.data.splines):
            j=len(s.points)//2
            p=s.points[j];save=p.co.copy()
            p.co.x+=.0015
            guide.data.update_tag();bpy.context.view_layer.update()
            v=get(o.evaluated_get(dg).data.vertices,'co',3,'f')
            delta=np.linalg.norm(v-base,axis=1)
            perturbed.append(dict(rail=i,moved=int((delta>1.e-6).sum()),max_mm=round(float(delta.max()*1000),6)))
            assert delta.max()>.00148 and np.count_nonzero(delta>1.e-6)>1,(guide.name,i,delta.max())
            p.co=save;guide.data.update_tag();bpy.context.view_layer.update()
        err=float(np.max(abs(get(o.evaluated_get(dg).data.vertices,'co',3,'f')-base)))
        assert err<.0000007
        guide.hide_set(was)
        print(guide.name,'probe',perturbed[0],'restored',err,flush=True)
        metrics.append(dict(name=guide.name,points=[len(s.points) for s in guide.data.splines],probes=perturbed,restored=err))
    result=dict(blend=bpy.data.filepath,version=bpy.app.version_string,objects=len(obs),controllers=len(curves),materials=len(bpy.data.materials),images=imgs,vertices=sum(len(o.data.vertices) for o in obs),quads=sum(len(o.data.polygons) for o in obs),triangles=sum(len(o.data.loop_triangles) for o in obs),max_offset=fm,diagonal_change=splitMismatch,curve_tests=metrics)
    report=integrity(rows,sc,imgs)
    (C/('audit_'+kind+'.json')).write_text(json.dumps(report,ensure_ascii=False,indent=1),'utf8')
    (C/('verify_'+kind+'.json')).write_text(json.dumps(result,ensure_ascii=False,indent=1),'utf8')
    print('File OK',kind,flush=True)
if __name__=='__main__':check(sys.argv[-1])