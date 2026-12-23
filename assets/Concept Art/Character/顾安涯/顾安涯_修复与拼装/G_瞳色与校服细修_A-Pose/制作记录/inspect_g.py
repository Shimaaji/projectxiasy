"""Compare saved Blender readbacks, in millimeters in the unchanged orthographic A pose."""
from work_g import *
from cuff_pattern import CUFF_TURN
import igl
def mm(x):
 return np.asanyarray(x).round(5).tolist()
def gap(a,b,sides=False):
 v=world(a);q=a['q']
 rows=[]
 for af,bf in [(a['f'],b['f'])]+([(tris(a['q']),tris(b['q'])),(tris(np.roll(a['q'],1,1)),tris(np.roll(b['q'],1,1)))] if sides else []):
  x=np.concatenate([v,v[q].mean(1),v[af].mean(1)])
  z=igl.point_mesh_squared_distance(np.ascontiguousarray(x),np.ascontiguousarray(world(b)),np.ascontiguousarray(bf))[0]
  rows.append(np.min(z))
 return mm(np.sqrt(rows))
def compare():
 report={'F':readj(TMP/'readF.json')['sha256'],'G':readj(TMP/'readG.json')['sha256'],'units':'mm; x points to character left, front is -Y, Z up. Distances sample vertices, quad and triangle centres to the other surface.'}
 f=read_m('F');m=read_m('G')
 assert report['G']==readj(D/'05_保存复验.json')['sha256']
 hair=[k for k in m if m[k]['mat']=='hair']
 for k in hair:
  a,b=m[k],f[k]
  assert all(np.array_equal(a[t],b[t])for t in ['v','q','f'])
  for t in ['uvs','attrs']:
   assert set(a[t])==set(b[t]) and all(np.array_equal(a[t][v],b[t][v])for v in a[t]),(k,t)
 assert len(hair)==52 and len(paths(m))==51
 report['hair']=dict(objects=len(hair),samePositionConnectivityUVAttributes=True,fringe=sum(m[k]['zone']=='前脸刘海' for k in hair),guideSameAsF=(DEST/'顾安涯_G_发束引导.hairmesh').read_bytes()==(F_DIR/'顾安涯_F_发束引导.hairmesh').read_bytes())
 assert report['hair']['fringe']==18 and report['hair']['guideSameAsF']
 def smile(m):
  p=world(m['15 微笑']).reshape(5,92,3)[2]
  nose=world(m['15 鼻尖']).mean(0)
  face=world(m['01 头型与颈部'])
  chin=face[face[:,1]<-48]
  arch=p[p[:,2].argmin()]
  # Average five samples at the front tip of the chin.
  chin=chin[chin[:,2].argsort()[:5]].mean(0)
  k=int(p[:,2].argmin());lo=max(k-2,0);hi=k+3
  u,v,c=np.polyfit(p[lo:hi,0],p[lo:hi,2],2)
  return dict(noseCenter=mm(nose),chin5=mm(chin),cornerMidpoint=mm((p[-1]+p[0])*.5),lowestX5=mm(-v/(2*u)),heightDelta=mm(p[-1,2]-p[0,2]),lengthX=mm(p[-1,0]-p[0,0]),cornerL=mm(p[-1]),cornerR=mm(p[0]),toSkin=gap(m['15 微笑'],m['01 头型与颈部'],True))
 report['expression']=dict(F=smile(f),G=smile(m))
 assert abs(report['expression']['G']['lowestX5'])<.06
 def totals(M):
  return {'total':sum(len(a['q']) for a in M.values()),'objects':len(M), **{tag:sum(len(a['q']) for k,a in M.items() if k[:2] in num.split())for tag,num in [('shoes','11 12 13'),('socks','14'),('coat','05'),('skirt','06'),('hair','20 21 22 23 24 25 26 27 28'),('emblemPocket','10')]}}
 report['quads']=dict(F=totals(f),G=totals(m))
 report['cuff']={'patternAngleDegrees':mm(CUFF_TURN/25.*180./np.pi),'clearanceOrder':['Blender','diagonal 02','diagonal 13']}
 coat=m['05 西装与衬衫领']
 for k in [k for k in m if k[:2]=='09']:
  def axis(a):
   v=world(a);n=v[-1]-v[-2]
   return n/np.linalg.norm(n)
  n0=axis(f[k]);n=axis(m[k]);sgn=1. if k.endswith('L') else -1.
  d=gap(m[k],coat,True)
  report['cuff'][k]=dict(axisF=mm(n0),axisG=mm(n),frontCosine=mm(-n[1]),sideCosine=mm(n[0]*sgn),sampledGap=d)
  assert -.22<n[1]<.01 and .75<n[0]*sgn and .035<min(d)<.38
 def shoes(m):
  z={}
  for side in ['.L','.R']:
   v=np.concatenate([world(a)for k,a in m.items() if k[:2] in ['11','12','13'] and k.endswith(side)])
   rear=v[v[:,1]>60.]
   heel=m[next(k for k in m if k[:2]=='12' and k.endswith(side) and '跟' in k)]
   z[side]=dict(widthLengthHighest=mm(np.ptp(v,0)),floor=mm(v[:,2].min()),heelFloor=mm(world(heel)[:,2].min()),rearMaxZ=mm(rear[:,2].max()))
  return z
 report['footwear']={'F':shoes(f),'G':shoes(m)}
 for side in ['.L','.R']:
  foot=m['02 腰腿与足弓'];sock=m['14 短袜 · 脚尖至袜筒'+side];upper=m['11 牛皮鞋面与内衬'+side]
  result=report['footwear']['G'][side]
  result.update(sockToShoe=gap(sock,upper,True),shoeToSock=gap(upper,sock,True),sockToLeg=gap(sock,foot,True),lowHeelToSole=gap(m['12 低跟与跟掌'+side],m['12 皮沿条与鞋底'+side],True))
  assert min(result['sockToShoe']+result['shoeToSock']+result['sockToLeg'])>0 and abs(result['floor'])<1.e-4 and abs(result['heelFloor'])<1.e-4
 def colorcheck(uv,img):
  h,w=img.shape[:2]
  p=(uv*np.array([w,-h])+[0,h]).astype(int)
  c=img[p[:,1],p[:,0],:3].astype('i')
  excess=c[:,1]-np.maximum(c[:,0],c[:,2])
  return dict(texels=len(c),rgbMin=c.min(0).tolist(),rgbMedian=mm(np.median(c,axis=0)),rgbMax=c.max(0).tolist(),maxGreenExcess=int(excess.max()),greenExcessOver4=int((excess>4).sum()))
 tex=np.asarray(Image.open(TX/'P_白棉短袜.png'))
 records={}
 for k in [k for k in m if k.startswith('14 ')]:
  a=m[k];v=world(a)[a['q']].mean(1);uv=a['uv'].mean(1)
  for nm,where in [('袜口',v[:,2]>=194.),('脚背与足弓',(v[:,2]<125.)&(v[:,1]<18.)),('后跟',(v[:,2]<113.)&(v[:,1]>=18.)),('袜尖',v[:,1]<-102.)]:
   if np.any(where):
    key=k+' / '+nm
    records[key]=colorcheck(uv[where],tex)
    assert records[key]['greenExcessOver4']==0,key
 report['sockBaseMapAtQuadCenters']=records
 lookup=TMP/'xia_foot.json'
 if not lookup.exists():lookup=D/'01_夏拾言鞋袜尺寸.json'
 if lookup.exists():
  ref=readj(lookup)
  report['reference']={'project':ref['project'],'sha256':ref['sha256'],'axes':'XYZ bounding box. Comparisons only.', 'dim':{k:mm(p['dim']) for k,p in ref['items'].items()if k.endswith('L') and ('足弓至小腿' in k or '连续皮沿条' in k or '袜口 ·' in k or '乐福搭带' in k)}}
  writej(D/'01_夏拾言鞋袜尺寸.json',dict(project=ref['project'],sha256=ref['sha256'],items={k:dict(dim=dim)for k,dim in report['reference']['dim'].items()}))
 for key in ['hair','expression','quads','cuff','footwear']:print(key,report[key],flush=True)
 writej(D/'07_形体与分色测量.json',report)
if __name__=='__main__':compare()