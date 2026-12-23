"""Relative measurements from pixels and rest meshes. Official height is not assumed."""
from skeleton_h import *
def comparison(m,b):
 def capture(name,top,chin,base,shoulder,elbow,wrist,hip,knee,ankle,hand,desc):
  whole=top-base
  shoulder,elbow,wrist,hip,knee,ankle,hand=[np.asarray(j)for j in [shoulder,elbow,wrist,hip,knee,ankle,hand]]
  raw=np.array([whole,top-chin,shoulder[-1]-base,abs(shoulder[0])*2,length(elbow-shoulder),length(wrist-elbow),length(hand-wrist),hip[-1]-base,knee[-1]-base,ankle[-1]-base])
  return dict(source=name,landmarkDefinition=desc,sole=float(base),crown=float(top),chin=float(chin),heightDividedByHead=round(float(whole/(top-chin)),3),mm=raw.round(2),percent=(100*raw/whole).round(2))
 rows=[]
 chin=m[HEAD]['v'];chin=chin[(chin[:,1]<-48)&(abs(chin[:,0])<24),2].min()
 height=max(v['v'][:,2].max()for v in m.values())
 def ga(k):return b.a[k+'.L']
 rows.append(capture('顾安涯 H',height,chin,0.,ga('upper_arm'),ga('forearm'),b.tip['forearm.L'],ga('thigh'),ga('shin'),ga('foot'),b.tip['middle.03.L'],'原校服 A 姿。腕线取前臂末端的袖口中心，腕屈转轴另向手端延伸 13.6 毫米。肩宽按左侧到前正中面距离的两倍统计。'))
 for label,title,chin,keys in [('X','夏拾言 I',1361.91,'upper_arm.L forearm.L hand.L thigh.L shin.L foot.L middle.03.L'),('A','人工智能+能工智人 5.3',948.78,'arm_fk.l forearm_fk.l hand.l thigh.l leg.l foot.l c_middle3.l'),('L','林雪歌',1318.97,'upper_arm.L forearm.L hand.L thigh.L shin.L foot.L middle.03.L')]:
  rec=readj(TMP/f'probe_{label}.json')
  bones=rec['bones'];mesh=rec['extents']
  h=max(v[3][-1]*1000. for k,v in mesh.items() if v[0] and (k.startswith({'X':'20 |','A':'tripo_part_','L':'04 | 发壳'}[label])))
  b0=min(v[2][-1]*1000. for k,v in mesh.items() if v[0] and ('鞋底' in k or '跟' in k or k=='身体.001' or k.startswith('12 |'))) if label!='X' else -.61
  pt=[np.array(bones[k][int(i==6)])*1000. for i,k in enumerate(keys.split())]
  rows.append(capture(title,h,chin,b0,*pt,{'X':'整头校形的下巴顶点到顶层发，穿鞋。','A':'头部近中线前方下巴至可见主发顶。原项目按其自身尺寸计算百分比，不直接比较绝对高度。','L':'前脸下巴到基础发壳，不计马尾、雪花和发结。单列为风格差异较大的样本。'}[label]))
  rows[-1].update(sourceFile=rec['source'],sha256=rec['sha'],bones=keys.split())
 root=dict(fields=['身高','含发头高','肩中心高','两肩关节距估算','上臂','前臂','腕至中指尖直线','髋关节高','膝高','踝高'],references=rows,
  drawing=dict(source='顾安涯（校服）.png',top=79,chin=455,lowestSole=2515,pixels=[1440,2560],heightDividedByHead=round((2515-79)/(455-79),3),notes='立绘轻歪头、下巴部分被手遮挡。像素数为约数，透视、鞋跟和前后脚造成差别。'),
  decision='保留 G 版长度和肩胯比例，统一运动时的肩、髋、膝和袖口转轴。与同项目两位校服角色及参考工程比较，膝位稍高、下腿偏长，脸小，符合校服立绘的设计。')
 return root
if __name__=='__main__':
 m=read('H');b=Skeleton().core(m)
 j=comparison(m,b);writej(TMP/'proportions.json',j)
 for r in j['references']:print(r['source'],r['heightDividedByHead'],r['percent'],r['sole'])
