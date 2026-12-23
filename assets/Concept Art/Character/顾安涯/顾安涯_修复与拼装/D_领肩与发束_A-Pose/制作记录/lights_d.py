from boards_d import *
import shutil
def makeboard():
 Dst=PIC/'分色检查';Dst.mkdir(exist_ok=True)
 for f in ('基准','左窗','反打','斜顶','EEVEE','EEVEE全身'):
  shutil.copyfile(TEMP/'光照测试'/(f+'.png'),Dst/(f+'.png'))
 with sync_playwright() as x:
  r=x.chromium.launch(executable_path=EDGE,headless=True);pg=r.new_page(device_scale_factor=1.3);pg.goto(PIC.as_uri()+'/')
  spec=[(Dst/(t+'.png'),1,0,0,705) for t in ['基准','左窗','反打','EEVEE']]
  labels=[('01','默认右上光'),('02','左侧来光'),('03','背向主光'),('04','EEVEE 预览')]
  layout(pg,'分色检查　／　主光方向和引擎','09_材质分色',(0,0,705,800),400,'三张 Cycles 分色渲染只调整主光方向。最右侧保留默认主光，使用 EEVEE 并关闭合成器描边。',spec,labels);r.close()
if __name__=='__main__':makeboard()
