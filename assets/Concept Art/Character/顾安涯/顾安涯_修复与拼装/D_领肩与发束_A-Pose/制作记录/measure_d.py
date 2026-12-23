"""Measure the front plate on pre-shading masks made from Blender read-back vertices.
The two read-back directories contain saved.json + saved.npz from verify_gu.py, before and after.
Run: python measure_c.py /directory/containing/B/saved.npz /directory/containing/C/saved.npz
"""
import sys
from compare_c import *
from side_d import depth
from hashlib import sha256
import after_gu as prev
def anchors(m,a,k):
 keys=list(m)
 def pts(key):return proj(m[key]['v'])[:,[0,2]]+[XC,0.]
 def avg(s):return np.round(pts(s).mean(0),2).tolist()
 x,d,y=proj(m[HNAME]['v']).T
 cent=(abs(x)<6)&(d < -53)&(y<325)
 def bottoms(mat):return max(float(pts(key)[:,1].max()) for key in keys if m[key]['mat']==mat)
 ctr=np.where(k[:,469:472]==keys.index(HNAME))[0]
 bound=np.argwhere(k==keys.index(CNAME));y0=bound[abs(bound[:,1]-470)<=1,0].min()
 line=next(x for x in reversed(range(280,360)) if x in ctr)+1
 return dict(irisLeft=avg('16 虹膜.L'),irisRight=avg('16 虹膜.R'),nose=avg('15 鼻尖'),mouth=avg('15 微笑'),
 chinY=round(float(y[cent].max()),2),frontClothCenterY=int(y0),lastNeckRowCenter=int(line-1),firstShirtButton=avg('08 衬衫瓷扣 1'),
 crest=avg('10 麦穗盾徽'),jacketButton1=avg('08 黄铜校扣 1'),jacketButton2=avg('08 黄铜校扣 2'),hairEnd=round(bottoms('hair'),2),
 handsEnd=round(bottoms('hands'),2),skirtEnd=round(bottoms('skirt'),2),crownY=int(np.where(a)[0].min()),shoeEndY=int(np.where(a)[0].max()))
def measure(root,prior):
 dest=PIC/'轮廓';dest.mkdir(exist_ok=True)
 plates={i:source_mask(i) for i in [24,32,40]}
 result=dict(plate=REF_FRONT.name,sha256=sha256(REF_FRONT.read_bytes()).hexdigest(),resolution=[941,1672],rows='Pixels from top, +X on right = character left. Projected object vertices for feature centres; central visible collar from depth test.',
  calculation='Fixed orthographic projection applied to the evaluated meshes of each saved A-pose. The largest component above Euclidean near-white colour distance 32, with holes <65 px filled, defines the reference. Including tests at 24 and 40. No alignment optimisation per version. Symmetric boundary distances include the edges of internal gaps.',
  limits='Silhouette IoU is a 2D mask overlap, not facial or texture accuracy, nor an evaluation of the sides. The illustration has coloured edging and diffuse edges; exact pixels vary with threshold.',versions={})
 for key,folder in [('B',root),('C',prior),('D',TMP)]:
  prev.TMP=folder
  j,m=prev.load_saved()
  a,k,_=flat(m)
  e=result['versions'][key]=dict(name=j['file'],sha256=j['sha256'],scores={str(t):score(a,b) for t,b in plates.items()},projected=anchors(m,a,k))
  e.update(depth(m))
  b=plates[32]
  diff=np.zeros(a.shape+(3,),dtype=np.uint8)
  diff[:]=[248,246,241];diff[a&b]=[42,67,62];diff[~a&b]=[71,150,207];diff[a&~b]=[221,111,61]
  Image.fromarray(diff).save(dest/(key+'版与设定.png'))
  print(key,e['scores']['32'],e['sideSilhouette'],e['backSilhouette'],e['frontLocksToUniform']['23 耳前长束.L'])
 result['auxiliary']='352x640 full body side and rear sheets at common head centre and foot level. Angled drawings, approximate only. Clearance is the distance from sampled lock vertices to the nearest jacket or accessory triangle, not the exact triangle gap.'
 writej(D/'06_设定图对照.json',result)
if __name__=='__main__':measure(Path(sys.argv[1]),Path(sys.argv[2]))
