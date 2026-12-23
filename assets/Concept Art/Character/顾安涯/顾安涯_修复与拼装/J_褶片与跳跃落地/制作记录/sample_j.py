"""Stagger knee contacts and preserve measured toe roll through takeoff and impact."""
from spring_j import *
import sample_i as pack
from catalog_j import NFR as ALL
def expression(k,t):
 a=dict(hop=20,leap=23,side=20,sit=43,repeat=36)[k]
 b=dict(hop=41,leap=47,side=41,sit=81,repeat=57)[k]
 eye=max(pack.eyelids(t,c) for c in dict(hop=[14.,42.7],leap=[13.,48.2],side=[11.,44.],sit=[29.4,90.],repeat=[16.,59.,100.])[k])
 # Quieter at impact, glance and small smile on release.
 e=block(t,(2,.96,.89,.84),(a-4,.71,.78,.54),(a+6,.82,.80,.62),(b-3,.81,.74,.46),(b+4,.57,.66,.24),(b+20,.89,.88,.72),(ALL[k]-14,1.,1.,.97))
 return np.r_[eye,e]
def pack_action(z,b,kind):
 assert ALL==NFR
 seq,P,Y=action(z,b,kind)
 D=dump_p(P,None)
 D.update(name=kind,exp=np.array([expression(kind,i)for i in range(len(P))]),expressions=pack.EXPRS,Y=Y,scale=SCALE,warm=0,loop=False)
 prev=pack.pose_vars
 try:
  pack.pose_vars=choice
  D.update(pack.subframes(b,kind,D,8))
 finally:pack.pose_vars=prev
 return D
def prepare(items):
 z,b=payload()
 for i in items:
  print('prepare',i,flush=True)
  data=pack_action(z,b,i)
  np.savez_compressed(TMP/('scene_'+i+'.npz'),**data)
  print('  samples',len(data['q']),len(data['subq']),flush=True)
if __name__=='__main__':prepare(sys.argv[1:]or list(ALL))