import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
"""Keep EEVEE vertex inputs under the per-material limit with two linear float3 attributes."""
from mesh_g import *
PACK={'织物光影':('接触遮蔽','窗边投影','窗光切面'),
      '织物反射':('背光反射','袖部反射','衬衫布面')}
def visited(g,seen):
 if g in seen:return
 seen.add(g)
 for n in list(g.nodes):
  if n.type=='GROUP':
   visited(n.node_tree,seen)
def build():
 trees=set();total=0
 for ob in bpy.context.scene.objects:
  if ob.type!='MESH' or ob['分类'] not in ('coat','skirt','pocket'):continue
  me=ob.data
  visited(ob.active_material.node_tree,trees)
  for key,names in PACK.items():
   v=np.zeros((len(me.vertices),3),'f')
   for j,n in enumerate(names):
    if n is None or n not in me.attributes:continue
    a=me.attributes[n];assert a.data_type=='FLOAT' and a.domain=='POINT'
    v[:,j]=arr(a.data,'value',1,np.float32)
   setdata(me,key,v)
   for n in names:
    if n and n in me.attributes:me.attributes.remove(me.attributes[n])
  ob['织物通道']='织物光影 XYZ 为接触遮蔽、窗边投影、窗光切面。织物反射 XYZ 为背光反射、袖部反射、衬衫布面。领口与裙料为独立的数值属性。'
  me.update()
 for tree in sorted(trees,key=lambda t:t.name):
  t=node(tree);changed=0
  for key,names in PACK.items():
   nodes=[n for n in list(t.nc) if n.type=='ATTRIBUTE' and n.attribute_name in names]
   if not nodes:continue
   outputs=t.split(t.attr(key,'Vector'));split=outputs[0].node
   split.label=' / '.join(n or '—' for n in names)
   for n in nodes:
    j=names.index(n.attribute_name)
    for output in n.outputs:
     if not output.is_linked:continue
     assert output==n.outputs['Fac']
     for link in list(output.links):
      t.set(link.to_socket,outputs[j])
    t.nc.remove(n);changed+=1
  if changed:
   total+=changed
   layout(t,n=6)
 print('packed scalar reads',total)
 assert total>=8
if __name__=='__main__':build();test_ready()