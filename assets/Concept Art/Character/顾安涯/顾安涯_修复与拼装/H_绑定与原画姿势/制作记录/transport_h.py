"""Move the authored shading fields with mesh deformation using per-vertex oriented frames."""
import sys,bpy,os,time
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from rig_h import *
from node_h import *
N0='原面向';T0='原切向';V0='取向邻点'
def vertex_reference(m):
 n=len(m.vertices);co=np.empty((n,3),'f');m.vertices.foreach_get('co',co.ravel())
 N=co.copy();m.vertex_normals.foreach_get('vector',N.ravel())
 N=unit(N.astype('d'))
 e=np.empty((len(m.edges),2),'i');m.edges.foreach_get('vertices',e.ravel())
 a,b=np.vstack([e,e[:,::-1]]).T
 u=(co[b]-co[a]).astype('d')
 tang=u-N[a]*np.sum(u*N[a],1)[:,None]
 # A well-conditioned adjacent edge. Prefer long edges tangent to the shell.
 score=length(tang)**2/np.maximum(1.e-13,length(u))
 ix=np.lexsort((-score,a));first=ix[np.r_[True,np.diff(a[ix])!=0]];assert len(first)==n
 T=unit(tang[first]);V=b[first]
 mesh_attr(m,N0,'FLOAT_VECTOR',N);mesh_attr(m,T0,'FLOAT_VECTOR',T);mesh_attr(m,V0,'INT',V)
def matrix_node():
 g=Graph('H · 局部框架转动',ins={},outs={'转动':'R'})
 v=g.attr(V0,'INT');pos=g.op('GeometryNodeInputPosition')
 q=g.op('GeometryNodeFieldAtIndex',('Index',v),('Value',pos),data_type='FLOAT_VECTOR',domain='POINT',title='取相邻点')
 dx=g.vec('SUBTRACT',q,pos)
 n=g.op('GeometryNodeInputNormal')
 def axes(z,x,label):
  return g.op('FunctionNodeAxesToRotation',z,x,primary_axis='Z',secondary_axis='X',title=label)
 A=axes(g.attr(N0),g.attr(T0),'静止标架')
 B=axes(n,dx,'随形标架')
 inv=g.op('FunctionNodeInvertRotation',A)
 R=g.op('FunctionNodeRotateRotation',inv,B,rotation_space='GLOBAL',title='随形 × 原形逆')
 return g.out(R)
def build(mx,label,keys):
 g=Graph('H · '+label,mod=True);r=g.group(mx).outputs[0]
 a=g.gin[0]
 for key in keys:
  v=g.attr(key)
  if key=='衣袖转角':
   for e,axis in zip(np.eye(3),'XYZ'):
    q=g.op('FunctionNodeRotateVector',tuple(e),r,title='随形 · '+axis)
    a=g.store(a,'袖面标架 '+axis,q)
   continue
  else:out=g.op('FunctionNodeRotateVector',v,r,title='随形 · '+key)
  a=g.store(a,key,out)
 return g.out(a)
def follow(r,which,C,name):
 a=empty(name,C)
 anchor=r.data.bones[which];m=anchor.matrix_local.copy();m.translation=anchor.tail_local.copy()
 a.parent=r;a.parent_type='BONE';a.parent_bone=which
 a.matrix_parent_inverse=m.inverted();a.matrix_basis=Matrix.Identity(4)
 bpy.context.view_layer.update();a.hide_set(True)
 return a
def turn_brows(o):
 t=bpy.data.node_groups['顾安涯 | 03 发缘与透眉'];n=t.nodes['透眉深度'];s=n.inputs['视线'];wire=s.links[0].from_socket
 def node(kind,label,x,y):
  a=t.nodes.new(kind);a.name=label;a.label=label;a.hide=True
  a.location=n.location+Vector((x,y));return a
 v=node('ShaderNodeVectorTransform','视线 · 世界',-580,-354)
 v.vector_type='VECTOR';v.convert_from='OBJECT';v.convert_to='WORLD';t.links.new(wire,v.inputs[0])
 a=node('ShaderNodeVectorRotate','视线 · 跟随头部',-337,-354)
 a.rotation_type='EULER_XYZ';a.invert=True
 for i,axis in enumerate('XYZ'):
  driver(a.inputs['Rotation'],'default_value','a',{'a':('ROT',o,None,'ROT_'+axis,'WORLD_SPACE','XYZ')},i)
 t.links.new(v.outputs[0],a.inputs[0]);t.links.new(a.outputs[0],s)
def turn_sleeve():
 t=bpy.data.node_groups['顾安涯 | 校服']
 initial=t.nodes['衣袖转角.001']
 source=initial.outputs[0]
 links=[l.to_socket for l in source.links]
 def op(kind,name,x,y,*args,**prop):
  a=t.nodes.new('ShaderNode'+kind);a.name=name;a.label=name
  for k,v in prop.items():setattr(a,k,v)
  a.hide=True;a.location=initial.location+Vector((x,y))
  for i,v in enumerate(args):
   if v:t.links.new(v,a.inputs[i])
  return a
 raw=op('SeparateXYZ','顺褶分量',0,-613,source)
 vec=[]
 for i,ax in enumerate('XYZ'):
  attr=op('Attribute','袖面标架 '+ax,-80,-720-110*i,attribute_name='袖面标架 '+ax)
  v=op('VectorMath','随袖转动 '+ax,196,-710-110*i,attr.outputs[1],None,None,raw.outputs[i],operation='SCALE')
  vec.append(v.outputs[0])
 a=op('VectorMath','切面',438,-750,vec[0],vec[1],operation='ADD')
 b=op('VectorMath','袖面方向',651,-776,a.outputs[0],vec[2],operation='ADD')
 c=op('VectorMath','修正插值',898,-759,b.outputs[0],operation='NORMALIZE')
 # Other materials using this node tree retain the original field.
 alpha=op('VectorMath','附有袖面',438,-992,t.nodes['袖面标架 X'].outputs[1],operation='LENGTH')
 mixnode=op('MixRGB','随肢体转向',1128,-781,alpha.outputs[1],source,c.outputs[0])
 for q in links:t.links.new(mixnode.outputs[0],q)
def install(r,z):
 mx=matrix_node()
 soft=['柔化法线']
 L=[(soft,build(mx,'柔化法线随形',soft)),(['发幕法向','发束切线'],build(mx,'顺发光带随形',['发幕法向','发束切线'])),(soft+['衣袖转角'],build(mx,'袖褶方向随形',soft+['衣袖转角']))]
 for k in z['weights']:
  o=ob[k];m=o.data
  key=2 if k==COAT else 1 if '发幕法向'in m.attributes else 0
  assert all(n in m.attributes for n in L[key][0])
  vertex_reference(m);m.update()
  attach(o,L[key][1],'随形 · 笔触与光带')
 C=collection('07.1 头部投影与运动参考',r.users_collection[0])
 a=follow(r,'head',C,'REF · head')
 turn_brows(a);turn_sleeve()
 for k in ['hips','upper_chest']:follow(r,k,C,'REF · '+k)
def test(r,z):
 global ob
 dg=bpy.context.evaluated_depsgraph_get();e=ob['REF · head'].matrix_world
 expected=r.matrix_world@r.pose.bones['head'].matrix@r.data.bones['head'].matrix_local.inverted()
 print('head offset',np.max(abs(np.array(expected)-np.array(e))))
 for obj in [COAT,'01 头型与颈部','21 后发 00','03 手.L','15 微笑']:
  o=ob[obj];v=o.evaluated_get(dg).data
  for k in ['柔化法线','衣袖转角','发幕法向']:
   if k not in o.data.attributes:continue
   before=get_attr(o.data,k);after=get_attr(v,k)
   if k=='衣袖转角':
    print(obj,k,np.percentile(length(after-before),[0,50,95,100]).round(6))
   else:
    real=before@np.asarray(e)[:3,:3].T if obj in ['01 头型与颈部','15 微笑'] else before
    print(obj,k,np.percentile(length(after-real),[0,50,95,100]).round(6))
if __name__=='__main__':
 r=ob[RIG];z=readj(archive);install(r,z);pose(r);test(r,z)
 save(TMP/'shaded.blend')
 pose(r,z['pose']);test(r,z)
 check(r,z,dict(np.load(TMP/'weights.npz')),'target','warpB')
