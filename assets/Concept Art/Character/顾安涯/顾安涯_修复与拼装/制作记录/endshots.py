from parts import *
def getshot(m,tag,angles=[180,132,0],colorize=False):
 keys=[k for k,a in m.items() if a['mat']=='hair']
 v,q,c=m.flatten(keys)
 palette=np.array([[108,133,155],[166,106,74],[186,175,118],[150,178,161],[169,124,147],[104,121,168],[192,155,123],[148,160,93],[120,168,176],[184,139,112],[154,167,198],[146,123,87]])*1.06
 rgb=palette[(c*5+2)%len(palette)] if colorize else None
 save(tag,np.hstack([show(v,tris(q),480,413,az=az,center=(0,118,729),height=268,color=rgb) for az in angles]))
def fullshot(m,tag):
 v,q,c=m.flatten([k for k,a in m.items() if a['mat']=='hair'])
 save(tag,np.hstack([show(v,tris(q),398,700,az=az,center=(0,34,904),height=609) for az in [180,115,0]]))
if __name__=='__main__':
 m=Model().load(sys.argv[1])
 getshot(m,sys.argv[2]);getshot(m,sys.argv[2]+'_groups',colorize=True)
 fullshot(m,sys.argv[2]+'_all')

