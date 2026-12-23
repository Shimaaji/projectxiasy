from boards import *
from ink import preview,Model
def compare():
    a=page('分层贴图试改','20','PSD   /   LAYER CHECK','左为交付色，右为从 PSD 图层另行合成的测试色。8 张图集均已逐像素核对，工程中保留左侧配色。',(2870,1900))
    for j,(stem,who,az,el,c,h,description) in enumerate([
        ('model',None,23,1,(.007,-.019,1.065),.288,'关闭红晕和排线，分别试改发色与瞳色'),
        ('model',None,11,6,(-.215,-.099,.722),.318,'隐藏开衫的颜料笔触图层，观察织纹和褶皱'),
        ('bag3',lambda p:p.params.get('strap')!='wear',-23,6,(-.006,-.027,.42),.859,'替换主仓、前袋和插袋底色，保留吊坠和兔子'),
        ('watercolor',None,-11,65,(-.229,-.183,.11),.397,'只改第二格蔷薇色，检查相邻颜料和木框')
    ]):
        model=Model.read(stem)
        x=74+(j%2)*1372;y=213+j//2*778
        for k,f in enumerate([T,D/'layer-test']):
            pr=preview(model,folder=f,subset=who)
            shot=pr.draw(az,el,(666,657),h,c,mode='tex',shade=.16,aa=3,bg=(245,240,231))
            pr.close()
            a.paste(shot,(x+678*k,y))
        guide(a,x+3,y+703,str(j+1).zfill(2),description)
    save(a,'20_分层贴图试改',VERIFY)
if __name__=='__main__':compare()
