from wisps_c import *
from collar_c import set_buttons
def plane_match(v,tissue):
 x,d,t=proj(v).T;X=abs(x);sg=np.sign(x)
 if tissue=='hair' or tissue=='face':
  # A shallow sweep of the part; it can be seen turning in depth from the top camera.
  ht=G(t-61.,32.)
  x+=ht*(2.55*np.sin(.064*(d+4.))+.014*d)
  t-=ht*2.04
  if tissue=='hair':
   # Widen the fade behind the shoulder. The high points of the long locks should remain behind the arms.
   flow=R(d,-13.,36.)*R(X,42.,125.)
   wing=R(X,50.,119.)*R(d,-35.,12.)
   x+=sg*wing*curve(t,[212.,263.,301.,338.,378.,421.,458.],[-.27,.61,4.34,8.45,7.13,2.35,0.])
   # Across the lower third, a view-dependent overlap of two locks replaces the pinhole next to the waist.
   w=G(t-638.,59.)*G(X-113.3,26.4)*R(d,150.,194.)
   x+=sg*w*(6.74 if np.nanmean(x)<0 else 2.48)
   fall=R(t,392.,768.)*R(d,33.,104.)
   tail=R(X,90.,193.)
   amt=R(X,86.,189.)
   x+=sg*flow*amt*curve(t,[432.,507.,557.,591.,629.,675.,716.,760.,810.],[0.,-.7,-4.94,-6.11,-3.1,1.38,4.26,7.1,6.8])
   x+=sg*G(t-760.,48.)*G(X-153.,25.)*R(d,125.,169.)*(3.61 if np.nanmean(x)<0 else 6.36)
   t+=fall*(tail*(16.68+5.6*G(d-151.,22.))+8.63*G(X-156.,22.1))
   d+=R(t,390.,694.)*R(d,81.,141.)*tail*4.8
 elif tissue=='sleeve':
  wt=R(X,94.,151.)
  outer=curve(t,[254.,351.,400.,463.,503.,537.,564.,595.,618.,651.,691.,721.,753.,788.,817.,854.,899.],
        [0.,1.6,1.42,.97,.49,1.06,1.42,3.91,6.34,4.63,1.,-1.1,-1.07,-2.24,-1.85,-.19,0.])
  edge=R(X,348,393)*G(t-808,31)
  u=outer+(.31-1.83*sg)*G(t-620.,151.)-3.42*edge
  x+=sg*wt*u
  t+=R(X,184.,268.)*G(t-755.,55.)*1.54
 elif tissue=='skirt':
  t+=G(X-171.,24.85)*R(t,859.,951.)*5.81+G(X-81.,15.)*R(t,918.,966.)*1.38
 return fromproj(xyz(x,d,t))
def match(m):
 for k,a in m.items():
  typ=a['mat']
  region='sleeve' if typ in ['coat','ivory','brass','silver','hands','pocket','crest','porcelain'] else typ
  if region not in ('sleeve','skirt','face','hair'):continue
  p=a['v']
  if region=='hair':
   dt=a['tan']*.13
   a['tan']=unit(plane_match(p+dt,region)-plane_match(p-dt,region))
  w=plane_match(p,region)
  if typ in ('silver','brass','porcelain'):
   rot,_=Rotation.align_vectors(w-w.mean(0),p-p.mean(0))
   w=rot.apply(p-p.mean(0))+w.mean(0)
  a['v']=w;update(a)
 return m
def silhouette(m):
 m=set_buttons(m)
 return match(m)
if __name__=='__main__':
 m=silhouette(Model().load('decor'))
 inspect_all(m)
 from compare_c import flat,source_mask,score,holes
 a,k,d=flat(m)
 print(score(a,source_mask()))
 holes(a,k,list(m))
 m.dump('align',False)

