from volume_d import *
from pack_gu import decorate
def likeness(p):
 x,d,t=proj(p).T
 X=abs(x);s=np.sign(x)
 # In the plate the lower lip sits a little lower in the centre, with raised corners.
 mouth=R(X,27.,18.)*G(t-263.,7.6)*R(d,-65.,-80.)
 t+=mouth*(.52-1.03*R(X,2.,15.))
 x+=mouth*s*R(X,4.,14.)*.26
 # Catch the turn of the cheek plane in three-quarter view, round off the jaw point.
 jaw=R(d,-15.,-58.)*R(t,234.,260.)*R(t,295.,287.)
 x+=s*jaw*.52*G(X-37.,17.)
 t+=jaw*(.77*G(X-27.,15.)-.19*G(X,6.4))
 # Ease the triangular point of the nose and the prominent corner of the eyeliner.
 nose=R(d,-79.,-95.)*G(t-242.,10.3)*G(x,10.)
 d+=nose*1.24
 taper=R(d,-36.,-64.)*R(X,31.,62.)*R(X,78.,69.)*G(t-204.,12.)
 t+=taper*.79
 x-=taper*s*.62
 # Lower neck swells slightly over the collar. Do not pull the skin over the collar lip.
 neck=R(d,-29.,-8.)*R(t,284.,301.)*R(t,326.,311.)*R(X,6.,23.)
 x+=neck*s*.77
 return fromproj(xyz(x,d,t))
def portrait(m):
 for k,a in m.items():
  if not (a['mat']=='face' or a['atlas'][0]=='B'):continue
  a['v']=likeness(a['v'])
  if a['mat']=='face':
   p=unplace(a['v'],'h')
   a['uvs']['Face_SDF']=np.clip(p[:,[0,2]]/[298,310]+[.5,-589/310],.001,.999)[a['q']]
  update(a)
 return m
def checkportrait(m):
 try: inspect_all(m)
 except Exception as e:print('scan',e)
 test(m)
 m.dump('portrait',False)
if __name__=='__main__':checkportrait(portrait(allshape()))
