import bpy,math
from paths import *
from collections import defaultdict
MATERIALS={}
IMAGES={}
SKIN={'hands','legs'}
LABELS=dict(coat='06 · 苔绿西装与衬衣',pocket='08 · 贴袋',crest='09 · 金穗织章',skirt='07 · 百褶斜纹呢',hands='04 · 手部肤色',legs='05 · 腿部与棉袜',silver='13 · 暗银',brass='11 · 黄铜',porcelain='12 · 贝母',ivory='10 · 纯棉袖口',hair='03 · 墨绿长发',face='01 · 肤色与颈部',sclera='01b · 眼白',brow='02e · 眉',iris='02 · 藕紫虹膜',lash='02a · 墨褐上睫',lid='02b · 眼睑',smalllash='02c · 短睫',tear='02d · 下眼线',nose='02f · 鼻尖',smile='02g · 唇线',loafer='14 · 深茶鞋面',heel='14a · 叠跟',strap='14b · 横带')
def image(name):
 if name not in IMAGES:
  path=next(TX.glob(name+'.png')) if len(name)>1 else next(TX.glob(name+'_*.png'))
  im=bpy.data.images.load(str(path),check_existing=True)
  im.name='顾安涯 · '+path.stem
  im.colorspace_settings.name='Non-Color' if name[0] in 'IJK' else 'sRGB'
  im.pack();im.filepath='//贴图/'+path.name
  IMAGES[name]=im
 return IMAGES[name]
def is_socket(s):return isinstance(s,bpy.types.NodeSocket)
class Graph:
 def __init__(self,nt):
  self.nt=nt;self.nc=nt.nodes;self.nc.clear()
 def set(self,inlet,val):
  if is_socket(val):self.nt.links.new(val,inlet)
  else:
   if isinstance(val,(list,tuple)) and len(val)==3 and inlet.type=='RGBA':val=(*val,1.)
   if isinstance(val,(int,float)) and inlet.type=='RGBA':val=(val,val,val,1.)
   inlet.default_value=val
 def add(self,kind,label='',**kw):
  n=self.nc.new(kind if kind.startswith('Node') else 'ShaderNode'+kind)
  for key,val in kw.items():setattr(n,key,val)
  if label:n.label=label;n.name=label
  return n
 def wire(self,n,*args):
  for i,x in enumerate(args):
   if x is not None:self.set(n.inputs[i],x)
  return n
 def math(self,op,*args,title='',clamp=False):
  n=self.add('Math',title,operation=op,use_clamp=clamp);self.wire(n,*args);n.hide=True
  return n.outputs[0]
 def fac(self,x,start,end,title=''):
  scale=1/(end-start)
  return self.math('MULTIPLY_ADD',x,scale,-start*scale,clamp=True,title=title)
 def mul(self,x,y):return self.math('MULTIPLY',x,y)
 def sub(self,x,y):return self.math('SUBTRACT',x,y)
 def plus(self,x,y):return self.math('ADD',x,y)
 def vec(self,op,*args):
  n=self.add('VectorMath',operation=op);self.wire(n,*args);n.hide=True
  return n.outputs['Value' if op in ['DOT_PRODUCT','LENGTH'] else 'Vector']
 def mix(self,a,b,f,op='MIX',title=''):
  n=self.add('MixRGB',title,blend_type=op)
  self.wire(n,f,a,b);n.hide=True
  return n.outputs[0]
 def cmul(self,a,b,f=1.,title=''):return self.mix(a,b,f,'MULTIPLY',title)
 def cadd(self,a,b,f=1.,title=''):return self.mix(a,b,f,'ADD',title)
 def attr(self,k,mode='Fac'):
  n=self.add('Attribute',k,attribute_name=k);n.hide=True
  return n.outputs[mode]
 def split(self,out):return self.wire(self.add('SeparateXYZ'),out).outputs
 def uv(self,name,uv,label):
  space=self.add('UVMap',uv,uv_map=uv)
  n=self.add('TexImage',label,image=image(name),interpolation='Linear',extension='EXTEND')
  self.set(n.inputs[0],space.outputs[0]);n.width=228
  return n
 def group(self,tree,label):
  n=self.add('Group',label,node_tree=tree);n.width=226;return n
 def arrange(self,root,col=235,wide=3):
  cost={}
  def visit(n,level):
   if cost.get(n,-1)>=level:return
   cost[n]=level
   for s in n.inputs:
    for l in s.links:visit(l.from_node,level+1)
  visit(root,0)
  layout=defaultdict(list)
  for n,d in cost.items():layout[d].append(n)
  for k,ns in layout.items():
   H=[(55 if n.hide else 120+22*(len(n.outputs)+len(n.inputs)) if n.type!='TEX_IMAGE' else 330) for n in ns]
   y=sum(H)*.5
   for n,h in zip(ns,H):
    n.location=((wide-k)*col,y);y-=h
def socket(g,io,k,kind='Float',val=None,low=.0,high=1.):
 s=g.interface.new_socket(name=k,in_out=io,socket_type='NodeSocket'+kind)
 if val is not None:s.default_value=val
 if kind=='Float':s.min_value=low;s.max_value=high
 return s
def shared():
 g=bpy.data.node_groups.new('顾安涯 | 总控 · 局部光向与画面','ShaderNodeTree')
 t=Graph(g)
 for name,typ in [('光向','Vector'),('明度','Float'),('接触阴影','Float'),('投影','Float'),('轮廓光','Float'),('窗光浓度','Float'),('窗光横移','Float'),('后发反光','Float')]:socket(g,'OUTPUT',name,typ,high=3.)
 n=t.add('NodeGroupOutput')
 v=t.add('CombineXYZ','光从右上方照来')
 t.wire(v,.72,-.65,.69);t.set(n.inputs[0],t.vec('NORMALIZE',v.outputs[0]))
 for i,(s,val) in enumerate([('明度',1.),('接触阴影',1.),('投影',.93),('轮廓光',1.),('窗光浓度',.895),('窗光横移',.5),('后发反光',.88)]):
  a=t.add('Value',s);a.outputs[0].default_value=val;t.set(n.inputs[i+1],a.outputs[0])
 t.arrange(n,233,1);return g
MASTER=None
TREES={}
def family(mat):
 if mat in ['face','hair','iris']:return mat
 if mat in ['silver','porcelain','brass']:return 'metal'
 if mat in ['skirt','coat','pocket']:return 'cloth'
 if mat in ['loafer','heel','strap']:return 'leather'
 if mat in ['ivory','crest']:return 'accent'
 if mat in SKIN:return 'skin'
 return 'ink'
def soften(c,t,f,amount,rgb):return t.cmul(c,rgb,t.mul(amount,f))

def shader(which):
 if which in TREES:return TREES[which]
 global MASTER
 if MASTER is None:MASTER=shared()
 name=dict(ink='彩色描线',iris='虹膜',cloth='校服',accent='织物细节',metal='金属与纽扣',skin='手足',face='面部光影',hair='分束高光',leather='抛光牛皮')[which]
 g=bpy.data.node_groups.new('顾安涯 | '+name,'ShaderNodeTree')
 socket(g,'INPUT','底色','Color',(1.,1.,1.,1.))
 if which in ['face','hair','iris']:socket(g,'INPUT','辅助绘制','Color',(.5,.5,.5,1.))
 socket(g,'INPUT','明暗浓度','Float',1.,0.,1.5)
 socket(g,'INPUT','曝光倍率','Float',1.,0.,3.)
 socket(g,'OUTPUT','画面','Shader')
 t=Graph(g)
 i=t.add('NodeGroupInput').outputs;out=t.add('NodeGroupOutput')
 master=t.group(MASTER,'全身共用光向').outputs
 albedo=i['底色'];c=albedo;geo=t.add('NewGeometry','几何法线')
 N=geo['Normal'] if False else geo.outputs['Normal'];V=geo.outputs['Incoming']
 # Read scene normal and incoming view direction in object space.
 def local(s):
  k=t.add('VectorTransform',vector_type='VECTOR',convert_from='WORLD',convert_to='OBJECT');k.hide=True
  return t.vec('NORMALIZE',t.wire(k,s).outputs[0])
 N=local(N);V=local(V)
 soft=t.attr('柔化法线','Vector')
 if which in ['face','hair','cloth','skin']:
  mul=.25 if which=='hair' else .41 if which=='cloth' else .3
  aligned=t.vec('SCALE',soft,None,None,t.sub(1,t.mul(2,geo.outputs['Backfacing'])))
  NN=t.vec('NORMALIZE',t.vec('ADD',N,t.vec('SCALE',aligned,None,None,mul)))
 else:NN=N
 L=master['光向'];dot=t.vec('DOT_PRODUCT',NN,L)
 facing=t.math('ABSOLUTE',t.vec('DOT_PRODUCT',N,V))
 ao=t.mul(t.attr('接触遮蔽'),master['接触阴影'])
 key=t.mul(t.attr('窗边投影'),master['投影'])
 rim=t.mul(t.mul(master['轮廓光'],t.fac(facing,.44,.075)),t.fac(dot,.04,.61))
 ink=t.fac(facing,.135,.032)
 if which in ['hair','cloth','skin']:
  window=t.plus(t.attr('窗光切面'),master['窗光横移'])
  power=master['窗光浓度']
  sharp=t.fac(window,.993,1.008,'光线边沿')
  dim=t.fac(window,.79,1.19,'天光')
 if which in ['cloth','accent']:
  s=t.sub(dot,t.mul(.27,key))
  m=t.mix((.47,.49,.475),(.79,.80,.77),t.fac(s,-.21,-.12),'MIX','背光')
  m=t.mix(m,(1.,1.,.94),t.fac(s,.13,.42),'MIX','过渡色')
  m=t.mix(m,(1.57,1.56,1.38),t.fac(s,.604,.675),'MIX','受光')
  m=t.mix(m,(1.94,1.9,1.66),t.fac(s,.87,.95))
  if which=='accent':m=t.mix(m,(1.,1.,1.),.55)
  c=t.cmul(c,m)
  c=t.cmul(c,(.43,.44,.46),ao)
  c=t.cmul(c,(.76,.76,.81),t.fac(key,.48,.81))
  c=t.cmul(c,(1.37,1.34,1.31),rim)
  if which=='cloth':
   panel=t.attr('裙料')
   collar=t.attr('领口')
   edge=t.plus(t.mul(sharp,.70),t.mul(dim,.30))
   lit=t.mix((.591,.592,.754),(1.70,1.587,2.21),edge)
   lit=t.mix(lit,(.71,.74,.782),t.mul(collar,.49))
   pleat=t.mix((.251,.265,.422),(1.179,1.15,1.82),t.plus(t.mul(sharp,.871),t.mul(dim,.129)))
   c=t.cmul(c,t.mix(lit,pleat,panel),power,'临窗色块')
   c=t.cadd(c,(.006,.009,.011),t.mul(t.sub(1.,sharp),power))
   c=t.cmul(c,(1.,.994,1.18),power)
   # A controlled sky fill on the back so the hair shadow, seam and vent remain readable.
   bounce=t.attr('背光反射')
   c=t.cmul(c,(1.72,1.69,1.59),bounce,'背面补光')
   c=t.cadd(c,(.0072,.0081,.003),bounce)
   ivory=t.mul(t.fac(t.split(albedo)[1],.461,.643),collar)
   c=t.cmul(c,(1.082,1.042,.685),t.mul(ivory,power),'衬衫的象牙白')
  c=t.cmul(c,(.54,.53,.54),ink)
 elif which=='skin':
  s=t.sub(dot,t.mul(.16,key))
  shade=t.mix((.81,.741,.695),(.959,.937,.935),t.fac(s,-.13,-.027))
  shade=t.mix(shade,(1.03,1.05,1.073),t.fac(s,.33,.92))
  c=t.cmul(c,shade)
  c=t.cmul(c,(.89,.726,.632),t.mul(t.fac(key,.5,.91),.82))
  c=t.cmul(c,(.844,.707,.627),ao)
  c=t.cadd(c,(.041,.059,.055),rim)
  c=t.cmul(c,t.mix((.926,.913,.772),(.967,1.132,1.31),dim),t.mul(.74,power))
  c=t.cmul(c,(.82,.618,.53),ink)
 elif which in ['metal','leather']:
  half=t.vec('NORMALIZE',t.vec('ADD',V,L))
  nh=t.vec('DOT_PRODUCT',N,half)
  d=t.mix((.53,.50,.49),(1.12,1.12,1.13),t.fac(dot,-.49,.6))
  d=t.mix(d,(1.4,1.43,1.36),t.fac(dot,.63,.84))
  c=t.cmul(c,d)
  c=t.cmul(c,(.56,.53,.54),ao)
  c=t.cmul(c,(1.42,1.44,1.56),rim)
  scale=1.0 if which=='metal' else .45
  spec=t.mul(t.fac(nh,.92,.988),scale)
  c=t.cadd(c,(.175,.176,.149),spec,'宽反射')
  c=t.cadd(c,(.57,.54,.44),t.mul(scale,t.fac(nh,.984,.994)),'亮斑')
  if which=='leather':c=t.cadd(c,(.0035,.0095,.006),t.fac(dot,-.6,.42))
  c=t.cmul(c,(.47,.46,.48),ink)
 elif which=='face':
  tex=t.split(i['辅助绘制'])
  xyz=t.split(L)
  side=t.fac(xyz[0],-.16,.16)
  d=t.plus(t.mul(tex[0],side),t.mul(tex[1],t.sub(1,side)))
  d=t.sub(d,t.mul(xyz[1],.144))
  dark=t.fac(d,.463,.351,'脸颊明暗交界')
  shade=t.attr('脸部权重')
  ordinary=t.mix((.848,.755,.677),(1.,.992,1.),t.fac(dot,-.08,.36))
  sdf=t.mix((1.,1.,1.),(.868,.704,.61),dark)
  c=t.cmul(c,t.mix(ordinary,sdf,shade))
  c=t.cmul(c,(.926,.745,.595),t.mul(tex[2],shade),'刘海下的投影')
  c=t.cmul(c,(.91,.815,.735),t.mul(t.sub(1.,shade),ao))
  c=t.cadd(c,(.038,.068,.062),rim)
  c=t.cmul(c,(.912,.921,.838),master['窗光浓度'])
  c=t.cmul(c,(.74,.568,.434),t.mul(ink,t.sub(1.,t.mul(.75,shade))))
 elif which=='hair':
  tex=t.split(i['辅助绘制'])
  fiber=t.plus(.877,t.mul(.224,tex[0]))
  m=t.mix((.754,.775,.842),(.953,.958,.981),t.fac(dot,-.37,.18))
  m=t.mix(m,(1.32,1.31,1.19),t.fac(dot,.55,.678))
  m=t.mix(m,(1.74,1.71,1.44),t.fac(dot,.8,.965))
  c=t.cmul(c,m)
  c=t.cmul(c,fiber,title='纵向色束')
  c=t.cmul(c,(.789,.82,.845),ao)
  c=t.cmul(c,(.91,.92,.95),key)
  T=t.vec('NORMALIZE',t.attr('发束切线','Vector'))
  half=t.vec('NORMALIZE',t.vec('ADD',V,L))
  nd=t.math('ABSOLUTE',t.vec('DOT_PRODUCT',half,T))
  band=t.mul(t.mul(t.fac(nd,.185,.031),tex[1]),t.fac(dot,.22,.77))
  c=t.cmul(c,(1.52,1.46,1.32),band,'顺发高光')
  c=t.cmul(c,(1.31,1.34,1.23),tex[2],'发尖透光')
  c=t.cmul(c,(2.15,2.14,1.93),rim)
  c=t.cmul(c,t.mix((1.068,1.057,1.205),(1.29,1.276,1.12),t.fac(window,.788,1.162)),power)
  c=t.cadd(c,(.0064,.0071,.0047),t.mul(power,t.fac(dot,-.07,.73)))
  env=t.split(t.attr('后发反光','Vector'))
  # A single soft secondary band, broken by the same grain as the painted primary.
  sheen=t.mul(t.mul(t.mul(t.fac(facing,.21,.87),env[0]),t.fac(tex[1],.12,.94)),master['后发反光'])
  c=t.cadd(c,(.025,.026,.031),t.mul(sheen,t.sub(1.,t.mul(ao,.92))),'背发柔光')
  edge=t.mul(t.plus(.14,t.mul(t.fac(facing,.8,.13),.91)),master['后发反光'])
  softEdge=t.mul(edge,t.sub(1.,t.mul(.86,ao)))
  c=t.cadd(c,(.016,.047,.078),t.mul(softEdge,env[1]),'左缘天光')
  c=t.cadd(c,(.109,.055,.127),t.mul(softEdge,env[2]),'右缘窗光')
  c=t.cmul(c,(.57,.57,.62),ink)
 elif which=='iris':c=t.cadd(c,(.041,.021,.03),i['辅助绘制'],'瞳底反光')
 else:c=t.cmul(c,(1.,1.,1.))
 c=t.mix(albedo,c,i['明暗浓度'])
 em=t.add('Emission','卡通色');t.wire(em,c,t.mul(master['明度'],i['曝光倍率']))
 t.set(out.inputs[0],em.outputs[0]);t.arrange(out,247,6)
 TREES[which]=g;return g
def get_mat(key,atlas):
 if key in MATERIALS:return MATERIALS[key]
 m=bpy.data.materials.new(LABELS[key]);m.use_nodes=True
 m.diffuse_color=(*dict(A=(.94,.63,.48),B=(.12,.065,.054),C=(.043,.055,.025),D=(.18,.194,.076),E=(.19,.25,.078),F=(.98,.68,.52),G=(.064,.052,.037),H=(.68,.6,.27))[atlas[0]],1.)
 nt=m.node_tree;t=Graph(nt)
 base=t.uv(atlas,'UV0' if key=='iris' else 'UVMap','底色 | '+atlas)
 group=t.group(shader(family(key)),'分色 | '+LABELS[key])
 t.set(group.inputs[0],base.outputs['Color'])
 if key in ['hair','face','iris']:
  lookup,uv,desc=dict(face=('I','Face_SDF','脸侧与刘海'),iris=('K','draw','眼底'),hair=('J','矩形','发丝走向'))[key]
  detail=t.uv(lookup,uv,desc);t.set(group.inputs[1],detail.outputs[0])
 if key=='skirt':group.inputs['曝光倍率'].default_value=1.0
 if key=='ivory':group.inputs['曝光倍率'].default_value=1.08
 out=t.add('OutputMaterial');t.set(out.inputs[0],group.outputs[0]);t.arrange(out,282,1)
 for n in nt.nodes:n.select=False
 base.select=True;nt.nodes.active=base
 MATERIALS[key]=m;return m
