"""Sparse linear algebra backend for the standalone Kanzashi run.
No changes to the addon installation or the checkout. Input is the isolated original hair only."""
import os,sys,runpy,numpy as np
from pathlib import Path
tmp=Path(os.environ['GUA_WORK'])
root=Path(os.environ['KANZASHI_SRC'])
sys.path[:0]=[str(tmp/'py313'),str(root)]
from scipy import sparse
from scipy.sparse.linalg import spsolve
from kanzashi import strands
class Algebra:
 def __getattr__(self,name):return getattr(np.linalg,name)
 def solve(self,A,b):
  if not sparse.issparse(A):return np.linalg.solve(A,b)
  M=A.tocsr();x=spsolve(M,b)
  err=np.linalg.norm(M@x-b)/max(np.linalg.norm(b),1.e-14)
  print('KZ matrix size',M.shape,'nonzero',M.nnz,'relative residual',float(err),flush=True)
  assert err<1.e-9
  return x
class SparseArrays:
 linalg=Algebra()
 def __getattr__(self,name):return getattr(np,name)
 def zeros(self,shape,*args,**kwargs):
  if isinstance(shape,tuple) and len(shape)==2 and shape[0]==shape[1] and shape[0]>1000:
   print('sparse matrix',shape,flush=True)
   return sparse.lil_matrix(shape,dtype=float)
  return np.zeros(shape,*args,**kwargs)
strands.np=SparseArrays()
runpy.run_path(str(root/'scripts'/'kanzashi_run.py'),run_name='__main__')

