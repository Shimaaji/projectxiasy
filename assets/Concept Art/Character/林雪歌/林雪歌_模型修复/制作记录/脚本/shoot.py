from pathlib import Path
import bpy,sys,time
sys.path.insert(0,str(Path(__file__).parent))
from build import setview,C,W,O,sRGB
sc=bpy.context.scene
sun=next(o for o in sc.objects if o.type=='EMPTY' and '光向' in o.name)
views={
 'front':(0,0,(0.,0.,.826),1.792,1012,1788),
 'side':(90,0,(0.,0.,.826),1.792,777,1788),
 'back':(180,0,(0.,0.,.826),1.792,1012,1788),
 'face':(0,0,(.046,0.,1.453),.497,1176,1180),
 'portrait':(-28,5,(.031,-.019,1.434),.594,1170,1290),
 'facealt':(26,4,(.033,0.,1.444),.549,1176,1240),
 'profile':(90,0,(.04,0.,1.45),.511,1076,1222),
 'rear':(154,9,(.028,0.,1.43),.574,1180,1230),
 'suit':(-12,3,(0.,-.04,1.033),.936,1390,1100),
 'shoe':(36,15,(.116,-.027,.12),.326,1023,972),
 'hand':(17,7,(.369,.009,.793),.216,860,808),
 'eye':(0,0,(.0,-.065,1.411),.254,1174,879),
 'turn':(-29,4,(.001,.00,.828),1.80,1036,1776),
}
def render(tag,view,samples=16,percentage=100,dest=None,alpha=False):
    a,b,c,h,w,r=view
    cam=sc.camera
    setview(cam,a,b,c,h)
    sc.render.resolution_x=w;sc.render.resolution_y=r
    sc.eevee.taa_render_samples=samples
    sc.render.resolution_percentage=percentage
    sc.render.film_transparent=alpha
    sc.render.filepath=str((dest or C)/(tag+'.png'))
    sc.render.image_settings.file_format='PNG';sc.render.image_settings.compression=22
    bpy.ops.render.render(write_still=True)
if __name__=='__main__':
    args=sys.argv[sys.argv.index('--')+1:]
    tag=args[0]
    for spec in args[1:]:
        view=spec.split('@')[0]
        sun.location={'left':(-4.55,-1.7,4.5),'right':(4.55,-1.7,4.5),'rear':(-2.5,3.58,4.71),'flat':(0.,-7.,2.8),'low':(-4.1,-3.,.4)}.get(spec.split('@')[-1],(3.5,-5.55,5.5))
        render(tag+'_'+spec.replace('@','_'),views[view],12,92)
