"""Arte do menu e da pausa (22/12): ícones brancos (o jogo pinta-os), barra de baixo, anel da pausa e céu estrelado."""
from PIL import Image, ImageDraw, ImageFilter
import math, random, os, numpy as np
D=os.path.join(os.path.dirname(__file__),'../../../Assets/ITM_Jogo/Resources/ITM_UI/'); S=4; N=128*S; W=(255,255,255,255); O=(0,0,0,0)
def ic(nome,f):
    im=Image.new('RGBA',(N,N),(255,255,255,0)); d=ImageDraw.Draw(im); f(d,lambda *a:[v*S for v in a]); a=im.resize((128,128),Image.LANCZOS); r=np.array(a); r[...,:3]=255; Image.fromarray(r).save(D+'Sprites/icone_'+nome+'.png')
C=(255,255,255,0)
def pessoa(d,x,y,s=1,q=1.0): d.ellipse([(x-13*s)*S,(y-34*s)*S,(x+13*s)*S,(y-8*s)*S],fill=W); d.pieslice([(x-25*s)*S,(y-3*s)*S,(x+25*s)*S,(y+61*s)*S],180,360,fill=W)
def jogar(d,k):   # volante com triângulo
    d.ellipse(k(10,10,118,118),fill=W); d.ellipse(k(24,24,104,104),fill=C); d.polygon(k(50,36,50,92,96,64),fill=W)
def dois(d,k):
    d.rounded_rectangle(k(8,22,120,106),12*S,fill=W); d.rounded_rectangle(k(18,32,59,96),5*S,fill=C); d.rounded_rectangle(k(69,32,110,96),5*S,fill=C); pessoa(d,38.5,71,.62); pessoa(d,89.5,71,.62)
def amigos(d,k): pessoa(d,34,64,.85); pessoa(d,94,64,.85); d.ellipse(k(43,26,85,68),fill=C); d.pieslice(k(30,64,98,150),180,360,fill=C); pessoa(d,64,74,1.12)
def desafios(d,k):   # alvo
    for r,c in((54,W),(42,C),(31,W),(19,C),(9,W)): d.ellipse(k(64-r,64-r,64+r,64+r),fill=c)
def perfil(d,k): d.rounded_rectangle(k(8,24,120,104),12*S,fill=W); d.rounded_rectangle(k(17,33,111,95),6*S,fill=C); pessoa(d,42,72,.72); [d.rounded_rectangle(k(68,y,102 if y<70 else 92,y+8),4*S,fill=W) for y in(44,60,76)]
def loja(d,k):
    d.polygon(k(20,20,108,20,120,54,8,54),fill=W); [d.pieslice(k(8+i*28,40,36+i*28,68),0,180,fill=W) for i in range(4)]; [d.line(k(36+i*28,20,36+i*28,56),fill=C,width=4*S) for i in range(3)]
    d.rectangle(k(18,72,110,112),fill=W); d.rectangle(k(28,78,58,102),fill=C); d.rectangle(k(70,78,98,112),fill=C)
def equipas(d,k): [ (d.rectangle(k(x,14,x+7,116),fill=W),d.polygon(k(x+7*(1 if s>0 else 0),16,x+7*(1 if s>0 else 0)+s*42,30,x+7*(1 if s>0 else 0),62),fill=W)) for x,s in((66,1),(55,-1))]
def galpao(d,k): d.polygon(k(6,52,64,14,122,52,122,62,6,62),fill=W); d.rectangle(k(14,60,114,114),fill=W); d.rectangle(k(32,70,96,114),fill=C); [d.rectangle(k(32,y,96,y+6),fill=W) for y in(78,92)]
def recomecar(d,k): d.arc(k(18,18,110,110),-50,250,fill=W,width=14*S); d.polygon(k(76,4,122,26,82,56),fill=W)
def continuar(d,k): d.polygon(k(34,16,34,112,112,64),fill=W)
def evento(d,k): d.rounded_rectangle(k(12,22,116,114),12*S,fill=W); d.rounded_rectangle(k(20,48,108,106),6*S,fill=C); [d.rounded_rectangle(k(x,10,x+10,34),5*S,fill=W) for x in(34,84)]; d.polygon(sum([[ (64+(22 if i%2==0 else 9)*math.sin(i*math.pi/5))*S,(77-(22 if i%2==0 else 9)*math.cos(i*math.pi/5))*S] for i in range(10)],[]),fill=W)
for n,f in list(globals().items()):
    if n in('jogar','dois','amigos','desafios','perfil','loja','equipas','galpao','recomecar','continuar','evento'): ic(n,f)
# barra de baixo: trapézio azul com linha de luz (1920 x 300)
def brilho(im,r,g=1.6):
    b=im.resize((im.width//4,im.height//4)).filter(ImageFilter.GaussianBlur(r/4)).resize(im.size); a=np.array(b).astype(float); a[...,3]=np.clip(a[...,3]*g,0,255); return Image.fromarray(a.astype('uint8'))
def barra():
    w,h=1920,300; pts=[(0,96),(330,96),(400,40),(1520,40),(1590,96),(1920,96)]
    f=Image.new('RGBA',(w*2,h*2),(20,60,150,0)); d=ImageDraw.Draw(f); P=[(x*2,y*2) for x,y in pts]
    m=Image.new('L',(w*2,h*2),0); ImageDraw.Draw(m).polygon(P+[(w*2,h*2),(0,h*2)],fill=255); m=np.array(m)/255.
    y=np.linspace(0,1,h*2)[:,None]; a=np.zeros((h*2,w*2,4)); a[...,0]=8+10*(1-y); a[...,1]=20+46*(1-y); a[...,2]=54+96*(1-y); a[...,3]=m*(205+45*y); f=Image.fromarray(a.astype('uint8'))
    l=Image.new('RGBA',f.size,(70,190,255,0)); ImageDraw.Draw(l).line(P,fill=(110,215,255,255),width=9,joint='curve'); g=brilho(l,26,2.2)
    l2=Image.new('RGBA',f.size,(255,200,61,0)); dd=ImageDraw.Draw(l2); dd.line([(840,60*2-16),(3000,60*2-16)],fill=(0,0,0,0)); dd.line([(1700,104),(2140,104)],fill=(255,206,74,255),width=8)
    for x in(f,g,l,l2): pass
    o=Image.alpha_composite(Image.alpha_composite(Image.alpha_composite(g,f),l),l2); o.resize((w,h),Image.LANCZOS).save(D+'Fundos/barra_menu.png')
barra()
def anel():
    n=1200; im=Image.new('RGBA',(n,n),(60,170,255,0)); d=ImageDraw.Draw(im); c=n/2
    def circ(r,w,cor,a0=0,a1=360): d.arc([c-r,c-r,c+r,c+r],a0,a1,fill=cor,width=w)
    d.ellipse([c-470,c-470,c+470,c+470],fill=(6,18,52,225)); circ(500,10,(90,205,255,255)); circ(470,26,(26,86,190,235)); circ(440,4,(90,205,255,160))
    for i in range(72): a=i*5; circ(464,14,(120,215,255,150 if i%6 else 255),a-.35,a+.35)
    for a in(20,110,200,290): circ(540,16,(90,205,255,255),a,a+50); circ(562,5,(255,206,74,255),a+8,a+30)
    o=Image.alpha_composite(brilho(im,30,1.0),im); o.resize((600,600),Image.LANCZOS).save(D+'Fundos/anel_pausa.png')
anel()
def ceu():
    w,h=2048,1152; y=np.linspace(0,1,h)[:,None,None]; x=np.linspace(-1,1,w)[None,:,None]; K=[(0,(3,5,18)),(.35,(8,16,52)),(.62,(24,52,132)),(.8,(74,96,190)),(.9,(214,120,150)),(1,(255,176,96))]
    a=np.zeros((h,w,3)); 
    for (p,c),(q,e) in zip(K,K[1:]): m=((y>=p)&(y<=q)); t=(y-p)/(q-p); a=np.where(m,np.array(c)*(1-t)+np.array(e)*t,a)
    r=np.random.RandomState(4); neb=np.array(Image.fromarray((r.rand(9,16)*255).astype('uint8')).resize((w,h),Image.BICUBIC)).astype(float)[...,None]/255; a+=np.clip(neb-.5,0,1)*np.array([60,30,110])*(1-y); a*=1-.25*x**2
    im=Image.fromarray(np.clip(a,0,255).astype('uint8')).convert('RGBA'); s=Image.new('RGBA',im.size,(0,0,0,0)); d=ImageDraw.Draw(s); random.seed(3)
    for _ in range(900): X,Y=random.random()*w,random.random()**1.4*h*.75; q=random.random()**5*2.4+.5; al=int((90+165*random.random())*(1-Y/h)); d.ellipse([X-q,Y-q,X+q,Y+q],fill=(230,240,255,al))
    s=Image.alpha_composite(brilho(s,5,1.4),s); Image.alpha_composite(im,s).convert('RGB').save(D+'Fundos/menu_ceu.png')
ceu()
