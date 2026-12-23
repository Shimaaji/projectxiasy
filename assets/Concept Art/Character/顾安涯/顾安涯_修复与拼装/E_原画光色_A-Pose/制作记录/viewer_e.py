from boards_e import *
def page():
 def files(folder,test):return [p.stem for p in sorted((PIC/folder).glob('*.png')) if test(p.stem)]
 data=dict(detail=files('细节',lambda s:True),topo=files('拓扑',lambda s:s[0].isnumeric()),maps=files('拓扑',lambda s:s[0].isalpha()))
 txt=(D/'viewer_e.tpl').read_text(encoding='utf8').replace('__IMAGES__',json.dumps(data,ensure_ascii=False))
 assert len(data['maps'])==8 and len(data['topo'])==10
 (DEST/TITLE).write_text(txt,encoding='utf8')
 print('built',TITLE,len(txt))
if __name__=='__main__':page()
