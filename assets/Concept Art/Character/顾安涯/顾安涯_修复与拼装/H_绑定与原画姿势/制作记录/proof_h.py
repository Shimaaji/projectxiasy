"""Condense the Blender and MRMesh reports without mixing single poses with timeline measurements."""
from delivery_h import *
from PIL import Image
import shutil
def compare_pixels(kind,tag):
 a,b=[np.array(Image.open(TMP/f'verify_{kind}_{t}.png'),dtype='i')for t in ('normal',tag)]
 result=dict(width=a.shape[1],height=a.shape[0],max_error=int(abs(a-b).max()),unequal_pixels=int(np.any(a!=b,2).sum()))
 assert result['max_error']==0
 return result
def proof():
 mkdir()
 labels={'finalA':'绑定母版 · 零姿势','finalP':'托腮 · 静帧','finalG':'烘焙 · 抬手','finalT':'烘焙 · 转身','finalLG':'实时 · 抬手','finalLT':'实时 · 转身','dry1':'无惯性 · 抬手','dry2':'无惯性 · 转身','finaljoint':'单关节检查','faceA':'表情组合 · A 姿','faceP':'表情组合 · 托腮','powerG':'分区摆幅 · 抬手','powerT':'分区摆幅 · 转身'}
 counts=[1,1,545,577,137,145,137,145,92,225,225,411,435]
 rows=[];details={}
 for (name,cn),expected in zip(labels.items(),counts):
  item=readj(TMP/(name+'_scan.json'));d=item['summary']
  assert d['samples']==expected==len(item['records']) and d['intersect_count']==0 and d['pairs']==0
  assert d['v']==309545 and d['objects']==115 and d['f']==615286
  c=dict(id=name,title=cn,**d)
  if 'probes' in c:
   labels0=c.pop('probes')
   # Each pose is independent, including leg checks which intentionally lift the feet.
   for key in ['endToStart_mm','minsole_mm','maxSoleDrift_mm','step','start','end','peakPerZone_mm']:c.pop(key,None)
   fields=['joint','axis','degrees'] if name=='finaljoint' else ['blink','brow','smile','teeth'] if name.startswith('face')else ['frame','back','front','skirt','jacket']
   details[name]={'columns':fields,'poses':labels0,'intersections':d['intersections']}
  else:
   assert c['maxSoleDrift_mm']<.01
   if name=='finalT':assert c['endToStart_mm']<.0001
   details[name]=dict(records=item['records'],intersections=d['intersections'])
  rows.append(c)
 summary={'建模单位':'Blender 米，表内位移为毫米。','采样说明':'每个样本读取 115 件角色网格的实际变形结果与当前三角划分，合并后检查非相邻三角形的相交。分组重复帧保留，样本数不等同于不同姿势数。衣发各区峰值按整帧读取控制骨的额外位移。','范围限制':'未包含连续碰撞、邻接三角形折叠、外部场景、任意姿势或其他引擎。单关节姿势有意单独抬起手脚，不检测地面。','samples':sum(d['samples']for d in rows),'intersections':sum(d['pairs']for d in rows),'tests':rows}
 writej(EVIDENCE/'穿插检查.json',summary)
 writej(EVIDENCE/'采样明细.json',details)
 controls={}
 for k in 'AP':
  controls[k]=dict(switched=readj(TMP/('final'+k+'_ik.json')),embeddedMatch=readj(TMP/('embedded_match'+k+'.json')))
 for j,k in enumerate('GT',1):
  d=readj(TMP/f'embedded_action{j}.json')
  assert d['manual_bake_error_mm']<.001 and d['live_solver_error_mm']<.001 and d['random_access_error_mm']<.0001
  d['slider']=readj(TMP/f'slider{k}.json')
  controls[k]=d
 writej(EVIDENCE/'手脚与衣发控制.json',controls)
 artifacts={}
 for k,p in POSES.items():
  a=readj(TMP/f'packed{k}.json')
  assert sha(p)==a['sha256']
  assert a['standalone'] and len(a['images'])==19 and all(x['match'] and not x['unpackedPathAvailable']for x in a['images'].values())
  assert not a['bad_drivers'] and not a['changed_vs_unbound'] and not a['bones_unused']
  a['same_render']=compare_pixels(k,'isolated');a['frame']={'A':1,'P':1,'G':98,'T':73}[k]
  artifacts[k]=a
 writej(EVIDENCE/'独立打开与蒙皮.json',artifacts)
 print('motion samples',summary['samples'],'triangle intersections',summary['intersections'],flush=True)
def rebuild(path):
 path=Path(path);st=path/'scan';files={}
 for k in ['readG.npz','readH.npz','masks.npz','face.npz','lid.npz','lipguard.npy','weights0.npz','weights.npz','guard.npz','reserve.npz','act1.npz','act2.npz','zeroB.npz','chinB.npz','Y1.npy','Y2.npy','rig.json','proportions.json','protection.npz','support.json','reserve_probe.json','lip_combo.json']:
  a,b=sha(TMP/k),sha(st/k);assert a==b,k;files[k]=a
 render={k:compare_pixels(k,'rebuilt')for k in POSES}
 check={}
 for p in (OUT/'贴图').glob('*.png'):
  a=p.relative_to(OUT);check[a.name]=sha(p)==sha(path/'成果'/a)
 assert all(check.values())
 writej(EVIDENCE/'从G独立复建.json',dict(source=PREV.name,source_sha256=sha(PREV),same_input_and_output_array_hashes=files,pixel_tests=render,textures=check,note='分别读取 G，在新目录从头构建。核对计算结果和 4 个独立加载的 Blender 渲染样本。保存的 blend 容器会带自己的内部标识，不要求逐字节相同。'))
def motion():
 items=[readj(TMP/f'reel{j+1}.json')for j in range(5)]
 for j in items:assert sha(FILM/j['file'])==j['sha256']
 writej(EVIDENCE/'视频核验.json',items)
if __name__=='__main__':
 proof()
 if len(sys.argv)>1:rebuild(sys.argv[1]);motion()
