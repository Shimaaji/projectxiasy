"""Numerical rig plan to Blender-neutral arrays. Transform curves are sampled in metres."""
from drape_h import *
def meta(m,b,d,p,g,c):
 st=Skin(d)
 w0=st.w.copy()
 used=np.bincount(st.I[st.w>0],minlength=len(b.names))
 head={k:dict(head=b.a[k]*.001,tip=b.tip[k]*.001,parent=b.P[k],z=b.B[k][:,2],group=b.cat[k],deform=bool(used[j]),basis=b.B[k])for j,k in enumerate(b.names)}
 shape={k:dict(bone=driver_target(k),formula=expression(k))for k in c}
 record=dict(bones=head,names=b.names,weights={k:[sl.start,sl.stop]for k,sl in st.s.items()},controls=g.springs,keys=shape,pose=dict(q=p.angles(),t=p.locations()),amount=shape_weights(p))
 writej(TMP/'rig.json',record)
 hold=bound(st,p,c)
 np.savez(TMP/'weights.npz',weight=w0.astype('f'),idx=st.I.astype('i'),base=st.v*.001,target=hold*.001,**{k:val*.001 for k,val in c.items()})
 save_v(st,hold,'target')
 print('nodes',len(b.names),'skinned',sum(used>0),'supports',len(g.springs),'mesh',len(m))
 print('target',*[status(st,hold,j)for j in [0,1,2]])
 print('rest',np.max(abs(w0.sum(1)-1.)),status(st,st.v))
if __name__=='__main__':
 m,b,d,p,g=make();c=corrections(d,p,True)
 meta(m,b,d,p,g,c)
