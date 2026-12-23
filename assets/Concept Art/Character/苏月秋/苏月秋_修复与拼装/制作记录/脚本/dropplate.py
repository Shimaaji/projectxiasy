from boards import *
def plate():
    report=json.loads((C/'垂发与高模_轮廓.json').read_text('utf8'))
    ratios={r['az']:r['final_iou'] for r in report['masks']['views']}
    for j,tag in enumerate(['垂发正面','垂发侧面','垂发背面']):
        shutil.copy2(S/f'drop{j}.png',P/'透明底'/(tag+'.png'))
    a=page('鬓发与高模轮廓','23','LONG LOCKS','下排取发梢向上约 180 mm 的范围，将独立垂发与高模同角度投影。百分比为两者轮廓交集面积占并集的比例。',(2720,2070))
    step=864
    for j,(src,label) in enumerate([('highh1','原高模  ·  左侧'),('drop1','场景 05  ·  自然垂发'),('dropWear','场景 01  ·  绕开毛领')]):
        x=75+step*j
        rect(a,(x,215,x+841,964),LIGHT)
        if j==0:put(a,src,x,222,842,748,'inside',(.5,.46),.95)
        else:put(a,src,x,215,842,749,'inside')
        guide(a,x+3,1003,str(j+1).zfill(2),label)
    for i,(col,s) in enumerate([('#365a4f','重合区域'),('#df7f4a','高模多出的部分'),('#5887af','修复件多出的部分')]):
        x=78+[0,312,714][i]
        spot(a,x+12,1090,11,col);lit(a,(x+40,1090),s,28,500,DIM)
    lit(a,(2640,1090),'左右各 97 个截面    /    保留发梢分叉与共用 UV',28,520,PINE,0,'rm')
    for j,(ang,label) in enumerate([(0,'正面'),(45,'斜侧 45°'),(90,'侧面')]):
        x=75+step*j;im=Image.open(D/('match'+str(ang)+'.png'))
        rect(a,(x,1144,x+841,1840),LIGHT);put(a,im,x,1144,842,696)
        guide(a,x+3,1889,str(j+4).zfill(2),label)
        lit(a,(x+830,1889),f'{ratios[ang]*100:.1f} %',38,550,PINE,3,'rm')
    save(a,'23_自然垂发与高模轮廓',VERIFY)
if __name__=='__main__':plate()

