"""运行后同步切换动作的播放范围、实时开关、标记和跟随相机。不做磁盘写入。"""
import bpy,math
from mathutils import Vector
def sync():
 s=bpy.context.scene
 r=s.objects['GuAnya_Rig']
 a=r.animation_data.action if r.animation_data else None
 if not a:raise ValueError('请先在动作编辑器里为 GuAnya_Rig 选中一个动作。')
 live=a.name.startswith('源')
 for k in ['长发实时','服装实时']:r[k]=live
 r.update_tag()
 lo,hi=map(round,a.frame_range)
 s.frame_start=lo;s.frame_end=hi-int(a.use_cyclic and not live)
 s.timeline_markers.clear()
 for pt in a.pose_markers:s.timeline_markers.new(pt.name,frame=pt.frame)
 # Use a larger frame only for the flights. The follow cameras keep their root constraint.
 tag=a.name.removeprefix('源 ')[:4]
 h,z,az={'J 01':(2.16,.955,-23.),'J 02':(2.25,.984,43.),'J 03':(2.12,.932,-8.),
          'J 04':(1.86,.799,-29.),'J 05':(2.23,.985,21.),'I 01':(1.89,.835,34.),
          'I 02':(1.89,.839,-66.),'I 03':(1.9,.84,-101.),'I 04':(1.9,.84,125.),'I 05':(1.9,.84,-87.)}.get(tag,(1.94,.85,26.))
 for name,theta in [('动作主镜头',az),('背斜',146.),('正面',0.),('侧面',88.)]:
  c=s.objects.get('J · '+name)
  if c is None:continue
  x,y=math.radians(theta),math.radians(6.)
  v=Vector([math.sin(x)*math.cos(y),-math.cos(x)*math.cos(y),math.sin(y)])
  c.location=Vector((0.,0.,z))+4.*v
  c.rotation_euler=(-v).to_track_quat('-Z','Y').to_euler()
  c.data.ortho_scale=h
  if name=='动作主镜头':s.camera=c
 s.render.resolution_x=1200;s.render.resolution_y=1440
 ground=s.objects.get('I · 足下半米格')
 if ground:
  ground.hide_render=False;ground.hide_set(False)
 for area in bpy.context.screen.areas:
  if area.type=='VIEW_3D':
   v=area.spaces.active;v.camera=s.camera;v.region_3d.view_perspective='CAMERA'
   v.region_3d.view_camera_offset=(0.,0.);v.region_3d.view_camera_zoom=17.
 s.frame_set(lo);bpy.context.view_layer.update()
 print(a.name,'时间轴',s.frame_start,s.frame_end,'实时',live)
if __name__=='__main__':sync()