from sleeve_c import *
def lower(v):
 # Scanline stations from the full-body front. They follow the calf, sock welt, instep and outsole.
 x,d,t=proj(v).T;sg=np.sign(x);X=abs(x)
 y=[815,958,1000,1050,1100,1140,1170,1230,1290,1350,1395,1435,1478,1510,1548,1585,1630]
 ctr=curve(t,y,[83,83,82,83,85,89,96,105,110,114,116,116,116,117,118,119,119.6])
 delta=curve(t,y,[0,-.38,-.66,-1.42,-2.15,-.41,-.29,-1.56,-.57,-1.16,-3.48,-3.82,-4.7,-4.5,-4.1,-5.32,-6.16])
 scale=curve(t,y,[1.,.971,.958,.947,.954,.95,.934,.945,.931,.887,.91,.948,1.032,1.084,.963,.982,.961])
 X1=ctr+delta+(X-ctr)*scale
 X1+=sg*(-1.32)*R(t,845.,1001.)
 # Let the tongue rise a little above the opening. The same continuous map is used on the hidden sock.
 dt=curve(t,[838,962,1049,1111,1182,1265,1360,1398,1448,1475,1508,1536,1569,1590,1618,1630],
        [0.,-1.2,-.5,1.2,1.4,.78,-7.5,-12.,-6.3,.6,-6.34,-7.2,-1.5,.67,.12,0.])
 dt-=G(t-1517.,21.)*R(d,30.,-23.)*(2.4+5.32*G(X-ctr,16.))
 # The sides of the outsole roll upwards while the ball of the foot and the heel stay on the ground.
 lift=R(t,1541.,1615.)*(R(abs(X-ctr),21.,54.)**1.68)*R(d,47.,-15.)
 dt-=lift*10.5+R(t,1580.,1620.)*R(d,-44.,-116.)*R(abs(X-ctr),8,46)*3.86
 t=np.minimum(YZ,t+dt*R(t,YZ,YZ-1.3)-lift*5.34*R(t,YZ-1.3,YZ))
 return fromproj(xyz(sg*X1,d,t))
def fitted():
 m=design()
 for k,a in m.items():
  if a['mat'] in ('legs','loafer','heel','strap','skirt'):
   a['pigment']=a['v'].copy()
   if a['mat']=='skirt':continue
   a['v']=lower(a['v']);update(a)
 return m
if __name__=='__main__':
 m=fitted()
 inspect_all(m);printband(m)
 m.dump('line',False)

