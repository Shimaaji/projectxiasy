"""Calibrate the user's annotated profile (raster coordinates) to H and F profiles."""
from flow_core import *
from scipy.optimize import least_squares
from scipy.ndimage import map_coordinates,gaussian_filter
from hashlib import sha256
def register(path,target,scale,x0,y0):
 A=np.asarray(Image.open(path).convert('RGB')).astype('d')
 mask=(A[:,:,0]>195.)&(A[:,:,1]<115.)&(A[:,:,2]<103.)
 B=np.asarray(Image.open(target).convert('RGB')).astype('d')
 y,x=np.indices(A.shape[:2])
 keep=(~(A[:,:,0]>A[:,:,1]+40))&(x>3)&(x<468)&(y>4)
 step=2;py=y[keep][::step];px=x[keep][::step]
 V=A.mean(2)[py,px]
 z=[x0,y0,scale,scale,.94,-1.]
 for r in [1.86,.61]:
  F=gaussian_filter(B.mean(2),r)
  def loss(a):
   xoff,yoff,ax,ay,m,b=a;u=(px-xoff)/ax;v=(py-yoff)/ay
   return V-(map_coordinates(F,[v,u],order=1,mode='nearest')*m+b)
  z=least_squares(loss,z,loss='soft_l1',f_scale=1.6).x
  print('xy offset / scale / gain / lift',np.round(z,5),'abs diff',np.round(np.percentile(abs(loss(z)),[50,95]),3))
 rows=[]
 for j in np.flatnonzero(mask.any(1)):
  line=mask[j];starts=np.where(np.diff(np.r_[False,line,False].astype(int))!=0)[0]
  mid=starts.reshape(-1,2).mean(1)-.5
  depth=(((mid-z[0])/z[2])-294.5)*291./632.-19.
  t=(((j-z[1])/z[3])-315.5)*291./632.+167.
  rows.append([round(t,4),*[round(e,4) for e in depth]])
 return dict(source=path.name,sha256=sha256(path.read_bytes()).hexdigest(),target=target.name,fit=z.tolist(),rows=rows)
if __name__=='__main__':
 p=Path(sys.argv[1])
 a=register(p,PIC/'发束'/'H_侧面.png',.82,-23.,-3.)
 writej(D/'侧面标线.json',a)
 print('t | d profile')
 for r in a['rows'][::15]:print(' '.join('%5.1f'%x for x in r))