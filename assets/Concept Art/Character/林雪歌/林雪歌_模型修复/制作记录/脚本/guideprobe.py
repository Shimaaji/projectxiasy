"""Non-persistent Blender test. Read an actual deformation and compare all meshes and loops."""
import bpy,numpy as np,json,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from qcheck import get,qc,D,C
rows=json.loads((D/'package_main.json').read_text('utf-8'))
scene=bpy.context.scene
graph=bpy.context.evaluated_depsgraph_get()
def evals():
    bpy.context.view_layer.update()
    return {z['name']:bpy.data.objects[z['name']].evaluated_get(graph) for z in rows}
key=48
o=bpy.data.objects[rows[key]['name']]
g=bpy.data.objects[o['引导线']]
m=o.modifiers[0]
amount=next(s for s in m.node_group.interface.items_tree if s.name=='影响' and s.in_out=='INPUT')
g.hide_set(False)
def readback():
    return {k:get(a.data.vertices,'co',3,'f') for k,a in evals().items()}
def setting(value):
    if hasattr(m,'properties') and hasattr(m.properties,'inputs'):getattr(m.properties.inputs,amount.identifier).value=value
    else:m[amount.identifier]=value
    o.update_tag();bpy.context.view_layer.update()
def rails():
    return np.array([[p.co[:3] for p in s.points] for s in g.data.splines],dtype='f')
def setrails(v):
    for s,a in zip(g.data.splines,v):
        for p,q in zip(s.points,a):p.co=(*q,1.)
    g.data.update_tag();bpy.context.view_layer.update()
base=readback()
rest=rails()
t=np.linspace(0,1,rest.shape[1]);u=np.clip((t-.60)/.40,0.,1.)
offset=(u*u*(3.-2.*u))[:,None]*np.array([.003,-.004,.012])
setrails(rest+offset[None])
moved=readback()
me=evals()[o.name].data
loops=get(me.loop_triangles,'loops',3,'i')
uv_same=np.array_equal(get(me.uv_layers['UVMap'].uv,'vector',2,'f'),get(o.data.uv_layers['UVMap'].uv,'vector',2,'f'))
q_same=np.array_equal(get(me.loops,'vertex_index',1,'i'),get(o.data.loops,'vertex_index',1,'i'))
assert q_same and uv_same
moved_rails=rails()
qc('tip_demo',evals(),scale=1./.00135)
before=json.loads((C/'reopen_main_qc.json').read_text('utf8'))
after=json.loads((C/'tip_demo_qc.json').read_text('utf8'))
added=set(after['cross'])-set(before['cross'])
setting(.5);half=readback()
setting(0.);off=readback()
setting(1.);setrails(rest)
end=readback()
disp=moved[o.name]-base[o.name]
report=dict(mesh=o.name,guide=g.name,delta_tip_mm=[3,-4,12],changed_points=sum(int(np.any(e!=b,axis=1).sum()) for e,b in zip(rest,moved_rails)),moved_vertices=int((np.linalg.norm(disp,axis=1)>1.e-7).sum()),moved_mm_max=float(np.linalg.norm(disp,axis=1).max()*1000),unchanged_other_meshes=sum(np.array_equal(moved[k],v) for k,v in base.items() if k!=o.name),off_error_mm=max(float(abs(off[k]-v).max()*1000) for k,v in base.items()),rest_error_mm=max(float(abs(end[k]-v).max()*1000) for k,v in base.items()),half_linear_max_error_mm=float(abs(half[o.name]-(base[o.name]+.5*disp)).max()*1000),same_uv=uv_same,same_quads=q_same,new_contacts=sorted(added),self_pairs=after['totals']['self_intersections'],concave=after['totals']['concave'])
print('Probe',report,flush=True)
(C/'guideprobe.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),'utf-8')
np.savez(D/'guideprobe.npz',rest=rest,changed=moved_rails,V=moved[o.name],split=loops)
assert report['unchanged_other_meshes']==84 and report['off_error_mm']==report['rest_error_mm']==0 and abs(report['moved_mm_max']-13.)<.002