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
  im.colorspace_settings.name='Non-Color' if name[0] in 'IJKLM' else 'sRGB'
  if name=='I':im.alpha_mode='CHANNEL_PACKED'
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
 for name,typ in [('光向','Vector'),('明度','Float'),('接触阴影','Float'),('投影','Float'),('轮廓光','Float'),('窗光浓度','Float'),('窗光横移','Float'),('后发反光','Float'),('明暗切面','Float'),('眉线透色','Float'),('世界光向','Float')]:socket(g,'OUTPUT',name,typ,high=3.)
 n=t.add('NodeGroupOutput')
 v=t.add('CombineXYZ','光从右上方照来')
 t.wire(v,.72,-.65,.69);t.set(n.inputs[0],t.vec('NORMALIZE',v.outputs[0]))
 for i,(s,val) in enumerate([('明度',1.),('接触阴影',1.),('投影',.93),('轮廓光',1.),('窗光浓度',.895),('窗光横移',.5),('后发反光',.93),('明暗切面',.915),('眉线透色',.673),('世界光向',1.)]):
  a=t.add('Value',s);a.outputs[0].default_value=val;t.set(n.inputs[i+1],a.outputs[0])
 t.arrange(n,233,1);return g
MASTER=None
TREES={}
def family(mat):
 if mat in ['face','hair','iris']:return mat
 if mat in ['silver','brass']:return 'metal'
 if mat in ['skirt','coat','pocket']:return 'cloth'
 if mat in ['loafer','heel','strap']:return 'leather'
 if mat in ['ivory','crest','porcelain']:return 'accent'
 if mat in SKIN:return 'skin'
 return 'ink'
def soften(c,t,f,amount,rgb):return t.cmul(c,rgb,t.mul(amount,f))

def brow_line():
 # Orthographic parallax correction for a graphic suggestion of the brow through the fringe.
 g=bpy.data.node_groups.new('顾安涯 | 刘海下的眉线','ShaderNodeTree')
 socket(g,'INPUT','发际坐标','Vector')
 socket(g,'INPUT','视线','Vector')
 socket(g,'OUTPUT','透眉')
 t=Graph(g);i=t.add('NodeGroupInput').outputs;out=t.add('NodeGroupOutput')
 x,y,z=t.split(i[0]);vx,vy,vz=t.split(i[1])
 front=t.mul(t.fac(vy,-.64,-.96),t.fac(t.math('ABSOLUTE',vz),.51,.16))
 ratio=t.math('DIVIDE',1.,t.math('MAXIMUM',.45,t.mul(vy,-1.)))
 def cubic(s,A,B,C,D):
  a=t.math('MULTIPLY_ADD',s,A,B)
  b=t.math('MULTIPLY_ADD',s,a,C)
  return t.math('MULTIPLY_ADD',s,b,D)
 def plane(pt):
  u=t.mul(t.math('ABSOLUTE',pt),.02)
  y0=cubic(u,9.12,-21.,25.87,-171.96)
  return t.mul(t.sub(y0,y),ratio)
 X=t.sub(x,t.mul(vx,plane(x)))
 depth=plane(X)
 X=t.sub(x,t.mul(vx,depth));Z=t.sub(z,t.mul(vz,depth))
 u=t.math('ABSOLUTE',X)
 mid=cubic(t.mul(u,.02),1.31,-13.82,30.55,770.14)
 mid=t.plus(mid,t.mul(1.39,t.fac(X,17,-19)))
 width=t.mul(t.fac(u,28.8,45),t.fac(u,107.,67.))
 dist=t.math('ABSOLUTE',t.sub(mid,Z))
 m=t.fac(t.sub(dist,t.mul(1.82,width)),.38,-.39)
 m=t.mul(m,t.mul(t.fac(width,0,.24),t.fac(depth,-1.,7.7)))
 m=t.mul(m,t.fac(y,-110,-143))
 t.set(out.inputs[0],t.mul(m,front));t.arrange(out,176,4);return g
def shader(which):
 if which in TREES:return TREES[which]
 global MASTER
 if MASTER is None:MASTER=shared()
 name=dict(ink='彩色描线',iris='虹膜',cloth='校服',accent='织物细节',metal='金属与纽扣',skin='手足',face='面部光影',hair='分束高光',leather='抛光牛皮')[which]
 g=bpy.data.node_groups.new('顾安涯 | '+name,'ShaderNodeTree')
 socket(g,'INPUT','底色','Color',(1.,1.,1.,1.))
 if which in ['face','hair','iris','cloth']:socket(g,'INPUT','辅助绘制','Color',(.5,.5,.5,1.))
 socket(g,'INPUT','明暗浓度','Float',1.,0.,1.5)
 socket(g,'INPUT','曝光倍率','Float',1.,0.,3.)
 if which=='cloth':socket(g,'INPUT','衣褶色阶','Color',(0.,0.,0.,1.))
 if which=='face':socket(g,'INPUT','左来光投影','Float',0.)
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
 def reorient(direction,name):
  rot=t.attr(name,'Vector')
  angle=t.vec('LENGTH',rot)
  n=t.add('VectorRotate',name,rotation_type='AXIS_ANGLE')
  t.set(n.inputs['Vector'],direction)
  t.set(n.inputs['Axis'],t.vec('NORMALIZE',t.vec('ADD',rot,(.00000003,0,0))))
  t.set(n.inputs['Angle'],angle);n.hide=True
  return n.outputs[0]
 N=local(N);V=local(V)
 soft=t.attr('柔化法线','Vector')
 if which in ['face','hair','cloth','skin']:
  mul=.25 if which=='hair' else .41 if which=='cloth' else .3
  aligned=t.vec('SCALE',soft,None,None,t.sub(1,t.mul(2,geo.outputs['Backfacing'])))
  NN=t.vec('NORMALIZE',t.vec('ADD',N,t.vec('SCALE',aligned,None,None,mul)))
 else:NN=N
 if which=='cloth':
  field=t.vec('SUBTRACT',i['辅助绘制'],(.5,.5,.5))
  sleeve=t.fac(t.vec('LENGTH',field),.037,.466,'取袖面方向')
  ideal=reorient(t.vec('NORMALIZE',field),'衣袖转角')
  NN=t.vec('NORMALIZE',t.mix(NN,ideal,sleeve,title='顺褶法线'))
 L0=master['光向']
 L=t.vec('NORMALIZE',t.mix(L0,local(L0),master['世界光向'],title='随场景转光'))
 direct=t.fac(t.vec('DOT_PRODUCT',L,(.603,-.547,.58)),.15,.904,'朝向权重')
 dot=t.vec('DOT_PRODUCT',NN,L)
 facing=t.math('ABSOLUTE',t.vec('DOT_PRODUCT',N,V))
 ao=t.mul(t.attr('接触遮蔽'),master['接触阴影'])
 key=t.mul(t.mul(t.attr('窗边投影'),master['投影']),direct)
 rim=t.mul(t.mul(master['轮廓光'],t.fac(facing,.44,.075)),t.fac(dot,.04,.61))
 ink=t.fac(facing,.135,.032)
 if which in ['hair','cloth','skin']:
  window=t.plus(t.attr('窗光切面'),master['窗光横移'])
  power=t.mul(master['窗光浓度'],t.plus(.316,t.mul(.684,direct)))
  sharp=t.fac(window,.993,1.008,'光线边沿')
  dim=t.fac(window,.79,1.19,'天光')
 if which in ['cloth','accent']:
  # Fabric is painted at three values. The cuff and the white collar have a gentler terminator.
  s=t.sub(dot,t.mul(.255,key))
  m=t.mix((.415,.465,.499),(.696,.753,.767),t.fac(s,-.292,-.088),'MIX','背光')
  m=t.mix(m,(.931,.963,1.02),t.fac(s,.072,.39),'MIX','漫射')
  m=t.mix(m,(1.414,1.424,1.297),t.fac(s,.522,.655),'MIX','迎光面')
  m=t.mix(m,(1.87,1.865,1.47),t.fac(s,.82,.958),'MIX','折光')
  if which=='accent':m=t.mix(m,(.94,.958,.997),.53)
  c=t.cmul(c,m)
  c=t.cmul(c,(.378,.40,.43),ao)
  c=t.cmul(c,(.69,.715,.787),t.fac(key,.371,.807))
  c=t.cmul(c,(1.418,1.403,1.32),rim)
  if which=='cloth':
   panel=t.attr('裙料')
   collar=t.attr('领口')
   edge=t.plus(t.mul(sharp,.78),t.mul(dim,.22))
   lit=t.mix((.566,.547,.615),(1.944,1.863,2.256),edge)
   lit=t.mix(lit,(.606,.621,.646),t.mul(collar,.72))
   pleat=t.mix((.291,.306,.471),(1.198,1.188,1.745),t.plus(t.mul(sharp,.929),t.mul(dim,.071)))
   c=t.cmul(c,t.mix(lit,pleat,panel),power,'临窗色块')
   rimlo=t.mul(t.fac(window,.974,.993),t.fac(window,1.006,.996))
   c=t.cadd(c,(.032,.041,.009),t.mul(rimlo,power),'斜光半影')
   c=t.cmul(c,(1.033,1.047,1.072),t.mul(panel,t.mul(power,sharp)),'裙褶亮部')
   c=t.cadd(c,(.008,.0092,.007),t.mul(t.sub(1.,sharp),power))
   c=t.cmul(c,(.793,.776,.71),t.mul(panel,t.sub(1.,sharp)))
   c=t.cmul(c,(1.035,1.03,1.012),t.mul(t.mul(panel,sharp),t.fac(dot,.19,.673)))
   c=t.cadd(c,(.041,.038,.043),t.mul(t.mul(sharp,power),t.fac(dot,.22,.611)))
   c=t.cmul(c,(1.028,.982,1.058),power)
   bounce=t.attr('背光反射')
   c=t.cmul(c,(1.65,1.61,1.59),bounce,'背面补光')
   c=t.cadd(c,(.004,.0058,.003),bounce)
   ivory=t.mul(t.fac(t.split(albedo)[1],.156,.366),t.fac(t.attr('衬衫布面'),.02,.6))
   shirt=t.cmul(albedo,t.mix((.708,.738,.661),(.994,.991,.97),t.fac(dot,-.14,.73)))
   shirt=t.cmul(shirt,(.62,.603,.54),ao)
   shirt=t.cmul(shirt,(.966,.957,.941),key)
   c=t.mix(c,shirt,ivory,title='象牙白衬衣')
   foldZ=t.split(NN)[2]
   crease=t.mul(t.fac(foldZ,.042,.545),sleeve)
   c=t.cmul(c,(1.716,1.591,1.354),crease,'折峰')
   c=t.cmul(c,(.834,.83,.785),t.mul(t.fac(foldZ,.02,-.258),sleeve),'折底')
  c=t.cmul(c,(.637,.623,.665),ink)
  if which=='cloth':
   warm,silver,green=t.split(t.attr('布边反光','Vector'))
   c=t.cadd(c,(.185,.198,.068),t.mul(warm,t.plus(.24,t.mul(.83,t.fac(facing,.92,.15)))),'肩线受光')
   c=t.cadd(c,(.014,.036,.075),t.mul(silver,t.fac(facing,.881,.21)),'冷色回光')
   c=t.cadd(c,(.055,.086,.037),t.mul(green,t.fac(facing,.68,.12)),'衣缝透色')
   # Garment-space fold facets follow the actual sleeve. Dim as it rotates away from the key.
   level,weight,blue=t.split(i['衣褶色阶'])
   amp=t.mul(master['明暗切面'],t.plus(.13,t.mul(.87,direct)))
   def lin(rgb):return tuple(((v/255.+.055)/1.055)**2.4 for v in rgb)
   level=t.mul(level,255.)
   tone=lin((46,53,38))
   last=53.
   for color in [(67,73,45),(87,94,56),(113,119,66),(146,151,89),(196,199,126),(237,235,181)]:
    tone=t.mix(tone,lin(color),t.fac(level,last,float(color[1])))
    last=float(color[1])
   tint=t.cmul(tone,(.56,.61,.56),t.mul(.56,ao))
   c=t.mix(c,tint,t.mul(t.mul(weight,amp),.91),title='袖山切面')
   c=t.cadd(c,(.018,.032,.051),t.mul(blue,amp),'腰省青光')
   c=t.cadd(c,(.013,.024,.027),t.mul(t.mul(panel,t.sub(1,sharp)),t.mul(t.fac(dot,.12,-.47),amp)),'裙褶回光')
 elif which=='skin':
  s=t.sub(dot,t.mul(.154,key))
  sock=t.attr('袜子')
  hand=t.attr('手部')
  shade=t.mix((.665,.569,.536),(.867,.795,.742),t.fac(s,-.26,-.118))
  shade=t.mix(shade,(.985,.96,.976),t.fac(s,.043,.176))
  shade=t.mix(shade,(1.024,1.031,1.094),t.fac(s,.33,.92))
  warm=t.mix((.846,.803,.747),(1.,1.064,1.153),t.fac(s,-.12,.78))
  shade=t.mix(shade,warm,t.mul(hand,.4))
  shade=t.mix(shade,t.mix((.674,.735,.677),(.957,.969,.997),t.fac(s,.036,.126)),sock)
  c=t.cmul(c,shade)
  c=t.cmul(c,(.963,.844,.747),t.mul(t.fac(key,.428,.861),.87))
  c=t.cmul(c,(.832,.678,.628),ao)
  c=t.cadd(c,(.044,.071,.064),rim)
  band=t.mix((.867,.895,.791),(.981,1.094,1.166),t.plus(t.mul(.54,dim),t.mul(.46,sharp)))
  c=t.cmul(c,band,t.mul(t.sub(.861,t.mul(.51,sock)),power))
  c=t.cmul(c,(.859,.751,.602),ink)
  c=t.cmul(c,(.948,.946,.955),t.mul(t.sub(1.,hand),power),'腿部柔光')
 elif which in ['metal','leather']:
  half=t.vec('NORMALIZE',t.vec('ADD',V,L))
  nh=t.vec('DOT_PRODUCT',N,half)
  d=t.mix((.53,.50,.49),(1.041,1.03,.988),t.fac(dot,-.49,.6))
  d=t.mix(d,(1.23,1.227,1.129),t.fac(dot,.63,.84))
  c=t.cmul(c,d)
  c=t.cmul(c,(.56,.53,.54),ao)
  c=t.cmul(c,(1.42,1.44,1.56),rim)
  scale=.53 if which=='metal' else 0.
  if which=='leather':
   # Window mullions form two broken bars of reflected light in the polished leather.
   polished=t.attr('皮革区')
   refl=t.vec('REFLECT',t.vec('SCALE',V,None,None,-1.),N)
   rx=t.vec('DOT_PRODUCT',refl,(.724,.686,-.113))
   ry=t.vec('DOT_PRODUCT',refl,(-.14,.124,.985))
   def span(x,a,b,feather=.042):return t.mul(t.fac(x,a-feather,a+feather),t.fac(x,b+feather,b-feather))
   window=t.plus(span(rx,-.245,.121,.031),t.mul(.49,span(rx,.171,.269,.023)))
   glint=t.mul(t.mul(window,span(ry,-.047,.611,.045)),t.fac(nh,.833,.941))
   gloss=t.mul(t.fac(nh,.849,.981),polished)
   reflected=t.mul(t.fac(t.vec('DOT_PRODUCT',refl,(-.678,-.632,.421)),.46,.851),polished)
   c=t.cadd(c,(.0168,.024,.0132),t.fac(dot,-.67,.27))
   c=t.cadd(c,(.0187,.034,.045),reflected,'侧窗青光')
   c=t.cadd(c,(.057,.044,.038),gloss,'漆面过渡')
   c=t.cadd(c,(.232,.208,.229),t.mul(polished,glint),'窗影')
   c=t.cadd(c,(.304,.276,.251),t.mul(t.mul(t.fac(nh,.981,.996),polished),glint),'一线高光')
   c=t.cmul(c,(.665,.651,.7),t.fac(dot,.28,.18))
  else:
   spec=t.mul(t.fac(nh,.92,.988),scale)
   c=t.cadd(c,(.121,.11,.102),spec,'宽反射')
   c=t.cadd(c,(.57,.54,.44),t.mul(scale,t.fac(nh,.984,.994)),'亮斑')
  c=t.cmul(c,(.47,.46,.48),ink)
 elif which=='face':
  tex=t.split(i['辅助绘制'])
  xyz=t.split(L)
  side=t.fac(xyz[0],-.18,.18)
  d=t.plus(t.mul(tex[0],side),t.mul(tex[1],t.sub(1,side)))
  d=t.sub(d,t.mul(xyz[1],.107))
  dark=t.fac(d,.475,.37,'脸颊明暗交界')
  shade=t.attr('脸部权重')
  ordinary=t.mix((.823,.764,.682),(1.,1.,1.),t.fac(dot,-.15,.448))
  sdf=t.mix((1.,1.,1.),(.954,.881,.762),dark)
  c=t.cmul(c,t.mix(ordinary,sdf,shade))
  casts=t.plus(t.mul(tex[2],side),t.mul(i['左来光投影'],t.sub(1.,side)))
  caster=t.mul(t.fac(casts,.124,.899),shade)
  c=t.cmul(c,(.913,.827,.731),caster,'刘海下的投影')
  c=t.cmul(c,(.934,.863,.827),t.mul(t.sub(1.,shade),ao))
  neck,jaw,cheek=t.split(t.attr('下颌转折','Vector'))
  azimuth=t.fac(xyz[0],-.582,.582)
  jaw=t.plus(jaw,t.mul(t.attr('颈侧'),t.sub(1.,azimuth)))
  jaw=t.plus(jaw,t.mul(.227,t.sub(xyz[2],.578)))
  c=t.cmul(c,(.725,.665,.539),t.mul(neck,t.fac(jaw,.115,.184)),'下巴投影')
  c=t.cmul(c,(.864,.762,.681),t.mul(cheek,t.fac(t.split(NN)[2],-.614,-.878)),'颌下')
  c=t.cadd(c,(.16,.211,.192),t.mul(rim,t.sub(1.,t.mul(.85,neck))))
  c=t.cmul(c,(.806,.776,.799),t.fac(xyz[1],.04,.81),'背向主光')
  sun=t.mul(t.mul(cheek,t.fac(t.split(NN)[0],.01,.47)),t.fac(t.split(NN)[2],-.19,-.56))
  c=t.cadd(c,(.191,.207,.192),t.mul(t.mul(sun,azimuth),direct),'颌缘反光')
  c=t.cmul(c,(.957,.955,.951),master['窗光浓度'])
  c=t.cmul(c,(.708,.582,.484),t.mul(ink,t.sub(1.,t.mul(.5,shade))))
 elif which=='hair':
  tex=t.split(i['辅助绘制'])
  fiber=t.plus(.918,t.mul(.158,tex[0]))
  m=t.mix((.847,.851,.869),(.987,.987,1.01),t.fac(dot,-.37,.18))
  m=t.mix(m,(1.131,1.129,1.124),t.fac(dot,.55,.678))
  m=t.mix(m,(1.377,1.357,1.353),t.fac(dot,.8,.965))
  c=t.cmul(c,m)
  c=t.cmul(c,fiber,title='纵向色束')
  c=t.cmul(c,(.858,.883,.865),ao)
  c=t.cmul(c,(.91,.92,.95),key)
  T=t.vec('NORMALIZE',t.attr('发束切线','Vector'))
  half=t.vec('NORMALIZE',t.vec('ADD',V,L))
  nd=t.math('ABSOLUTE',t.vec('DOT_PRODUCT',half,T))
  band=t.mul(t.mul(t.fac(nd,.185,.031),tex[1]),t.fac(dot,.22,.77))
  c=t.cmul(c,(1.39,1.34,1.31),band,'顺发高光')
  c=t.cmul(c,(1.31,1.34,1.23),tex[2],'发尖透光')
  c=t.cmul(c,(2.15,2.14,1.93),rim)
  c=t.cmul(c,t.mix((1.068,1.057,1.205),(1.29,1.276,1.12),t.fac(window,.788,1.162)),power)
  c=t.cadd(c,(.0042,.0047,.0031),t.mul(power,t.fac(dot,-.07,.73)))
  env=t.split(t.attr('后发反光','Vector'))
  # A single soft secondary band, broken by the same grain as the painted primary.
  sheen=t.mul(t.mul(t.mul(t.fac(facing,.21,.87),env[0]),t.fac(tex[1],.12,.94)),master['后发反光'])
  c=t.cadd(c,(.027,.028,.032),t.mul(sheen,t.sub(1.,t.mul(ao,.92))),'背发柔光')
  edge=t.mul(t.plus(.14,t.mul(t.fac(facing,.8,.13),.91)),master['后发反光'])
  softEdge=t.mul(edge,t.sub(1.,t.mul(.86,ao)))
  c=t.cadd(c,(.016,.047,.078),t.mul(softEdge,env[1]),'左缘天光')
  c=t.cadd(c,(.109,.055,.127),t.mul(softEdge,env[2]),'右缘窗光')
  # Paired skylight and warm edge colours, controlled on the character.
  cool,amber,plum=t.split(t.attr('发缘颜色权重','Vector'))
  glaze=t.mul(t.fac(facing,.89,.148),t.sub(1.,t.mul(ao,.88)))
  razor=t.mul(t.fac(facing,.324,.116),t.sub(1.,t.mul(ao,.78)))
  c=t.cadd(c,(.018,.032,.041),t.mul(cool,glaze),'冷侧反射')
  c=t.cadd(c,(.166,.169,.062),t.mul(amber,glaze),'暖侧反射')
  c=t.cadd(c,(.149,.05,.125),t.mul(plum,razor),'绛紫窄边光')
  c=t.cadd(c,(.044,.088,.136),t.mul(cool,razor),'冷侧窄边光')
  c=t.cmul(c,(.856,.824,.811),ink)
  rad=t.vec('NORMALIZE',t.attr('发幕外向','Vector'))
  outpo=t.fac(t.vec('DOT_PRODUCT',N,rad),.08,.64)
  grad=t.fac(t.math('ABSOLUTE',t.vec('DOT_PRODUCT',V,rad)),.32,.079)
  edge=t.mul(t.mul(outpo,grad),t.mul(master['轮廓光'],t.attr('发顶反射')))
  edge=t.mul(edge,t.fac(facing,.47,.059))
  pearl=t.mix((.168,.119,.229),(.303,.154,.197),t.fac(dot,-.48,.64))
  c=t.cadd(c,pearl,edge,'冠部轮廓反光')
  front=t.fac(t.split(V)[1],-.88,-.51)
  under=t.fac(t.split(NN)[1],-.21,-.788)
  height=t.fac(t.split(t.attr('发际坐标','Vector'))[2],693.,481.)
  c=t.cmul(c,(.648,.631,.756),t.mul(t.mul(front,under),height),'背发内层反光')
  brow=t.group(brow_line(),'刘海透眉')
  t.wire(brow,t.attr('发际坐标','Vector'),reorient(V,'额发角度'))
  c=t.mix(c,(.041,.025,.012),t.mul(brow.outputs[0],master['眉线透色']),title='透眉')
 elif which=='iris':c=t.cadd(c,(.013,.009,.028),i['辅助绘制'],'瞳底反光')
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
  if key=='face':t.set(group.inputs['左来光投影'],detail.outputs['Alpha'])
 if key=='coat':
  sleeve=t.uv('L','UVMap','袖山与肘褶');t.set(group.inputs['辅助绘制'],sleeve.outputs[0])
  zone=t.uv('M','UVMap','肩袖与腰间色阶');t.set(group.inputs['衣褶色阶'],zone.outputs[0])
 if key=='skirt':group.inputs['曝光倍率'].default_value=1.0
 if key=='porcelain':group.inputs['明暗浓度'].default_value=.51
 if key=='ivory':group.inputs['曝光倍率'].default_value=.943
 if key=='crest':group.inputs['曝光倍率'].default_value=.673
 if key=='brass':group.inputs['曝光倍率'].default_value=.836
 out=t.add('OutputMaterial');t.set(out.inputs[0],group.outputs[0]);t.arrange(out,282,1)
 for n in nt.nodes:n.select=False
 base.select=True;nt.nodes.active=base
 MATERIALS[key]=m;return m
