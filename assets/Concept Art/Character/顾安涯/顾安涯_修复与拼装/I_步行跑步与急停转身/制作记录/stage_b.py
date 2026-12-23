"""Optional studio floor and follow cameras in world space. No shadow sprites or animated image textures."""
from pathlib import Path
import sys,math
sys.path.insert(0,str(Path(__file__).resolve().parent))
from assemble_i import *
STUDIO='I · 演示地面及镜头'
FLOOR='I · 足下半米格'
def space_link(o):
 C=bpy.data.collections[STUDIO];C.objects.link(o)
 return o
def follow(o,r,k='root'):
 c=o.constraints.new('COPY_LOCATION');c.name='跟随实际位移';c.target=r;c.subtarget=k
 c.use_offset=True
 return c
def anchor(o,r,bone,point):
 o.parent=r;o.parent_type='BONE';o.parent_bone=bone
 b=r.data.bones[bone]
 o.location=b.matrix_local.inverted()@Vector(point)-Vector((0.,b.length,0.))
 o.empty_display_size=.006
 o.hide_render=True;o.hide_set(True)
 return o
def camera(label,az,height=1860.,elev=4.2,tracking=True,pos=(0,0,830)):
 c=space_link(bpy.data.objects.new(label,bpy.data.cameras.new(label)))
 aim(c,pos,height,az,elev,0,0,w=1120,H=1440)
 c.data.passepartout_alpha=1.;c.data.display_size=.11
 c.hide_render=True;c.hide_set(True)
 if tracking:follow(c,ob[RIG])
 return c
def proxy(label,target,subtarget='',position=None):
 e=space_link(bpy.data.objects.new(label,None));e.empty_display_size=.006
 e.hide_render=True;e.hide_set(True)
 c=e.constraints.new('COPY_LOCATION');c.target=target;c.subtarget=subtarget
 if position is not None:
  c.use_z=False;e.location.z=position
 return e
def studio_floor(r):
 m=bpy.data.meshes.new(FLOOR)
 m.from_pydata([(-50.,-50.,-.000072),(50.,-50.,-.000072),(50.,50.,-.000072),(-50.,50.,-.000072)],[],[(0,1,2,3)])
 m.update()
 o=space_link(bpy.data.objects.new(FLOOR,m));o.hide_select=True
 for k in ['diffuse','glossy','transmission','volume_scatter','shadow']:setattr(o,'visible_'+k,False)
 mat=bpy.data.materials.new('I · 象牙灰地面与足印');mat.use_nodes=True;mat.diffuse_color=(.81,.82,.76,1.)
 m.materials.append(mat);g=mat.node_tree;g.nodes.clear()
 def node(typ,label,x,y):
  a=g.nodes.new('ShaderNode'+typ);a.location=(x,y);a.label=label or '';return a
 def link(u,v):
  if isinstance(u,bpy.types.NodeSocket):g.links.new(u,v)
  else:v.default_value=u
 def expr(op,a,b,x,y,label='',clamp=False):
  u=node('Math',label,x,y);u.operation=op;u.hide=True
  link(a,u.inputs[0])
  if b is not None:link(b,u.inputs[1])
  u.use_clamp=clamp;return u.outputs[0]
 def vec(a,b,x,y,op='MULTIPLY',label=''):
  u=node('VectorMath',label,x,y);u.operation=op;u.hide=True
  link(a,u.inputs[0])
  if op=='SCALE':link(b,u.inputs['Scale'])
  else:link(b,u.inputs[1])
  return u.outputs[0 if op!='DOT_PRODUCT' else 1]
 def square(a,x,y):return expr('MULTIPLY',a,a,x,y)
 # A half-metre lattice. The far ground merges into the world colour.
 geo=node('NewGeometry','世界坐标',-1840,1060)
 xy=node('SeparateXYZ','半米刻线',-1660,1040);link(geo.outputs['Position'],xy.inputs[0])
 strokes=[]
 for i in range(2):
  y=1100-190*i
  dx=expr('MULTIPLY',xy.outputs[i],math.tau,-1450,y)
  dy=expr('SINE',dx,None,-1280,y)
  u=square(dy,-1110,y)
  h=expr('MULTIPLY',u,-2200.,-940,y)
  strokes.append(expr('EXPONENT',h,None,-760,y,'细线'))
 lattice=expr('MAXIMUM',*strokes,-580,1010)
 rays=node('LightPath','远处渐隐',-1110,724)
 d=expr('SUBTRACT',rays.outputs['Ray Length'],4.28,-885,678)
 d=expr('MAXIMUM',d,0.,-695,696)
 d=expr('MULTIPLY',square(d,-504,704),-.135,-324,710)
 atmosphere=expr('EXPONENT',d,None,-135,705)
 grooves=expr('MULTIPLY',lattice,.143,-315,1020)
 tint=expr('ADD',grooves,.083,-111,998)
 surf=expr('MULTIPLY',tint,atmosphere,83,958)
 # The contact shadows follow measured 3D heel, sole and forefoot locations on both shoes.
 # Targets copy location only, so the horizontal plane is never pitched with the foot.
 def shade(target,scale,strength,y):
  src=node('TexCoord',target.name,-1592,y);src.object=target;src.hide=True
  delta=vec(src.outputs['Object'],scale,-1310,y)
  k=vec(delta,delta,-1130,y,'DOT_PRODUCT')
  a=expr('MULTIPLY',k,-1.,-952,y)
  b=expr('EXPONENT',a,None,-776,y)
  return expr('MULTIPLY',b,strength,-596,y)
 cen=proxy('I · 身体投影',r,'hips',0.)
 spread=shade(cen,(2.83,2.83,1.),.145,303.)
 Y0=124.
 left=[]
 for i,k in enumerate(('L','R')):
  foot=r.data.bones['foot.'+k]
  sh=None
  for j,(bone,dy,dz,q,weight) in enumerate([('foot',.024,.006,(15.,13.,13.),.37),('foot',-.061,.016,(13.,11.,15.),.25),('toe',-.139,.006,(15.,13.,13.),.43)]):
   ref=space_link(bpy.data.objects.new('I · 鞋底 %d.%s'%(j+1,k),None))
   point=(foot.head_local.x,foot.head_local.y+dy,dz)
   anchor(ref,r,bone+'.'+k,point)
   a=proxy('I · 接地 %d.%s'%(j+1,k),ref)
   entry=shade(a,q,weight,Y0)
   sh=entry if sh is None else expr('ADD',sh,entry,-412+158*(j-1),Y0)
   Y0-=139
  left.append(sh)
 ao=node('AmbientOcclusion','真实遮蔽',-384,-771);ao.samples=4;ao.inputs['Distance'].default_value=.138
 amb=expr('SUBTRACT',1.,ao.outputs['AO'],-153,-782)
 amb=expr('MULTIPLY',amb,.24,45,-768)
 contact=expr('ADD',*left,-32,-182)
 contact=expr('ADD',contact,amb,165,-254)
 density=expr('ADD',spread,contact,332,85)
 grey=expr('ADD',density,surf,519,339)
 light=expr('SUBTRACT',1.,grey,699,329,'漫射强度',True)
 color=tuple(next(n for n in s.world.node_tree.nodes if n.type=='BACKGROUND').inputs['Color'].default_value)
 col=vec(color[:3],light,898,335,'SCALE','象牙灰')
 em=node('Emission','明度',1104,321);link(col,em.inputs['Color'])
 dst=node('OutputMaterial','',1317,321);link(em.outputs[0],dst.inputs['Surface'])
 return o
def outline_exclude(o):
 # The existing colour outline reads a mist difference. An inclined floor also has a depth gradient.
 # Treat it as background in that mask only, leaving the beauty image untouched.
 o.pass_index=2041
 bpy.context.view_layer.use_pass_object_index=True
 g=s.compositing_node_group
 src=g.nodes['原色与深度'];mist=src.outputs['Mist']
 dests=[k.to_socket for k in list(mist.links)]
 flag=g.nodes.new(g.nodes['彩线'].bl_idname)
 flag.operation='GREATER_THAN';flag.inputs[1].default_value=2040.5
 flag.name=flag.label='仅地面';flag.location=(-1107,-362)
 g.links.new(src.outputs['Object Index'],flag.inputs[0])
 mask=g.nodes.new(g.nodes['彩线'].bl_idname)
 mask.operation='MAXIMUM';mask.location=(-902,-345);mask.name=mask.label='忽略地面深度'
 g.links.new(flag.outputs[0],mask.inputs[0]);g.links.new(mist,mask.inputs[1])
 for sock in dests:g.links.new(mask.outputs[0],sock)
def setup():
 C=bpy.data.collections.new(STUDIO);s.collection.children.link(C)
 c=studio_floor(ob[RIG]);outline_exclude(c)
 for az,name in [(0,'正面'),(90,'侧面'),(180,'背面'),(140,'背斜')]:
  camera('I · '+name,az)
 camera('I · 动作主镜头',36.)
 s.render.resolution_x=1120;s.render.resolution_y=1440;s.render.resolution_percentage=100
 bpy.context.view_layer.update()
def check():
 setup();r=ob[RIG]
 live_mode(r,False)
 s.camera=camera('I · 试拍',45.,tracking=False)
 ready(6,gpu=True);s.cycles.use_denoising=False;s.render.dither_intensity=.31;s.cycles.use_adaptive_sampling=False
 for k,frames,az in [('walk',[1,9],53),('run',[2,9],90),('stop',[46,62],-115),('link',[86],24)]:
  activate(k)
  for f in frames:
   frame(f)
   p=tuple(r.pose.bones['root'].head*1000.+Vector((0.,0.,835.)))
   shoot(stage()/f'matte2_{k}{f}.png',(805,1060),(p,1854.,az,5.2))
   if f in (1,62):
    shoot(stage()/f'feet2_{k}{f}.png',(872,585),((p[0],p[1],248.),743.,az,9.3))
if __name__=='__main__':check()
