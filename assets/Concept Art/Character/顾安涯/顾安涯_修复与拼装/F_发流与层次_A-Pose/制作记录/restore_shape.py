"""Checkpoint for centre-line and section edits. Contains no pickled data."""
from charts_f import *
def main(action):
 saved=D/'定稿发束.npz'
 if action=='freeze':
  m=Model().load('bridge2');keys=paths(m)
  np.savez_compressed(saved,names=keys,**{'p'+str(i):m[k]['v']for i,k in enumerate(keys)})
  return
 m=load('E')if action=='load'else Model().load('bridge2')
 errors={}
 with np.load(saved,allow_pickle=False) as f:
  keys=f['names'].tolist()
  assert keys==paths(m)
  for i,k in enumerate(keys):
   v=f['p'+str(i)]
   assert np.isfinite(v).all()and v.shape==m[k]['v'].shape
   if action=='load':m[k]['v']=v
   errors[k]=round(float(length(m[k]['v']-v).max()*K*1000.),7)
 print('Maximum vertex delta mm',max(errors.values()),flush=True)
 writej(D/'复建偏差.json',errors)
 if action=='load':m.dump('bridge2',False)
 writej(D/'02_接缝可见度.json',visweights(m,False))
if __name__=='__main__':main(sys.argv[1])
