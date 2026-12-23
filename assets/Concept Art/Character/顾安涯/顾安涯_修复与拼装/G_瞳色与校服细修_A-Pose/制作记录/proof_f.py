"""Render read-only proofs from the saved project with its actual cameras, nodes and images.
All visibility and render changes here live only in this unsaved process."""
import sys,os,hashlib
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from render_gu import *
from mathutils import Matrix
PRE=PIC/'细节'
ROT=PIC/'转面'
LOCK=PIC/'发束'
def mkdirs():
 for p in [PRE,ROT,LOCK]:p.mkdir(parents=True,exist_ok=True)
def pict(s,path,w,h,c,samples=10):
 s.render.image_settings.file_format='PNG'
 render(s,path,(w,h),c,samples)
def details(s):
 for key,(name,centre,span,az,el) in PORT.items():
  c=centre,span,az,el
  if key=='front':dim=(1882,3344)
  elif key in ['right','left','back','hero']:dim=(1456,2526)
  elif key in ['head','face','upper']:dim=(1560,1692)
  elif key=='shoes':dim=(1570,1050)
  else:dim=(1560,1420)
  if key=='left' or key=='right':c=(0,48,592),1263,az,el
  if key=='crest':c=(18,-18,884),247,az,el
  pict(s,PRE/(name+'.png'),*dim,c,16)
 pict(s,PRE/'13 背发.png',1540,1880,((0,75,877),666,180,0),10)
 pict(s,PRE/'14 发顶.png',1510,1450,((0,7,1125),250,16,49),9)
 pict(s,PRE/'15 后侧.png',1580,2110,((0,62,798),910,132,2),9)
 pict(s,PRE/'16 胸前发束.png',1490,1470,((0,-11,883),296,0,0),9)
 pict(s,PRE/'17 背面与侧袋.png',1610,1448,((0,11,808),433,157,4),9)
 pict(s,PRE/'18 发梢斜后.png',1610,1450,((0,103,705),336,134,1),14)
 pict(s,PRE/'19 额发与耳前.png',1600,1456,((0,-20,1062),215,-28,7),16)
 pict(s,PRE/'20 肩后.png',1560,1505,((0,45,905),380,121,7),14)
 pict(s,PRE/'21 袖山与肘褶.png',1190,1630,((149,0,807),324,9,2),14)
 pict(s,PRE/'22 裙摆.png',1540,1452,((0,0,587),347,0,-1),14)
 pict(s,PRE/'23 膝盖与袜口.png',1200,1675,((0,0,269),458,1,0),14)
 pict(s,PRE/'24 鞋跟.png',1580,1152,((0,2,71),221,141,15),14)
 pict(s,PRE/'25 完整侧脸.png',1480,1590,((0,0,1062),299,90,1),16)
def multiview(s,destination,angles,w,h,height,spacing,aim,samples=9,correction=None):
 # A true ortho lineup, with a shared lens and object-space lighting model.
 master=next(n for n in bpy.data.node_groups if '总控' in n.name)
 src=master.nodes['世界光向'].outputs[0]
 prior=src.default_value
 src.default_value=0.
 start=[o for o in s.objects if o.type=='MESH' and not o.hide_render]
 keep=[o.matrix_world.copy() for o in start];extras=[]
 for ix,az in enumerate(angles):
  offset=Vector(((ix-(len(angles)-1)*.5)*spacing,0,0))
  mat=Matrix.Translation(offset*K)@Matrix.Rotation(math.radians(-az),4,'Z')
  if correction:mat=mat@Matrix.Translation(Vector(correction[ix])*(-K))
  for ob,M in zip(start,keep):
   u=ob if ix==0 else ob.copy()
   if ix:
    s.collection.objects.link(u);extras.append(u)
   u.matrix_world=mat@M
 bpy.context.view_layer.update()
 pict(s,destination,w,h,((0.,0.,aim),height,0,0),samples)
 src.default_value=prior
 for ob,M in zip(start,keep):ob.matrix_world=M
 for item in extras:bpy.data.objects.remove(item,do_unlink=True)
 bpy.context.view_layer.update()
def grouped(s,hi):
 start=[o for o in s.objects if o.type=='MESH' and o.get('分类')=='hair']
 for o in s.objects:
  if o.type=='MESH':o.hide_render=o not in start
 multi=[(0,0,0),(0,62,0),(0,0,0)]
 dim=(3110,1610) if hi else (1280,648)
 multiview(s,LOCK/'01 发色与外形.png',[180,127,0],*dim,675,398,875,9 if hi else 4,correction=multi)
 # Individual hair silhouettes with original normals, smooth shading and a per-object base colour.
 pal=['536A84','B88A67','829375','7C6276','96BFC1','A3A2CA','C97759','B79DA0','66958E','AB925B','748DA3','CAB895','9C6667']
 mats={}
 for n,hexcolor in enumerate(pal+['3B4A4B']):
  c=[((int(hexcolor[j:j+2],16)/255.+.055)/1.055)**2.4 for j in [0,2,4]]
  newmat=bpy.data.materials.new('检查用分色 '+str(n));nt=newmat.node_tree if newmat.use_nodes else None
  if nt is None:newmat.use_nodes=True;nt=newmat.node_tree
  T=Graph(nt);out=T.add('OutputMaterial')
  inward=T.add('NewGeometry');N=inward.outputs['Normal'];V=inward.outputs['Incoming']
  light=T.fac(T.vec('DOT_PRODUCT',N,(-.43,-.55,.715)),-.57,.95)
  rim=T.fac(T.vec('DOT_PRODUCT',N,V),.125,.82)
  intensity=T.plus(.23,T.plus(T.mul(light,.65),T.mul(rim,.41)))
  em=T.add('Emission');T.wire(em,tuple(c)+(1.,),intensity)
  T.set(out.inputs[0],em.outputs[0]);mats[n]=newmat
 for i,o in enumerate(sorted(start,key=lambda o:o.name)):
  o.data.materials[0]=mats[len(pal) if o.name.startswith('20 ') else (i*8+2)%len(pal)]
 multiview(s,LOCK/'02 发束分色.png',[180,127,0],*dim,675,398,875,8 if hi else 3,correction=multi)
 multiview(s,LOCK/'03 发尾分色.png',[180,134,0],3220 if hi else 1430,950 if hi else 420,335,375,700,9 if hi else 4,correction=[(0,0,0),(0,95,0),(0,0,0)])
 for i,az in enumerate([0,90,180,270]):
  pict(s,LOCK/('分色_'+str(az)+'.png'),986,1518,((0,62,875),675,az,0),6)
def turn(s,keys):
 settings={'全身':((0,44,592),1263,0,(770,1250)),'面部':((0,0,1074),279,0,(995,990)),'头发':((0,62,875),675,0,(800,1100))}
 for k in keys:
  a,span,el,dim=settings[k]
  for ob in s.objects:
   if ob.type=='MESH':ob.hide_render=(k=='头发' and ob['分类']!='hair')
  d=ROT/k;d.mkdir(exist_ok=True)
  s.render.image_settings.file_format='WEBP';s.render.image_settings.quality=93
  for deg in range(0,360,5):
   render(s,d/('%03d.webp'%deg),dim,(a,span,deg,el),9)
 for ob in s.objects:
  if ob.type=='MESH':ob.hide_render=False
def uniforms(s,hi):
 for o in s.objects:
  if o.type=='MESH':o.hide_render=(o['分类'] not in ['coat','skirt','ivory','brass','porcelain','crest','pocket'])
 for name,angle in [('前面',0),('后面',180),('衣侧',121)]:
  pict(s,PRE/('校服'+name+'.png'),1700 if hi else 683,1540 if hi else 620,((0,0,732),575,angle,0),10 if hi else 4)
 for o in s.objects:
  if o.type=='MESH':o.hide_render=False
def main():
 global PIC,PRE,ROT,LOCK
 flags=sys.argv[sys.argv.index('--')+1:];s=stage()
 if 'before' in flags:
  PIC=PIC/'上版';PRE=PIC/'细节';ROT=PIC/'转面';LOCK=PIC/'发束'
 mkdirs()
 hi='test' not in flags
 if hi:assert Path(bpy.data.filepath).name=='顾安涯_F_校服_A-Pose.blend' and s['原画光色']==1.
 if 'details' in flags:details(s)
 if 'suit' in flags:uniforms(s,hi)
 if 'line' in flags:
  multiview(s,PIC/'顾安涯_三视图.png',[0,90,180],3360 if hi else 1380,2020 if hi else 830,1263,647,592,11 if hi else 4,correction=[(0,0,0),(0,52,0),(0,0,0)])
 if 'turn' in flags:turn(s,['全身','面部','头发'])
 elif 'angles' in flags:turn(s,flags[flags.index('angles')+1:])
 if 'groups' in flags:grouped(s,hi)
if __name__=='__main__':main()