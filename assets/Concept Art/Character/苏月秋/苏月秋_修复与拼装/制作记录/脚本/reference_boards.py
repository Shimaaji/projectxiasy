from boards import *
def reference(idx,side):
    if idx==1 and side=='侧面':
        im=Image.open(next(R.glob('01_*/*_侧面_白袜修正.png'))).convert('RGB')
    else:im=ref(idx,side)
    a=np.asarray(im)
    yy,xx=np.nonzero(a.max(2)<236)
    # Only simplify the blank page margin.
    return im.crop((xx.min(),yy.min(),xx.max()+1,yy.max()+1))
def compare(n,no,name,views,foot,w=2720,h=1800):
    a=page(name+' · 三视图对照',no,'REFERENCE   /   MODEL',foot,(w,h))
    sides=('正面','侧面','背面')
    images=[(reference(n,s),pic(v)) for s,v in zip(sides,views)]
    def ratio(im):
        x,y,x1,y1=im.getbbox();return (x1-x)/(y1-y)
    commonH=h-571
    if n!=8:
        commonH=min(commonH,int(((w-150)//6-40)/max(ratio(a) for pair in images for a in pair)))
    for j,side in enumerate(sides):
        step=(w-150)//3
        x=75+j*step
        lit(a,(x+step*.5,225),side,32,560,INK,0,'mm')
        for k,src in enumerate(images[j]):
            wh=step//2-6
            sx=x+k*(step//2)-1
            rect(a,(sx,275,sx+wh-1,h-241),'#ffffff')
            put(a,src,sx+17,302+(h-571-commonH)//2,wh-34,commonH,'edges')
            lit(a,(sx+wh*.5,h-185),['设定','修复'][k],30,580,[DIM,PINE][k],0,'mm')
    save(a,no+'_'+name+'三视图对照',VERIFY)
def ortho():
    compare(1,'10','整身',['front','side','back'],'每组左边是设定，右边是正交渲染，按可见高度对齐。侧面采用白袜修正版。保留 A 字姿态、左右不对称的发梢及衣摆长度。',3000,1410)
    compare(2,'11','头部',['drop0','drop1','drop2'],'场景 05 的独立头部保留垂发轮廓。颊发向后收，侧面可看见眼睛。校服版长鬓发的走向见图 23。',3020,1200)
    compare(3,'12','校服',['form0','form1','form2'],'隐藏头部和头发以检查颈部、肩背、袖口、裙褶和鞋袜。保留原有袖口及下摆的针织轮廓。',2970,1330)
    compare(6,'13','书包',['bag0','bag1','bag2'],'独立展示保留原型肩带。试背另做贴肩带，木尺、前袋、侧袋、拉链和两只兔子分件保留。',3110,1180)
    compare(7,'14','画夹',['folio0','folio1','folio2'],'参照侧视图收薄夹层。重新分出两块封板、两张衬纸、七张速写纸和两圈弹力带。',3000,1270)
    compare(8,'15','水彩盒',['paint0','paint1','paint2'],'按设定的观察方向分别取正面俯视、侧面俯视和后视。盒盖与调色区沿同一根合页轴转动。',3180,1040)
def clay():
    for k,n,no,detail in [
        ('h','头部','16','眼眶、鼻尖、下颌、颊发和小辫按高模检查。右列采用场景 05 的独立垂发版。三列使用相同的正交镜头。'),
        ('k','书包','17','以高模校准主仓厚度，保留直出兔子并重做拉链与独立侧袋。此图使用原型肩带。')]:
        a=page(n+' · 高模对照',no,'SURFACE   /   ORTHOGRAPHIC',detail,(2520,2050))
        for j,(name,label,num) in enumerate([('low','直出分件','50,545' if k=='h' else '52,165'),('high','参考高模','4,995,056' if k=='h' else '4,962,808'),('edit','修复后','97,338' if k=='h' else '89,700')]):
            x=75+j*795
            lit(a,(x+386,235),label+'    /    '+num+' 三角面',31,550,PINE if j==2 else DIM,0,'mm')
            for i in range(2):
                y=298+i*799
                rect(a,(x,y,x+775,y+779),['#E9E7E0','#E9E7E0','#DEE6E1'][j])
                put(a,name+k+str(i),x,y,776,780)
        save(a,no+'_'+n+'低模高模与修复',VERIFY)
    a=page('校服与画具 · 修复前后','18','SURFACE   /   REPAIR','上排为原分件，下排为修复网格。水彩盒先按原合页方向对正，再用同一角度观察。',(2970,1780))
    pics=['b0','b1','p2','a0'];labs=['正面 · 领口和衣摆','背面 · 后肩与袖口','画夹 · 纸层和绑带','水彩盒 · 轴线和色格']
    for j,src in enumerate(pics):
        x=75+710*j
        lit(a,(x+343,234),labs[j],29,540,INK,0,'mm')
        for i,kind in enumerate(['low','edit']):
            y=280+i*694
            rect(a,(x,y,x+688,y+665),['#EAE6DE','#DDE6E2'][i])
            put(a,kind+src,x,y,688,664)
    save(a,'18_校服和画具修复前后',VERIFY)
def wire():
    a=page('模型布线','19','TOPOLOGY','仅画四边面的边。棕线为含原网格的分件，绿线为补建分件。预览描边不计入人物的 98,882 个四边面。',(2910,2130))
    rect(a,(75,219,1001,1959),LIGHT);put(a,'topfull',75,219,928,1740)
    for j,(src,label) in enumerate([('tophead','发束与兔夹'),('topface','眼眶和口型'),('tophands','手与袖口'),('topbag','包身与兔子')]):
        x=1025+920*(j%2);y=219+889*(j//2)
        put(a,src,x,y,898,779,'cover' if j==0 else 'inside',(.5,.47),1.,LIGHT)
        guide(a,x+4,y+822,str(j+1).zfill(2),label)
    save(a,'19_四边面布线',VERIFY,quality=99)
if __name__=='__main__':ortho();clay();wire()
