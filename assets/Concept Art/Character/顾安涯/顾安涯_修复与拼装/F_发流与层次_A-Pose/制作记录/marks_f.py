"""Compare front-line and side-line constraints with true visible strand edges."""
from parting_eval import *
from collections import defaultdict
def frontlock(k):
 return k.startswith(('22 ','24 '))
def lit(k):
 return k.startswith(('23 ','26 '))
def code(k):
 if k.startswith("22 刘海"):return k[7]+("a" if '分梢' in k else '')
 return {'22 眉':'s','22 贴':'c','24 鬓':'t','23 耳':'M','26 拂':'p','26 掠':'h','26 耳':'n','20 贴':'.'}.get(k[:4],'-')
def band(m,az,density=4.,size=278.,center=None):
 if center is None:center=-30. if az else 0.
 R0=round(size*density)
 B=(0,center,167.,size,R0,R0)
 idx,keys,z=clay(m,az,0,0,B,True)
 i=keys+['empty']
 x=(np.arange(R0)+.5-R0*.5)/density+center
 t=x-center+167.
 return x,t,idx,i
def traces(m,az=0,ask=(83,95,110,126,143,160,175,188,196,202,211,228,247,264)):
 x,t,im,keys=band(m,az)
 y=readj(D/('侧面标线.json'if az else '正面标线.json'))['rows'];ym=np.array([l[0]for l in y])
 for h in ask:
  r=im[np.argmin(abs(t-h))]
  row=y[np.argmin(abs(ym-h))]
  ix=np.flatnonzero(np.r_[True,r[1:]!=r[:-1],True])
  print('%d '%h+' '.join('%s%d~%d'%(code(keys[r[j]]),round(x[j]),round(x[k-1]))for j,k in zip(ix,ix[1:])if code(keys[r[j]])!='-'))
  print('    '+' '.join('%d'%round(v)for v in row[1:]))
def exam(m,tag,mode=1,azs=(0,42,90)):
 box=(0.,-28.,168.,253.,484,550)
 out=[]
 for a in azs:
  out.append(region(m,a,mode,params=box))
 save(tag+('ID' if mode else 'CL'),np.hstack(out))
def reveal(m,tag):
 dk=Model({k:v for k,v in m.items()if frontlock(k)})
 exam(dk,tag+'fan',1)
if __name__=='__main__':
 m=Model().load(sys.argv[1])
 for a in [0,90]:traces(m,a)
