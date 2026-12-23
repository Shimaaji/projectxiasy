"""Small section-based corrections from the registered high-resolution scans.
Apply before constructing HairMesh guides so the editable source keeps the waviness."""
from tails_gu import *
def balance(m):
 for k,a in m.items():
  v=a['v']
  x,y,z=v.T;ax=np.abs(x)
  # Preserve the shoulder clearance at the outside, soften the rigid outward
  # slope under the nape, then draw the lower fall closer to the blazer.
  if a.get('kind') in ['inner','fall','tip','wisp','thread']:
   shell=curve(z,[608,644,699,756,812,850,881,920,948,978,1020,1050],
                      [25.,24.,22.,20.,14.,9.,5.,0.,0.,0.,0.,0.])
   inner=curve(z,[640,730,800,872,925,955,984,1012],[0.,2.,4.,5.,6.,6.,2.,0.])
   y-=shell+(1.-ramp(ax,46,97))*inner
   continue
  if a.get('kind') in ['sidelock','sidefine']:
   x-=a['side']*ramp(z,987,884)*7.2
   y-=ramp(z,987,884)*1.2
  if a['mat'] in ['coat','skirt','porcelain','pocket','crest','brass'] or a.get('kind') in ['sidelock','sidefine']:
   # Dark outer jacket and pressed skirt, running into a slight front allowance.
   zlev=[480,565,609,646,660,692,725,789,841,877,913,937,973]
   amt=curve(z,zlev,[11.9,11.6,11.3,9.6,8.1,7.4,6.,4.6,4.1,2.3,0.,0.,0.])
   y-=ramp(y,21,-58)*ramp(ax,157.,95.)*amt
   if a['mat']=='skirt':
    shift=3.70*ramp(y,3,-68)+1.1*ramp(y,31,88)
    z+=shift*ramp(z,641,509)
    a['hem']+=shift
  if a['mat'] in ['loafer','strap']:
   # Shorter rolled heel and shortened throat, preserving the toe line.
   z-=ramp(z,54,105)*(6.1*ramp(y,27,58)+2.55*ramp(y,8,-20))
  if a['mat'] in ['hands','silver']:
   # The high-poly thumb on each side sits closer to the palmar axis.
   x-=np.sign(x)*ramp(ax,237,282)*ramp(z,634,573)*2.48
def go():
 m=build()
 balance(m)
 from crownstudy import compress,temper
 compress(m,4)
 # The final part depth is adjusted once all underlying guides have been tessellated.
 for k,a in m.items():
  if a.get('kind')=='top' and a['stripe']<2:
   a['v'][:,2]+=2.8
 m.dump('tails',False)
 test(m)
if __name__=='__main__':go()
