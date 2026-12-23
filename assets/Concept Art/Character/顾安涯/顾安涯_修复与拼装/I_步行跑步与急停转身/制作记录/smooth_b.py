"""Wire the same neighbour coefficients into the inherited point solver, after its simulation zone."""
import bpy,numpy as np
from bands_i import band_table,response
def connect(s,keys):
 o=s.objects['H · 衣发求解']
 g=o.modifiers[0].node_group;m=o.data
 I,gain=band_table(keys)
 end=next(n for n in g.nodes if n.type=='SET_POSITION')
 original=end.inputs['Position'].links[0].from_socket
 ox,oy=end.location
 for n in g.nodes:
  if n in (end,) or n.type=='GROUP_OUTPUT':n.location.x+=1420
 def add(node,label,x,y):
  n=g.nodes.new(node);n.location=(ox+x,oy+y);n.label=label;return n
 def link(a,b):g.links.new(a,b)
 def attr(k,val,mode,x,y,label):
  m.attributes.new(k,mode,'POINT').data.foreach_set('value',np.ascontiguousarray(val,'i' if mode=='INT' else 'f').ravel())
  n=add('GeometryNodeInputNamedAttribute',label,x,y)
  n.data_type=mode;n.inputs['Name'].default_value=k;return n.outputs['Attribute']
 def math(op,a,b,x,y,label):
  n=add('ShaderNodeVectorMath',label,x,y);n.operation=op
  link(a,n.inputs[0])
  k=n.inputs['Scale'] if op=='SCALE'else n.inputs[1]
  if isinstance(b,float):k.default_value=b
  else:link(b,k)
  return n.outputs[0]
 pieces=[]
 for j,col in enumerate(I.T):
  y=-215.-235.*j
  idx=attr('I_index'+str(j),col,'INT',-48.,y,['隔一束 · 左','相邻 · 左','相邻 · 右','隔一束 · 右'][j])
  n=add('GeometryNodeFieldAtIndex','同高度的摆动',153,y);n.data_type='FLOAT_VECTOR';n.domain='POINT'
  link(idx,n.inputs['Index']);link(original,n.inputs['Value']);pieces.append(n.outputs['Value'])
 center=math('SCALE',original,.326,498,61,'自身')
 near=math('SCALE',math('ADD',pieces[1],pieces[2],350,-453,'近邻之和'),.235,531,-457,'相邻两束')
 far=math('SCALE',math('ADD',pieces[0],pieces[3],350,-742,'外邻之和'),.102,531,-734,'隔束衰减')
 body=math('ADD',center,math('ADD',near,far,725,-440,'侧向传力'),924,-128,'保留摆动')
 amp=attr('I_hold',gain,'FLOAT',928,-356,'根部稳定度')
 out=math('SCALE',body,amp,1125,-192,'相邻发束与裙褶')
 si=next(n for n in g.nodes if n.bl_idname=='GeometryNodeSimulationInput')
 so=next(n for n in g.nodes if n.bl_idname=='GeometryNodeSimulationOutput')
 tau=attr('I_inverse_tau',-30./response(keys),'FLOAT',645,-1054,'逆时间常数')
 def scalar(op,a,b,x,y):
  u=add('ShaderNodeMath','',x,y);u.operation=op;u.hide=True
  link(a,u.inputs[0])
  if b is not None:link(b,u.inputs[1])
  return u.outputs[0]
 m.attributes.new('glide','FLOAT_VECTOR','POINT')
 prior=add('GeometryNodeInputNamedAttribute','上次世界偏移',915,-629)
 prior.data_type='FLOAT_VECTOR';prior.inputs['Name'].default_value='glide'
 w=scalar('EXPONENT',scalar('MULTIPLY',si.outputs['Delta Time'],tau,874,-1014),None,1054,-1014)
 diff=math('SUBTRACT',prior.outputs['Attribute'],out,1175,-508,'剩余摆程')
 residual=math('SCALE',diff,w,1354,-698,'按时间衰减')
 point=math('ADD',out,residual,1531,-487,'柔化回弹')
 store=add('GeometryNodeStoreNamedAttribute','保留相邻约束与惯性',1694,-237)
 store.data_type='FLOAT_VECTOR';store.domain='POINT';store.inputs['Name'].default_value='glide'
 link(so.inputs['Geometry'].links[0].from_socket,store.inputs['Geometry'])
 link(point,store.inputs['Value'])
 link(store.outputs['Geometry'],so.inputs['Geometry'])
 so.location.x=ox+1903;end.location.x=ox+2333
 for n in g.nodes:
  if n.type=='GROUP_OUTPUT':n.location.x=ox+2526.
 current=add('GeometryNodeInputNamedAttribute','连贯摆动',2074,-228)
 current.data_type='FLOAT_VECTOR';current.inputs['Name'].default_value='glide'
 link(current.outputs['Attribute'],end.inputs['Position'])
 g.name='I · 衣发惯性与相邻传力';g.update_tag();m.update()
def start_velocity(s):
 # Blender evaluates the initialization of the simulation zone with dt=0.
 # Mark that sample invalid for velocity differencing. The first movement now establishes velocity.
 g=s.objects['H · 衣发求解'].modifiers[0].node_group
 si=next(n for n in g.nodes if n.type=='SIMULATION_INPUT')
 cap=next(n for n in g.nodes if n.type=='CAPTURE_ATTRIBUTE')
 active=cap.inputs['active'];valid=active.links[0].from_socket
 u=g.nodes.new('ShaderNodeMath');u.operation='GREATER_THAN';u.inputs[1].default_value=.00001
 u.name=u.label='先测来速';u.location=(cap.location.x-357.,cap.location.y+212.)
 g.links.new(si.outputs['Delta Time'],u.inputs[0])
 m=g.nodes.new('ShaderNodeMath');m.operation='MULTIPLY';m.location=(cap.location.x-178.,cap.location.y+212.)
 m.name=m.label='仅记录有效速度'
 g.links.new(u.outputs[0],m.inputs[0]);g.links.new(valid,m.inputs[1]);g.links.new(m.outputs[0],active)
 g.update_tag()
