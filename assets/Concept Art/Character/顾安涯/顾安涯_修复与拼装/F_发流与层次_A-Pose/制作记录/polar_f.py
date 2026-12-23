from cross_f import *
CENT=169.
def polar(v,sg=1):
 return np.stack([np.degrees(np.arctan2(sg*v[...,0],CENT-v[...,2])),v[...,1],np.hypot(v[...,0],CENT-v[...,2])],-1)
def unpolar(p,sg=1):
 ang,d,r=np.moveaxis(p,-1,0);a=np.radians(ang)
 return xyz(sg*r*np.sin(a),d,CENT-r*np.cos(a))
def sect(v,f,angle,sg=1):
 sa,ca=sin(radians(angle)),cos(radians(angle))
 tmp=xyz(v[:,0]*sg*ca-(CENT-v[:,2])*sa,v[:,1],v[:,0]*sg*sa+(CENT-v[:,2])*ca)
 if not f.size:return np.zeros((0,2,2))
 seg=slice3(tmp,f,0.,axis=0,segments=True)[:,:,1:]
 return seg[(seg[:,:,1].max(1)>35.) & (seg[:,:,0].min(1)<-5)]
def chartgroups(m,sg,base='Q',include=True):
 g={}
 if include:
  v,f=rawq()
  p=np.load(TMP/'h_high.npz')
  if base=='H':
   v=proj(place(p['v'],'h'))
   f=p['f'];f=f[(v[f[:,0],2]<300.)&(v[f[:,0],1]<0.)]
   v,f,_=split(v,f)
  g['Tripo']=v,f
 for k,a in m.items():
  if (k.startswith(('20 ','01 ','21 后发 06','25 ','22 ','23 ','26 ','24 '))) and not k.endswith('.'+('L'if sg<0 else 'R')):
   g[k]=proj(a['v']),tris(a['q'])
 return g
def plotpolar(m,sg=1,tag='ang',base='Q',curves=None):
 data=chartgroups(m,sg,base)
 sheets=[]
 for angle in [.4,7.,14.,23.,32.,43.,54.,67.,79.,89.,98.,106.,113.,120.,130.]:
  panel=np.full((270,450,3),[248,245,238],'u1')
  def screen(d,r):
   return int(round((d+121.)*4)),int(round((122.-r)*4))
  for j in range(-120,-10,10):
   cv2.line(panel,screen(j,125.),screen(j,40.),(233,229,225),1)
  for j in range(60,125,10):
   cv2.line(panel,screen(-122.,j),screen(0.,j),(218,216,214),1)
  for key,(v,f) in data.items():
   seg=sect(v,f,angle,sg)
   c=([185,197,208] if key=='Tripo' else [141,113,76] if key.startswith('01 ') else (np.array(keyshade(key))*.84).astype(int))
   for a,b in seg:
    cv2.line(panel,screen(*a),screen(*b),tuple(map(int,c)),6 if key=='Tripo' else 2,cv2.LINE_AA)
  cv2.putText(panel,str(int(angle)),(10,24),cv2.FONT_HERSHEY_SIMPLEX,.61,(22,48,50),1,cv2.LINE_AA)
  panel[0,:]=160;panel[:,0]=160;sheets.append(panel)
 save(tag,np.vstack([np.hstack(sheets[i:i+3]) for i in range(0,len(sheets),3)]))
if __name__=='__main__':plotpolar(Model().load(sys.argv[1]),int(sys.argv[2]),sys.argv[3],sys.argv[4])
