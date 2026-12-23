from shape_c import *
from fair_c import refine_corner
from light_c import relight
from compare_c import flat,source_mask,score
def sky(m):
 dep=frontfield(m)
 # A single loose arc and its shorter counterpart, picked out by the narrow edge of the window.
 a=glint(m,dep,'25 风丝.R',-1,[
  (102.,92.,.217,.162,-23.),(123.,101.2,.92,.636,14.),(149.,109.7,1.36,.977,24.),(166.,113.8,1.56,1.03,21.),
  (189.,117.45,1.55,1.12,-14.),(217.,119.86,1.36,.964,-18.),(246.,120.2,1.16,.812,11.),(278.,119.25,1.021,.722,19.),
  (313.,118.1,.99,.757,-1.),(337.,115.34,.167,.146,-4.)],
  [(99.,-46.),(121.,-40.),(149.,-34.),(181.,-26.),(210.,-19.),(252.,-10.),(283.,-2.),(313.,17.),(336.,38.)],
  12.3,kind='wisp',width=10,rows=55)
 a['high_id']=-5
 a=glint(m,dep,'25 风丝.L',1,[
  (135.,101.,.201,.166,-9.),(166.,108.7,1.02,.677,29.),(206.,113.8,1.56,.97,21.),(251.,118.9,1.64,1.16,-19.),
  (280.,125.5,1.27,.94,-22.),(303.,129.4,1.05,.823,-29.),(326.,131.84,.966,.727,-13.),(347.4,130.96,.155,.134,23.)],
  [(132.,-43.),(170.,-36.),(206.,-29.),(236.,-18.),(257.,-9.),(283.,4.),(308.,23.),(326.,36.),(348.,49.)],
  13.1,kind='wisp',width=10,rows=51)
 a['high_id']=7
 return m
def key_blocks(m):
 refine_corner(m)
 # Reseat the rolled ring after extending the wrist.
 band(m,832.9,.118)
 sky(m)
 return m
def treatment():
 m=Model().load('align')
 key_blocks(m)
 inspect_all(m)
 printband(m)
 print('front',score(flat(m)[0],source_mask()))
 refresh(m)
 m.dump('fineline',False)
 if 'shade' in sys.argv:
  relight(m,source());m.dump('dressed',False)
if __name__=='__main__':treatment()

