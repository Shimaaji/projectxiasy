"""Pure Blender build helpers. Test saves use a scratch folder only."""
from pathlib import Path
import sys,hashlib,bpy,numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parent))
from paths import *
from shader_gu import Graph,socket,IMAGES,LABELS
from collision import arr
from scale_gu import K
scene=bpy.context.scene
def atlas(key,raw=False,channels=False,replace=False):
 path=next(TX.glob(key+'_*.png'))
 old=next((i for i in bpy.data.images if i.name.startswith('顾安涯 · '+key+'_')),None)
 assert not old or replace
 im=bpy.data.images.load(str(path),check_existing=False)
 im.colorspace_settings.name='Non-Color' if raw else 'sRGB'
 if channels:im.alpha_mode='CHANNEL_PACKED'
 if old:
  old.user_remap(im)
  bpy.data.images.remove(old)
 im.name='顾安涯 · '+path.stem
 im.pack()
 im.filepath='//贴图/'+path.name
 IMAGES[key]=im
 return im
def node(t):
 h=Graph.__new__(Graph);h.nt=t;h.nc=t.nodes;return h
def group(title,inputs,out='着色器',output='Shader'):
 g=bpy.data.node_groups.new('顾安涯 | '+title,'ShaderNodeTree')
 for k,ty,*default in inputs:
  socket(g,'INPUT',k,ty,*(default or [None]))
 socket(g,'OUTPUT',out,output)
 t=Graph(g);i=t.add('NodeGroupInput').outputs;o=t.add('NodeGroupOutput')
 return g,t,i,o
def layout(t,o=None,n=4):
 if o is None:o=next(j for j in t.nc if j.type in ('GROUP_OUTPUT','OUTPUT_MATERIAL'))
 t.arrange(o,255,n)
 for j in t.nc:j.select=False
def finish(t,o,c,columns=4):
 t.set(o.inputs[0],c)
 keep=set()
 def mark(n):
  if n in keep:return
  keep.add(n)
  for s in n.inputs:
   for link in s.links:mark(link.from_node)
 mark(o)
 for n in list(t.nc):
  if n not in keep:t.nc.remove(n)
 layout(t,o,columns)
 return t.nt
def ops(t):
 def prod(x,*rest):
  for y in rest:x=t.mul(x,y)
  return x
 return prod,t.plus,t.sub,t.mul,t.fac,lambda x,y:t.vec('DOT_PRODUCT',x,y),lambda x:t.math('ABSOLUTE',x),lambda x:t.vec('NORMALIZE',x)
def control(s,key,desc,default=1.,lo=0.,hi=1.5):
 if key not in s:
  s[key]=float(default);s.id_properties_ui(key).update(min=lo,max=hi,soft_min=lo,soft_max=hi,default=float(default),description=desc,precision=2)
def link_value(sock,key):
 sock.default_value=scene[key]
 dr=sock.driver_add('default_value').driver;dr.type='AVERAGE'
 v=dr.variables.new();v.name='value';v.type='SINGLE_PROP'
 ref=v.targets[0];ref.id_type='SCENE';ref.id=scene;ref.data_path='["'+key+'"]'
def local(t,s,typ='VECTOR'):
 n=t.add('VectorTransform',vector_type=typ,convert_from='WORLD',convert_to='OBJECT')
 n.hide=True
 return t.vec('NORMALIZE',t.wire(n,s).outputs[0])
def inputs(t):
 geom=t.add('NewGeometry','几何与视线')
 master=t.group(bpy.data.node_groups['顾安涯 | 总控 · 局部光向与画面'],'全身共用光向').outputs
 L=t.vec('NORMALIZE',t.mix(master['光向'],local(t,master['光向']),master['世界光向'],title='角色空间光向'))
 V=local(t,geom.outputs['Incoming']);N=local(t,geom.outputs['Normal'],'NORMAL')
 return master,L,V,N
def glow(t,o,c,master,f=1.):
 em=t.add('Emission','卡通色')
 t.wire(em,c,t.mul(master['明度'],f))
 return finish(t,o,em.outputs[0],4)
def save_test(label):
 bpy.context.view_layer.update()
 if label.startswith('!'):return
 bpy.context.preferences.filepaths.save_version=0
 (TEMP/'test').mkdir(exist_ok=True)
 bpy.ops.wm.save_as_mainfile(filepath=str(TEMP/'test'/(label+'.blend')),compress=True,relative_remap=False)
def options():
 return sys.argv[sys.argv.index('--')+1:]
def test_ready():
 args=options();save_test(args[0])
 if len(args)>1:
  from see_g import dep
  dep(args)
