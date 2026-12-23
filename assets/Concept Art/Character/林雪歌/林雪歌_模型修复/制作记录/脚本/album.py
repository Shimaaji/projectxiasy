from plates import *
def canvas(size,no,title,sub):
    im=Image.new('RGB',size,'#FBFBF9')
    top(im,no,title,sub)
    return im
def strip(im,items,y,x0=72,h=812,gap=22,widths=None,alts=False):
    n=len(items)
    if widths is None:widths=[(im.width-2*x0-(n-1)*gap)/n]*n
    xp=x0
    for j,it in enumerate(items):
        key,t=it[:2]
        x=round(xp);w=round(widths[j]);xp+=widths[j]+gap
        box=(x,y,x+w,y+h)
        ImageDraw.Draw(im).rectangle(box,['#EEF3F2','#F4F3EF','#EBF2F1','#F6F2EE'][j%4])
        a=still(key,alts) if type(key)==str else key
        put(im,a,box,True,anchor=it[2] if len(it)>2 else (.5,.5))
        if t:word(im,(x+w*.5,y+h+42),t,31,DARK,510,'sans','mm')
def head():
    im=canvas((3000,2010),3,'头发与五官','主版保留原有发旋和鬓发走势。发尾分出五束，眼白、虹膜、眉睫和唇线可以单独编辑。')
    strip(im,[('头正','正面'),('头侧','左侧'),('头背','后脑与扎发'),('头左','右侧')],218,h=768)
    strip(im,[('五官','虹膜、下睫与腮红'),('发卡','雪花与挑染',(.5,0.)),('马尾下','渐变卷梢',(.5,.72))],1095,h=718,widths=[1130,815,867])
    footer(im,'头脸使用独立的颜色贴图和面部阴影控制图，发丝的反光随视线和光向变化。','HEAD    /    HAIR')
    save(im,'03_头发与五官.png')
def clothes():
    im=canvas((2984,2250),4,'校服与细节','披肩、帽里、外套和袖子分别处理明暗。领结和口袋保留独立网格。')
    strip(im,[('上衣正','双色披肩与翻领'),('上衣背','兜帽与后片接缝'),('内衬','内衬与领口',(.48,.56))],220,h=895,widths=[1054,1054,688])
    shoe=still('靴侧').crop((152,0,1112,1126))
    strip(im,[('领口','衬衫领与扣饰'),('腰口','口袋、下摆和裙褶'),('手部','袖口与指尖'),(shoe,'短袜与乐福鞋',(.5,1.))],1224,h=807,widths=[740,704,657,673])
    footer(im,'衣料颜色贴图为 4096 × 4096，手腿与鞋袜共用一张 2048 × 2048 颜色贴图。','UNIFORM    /    DETAILS')
    save(im,'04_校服与细节.png')
def locks():
    im=canvas((2960,2024),5,'两版马尾','同一机位、同一灯光。卷梢与发结是主版的重点调整区。')
    for j in [0,1]:
        y=232+j*838
        x0=369;gap=20;wid=818
        d=ImageDraw.Draw(im)
        word(im,(80,y+106),'主版' if not j else '对照版',47,LUX,610,'serif')
        d.line([(79,y+168),(289,y+168)],BAR,2)
        txt=['保留马尾上段','五束独立卷梢','逐束调曲线'] if not j else ['保留连续马尾','原网格修整','直接编辑网格']
        for i,t in enumerate(txt):word(im,(80,y+237+55*i),t,27,MID,480)
        word(im,(79,y+547),['89,475','86,452'][j],43,TEAL,540,'number')
        word(im,(79,y+607),'全身四边面',25,MID,460)
        for i,k in enumerate(['右前','马尾后','马尾下']):
            box=(x0+i*(wid+gap),y,x0+i*(wid+gap)+wid,y+738)
            d.rectangle(box,['#EEF3F1','#F1F2EF','#EEF3F1'][i])
            a=still(k,alt=bool(j))
            if i==1:a=a.crop((80,309,1125,1267))
            put(im,a,box,True,anchor=((.59,.4),(.27,.5),(.48,.56))[i])
            if j==0:word(im,(box[0]+wid*.5,y+781),['左前侧','背侧','发梢'][i],29,MID,500,'sans','mm')
    footer(im,'主版的 5 组卷梢和 1 组扎口各有四条引导轨迹。对照版只保留扎口的引导线。','PONYTAIL    /    A + B')
    save(im,'05_马尾对照.png')
def light():
    im=canvas((3000,1352),6,'面部光向','保持模型和镜头不动，只移动「99 · 预览」里的光向空物体。')
    strip(im,[('光左','左前侧光'),('光中','正面光'),('光右','右前侧光'),('光后','背光')],222,h=762)
    d=ImageDraw.Draw(im)
    word(im,(75,1129),'光照控制',31,TEAL,600)
    word(im,(286,1129),'面部用 Face_SDF 辅助坐标读取 16 位方向阴影图。头发用 Flow 控制顺着发丝的高光。',29,LUX,450)
    word(im,(286,1192),'这里的左右按画面方向标注。图中是场景 02 的 Eevee 渲染。',26,MID)
    footer(im,'光向和描边属于 Blender 预览材质。交换文件只带固有色。','LIGHT DIRECTION    /    EEVEE')
    save(im,'06_光向测试.png')
if __name__=='__main__':
    head();clothes();locks();light()