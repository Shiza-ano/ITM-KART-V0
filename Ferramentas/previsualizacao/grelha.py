import sys
from ver import ver
from PIL import Image, ImageDraw, ImageFont
N=["ACENAR","67","PASSINHO","SALTINHOS","RODOPIO","PUNHO","KART","FLEXÃO","PALMAS","DAB","ROBÔ","GALINHA","GUITARRA","VÉNIA","CORAÇÃO","TRISTE"]
def grelha(cid, out, t0=0.55, ry=0):
    es=list(range(15))+[99]
    ver(dict(items=[dict(id=cid,x=-(k%8)*1.6,y=-(k//8)*2.3,e=e,t=t0+0.13*k,ry=ry) for k,e in enumerate(es)],el=4),out,2000,1150)
    im=Image.open(out); d=ImageDraw.Draw(im); f=ImageFont.truetype('/home/claude/itm-kart-v0/Assets/ITM_Jogo/Resources/ITM_Fonte/LilitaOne-Regular.ttf',26)
    im.save(out)
if __name__=='__main__': grelha(int(sys.argv[1]), sys.argv[2], float(sys.argv[3]) if len(sys.argv)>3 else 0.55, float(sys.argv[4]) if len(sys.argv)>4 else 0)
