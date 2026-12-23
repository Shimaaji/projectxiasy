"""Compile the offline review page and static local image links from saved output."""
from paths import *
TITLE='顾安涯_F_转面与对照.html'
def url(p):
 assert p.exists() and p.stat().st_size>50,p
 return p.relative_to(DEST).as_posix()
def main():
 q=PIC/'同机位'
 shots='正面,左侧,右侧,左前,右前,胸前,发际,发际斜面,发顶,半身,左侧全发,右侧全发,后发,后左,后右,发梢,颈侧,俯视,耳后'.split(',')
 opts=''.join('<option>'+a+'</option>'for a in shots+['全身'])
 slides={}
 collect=lambda path,pattern='*.png':[(p.stem.split('_',1)[-1] if p.stem[:2].isdigit() and '_' in p.stem else p.stem,url(p))for p in sorted(path.glob(pattern))]
 sec=lambda a:'F_'+a+'.png'
 slides['对照图与三视图']=collect(PIC)
 slides['模型近景']=[(v,url(q/sec(v)))for v in shots]
 slides['全身与校服']=collect(PIC/'细节')
 files=['01 发色与外形','02 发束分色','03 发尾分色','F_单独刘海正','F_单独刘海斜','F_单独刘海反','F_单独刘海侧','F_连续正','F_连续斜','F_连续侧','F_根部','F_斜面','H_正面','H_侧面','Q_正面','Q_侧面']
 labels=['全发三向','逐束分色','发尾分叉','刘海正面','刘海左前','刘海右前','刘海侧面','整束正面','整束左前','整束侧面','中分发根','灰模左前','高模正面','高模侧面','原始四边面正面','原始四边面侧面']
 slides['分束与外形']=[(lbl,url(PIC/'发束'/(v+'.png')))for v,lbl in zip(files,labels)]
 slides['发流与方向']=[(lbl,url(PIC/'发束'/('发流_'+str(ang)+'.png')))for ang,lbl in zip([0,90,180],['正面长度色带','侧面长度色带','背面长度色带'])]
 slides['光向与材质']=collect(PIC/'分色检查')
 slides['设定及参考']=collect(PIC/'原画参考')
 source=(D/'查看页模板.html').read_text('utf8')
 (DEST/TITLE).write_text(source.replace('__SHOTS__',opts).replace('__GALLERY__',json.dumps(slides,ensure_ascii=False)),encoding='utf8')
 print(TITLE,len(slides),sum(len(ls) for ls in slides.values()))
if __name__=='__main__':main()