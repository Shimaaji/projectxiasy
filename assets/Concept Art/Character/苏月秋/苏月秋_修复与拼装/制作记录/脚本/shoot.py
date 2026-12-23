from pathlib import Path
import bpy,sys,os
sys.path.insert(0,str(Path(__file__).parent))
from build import *
def shoot(tag,which=1,az=0,el=0,ctr=(0,0,.801),w=.983,h=1.716,sz=1024,samples=12,transparent=True,light=None):
    win=bpy.context.window
    sc=win.scene=bpy.data.scenes[which-1]
    cam=sc.camera
    sc.eevee.taa_render_samples=samples
    sc.render.resolution_x=round(sz*w/max(w,h));sc.render.resolution_y=round(sz*h/max(w,h))
    sc.render.film_transparent=transparent
    sc.render.filepath=str(D/(tag+'.png'))
    sc.render.image_settings.file_format='PNG'
    sc.render.image_settings.color_mode='RGBA'
    if light:bpy.data.objects['光向 · 平移改变光向'].location=light
    if az!=None:setview(cam,az,el,ctr,max(w,h))
    bpy.context.view_layer.update()
    print(tag,sc.name,sc.render.resolution_x,sc.render.resolution_y,flush=True)
    bpy.ops.render.render(write_still=True)
def look():
    shoot('chk_0',1,sz=1460,transparent=False)
    shoot('chk_1',2,sz=1460,transparent=False)
    shoot('chk_2',2,26,2,(.018,-.03,1.397),.47,.47,1100,transparent=False)
    shoot('chk_3',3,None,w=1.02,h=1.14,sz=1100,transparent=False)
    shoot('chk_4',4,None,w=1.25,h=.722,sz=1620,transparent=False)
    shoot('chk_5',1,88,4,(.018,-.03,1.38),.47,.47,1060,transparent=False)
def details():
    for i,(angle,el) in enumerate([(0,0),(48,4),(-59,5),(174,13)]):
        shoot('collar'+str(i),2,angle,el,(0,-.045,1.219),.38,.28,850,transparent=False)
    for j,(k,ctr,base,angles) in enumerate([
                ('foot',(0,.027,.158),.448,[(0,5),(-41,12),(98,4),(164,6)]),
                ('hands',(.386,-.083,.842),.252,[(0,1),(110,17),(-49,8),(181,0)]),
                ('trim',(.0,-.047,.832),.57,[(0,0),(-44,9),(110,0),(173,8)]),
                ('carry',(.0,.115,1.115),.904,[(0,0),(68,3),(-90,3),(-148,9)]),
                ('neck',(.0,.011,1.31),.452,[(24,0),(105,6),(155,4),(-124,1)])]):
        for i,(az,el) in enumerate(angles):shoot(k+str(i),3 if k=='carry' else 2,az,el,ctr,base,base*.883,740,transparent=False)
if __name__=='__main__':
    for task in sys.argv[sys.argv.index('--')+1:]:globals()[task]()
