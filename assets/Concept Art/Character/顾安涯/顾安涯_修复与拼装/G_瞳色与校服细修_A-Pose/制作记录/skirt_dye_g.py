from hem_g import *
def tones(g):
 x,y,z,fold,u,inset,hem,ct,st=g.T
 cycle=np.arctan2(st,ct)
 side=R(x,-13.,-119.)
 front=R(y,12.,-66.)
 face=R(fold,.236,.077)
 shine=R(u,.68,.934)*face
 c=tone(z,[480.,518.,574.,626.,663.,712.],['858e53','848f51','808a4b','747d42','5d6437','505633'])
 dye(c,[4.,4.,2.],np.sin(cycle*18.+.012*z))
 dye(c,[4.,5.,3.],np.cos(cycle*3.-.011*z))
 dye(c,[-17.,-17.,-9.],ga(z-654.,19.))
 # Directional shading across one knife pleat, from front panel to the folded return.
 dye(c,[6.7,6.1,4.],ga(u-.21,.218))
 dye(c,[-8.,-8.,-5.],ga(u-.801,.251))
 dye(c,[18.,18.,9.],ga(u-.945,.037)*R(fold,.31,.119))
 dye(c,[6.,5.,4.],ga(fold-.031,.031))
 dye(c,[-26.,-28.,-13.],R(u,.17,0)*R(fold,.033,.135))
 dye(c,[-21.,-18.,-6.],ga(fold-.31,.16)*R(u,.61,.04))
 dye(c,[-21.,-22.,-11.],R(fold,.121,.68))
 dye(c,[-11.,-10.,-7.],ga(fold-.13,.013))
 dye(c,[-8.,-10.,-9.],ga(u-.962,.018)*face)
 # A few crisp, thin cool returns alongside the dark panels.
 window=side*front*R(z,658.,593.)
 cold=window*(.47+.53*np.cos(cycle*6.+.91))
 dye(c,[-16.,5.,24.],cold*R(fold,.11,.58))
 dye(c,[1.8,8.,17.],window*ga(fold-.121,.029))
 dye(c,[-12.,-2.,2.],window*R(u,.36,.04))
 dye(c,[5.,8.,9.],front*R(x,-68.,34.)*ga(z-543.,69.)*face)
 dye(c,[-7.5,-7.,-9.],R(x,-11.,-120.)*R(y,2.,-38.))
 dye(c,[-6.,-7.,-3.],ga(hem-7.,2.14))
 dye(c,[-19.,-21.,-13.],R(hem,2.41,.12))
 dye(c,[6.,6.,5.],ga(hem-2.17,.52))
 stitched=cycle*(151.4+.69*np.cos(cycle*2.3))
 sewn(c,hem-6.58,stitched,.692,step=2.48,thread=.29)
 dye(c,[-16.,-17.,-9.],inset)
 dye(c,[-22.,-22.,-14.],inset*ga(hem-11.74,.49))
 sewn(c,hem-9.63,stitched,inset*.9,step=2.48,thread=.28)
 woven(c,g[:,:3],.81)
 return c
def fabric(a,res=4096):
 tex=np.full((res,res,3),[79,86,47],'u1');vis=np.zeros((res,res),'u1')
 for y,x,g in raster(a,[a['v'],a['attrs'][SKY],a['stitch'],a['seq']],res):
  tex[y,x]=np.clip(np.rint(tones(g)),8,255).astype('u1')
  vis[y,x]=1
 write_maps({'E_百褶裙':tex},14.,vis)
if __name__=='__main__':fabric(Model().load('pleats')[SKIRT])
