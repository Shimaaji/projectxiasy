"""Portable numeric snapshot of the earlier model. No Python object arrays in the archive."""
import json,numpy as np
from parts import Model,D
from hashlib import sha256
SRC=D/'C_编辑基准.npz'
def freeze(m):
 arrays={}
 def encode(value):
  if isinstance(value,np.ndarray):
   key='a%d'%len(arrays)
   arrays[key]=value
   return {'@':key}
  if isinstance(value,dict):return {k:encode(w) for k,w in value.items()}
  if isinstance(value,list):return [encode(w) for w in value]
  if isinstance(value,tuple):return [encode(w) for w in value]
  if isinstance(value,np.generic):return value.item()
  return value
 info=encode(m)
 arrays['structure']=np.array(json.dumps(info,ensure_ascii=False))
 np.savez_compressed(SRC,**arrays)
def source():
 with np.load(SRC,allow_pickle=False) as d:
  def decode(value):
   if isinstance(value,dict):
    if list(value.keys())==['@']:return d[value['@']]
    return {k:decode(w) for k,w in value.items()}
   if isinstance(value,list):return [decode(w) for w in value]
   return value
  return Model(decode(json.loads(str(d['structure']))))
if __name__=='__main__':
 original=Model().load('final')
 freeze(original)
 restored=source()
 assert list(restored)==list(original)
 def same(a,b):
  if isinstance(a,np.ndarray):return np.array_equal(a,b)
  if isinstance(a,dict):return set(a)==set(b) and all(same(a[k],b[k]) for k in a)
  if isinstance(a,(list,tuple)):return len(a)==len(b) and all(same(x,y) for x,y in zip(a,b))
  return a==b
 assert same(original,restored)
 print('Source arrays and metadata exact',len(restored),SRC.stat().st_size,sha256(SRC.read_bytes()).hexdigest())
