"""Editable Geometry Nodes builders shared by vector transport and inertial response."""
import bpy,math
from mathutils import Vector
sock={'G':'NodeSocketGeometry','F':'NodeSocketFloat','V':'NodeSocketVector','R':'NodeSocketRotation','I':'NodeSocketInt','B':'NodeSocketBool','O':'NodeSocketObject','M':'NodeSocketMatrix'}
class Graph:
 def __init__(self,title,ins='G',outs='G',mod=False):
  self.t=t=bpy.data.node_groups.new(title,'GeometryNodeTree');t.is_modifier=mod
  def edge(d,n):
   if n=='G':n={'几何':'G'}
   for text,id in n.items():t.interface.new_socket(name=text,in_out=d,socket_type=sock[id])
  edge('INPUT',ins);edge('OUTPUT',outs)
  self.depth={};self.y={};self.inputs=self.add('NodeGroupInput');self.outputs=self.add('NodeGroupOutput',depth=1)
  self.gin=self.inputs.outputs;self.gout=self.outputs.inputs
 def place(self,n,d):
  self.depth[n]=d;n.location=(265*d,self.y.get(d,0))
  self.y[d]=n.location.y-(92 if n.hide else (158+max(len(n.inputs),len(n.outputs))*25))
 def add(self,kind,*args,title='',depth=None,hide=False,**kwargs):
  n=self.t.nodes.new(kind);n.hide=hide
  for k,v in kwargs.items():setattr(n,k,v)
  if title:n.name=title;n.label=title
  d=0
  for i,a in enumerate(args):
   if isinstance(a,tuple) and len(a)==2 and isinstance(a[0],(int,str)):i,a=a
   if a is None:continue
   if isinstance(a,bpy.types.NodeSocket):self.t.links.new(a,n.inputs[i]);d=max(d,self.depth[a.node]+1)
   else:n.inputs[i].default_value=a
  self.place(n,d if depth is None else depth);return n
 def out(self,*args):
  for i,a in enumerate(args):self.t.links.new(a,self.gout[i])
  self.place(self.outputs,max(self.depth[a.node]+1 for a in args))
  return self.t
 def op(self,kind,*args,**kw):return self.add(kind,*args,**kw).outputs[0]
 def vec(self,op,x,*args,title=''):
  return self.add('ShaderNodeVectorMath',x,*([(3,args[0])] if op=='SCALE' else args),operation=op,title=title,hide=not bool(title)).outputs[int(op in ['DOT_PRODUCT','LENGTH','DISTANCE'])]
 def scalar(self,op,*args,title=''):return self.op('ShaderNodeMath',*args,operation=op,title=title,hide=not bool(title))
 def attr(self,key,dtype='FLOAT_VECTOR'):
  return self.op('GeometryNodeInputNamedAttribute',key,data_type=dtype,title=key,hide=True)
 def store(self,geo,key,value,dtype='FLOAT_VECTOR'):
  return self.op('GeometryNodeStoreNamedAttribute',geo,True,key,value,domain='POINT',data_type=dtype,title=key)
 def component(self,v,j):
  return self.add('ShaderNodeSeparateXYZ',v,hide=True).outputs[j]
 def combine(self,x,y,z):return self.op('ShaderNodeCombineXYZ',x,y,z,hide=True)
 def group(self,g,*args):return self.add('GeometryNodeGroup',*args,node_tree=g,title=g.name,hide=False)
def mesh_attr(m,key,dtype,a):
 import numpy as np
 field=m.attributes.get(key) or m.attributes.new(key,dtype,'POINT')
 field.data.foreach_set('vector' if dtype=='FLOAT_VECTOR'else'value',np.ascontiguousarray(a,dtype='i'if dtype=='INT'else'f').ravel())
 return field
def get_attr(m,key):
 import numpy as np
 a=m.attributes[key];d=np.empty((len(a.data),3),'f');a.data.foreach_get('vector',d.ravel());return d
def attach(o,group,name):
 md=o.modifiers.new(name,'NODES');md.node_group=group
 return md
