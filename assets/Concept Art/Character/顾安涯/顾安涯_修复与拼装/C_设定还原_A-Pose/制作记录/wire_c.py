"""Orthographic hidden-line drawings from the re-opened quads; no shader wireframe diagonals."""
from after_gu import *
OUT=PIC/'拓扑'
def wire(m,keys,w,h,cam):
 cen,ht,az,el=cam
 v,q,lab=m.flatten(keys);p=project(v,w,h,az,el,cen,ht)
 f=tris(q);ind,z,b=zrender(p,f,w,h)
 mask=ind>=0;i=ind[mask];u=b[mask]
 # Distance to either boundary edge. The 0-2 diagonal is purposefully not drawn.
 pts=p[f,:2];d=np.linalg.norm(np.roll(pts,1,axis=1)-np.roll(pts,-1,axis=1),axis=2)
 a,b1,c1=np.moveaxis(pts,1,0)
 area=np.abs((b1[:,0]-a[:,0])*(c1[:,1]-a[:,1])-(b1[:,1]-a[:,1])*(c1[:,0]-a[:,0]))
 dh=area[:,None]/np.maximum(1.e-9,d)
 dh[:len(q),1]=1.e7;dh[len(q):,2]=1.e7
 D=(u*dh[i]);D[(i<len(q)),1]=1.e6;D[(i>=len(q)),2]=1.e6
 edge=ramp(D.min(1),1.02,.02)
 n=norm(v,f);l=mat(az,el)@unit(np.array([-.46,-.73,.76]));nd=n@l
 base=np.array([[189,191,158],[217,196,177],[190,204,206],[205,181,133]])
 ids=np.array([{'A':1,'B':3,'C':0,'D':2,'E':2,'F':1,'G':0,'H':3}[m[k]['atlas'][0]] for k in keys])
 iid=ids[lab[f[i,0]]]
 fill=base[iid]*(.768+.34*(nd[f[i]]*u).sum(1)[:,None])
 ink=np.array([43.,51.,46.])
 pic=np.full((h,w,3),[245,243,238],dtype='u1')
 pic[mask]=np.clip(fill+(ink-fill)*edge[:,None]*.84,0.,255.).astype('u1')
 return Image.fromarray(pic)
def uvimage(m,k):
 d=np.vstack([a['uv'] for a in m.values() if a['atlas']==k])
 res=2048
 canvas=np.zeros((res,res,4),dtype='u1')
 uv=(d*[res,-res]+[0,res])*8.
 # Primary UV layouts only, in the same origin convention as the saved PNGs.
 cv2.polylines(canvas,np.rint(uv).astype('i'),True,(251,255,249,183),1,cv2.LINE_AA,shift=3)
 Image.fromarray(canvas).save(OUT/(k+'.png'))
def make():
 OUT.mkdir(exist_ok=True,parents=True)
 j,m=load_saved()
 shots=[
 ('01 头型',[k for k in m if m[k]['mat']=='face'],(1410,1530),((0,-5,1071),207,26,1)),
 ('02 刘海',[k for k in m if m[k]['mat']=='hair'],(1670,1590),((0,-11,1093),221,21,8)),
 ('03 发尾',[k for k in m if m[k]['mat']=='hair'],(1640,1460),((0,94,697),317,168,0)),
 ('04 衣领',[k for k in m if m[k]['atlas'][0] in 'ADH'],(1590,1472),((0,0,885),234,16,1)),
 ('05 袖口和手',list(m),(1577,1450),((264,8,612),168,29,0)),
 ('06 百褶裙',[k for k in m if m[k]['mat']=='skirt'],(1640,1504),((0,0,595),305,36,-4)),
 ('07 鞋袜',[k for k in m if m[k]['atlas'][0] in 'FG'],(1480,1430),((86,-12,69),153,44,17)),
 ('08 额前分缝',[k for k in m if m[k]['mat']=='hair'],(1550,1400),((0,2,1143),190,25,54)),
 ('09 袖山与肘褶',[k for k in m if m[k]['mat']=='coat'],(1250,1536),((141.,0.,823),237,7,2)),
 ('10 膝部与短袜',[k for k in m if m[k]['mat']=='legs'],(1296,1550),((0,0,258),427,4,3))]
 for title,keys,size,cam in shots:
  wire(m,keys,*size,cam).save(OUT/(title+'.png'))
 for k in groups:uvimage(m,k)
 writej(TMP/'proof_origin.json',dict(sha256=j['sha256'],wireframes=[d[0] for d in shots],atlases=list(groups)))
if __name__=='__main__':make()
