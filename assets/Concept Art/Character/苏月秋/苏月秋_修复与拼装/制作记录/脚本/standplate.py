from boards import *
from ink import Model,preview
def render():
    old=Model.read('before-collar/model')
    new=Model.read('model')
    o=D/'before-collar'/'release'/'贴图'
    items=[]
    def sample(m,where,test,az,el,ctr,hh,label):
        engine=preview(m,where,subset=test)
        im=engine.draw(az,el,(1116,948),hh,ctr,mode='tex',shade=.36,aa=2,bg=(252,251,248))
        engine.close()
        items.append((im,label,'cover'))
    layers=lambda p:p.group[:2]=='06' or p.mat=='Neck'
    outer=lambda p:p.group[:2] in ('06','05') or p.mat=='Neck'
    shirt=lambda p:p.mat in ('Shirt','Placket','ShirtBtn') and '翻领' not in p.name
    for m,path,text in [(old,o,'补领前  ·  后颈下方露出空隙'),(new,T,'补领后  ·  领座下缘收进背心')]:
        sample(m,path,layers,150,-4,(0.,.026,.944),.154,text)
    sample(new,T,shirt,61,27,(0,-.009,.906),.238,'衬衣内片  ·  从前襟绕至颈后')
    sample(new,T,lambda p:layers(p) and p.mat not in ('Bow','Knot','Ribbon'),22,0,(0,-.025,.916),.223,'翻领、门襟与罗纹 V 领')
    sample(new,T,layers,0,0,(0,-.019,.911),.228,'系上领结  ·  两侧收边')
    sample(new,T,outer,-39,6,(0,-.008,.924),.258,'穿上针织开衫与毛领')
    grid6('领座与衬衣分层','22','COLLAR','上排左、中采用同一镜位，隐藏头发和外套。新接 96 个四边面，原前襟 UV 不变。衬衣仅补齐校服需要的可见区域。',items,'22_衬衣领座与肩背分层',(2700,1940),VERIFY)
if __name__=='__main__':render()

