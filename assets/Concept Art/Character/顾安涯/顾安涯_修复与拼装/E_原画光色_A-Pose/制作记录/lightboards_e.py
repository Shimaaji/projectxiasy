from boards_e import *
from pathlib import Path
import shutil
def process():
 with sync_playwright() as x:
  r=x.chromium.launch(executable_path=EDGE,headless=True);pg=r.new_page(device_scale_factor=1.35)
  pg.goto(PIC.as_uri()+'/')
  spec=[(PIC/'分色检查'/(t+'.png'),1,0,0,846) for t in ['基准','左窗','反打','EEVEE']]
  labels=[('01','默认右上光'),('02','左侧来光'),('03','背向主光'),('04','EEVEE 预览')]
  layout(pg,'分色检查　／　主光方向和引擎','09_材质分色',(0,0,846,960),406,'三张 Cycles 分色渲染只调整主光方向。最右侧保留默认主光，使用 EEVEE 并关闭合成器描边。',spec,labels)
  spec=[(PIC/'分色检查'/(t+'.png'),1,0,0,846) for t in ['基础光色','过渡','基准']]
  layout(pg,'场景自定义属性　／　原画光色','12_原画光色',(0,0,846,960),462,'三张图均由同一工程实际渲染。场景属性中的「原画光色」可连续调整，0 对应 D 版，1 为 E 版默认值。',spec,[('0','基础光色'),('0.5','过渡'),('1','设定光色')])
  r.close()
if __name__=='__main__':process()
