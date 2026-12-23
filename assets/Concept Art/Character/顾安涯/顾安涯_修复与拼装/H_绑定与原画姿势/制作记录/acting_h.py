from simulate_h import *
def deg(M):return np.round(Rot.from_matrix(M).as_rotvec(degrees=True),2)
def fingers(p,ss,levels='half'):
 b=p.b;suf='.'+ss;sg=1 if ss=='L' else -1
 if isinstance(levels,str):
  levels={
   'open':[(4,9,6,0),(5,8,4,6),(6,9,5,1),(7,10,7,-4),(9,13,6,-7)],
   'fold':[(20,26,16,-5),(42,66,28,9),(48,68,36,2),(51,71,38,-2),(51,69,38,-8)],
   'half':[(16,16,8,4),(21,32,14,8),(28,36,18,2),(30,41,21,-2),(30,42,21,-6)],
   'chin':[(26,18,12,8),(8,37,28,8),(41,65,35,3),(43,65,38,-1),(44,63,37,-6)],
   'rest':[(0,0,0,0)]*5
  }[levels]
 for name,(a,d,e,splay,*roll) in zip(FNAMES,levels):
  for i,ang in enumerate([a,d,e]):
   k=name+f'.0{i+1}'+suf
   T=b.B[k]
   m=T@rot(Z,sg*splay if i==0 else 0.)@rot(X,-ang)@rot(Y,(sg*roll[0] if i==0 and len(roll) else 0))@T.T
   p.set(k,m)
 return p
def low(p,ss,x=218,y=-4,z=832,spin=27,f='half'):
 sg=1 if ss=='L' else -1; b=p.b;u='upper_arm.'+ss;src=p.at(u)
 w=np.array([x*sg,y,z],float)
 # A touch of elbow flexion, forearm carried beside the jacket
 p.arm_ik(ss,w,[320*sg,260,1060],None,twist=sg*spin)
 fingers(p,ss,f);return p
def stand(p,delta=0.0,shift=0.):
 p.set('hips',euler(0.,.15,0),np.array([shift,0,-1.6+delta])).sets()
 p.leg_ik('L',np.array([57.,11.,95.]),np.array([4.,-495.,498.]),rot(Z,-9.))
 p.leg_ik('R',np.array([-58.,50.,95.]),np.array([-25.,-495.,498.]),rot(Z,1.))
 return p.sets()
def gesture(p,lean=1.):
 p.set('spine',euler(.85,0.,0.) if lean else E)
 p.set('chest',euler(-.32,.35,1.1) if lean else E)
 p.set('upper_chest',euler(.31,-1.22,-.36) if lean else E)
 p.set('neck',euler(.41,-2.8,.35) if lean else E)
 p.set('head',euler(1.3,-5.3,-1.55) if lean else E)
 p.set('clavicle.L',euler(0,1.4,-8.3))
 p.set('clavicle.R',euler(0,-1.4,1.2))
 return p.sets()
def thought(p,hand=(0,-157.,1266),pole=(133,-76,1083),hl=(.21,.259,.94),hn=(.33,-.951,-.023),upper=0.,split=1.,f='chin'):
 b=p.b
 hh='hand.L'
 orient=axis_frame(np.asarray(hl),np.asarray(hn))@b.B[hh].T
 p.arm_ik('L',np.asarray(hand),np.asarray(pole),orient,wrist_split=split,upperRoll=upper)
 fingers(p,'L',f)
 return p.sets()
def scene0(b):
 p=Pose(b);stand(p);gesture(p);low(p,'R');thought(p)
 return p
def summary(p):
 for k in ['thigh.L','shin.L','foot.L','thigh.R','shin.R','foot.R','clavicle.L','upper_arm.L','forearm.L','forearm.roll.L','hand.L','upper_arm.R','forearm.R','hand.R','head','index.01.L','index.02.L']:
  print(k,p.at(k).round(1),p.end(k).round(1),deg(p.L.get(k,E)))
 print('chin',p.at('head',[0,-70.69,1391.29]))
 for finger in FNAMES:print(finger,' '.join(map(str,[np.round(p.end(finger+f'.0{j}.L'),1)for j in [1,2,3]])))
def checks(bd,f):
 sk=Skin(bd)
 v=sk.warp(f)
 model=sk.model(v)
 cr=inspect(model,0,False)
 for (key,other),(P,_,faces) in cr.items():
  a,b=[sk.m[k]['v'][ids].mean((0,1)) for k,ids in zip([key,other],faces.transpose(1,0,2))]
  print(key,other,len(P),brief(P),a.round().astype(int),b.round().astype(int))
 return model
if __name__=='__main__':
 m,b,bd,sk=sample()
 p=scene0(b);summary(p)
 model=checks(bd,p)
 p.write(TMP/'pose0.json')
