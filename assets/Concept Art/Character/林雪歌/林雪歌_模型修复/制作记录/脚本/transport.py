from pathlib import Path
import bpy, sys, numpy as np,json,struct,hashlib,shutil,os
sys.path.insert(0,str(Path(__file__).parent))
from toon import *
from qcheck import get
tmp=D/'交换检查';tmp.mkdir(exist_ok=True)
out=O/'交换文件'
prefix='林雪歌_基础校服'
fbx=tmp/(prefix+'_四边面.fbx')
glb=tmp/(prefix+'_静态预览.glb')
def unlit(file):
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
    assert len(img)==6
    count=sum(doc['accessors'][p['indices']]['count']//3 for m in doc['meshes'] for p in m['primitives'])
    assert count==178950
    print('GLB',len(doc['meshes']),count,len(img),'maps')
    return dict(name=file.name,materials=len(doc['materials']),meshes=len(doc['meshes']),triangles=count,maps=img)
def pack():
    sc=bpy.context.scene
    assert sc.name.startswith('01')
    # Work only in this unsaved background session.
    for sc2 in list(bpy.data.scenes):
        if sc2!=sc:bpy.data.scenes.remove(sc2)
    obs=[o for o in sc.objects if o.type=='MESH']
    assert len(obs)==85
    bpy.ops.object.select_all(action='DESELECT')
    stock={}
    for o in obs:
        o.select_set(True)
        # Rest-state meshes match the evaluated guide result in verify.py.
        o.modifiers.clear()
        key=o['贴图']
        if key not in stock:
            old=o.data.materials[0]
            img=old.node_tree.nodes.active.image
            assert img.name==key
            img.filepath=str(T/key)
            mat=bpy.data.materials.new(key.replace('_BaseColor.png',''))
            mat.use_nodes=True
            bsdf=mat.node_tree.nodes.get('Principled BSDF')
            bsdf.inputs['Roughness'].default_value=.83
            tex=mat.node_tree.nodes.new('ShaderNodeTexImage');tex.image=img
            tex.location=(-580,200)
            mat.node_tree.links.new(tex.outputs[0],bsdf.inputs[0])
            mat.use_backface_culling=False
            stock[key]=mat
        o.data.materials[0]=stock[key]
        # Leave the auxiliary UVs in the FBX. First channel is the paint atlas.
    assert len(stock)==6
    bpy.context.view_layer.update()
    bpy.context.view_layer.objects.active=obs[0]
    opts=dict(filepath=str(fbx),check_existing=False,use_selection=True,object_types={'MESH'},path_mode='COPY',embed_textures=True,add_leaf_bones=False,bake_anim=False,apply_unit_scale=True,apply_scale_options='FBX_SCALE_UNITS',axis_forward='-Z',axis_up='Y',use_mesh_modifiers=False,use_triangles=False,mesh_smooth_type='FACE',colors_type='NONE',use_custom_props=False)
    assert bpy.ops.export_scene.fbx(**opts)=={'FINISHED'}
    stream=fbx.read_bytes()
    for img in stock:
        assert (T/img).read_bytes() in stream,('FBX embedded map',img)
    assert bpy.ops.export_scene.gltf(filepath=str(glb),export_format='GLB',check_existing=False,use_selection=True,use_active_scene=True,export_texcoords=True,export_normals=True,export_cameras=False,export_animations=False,export_materials='EXPORT',export_lights=False,export_skins=False,export_morph=False,export_apply=False,export_vertex_color='NONE',export_attributes=False,export_yup=True)=={'FINISHED'}
    report=unlit(glb)
    assert {a[-1] for a in report['maps']}=={hashlib.sha256((T/img).read_bytes()).hexdigest() for img in stock}
    return report
def extract(file):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    if file==glb:bpy.ops.import_scene.gltf(filepath=str(file),merge_vertices=True)
    else:bpy.ops.wm.fbx_import(filepath=str(file),use_anim=False)
    bpy.context.view_layer.update()
    obs=[o for o in bpy.context.scene.objects if o.type=='MESH']
    v=[];faces=[];quads=[];uvcounts=[];uv=[];uv0=[];tris=[];names=[];tmpdat={}
    for j,o in enumerate(obs):
        m=o.data
        pos=get(m.vertices,'co',3,'f').astype(float)
        t=np.asarray(o.matrix_world)
        xyz=pos@t[:3,:3].T+t[:3,3];v.append(xyz)
        uvcounts.append(len(m.uv_layers))
        assert m.uv_layers
        uv=get(m.uv_layers[0].uv,'vector',2,'f')
        assert np.all(np.isfinite(uv))
        f=get(m.loop_triangles,'vertices',3,'i');k=get(m.loop_triangles,'loops',3,'i')
        tmpdat[str(j)+'_v']=xyz
        tmpdat[str(j)+'_f']=f
        tmpdat[str(j)+'_u']=uv[k]
        tmpdat[str(j)+'_q']=get(m.loops,'vertex_index',1,'i').ravel()
        tmpdat[str(j)+'_uv']=uv
        names.append(o.name)
        faces.append(len(m.polygons));quads.append(sum(len(p.vertices)==4 for p in m.polygons));tris.append(len(f))
    np.savez(D/('reimport_'+file.suffix[1:]+'.npz'),names=names,**tmpdat)
    images=[[i.name,list(i.size),bool(i.packed_file)] for i in bpy.data.images if i.type=='IMAGE' and i.source=='FILE']
    v=np.vstack(v)
    report=dict(name=file.name,sha256=hashlib.sha256(file.read_bytes()).hexdigest(),meshes=len(obs),faces=sum(faces),quads=sum(quads),triangles=sum(tris),min_uv_layers=min(uvcounts),max_uv_layers=max(uvcounts),points=len(v),images=images,bounds_m=[v.min(0).tolist(),v.max(0).tolist()])
    print('REIMPORT',report,flush=True)
    return report
if __name__=='__main__':
    report=pack()
    a=extract(fbx);b=extract(glb)
    (C/'reimport.json').write_text(json.dumps(dict(fbx=a,glb=b,embedded=report),ensure_ascii=False,indent=1),'utf8')
    for info in [a,b]:
        assert info['meshes']==85 and info['triangles']==178950 and len(info['images'])==6 and all(min(x[1])>=2048 for x in info['images'])
        assert abs(np.ptp(np.array(info['bounds_m']),axis=0)[2]-1.653705)<1e-5
    assert a['faces']==a['quads']==89475
    print('PASS interchange',flush=True)