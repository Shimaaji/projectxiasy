from pathlib import Path
import os,bpy,sys,pickle,math,numpy as np
from mathutils import Vector
sys.path.insert(0,str(Path(__file__).resolve().parent))
from paths import *
from scale_gu import *
from shader_gu import *
from ink_b import outlines
MAIN='顾安涯_D_校服_A-Pose.blend'
PORT={'front':('01 正面',(0,0,793.35/1.338),1672/1.338,0,0),'right':('02 右侧',(0,19,592),1263,-90,0),'left':('03 左侧',(0,19,592),1263,90,0),'back':('04 背面',(0,0,592),1263,180,0),'hero':('05 左前侧',(0,4,598),1272,31,3),'head':('06 面容',(0,-10,1070),275,0,0),'face':('07 侧颜',(0,-10,1073),269,43,1),'upper':('08 胸像',(0,0,971),465,0,0),'tail':('09 发梢',(0,121,697),336,164,0),'crest':('10 校徽与领口',(21,-24,899),236,23,3),'ring':('11 左手',(274,0,599),164,33,-4),'shoes':('12 鞋袜',(0,0,76),213,33,12)}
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
 s.cycles.samples=16;s.cycles.preview_samples=4;s.cycles.use_denoising=False;s.cycles.use_preview_denoising=False
 s.cycles.max_bounces=1;s.cycles.transparent_max_bounces=8
 s.cycles.use_adaptive_sampling=False;s.cycles.filter_width=1.3
 s.render.resolution_percentage=100;s.render.resolution_x=1882;s.render.resolution_y=3344
 s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGB';s.render.image_settings.color_depth='8'
 s.view_settings.view_transform='Standard';s.view_settings.look='None'
 s.view_settings.exposure=0.;s.view_settings.gamma=1.
 world=bpy.data.worlds.new('象牙白 · 背景');world.use_nodes=True;s.world=world
 w=world.node_tree.nodes.get('Background')
 if not w:w=next(n for n in world.node_tree.nodes if n.type=='BACKGROUND')
 w.inputs[0].default_value=(.915,.898,.855,1.)
 w.inputs[1].default_value=1.
 s.render.filepath='//我的渲染/顾安涯_D_校服_A-Pose.png'
 s.render.film_transparent=False
def attribute(me,name,dat):
 V=np.asarray(dat).ndim==2
 attr=me.attributes.new(name,'FLOAT_VECTOR' if V else 'FLOAT','POINT')
 attr.data.foreach_set('vector' if V else 'value',np.ascontiguousarray(dat,dtype=np.float32).ravel())
def regions(ob,a):
 # Fixed masks for artist selection, independent of any future rig.
 v,q=a.get('rest',a['v']),a['q'];x,y,z=v.T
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
  add('颈部',(z<1006.)&(y>-15.))
  add('口周',(np.abs(x)<18)&(z>1006)&(z<1027)&(y<0))
  for s,start,end in a['eyeids']:
   label='左' if s==1 else '右'
   add(label+'眼白',np.unique(q[start:end]))
   add(label+'耳附近',(x*s>55.)&(y>-20.)&(y<31.)&(z<1078.)&(z>1016.))
 elif typ=='hands':
  for name,ids in a.get('digitGroups',{}).items():add(name,ids)
 elif typ=='legs':
  for s,label in [(1,'左'),(-1,'右')]:
   add(label+'短袜',(x*s>0.)&(a['pigment'][:,2]<165.35))
   add(label+'腿',(x*s>0.)&(a['pigment'][:,2]>=165.35)&(z<=556.))
 elif typ=='coat':
  add('后开衩',(y>54.)&(np.abs(x)<24.)&(z<728.))
  add('领口',(np.abs(x)<46.)&(z>931.))
  for sg,lab in [(1,'左'),(-1,'右')]:
   add(lab+'领尖',(x*sg>6.)&(x*sg<33.)&(z>938.)&(z<986.)&(y<2.))
  add('两侧腰省',(np.abs(x)>36.)&(np.abs(x)<83.)&(z>752.)&(z<837.))
  u=(abs(x)-240)*.48-(z-651)*.877
  h=(abs(x)-240)*.877+(z-651)*.48
  add('肘褶',(u>-217)&(u<-117)&(np.abs(h+7)<32)&(abs(x)>95))
  add('袖山',(u>-314)&(u<-217)&(np.abs(h+7)<32)&(abs(x)>86))
  add('前襟',(z<826)&(abs(x)<25.)&(y<-12))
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
 rest=a.get('rest',v)
 ob['底色图']=a['atlas']+'.png'
 if typ in ['coat','skirt','pocket','hair','hands','legs','face']:
  x,y,z=v.T
  # The cut of the key through the skirt follows the diagonal in the character design.
  # Longitudinal values are determined in model space, and need no extra UV.
  if typ=='skirt':w=x-.98*(z-527.)-.108*(y+72.)+17.72
  elif typ in ['coat','pocket']:w=x-.558*(z-660.)-.165*(y+62.)-42.65
  elif typ=='hair':w=x-.43*(z-952.)-.29*(y+32.)+7.
  else:w=-z+463.+.59*x-.73*(y+34.)
  if typ in ['coat','pocket']:
   sleeve=np.clip((abs(x)-107.)/36.,0.,1.)
   rear_chest=np.clip((y-1.)/60.,0.,1.)
   w=w-(sleeve*200.+rear_chest*57.)
  attribute(me,'窗光切面',.5+w/550.)
  if typ in ['coat','skirt','pocket']:
   rear=np.clip((y-6)/41.,0.,1.)*(.58+.42*np.clip((z-662.)/225.,0.,1.))
   attribute(me,'背光反射',rear)
   xx=np.abs(x)
   flank=np.clip((np.abs(x)-44.)/36.,0.,1.)*np.clip((128.-np.abs(x))/32.,0.,1.)
   cap=np.exp(-((z-955.+.28*(xx-83.))/22.4)**2)*np.clip((xx-53.)/39.,0.,1.)
   waist=np.clip((870.-z)/92.,0.,1.)*np.exp(-((z-784.)/66.)**2)
   sleeve=np.clip((xx-103.)/25.,0.,1.)*np.exp(-((z-829.)/123.)**2)
   warm=(cap*1.07+flank*waist*.124+sleeve*.164)*(x>0)
   cold=(cap*.99+flank*waist*.96+sleeve*.33)*(x<0)
   attribute(me,'布边反光',np.c_[warm,cold,waist*flank*(x>0)])
   attribute(me,'裙料',np.full(len(v),float(typ=='skirt')))
   attribute(me,'领口',np.clip((z-792.)/98.,0.,1.)*np.clip((128.-abs(x))/54.,0.,1.))
 if typ in ['loafer','heel','strap']:
  rid=np.arange(len(v))//(43 if typ=='strap' else 96)
  if typ=='loafer':polish=np.clip((rid-10)/4,0,1)*np.clip((42.-rid)/6,0,1)
  elif typ=='strap':polish=np.clip(rid/4,0.,1.)*np.clip((16.-rid)/4.,0.,1.)*.78
  else:polish=np.ones(len(v))*.028
  attribute(me,'皮革区',polish)
 if typ in ['hands','legs']:
  attribute(me,'袜子',np.clip((166.2-a.get('pigment',rest)[:,2])/2.1,0,1))
  attribute(me,'手部',np.full(len(v),float(typ=='hands')))
 if typ=='coat':
  attribute(me,'衣袖转角',a.get('coatAngle',np.zeros_like(v)))
  x,y,z=a['paintRest'].T;X=abs(x-.37)
  h=np.interp(X,[0,4,10,16,22,26,33],[905.,909.1,916.3,925.3,936.4,944.1,958])
  w=np.clip((z-h+5.1)*.16,0,1)*np.clip((34.8-X)*.27,0,1)*np.clip((27.-y)*.063,0,1)
  w=np.maximum(w,np.clip((34.8-np.hypot(x-.35,y-16))*.19,0,1)*np.clip((z-959)*.09,0,1))
  attribute(me,'衬衫布面',w)
 if typ=='face':
  x,y,z=rest.T
  def ramp(t,x0,x1):
   t=np.clip((t-x0)/(x1-x0),0.,1.);return t*t*(3-2*t)
  attribute(me,'脸部权重',ramp(y,9,-25)*ramp(z,986,1009)*ramp(z,1160,1125))
  neck=ramp(y,-31,-8)*ramp(z,1034,1009)
  jaw=(z-987.6-.61*x-.056*(y-12))/38.
  low=np.interp(abs(x),[0,3,7,12,17,22,28,33,39,42,46,51,56],[997.35,998.31,1000.36,1002.91,1005.81,1008.8,1012.82,1016.76,1023.11,1027.67,1035.09,1047.77,1063.2])
  cheek=ramp(z-low,5.4,.8)*ramp(z-low,-2,0)*ramp(y,8,-21)*ramp(abs(x),51,38)
  attribute(me,'下颌转折',np.c_[neck,jaw,cheek])
  attribute(me,'颈侧',1.22*x/38.)
  ob['面部说明']='头颈连成一体。材质槽 2 是眼白。Face_SDF UV 对应 I_面部光影。'
 if typ=='hair':
  attribute(me,'发束切线',a['tan'])
  h=(a.get('browRest',rest)-[0.,10.,695.])/.49
  attribute(me,'额发角度',np.broadcast_to(a.get('headView',np.zeros(3)),v.shape))
  X,Y,Z=h.T
  attribute(me,'发际坐标',h)
  def smooth(v,s,t):
   f=np.clip((v-s)/(t-s),0.,1.);return (3.-2.*f)*f*f
  # Edge combinations on the crown and temples are continuous across clumps.
  r=np.hypot(X,(Y-.2)*.86)
  side0=smooth(abs(X),64,168)*smooth(Z,255,680)*smooth(Z,996,913)
  top=smooth(Z,908,992)*np.exp(-((X+14)/133)**2)
  cool=smooth(-X,38,157)*side0+.656*top*smooth(-X,-26,128)
  gold=smooth(X,57,166)*side0*smooth(Z,463,954)
  mauve=smooth(X,62,171)*side0*.64+top*smooth(X,-45.,102)*.91
  if a['kind']=='inner':cool*=.4;gold*=.33;mauve*=.38
  attribute(me,'发缘颜色权重',np.c_[cool,gold,mauve])
  # One envelope per broad mass limits edge colour on the small internal ridges.
  crown=(np.clip((z-1021.)/88.,0.,1.))
  radial=np.c_[x*1.13,(y-12.-np.clip((987.-z)*.44,0.,152.)),np.maximum(0.,z-1084.)*.87+crown*2.]
  env=radial / np.maximum(np.linalg.norm(radial,axis=-1,keepdims=True),.001)
  attribute(me,'发幕外向',env)
  band=np.clip((z-933.)/80.,0.,1.)*.58+np.clip((z-1093.)/73.,0.,1.)*.42
  if a['kind']=='inner':band*=.21
  attribute(me,'发顶反射',band)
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
   ob['另附曲线引导']='顾安涯_D_发束引导.hairmesh / '+k
   ob['发束横向段数']=int(a['cols'])
   ob['发束纵向段数']=int(a['rows'])-1
  else:ob['内层说明']='仅包覆头皮。枕下和耳后长束在内层长发集合。'
  ob['UV说明']='UVMap 独占颜色区。' + ('矩形 沿发流，V 从根部 1 到尖端 0。' if a.get('native') or a.get('guide') else '发底仅使用主 UV。')
 regions(ob,a)
 if 'drape' in a:
  me.normals_split_custom_set_from_vertices(a['drape'].tolist())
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
   if screen.name.startswith('Layout'):
    sp.shading.type='MATERIAL'
    sp.shading.use_scene_world=True
    sp.shading.use_scene_lights=False
    sp.shading.studiolight_background_alpha=1.
    sp.shading.show_object_outline=False
def build(dest):
 bpy.ops.wm.read_factory_settings(use_empty=True)
 s=bpy.context.scene
 s.name='顾安涯 | D · 校服 A-Pose'
 environment(s)
 outlines(s)
 C={}
 def coll(name,parent,sfx):
  c=bpy.data.collections.new(name);parent.children.link(c);c.color_tag='COLOR_0'+str(sfx);C[name]=c;return c
 root=coll('顾安涯  |  校服 · '+'A 姿势',s.collection,4)
 skin=coll('01 头颈与四肢',root,2)
 spirit=coll('02 眼眉与表情线',root,6)
 hair=coll('03 头发',root,4)
 zones=['内层','刘海','鬓发','长鬓发','后发','内层长发','外发','发尾细缕']
 dic={name:coll('03.'+str(i+1).zfill(2)+' '+name,hair,4 if name!='发尾细缕' else 3) for i,name in enumerate(zones)}
 clothes=coll('04 校服与鞋袜',root,5)
 trim=coll('05 扣饰、徽章与戒指',root,3)
 camcoll=coll('06 观察相机',s.collection,7)
 with open(TMP/(os.environ.get('GU_BUILD','styled')+'.pkl'),'rb') as fp:m=pickle.load(fp)
 for k,a in sorted(m.items()):
  mat=a['mat'];c=skin if mat in ['face','legs','hands'] else spirit if a['atlas'][0]=='B' else dic[a['zone']] if mat=='hair' else trim if mat in ['silver','brass','porcelain','crest'] else clothes
  put(k,a,c)
 for key,(name,centre,span,az,el) in PORT.items():
  data=bpy.data.cameras.new(name);data.type='ORTHO';data.display_size=.1
  ob=bpy.data.objects.new('取景 · '+name,data);camcoll.objects.link(ob)
  camera_aim(ob,centre,span,az,el,s.render.resolution_x,s.render.resolution_y)
  ob['取景代号']=key
  if key=='front':
   s.camera=ob
   plate=PIC/'原画参考'/'顾安涯_全身A-Pose_正面.png'
   ref=bpy.data.images.load(str(plate));ref.name='参考 · 正面设定图'
   ref.pack();ref.filepath='//对照/原画参考/'+plate.name
   layer=data.background_images.new();layer.image=ref
   layer.frame_method='FIT';layer.display_depth='FRONT';layer.show_on_foreground=True
   layer.alpha=.46;layer.show_background_image=True
   data.show_background_images=False
   ob['对照']='相机属性 > 背景图像。只影响视口。'
 s['高度参考']='A 姿约 1.65 m，仅作拼装标尺'
 s['工作版本']='D · '+'设定对照 · A 姿校服'
 s['角色']='顾安涯'
 s['状态']='无绑定，静态四边面'
 s['方向']='正面为 -Y，+X 为角色左手。'
 s['说明']='材质预览或 F12 可看完整分色。选中相机后 Ctrl + 数字键 0 切换。'
 note=bpy.data.texts.new('00  顾安涯 · 阅读我')
 note.write('顾安涯   /   D   /   基础校服   /   '+'A 姿编辑母版'+'\n\n'+
 '主文件为校服 A 姿。先用布局工作区看正面，再到建模工作区编辑分件。\n'+
 '按数字键盘 0 可进入与全身设定图对齐的正面相机。相机数据属性中打开背景图像可以半透明叠对。\n'+
 '设定图仅供核对，F12 不会渲染参考图片。改相机时可先关闭背景图像。\n'+
 '布局工作区默认材质预览。首次打开需要编译材质，用 F12 看完整画面和描边。\n'+
 '相机位于 06 观察相机。需要切换时在大纲视图选中相机，按 Ctrl 加数字键盘 0。\n'+
 '合成器中的「顾安涯 · 分色描边」可以关闭。深度预设适用于本文件的相机距离。\n'+
 '着色器编辑器里，先进入分色节点组，再进入「全身共用光向」。可改主光、窗光、眉线透色与明暗切面。\n'+
 '世界光向为 1 时移动模型会改变受光面。调为 0 可固定到物体坐标。材质使用自发光分色，普通场景灯不直接参与。\n'+
 '正面和背面光向会改变肤色。颈侧投影和刘海投影跟随主光，窗格图案和背发反光是造型化处理。\n'+
 '校服领子、马甲与西装保持共同表面。选择组提供袖山、肘褶、腰省、前襟、十八道裙褶、五指等分区。\n'+
 '发束在集合 03。UVMap 使用独占颜色区，矩形 用于顺发笔触。同目录的 D 版 .hairmesh 是曲线引导。\n'+
 '贴图都已打包。手、脚、衣褶和脸部调整已固定，无骨架、动作与物理。角色没有独立的整套服下身体。\n')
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
