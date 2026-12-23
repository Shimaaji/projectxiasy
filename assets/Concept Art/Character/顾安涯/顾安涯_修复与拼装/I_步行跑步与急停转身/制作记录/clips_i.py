"""Build all preview and export samples with stable spring history."""
from follow_i import *
from bands_i import cohere,history_warm
from pivot_i import special,WINDOW,turn
from link_i import act,linked
CLIPS=list(GAIT)+list(WINDOW)+['link']
def trace(kind,b):
 if kind=='link':return act(b)
 return cycle(kind,b) if kind in GAIT else special(kind,b)
def warm(kind):return 0 if kind in GAIT else 32 if kind=='link' else 20
def history(z,b,kind,seq):
 return history_warm(world(seq),warm(kind),30.,solve,z['controls'],kind in GAIT)
def support(z,seq,kind):
 # Prime both ends where full strides meet the edit boundaries. Keep the measured displacement of each stride.
 n=warm(kind)
 if not n:return adjusted(z,seq,True)
 def block(source,period,sign):
  out=[]
  for j in (range(int(np.ceil(102/period)),0,-1) if sign<0 else range(1,3)):
   delta=(source[period].D['root']-source[0].D['root'])*j*sign
   for p in (source[:period] if sign<0 else source[1:]):
    q=p.copy();q.set('root',D=q.D['root']+delta).sets();out.append(q)
  return out
 pre=block(seq[:n+1],n,-1)
 post=block(seq[-21:],20,1)if kind=='cut'else []
 return adjusted(z,pre+seq+post,False)[len(pre):len(pre)+len(seq)]
def working(z,b,kind):
 seq=trace(kind,b);P=support(z,seq,kind);a=cohere(z['controls'],history(z,b,kind,seq),warm(kind) or len(seq)-1)
 return seq,P,a
def check(sel):
 from lab_i import st_init,report,stats,predict
 z,b=payload();st=st_init(z,b);fixknees(st)
 for item in sel:
  kind,*a=item.split(':')
  seq,P,mot=working(z,b,kind)
  print(kind,flush=True)
  a=([int(k)for k in a]+[0,len(P)])[:2] if a else [0,len(P)]
  out=[]
  for i,(p,u)in enumerate(zip(P,mot)):
   if i not in range(*a):out.append({});continue
   Y=report(st,predict(st,with_delta(z,p,u),scales=SCALE));out.append(Y)
   if Y:print(i+1,i+WINDOW.get(kind,(0,))[0],Y,flush=True)
  stats(out)
if __name__=='__main__':check(sys.argv[1:]or CLIPS)
