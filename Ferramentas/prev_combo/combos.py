import sys; sys.path.insert(0,'/home/claude/prev')
from combo import combo
from PIL import Image
C={'santos_coroa':(12,'coroa'),'dino_dragao':(5,'dragao'),'paulo_jdm':(0,'jdm'),'mei_pesadelo':(30,'pesadelo')}
def q(pid,kart,az,el,seat=(0.42,-0.4),esc=0.62):
    return dict(items=[dict(id=pid,sentado=True,t=0,x=0,y=seat[0],z=seat[1],esc=esc)],karts=[dict(nome='kg_%s_5'%kart,kart=kart,roda='gorda',**({'ia':True,'pivos':[34.5,17.0,48.5,1.236,0.880,35.5,18.5,-48.5,1.135,0.764]} if kart=='dragao' else {}))],az=az,el=el,margem=1.05,alpha=True)
if __name__=='__main__':
    nomes=sys.argv[1].split(','); azs=[float(x) for x in sys.argv[2].split(',')]; tam=int(sys.argv[3]) if len(sys.argv)>3 else 700
    for n in nomes:
        pid,k=C[n]
        seat={'dino_dragao':(0.27,-0.36)}.get(n,(0.42,-0.4))
        for az in azs:
            combo(q(pid,k,az,14,seat),'/tmp/combo_%s_%d.png'%(n,az),tam,int(tam*0.8))
