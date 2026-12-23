"""Articulation probes on unguided poses. Failure cases inform conservative limits, not hidden by deleting geometry."""
from clearance_h import *
def exercise(p,bone,axis,deg):
 q=p.copy()
 if axis=='bend':L=rot(q.b.B[bone][:,0],deg)
 elif axis=='roll':L=rot(q.b.B[bone][:,1],deg)
 else:L=rot({'x':X,'y':Y,'z':Z}[axis],deg)
 q.set(bone,q.L.get(bone,E)@L)
 return q.sets()
def ranges(sides=SIDE):
 x={'head':{'x':[-12,12],'y':[-12,12],'z':[-25,-15,15,25]},'neck':{'x':[-5,5],'z':[-12,12]},'upper_chest':{'z':[-12,12],'y':[-9,9],'x':[-6,6]},'spine':{'y':[-6,6],'z':[-8,8]}}
 for s,sg in zip(sides,[1,-1]):
  x.update({'upper_arm.'+s:{'x':[-35.,15.],'y':[-40.*sg,-20.*sg,15.*sg]},'forearm.'+s:{'bend':[-50,-90,-120]},'forearm.roll.'+s:{'roll':[-45,40]},'hand.'+s:{'bend':[-16,16]},'thigh.'+s:{'x':[-24,-18,-12,12],'y':[-12*sg]},'shin.'+s:{'bend':[35,65,90]},'foot.'+s:{'x':[-12,14]},'toe.'+s:{'x':[-12,8]}})
 return x
def problems(cases=None):
 m,b,d,p,g,c=data()
 st=Skin(d);F=dress(b,d)
 base=Pose(b)
 issues=[];check=0
 if cases is None:cases=ranges()
 for part,tests in cases.items():
  for axis,angles in tests.items():
   for z in angles:
    q=exercise(base,part,axis,z)
    r=status(st,wearing(st,q,c,F))
    if r:
     print(part,axis,z,[(i,j,h)for i,j,h,_ in r][:9],flush=True)
     issues.append([part,axis,z,r])
    check+=1
 print('Probes',check,'issues',len(issues));return issues
if __name__=='__main__':writej(TMP/'probes.json',problems())
