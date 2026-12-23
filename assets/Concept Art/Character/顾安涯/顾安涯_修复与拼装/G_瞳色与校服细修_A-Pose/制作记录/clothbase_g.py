from geom_g import *
COAT='05 西装与衬衫领'
SKIRT='06 百褶裙 · 18 道'
CHEST='10 左胸袋'
CREST='10 麦穗盾徽'
GLOVE='03 手.'
RING='04 暗银戒 · 左手无名指'
def claytop(m,tag='orig',keys=None,which=()):
 if keys is None:keys=[k for k,a in m.items() if a['mat'] in ('coat','crest','ivory','brass','porcelain','pocket','flap','sewing','edge')]
 v,q,ids=m.flatten(keys)
 v=proj(v)*[1.,1.,-1.]
 for nm,az,el,X,D,T,h,W,H in [
 ('garment',0,0,0,0,535,505,1460,1000),('belly',0,0,0,-42,612,300,1220,1170),
 ('arm',27,7,216,0,536,420,910,1160),('back',179,-4,0,0,529,508,1350,914),
 ('waist',51,5,68,-61,596,280,980,1070),('revers',0,0,0,-39,412,260,1020,1090),('notch',-43,7,1,-31,401,237,966,1070),
 ('profile',76,-4,65,-58,433,268,904,1080),('bicep',-29,5,147,-8,462,242,1154,1054)]:
  if which and nm not in which:continue
  img=show(v,tris(q),W,H,az,el,center=(X,D,-T),height=h)
  save('render/'+tag+'_'+nm,img)
def active_groups(m):
 b=m[COAT];x,y,z=proj(b['v']).T
 for k,f in b['attrs'].items():
  print(k,np.percentile(f,[0,5,65,95,100],axis=0).T.round(3))
def cview():
 m=read_m()
 active_groups(m)
 claytop(m)
if __name__=='__main__':cview()
def rigged():
 m=read_m()
 for file,tag in [('服装与手部绘制坐标','org'),('F_选区','sel')]:
  with np.load(D/(file+'.npz')) as data:
   for name in data:
    k,field=name.split('|')
    m[k].setdefault(tag,{})[field]=data[name].astype(float)
 return m
def dist_to(m,keys,pts):
 if isinstance(keys,str):keys=[keys]
 v,q,c=m.flatten(keys)
 f=tris(q)
 d,i,p=igl.point_mesh_squared_distance(pts,v,f.astype(np.int64))
 return np.sqrt(d),c[f[i,0]],p
def list_gap(m,k=COAT):
 me=m[k]
 rest=me['org']['paintRest']
 v=me['v']
 for others in [[n for n,a in m.items() if a['mat']=='hair'],[SKIRT],[CHEST],[CREST],['01 头型与颈部'],[GLOVE+'L'],['07 衬衣袖口.L'],['08 黄铜校扣 1'],['09 袖扣 1.L'],['08 衬衫瓷扣 1']]:
  d,c,p=dist_to(m,others,v)
  print(others[0],np.percentile(d,[0,1,5,10]).round(3),'near',np.sum(d<1.),np.sum(d<3.),rest[d.argmin()].round(2))
  if others[0].startswith('0') or len(others)==1:continue
  for ix,j in enumerate(others):
   if (c==ix).sum()==0:continue
   w=(c==ix)&(d<3.9)
   if w.any():print(j,np.sum(w),round(d[w].min(),2),rest[w].min(0).round(1),rest[w].max(0).round(1))
def normdata(a):
 return norm(a['v'],tris(a['q']))
