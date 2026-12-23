"""Articulated clearance on the thigh side of the pleats. Form keys precede the secondary field."""
from turn_h import *
TAGS={'front':'前侧抬褶','out':'两侧让开','back':'后褶抬起'}
def dress(b,d):
 a=d.m[SKIRT];x,y,z=a['v'].T
 records={}
 for s,sg in zip(SIDE,[1,-1]):
  name='thigh.'+s
  basis=b.B[name]*length(b.d(name))
  for tag,axis,direction,dead,ref in [('front',1,-1.,24.,100.),('back',1,1.,35.,100.),('out',0,sg,19.,110.)]:
   i,j,k=basis[axis]*2.*direction/ref
   f=f'({i:.8f}*(x*y-w*z)-({j:.8f})*(x*x+z*z)+({k:.8f})*(y*z+w*x)-{dead/ref:.8f})'
   expr=f'min(1.8,max(0.,{f}))'
   G=R(z,899.,671.)**.775
   if tag=='out':
    w=G*R(sg*x,56.,166.)
    a1=np.stack([.51*sg*w,.017*w*np.sign(y),.13*w],1)
   else:
    w=G*R(x*sg,-65.,67.)*R((y-8.)*direction,-12.,81.)
    a1=np.stack([.064*sg*w,.586*direction*w,.169*w],1)
   records[TAGS[tag]+'.'+s]=dict(delta=ref*a1*.001,bone=name,formula=expr)
 return records
def used(F,p):
 q=p.angles();r={}
 for k,s in F.items():
  w,x,y,z=q.get(s['bone'],[1,0,0,0])
  r[k]=eval(s['formula'],{},dict(w=w,x=x,y=y,z=z))
 return r
def wearing(st,p,c,F):
 v=st.v.copy()
 for block,shapes,factors in [(COAT,c,shape_weights(p)),(SKIRT,F,used(F,p))]:
  if block not in st.s:continue
  for k,x in factors.items():
   if x<=0:continue
   v[st.s[block]]+=x*(shapes[k] if block==COAT else 1000.*shapes[k]['delta'])
 return st.warp(p,v)
def sample_test(d,g,c,seq,n=3,save='',cyc=True,verbose=False,physics=True,ids=None,split=0):
 st=Skin(d)if ids is None else pick(d,ids);F=dress(d.b,d)
 states,A=with_motion(g,seq,cyc)
 if physics:stats(seq,g,A)
 else:states=seq
 log={};worst={}
 for i,q in enumerate(states):
  if i%n:continue
  t=wearing(st,q,c,F)
  if save:save_v(st,t,save+str(i+1))
  r=status(st,t,split)
  if verbose:print(i+1,*[q.at('hand.'+s).round().astype(int) for s in SIDE],r)
  for a,b,h,x in r:
   if (a,b) not in log:log[a,b]=[]
   log[a,b].append(i+1)
   if h>worst.get((a,b),(-1,))[0]:worst[a,b]=(h,i+1,x)
 if not log:print('clear',len(states[::n]))
 for k,t in log.items():print(k,'n',len(t),'first',t[0],'last',t[-1],'worst',worst[k])
 return states,A
def save_f(b,d):
 F=dress(b,d)
 np.savez(TMP/'protection.npz',**{k:v.pop('delta')for k,v in F.items()})
 writej(TMP/'support.json',F)
if __name__=='__main__':
 m,b,d,p,g,c=data()
 save_f(b,d)
 seq=clip2(b,g);sample_test(d,g,c,seq,int(sys.argv[1]),'rise'if 'save'in sys.argv else '')
