"""F12 proof and multi-view joint sheets, reusing the reviewed native camera renders."""
from folio import *
def proof_camera():
    tiles=[];log=[]
    for i,(file,title,sc)in enumerate([('master0','A 字母版','01'),('stand1','放松站姿','02'),('motion0','坐下    F 325','01'),('motion1','查看回放    F 541','02')]):
        f=D/('native_'+file+'.png')
        obj=next(q for q in js(D/('native_'+file[:-1]+'.json'))if q['scene'].startswith(sc))
        x=Image.open(f).convert('RGB')
        assert list(x.size)==obj['size'][:2]
        log.append(dict(**obj,native_png_sha256=sha(f),version=file[:-1]))
        tiles.append(x)
    im=Image.new('RGB',(3260,1512),white)
    top(im,'工程直出','SAVED   CAMERAS','5','使用保存的相机、场景与灯光   ·   原始分辨率 1440 × 2070   /   EEVEE')
    for i,(a,txt)in enumerate(zip(tiles,['A 字母版','放松站姿','坐下    F 325','查看回放    F 541'])):
        x=96+i*772
        im.paste(a.resize((752,1081),Image.Resampling.LANCZOS),(x,235))
        put(im,(x+5,1396),txt,36,INK,'serif',600)
        put(im,(x+750,1396),'01  校服'if i%2==0 else'02  描边',29,SUB,'zh',500,2,'rm')
    im.save(A/'工程直出.jpg',quality=97,subsampling=0)
    savejson(A/'原生渲染.json',log)
def joints():
    rows=js(A/'关节局部复核.json')
    labels=['外套腋下','前襟折边','披肩前片','披肩包边','裙褶侧摆','裙摆后侧','膝窝','袜口和脚踝','左手握持','右手握持','背带下沿','背带与日字扣','领口颈绳','领结下方','脚掌蹬离']
    clips=js(A/'工程核对_motion.json')['clips']
    for j in range(3):
        im=Image.new('RGB',(3080,3094),white)
        top(im,'弯曲与折返','BEND   STUDIES',6+j,'根据边长变化选取复核部位    ·    每组从三个角度检查    /    帧号为所列 Action 的局部帧')
        for r in range(5):
            id=j*5+r;x=97;y=233+r*559
            info=rows[id];name=clips[info['clip']]['label'].split(' · ')
            put(im,(x,y+110),labels[id],48,INK,'serif',600,3)
            put(im,(x,y+212),name[0]+'    '+name[1],35,SUB,'zh',510,1)
            put(im,(x,y+290),'F '+str(info['frame']).removesuffix('.0'),42,GILT,'mono')
            put(im,(x,y+412),'局部边长   '+format(info['old_mm'],'.2f')+'  →  '+format(info['new_mm'],'.2f')+' mm',29,SUB,'zh',480)
            for ang in range(3):
                p=Image.open(D/'folds'/('case%02d_%d.png'%(id,ang))).convert('RGBA')
                box=(854+ang*719,y,696,538)
                place(im,p,box,.5,.5,'#eaf1ee')
            if r<4:line(im,x,y+548,2988,y+548)
        im.save(A/('局部复核_'+str(j+1)+'.jpg'),quality=95,subsampling=0)
if __name__=='__main__':proof_camera();joints()
