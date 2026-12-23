"""Run in Blender on an unmodified copy of the D master. No external model, images or add-ons needed."""
from pathlib import Path
from collections import defaultdict
import bpy,hashlib
import numpy as np
D=Path(__file__).resolve().parent
EXPECTED="856e01e650b177d94c80c5ef1816e1b005c84e053880905a31f89aeb2cee84bd"
OUTNAME='顾安涯_E_校服_A-Pose.blend'
CONTROL='原画光色'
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

def attr(me,name,arr):
 a=me.attributes.new(name,'FLOAT_VECTOR' if arr.ndim==2 else 'FLOAT','POINT')
 a.data.foreach_set('vector' if arr.ndim==2 else 'value',np.ascontiguousarray(arr,'f').ravel())
def R(x,a,b):
 u=np.clip((x-a)/(b-a),0.,1.)
 return u*u*(3.-2.*u)
def positions(me):
 v=np.empty((len(me.vertices),3),'f')
 me.vertices.foreach_get('co',v.ravel())
 return v.astype(float)*(1185./1.65*1.338)*np.array([1.,1.,-1.])+[0.,0.,1629.35]
def envelope(allp):
 # Use support planes and their soft maximum to compute the outward direction of the
 # whole crown and temples. This avoids specular pinstripes between separate locks.
 x,y,t=allp.T
 p=allp.copy();p[:,1]-=14.;p[:,2]=187.-t
 n=1951
 a=np.arange(n,dtype=float)
 z=(a+.5)/n
 ang=a*2.399963229728653
 r=np.sqrt(1.-z*z)
 dirs=np.c_[r*np.cos(ang),r*np.sin(ang),z]
 # In the long sections use a tapered envelope of the upper portion only.
 hood=p[t<249.].astype('f')
 dirs=dirs.astype('f')
 rho=np.full(n,-1.e4,dtype='f')
 for i in range(0,len(hood),1550):
  rho=np.maximum(rho,np.max(hood[i:i+1550]@dirs.T,axis=0))
 out=np.zeros_like(p);inside=np.full(len(p),-100.)
 ids=np.flatnonzero(t<307.)
 for i in range(0,len(ids),2944):
  index=ids[i:i+2944]
  r=p[index].astype('f')@dirs.T-rho
  h=r.max(1)
  wt=np.exp((r-h[:,None])*.39)
  inside[index]=h
  out[index]=(wt@dirs)/np.maximum(1.e-8,wt.sum(1,keepdims=True))
 out/=np.maximum(np.linalg.norm(out,axis=1,keepdims=True),1.e-6)
 eligibility=R(t,312.,229.)*R(inside,-11.,-1.8)
 return out,eligibility
def hair_shade():
 from mathutils.bvhtree import BVHTree
 hair=[];tris=[];offset=0
 for obj in bpy.context.scene.objects:
  if obj.type!='MESH' or obj['分类']!='hair':continue
  data=obj.data;data.calc_loop_triangles()
  q=np.empty((len(data.loop_triangles),3),'i')
  data.loop_triangles.foreach_get('vertices',q.ravel())
  hair.append(positions(data));tris.append(q+offset);offset+=len(data.vertices)
 tree=BVHTree.FromPolygons(np.vstack(hair).tolist(),np.vstack(tris).tolist(),all_triangles=True)
 # Sample the upper hemisphere. Store two partial responses so the fringe
 # shadow can shift between left and right according to the master light.
 head=bpy.data.objects['01 头型与颈部'].data
 v=positions(head)
 rays=[]
 for sign in [-1.,1.]:
  for i in range(19):
   u=(i+.5)/19.
   phi=(i+.5)*2.39996323
   a=(.28+.69*np.sqrt(u)*np.cos(phi))*sign
   b=.80+.39*np.sqrt(u)*np.sin(phi)
   c=-.62+.35*np.sin(2.*phi)
   rays.append(tuple(np.array([a,-b,c])/np.linalg.norm([a,b,c])))
 masks=np.zeros(v.shape,dtype='f')
 for j in np.where((v[:,2]>120.)&(v[:,2]<262.)&(v[:,1]<34.))[0]:
  p=tuple(v[j])
  dist=tree.find_nearest(p)[3]
  if dist is None or dist>29.:continue
  w=np.zeros(2)
  for ri,d in enumerate(rays):
   hit=tree.ray_cast(p,d,32.)[3]
   if hit is not None:w[ri//19]+=np.clip((34.-hit)/23.,.02,1.)
  masks[j,:2]=w/19.
  masks[j,2]=R(dist,15.,2.5)
 attr(head,'刘海近距遮蔽',masks)
def fields():
 hair_shade()
 hair=[ob.data for ob in bpy.context.scene.objects if ob.type=='MESH' and ob['分类']=='hair']
 q=np.concatenate([positions(m)for m in hair])
 exterior,rim=envelope(q)
 k=0
 for m in hair:
  n=len(m.vertices)
  attr(m,'发冠柔化法线',exterior[k:k+n])
  attr(m,'外层发缘',rim[k:k+n])
  k+=n
 for o in bpy.context.scene.objects:
  if o.type!='MESH':continue
  m=o.data;kind=o['分类']
  xyz=positions(m)
  x,d,t=xyz.T
  X=abs(x)
  if kind in ['coat','skirt','pocket','face','hair','hands','legs','loafer','heel','strap']:
   attr(m,'光色参考位置',xyz)
  if kind in ['coat','pocket','skirt']:
   # Approximate front and side panels by their local x and depth at rest.
   arm=R(X-.54*(t-419.),79.,111.)*R(d,-87.,-34.)*R(X,84.,139.)
   chest=R(d,6.,-49.)*(1.-arm)*R(t,315.,366.)
   torso=R(t,344.,391.)*R(t,789.,740.)*R(d,9.,-52.)*(1.-arm) if kind!='skirt' else np.zeros(len(x))
   # Each sleeve receives a continuous wrap of reflected sky. A narrow band along
   # the shoulder extends over the raised fabric near the collar.
   line=np.interp(X,[0,49,84,126,139,146,153,179,210,260,313,350],
         [320,321,334,348,351,357,366,423,487,570,661,728])
   cap=R(X,52.,109.)*R(t-line,18.,-4.)*R(d,51.,-5.)*R(t,698.,547.)
   lapel=R(t,358.,400.)*R(t,535.,506.)*R(X,92.,44.)*chest
   shade=R(np.abs(X-(.516*(520.-t)+.49)),7.8,1.7)*lapel
   attr(m,'校服分区光色',np.c_[torso,cap,shade])
   attr(m,'袖部反射',arm)
  if kind=='hair':
   # Soft inner glow on the layers visible between neck and shoulders only.
   mass=R(d,40.,112.)*R(t,186.,265.)*R(t,830.,674.)
   volume=R(X,45.,107.)*R(t,371.,50.)
   attr(m,'透光层',np.c_[mass,volume,R(t,230.,153.)])
def global_master(scene):
 scene[CONTROL]=1.
 scene.id_properties_ui(CONTROL).update(min=0.,max=1.,soft_min=0.,soft_max=1.,precision=2,default=1.,
     description='0 使用 D 版原有的分色，1 加入发缘、衣褶和明暗切面')
 g=bpy.data.node_groups['顾安涯 | 总控 · 局部光向与画面']
 socket(g,'OUTPUT',CONTROL,'Float',1.)
 n=g.nodes.new('ShaderNodeValue')
 n.name=CONTROL;n.label='原画光色 · 场景属性';n.outputs[0].default_value=1.
 previous=g.nodes['世界光向']
 n.location=(previous.location.x,previous.location.y-180.)
 n.width=184
 # Native single-property FCurve, no scripted expression or Python callbacks.
 fc=n.outputs[0].driver_add('default_value');f=fc.driver;f.type='AVERAGE'
 v=f.variables.new();v.name='amount';v.type='SINGLE_PROP'
 v.targets[0].id_type='SCENE';v.targets[0].id=scene;v.targets[0].data_path='["'+CONTROL+'"]'
 g.links.new(n.outputs[0],next(k for k in g.nodes if k.type=='GROUP_OUTPUT').inputs[CONTROL])
def local(t,s):
 n=t.add('VectorTransform',vector_type='VECTOR',convert_from='WORLD',convert_to='OBJECT')
 n.hide=True
 return t.vec('NORMALIZE',t.wire(n,s).outputs[0])
def shade(which):
 g=bpy.data.node_groups.new('原画光色 | '+which,'ShaderNodeTree')
 socket(g,'INPUT','原色','Color')
 for title in ['光向权重','轮廓光','窗光浓度','窗光横移']:
  socket(g,'INPUT',title,'Float',1.,-2.,4.)
 socket(g,'INPUT','局部光向','Vector')
 socket(g,'OUTPUT','颜色','Color')
 t=Graph(g)
 it=t.add('NodeGroupInput').outputs
 out=t.add('NodeGroupOutput')
 old=it[0];direct=it[1];c=old
 geo=t.add('NewGeometry','方向')
 V=local(t,geo.outputs['Incoming']);N=local(t,geo.outputs['Normal'])
 A=t.plus;M=t.mul;B=t.sub;F=t.fac;dot=lambda u,v:t.vec('DOT_PRODUCT',u,v)
 abs_=lambda a:t.math('ABSOLUTE',a)
 def prod(*args):
  cur=args[0]
  for a in args[1:]:cur=M(cur,a)
  return cur
 def linear(rr,gg,bb):return tuple(((p/255.+.055)/1.055)**2.4 for p in (rr,gg,bb))
 f=abs_(dot(N,V));grazing=F(f,.555,.115)
 x,d,h=t.split(t.attr('光色参考位置','Vector'))
 X=abs_(x)
 sky=F(x,4.,-47.)
 sun=F(x,7.,46.)
 power=M(it[3],A(.207,M(.793,direct)))
 shift=M(B(it[4],.5),740.)
 front=F(t.split(N)[1],.17,-.59)
 ao=B(1.,M(.72,t.attr('接触遮蔽')))
 if which=='分束高光':
  r=t.vec('NORMALIZE',t.attr('发冠柔化法线','Vector'))
  outer=t.attr('外层发缘')
  envface=abs_(dot(r,V))
  sheen=F(envface,.327,.145)
  turn=F(dot(r,N),-.14,.667)
  isedge=prod(outer,sheen,it[2],turn)
  tint=t.mix(linear(217,139,191),linear(252,173,206),F(x,-93.,92.),title='发缘色相')
  brink=F(f,.50,.073)
  chip=prod(isedge,A(.317,M(.852,brink)),A(.39,M(.61,direct)))
  # Rose rim follows the soft envelope of all the locks. The narrower
  # highlight still describes the normal variation of each lock.
  mass,side,fringe=t.split(t.attr('透光层','Vector'))
  glow=prod(sun,side,F(envface,.68,.24),power,outer)
  c=t.cadd(c,(.094,.071,.016),M(.63,glow),'发顶琥珀色')
  c=t.cmul(c,(.897,.954,1.018),prod(sky,front,F(h,343.,197.)),'背光冷调')
  c=t.cadd(c,(.015,.019,.004),prod(mass,F(t.split(N)[1],.071,-.50),power),'发内漫反射')
  chip=M(chip,A(.84,M(.16,F(envface,.347,.052))))
  c=t.cadd(c,tint,M(chip,.799),'发冠外缘')
  c=t.cadd(c,(.237,.106,.157),prod(grazing,sky,F(X,85.,128.),F(h,787.,212.),F(h,202.,316.),it[2],ao,.27),'鬓发淡紫边')
  c=t.cmul(c,(.949,.957,.977),prod(F(d,-32.,-75.),fringe),'墨色刘海')
  fore=prod(F(d,2.,-29.),front,F(h,150.,217.),F(h,524.,456.),F(X,46.,73.))
  c=t.cmul(c,(.62,.64,.802),M(fore,power),'耳前墨色')
  dark=prod(F(d,-8.,-72.),F(X,34.,70.),F(h,88.,133.),F(h,226.,197.),sky)
  c=t.cmul(c,(.719,.713,.728),M(dark,power),'额发背光')
  top=prod(F(h,117.,72.),F(X,97.,65.),F(d,38.,-46.))
  c=t.cadd(c,(.011,.013,.005),M(top,power),'发顶漫光')
  reflect=prod(F(h,295.,526.),F(h,876.,777.),F(d,-1.,66.),F(t.split(N)[1],.01,-.56))
  c=t.cadd(c,t.mix((.009,.009,.004),(.022,.026,.002),sky),M(reflect,power),'肩后透光')
  taper=A(135.,M(-.027,B(h,580.)))
  flank=prod(F(B(X,taper),-14.,13.),F(d,49.,109.),F(t.split(N)[1],.035,-.49),F(h,325.,524.),F(h,863.,717.),power)
  c=t.cmul(c,t.mix((.86,.911,.941),(.588,.671,.701),sky),flank,'发幕侧缘')
 elif which=='校服':
  torso,cap,lapel=t.split(t.attr('校服分区光色','Vector'))
  arm=t.attr('袖部反射');sk=t.attr('裙料')
  # A reflected plane sweeps from high right to low left. Its depth component
  # lets it wrap onto the actual pockets, the lapel, the side seam and the hem.
  pane=A(A(x,M(.568,B(h,597.))),A(M(-.18,A(d,85.)),shift))
  width=F(pane,33.,37.)
  wing=prod(F(pane,2.,5.),F(pane,38.,35.),F(h,435.,515.),F(h,703.,654.))
  area=prod(torso,power,front)
  c=t.cmul(c,(1.089,1.083,1.112),M(area,width),'翻领下方受光')
  c=t.cmul(c,(.923,.949,.948),M(area,wing),'窗格的暗面')
  c=t.cmul(c,(1.19,1.205,1.08),M(lapel,power),'翻驳线')
  # Blue shadow on the left of the blazer, with a sharp return above the dart.
  bias=A(x,A(73.,M(.38,B(h,570.))))
  waist=prod(F(bias,4.,-.8),F(h,455.,522.),F(h,609.,586.),F(x,-103.,-86.),torso)
  c=t.cadd(c,(.009,.017,.022),prod(waist,power,.74),'腰间天光')
  # Light breaks across the creases rather than appearing as white stripes.
  glow=t.mix((.108,.046,.18),(.265,.277,.089),sun,title='肩光冷暖')
  c=t.cadd(c,glow,prod(cap,power,ao,.851),'肩线')
  curl=prod(grazing,arm,it[2],ao)
  c=t.cadd(c,t.mix((.063,.053,.088),(.183,.146,.058),sun),M(.43,curl),'外袖反光')
  # The highlight is a thin strip on the far side of the window edge.
  window=A(t.attr('窗光切面'),it[4])
  slope=prod(F(window,1.01,.998),F(window,.98,.994))
  c=t.cadd(c,(.047,.052,.009),prod(slope,power,torso),'衣摆折光')
  lit=F(window,.991,1.013)
  c=t.cmul(c,(1.028,1.005,1.028),prod(lit,sk,power),'草绿色褶面')
  c=t.cadd(c,(.001,.002,.0004),prod(B(1.,lit),sk,power),'背光裙摆')
  c=t.cadd(c,(.002,.012,.016),prod(F(x,-72.,-170.),sk,front,ao,power),'左侧褶面')
  # On the left sleeve the window is fainter and the triangular planes are narrower.
  # The coefficients are garment-space slopes. They do not use camera projection.
  cuffX=A(X,M(.197,d))
  ht=A(h,M(.22,d))
  ray=B(ht,M(.58,B(cuffX,126.)))
  outerArm=prod(F(h,354.,437.),F(h,627.,535.),arm,power)
  shadeband=prod(F(ray,431.,445.),F(ray,467.,452.),F(X,193.,231.))
  leftlight=prod(F(ray,414.,418.),F(ray,423.,421.),F(X,121.,171.),sky)
  c=t.cmul(c,(.84,.853,.81),M(shadeband,outerArm),'肘部暗褶')
  c=t.cadd(c,(.052,.048,.023),M(outerArm,leftlight),'内袖反光')
  edge=prod(F(X,105.,128.),F(h,350.,387.),F(h,658.,549.),F(d,48.,16.))
  perimeter=F(M(t.split(N)[0],t.sub(M(sun,2.),1.)),.12,.65)
  rim=prod(grazing,edge,power,ao,arm,perimeter)
  c=t.cadd(c,t.mix((.167,.062,.137),(.231,.131,.118),sun),M(.73,rim),'袖部外缘')
  # A chest plane breaks where it reaches the centre seam.
  sector=prod(F(B(h,M(.713,x)),505.,511.),F(A(h,M(.728,x)),564.,603.),F(X,107.,63.))
  c=t.cmul(c,(.81,.861,.87),prod(area,sector,F(h,677.,644.)),'前襟背光')
  line=prod(F(t.attr('领口'),.82,.1),F(h,745.,672.),F(x,39.,89.),F(pane,59.,99.))
  c=t.cmul(c,(1.028,1.03,1.029),M(line,area),'腰侧受光')
  upper=prod(F(h,353.,421.),F(h,666.,519.),F(X,88.,136.),F(d,32.,-3.),power,front)
  warm=t.mix((.021,.02,.009),(.039,.038,.017),sun)
  c=t.cadd(c,warm,prod(upper,F(t.split(c)[1],.207,.078)),'肘褶漫光')
  gold=prod(F(h,333.,355.),F(h,433.,392.),F(X,77.,104.),sun,F(d,38.,-4.),power,front)
  c=t.cadd(c,(.034,.035,.024),gold,'肩头暖光')
  inner=prod(F(h,378.,403.),F(h,543.,491.),F(X,91.,54.),F(X,7.,41.),F(d,-3.,-66.),power,front)
  c=t.cadd(c,(.011,.012,.002),inner,'翻领受光')
  c=t.cmul(c,(.906,.904,.95),prod(sky,F(h,431.,392.),F(X,62.,96.),front,power),'右肩背光')
  c=t.cmul(c,(.877,.881,.934),prod(F(h,565.,659.),F(window,.998,1.054),power,torso),'右摆斜光')
  c=t.cadd(c,(.109,.042,.105),prod(perimeter,rim,.72),'袖缘绛紫')
  c=t.cadd(c,(.021,.025,.012),prod(F(X,42.,28.),F(h,417.,383.),F(d,-6.,-20.),front,power),'衬衫反光')
 elif which=='面部光影':
  left,right,near=t.split(t.attr('刘海近距遮蔽','Vector'))
  side=F(t.split(it['局部光向'])[0],-.48,.48)
  nearShadow=A(M(left,B(1.,side)),M(right,side))
  falloff=F(h,227.,188.)
  scatter=M(near,M(F(h,256.,222.),A(.33,M(.67,falloff))))
  cast=prod(F(nearShadow,.092,.61),F(h,239.,201.),A(.423,M(.577,F(direct,.12,.89))))
  c=t.cmul(c,(.855,.756,.636),cast,'眉上散影')
  c=t.cmul(c,(.839,.706,.608),scatter,'鬓角投影')
  c=t.cmul(c,(.984,.989,.978),prod(front,F(h,275.,244.),F(h,181.,214.),power),'鼻颊暖色')
  jaw,down,cheek=t.split(t.attr('下颌转折','Vector'))
  c=t.cmul(c,(1.,.993,.98),prod(front,F(h,305.,267.),direct),'面颊暖色')
  c=t.cmul(c,(.877,.801,.723),prod(F(x,5.,-37.),cheek,F(t.split(N)[2],-.19,-.57)),'颊侧细线')
  c=t.cmul(c,(1.,1.039,1.05),prod(jaw,F(h,279.,315.)),'领内暖光')
 elif which=='手足':
  socks=t.attr('袜子')
  clean=prod(B(1.,t.attr('手部')),B(1.,socks),power)
  weight=prod(clean,front)
  # Soft direction planes turn with each patella and reduce abrupt dark bands on the calves.
  k=B(h,1107.)
  knee=prod(F(h,985.,1040.),F(h,1207.,1153.),F(d,-17.,-34.))
  patella=A(A(B(X,77.),M(.157,k)),M(.11,A(d,46.)))
  fold=A(M(.38,k),B(X,75.))
  facets=prod(F(fold,-7.,4.),F(fold,31.,5.),F(patella,14.,5.),F(patella,-13.,-4.),F(k,-27.,-13.),F(k,28.,11.))
  light=prod(knee,F(A(M(.425,k),x),-114.,-91.),F(B(x,M(.186,k)),-46.,-69.),sky)
  c=t.cmul(c,(.951,.940,.985),weight,'肤色转折')
  c=t.cadd(c,(.046,.036,.019),prod(light,weight),'受光膝面')
  c=t.cadd(c,(.071,.054,.034),prod(knee,facets,weight),'膝盖亮面')
  angle=A(B(X,61.),M(-.425,B(h,1132.)))
  inner=prod(F(angle,-10.,.8),F(angle,18.,3.1),F(h,1093.,1120.),F(h,1195.,1153.))
  c=t.cmul(c,(.917,.78,.632),prod(knee,inner,weight),'膝盖暗面')
  c=t.cmul(c,(1.,.957,.852),prod(knee,weight),'转折暖色')
  c=t.cmul(c,(1.021,1.117,1.211),prod(sky,F(h,1086.,1036.),weight),'裙下暖光')
  shinShade=prod(F(h,1156.,1224.),F(h,1460.,1344.),sky)
  c=t.cmul(c,(.983,.918,.824),M(shinShade,weight),'背光小腿')
  sx=t.split(N)[0]
  bounce=prod(F(sx,-.14,-.69),F(f,.165,.612),F(h,997.,1108.))
  c=t.cadd(c,(.073,.067,.039),prod(bounce,clean),'腿侧反光')
  c=t.cmul(c,(.996,.966,.968),prod(socks,front,power),'短袜反射')
 elif which=='抛光牛皮':
  # A soft trapezoid of sky on the tongue and a very short, broken reflection on the toe.
  polished=t.attr('皮革区')
  nx,ny,nz=t.split(N)
  shank=prod(F(h,1566.,1523.),F(h,1477.,1505.),F(d,3.,-29.))
  roll=prod(F(nx,.02,.19),F(nx,.43,.285),F(nz,.15,.39),F(ny,-.39,-.66))
  pane=prod(F(nx,.08,.247),F(nx,.52,.41),F(nz,.03,.179),F(nz,.72,.46))
  shin=prod(front,power,polished)
  coolSide=prod(F(nx,.04,-.46),F(h,1622.,1575.),F(ny,.255,-.191),F(f,.10,.42))
  c=t.cadd(c,(.006,.011,.008),prod(front,F(h,1619.,1533.),power),'青色鞋面')
  c=t.cadd(c,(.034,.045,.045),prod(coolSide,power),'皮革冷反光')
  c=t.cadd(c,(.141,.129,.142),prod(shank,roll,shin),'鞋舌窄光')
  toe=prod(F(d,-96.,-120.),F(h,1619.,1597.))
  c=t.cmul(c,(.951,.911,.899),prod(shin,F(h,1583.,1615.)),'鞋尖弧面')
  c=t.cadd(c,(.288,.224,.274),prod(pane,toe,shin),'鞋尖高光')
  c=t.cadd(c,(.119,.096,.127),prod(grazing,ao,front,F(h,1614.,1586.),it[2],.29),'皮革轮廓')
 t.set(out.inputs[0],c)
 needed=set()
 def mark(n):
  if n in needed:return
  needed.add(n)
  for inlet in n.inputs:
   for link in inlet.links:mark(link.from_node)
 mark(out)
 for n in list(g.nodes):
  if n not in needed:g.nodes.remove(n)
 t.arrange(out,236,4)
 return g
def attach(which):
 g=bpy.data.node_groups['顾安涯 | '+which]
 n=g.nodes
 em=n['卡通色']
 seed=em.inputs[0].links[0].from_socket
 master=n['全身共用光向'].outputs
 direct=n['朝向权重'].outputs[0]
 patch=shade(which)
 q=n.new('ShaderNodeGroup');q.node_tree=patch;q.label='原画光色 · '+which;q.width=219
 q.location=(em.location.x-143.,em.location.y-336.)
 for i,s in enumerate((seed,direct,master['轮廓光'],master['窗光浓度'],master['窗光横移'],n['随场景转光'].outputs[0])):g.links.new(s,q.inputs[i])
 m=n.new('ShaderNodeMixRGB');m.label=CONTROL;m.name=CONTROL;m.width=169
 m.location=(em.location.x+119.,em.location.y-35.)
 for i,s in enumerate((master[CONTROL],seed,q.outputs[0])):g.links.new(s,m.inputs[i])
 em.location.x+=348.
 for o in g.nodes:
  if o.type=='GROUP_OUTPUT':o.location.x+=360.
 g.links.new(m.outputs[0],em.inputs[0])
 layout=Graph.__new__(Graph)
 layout.nt=g;layout.nc=n
 layout.arrange(next(k for k in n if k.type=='GROUP_OUTPUT'),258,6)
def compact_hair():
 # One FLOAT_VECTOR attribute feeds three scalar channels. Keep the authoring
 # channels in the source meshes; merge their node reads for the viewport.
 fields=[('发束光照系数',('窗边投影','发顶反射','外层发缘'))]
 for ob in bpy.context.scene.objects:
  if ob.type!='MESH' or ob['分类']!='hair':continue
  me=ob.data
  for name,names in fields:
   a=np.zeros((len(me.vertices),3),'f')
   for k,key in enumerate(names):
    data=np.empty(len(me.vertices),'f')
    me.attributes[key].data.foreach_get('value',data)
    a[:,k]=data
   attr(me,name,a)
 # The static A-pose has no brow-bone turn. Keep the original field on the
 # mesh but use a constant zero in the node tree while the field is identically null.
 g=bpy.data.node_groups['顾安涯 | 分束高光']
 for ob in bpy.context.scene.objects:
  if ob.type=='MESH' and ob['分类']=='hair':
   assert not any(q.vector.length_squared>0 for q in ob.data.attributes['额发角度'].data)
 for n in list(g.nodes):
  if n.type!='ATTRIBUTE' or n.attribute_name!='额发角度':continue
  zero=g.nodes.new('ShaderNodeCombineXYZ')
  zero.name='静态额发转角';zero.label='静态额发转角 · 0'
  for link in list(n.outputs['Vector'].links):g.links.new(zero.outputs[0],link.to_socket)
  g.nodes.remove(n)
 for prefix in ['顾安涯 | ','原画光色 | ']:
  g=bpy.data.node_groups[prefix+'分束高光']
  for name,names in fields:
   source=[n for n in g.nodes if n.type=='ATTRIBUTE' and n.attribute_name in names]
   if not source:continue
   packed=g.nodes.new('ShaderNodeAttribute')
   packed.attribute_name=name;packed.name=name;packed.label=name;packed.hide=True
   xyz=g.nodes.new('ShaderNodeSeparateXYZ')
   xyz.label=' / '.join(names);xyz.hide=True;xyz.width=216
   g.links.new(packed.outputs['Vector'],xyz.inputs[0])
   for n in source:
    used=[(s,l.to_socket) for s in n.outputs for l in list(s.links)]
    for s,t in used:
     assert s.type=='VALUE',s.name
     g.links.new(xyz.outputs[names.index(n.attribute_name)],t)
    g.nodes.remove(n)
  tool=Graph.__new__(Graph);tool.nt=g;tool.nc=g.nodes
  tool.arrange(next(n for n in g.nodes if n.type=='GROUP_OUTPUT'),258,5)
 names=set()
 for prefix in ['顾安涯 | ','原画光色 | ']:
  names.update(n.attribute_name for n in bpy.data.node_groups[prefix+'分束高光'].nodes if n.type=='ATTRIBUTE')
 print('Hair data:',len(names),sorted(names),flush=True)
def build():
 s=bpy.context.scene
 assert hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest()==EXPECTED
 fields();global_master(s)
 for name in ['校服','面部光影','分束高光','抛光牛皮','手足']:attach(name)
 compact_hair()
 s.name='顾安涯 | E · 校服 A-Pose'
 s['工作版本']='E · 校服 A 姿 · 原画光色'
 s['光色切换']='场景属性 > 自定义属性 > 原画光色。0 对应 D 版，1 对应 E 版。'
 s.render.filepath='//我的渲染/顾安涯_E_校服_A-Pose.png'
 text=bpy.data.texts['00  顾安涯 · 阅读我']
 src=text.as_string().replace('   D   /','   E   /').replace('同目录的 D 版','本目录内同一造型的')
 src=src.replace('主文件为校服 A 姿。','场景属性 > 自定义属性 > 原画光色。1 是本版配色，0 是 D 版，可用小数调节。\n主文件为校服 A 姿。')
 text.clear();text.write(src)
 bpy.context.view_layer.update()
 return s
def save():
 s=build()
 out=D.parent/OUTNAME
 if out.exists():raise FileExistsError('在空白工作目录内执行，以保留已有文件。')
 bpy.context.preferences.filepaths.save_version=0
 bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True,relative_remap=False)
 print('SAVED',out,len(bpy.data.images))
if __name__=='__main__':save()
