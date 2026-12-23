from pathlib import Path
import bpy,sys,os
sys.path.insert(0,str(Path(__file__).parent))
from shoot import *
def still(name,*args):
    shoot('stills/'+name,*args,samples=40)
def body():
    for key,ang in [('front',0),('side',90),('other',-90),('back',180),('angle',-26),('hero',23)]:
        still(key,2,ang,0 if key!='hero' else 2,(0,0,.802),1.0,1.712,3150)
    still('plain',1,0,0,(0,0,.802),1.,1.712,2500)
    for key,ang in [('wear',0),('wearSide',-90),('wearBack',180),('wearAngle',148),('wearRight',45)]:
        still(key,3,ang,0,(0,.122,.805),1.135,1.722,2530)
def head():
    for n,(az,el) in enumerate([(0,0),(30,3),(90,0),(-90,0),(180,0),(-36,5),(148,9),(22,24)]):
        still('head'+str(n),2,az,el,(.005,-.006,1.412),.438,.450,1870)
    still('portrait',2,-18,3,(.008,-.028,1.346),.577,.599,2520)
    still('smile',2,10,0,(.009,-.058,1.423),.398,.41,2200)
    for j,(az,el) in enumerate([(0,0),(-51,0),(169,15)]):
        still('main'+str(j),2,az,el,(0,-.003,1.359),.445,.554,1860)
    for j,loc in enumerate([(-4,1.4,3.),(-4.,-1.,3.),(-2.,-5.,4.),(0.,-6.,4.),(4.,-1.,3.),(4.,1.4,3.)]):
        shoot('stills/light'+str(j),2,0,0,(.004,-.04,1.428),.432,.406,1240,28,True,loc)
    bpy.data.objects['光向 · 平移改变光向'].location=(3.25,-5.9,5.4)
def detail():
    for name,which,az,el,ctr,w,h in [
      ('bow',2,0,0,(0,-.031,1.21),.371,.318),
      ('cuff',2,7,5,(.367,-.065,.863),.369,.308),
      ('sleeve',2,-39,1,(-.292,-.068,.947),.289,.412),
      ('coat',2,-12,0,(0,-.042,.932),.535,.63),
      ('pocket',2,23,8,(.155,-.061,.835),.246,.317),
      ('hem',2,0,1,(0,-.051,.78),.512,.316),
      ('backknit',2,157,9,(0,.046,1.125),.599,.526),
      ('shoe',2,-37,10,(0,.026,.139),.462,.397),
      ('ankle',2,180,6,(0,.026,.139),.462,.397),
      ('pin',2,24,2,(.099,-.113,1.47),.142,.145),
      ('tuft',2,47,4,(.155,.015,1.43),.17,.181),
      ('rabbit',3,159,4,(.004,.265,1.288),.287,.211),
      ('chain',3,148,1,(.181,.367,.996),.538,.301),
      ('shoulder',3,38,4,(0,.0,1.115),.679,.694),
      ('backfit',3,152,7,(.014,.115,1.124),1.105,1.205),
      ('packfront',3,0,0,(0,.099,1.116),1.025,1.12),
      ('packside',3,-92,3,(0,.10,1.112),1.043,1.155)]:
        still(name,which,az,el,ctr,w,h,1770)
def gear():
    sc=bpy.context.window.scene=bpy.data.scenes[3]
    bpy.context.view_layer.update()
    for o in sc.objects:
        if o.type=='EMPTY' and o.name.startswith('移动 · '):
            o.location=(0.,0.,0.);o.rotation_euler=(0.,0.,0.)
    pivot=bpy.data.objects['水彩盒盖 · 局部 X 转轴']
    for title,tag,ctr,w,h,angles in [
        ('书包','bag',(-.024,0,.256),.594,.654,[(0,0),(-90,0),(180,0),(-31,8),(44,16),(-143,6)]),
        ('画夹','folio',(0,0,.188),.319,.415,[(0,0),(90,0),(180,0),(37,11),(-63,14)]),
        ('水彩盒','paint',(0,-.013,.032),.236,.21,[(0,42),(-83,38),(174,-9),(-19,43),(0,72)])]:
        for o in sc.objects:
            if o.type=='MESH':o.hide_render=o['部件']!=title
        for j,(az,el) in enumerate(angles):still(tag+str(j),4,az,el,ctr,w,h,1870)
        if tag=='folio':
            still('edge',4,67,19,(.089,0,.299),.148,.139,1420)
        if tag=='paint':
            for j,deg in enumerate([0.,56.,123.96,180.]):
                pivot.rotation_euler.x=math.radians(123.96-deg)
                still('open'+str(j),4,-24,35,(0,-.021,.035),.259,.194,1660)
            pivot.rotation_euler.x=0.
            still('pan',4,-5,56,(.0,-.008,.028),.209,.175,2400)
            still('hinge',4,27,24,(-.047,-.003,.019),.096,.06,1550)
def loosehair():
    still('dropWear',1,90,0,(.004,-.016,1.36),.485,.535,2060)
    for j,t in enumerate([0,90,180,-90,34]):
        still('drop'+str(j),5,t,0,(.004,-.016,1.36),.485,.535,2060)
def separate():
    sc=bpy.context.window.scene=bpy.data.scenes[0]
    for o in sc.objects:
        if o.type=='MESH':o.hide_render=not (o.name[:2] in ['01','02','03','04'] and o['类型']!='Neck')
    for j,t in enumerate([0,90,180,-90,34]):
        still('hair'+str(j),1,t,0,(.004,-.016,1.36),.485,.535,1780)
    for o in sc.objects:
        if o.type=='MESH':o.hide_render=o.name[:2] in ['01','02','03','04'] and o['类型']!='Neck'
    for j,t in enumerate([0,90,180]):
        still('form'+str(j),1,t,0,(.0,-.00,.69),.98,1.49,1910)
if __name__=='__main__':
    (D/'stills').mkdir(exist_ok=True)
    for task in sys.argv[sys.argv.index('--')+1:]:globals()[task]()
