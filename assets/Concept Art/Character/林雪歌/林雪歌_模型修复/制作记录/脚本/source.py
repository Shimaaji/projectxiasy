from pathlib import Path
import sys, json, numpy as np, bpy, re
W=Path(__file__).resolve().parents[1]
D=W/'缓存'
C=W/'检查'
L=W.parents[1]
src=L/'林雪歌_Tripo直出'
X=L.parent/'夏拾言（主角）'
groups={'h':next(src.glob('林雪歌头部（三角*.fbx')),'b':next((D/'body').glob('*.fbx')),'H':src/'林雪歌头部高模.fbx','B':src/'林雪歌身体高模.fbx','C':next((D/'costume').glob('*.fbx'),None),'G':src/'林雪歌头部高模.glb'}
groups.update({'j':next((D/'quad_head').glob('*.fbx')),'k':next((D/'quad_body').glob('*.fbx'))})
def get(seq,field,k,dtype):
    a=np.empty(len(seq)*k,dtype)
    seq.foreach_get(field,a)
    return a.reshape(-1,k)
def import_all(key):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    path=groups[key]
    if path is None and key=='C':
        raise FileNotFoundError('若需要重新采样单校服，请先将「林雪歌单校服高模.zip」解压到制作记录/缓存/costume，确保 FBX 位于该目录。')
    if path.suffix=='.fbx':
        bpy.ops.wm.fbx_import(filepath=str(path))
    else: bpy.ops.import_scene.gltf(filepath=str(path),merge_vertices=True)
    bpy.context.view_layer.update()
    tag=('high_' if key.isupper() else 'low_')+key.lower()
    data={}
    log=[]
    for o in bpy.context.scene.objects:
        if o.type!='MESH': continue
        m=o.data
        v=get(m.vertices,'co',3,'f')
        M=np.array(o.matrix_world)
        v=(v@M[:3,:3].T+M[:3,3]).astype('f')
        f=get(m.loop_triangles,'vertices',3,'i')
        if M[:3,:3].shape and np.linalg.det(M[:3,:3])<0:f=f[:,::-1]
        t=re.findall(r'\d+',o.name)
        k=key+str(int(t[-1]) if t else len(log))
        if k+'v' in data:k=key+str(len(log))+'x'
        data[k+'v']=v
        data[k+'f']=f
        if key in ('j','k'):
            data[k+'sizes']=np.array([len(p.vertices) for p in m.polygons],dtype='i')
            data[k+'faces']=get(m.loops,'vertex_index',1,'i').ravel()
            if m.uv_layers:data[k+'uvs']=get(m.uv_layers.active.data,'uv',2,'f')
        if m.uv_layers:
            uv=get(m.uv_layers.active.data,'uv',2,'f')
            data[k+'u']=uv[get(m.loop_triangles,'loops',3,'i')]
        log.append(dict(k=k,name=o.name,mat=[x.name for x in m.materials if x],nv=len(v),nt=len(f),nf=len(m.polygons),uv=len(m.uv_layers),lo=v.min(0).tolist(),hi=v.max(0).tolist(),M=M.tolist(),components=list(o.vertex_groups.keys())[:5]))
    np.savez(D/(tag+'.npz'),**data)
    log.sort(key=lambda r:int(re.findall(r'\d+',r['k'])[0]))
    (C/('inputs_'+tag+'.json')).write_text(json.dumps(log,ensure_ascii=False,indent=1),'utf8')
    print('PARTS',path,len(log),sum(r['nv'] for r in log),sum(r['nt'] for r in log),len(bpy.data.images),log[0],flush=True)
def refs():
    for name,file in [('ref',next((X/'参考工程').rglob('*.blend'))),('xsy',next((X/'夏拾言_修复与拼装'/'I_服装物理').glob('*A-Pose.blend')))]:
        bpy.ops.wm.open_mainfile(filepath=str(file),use_scripts=False,load_ui=False)
        log=[file.name,bpy.context.scene.render.engine]
        seen=set()
        for o in bpy.context.scene.objects:
            if o.type!='MESH':continue
            m=o.data
            s=([x.name for x in m.uv_layers],[x.name for x in m.materials if x],[a.name for a in m.attributes if not a.name.startswith('.')])
            if str(s) not in seen:log.append(str((o.name,len(m.vertices),s)))
            seen.add(str(s))
        for m in list(bpy.data.materials)+list(bpy.data.node_groups):
            g=getattr(m,'node_tree',m)
            if not g or not hasattr(g,'nodes'): continue
            log.append(m.name+' | '+str(len(g.nodes))+' nodes | '+str([(n.type,getattr(n,'uv_map',''),getattr(n,'attribute_name',''),getattr(getattr(n,'image',None),'name',''),getattr(getattr(n,'node_tree',None),'name','')) for n in g.nodes if n.type in {'TEX_IMAGE','UVMAP','ATTRIBUTE','GROUP','TANGENT'}]))
        (C/(name+'.txt')).write_text('\n'.join(log),'utf8')
for k in sys.argv[sys.argv.index('--')+1:]:
    if k=='ref':refs()
    else:import_all(k)