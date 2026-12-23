"""Editable per-support secondary motion. Pure Blender Geometry Nodes, no handlers.
The sensor empties are parented only to un-constrained torso bones. A separate layer of world-space offsets
drives the independent clothing / hair controls; the output is additive over the artist's translations.
"""
import sys,bpy,os,time
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from rig_h import *
from node_h import *
from inertia_h import SENSORS,PARAMS,REF,BAKE,LIVE,SWITCH,AREAS,configuration,solve
def as_num(g,k):return g.attr(k,'FLOAT')
def blend(g,a,b,t):return g.vec('ADD',a,g.vec('SCALE',g.vec('SUBTRACT',b,a),t))
def sense():
 g=Graph('H · 01 头、胸、腰运动',ins={'腰胯':'O','胸廓':'O','头部':'O'},outs={'定位':'V','朝向':'R'})
 v,f=g.vec,g.scalar
 p=g.op('GeometryNodeInputPosition')
 result=[];ori=[]
 for j,k in enumerate(['腰胯','胸廓','头部']):
  q=g.add('GeometryNodeObjectInfo',g.gin[j],transform_space='ORIGINAL',title=k)
  result.append(g.op('FunctionNodeTransformPoint',p,q.outputs['Transform'],title='运动 · '+k))
  ori.append(q.outputs['Rotation'])
 wh=as_num(g,'wh');wd=as_num(g,'wd')
 H,C,B=result
 pos=v('ADD',blend(g,C,B,wd),v('SCALE',v('SUBTRACT',H,C),wh))
 rot=g.op('GeometryNodeSwitch',f('GREATER_THAN',wh,.5),ori[1],ori[0],input_type='ROTATION',title='局部坐标系')
 return g.out(pos,rot)
def forces():
 g=Graph('H · 02 分解径向与切向受力',ins={'定位':'V','朝向':'R','帧时':'F'},outs={'连续':'F','速度':'V','受力':'V'})
 v,f=g.vec,g.scalar
 pos,Q,dt=g.gin[0],g.gin[1],g.gin[2]
 fps=f('DIVIDE',1.,dt)
 speed=v('SCALE',v('SUBTRACT',pos,g.attr('previous')),fps,title='运动速度')
 ok=f('LESS_THAN',v('LENGTH',speed),8.,title='跳切时抑制脉冲')
 active=f('MULTIPLY',ok,as_num(g,'active'))
 inv=g.op('FunctionNodeInvertRotation',Q)
 a=v('SCALE',v('SUBTRACT',g.attr('velocity'),speed),f('MULTIPLY',active,fps))
 a=g.op('FunctionNodeRotateVector',a,inv,title='惯性力 · 局部')
 az=g.component(a,2)
 u=g.combine(v('DOT_PRODUCT',a,g.attr('rad')),v('DOT_PRODUCT',a,g.attr('tan')),az)
 y=v('MULTIPLY',u,g.attr('gain'))
 force=v('ADD',y,g.combine(f('MULTIPLY',az,as_num(g,'lift')),0.,0.))
 return g.out(ok,speed,force)
def elasticity():
 g=Graph('H · 03 弹簧与阻尼',ins={'受力':'V','帧时':'F','连续':'F'},outs={'偏移':'V','回弹速度':'V'})
 v,f=g.vec,g.scalar
 feed,dt,ok=g.gin[0],g.gin[1],g.gin[2]
 h=f('MULTIPLY',.5,dt)
 k,d=as_num(g,'k'),as_num(g,'damp')
 coeff=f('DIVIDE',dt,f('ADD',1.,f('MULTIPLY',h,f('ADD',d,f('MULTIPLY',k,h)))),title='隐式中点')
 x,u=g.attr('lag'),g.attr('rebound')
 a=v('SUBTRACT',feed,v('SCALE',x,k),title='惯性与弹力')
 step=v('SCALE',v('ADD',u,v('SCALE',a,h)),coeff)
 x2=v('SCALE',v('ADD',x,step),ok)
 u2=v('SCALE',v('SUBTRACT',v('SCALE',step,f('DIVIDE',2.,dt)),u),ok)
 return g.out(x2,u2)
def map_out():
 g=Graph('H · 04 内外限幅和折面起伏',ins={'朝向':'R'},outs={'世界偏移':'V'})
 v,f=g.vec,g.scalar
 x=g.attr('lag')
 zero=(0.,0.,0.)
 u=v('ADD',v('DIVIDE',v('MAXIMUM',x,zero),g.attr('cap')),v('DIVIDE',v('MINIMUM',x,zero),g.attr('inside')))
 sq=v('ADD',(1.,1.,1.),v('MULTIPLY',u,u))
 sep=g.add('ShaderNodeSeparateXYZ',sq,hide=True)
 root=g.combine(*[f('SQRT',sep.outputs[j])for j in range(3)])
 y=v('DIVIDE',x,root,title='渐近限幅')
 outputs=g.add('ShaderNodeSeparateXYZ',y).outputs
 dx,dy,dz=outputs[0],outputs[1],outputs[2]
 target=v('ADD',v('SCALE',g.attr('rad'),dx),v('SCALE',g.attr('tan'),dy))
 rise=f('ADD',dz,f('MULTIPLY',as_num(g,'wind'),dx))
 local=v('ADD',target,g.combine(0.,0.,rise))
 return g.out(g.op('FunctionNodeRotateVector',local,g.gin[0]))
def modifier():
 g=Graph('H · 顾安涯 · 长发与衣褶',mod=True)
 refs=[g.op('GeometryNodeInputObject',object=ob['REF · '+k],title=k) for k in SENSORS]
 fields=g.group(sense(),*refs)
 pos=fields.outputs['定位'];Q=fields.outputs['朝向']
 geometry=g.store(g.gin[0],'previous',pos)
 si=g.add('GeometryNodeSimulationInput',depth=4)
 so=g.add('GeometryNodeSimulationOutput',depth=14);si.pair_with_output(so)
 g.t.links.new(geometry,si.inputs['Geometry'])
 dt=si.outputs['Delta Time']
 load=g.group(forces(),pos,Q,dt)
 update=g.group(elasticity(),load.outputs[2],dt,load.outputs[0])
 # Capture all right hand sides in the same state before committing updated spring attributes.
 capture=g.add('GeometryNodeCaptureAttribute',depth=7,domain='POINT',title='本步状态')
 kv={'previous':pos,'velocity':load.outputs[1],'active':load.outputs[0],'lag':update.outputs[0],'rebound':update.outputs[1]}
 g.t.links.new(si.outputs['Geometry'],capture.inputs['Geometry'])
 for name,o in kv.items():
  capture.capture_items.new('FLOAT' if name=='active' else 'VECTOR',name)
  g.t.links.new(o,capture.inputs[name])
 geo=capture.outputs['Geometry']
 for name in kv:geo=g.store(geo,name,capture.outputs[name],'FLOAT' if name=='active' else 'FLOAT_VECTOR')
 g.t.links.new(geo,so.inputs['Geometry'])
 offset=g.group(map_out(),Q)
 g.place(offset,15)
 final=g.op('GeometryNodeSetPosition',so.outputs['Geometry'],True,offset.outputs[0],title='输出附加位移')
 si.location.y=105;so.location.y=105
 load.location.y=-410;update.location.y=-410
 offset.location.y=-284
 return g.out(final)
def proxies(r,z,C):
 pts=z['controls'];n=len(pts)
 m=bpy.data.meshes.new('衣发 · 弹性与接触余量')
 m.from_pydata([rec['p']for rec in pts.values()],[],[])
 m.update()
 for key in PARAMS:
  a=np.asarray([d[key]for d in pts.values()])
  mesh_attr(m,key,'FLOAT_VECTOR' if a.ndim==2 else 'FLOAT',a)
 for key in ['lag','rebound','velocity']:mesh_attr(m,key,'FLOAT_VECTOR',np.zeros((n,3)))
 mesh_attr(m,'active','FLOAT',np.zeros(n))
 o=ob.new(REF,m);C.objects.link(o)
 o.hide_render=True;o.display_type='WIRE';o.hide_select=True
 o['用途']='长发与裙褶的弹簧求解点。请保持在世界原点，移动角色用 root。'
 for j,k in enumerate(pts):o.vertex_groups.new(name=k).add([j],1.,'REPLACE')
 md=attach(o,modifier(),'衣发 · 连续运动')
 bpy.context.view_layer.update()
 o.hide_set(True)
 zero=empty('H · 曲线基准',C);zero.hide_set(True)
 for j,k in enumerate(pts):
  p=r.pose.bones[k]
  name=AREAS[k.split('.')[0]];toggle=SWITCH[int(k.startswith(('pleat','jacket')))]
  a=empty('◇ '+k,C,.002);a.parent=o;a.parent_type='VERTEX';a.parent_vertices=(j,0,0)
  a.matrix_parent_inverse=Matrix.Identity(4);a.matrix_basis=Matrix.Identity(4)
  a.hide_set(True)
  opts={'power':prop_var(r,name),'on':prop_var(r,toggle)}
  c=p.constraints.new('TRANSFORM');c.name=BAKE;c.target=zero;c.owner_space='POSE';c.target_space='WORLD'
  c.map_from='LOCATION';c.map_to='LOCATION';c.mix_mode='ADD'
  for ax in 'xyz':setattr(c,'from_max_'+ax,1.)
  driver(c,'influence','power*(1.0-on)',opts)
  c=p.constraints.new('COPY_LOCATION');c.name=LIVE;c.target=a;c.use_offset=True;c.owner_space='WORLD';c.target_space='WORLD'
  driver(c,'influence','power*on',opts)
 bpy.context.view_layer.update()
 return o
def install(r,z):
 C=collection('07.2 物理解算 · 隐藏辅助',r.users_collection[0])
 for opt in SWITCH:set_prop(r,opt,True,'从第 1 帧开始顺播时启用实时惯性。切到已烘焙动作时请关闭。')
 for name in dict.fromkeys(AREAS.values()):set_prop(r,name,1.,'控制附加运动的幅度。0 只保留基本姿势和手工修形，1 为当前设定。')
 o=proxies(r,z,C)
 return o
if __name__=='__main__':
 z=readj(archive);r=ob[RIG]
 s.render.fps=30;s.frame_start=1;s.frame_end=150;s.render.fps_base=1.
 o=install(r,z);pose(r)
 print('point 1',o.evaluated_get(bpy.context.evaluated_depsgraph_get()).data.vertices[0].co)
 print('parent',ob['◇ '+list(z['controls'])[0]].matrix_world.translation)
 check(r,z,dict(np.load(TMP/'weights.npz')),'base','liveA')
 save(TMP/'elastic.blend')
