"""Visible high-resolution reference points to closest saved triangle, with separate head and body scans."""
from compare_gu import *
def stats(d):
 return dict(samples=len(d),median_mm=round(float(np.median(d)),3),p95_mm=round(float(np.quantile(d,.95)),3),p99_mm=round(float(np.quantile(d,.99)),3),max_mm=round(float(d.max()),3))
def evaluate():
 j,m=load_saved();result={}
 for code in ['b','h']:
  v,f=reference(code,True);V,F=rep(m,code)
  points=[]
  C=(0,20,500) if code=='b' else (0,18,940)
  ht=1040 if code=='b' else 540
  w,h=(820,1100) if code=='b' else (710,1120)
  for az in range(0,360,45):
   P=project(v,w,h,az,0,C,ht)
   ids,zb,b=zrender(P,f,w,h)
   y,x=np.nonzero((ids[::6,::6]>=0));y*=6;x*=6
   xyz=(v[f[ids[y,x]]]*b[y,x,:,None].astype(float)).sum(1)
   points.append(xyz)
  p=np.vstack(points);x,y,z=p.T;X=abs(x)
  d2,nearest,proj=igl.point_mesh_squared_distance(p,V.astype(float),F.astype(np.int64))
  d=np.sqrt(d2)*MM
  sets=({'ankle_and_shoe':z<166,'lower_leg':(z>=166)&(z<475),'hand_and_cuff':(X>195)&(z<710),'hem_and_skirt':(X<=165)&(z>=475)&(z<665),'upper_garment':(z>=665)&(z<951)&(X<=165),'sleeve':(X>165)&(z>=710),'body_below_collar':z<951}
   if code=='b' else {'head_above_chin':z>=996,'lower_face':(z>998)&(z<1058)&(y<-28)&(X<44),'crown':z>=1135,'rear_below_chin':(z<996)&(y>0),'front_below_chin':(z<996)&(y<0)})
  for k,mask in sets.items():
   result[k]=stats(d[mask]);print(k,*(result[k].values()))
  del v,f,P
 writej(D/'09_高模表面采样.json',dict(file=j['file'],sha256=j['sha256'],method='8 horizontal orthographic views, one in six pixels each axis. Registered reference surface to nearest saved triangle of the same scan family. Unsigned and one-way. Visible points may repeat across angles. Groups may overlap. Head includes hair. Body evaluated separately without hair.',results=result))
if __name__=='__main__':evaluate()
