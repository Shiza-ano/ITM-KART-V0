# 21/12 (noite): FACHADAS a sério (8 x 8 vãos por textura, 1024 px): cor, relevo (_n) e janelas acesas (_e). Substituem as
# caixas lisas com tiras de janelas da Paulista, Neo Porto, Bolsa, 25 de Março, Mónaco, Liberdade, Hospital, Minhocão...
#   python3 Ferramentas/remake/fachadas.py   -> Assets/ITM_Jogo/Favela/Texturas/fp_<estilo>{,_n,_e}.png
import numpy as np,cv2,os
OUT=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../Assets/ITM_Jogo/Favela/Texturas/'); N=1024; B=128
rs=np.random.RandomState(5)
def mancha(esc,f=1.): 
    r=0
    for k in(4,8,16,32): t=rs.rand(k,k).astype(np.float32); t=np.pad(t,((0,1),(0,1)),'wrap'); r=r+cv2.resize(t,(N+N//k,N+N//k),interpolation=cv2.INTER_CUBIC)[:N,:N]*(4/k)**.6
    return (r-r.mean())/r.std()*esc
class F:
    def __init__(s,cor,ruido=.02): s.c=np.ones((N,N,3),np.float32)*np.array(cor,np.float32); s.c*=(1+mancha(ruido)+rs.randn(N,N)*ruido*.6)[...,None]; s.h=np.zeros((N,N),np.float32); s.e=np.zeros((N,N,3),np.float32)
    def r(s,x,y,w,h,cor=None,alt=None,emi=None,mul=None):
        x0,y0,x1,y1=[int(round(t)) for t in(x,y,x+w,y+h)]; x0=max(0,x0);y0=max(0,y0)
        if cor is not None: s.c[y0:y1,x0:x1]=cor
        if mul is not None: s.c[y0:y1,x0:x1]*=mul
        if alt is not None: s.h[y0:y1,x0:x1]=alt
        if emi is not None: s.e[y0:y1,x0:x1]=emi
    def vidro(s,x,y,w,h,acesa=.0,cores=((1,.82,.5),(1,.93,.78),(.75,.88,1)),base=(.16,.24,.33),moldura=None,cort=.5):
        x,y,w,h=map(int,(x,y,w,h)); g=np.linspace(1.5,.75,h)[:,None,None]; k=rs.uniform(.8,1.25); s.c[y:y+h,x:x+w]=np.array(base)*g*k
        d=np.add.outer(np.arange(h),np.arange(w)); rf=((d+rs.randint(200))%170<26)|((d+rs.randint(200))%230<12); s.c[y:y+h,x:x+w][rf]*=1.35
        if rs.rand()<cort: hh=int(h*rs.uniform(.2,.65)); s.c[y:y+hh,x:x+w]=np.array((.86,.83,.76))*rs.uniform(.75,1); s.c[y:y+hh:6,x:x+w]*=.86
        s.h[y:y+h,x:x+w]=-10
        if rs.rand()<acesa:
            c=np.array(cores[rs.randint(len(cores))])*rs.uniform(.55,1); L=np.ones((h,w,1))*np.linspace(1,.72,h)[:,None,None]; s.e[y:y+h,x:x+w]=c*L
            if rs.rand()<.55: z=rs.randint(max(1,w-w//4)); s.e[y+h//2:y+h,x+z:x+z+w//5]*=.35     # alguém ou um móvel à janela
            if rs.rand()<.4: s.e[y:y+int(h*.3),x:x+w]*=.6
        if moldura is not None:
            t=5
            for q in((x-t,y-t,w+2*t,t),(x-t,y+h,w+2*t,t),(x-t,y,t,h),(x+w,y,t,h)): s.r(*q,cor=moldura,alt=4)
    def grava(s,n,forca=2.2):
        h=cv2.GaussianBlur(np.pad(s.h,8,'wrap'),(0,0),1.1); gy,gx=np.gradient(h); gx=gx[8:-8,8:-8]*forca*.12; gy=gy[8:-8,8:-8]*forca*.12
        nz=1/np.sqrt(gx*gx+gy*gy+1); nm=np.stack([-gx*nz,gy*nz,nz],-1)*.5+.5
        oc=cv2.GaussianBlur(np.pad(s.h,40,'wrap'),(0,0),9)[40:-40,40:-40]-s.h; s.c*=(1-np.clip(oc,0,12)/12*.33)[...,None]*1.   # sombra de contacto
        for suf,I in(('',s.c),('_n',nm),('_e',s.e)): cv2.imwrite(OUT+f'fp_{n}{suf}.png',(np.clip(I,0,1)*255).astype(np.uint8)[...,::-1])
V=[(i,j) for j in range(8) for i in range(8)]
def escritorio():
    f=F((.86,.85,.82))
    for i in range(8): f.r(i*B,0,16,N,cor=(.80,.79,.76),alt=9)
    for j in range(8): f.r(0,j*B+100,N,28,cor=(.74,.73,.70),alt=5); f.r(0,j*B+97,N,4,cor=(.93,.92,.9),alt=10)
    for i,j in V: 
        for k in(0,1): f.vidro(i*B+22+k*53,j*B+10,48,84,.55)
        f.r(i*B+22,j*B+56,101,4,cor=(.25,.27,.3),alt=2)
        if rs.rand()<.16: f.r(i*B+34,j*B+103,36,22,cor=(.72,.73,.72),alt=14); f.r(i*B+38,j*B+107,20,14,cor=(.42,.43,.44),alt=12)
    f.grava('escritorio')
def vidro():
    f=F((.30,.42,.54),.01); m=cv2.resize(rs.rand(5,5).astype(np.float32),(N,N),interpolation=cv2.INTER_CUBIC)
    for i,j in V:
        for k in(0,1): f.vidro(i*B+4+k*64,j*B+4,58,88,.5,base=(.20,.36,.50),cort=.12)
        f.r(i*B+4,j*B+97,122,28,cor=(.17,.25,.33),alt=-6)
    f.c*=(.75+.6*m)[...,None]
    for i in range(16): f.r(i*64-2,0,5,N,cor=(.72,.76,.8),alt=8)
    for j in range(8): f.r(0,j*B-2,N,5,cor=(.66,.70,.74),alt=5); f.r(0,j*B+93,N,4,cor=(.6,.64,.68),alt=4)
    f.grava('vidro',1.8)
def residencial():
    f=F((.90,.88,.84),.03)
    for j in range(8): f.r(0,j*B+121,N,7,cor=(.98,.97,.94),alt=7)
    for i,j in V:
        if i%4 in(1,2):   # varanda com grade
            f.vidro(i*B+16,j*B+18,96,92,.5,moldura=(.93,.93,.92)); f.r(i*B+62,j*B+18,5,92,cor=(.93,.93,.92),alt=3); f.r(i*B+2,j*B+108,124,14,cor=(.80,.79,.77),alt=16)
            for q in range(13): f.r(i*B+6+q*9.5,j*B+72,3,37,cor=(.22,.23,.26),alt=18)
            f.r(i*B+3,j*B+69,122,5,cor=(.2,.21,.24),alt=19)
            if rs.rand()<.3: 
                for q in range(4): f.r(i*B+20+q*22,j*B+76,16,26,cor=np.array([(.85,.3,.3),(.95,.9,.8),(.3,.5,.8),(.95,.75,.3)][rs.randint(4)]),alt=21)
        else:
            f.vidro(i*B+32,j*B+28,64,60,.5,moldura=(.96,.96,.95),cort=.6); f.r(i*B+62,j*B+28,4,60,cor=(.95,.95,.94),alt=3); f.r(i*B+24,j*B+93,80,7,cor=(.78,.77,.74),alt=12)
            if rs.rand()<.35: f.r(i*B+38,j*B+100,34,19,cor=(.88,.88,.86),alt=15); f.r(i*B+42,j*B+103,18,13,cor=(.5,.5,.5),alt=13)
    f.grava('residencial')
def classico():
    f=F((.93,.89,.80),.02)
    for j in range(8):
        for q in range(0,128,32): f.r(0,j*B+q,N,2,mul=.9,alt=-2)
        f.r(0,j*B+118,N,10,cor=(.98,.95,.88),alt=12); f.r(0,j*B+112,N,4,cor=(.86,.82,.74),alt=6)
    for i,j in V:
        f.vidro(i*B+40,j*B+24,48,76,.5,moldura=(.99,.97,.92),cort=.5); f.r(i*B+62,j*B+24,4,76,cor=(.97,.96,.93),alt=3); f.r(i*B+40,j*B+50,48,4,cor=(.97,.96,.93),alt=3)
        f.r(i*B+32,j*B+12,64,7,cor=(.99,.97,.92),alt=13); f.r(i*B+34,j*B+100,60,7,cor=(.96,.93,.86),alt=13)
        cor=[(.24,.42,.38),(.28,.40,.52)][j%2]
        for x in(13,92):
            f.r(i*B+x,j*B+20,22,84,cor=cor,alt=8)
            for q in range(9): f.r(i*B+x+3,j*B+25+q*8.6,16,3,cor=np.array(cor)*.7,alt=5)
    f.grava('classico')
def neon():
    f=F((.12,.13,.19),.03); C=((.1,.95,1),(1,.2,.75),(.65,.35,1),(1,.75,.25),(.3,1,.75))
    for i,j in V:
        f.r(i*B+2,j*B+2,124,124,cor=np.array((.13,.14,.21))*rs.uniform(.8,1.3),alt=3)
        if rs.rand()<.72: f.vidro(i*B+12,j*B+22,104,62,.75,cores=((1,.72,.4),(.55,.85,1),(1,.6,.9),(.8,.95,1)),base=(.10,.16,.26),cort=.2); [f.r(i*B+12+q*26,j*B+22,3,62,cor=(.2,.22,.3),alt=4,emi=(0,0,0)) for q in(1,2,3)]
        else: [f.r(i*B+14,j*B+24+q*13,100,6,cor=(.22,.23,.3),alt=7) for q in range(5)]
    for i in(0,3,6): c=C[rs.randint(5)]; f.r(i*B+2,0,7,N,cor=np.array(c)*.8,alt=8,emi=c)
    for j in(2,5): c=C[j%5]; f.r(0,j*B+100,N,6,cor=np.array(c)*.8,alt=8,emi=c)
    f.e=np.maximum(f.e,cv2.GaussianBlur(f.e,(0,0),14)*.45); f.grava('neon')
def lojas():   # rés do chão: 8 montras com toldo e letreiro (4,2 m de altura: usa-se 1/2 da textura por fiada)
    f=F((.78,.76,.72),.03); T=[(.80,.16,.18),(.12,.42,.66),(.10,.52,.36),(.95,.70,.18),(.45,.22,.58),(.9,.42,.14)]
    for j in range(2):
        y=j*512
        for i in range(4):
            x=i*256; c=np.array(T[rs.randint(6)]); f.r(x,y,14,512,cor=(.62,.60,.57),alt=12); f.r(x+242,y,14,512,cor=(.62,.60,.57),alt=12)
            f.r(x+18,y+20,220,74,cor=c*.75,alt=14); nl=rs.randint(4,8); w=180/nl
            for q in range(nl): f.r(x+38+q*w,y+38,w*.62,38,cor=(.98,.96,.9),alt=17,emi=(1,.95,.8)); f.r(x+38+q*w+w*.2,y+38+(12 if q%2 else 0),w*.22,24,cor=c*.75,emi=(0,0,0))
            for q in range(11): f.r(x+14+q*20.8,y+104,20.8,46,cor=(c if q%2 else np.array((.97,.96,.93))),alt=22)
            f.r(x+14,y+146,228,5,mul=.7)
            f.vidro(x+22,y+160,136,250,1,base=(.22,.30,.36),cort=0,cores=((1,.9,.68),(.9,.96,1)),moldura=(.2,.21,.24)); f.vidro(x+174,y+160,62,320,.8,base=(.2,.28,.34),cort=0,cores=((1,.88,.62),),moldura=(.2,.21,.24)); f.r(x+178,y+330,5,40,cor=(.9,.85,.6),alt=6)
            for q in range(5): f.r(x+32+q*25,y+330+rs.randint(0,30),18,400-330-rs.randint(0,20)+10,cor=np.array(T[rs.randint(6)])*.95,alt=-6)
            f.r(x+14,y+418,150,94,cor=(.45,.43,.42),alt=8); f.r(x,y+488,256,24,cor=(.35,.34,.34),alt=14)
    f.grava('lojas')
for g in(escritorio,vidro,residencial,classico,neon,lojas): g()
L=[np.hstack([cv2.resize(cv2.imread(OUT+f'fp_{n}{s}.png'),(300,300),interpolation=cv2.INTER_AREA) for s in('','_e')]) for n in('escritorio','vidro','residencial','classico','neon','lojas')]
cv2.imwrite('/tmp/fach.jpg',np.vstack([np.hstack(L[:3]),np.hstack(L[3:])]))
