"""Line up every F / G pair by identical camera parameters. No external browser resources."""
from paths import *
from proof_list import *
from angle_list import VIEWS
from PIL import Image
from collections import Counter
TITLE='顾安涯_G_转面与对照.html'
def build(draft=False):
 def url(path):
  if not draft:assert path.is_file() and path.stat().st_size>100,path
  return path.relative_to(DEST).as_posix()
 def new(i):return PIC/'细节'/(stem(i)+'.png')
 def prev(i):return PIC/'上版'/(stem(i)+'.png')
 def label(i):return VIEWS_G[i-1][1]
 def entry(i):
  if not draft:
   with Image.open(new(i)) as g,Image.open(prev(i)) as f:assert g.size==f.size
  return dict(name=label(i),index=i,left=url(prev(i)),right=url(new(i)))
 comp={
 '面容':[9,6,7,8,11,12,13,14,15],
 '发色':[19,20,21,16,22,58,59],
 '鞋袜':[47,49,51,48,50,52,54,55,56,46],
 '袖扣':[37,38,39,40,41,42],
 '校服':[24,25,26,27,28,30,31,32,33,35,36],
 '手部':[43,44,45],
 '全身':[1,5,65]}
 hints={'面容':'上眼睑的遮光、瞳底紫光与瞳面映光分层控制。对照两侧唇线，看嘴角收笔的差别。',
 '发色':'F 与 G 的发束形体和 UV 相同。这里可比较内层挑染、长缕走向、发冠笔触和轮廓光。',
 '鞋袜':'鞋面与鞋底按足型重建。切到「脱鞋看短袜」，核对原来露出肤色或偏绿的位置。',
 '袖扣':'黄铜扣、扣眼和袖衩缝线一起转至外侧。正面仅露窄边，侧面能看到麦穗纹。白衬衫的小扣独立缝制。',
 '校服':'近看驳领、肘褶、翻起的袋盖与麦穗盾徽。校服单独显示时可检查后腰和裙摆。',
 '手部':'手指保留 A 姿。比较掌根和指节的转面、指甲亮点与无名指上的暗银戒。',
 '全身':'同一正交机位。拖动分界线，核对头发、五官、校服与鞋袜。'}
 assert sorted(i for a in comp.values()for i in a)==sorted(PAIRS)
 before=PIC/'原画参考'
 def refp(file,num,name,kind,note):
  return dict(left=url(before/(file+'.png')),right=url(new(num)),name=name,label=kind,note=note)
 pose='顾安涯_全身A-Pose_'
 art='顾安涯（校服）'
 ref={'校服原画':[
 refp('原画取景_面部',10,'眼神与浅笑','原画局部','根据原画两眼的倾角旋转相机。头颈与肩线仍为 A 姿。用并排看神态，叠图看五官相对位置。'),
 refp(art,1,'立绘与正面','校服原画','优先核对颜色、装饰物和服装比例。原画是抬手站姿，工程为 A 姿。'),
 refp('原画取景_袖扣',39,'袖侧双扣','原画局部','原画是抬起的手臂，模型为放下的 A 姿。可对照黄铜扣的方向和旁边的开衩缝线。'),
 refp('原画取景_鞋袜',47,'鞋身和袜口','原画局部','按原画的深棕低跟和低开口处理。袜身保留白棉本色，阴影随光向变化。'),
 refp('原画取景_发梢',20,'内层色差','原画局部','图中冷色落在发内、下段与外缘。右侧为单独头发的内层视角。')],
 'A 姿设定':[refp(pose+'正面',1,'正面比例','A 姿正面','同为 9:16 正交取景。切换叠图后，可看深浅轮廓、袖长和裙长。'),
 refp(pose+'侧面',3,'左侧','A 姿侧面','模型按原画与高模保留发量。侧面视图供核对厚度和落点，留白与原画略有差异。'),
 refp(pose+'背面',4,'背面','A 姿背面','并排核对发尾分束、衣长和裙摆。参考图与模型的肩线、手臂位置存在细小差别。'),
 refp('顾安涯_头部含发_正面',6,'正脸近景','头部参考','头部参考用于核对脸型、刘海与眼睛的相对位置。瞳色、光斑和嘴角更多依据校服立绘。')],
 '分色开关':[]}
 controls=readj(D/'09_场景调节复验.json')['properties']
 hints_c={
 '发内挑染':'看头发内面从橄榄绿到青蓝的渐变，以及发梢分散的冷暖色细线。',
 '窗下暖影':'看脸、颈侧和长发受窗光影响的暖色变化。',
 '原画光色':'看西装上掠过的斜光和衬衣的色温。',
 '瞳底紫光':'只改变虹膜下缘的紫色聚光。上方的白色映光仍然保留。',
 '瞳面映光':'看深色瞳孔上方的小亮点和横向映光。',
 '褶面明暗':'看袖面从肩下到臂弯的衣褶起伏。只调整明暗，网格保持不动。',
 '鞋口遮光':'看鞋口与脚背交界处的细窄接触影。单看白袜时也可以将这个值降为零。',
 '皮鞋反光':'看鞋头与横带的光斑。外围缝线和棕色皮沿条保持不变。'}
 for i,(k,r) in enumerate(controls.items(),1):
  def file(mode):
   return url(PIC/'材质调节'/(str(i).zfill(2)+' '+k+' · '+mode+'.png'))
  ref['分色开关'].append(dict(left=file('关闭'),right=file('默认'),name=k,label='关闭 · 0',note='左图关闭，右图为默认值 '+str(r['default'])+'。'+hints_c[k]+' 在 Blender 场景属性中调整「'+k+'」。'))
 ref['分色开关'].sort(key=lambda q:['窗下暖影','发内挑染','瞳底紫光','瞳面映光','原画光色','褶面明暗','皮鞋反光','鞋口遮光'].index(q['name']))
 ref['袖扣拆看']=[dict(left=url(PIC/'袖衩与扣眼'/(side+'袖扣眼.png')),right=url(new(num)),name=side+'袖外侧',label='隐藏黄铜扣',note='同一 G 版相机，仅切换西装袖扣。左图可见横向扣眼和旁边的开衩压线，保留了静态的扣下阴影。切换滑动检查对齐。') for side,num in [('左',39),('右',42)]]
 cats={'全身':[1,2,3,4,5,23,65], '眼神与微笑':[6,7,8,9,10,11,12,13,14,15,62],
 '长发':[58,59,19,20,21,22,16,17,18,63], '上装':[24,25,26,27,28,29,61,30,31,64],
 '袖口与双手':[37,38,39,40,41,42,43,60,44,45], '裙装':[32,33,34,35,36,46],
 '鞋袜':[47,48,49,50,51,52,53,54,55,56,57]}
 assert sorted(v for a in cats.values()for v in a)==list(range(1,len(VIEWS_G)+1))
 def gallery(path,remove=False):
  a=[]
  for p in sorted(path.glob('*.png')):
   if remove and p.name.startswith('原画取景_'):continue
   name=p.stem.removeprefix('顾安涯_')
   if name[:2].isdigit() and name[2:3]=='_':name=name[3:]
   a.append(dict(name=name,src=url(p)))
  return a
 photo={k:[dict(src=url(new(i)),name=label(i),index=i) for i in ids] for k,ids in cats.items()}
 for k,ls in [('对照板',gallery(PIC)),('灯光测试',gallery(PIC/'分色检查')),('设定原图',gallery(before,True))]:
  if ls:photo[k]=ls
 for turn in VIEWS:
  for val in range(0,360,5):url(PIC/'转面'/turn/('%03d.webp'%val))
 data=dict(compare={k:[entry(i)for i in ids]for k,ids in comp.items()},ref=ref,hints=hints,photo=photo,labels=[label(i)for i in range(1,len(VIEWS_G)+1)])
 source=(D/'查看页模板.html').read_text('utf8').replace('__STYLE__',(D/'查看页.css').read_text('utf8')).replace('__SCRIPT__',(D/'查看页.js').read_text('utf8')).replace('__INDEX__',json.dumps(data,ensure_ascii=False,separators=(',',':')))
 (DEST/TITLE).write_text(source,encoding='utf8')
 print(TITLE,len(VIEWS_G),'crops',len(PAIRS),'F-G pairs',sum(len(a)for a in ref.values()),'reference pairs',sum(len(a)for a in photo.values()),'pages')
if __name__=='__main__':build('--draft' in sys.argv)