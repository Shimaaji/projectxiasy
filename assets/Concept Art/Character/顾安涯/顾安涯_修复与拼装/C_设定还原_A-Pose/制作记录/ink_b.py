import bpy
def outlines(s):
 # Silhouette and occlusion lines on visible surfaces only. The source mesh remains singly skinned.
 g=bpy.data.node_groups.new('顾安涯 | 前景彩线','CompositorNodeTree')
 effect=s.compositor_effects.new('顾安涯 · 分色描边')
 effect.node_group=g;effect.enable_for_preview=False;effect.enable_for_render=True
 s.render.use_compositing=True;s.view_layers[0].use_pass_mist=True
 s.world.mist_settings.start=.0;s.world.mist_settings.depth=8.;s.world.mist_settings.falloff='LINEAR'
 g.interface.new_socket(name='Image',in_out='OUTPUT',socket_type='NodeSocketColor')
 def node(ty,label,x,y):
  n=g.nodes.new(ty);n.label=label;n.name=label;n.location=(x,y);return n
 def plug(t,v):
  if isinstance(v,bpy.types.NodeSocket):g.links.new(v,t)
  else:t.default_value=v
 def math(op,a,b,x,y,clamp=False,label='',extra=None):
  n=node('ShaderNodeMath',label or op,x,y);n.operation=op;n.use_clamp=clamp
  plug(n.inputs[0],a);plug(n.inputs[1],b)
  if extra!=None:plug(n.inputs[2],extra)
  n.hide=True;return n.outputs[0]
 def boundary(z,w,lo,hi,y):
  n=node('CompositorNodeDilateErode','深度邻域 '+str(w),-670,y)
  plug(n.inputs[0],z);n.inputs['Size'].default_value=w;n.inputs['Type'].default_value='Steps'
  dz=math('SUBTRACT',n.outputs[0],z,-468,y-10)
  return math('MULTIPLY_ADD',dz,8/(hi-lo),-286,y-10,True,'线宽阈值',-lo/(hi-lo))
 layer=node('CompositorNodeRLayers','原色与深度',-1120,351);layer.scene=s
 img=layer.outputs['Image']
 z=layer.outputs['Mist']
 k1=boundary(z,1,.009,.034,116)
 k2=boundary(z,2,.023,.072,-179)
 acc=math('MULTIPLY_ADD',k2,.182,-83,70,False,'内缘',k1)
 amount=node('ShaderNodeValue','描边浓度',-64,-123);amount.outputs[0].default_value=.408
 strength=math('MULTIPLY',acc,amount.outputs[0],119,54,True,'彩线')
 a=node('CompositorNodeAntiAliasing','边缘抗锯齿',322,56);plug(a.inputs[0],strength)
 a.inputs[1].default_value=.068
 paint=node('ShaderNodeMix','材质色描边',548,294);paint.data_type='RGBA';paint.blend_type='MULTIPLY'
 plug(paint.inputs[0],a.outputs[0]);plug(paint.inputs[6],img);plug(paint.inputs[7],(.334,.178,.121,1.))
 out=node('NodeGroupOutput','成片',796,304);plug(out.inputs[0],paint.outputs['Result'] if paint.outputs[0].type=='RGBA' else paint.outputs[2])
 return g

