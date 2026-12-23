from clay_f import *
import copy
from flow_core import *
from reference_f import *
from fit_f import *
def smallbox(az):
 e=0
 if az==0:return (0,-38.,168.,292.,640,668)
 if az==90:return (0,-21.,168.,292.,640,668)
 if az==44:return (0,-24.,159.,288.,640,668)
 return (0,-7.,133.,298.,650,668)
def keyshade(k):
 if k.startswith('22 贴'):return [222,128,81]
 if k.startswith('23 耳'):return [61,169,162]
 if k.startswith('26 耳'):return [220,92,137]
 if k.startswith('26 '):return [141,118,181]
 if k.startswith('22 眉'):return [169,168,90]
 if k.startswith('24 '):return [178,114,83]
 if k.startswith('22 '):
  pal=[[229,207,142],[223,175,119],[204,143,121],[228,188,94],[194,193,130],[168,193,136],[203,196,144]]
  return (np.array(pal[int(k[7])-1])*(1.03 if '分梢' in k else .94)).tolist()
 if k.startswith(('21 ','25 ','27 ','28 ')):return [142,157,171] if k.startswith('21 ') else [117,135,150]
 if k.startswith('20 '):return [97,89,76]
 return [211,204,190]
def region(m,az,mode=1,el=None,params=None):
 box=params or smallbox(az);e=0 if az!=92 else 90;az=az if az!=92 else 0
 if el is not None:e=el
 flat=clay(m,az,e,0,box)
 if not mode:return flat
 ids,keys,z=clay(m,az,e,0,box,ids=True);ok=ids!=-1
 col=np.array([keyshade(k) for k in keys])[ids[ok]]
 div=np.array([212.,204.,182.]) if False else np.where(np.array([m[k]['mat']=='hair' for k in keys])[ids[ok]][:,None],np.array([212.,204.,182.]),np.array([157.,164.,151.]))
 flat[ok]=np.clip(flat[ok]/div*col,0.,255).astype('u1')
 return flat
def rawpart(az,src='Q',mode=1,el=None,params=None):
 box=params or smallbox(az);x,d,y,span,w,h=box
 e=90 if az==92 else 0
 if el is not None:e=el
 az=0 if az==92 else az
 if src=='Q':
  v,f=raw('h0');face=comp(f)[f[:,0]]
  ids=np.full(len(f),40)
  ids[face==0]=np.load(TMP/'classified.npz')['tag']
 else:
  p=np.load(TMP/'h_high.npz');v=p['v'];f=p['f'];ids=np.load(TMP/'高模面序分束.npz')['id']
 v=place(v,'h')
 p=project(v,w,h,az,e,inv(np.array([x,d,y])),span/KX)
 ix,z,b=zrender(p,f,w,h)
 N=np.nan_to_num(norm(v,f))
 nc=unit(np.einsum('aijk,aij->aik',N[f[ix]],b))@mat(az,e)
 bright=.739+.283*np.maximum(0.,nc@unit(np.array([-.65,-.72,.92])))
 mask=ix>=0
 col=np.array([212,204,182.])
 if mode:
  z0=readj(PN/'10_高模顺发分区.json')
  lut=np.zeros((47,3))
  for r in z0['parts']:lut[r['index']+6]=keyshade(r['name'])
  col=lut[ids[ix]+6]
 out=(np.clip(bright[...,None]*col,0.,255.)).astype('u1')
 out[~mask]=[240,239,234]
 return out
def triplet(tag,mode=1):
 if tag in ['Q','H']:
  return np.hstack([rawpart(ang,tag,mode) for ang in [0,44,90,92]])
 m=Model().load(tag)
 return np.hstack([region(m,ang,mode)for ang in [0,44,90,92]])
def savekey(tag,mode):
 p=[triplet(tag,mode)];save(tag+'_'+str(mode),np.hstack(p))
if __name__=='__main__':
 for a in sys.argv[1:]:savekey(a,1);savekey(a,0)