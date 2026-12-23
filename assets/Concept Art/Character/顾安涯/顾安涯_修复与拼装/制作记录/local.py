from parts import *
def contact(tag='test',field=None,diag=3,summarize=10):
 a=np.load(TMP/(tag+'.npz'))
 v,f,ids,loc,pairs,names=[a[k] for k in ['v','f','ids','local','pairs','names']]
 v/=K
 reports={}
 for ia,ib in np.unique(ids[pairs],axis=0):
  na,nb=names[ia],names[ib]
  if field and not (na.startswith(field) or nb.startswith(field)):continue
  p=pairs[(ids[pairs[:,0]]==ia)&(ids[pairs[:,1]]==ib)]
  q=v[f[p]].mean((1,2))
  k=cKDTree(q).query_pairs(diag,output_type='ndarray')
  n,c=sparse.csgraph.connected_components(sparse.coo_matrix((np.ones(len(k)),k.T),shape=(len(q),)*2),directed=False)
  print(na,nb,len(q),n,'clusters',q.min(0).round(2),q.max(0).round(2))
  if n>1:
   for i in np.argsort(-np.bincount(c))[:summarize]:
    x=q[c==i];print(len(x),x.min(0).round(1),x.max(0).round(1))
  reports[(na,nb)]=(q,p)
 return reports
if __name__=='__main__': contact(*sys.argv[1:])
