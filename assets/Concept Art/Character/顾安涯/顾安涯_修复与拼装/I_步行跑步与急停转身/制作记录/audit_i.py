"""Summarize hard geometry samples and timing checks. Fails on missing samples or intersections."""
from catalog_i import *
import hashlib,sys,csv,math,shutil,json
import numpy as np
T=stage()
ROOT=release()
OUT=ROOT/'制作记录'
Q=OUT/'核验'
Q.mkdir(exist_ok=True,parents=True)
def js(file):return json.loads(file.read_text('utf-8'))
def dump(file,data):file.write_text(json.dumps(data,ensure_ascii=False,allow_nan=False,indent=1,default=lambda a:np.asarray(a).tolist()),'utf-8')
def h(f):
 with f.open('rb')as inp:return hashlib.file_digest(inp,'sha256').hexdigest()
def table(path,head,rows):
 with path.open('w',encoding='utf-8-sig',newline='')as f:
  out=csv.writer(f);out.writerow(head);out.writerows(rows)
def summary(rebuild):
 checked={};n_poses=0
 for k in ['rest',*KEYS]:
  u=js(T/f'saved_{k}.json');w=js(rebuild/'scan'/f'proof_{k}.json')
  assert not u['hidden'] and not u['invalid'] and u['weights'][0]==0 and u['weights'][1]<1.e-6 and u['weights'][2]<=4
  assert all(u[key]==w[key]for key in w if key!='file')
  n_poses+=len(u['hash']);checked[k]=dict(file=namefile(k),sha256=h(ROOT/namefile(k)),rebuilt_hash=w['hash'],isolated=u)
 num=js(rebuild/'scan'/'resample.json')
 assert max(max(z.values())for z in num.values())<1.e-7
 dump(Q/'独立复建与单文件核验.json',dict(poses=n_poses,regenerated=num,files=checked))
 return n_poses,checked['rest']['isolated']
def measure(tag,n=1,first=1,sub=1,expect=True):
 path=T/(tag+'.json');data=js(path)
 assert len(data)==(n-first)*sub+1
 assert all(a['t']==q/sub+first for q,a in enumerate(data))
 cfg=js(T/(tag+'.cfg'))
 assert cfg['nv']==309545 and cfg['nf']==615286 and len(cfg['ranges'])==115
 hits=[a for a in data if a['hits']]
 if expect:assert len(hits)==0,(path,hits[:2])
 distance=np.asarray([[s[0]for s in el['pairs']]for el in data])
 result=dict(samples=len(data),sub=sub,intersecting=len(hits),live=cfg['live'],action=cfg['action'])
 for i,k in enumerate(('hair','skirt')):
  col=distance[:,i];q=np.argmin(col);sample=data[q]
  d,a,b,*pos=sample['pairs'][i];names=list(cfg['ranges'])
  result[k]=dict(minimum_mm=d,t=sample['t'],part_A=names[a],part_B=names[b],contact_samples=int((col==0.).sum()),probe_A_xyz_mm=pos)
 return result,data
def analyze():
 extra={};saved={};other={};dense=[];baseline=[];moved=[];stretch=[];sampled=[]
 headers=list(js(T/'all_walk.cfg')['ranges'])
 for k in KEYS:
  a,rows=measure('all_'+k,NFR[k],1,16)
  c,original=measure('earlier_'+k,NFR[k],1,1,False)
  c['hair_jacket']=sum(any(p['a']==5 and p['b']>=63 for p in r['hits'])for r in original)
  c['skirt_body']=sum(any(p['a']==1 and p['b']==6 for p in r['hits'])for r in original)
  assert c['skirt_body']==c['skirt']['contact_samples']
  pair=lambda h:' ／ '.join(headers[h[key]]for key in ['a','b'])+f" ×{h['n']}"
  for r in original:baseline.append([TAG[k],r['t'],int(bool(r['hits'])),*[round(j[0],6)for j in r['pairs']],'、'.join(map(pair,r['hits']))])
  extra[k]=c
  u=np.load(T/f'all_{k}_motion.npz');q=np.load(T/f'scene_{k}.npz')
  init=np.load(T/f'earlier_{k}_motion.npz')
  a['max_body_probe_delta_vs_H_mm']=float(abs(u['a'][::16,21:]-init['a'][:,21:]).max())
  assert a['max_body_probe_delta_vs_H_mm']<.01
  a['lens']=js(T/f'lens_{k}.json')
  assert all(min(a['lens'][j]['left_right_bottom_top_fraction'])>0 for j in ('saved','A','B','W'))
  if k in ('link','cut'):assert min(a['lens']['S']['left_right_bottom_top_fraction'])>0
  if k in ('walk','run'):
   a['loop_residual_mm']=float(u['closure']);a['root_delta_mm']=u['delta'].tolist()
   assert a['loop_residual_mm']<.01
  floor=u['floor'];assert len(floor)==len(rows)
  a['floor_min_mm']=float(floor[...,0].min())
  a['floor_delta_from_display_plane_mm']=a['floor_min_mm']+.072
  assert a['floor_delta_from_display_plane_mm']>0
  mask=q['sole'][:,:,0].astype(bool);ns=mask.shape[0]
  sol=floor[::4]
  a['support_z_abs_at_quarter_mm']=float(abs(sol[...,0][mask]).max())
  # Use the same vertex on the two ends of each quarter-frame.
  prior=np.load(T/f'accept_{k}_motion.npz')
  assert np.max(abs(u['a'][::4]-prior['a']))<=1.e-5
  assert np.max(abs(sol[...,0]-prior['floor'][...,0]))<1.e-6
  a['sole_slide_step_quarter_mm']=float(prior['floor'][1:,:,1][mask[:-1]&mask[1:]].max())
  a['air_peak_mm']=float(floor[:,:,0].min(1).max())
  a['edge_stretch_peak']=u['b'][:,[3,4,7,8]].max(axis=0).tolist()
  for row in u['b']:stretch.append([TAG[k],int(row[0]),*[round(v,6)for v in row[1:]]])
  mean=np.column_stack([u['a'][:,:3].mean(axis=1),u['a'][:,3:21].mean(axis=1)])
  for j,row in enumerate(rows):
   v,w=row['pairs'];t=row['t'];assert t==u['f'][j]
   dense.append([TAG[k],f'{t:.4f}',int(bool(row['hits'])),round(v[0],6),headers[v[1]],headers[v[2]],round(w[0],6),headers[w[1]],headers[w[2]],*[round(el,6)for el in floor[j,:,0]],*[round(float(b),5)for b in mean[j]],*[round(float(e),4)for e in u['a'][j,21]]])
  delta=mean-mean[-1]
  if k=='stop':
   j=int(np.argmax(delta[:,1]));a['trailing_peak_mm']=float(delta[j,1]);a['trail_frame']=u['f'][j]
  saved[k]=a
  for tag,sub in [('servo',1),('flatI',1)]+([('again',4)]if k in ['walk','run']else []):
   key=tag+'_'+k;b,recs=measure(key,NFR[k],1,sub);other[key]=b
   for r in recs:sampled.append([key,r['t'],len(r['hits']),*[round(p[0],6)for p in r['pairs']]])
 for key,n,sub in [('idle_rest',1,1),('oldI_H1',137,2),('oldI_H2',145,2)]:
  b,recs=measure(key,n,1,sub);other[key]=b
  for r in recs:sampled.append([key,r['t'],len(r['hits']),*[round(p[0],6)for p in r['pairs']]])
 assert len(dense)==7541 and len(baseline)==476 and len(sampled)==1725
 return dict(before=extra,final=saved,auxiliary=other),[dense,baseline,stretch,sampled]
def files(allstats,rows):
 dense,baseline,stretch,sampled=rows
 table(Q/'动作采样.csv',['动作','Blender 帧','相交','发袖间距 mm','袖臂侧部件','发束侧部件','裙腿间距 mm','腰腿侧部件','裙侧部件','左鞋底 Z mm','右鞋底 Z mm','发尾 X 上身 mm','发尾 Y 上身 mm','发尾 Z 上身 mm','裙摆 X 骨盆 mm','裙摆 Y 骨盆 mm','裙摆 Z 骨盆 mm','根骨 X mm','根骨 Y mm','根骨 Z mm'],dense)
 table(Q/'原绑定套用动作.csv',['动作','Blender 帧','相交','发袖间距 mm','裙腿间距 mm','部件对与相交三角面对数'],baseline)
 table(Q/'裙褶网格伸缩.csv',['动作','Blender 帧','环向 P0.5','环向 P50','环向 P98','环向最大值','纵向 P0.5','纵向 P50','纵向 P98','纵向最大值'],stretch)
 table(Q/'补充采样.csv',['模式与动作','Blender 帧','相交部件对数','发袖间距 mm','裙腿间距 mm'],sampled)
 dump(Q/'全身检查汇总.json',allstats)
 for source,dest in [('verified_motion','随动曲线复算'),('lines_run_sleeve','发束交线'),('lines_run_hem','裙褶交线')]:
  shutil.copyfile(T/(source+'.json'),Q/(dest+'.json'))
def closeups():
 res={};rows=[]
 for key,start in [('knee64_link',107),('sleeve64_link',135)]:
  d,e=measure(key,start+2,start,64)
  res[key]=d
  for y in e:rows.append([key,f"{y['t']:.6f}",int(bool(y['hits'])),*[round(x[0],6)for x in y['pairs']]])
 table(Q/'最小间距加密复核.csv',['检查窗口','Blender 帧','相交','发袖间距 mm','裙腿间距 mm'],rows)
 return res
def report(out,poses,library):
 a=out['final'];old=out['before'];other=out['auxiliary']
 oldS=lambda key:sum(q[key]for q in old.values())
 extr=lambda tag:sum(q['samples'] for k,q in other.items()if k.startswith(tag))
 fmt=lambda u:f"{u['minimum_mm']:.3f} mm　F {u['t']:.4f}"
 hmin=min(x['hair']['minimum_mm']for x in a.values());smin=min(x['skirt']['minimum_mm']for x in a.values())
 dg=js(T/'verified_motion.json')
 err=max(u['bone_mm']for z in dg.values()for u in z)
 eg=max(u['gn_mm']for z in dg.values()for u in z)
 ee=max(q['rebake_max_component_mm']for q in library['tools'].values())
 main=['# 顾安涯　/　I　动作与衣发检查记录','',
 '用 Blender 5.3.1 在新进程中分别打开五个交付动作工程。保持默认动作、蒙皮、表情与衣发记录，按每帧 16 等分依次读取变形后的网格。每段首尾都计入，循环包含闭环帧。','',
 f"**五组动作的 7,541 个时刻未检出相交。** 其中发束与袖臂最近 {hmin:.3f} mm，裙网格与腰腿最近 {smin:.3f} mm。表中 F 是 Blender 帧号，含帧内小数。离线页的视频和数字只显示可见的整帧，最近整帧的读数可能略高。",'',
 '| 动作 | 时间轴 | 采样数 | 发束与袖臂最小距离 | 裙褶与腰腿最小距离 | 检出相交的采样数 |',
 '| --- | --- | ---: | --- | --- | ---: |']
 for k,b in a.items():
  main.append(f"| {TAG[k].replace('_','　')} | 1–{NFR[k]} | {b['samples']:,} | {fmt(b['hair'])} | {fmt(b['skirt'])} | {b['intersecting']} |")
 tight=out['extras64'];hair=tight['sleeve64_link']['hair'];leg=tight['knee64_link']['skirt']
 main+=['',f"对连续动作第 107 至 109 帧和 135 至 137 帧再按每帧 64 等分复查，两个窗口合计 258 次，包含与主采样重合的时刻，不重复计入上表。均未检出相交。发束与袖臂最近 {hair['minimum_mm']:.3f} mm，位于第 {hair['t']:.4f} 帧。裙褶与腰腿最近 {leg['minimum_mm']:.3f} mm，位于第 {leg['t']:.6f} 帧。",'','[加密复核](核验/最小间距加密复核.csv)　 [逐帧与帧内间距](核验/动作采样.csv)　 [包含最近位置的汇总](核验/全身检查汇总.json)　 [看修正前后](../预览/07_穿模修正对照.mp4)','',
 '## 对照条件','',
 'H 原绑定和 I 修正版套用同一组新动作，沿用相同的躯干、手脚和表情曲线。原绑定保留当时的姿态修形和惯性，未加本次的新动作保护。修正前后 476 个整帧的根骨、髋、上胸、头、肘、手腕、膝、脚踝位置最大差值为 '+f"{max(u['max_body_probe_delta_vs_H_mm']for u in a.values()):.6f} mm。对照数值描述新动作给原绑定带来的压力，H 已交付的两段表演另行复测。",'',
 '| 新动作 | 整帧 | 原绑定发袖交叉 | 原绑定裙腿交叉 | 原绑定任一部位交叉 | I 同帧复查 |',
 '| --- | ---: | ---: | ---: | ---: | ---: |']
 for k,d in old.items():
  assert d['hair']['contact_samples']==d['hair_jacket']
  main.append(f"| {CN[k]} | {d['samples']} | {d['hair_jacket']} | {d['skirt_body']} | {d['intersecting']} | 0 |")
 main +=[f"| 合计 | {oldS('samples')} | {oldS('hair_jacket')} | {oldS('skirt_body')} | {oldS('intersecting')} | 0 |",'',
 '一帧可同时涉及两类交叉，另有少量发束间、腿部或褶片自身的交叉。同一动作片段也可能在不同工程里重复。这是分工程计数，不能把两列相加或当作独立事故数。','',
 '[原绑定逐帧记录](核验/原绑定套用动作.csv)　 [第 15 帧衣袖](../对照/01_发束与衣袖.png)　 [第 7 帧裙褶](../对照/02_裙摆与大腿.png)','',
 '## 实际修正','',
 '- 按肘、手腕与上身的相对运动给后发留出肩背空间。低频方向跟随移动速度、躯干转速和颈部加速度，长束末端延迟追随，相邻发束共用一部分阻尼。两侧枕下内层与左侧外弧有不到 0.7 mm 的局部修整，发型分束保留。',
 '- 百褶裙按 18 道褶、4 个高度层控制。结合大腿轴和半径将受力处向外推，分配给相邻褶片，平滑前后帧并保留抬膝需要的间距。调整骨盆与膝弯的蒙皮过渡，保留完整腿部和裙网格。',
 '- 实时解算首个有效时间步只建立速度，防止匀速跑入被误判成突然加速。急停眨眼时发现一处下眼线尖端的共顶点小面异常，给两侧闭眼形态键的末端留了窄边。睁眼造型没有改动。',
 '- 步行和跑步根据鞋底网格求触地与滚动。下肢按四分之一帧布点，在落跟、离地和鞋底铺平的时刻加节点。急停由右脚跟承担换向，左转由外侧脚制动。','',
 '## 回摆与落脚','',
 f"急停回身在第 41 帧制动，发尾平均位置在第 {a['stop']['trail_frame']:g} 帧达到本段最后方，比第 118 帧收势后移 {a['stop']['trailing_peak_mm']:.1f} mm。发尾取后发左、中、右三组的等权平均，裙摆取 18 道褶底边的平均。分别扣除上胸和骨盆的刚体移动与旋转。正 Y 指向角色后方，图中以最后一帧作零点。该指标描述整体惯性，局部发束仍有各自的运动。",'',
 '[回摆轨迹](../对照/03_急停回摆.png)　 [跟拍发尾与裙摆](../预览/08_衣发跟拍.mp4)　 [固定机位](../预览/06_定机位看落脚.mp4)','',
 f"循环闭环扣除根位移后，全身逐顶点最大偏差为步行 {a['walk']['loop_residual_mm']:.6f} mm、跑步 {a['run']['loop_residual_mm']:.6f} mm。跑步的双脚同时腾空时，较低鞋底离参考平面的峰值为 {a['run']['air_peak_mm']:.1f} mm。",'',
 f"全部主采样中鞋底最低 Z 为 {min(x['floor_min_mm'] for x in a.values()):.4f} mm。逻辑地面设为 0，显示用地面在 −0.072 mm。最小值仍在显示地面上方。四分之一帧的已标记支撑样本，鞋底到逻辑地面的最大绝对误差为 {max(x['support_z_abs_at_quarter_mm']for x in a.values()):.4f} mm。相邻支撑采样选两端合计高度最低的同一鞋底顶点，最大水平位移为 {max(x['sole_slide_step_quarter_mm']for x in a.values()):.4f} mm。滚动时最低点会换，这项数据只衡量短时滑移。",'',
 '## 检测方法和边界','',
 '- 从每个角色对象的 Blender 依赖图读取实际顶点与当时的三角化，变换到世界坐标，使用 MeshLib 的包围体层级检查部件之间及单件自身的三角面相交。共有 115 个角色网格，309,545 个顶点、307,643 个四边面，每个采样检查 615,286 个三角面。角色部件均可见。演示地面、控制器、求解点和相机不加入角色内部相交检查。',
 '- 最近距离按两组三角面的表面计算。发束含全部头发。袖臂集合含双手、戒指、衬衣袖口、袖扣，以及静姿中三个顶点的横向绝对坐标均大于 111 mm 的西装外肩与袖子。裙腿集合用整件百褶裙和腰腿部件，包含腰围。完整西装和其余部件始终参加全身检查。橙色标记取实际三角面交线，沿正交相机的视线移到前景，方便看内部遮挡。',
 '- 这些距离是离散时刻的表面间距。未做连续时间碰撞证明，也未按厚布料的内部体积建模。改动手臂、膝盖、体型或混合动作后，需要重新检查。',
 f"- 裙片由骨骼和形变曲线控制。快速抬腿时有局部拉伸。与静姿相比，各整帧环向边长倍率的第 98 百分位最高为 {max(u['edge_stretch_peak'][0]for u in a.values()):.2f}，单条环向边的最大倍率为 {max(u['edge_stretch_peak'][1]for u in a.values()):.2f}。这是对含细小折边在内的网格长度比较，不代表整条裙摆有同等比例的变化。可查看[网格伸缩数据](核验/裙褶网格伸缩.csv)。",'',
 '## 其他测试','',
 '| 条件 | 采样数 | 检出相交 |','| --- | ---: | ---: |',
 f"| 从源动作第一帧起，两个实时开关开启，按整帧顺播 | {extr('servo')} | 0 |",
 f"| 成片的四区附加摆幅均为 0，整帧 | {extr('flatI')} | 0 |",
 f"| 步行和跑步的原地副本，四分之一帧 | {extr('again')} | 0 |",
 f"| I 工程中的 H 两个已烘焙表演，半帧 | {extr('oldI')} | 0 |",
 '| A-Pose 静姿 | 1 | 0 |','',
 f"共 {sum(x['samples']for x in other.values()):,} 个补充采样，单独统计。servo 为实时，flatI 为附加摆幅归零，again 为原地，oldI 为保留表演，idle 为静姿。实时从首帧开始，烘焙有步态预热。分别用自己的初始状态复算，几何节点最大差值 {eg:.6f} mm，控制骨偏移最大差值 {err:.6f} mm。两项衡量实现与各自数值解的差异。",'',
 f"六份工程均复制到独立空目录后，关闭自动脚本重新打开。各有 {library['bone_n']} 根骨骼、{len(library['actions'])} 个动作、{len(library['images'])} 张已打包图像、{library['drivers']} 条有效驱动。没有外链库或未赋权顶点，每点最多 {library['weights'][2]} 根变形骨影响，权重和最大误差 {library['weights'][1]:.2g}。在独立副本里用内置文本切换范围并对 5 个源动作逐个重烘焙，每段 558 条衣发通道，重录最大单分量差值 {ee:.6f} mm。",'',
 f"另从 H 母版与 I 的绑定测量数据在空目录里重新生成五组动作，并导出六份新工程。对比重建前后的 {poses} 个全身几何快照、打包图像、开关、相机和动作列表，结果一致。未测试模型导入 Unity、游戏运行时的衣发物理或移动端真机表现。",'',
 '[补充采样](核验/补充采样.csv)　 [随动复算](核验/随动曲线复算.json)　 [复建与单文件记录](核验/独立复建与单文件核验.json)　 [影片解码](核验/影片解码.json)　 [离线页复查](核验/离线页复查.json)　 [复建步骤](复建说明.md)']
 (OUT/'检查记录.md').write_text('\n'.join(main)+'\n','utf-8')
def audit(rebuild):
 n,b=summary(rebuild)
 x,y=analyze()
 x['extras64']=closeups()
 files(x,y)
 report(x,n,b)
 print('main',len(y[0]),'H control',len(y[1]),'supplement',len(y[-1]))
if __name__=='__main__':audit(Path(sys.argv[1]))
