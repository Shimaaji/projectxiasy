from diagnose_h import *
from sculpt_h import *
def setup(m,b,d):
 for k,a in m.items():
  if int(k[:2])>=20 and np.min(a['v'][:,2])<1400:
   x,y,z=a['v'].T;w=R(z,1326.,1443.)
   d.store(k,{'head':w,'upper_chest':1-w})
 return Skin(d)
def hand1(p,x=-13,y=-158,z=1283,pole=(161,-159,1114),up=-6,hl=(.23,.33,.91),hn=(.65,-.7,-.1),splay=11):
 thought(p,(x,y,z),pole,hl,hn,up)
 fingers(p,'L',[(8,9,16,-6),(-5,36,17,splay),(42,67,36,4),(40,62,34,-2),(43,61,33,-7)])
 return p
def save_v(sk,v,label):
 np.savez(TMP/(label+'_v.npz'),**{k:v[sl]for k,sl in sk.s.items()})
def draft(label):
 m,b,d,_=sample();st=setup(m,b,d);p=hand1(scene0(b))
 vv=apply(st,p,24,23)
 save_v(st,vv,label);p.write(TMP/(label+'.json'))
 print('collisions in default, on quads 02 and 13',*[len(inspect(st.model(vv),j))for j in [0,1,2]])
if __name__=='__main__':draft(sys.argv[-1])
