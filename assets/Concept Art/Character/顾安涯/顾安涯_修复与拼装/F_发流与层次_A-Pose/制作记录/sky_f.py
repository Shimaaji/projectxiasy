from polar_f import *
def detail(m,an=[90,80,75,70,65,60,-90,-80,-75,-70]):
 for a in an:
  ids,k,z=clay(m,a,0,0,(0,-72.,118.,110.,550,550),True)
  pairs={}
  for j,q in enumerate(ids):
   v=np.flatnonzero(q>=0);b=np.flatnonzero(np.diff(v)>1)
   for i in b:
    name=(k[q[v[i]]],k[q[v[i+1]]])
    pairs.setdefault(name,[]).append((j/5+63,(v[i+1]-v[i]-1)/5))
  if len(pairs):print(a,[(name,int(val[0][0]),int(val[-1][0]),round(float(max(x[1]for x in val)),2)) for name,val in pairs.items() if len(val)>1])
if __name__=='__main__':detail(Model().load(sys.argv[1]))