from locks import *
def crown(m):
 from scipy.ndimage import maximum_filter,gaussian_filter
 v,q,cc=m.flatten();v=unplace(v,'h')
 p=project(v,1504,1504,0,90,(0,-5,0),440);ind,Z,wt=zrender(p,tris(q),1504,1504)
 Z=np.maximum(Z,850).astype('f')
 roof=gaussian_filter(maximum_filter(Z,size=14),7.2)
 def peak(x,y):
  x,y=np.broadcast_arrays(x,y)
  return cv2.remap(roof,((x/440+.5)*1504-.5).astype('f'),((.5-(y+5)/440)*1504-.5).astype('f'),cv2.INTER_LINEAR).astype(float)
 # Separate crown bands change direction from a narrow centre part to the temple.
 borders0=np.array([-133,-92,-26,13,51,74,94,110])
 for sign in [-1,1]:
  for i,(s0,s1) in enumerate(zip(borders0,borders0[1:])):
   t=np.linspace(0,1,41)[:,None]
   angle=np.arange(16)*2*pi/16
   v0=(s0+s1)/2;w0=(s1-s0)/2
   shape=(.23+.75*ramp(t,0,.19))*(1-ramp(t,.48,1)*.978)
   r=-np.cos(angle)*shape
   tip=curve(i,np.arange(7),[94,127,139,128,103,72,48])
   along=t*tip
   y=v0+r*w0
   y=y+along**2*(-.00088-.00158*np.tanh((y+25)/70))+3.2*np.sin(along/27)
   x=(.35+along)*sign+1.12*np.cos(y/34)+1.47*np.sin(y/54)
   tangent=peak(x,y)
   tangent=gaussian_filter1d(tangent,.9,axis=0,mode='nearest')
   tangent[[0,-1]]=peak(x[[0,-1]],y[[0,-1]])
   # Planar cap support for the narrow root.
   for ix in [0,-1]:
    mat0=np.c_[x[ix],y[ix],np.ones(len(angle))];tangent[ix]=mat0@np.linalg.lstsq(mat0,tangent[ix],rcond=None)[0]
   height=1.2+3.78*shape*(.51+.49*np.sign(np.sin(angle))*abs(np.sin(angle))**.6)+.8*np.sin(pi*t)
   height+=(2.65 if i>0 else 6.0)*np.exp(-((along-32.)/38.)**2)*ramp(along,0,29)
   z=tangent+height
   g=place(xyz(x,y,z),'h')
   make_lock(m,'25 中分发旋 %02d'%(i+1)+('.L' if sign>0 else '.R'),g,'top',sign,'发旋',stripe=i)
def flyers(m):
 # Maintain a slim separate lock visible at each side of the silhouette.
 for sign in [-1,1]:
  custom(m,'26 外层回钩','wisp',sign,[
   (707,187.2,10,.29,.2,87),(663,194.2,-3,2.2,1.3,66),(603,203.7,-44,4.3,2.7,57),
   (538,219,-82,4.8,3.5,49),(476,235,-108,4.65,3.4,40),(419,255,-125,5.3,3.4,27),(345,276,-137,4.74,3.3,16),(278,284,-141,4.82,3.5,17),
   (218,282.8,-140,3.3,2.35,27),(156,268,-123,2.2,1.34,23),(118,244,-120,1.38,.96,14),(102+sign*4,219,-130,.16,.105,10)
  ],12,58,'外发')
  a=m['26 外层回钩'+('.L' if sign==1 else '.R')]
  # match the same overall fall as the main volume, displace in front of the lower edge
  vv=unplace(a['v'],'h')
  z=vv[:,2].copy()
  vv[:,1]+=table(z)[5]-55*ramp(z,680,402)
  a['v']=place(vv,'h');a['v'][:,2]=shiftZ(z)
  # secondary broken tips
  custom(m,'26 飘丝','thread',sign,[
   (548,212,-45,.22,.146,56),(501,225,-70,1.14,.55,39),(430,250,-81,1.7,.95,36),(361,271,-94,1.6,.75,47),(292,281,-119,1.44,.89,52),(218,290,-123,1.3,.64,52),(157,287,-131,1.2,.77,33),(115,272,-145,.72,.48,20),(91+sign*4,251,-161,.13,.101,25)
  ],10,51,'外发')
  a=m['26 飘丝'+('.L' if sign==1 else '.R')]
  vv=unplace(a['v'],'h');z=vv[:,2].copy()
  vv[:,1]+=table(z)[5]-60*ramp(z,680,402)
  a['v']=place(vv,'h');a['v'][:,2]=shiftZ(z)
def accent(m):
 # broken contour lines between bangs
 for j,(side,xs) in enumerate([(-1,[7,12,16,19,15,7]),(1,[47,49,52,53,45,33]),(-1,[80,82,83,82,76,66]),(1,[11,20,26,25,20,12])]):
  a=np.array([916,886,849,800,767,750.9+(j%3)*2])
  x=curve(np.linspace(0,5,45),np.arange(6),xs)
  z=curve(np.linspace(0,5,45),np.arange(6),a)
  t=np.arange(10)*2*pi/10
  w=curve(np.linspace(0,5,45),np.arange(6),[.31,1.5,2.14,2.72,2.63,.16])
  x0=side*(x[:,None]-np.cos(t)*w[:,None])
  y=depth_front(x0,z[:,None])-(2.4+np.minimum(w[:,None],2.)*.86)-np.sin(t)*w[:,None]*.65
  g=place(xyz(x0,y,z[:,None]),'h')
  make_lock(m,'27 额前细缕 %02d'%(j+1),g,'accent',side,'刘海')
def allhair():
 m=prehair();sideburns(m);crown(m);flyers(m);accent(m);return m
if __name__=='__main__':
 m=allhair()
 m.dump('hair',False);m.load('core','cloth','trim','express');test(m)
 closeup(m,'head3');testshot(m,'newupper')
 v,q,c=m.flatten()
 save('crown',np.hstack([show(v,tris(q),640,600,a,el=e,center=(0,0,1129),height=232) for a,e in [(0,78),(0,12)]]))
