from pathlib import Path
import bpy,sys,pickle,math,numpy as np
from mathutils import Vector
sys.path.insert(0,str(Path(__file__).resolve().parent))
from paths import *
from scale_gu import *
from shader_gu import *
MAIN='顾安涯_校服_A-Pose.blend'
PORT={'front':('01 正面',(0,0,592),1263,0,0),'right':('02 右侧',(0,19,592),1263,-90,0),'left':('03 左侧',(0,19,592),1263,90,0),'back':('04 背面',(0,0,592),1263,180,0),'hero':('05 左前侧',(0,4,598),1272,31,3),'head':('06 面容',(0,-10,1070),275,0,0),'face':('07 侧颜',(0,-10,1073),269,43,1),'upper':('08 胸像',(0,0,971),465,0,0),'tail':('09 发梢',(0,89,779),375,164,0),'crest':('10 校徽与领口',(21,-24,886),223,23,3),'ring':('11 左手',(277,10,590),127,42,-5),'shoes':('12 鞋袜',(0,0,76),213,33,12)}
def camera_aim(cam,centre,span,az,el,w,h):
 centre=Vector(centre)*K
 r=math.radians(az);e=math.radians(el)
 unit=Vector((math.sin(r)*math.cos(e),-math.cos(r)*math.cos(e),math.sin(e)))
 cam.location=centre+unit*4.
 cam.rotation_euler=(-unit).to_track_quat('-Z','Y').to_euler()
 cam.data.ortho_scale=span*K*max(1.,w/h)
 cam.data.clip_start=.003
 cam.data.clip_end=50.
def environment(s):
 s.unit_settings.system='METRIC'
 s.unit_settings.scale_length=1.;s.unit_settings.length_unit='METERS'
 s.render.engine='CYCLES'
 s.cycles.samples=6;s.cycles.preview_samples=4;s.cycles.use_denoising=False;s.cycles.use_preview_denoising=False
 s.cycles.max_bounces=1;s.cycles.transparent_max_bounces=8
 s.cycles.use_adaptive_sampling=False;s.cycles.filter_width=1.3
 s.render.resolution_percentage=100;s.render.resolution_x=1440;s.render.resolution_y=2048
 s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGB';s.render.image_settings.color_depth='8'
 s.view_settings.view_transform='Standard';s.view_settings.look='None'
 s.view_settings.exposure=0.;s.view_settings.gamma=1.
 world=bpy.data.worlds.new('象牙白 · 背景');world.use_nodes=True;s.world=world
 w=world.node_tree.nodes.get('Background')
 if not w:w=next(n for n in world.node_tree.nodes if n.type=='BACKGROUND')
 w.inputs[0].default_value=(.915,.898,.855,1.)
 w.inputs[1].default_value=1.
 s.render.filepath='//我的渲染/顾安涯.png'
 s.render.film_transparent=False
def attribute(me,name,dat):
 V=np.asarray(dat).ndim==2
 attr=me.attributes.new(name,'FLOAT_VECTOR' if V else 'FLOAT','POINT')
 attr.data.foreach_set('vector' if V else 'value',np.ascontiguousarray(dat,dtype=np.float32).ravel())
def regions(ob,a):
 # Fixed masks for artist selection, independent of any future rig.
 v,q=a['v'],a['q'];x,y,z=v.T
 typ=a['mat'];nv=len(v)
 def add(name,mask):
  ids=np.asarray(mask)
  if ids.dtype==bool:ids=np.flatnonzero(ids)
  assert len(ids)>0 and ids.min()>=0 and ids.max()<nv
  ob.vertex_groups.new(name=name).add(np.unique(ids).tolist(),1.,'REPLACE')
 if typ=='hair' and a.get('kind')=='inner':
  add('前发际',y<-38.)
  add('头顶',z>1142.)
  add('后发际',(y>12.)&(z<1092.))
 elif typ=='hair':
  g=a['flowfield'][:,1]
  add('发根',g>=.86)
  add('中段',(g>.24)&(g<.86))
  add('发梢',g<=.24)
  ob['分束高模对应']=int(a.get('high_id',-1))
 elif typ=='face':
  add('颈部',z<995.)
  add('口周',(np.abs(x)<18)&(z>1006)&(z<1027)&(y<0))
  for s,start,end in a['eyeids']:
   label='左' if s==1 else '右'
   add(label+'眼白',np.unique(q[start:end]))
   add(label+'耳附近',(x*s>55.)&(y>-20.)&(y<31.)&(z<1078.)&(z>1016.))
 elif typ=='hands':
  for name,ids in a.get('digitGroups',{}).items():add(name,ids)
 elif typ=='legs':
  for s,label in [(1,'左'),(-1,'右')]:
   add(label+'短袜',(x*s>0.)&(z<165.35))
   add(label+'腿',(x*s>0.)&(z>=165.35)&(z<=556.))
 elif typ=='coat':
  add('后开衩',(y>54.)&(np.abs(x)<24.)&(z<728.))
  add('领口',(np.abs(x)<46.)&(z>931.))
  for s,label in [(1,'左'),(-1,'右')]:
   add(label+'袖口',(x*s>186.)&(z<728.))
   add(label+'衣袋附近',(x*s>42.)&(x*s<98.)&(z<755.)&(z>691.)&(y<0.))
 elif typ=='skirt':
  gids=np.arange(nv);W=a['count']*a['per']
  add('裙腰',z>685.);add('裙摆折边',(gids<W)|(gids>=23*W))
  for n in range(a['count']):
   add('褶 %02d'%(n+1),gids%W//a['per']==n)
 if ob.vertex_groups:ob.vertex_groups.active_index=0
def put(k,a,col):
 v,q=a['v'],a['q']
 me=bpy.data.meshes.new(k+' · 四边面')
 me.from_pydata((v*K).tolist(),[],q.tolist());me.update()
 assert len(me.polygons)==len(q)
 assert not me.validate(verbose=False),k
 ob=bpy.data.objects.new(k,me);col.objects.link(ob)
 typ=a['mat']
 me.materials.append(get_mat(typ,a['atlas']))
 if 'slot' in a:
  me.materials.append(get_mat('sclera',a['atlas']))
  me.polygons.foreach_set('material_index',a['slot'].astype(np.int32))
 me.polygons.foreach_set('use_smooth',np.ones(len(q),bool))
 for name,val in a['uvs'].items():
  lay=me.uv_layers.new(name=name,do_init=False)
  lay.data.foreach_set('uv',np.ascontiguousarray(val,dtype=np.float32).ravel())
 me.uv_layers.active_index=0;me.uv_layers[0].active_render=True
 edge=np.zeros((len(me.edges),2),'i');me.edges.foreach_get('vertices',edge.ravel())
 ids=np.sort(a['seam'],axis=1)@np.array([len(v),1],np.int64)
 mask=np.isin(np.sort(edge,axis=1)@np.array([len(v),1],np.int64),ids)
 me.edges.foreach_set('use_seam',mask)
 attribute(me,'接触遮蔽',a['ao'][:,0]);attribute(me,'窗边投影',a['ao'][:,1])
 attribute(me,'柔化法线',a['shadeNormal'])
 ob['底色图']=a['atlas']+'.png'
 if typ in ['coat','skirt','pocket','hair','hands','legs','face']:
  x,y,z=v.T
  # The cut of the key through the skirt follows the diagonal in the character design.
  # Longitudinal values are determined in model space, and need no extra UV.
  if typ=='skirt':w=x-.862*(z-527.)-.25*(y+70.)-3.3
  elif typ in ['coat','pocket']:w=x-.78*(z-660.)-.32*(y+53.)-85.7
  elif typ=='hair':w=x-.43*(z-952.)-.29*(y+32.)+7.
  else:w=-z+463.+.59*x-.73*(y+34.)
  attribute(me,'窗光切面',.5+w/550.)
  if typ in ['coat','skirt','pocket']:
   rear=np.clip((y-6)/41.,0.,1.)*(.58+.42*np.clip((z-662.)/225.,0.,1.))
   attribute(me,'背光反射',rear)
   attribute(me,'裙料',np.full(len(v),float(typ=='skirt')))
   attribute(me,'领口',np.clip((z-792.)/98.,0.,1.)*np.clip((128.-abs(x))/54.,0.,1.))
 if typ=='face':
  y=v[:,1];z=v[:,2];x=v[:,0]
  def ramp(t,x0,x1):
   t=np.clip((t-x0)/(x1-x0),0.,1.);return t*t*(3-2*t)
  attribute(me,'脸部权重',ramp(y,9,-25)*ramp(z,986,1009)*ramp(z,1160,1125))
  ob['面部说明']='头颈连成一体。材质槽 2 是眼白。Face_SDF UV 对应 I_面部光影。'
 if typ=='hair':
  attribute(me,'发束切线',a['tan'])
  # Vary the rear reflection by the large underlying mass, with small interruptions per lock.
  if a.get('kind') in ['fall','tip','wisp','thread','inner']:
   u=np.abs(x)
   wave=13*np.cos(.035*x-.2)+4.6*np.sin(x*.071)
   center=888.+wave+.22*x
   arc=np.exp(-((z-center)/72.)**2)*np.clip((y-25)/48.,0.,1.)
   turn=np.exp(-((z-716.+.11*x)/59.)**2)
   darken=np.clip((950.-z)/70.,0.,1.)
   light=arc+.51*turn
   # Skylight across broad locks, a blue-green bounce on the left and a plum rim on the right.
   sky=np.clip((u-82.)/62.,0.,1.)*darken
   if a.get('kind')=='inner':light*=.09;sky*=.07
   if a.get('kind') in ['tip','thread','wisp']:sky*=1.19;light*=1.16
   sky*=.53+.4*turn+.29*np.exp(-((z-775.)/143.)**2)
   attribute(me,'后发反光',np.c_[light,sky*(x<0),sky*(x>0)])
  else:attribute(me,'后发反光',np.zeros_like(v))
  ob['分区']=a['zone']
  if a.get('native') or a.get('guide'):
   ob['另附曲线引导']='顾安涯_发束引导.hairmesh / '+k
   ob['发束横向段数']=int(a['cols'])
   ob['发束纵向段数']=int(a['rows'])-1
  else:ob['内层说明']='仅包覆头皮。枕下和耳后长束在内层长发集合。'
  ob['UV说明']='UVMap 独占颜色区。' + ('矩形 沿发流，V 从根部 1 到尖端 0。' if a.get('native') or a.get('guide') else '发底仅使用主 UV。')
 regions(ob,a)
 ob['分类']=typ
 me.update()
 return ob
def setup_views(s):
 for screen in bpy.data.screens:
  for area in screen.areas:
   if area.type!='VIEW_3D':continue
   sp=area.spaces.active
   rv=sp.region_3d;rv.view_distance=2.63;rv.view_location=(0,.02,.836)
   rv.view_rotation=Vector((0,1,0)).to_track_quat('-Z','Y')
   rv.view_perspective='ORTHO';sp.lens=51
   sp.clip_start=.001;sp.clip_end=100
   sp.shading.type='SOLID';sp.shading.color_type='TEXTURE';sp.shading.light='FLAT'
   sp.shading.show_object_outline=False;sp.shading.show_specular_highlight=False
   sp.shading.background_type='VIEWPORT';sp.shading.background_color=(.17,.18,.18)
   sp.overlay.show_floor=False;sp.overlay.show_extras=False
   sp.overlay.show_axis_x=False;sp.overlay.show_axis_y=False;sp.overlay.show_cursor=False
   sp.overlay.show_ortho_grid=False;sp.overlay.show_relationship_lines=False
   sp.overlay.show_text=False;sp.overlay.show_outline_selected=True
def build(dest):
 bpy.ops.wm.read_factory_settings(use_empty=True)
 s=bpy.context.scene
 s.name='顾安涯 | 基础校服'
 environment(s)
 C={}
 def coll(name,parent,sfx):
  c=bpy.data.collections.new(name);parent.children.link(c);c.color_tag='COLOR_0'+str(sfx);C[name]=c;return c
 root=coll('顾安涯  |  校服 · A 姿势',s.collection,4)
 skin=coll('01 头颈与四肢',root,2)
 spirit=coll('02 眼眉与表情线',root,6)
 hair=coll('03 头发',root,4)
 zones=['内层','刘海','鬓发','长鬓发','后发','内层长发','外发','发尾细缕']
 dic={name:coll('03.'+str(i+1).zfill(2)+' '+name,hair,4 if name!='发尾细缕' else 3) for i,name in enumerate(zones)}
 clothes=coll('04 校服与鞋袜',root,5)
 trim=coll('05 扣饰、徽章与戒指',root,3)
 camcoll=coll('06 观察相机',s.collection,7)
 with open(TMP/'final.pkl','rb') as fp:m=pickle.load(fp)
 for k,a in sorted(m.items()):
  mat=a['mat'];c=skin if mat in ['face','legs','hands'] else spirit if a['atlas'][0]=='B' else dic[a['zone']] if mat=='hair' else trim if mat in ['silver','brass','porcelain','crest'] else clothes
  put(k,a,c)
 for key,(name,centre,span,az,el) in PORT.items():
  data=bpy.data.cameras.new(name);data.type='ORTHO';data.display_size=.1
  ob=bpy.data.objects.new('取景 · '+name,data);camcoll.objects.link(ob)
  camera_aim(ob,centre,span,az,el,s.render.resolution_x,s.render.resolution_y)
  ob['取景代号']=key
  if key=='front':s.camera=ob
 s['高度参考']='约 1.65 m，仅作拼装标尺'
 s['方向']='正面为 -Y，+X 为角色左手。'
 s['说明']='材质预览或 F12 可看完整分色。选中相机后 Ctrl + 数字键 0 切换。'
 note=bpy.data.texts.new('00  顾安涯 · 阅读我')
 note.write('顾安涯   /   基础校服   /   静态可编辑网格\n\n'+
  '首次打开为平涂贴图视图。按 F12 查看卡通分色，或者用 Z 切到材质预览。\n'+
  '校服领口与内搭沿用一体表面。头颈相连，虹膜、眉、眼线、唇线单独可选。\n'+
  '发束在集合 03，用小键盘 / 单独查看所选发束。UVMap 用于底色，矩形 用于顺发笔触。\n'+
  'Shader Editor 内进入材质组，继续进入「全身共用光向」可统一调光和窗光浓度。\n'+
  '所有贴图已内嵌，外部 PNG 位于贴图子目录。主工程不需要安装插件。\n'+
  '曲线修改请另开空场景导入同目录的 .hairmesh，保留主工程作为造型与着色基准。\n'+
  '每束从根到尖为独立网格。「分束高模对应」编号与参考工程的分组相同。发根、中段、发梢及贴头发底均有选择组。它们没有绑定骨骼。\n'+
  '当前没有骨骼、表情形态键与动态物理。详情见目录中的说明。')
 bpy.context.view_layer.update()
 for ob in camcoll.objects:ob.hide_set(True)
 bpy.context.view_layer.objects.active=bpy.data.objects['01 头型与颈部']
 setup_views(s)
 bpy.context.preferences.filepaths.save_version=0
 bpy.ops.wm.save_as_mainfile(filepath=str(dest),compress=True,relative_remap=False)
 print('SAVED',dest,len(m),'meshes,',len(IMAGES),'textures')
if __name__=='__main__':
 where=TEMP/'draft.blend' if '--draft' in sys.argv else DEST/MAIN
 build(where)
