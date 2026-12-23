from clothbase_g import *
def encode(m,keys,name):
 out={}
 for ix,k in enumerate(keys):
  a=m[k]
  data={'v':a['v']*K,'q':a['q'],'uv':a['uv']}
  for h,j,d in [('attrs','a_',a.get('attrs',{})),('uvs','u_',a.get('uvs',{})),('sel','g_',a.get('sel',{}))]:
   for n,f in d.items():
    if (h,n)!=('uvs','UVMap'):
     data[j+n]=f
  for j,t in data.items():out[str(ix)+'_'+j]=np.ascontiguousarray(t,dtype='i' if j=='q' else 'f')
 np.savez(TMP/(name+'.npz'),keys=keys,**out)
if __name__=='__main__':
 m=Model().load('tailored')
 encode(m,[COAT],'suit')