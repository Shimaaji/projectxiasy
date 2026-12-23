"""Measure the saved UV loops again and render the actual root-to-tip V field."""
from charts_f import *
from geometry_boards import htmlpage,columns,snap
from parting_eval import keyshade
import shapely as sh
from scipy.sparse.csgraph import connected_components
from PIL import Image
from scipy.spatial.distance import cdist
def atlas(m):
 p=haironly(m)
 uv=np.concatenate([a['uv']for a in p.values()])
 ix=np.repeat(np.arange(len(p)),[len(a['q'])for a in p.values()])
 assert uv.min()>=0 and uv.max()<=1.0 and corners(uv).min()>0
 uv=uv*4096
 polygons=sh.polygons(uv)
 assert sh.is_valid(polygons).all()
 tree=sh.STRtree(polygons)
 i,j=tree.query(polygons,predicate='intersects')
 take=i<j;i=i[take];j=j[take]
 # Only a common segment or point is allowed. Include every quad pair in each island.
 touch=sh.touches(polygons[i],polygons[j]);over=int((~touch).sum())
 print('interior overlaps',over,flush=True)
 assert over==0
 count,ids=connected_components(coo_matrix((np.ones(len(i)),(i,j)),shape=(len(ix),len(ix))),directed=False)
 icons=[]
 labels=list(p)
 regions=defaultdict(lambda:[0,0])
 curves=[]
 for n in range(count):
  inds=np.flatnonzero(ids==n)
  key=labels[ix[inds[0]]]
  assert len(np.unique(ix[inds]))==1
  shape=sh.coverage_union_all(polygons[inds])
  assert shape.is_valid and shape.geom_type=='Polygon',key
  points=np.array(shape.exterior.coords)
  for ring in shape.interiors:assert len(ring.coords)<1
  curves.append(shape)
  col=keyshade(key)
  fill='rgb('+','.join(str(int(round(c))) for c in col)+')'
  icons.append('<path d="M'+' '.join('%.2f %.2f'%(x,4096-y)for x,y in points)+'Z" fill="'+fill+'" stroke="#1c3e37" stroke-width="2"/>')
  regions[p[key]['zone']][0]+=1;regions[p[key]['zone']][1]+=len(inds)
 assert count==156,count
 d=sh.distance(np.array(curves)[:,None],np.array(curves)[None,:]);np.fill_diagonal(d,1.e9)
 lines=['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 4096 4096"><rect width="4096" height="4096" fill="#f0efea"/>']+icons+['</svg>']
 (PIC/'发束'/'发色UV.svg').write_text(''.join(lines),'utf8')
 print('connected',count, 'minimum gap',d.min(), flush=True)
 a,b=[np.asarray(Image.open(path/'贴图'/'I_面部光影.png'))for path in [PE,DEST]]
 delta=np.sum(a!=b,axis=(0,1)).tolist();assert sum(delta[:2])==0
 same=[]
 for path in sorted(TX.glob('*.png')):
  src=PE/'贴图'/path.name
  if src.exists() and src.read_bytes()==path.read_bytes():same.append(path.name)
 assert len(same)==10
 report=dict(sha256=readj(TMP/'readF.json')['sha256'],primary='UVMap',islands=int(count),quads=len(ix),pairsWithInteriorOverlap=over,pairsChecked=len(i),nonPositiveJacobianCorners=int(np.sum(corners(uv)<=0)),minChartDistancePixels=float(d.min()),borderPixels=float(min(uv.min(),4096-uv.max())),areaCoverage=float(sh.area(polygons).sum()/4096**2),zoneCounts=dict(regions),faceChannelChangesRGBA=delta,unchangedTextures=same)
 writej(D/'09_贴图与UV复验.json',report)
 return report
def flowfield(m,view):
 keys=paths(m);body=[k for k in m if k not in keys]
 v,q,ids=m.flatten(keys+body)
 xx=proj(v)
 if view==0:box=(0,-42.,174.,287.,925,945)
 if view==90:box=(0,-18.,174.,292.,925,945)
 if view==180:box=(0,55.,441.,846.,766,1210)
 x,d,y,span,w,h=box
 pr=project(v,w,h,view,0,inv(np.array([x,d,y])),span/KX)
 uvs=np.concatenate([m[k]['uvs']['矩形'][:,:,1]if k in keys else np.zeros_like(m[k]['q'],float)for k in keys+body])
 face=tris(q);tri=tris(np.arange(q.size).reshape(q.shape))
 assert np.array_equal(q.ravel()[tri],face)
 index,z,b=zrender(pr,face,w,h)
 visible=index>=0
 n=unit(np.einsum('ijk,ij->ik',norm(v,face)[face[index[visible]]],b[visible]))@mat(view,0)
 vdot=np.maximum(0.,n@unit(np.array([-.56,-.74,.96])))
 active=ids[face[index[visible],0]]<len(keys)
 val=np.sum(uvs.ravel()[tri[index[visible]]]*b[visible],axis=-1)
 cols=np.array([[44.,100.,102.],[72.,145.,142.],[155.,183.,154.],[236.,200.,129.],[227.,149.,89.]])
 col=np.array([np.interp(1.-val,np.arange(5)/4.,c)for c in cols.T]).T
 fade=np.abs(val*10.-np.round(val*10.))
 val2=.53*np.exp(-(fade/.055)**2)
 col=col*(1.-val2[:,None])+val2[:,None]*np.array([250.,247.,231.])
 col[~active]=[204.,203.,194.]
 pix=np.full((h,w,3),[240,239,234],'u1')
 pix[visible]=np.clip((.69+.36*vdot[:,None])*col,0.,255.).astype('u1')
 Image.fromarray(pix).save(PIC/'发束'/('发流_'+str(view)+'.png'))
def proof():
 m=load('F')
 report=atlas(m)
 for ang in [0,90,180]:flowfield(m,ang)
 def part(head,caption,file):
  return '<article class="f"><div class="bar">'+head+'<span>'+caption+'</span></div><img src="'+(PIC/'发束'/file).as_uri()+'"></article>'
 a=part('独占 UVMap','4,096 × 4,096','发色UV.svg')+part('正面发流','矩形 · V','发流_0.png')+part('侧面发流','矩形 · V','发流_90.png')
 bottom='<p>左图按实际 UV 岛分色，包含贴头发底。中、右两图用白线标出每束长度的十分位，尖端色带彼此错开。</p><b>发根　<span class="gradient"></span>　发梢</b>'
 css='main{grid-template-columns:repeat(3,minmax(0,1fr))}article img{height:607px;object-fit:contain}.gradient{display:inline-block;width:165px;height:15px;background:linear-gradient(90deg,#2c6466,#48918e,#9bb79a,#ecc881,#e39559)}'
 snap(PIC/'09_发束UV与方向.png',1920,htmlpage('发色与顺发纹理的两套坐标','156 个独立 UV 岛，未检出重叠。顺发纹理按各束的真实弧长展开，深青色是根部，橙色是发梢。',a,bottom,css))
 a=columns([(name,label,'f' if i==0 else '',[PIC/'分色检查'/(file+'.png')]) for i,(name,label,file) in enumerate([('设定光色','默认','基准'),('侧光','左前方','左窗'),('逆光','后上方','反打'),('基础光色','原画光色 0','基础光色')])])
 snap(PIC/'13_光向与层次.png',1850,htmlpage('光向变化下的发束层次','同一材质与机位。第二、三列只改变主光方向，最后一列将场景的「原画光色」调到 0。',a,'<p>可在材质共用的总控节点组调整方向。投影与近场遮蔽按静态分束计算。</p><b>Cycles · 正交</b>'))
if __name__=='__main__':proof()
