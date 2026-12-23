"""仅对当前场景生效。可选中骨架，在动作编辑器里选好动作，然后手动运行这一份文本。
设置播放范围、实时开关与时间轴标记。没有文件写入，也不会改动作曲线。
"""
import bpy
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
 s.frame_set(lo);bpy.context.view_layer.update()
 print(a.name,'时间轴',s.frame_start,s.frame_end,'实时',live)
if __name__=='__main__':sync()
