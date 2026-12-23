from guide_geodesic import *
from locknames import *
def main():
 v,f,c=done();A=np.load(TMP/'tri_adj.npy')
 assert islands(c,A)[0].all()
 assert len(np.unique(c))==27
 rows=[]
 for i in sorted(np.unique(c)):
  tri=f[c==i]
  J,Q=np.unique(tri.ravel(),return_inverse=True)
  P=v[J]
  rows.append(dict(index=int(i),name=lockname(i),faces=len(tri),vertices=len(J),component=1,
   min=P.min(0).round(4).tolist(),max=P.max(0).round(4).tolist(),colour=tint(np.array([i]))[0].tolist()))
  np.savez(TMP/('split_%d.npz'%i),v=place(P,'h')*K,f=Q.reshape(-1,3).astype('i'))
 assert sum(a['faces'] for a in rows)==len(f)
 writej(D/'10_高模顺发分区.json',dict(说明='原高模登记坐标。沿沟线划分表面，高模脸和发相接处仅近似。标签以共边连通为准。面数之和等于源高模，分区边界开放。',triangles=len(f),hair=26,parts=rows))
 pr=PIC/'发束';pr.mkdir(exist_ok=True,parents=True)
 n=norm(v,f);col=tint(c)
 for name,angles,w,h,mid,H in [('05 高模分束',[(0,0),(79,0),(180,0),(-143,0)],735,1296,(0.,0.,495.),1046.),('06 高模发根',[(0,0),(48,0),(0,90)],842,816,(0,-8.,827.),412.)]:
  pix=[ridges(v,f,n,a,e,w,h,mid,H,col) for a,e in angles]
  cv2.imencode('.png',np.hstack(pix)[:,:,::-1])[1].tofile(str(pr/(name+'.png')))
 np.savez_compressed(D/'高模面序分束.npz',id=c.astype('i1'))
if __name__=='__main__':main()

