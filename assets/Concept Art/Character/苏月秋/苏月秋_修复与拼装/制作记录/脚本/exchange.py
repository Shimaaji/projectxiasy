from pathlib import Path
import bpy, sys, numpy as np,json,struct,hashlib,shutil,os
sys.path.insert(0,str(Path(__file__).parent))
from toon import *
from qcheck import get
tmp=D/'交换检查';tmp.mkdir(exist_ok=True)
out=O/'交换文件'
def unlit(file,expectedmaps,expectedquads):
    # Mark albedo-only preview explicitly, without exporting any procedural lighting.
    b=file.read_bytes()
    assert b[:4]==b'glTF' and int.from_bytes(b[4:8],'little')==2
    count=struct.unpack_from('<I',b,12)[0]
    doc=json.loads(b[20:20+count].decode())
    for material in doc['materials']:
        material.setdefault('extensions',{})['KHR_materials_unlit']={}
        material['doubleSided']=True
        assert 'baseColorTexture' in material['pbrMetallicRoughness']
    used=doc.setdefault('extensionsUsed',[])
    if 'KHR_materials_unlit' not in used:used.append('KHR_materials_unlit')
    text=json.dumps(doc,separators=(',',':'),ensure_ascii=False).encode('utf8')
    text+=b' '*((-len(text))%4)
    remainder=b[20+count:]
    file.write_bytes(struct.pack('<4sIIII',b'glTF',2,20+len(text)+len(remainder),len(text),0x4E4F534A)+text+remainder)
    buf=remainder[8:];img=[]
    for rec in doc['images']:
        item=doc['bufferViews'][rec['bufferView']]
        start=item.get('byteOffset',0)
        data=buf[start:start+item['byteLength']]
        img.append([rec['name'],len(data),hashlib.sha256(data).hexdigest()])
    assert len(img)==expectedmaps
    count=sum(doc['accessors'][p['indices']]['count']//3 for m in doc['meshes'] for p in m['primitives'])
    assert count==expectedquads*2
    print('GLB',len(doc['meshes']),count,len(img),'maps')
    return dict(name=file.name,materials=len(doc['materials']),meshes=len(doc['meshes']),triangles=count,maps=img)
from mathutils import Matrix
FILE=O/'苏月秋_四边面修复.blend'
SPECS={'body':(1,None,'01_苏月秋_校服',84,98882,5),'wear':(3,None,'02_苏月秋_试背',128,141920,6),'bag':(4,'书包','03_书包与兔子',44,44850,1),'folio':(4,'画夹','04_画夹',21,9122,1),'case':(4,'水彩盒','05_水彩盒',49,16076,1),'head':(5,None,'06_苏月秋_独立头部垂发',50,48669,3)}
def sha(b):return hashlib.sha256(b).hexdigest()
def unpack(o):
    m=o.data
    t=np.array(o.matrix_world,dtype=float)
    pos=get(m.vertices,'co',3,'f').astype(float)
    pos=pos@t[:3,:3].T+t[:3,3]
    uv=get(m.uv_layers[0].uv,'vector',2,'f')
    assert np.all(np.isfinite(uv)) and np.all(np.isfinite(pos))
    v=pos[get(m.loops,'vertex_index',1,'i').ravel()]
    i=get(m.loop_triangles,'loops',3,'i')
    return np.c_[v,uv],i
def export(kind):
    num,title,base,nobjs,nfaces,nimages=SPECS[kind]
    bpy.ops.wm.open_mainfile(filepath=str(FILE),load_ui=False,use_scripts=False)
    sc=bpy.context.window.scene=bpy.data.scenes[num-1]
    bpy.context.view_layer.update()
    obs=[o for o in sc.objects if o.type=='MESH' and (title is None or o['部件']==title)]
    assert len(obs)==nobjs
    fbx=tmp/(base+'_四边面.fbx');glb=tmp/(base+'_预览.glb')
    stock={};reference={};extras=[]
    bpy.ops.object.select_all(action='DESELECT')
    if title:
        parents={o.parent if o.parent.parent is None else o.parent.parent for o in obs}
        assert len(parents)==1
        root=parents.pop()
        root.matrix_world=Matrix.Identity(4)
        bpy.context.view_layer.update()
        if kind=='case':
            pivot=bpy.data.objects['水彩盒盖 · 局部 X 转轴']
            pivot.constraints.clear()
            pivot.parent=None
            pivot.select_set(True)
            extras.append(pivot)
    for o in obs:
        o.select_set(True);o.modifiers.clear();o.vertex_groups.clear()
        m=o.data
        if o.parent and o.parent not in extras:
            if kind=='wear':
                # The fitted pack has a slight shear. Bake exactly before TRS-only interchange.
                a=o.matrix_world.copy()
                translate=Matrix.Translation(a.translation)
                m.transform(translate.inverted()@a)
                o.parent=None;o.matrix_parent_inverse=Matrix.Identity(4)
                o.matrix_world=translate
            else:
                a=o.matrix_world.copy();o.parent=None;o.matrix_world=a
        img=o['贴图']
        if img not in stock:
            im=m.materials[0].node_tree.nodes.active.image
            assert im.name==img
            im.filepath=str(T/img)
            mat=bpy.data.materials.new(img.replace('_BaseColor.png',''));mat.use_nodes=True
            mat.use_backface_culling=False
            bsdf=mat.node_tree.nodes.get('Principled BSDF')
            bsdf.inputs['Roughness'].default_value=.84
            tex=mat.node_tree.nodes.new('ShaderNodeTexImage');tex.image=im;tex.location=(-580,200)
            mat.node_tree.links.new(tex.outputs[0],bsdf.inputs[0]);stock[img]=mat
        m.materials[0]=stock[img]
        for layer in list(m.uv_layers)[1:]:m.uv_layers.remove(layer)
        m.uv_layers.active_index=0;m.uv_layers[0].active_render=True
    assert len(stock)==nimages
    bpy.context.view_layer.objects.active=obs[0];bpy.context.view_layer.update()
    for o in obs:reference[o.name]=unpack(o)
    assert sum(len(a) for a,k in reference.values())==nfaces*4
    opts=dict(filepath=str(fbx),check_existing=False,use_selection=True,object_types={'MESH','EMPTY'},path_mode='COPY',embed_textures=True,add_leaf_bones=False,bake_anim=False,apply_unit_scale=True,apply_scale_options='FBX_SCALE_UNITS',axis_forward='-Z',axis_up='Y',use_mesh_modifiers=False,use_triangles=False,mesh_smooth_type='FACE',colors_type='NONE',use_custom_props=False)
    assert bpy.ops.export_scene.fbx(**opts)=={'FINISHED'}
    stream=fbx.read_bytes()
    for img in stock:assert (T/img).read_bytes() in stream,('FBX embedded map',img)
    assert bpy.ops.export_scene.gltf(filepath=str(glb),export_format='GLB',check_existing=False,use_selection=True,use_active_scene=True,export_texcoords=True,export_normals=True,export_cameras=False,export_animations=False,export_materials='EXPORT',export_lights=False,export_skins=False,export_morph=False,export_apply=False,export_vertex_color='NONE',export_attributes=False,export_yup=True)=={'FINISHED'}
    report=unlit(glb,nimages,nfaces)
    assert {a[-1] for a in report['maps']}=={sha((T/img).read_bytes()) for img in stock}
    assert report['meshes']==nobjs
    ref={'names':np.asarray(list(reference))}
    for i,(n,(a,k)) in enumerate(reference.items()):ref[str(i)+'.a']=a;ref[str(i)+'.k']=k
    np.savez(tmp/(kind+'_original.npz'),**ref)
    return reference,fbx,glb,report
def extract(kind,file,ref):
    num,title,base,nobjs,nfaces,nimages=SPECS[kind]
    bpy.ops.wm.read_factory_settings(use_empty=True)
    isfbx=file.suffix=='.fbx'
    if isfbx:bpy.ops.wm.fbx_import(filepath=str(file),use_anim=False)
    else:bpy.ops.import_scene.gltf(filepath=str(file),merge_vertices=True)
    bpy.context.view_layer.update()
    obs=[o for o in bpy.context.scene.objects if o.type=='MESH']
    assert len(obs)==nobjs
    v=[];nf=0;nq=0;nt=0;nv=0;tmpdat={};names=[]
    for j,o in enumerate(obs):
        m=o.data
        assert len(m.uv_layers)==1 and len(m.materials)==1,(o.name,len(m.uv_layers),len(m.materials))
        a,k=unpack(o);v.append(a[:,:3])
        tmpdat[str(j)+'.a']=a;tmpdat[str(j)+'.k']=k
        names.append(o.name)
        nf+=len(m.polygons);nq+=int(np.count_nonzero(get(m.polygons,'loop_total',1,'i')==4))
        nt+=len(k);nv+=len(m.vertices)
    if set(names)!=set(ref):print('name differences',list(set(names)-set(ref))[:4],list(set(ref)-set(names))[:4])
    np.savez(tmp/(kind+'_'+file.suffix[1:]+'.npz'),names=names,**tmpdat)
    images=[[i.name,list(i.size),bool(i.packed_file)] for i in bpy.data.images if i.type=='IMAGE' and i.source=='FILE']
    assert len(images)==nimages and all(min(x[1])>=2048 for x in images),(kind,images)
    assert nt==2*nfaces
    if isfbx:assert nf==nq==nfaces
    v=np.vstack(v)
    if kind=='case':
        assert len([o for o in obs if o.parent and '水彩盒盖' in o.parent.name])==12
    info=dict(name=file.name,sha256=sha(file.read_bytes()),meshes=len(obs),faces=nf,quads=nq,triangles=nt,vertices=nv,images=images,box_m=[v.min(0).tolist(),v.max(0).tolist()])
    refv=np.vstack([a[:,:3] for a,k in ref.values()])
    assert np.abs(np.array(info['box_m'])-[refv.min(0),refv.max(0)]).max()<1.e-5
    print('reopened',file.name,'mesh',len(obs),'quads',nq,'tris',nt,'images',len(images),flush=True)
    return info
def run(kind):
    ref,fbx,glb,embed=export(kind)
    a=extract(kind,fbx,ref)
    b=extract(kind,glb,ref)
    (tmp/(kind+'.json')).write_text(json.dumps(dict(fbx=a,glb=b,embedded=embed),ensure_ascii=False,indent=1),'utf8')
    for f in [fbx,glb]:shutil.copy2(f,out/f.name)
    print('PASS interchange',kind,flush=True)
if __name__=='__main__':
    for kind in sys.argv[sys.argv.index('--')+1:]:run(kind)
