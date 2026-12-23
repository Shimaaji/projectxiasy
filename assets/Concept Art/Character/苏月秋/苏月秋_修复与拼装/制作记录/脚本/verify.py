from pathlib import Path
from collections import defaultdict,Counter
import bpy,numpy as np,sys,os,hashlib,json,math,shutil
from mathutils import Matrix,Vector
sys.path.insert(0,str(Path(__file__).parent))
from qcheck import qc,get,BVHTree
from toon import D,C,O,T
def write(n,d):
    (C/n).write_text(json.dumps(d,ensure_ascii=False,indent=2),'utf8')
def go(index):
    win=bpy.context.window
    sc=win.scene=bpy.data.scenes[index-1]
    bpy.context.view_layer.update()
    return sc
def xyz(o,ev=False,world=True):
    if ev:
        bpy.context.view_layer.update()
        o=o.evaluated_get(bpy.context.evaluated_depsgraph_get())
    v=get(o.data.vertices,'co',3,'f').astype(float)
    M=np.array(o.matrix_world,dtype=float)
    if world:v=v@M[:3,:3].T+M[:3,3]
    return v
def geometry():
    data=dict(np.load(D/'package.npz'))
    meta_full=json.loads((D/'package.json').read_text('utf8'))
    entries={e['key']:e for e in meta_full['entries']+meta_full['portrait']}
    result={};sceneData={};images={};sets={}
    for a in bpy.data.images:
        if a.source!='FILE':continue
        assert a.packed_file,a.name
        digest=hashlib.sha256(a.packed_file.data).hexdigest()
        assert digest==hashlib.sha256((T/a.name).read_bytes()).hexdigest()
        images[a.name]=dict(texture_size=list(a.size),hash=digest,color=a.colorspace_settings.name)
    assert len(images)==9
    for i,tag,count in [(1,'人物',84),(3,'试背',128),(4,'道具',114),(5,'独立头部',50)]:
        sc=go(i)
        obs={o.name:o for o in sc.objects if o.type=='MESH'}
        assert len(obs)==count
        sets[i]=obs;uv={};meta={};bounds={};sumSeam=0
        for name,o in obs.items():
            mesh=o.data;k=o['索引'];e=entries[k]
            v=xyz(o,True)
            d=float(abs(v-xyz(o)).max())
            assert d<2.e-6,(name,d)
            assert len(mesh.polygons)==e['faces'] and len(mesh.vertices)==e['vertices']
            assert mesh.uv_layers.active.name=='UVMap' and mesh.uv_layers[0].active_render
            q=get(mesh.loops,'vertex_index',1,'i').reshape(-1,4)
            assert np.array_equal(q,data[k+'q'])
            if k=='p051.':
                collar=get(mesh.attributes['领座补面'].data,'value',1,'f').ravel()
                assert len(collar)==740 and np.array_equal(collar,data[k+'attr.领座补面'].ravel())
                grp=o.vertex_groups['领座 · 新增点']
                marked=[v.index for v in mesh.vertices if any(g.group==grp.index and g.weight==1. for g in v.groups)]
                assert marked==list(range(625,740))
            if k=='p016.':
                ear=get(mesh.attributes['耳廓避让'].data,'vector',3,'f')
                assert np.array_equal(ear,data[k+'attr.耳廓避让'].reshape(-1,3))
            u=get(mesh.uv_layers['UVMap'].uv,'vector',2,'f').reshape(-1,4,2)
            assert np.array_equal(u,data[k+'uv.UVMap'])
            assert u.min()>=0 and u.max()<=1
            smooth=get(mesh.polygons,'use_smooth',1,bool)
            assert smooth.all()
            edges=get(mesh.edges,'use_seam',1,bool)
            assert edges.sum()==len(data[k+'seam'])
            sumSeam+=int(edges.sum())
            # Neutral mesh data must survive arbitrary scene links, parent pivots and the fitted pack shear.
            expected=data[k+'v'].astype(float)
            if i==3 and e['kind']=='bag':
                expected[:,0]*=-1
                expected[:,1]=(.00134*(149.+306.*.108*.401))-expected[:,1]-.108*expected[:,2]
                expected[:,2]+=.00134*602.
            if i==4:
                a=o.parent.parent if e['hinge'] else o.parent
                M=np.array(a.matrix_world,dtype=float)
                expected=expected@M[:3,:3].T+M[:3,3]
            err=float(abs(v-expected).max())
            assert err<3.e-7,(name,err)
            assert len(mesh.materials)==1 and mesh.materials[0].node_tree.nodes.active.image.name==e['image']
            meta[name]=dict(uv_layers=[a.name for a in mesh.uv_layers],seams=int(edges.sum()),max_deviation_m=err,modifier_error_m=d,Quads=e['faces'])
            if i!=3:uv[k]=u
            if i==3 and e['strap'] is None and e['kind']=='bag':assert mesh.users==2,(mesh.name,mesh.users)
        allv=np.vstack([xyz(o) for o in obs.values()])
        bounds=dict(lo_m=allv.min(0).tolist(),hi_m=allv.max(0).tolist())
        qc('file'+str(i),obs,scale=1000.)
        audit=json.loads((D/('file'+str(i)+'_qc.json')).read_text('utf8'))
        for q in ('self_intersections','degenerate','nonmanifold_gt2','inconsistent','duplicate_vertex','duplicate_triangles','concave','duplicate_quads_all_objects'):
            assert audit['totals'][q]==0,(tag,q,audit['totals'][q])
        write('成品_'+tag+'_几何与接触.json',audit)
        inter={}
        for key,n in audit['cross'].items():
            a,b=[obs[t] for t in key.split(' / ')]
            if a['部件']!=b['部件']:inter[key]=n
        assert not inter,inter
        sceneData[tag]=dict(scene=sc.name,meshes=len(obs),bounds=bounds,check=audit['totals'],cross_objects=len(audit['cross']),cross_assets=inter,seams=sumSeam,max_error=max(r['max_deviation_m'] for r in meta.values()),objects=meta)
    # Probe every guide. Move a control and reset it on the in-memory file only.
    assert len(set(sets[1].values())&set(sets[5].values()))==48
    for r in meta_full['portrait']:
        k=r['key'];t=r['equivalent']
        assert all(np.array_equal(data[k+a],data[t+a]) for a in ['q','seam','uv.UVMap','uv.矩形','attr.TripoID','attr.TripoFace','attr.RootTip'])
        assert sets[5][r['name']]['同拓扑']==entries[t]['name']
    railchecks={}
    for name,o in {**sets[1],**sets[5]}.items():
        if '引导线' not in o:continue
        sc=go(1 if name in sets[1] else 5)
        ctrl=bpy.data.objects[o['引导线']]
        assert ctrl.name in sc.objects and ctrl.hide_get() and ctrl.hide_render
        o0=xyz(o,True,False)
        mod=o.modifiers[0]
        delta=.004
        point=ctrl.data.splines[0].points[round(.7*(len(ctrl.data.splines[0].points)-1))]
        p0=point.co.copy()
        point.co.x+=delta
        ctrl.data.update_tag()
        on=xyz(o,True,False)
        travel=on-o0;maximum=np.linalg.norm(travel,axis=1)
        assert maximum.max()>1.e-4 and maximum.max()<=delta+1.e-6,(o.name,maximum.max())
        amount=next(a.identifier for a in mod.node_group.interface.items_tree if a.name=='影响')
        def tune(v):
            if hasattr(mod,'properties') and hasattr(mod.properties,'inputs'):
                getattr(mod.properties.inputs,amount).value=v
            else:mod[amount]=v
            o.update_tag()
        tune(0.)
        err0=float(abs(xyz(o,True,False)-o0).max());assert err0<2.e-6,err0
        tune(1.)
        point.co=p0;ctrl.data.update_tag()
        err=float(abs(xyz(o,True,False)-o0).max());assert err<2.e-6
        railchecks[name]=dict(rails=len(ctrl.data.splines),guide_points=len(ctrl.data.splines[0].points),input_mm=delta*1000,affected=int((maximum>1.e-6).sum()),max_mm=float(maximum.max()*1000),zero_error_m=err0,reset_error_m=err)
    assert len(railchecks)==7
    print('Rails',[(k,v['affected']) for k,v in railchecks.items()],flush=True)
    sc=go(2);assert all(sc.objects[k]==o for k,o in sets[1].items())
    outline=bpy.data.objects['描边 · 仅在场景 02 生效']
    me=outline.evaluated_get(bpy.context.evaluated_depsgraph_get()).data
    assert len(me.polygons)>80000 and '描线色' in me.attributes
    out=dict(source=bpy.data.filepath,sha256=hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest(),blender=bpy.app.version_string,packed=images,scenes=sceneData,outline_quads=len(me.polygons),guides=railchecks,units='m',mesh_data=len([a for a in bpy.data.meshes if len(a.polygons)>0]))
    write('工程回读.json',out)
def palette():
    sc=go(4)
    pivot=bpy.data.objects['水彩盒盖 · 局部 X 转轴']
    moving=[o for o in sc.objects if o.type=='MESH' and o.parent==pivot]
    base=[o for o in sc.objects if o.type=='MESH' and o['部件']=='水彩盒' and o.parent!=pivot]
    assert len(base)+len(moving)==49 and len(moving)>5
    def tree(obs):
        v=[];q=[]
        for o in obs:
            q.append(get(o.data.loop_triangles,'vertices',3,'i')+sum(map(len,v)))
            v.append(xyz(o)*1000.)
        return BVHTree.FromPolygons(np.vstack(v).tolist(),np.vstack(q).tolist(),all_triangles=True)
    body=tree(base);P=np.array(pivot.matrix_world.translation)
    deg=123.96;record={};max_angle_error=0.;basis=np.array(pivot.matrix_world.to_3x3())
    for angle in sorted(set([float(i) for i in range(181)]+[deg])):
        pivot.rotation_euler.x=math.radians(deg-angle)
        bpy.context.view_layer.update()
        assert np.max(abs(P-np.array(pivot.matrix_world.translation)))<2.e-7
        A=basis.T@np.array(pivot.matrix_world.to_3x3())
        actual=math.degrees(math.atan2(A[2,1],A[2,2]))
        max_angle_error=max(max_angle_error,abs(actual-(deg-angle)))
        record[str(angle)]=len(body.overlap(tree(moving)))
    pivot.rotation_euler.x=0.;bpy.context.view_layer.update()
    incl=np.array(pivot.matrix_world.to_3x3())
    for desired,expect in [(155.,123.96),(-165.,-56.04)]:
        pivot.rotation_euler.x=math.radians(desired)
        bpy.context.view_layer.update()
        A=incl.T@np.array(pivot.matrix_world.to_3x3())
        actual=math.degrees(math.atan2(A[2,1],A[2,2]))
        assert abs(actual-expect)<1.e-3,(desired,expect,actual)
    pivot.rotation_euler.x=0.
    print('Hinge',len(base),len(moving),sum(v>0 for v in record.values()))
    fail={k:v for k,v in record.items() if v>0}
    write('水彩盒_工程内开合.json',dict(file=bpy.data.filepath,range_deg=[0,180],default_deg=deg,moving=len(moving),fixed=len(base),axis='local X',max_angle_error_deg=max_angle_error,samples=len(record),limit=True,contacts=fail,observations=record))
    assert not fail and max_angle_error<.0001,max_angle_error
if __name__=='__main__':
    geometry();palette()
