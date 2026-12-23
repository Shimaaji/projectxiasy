"""Visible-contour measurements on registered orthographic views.
Red strokes are sampled in their original image coordinates. We keep their
raster thickness for overlay and use their centre-lines for numerical checks.
"""
from marks_f import *
from geometry_boards import snap,htmlpage,BUNDLE
from pathlib import Path
import cv2
MARK=D/'轮廓参考'
FOLDER=PIC/'发束'
BOX={'正面':(0,-49.,173.,291.,590,632),'侧面':(0,-19.,167.,291.,590,632)}
def contour(which):
 src='正面分束.png'if which=='正面' else'侧面走线.png'
 q=readj(D/(which+'标线.json'))
 assert q['sha256']==sha256((MARK/src).read_bytes()).hexdigest()
 x0,y0,dx,dy=q['fit'][:4]
 A=np.array(Image.open(MARK/src).convert('RGB'))
 mask=np.all(np.stack([A[:,:,0]>195,A[:,:,1]<115,A[:,:,2]<103]),0)
 outlines,_=cv2.findContours(mask.astype('uint8'),cv2.RETR_LIST,cv2.CHAIN_APPROX_SIMPLE)
 path=''
 for outline in outlines:
  xy=(cv2.approxPolyDP(outline,.46,True).reshape(-1,2)-[x0,y0])/[dx,dy]+.5
  path+='M'+' '.join('%.2f %.2f'%tuple(c)for c in xy)+'Z'
 return path
def trace_svg(which,stroke='#c7352f',alpha=.92):
 return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 590 632" width="590" height="632"><path d="{contour(which)}" fill="{stroke}" stroke="{stroke}" fill-rule="evenodd" stroke-width=".39" opacity="{alpha}"/></svg>'
def ev(m):
 rec=defaultdict(list)
 def record(name,t,measure,truth):
  rec[name].append([round(t,2),round(measure,3),round(truth,3),round(abs(measure-truth),3)])
 for which in BOX:
  side=which=='侧面'
  block=readj(D/(which+'标线.json'))
  density=5.
  x,t,idx,keys=band(m,90 if side else 0,density=density,size=278.)
  key=np.array([0 if not frontlock(k)else 1 if k.startswith('22 贴')else 2 if k.startswith('24 ')else 3 for k in keys])
  main=np.array([k=='23 耳前长束.L' for k in keys])
  for row in block['rows']:
   y=row[0]
   if not (77.<y<291.):continue
   i=np.argmin(abs(t-y))
   r=idx[i]
   if side:
    if len(row)==3:b,c=row[1:]
    elif len(row)>=4:b,c=row[-2:]
    else:continue
    if y<=285.:
     u=x[main[r]]
     if len(u):
      record('侧面长束前缘',y,u.min()-.5/density,b)
      record('侧面长束后缘',y,u.max()+.5/density,c)
      if 98.<=y<=185.:record('侧面额角长束前缘',y,u.min()-.5/density,b)
    if 100.<y<241. and len(row)>=4:
     u=x[key[r]==1]
     if len(u):record('侧面贴脸束前缘',y,u.min()-.5/density,row[1])
   elif 83.<=y<=208. and len(row)>=3:
    u=x[key[r]>0]
    if len(u)>1:
     record('刘海外缘_画面左',y,u.min()-.5/density,row[1])
     record('刘海外缘_画面右',y,u.max()+.5/density,row[-1])
     if 102.<=y<=162.:
      record('额角外缘',y,u.min()-.5/density,row[1])
      record('额角外缘',y,u.max()+.5/density,row[-1])
 stats={}
 for key,lst in rec.items():
  a=np.array(lst)
  stats[key]={'n':len(a),'窗口':[a[0,0],a[-1,0]],'平均绝对偏差':round(a[:,-1].mean(),3),'中位':round(np.median(a[:,-1]),3),'P95':round(np.quantile(a[:,-1],.95),3),'最大':round(a[:,-1].max(),3)}
 return stats,dict(rec)
def proofs(m,tag,earlier):
 FOLDER.mkdir(parents=True,exist_ok=True)
 for which,box in BOX.items():
  az=0 if which=='正面'else 90
  if earlier is not None:
   Image.fromarray(region(earlier,az,0,params=box)).save(FOLDER/('初稿_'+which+'.png'))
   Image.fromarray(region(earlier,az,1,params=box)).save(FOLDER/('初稿_分色'+which+'.png'))
  for mode in [0,1]:
   Image.fromarray(region(m,az,mode,params=box)).save(FOLDER/(tag+'_'+('分色'if mode else '')+which+'.png'))
  (FOLDER/(which+'标线.svg')).write_text(trace_svg(which),encoding='utf8')
 dk=Model({k:v for k,v in m.items()if frontlock(k)})
 for az,key in [(0,'正'),(39,'斜'),(90,'侧'),(-40,'反')]:
  b=(0.,-70.,173.,226.,563,573)
  Image.fromarray(region(dk,az,1,params=b)).save(FOLDER/(tag+'_单独刘海'+key+'.png'))
def col(title,subtitle,items,hl=False):
 s='<article class="'+('f'if hl else '')+'"><div class="bar">'+title+'<span>'+subtitle+'</span></div>'
 for pic,ref in items:
  src=(FOLDER/(pic+'.png')).absolute().as_uri()
  s+='<div class="shot"><img src="'+src+'">'+(trace_svg(ref,alpha=.83)if ref else '')+'</div>'
 return s+'</article>'
def board(tag='F',archive=True):
 def both(prefix,mark=False):return [(prefix+v,v if mark else None) for v in ['正面','侧面']]
 a=col('标线参考','正面四边面 · 侧面高模',[('Q_正面','正面'),('H_侧面','侧面')])+col('修前','上一轮分束',both('初稿_分色'))+col('修后叠线','保留原批注',both(tag+'_分色',1),True)+col('修后灰模','关闭材质',both(tag+'_'),True)
 out=htmlpage('刘海与长束的交界','上排沿正面标线核对刘海范围，下排检查长束在耳前的转弯位置。每排采用同一正交机位。',a,'<p>浅黄、橙与棕色都属于前脸刘海。青色为中分向下的两条长束，粉紫为耳下的细发。</p><b>红色保留手绘偏差</b>','.shot{position:relative}.shot svg{position:absolute;inset:0;width:100%;height:100%}')
 snap((PIC if archive else TEMP)/'01_标线对照.png',1804,out)
 b=col('刘海','单独正面',[(tag+'_单独刘海正',None)])+col('刘海','单独斜面',[(tag+'_单独刘海斜',None)])+col('组装','正面',[(tag+'_分色正面',None)],True)+col('组装','侧面',[(tag+'_分色侧面',None)],True)
 out=htmlpage('前脸刘海单独成组','7 束主刘海、5 束分梢、2 缕眉侧细发，以及两边的贴脸短束与鬓角，共 18 个独立网格。',b,'<p>隐藏长束和后发时，贴脸短束与鬓角仍然保留在刘海组内。</p><b>按网格对象分色</b>','.shot{display:grid;align-content:center;height:431px;background:#f0efea}.shot img{height:431px;object-fit:contain}')
 snap((PIC if archive else TEMP)/'02_独立刘海.png',1804,out)
if __name__=='__main__':
 name=sys.argv[1];m=load('F')if name=='F'else Model().load(name)
 old=Model().load('root3')
 if 'board' in sys.argv:
  proofs(m,name,old);board(name,name=='F')
 if 'eval' in sys.argv:
  out={}
  for k,u in [('初稿',old),('修后',m)]:
   a,b=ev(u)
   print(k,[(n,z['n'],z['平均绝对偏差'],z['P95'])for n,z in a.items()])
   out[k]=dict(统计=a,逐行=b)
  writej(D/'标线投影检查.json',out)
