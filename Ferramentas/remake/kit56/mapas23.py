"""Mapas refeitos com o feedback da noite de 22/12. python3 mapas23.py colgaia,monaco,..."""
from mapa56 import *
import subprocess
INTERIOR,INTERIOR2=64,128
PT=['pt_casa%d'%i for i in range(10)]; VILA=['g_vila1','g_vila2','g_vila3']; SP=['sp_predio%d'%i for i in range(8)]
def zona(c,x0,z0,x1,z1): c.oc.append((((x0+x1)/2,(z0+z1)/2),math.hypot(x1-x0,z1-z0)/2,[(x0,z0),(x1,z0),(x1,z1),(x0,z1)]))
def gente(c,ns,n,area,e=1.0,y=None,folga=1.0):
    k=0
    for _ in range(n*12):
        if k>=n: break
        x,z=c.r.uniform(area[0],area[2]),c.r.uniform(area[1],area[3]); k+=bool(c.por(c.r.choice(ns),x,z,c.r.uniform(0,360),e,0,folga=folga,y=y,assenta=False))
    return k
def tira_malhas(c,*pre): c.m.objs=[o for o in c.m.objs if not o['t'].startswith(pre)]
def colgaia():
    """COLÉGIO DE GAIA de raiz (22/12, 21:24), com a planta tirada das fotos: a Rua Pádua Correia com o bloco comprido e o 166, o portão ao
    lado do mural, o pátio em U com a escadaria ao fundo, o corredor do Setor D por dentro da ala norte, pavilhão, campo e a volta por trás"""
    pts=[(130,-100,0,7.6,22),(-82,-100,0,7.2,17),(-82,-58,0,6.6,17),(60,-58,0,6.8,18),(60,-9,0,6.6,18),(-24,-9,0,5.6,16),(-24,64,0,5.6,16),(-92,72,0,6.4,18),(-92,172,0,6.6,26),(96,172,0,7.4,30),(104,104,0,7.4,34),(152,58,0,7.4,26),(152,-100,0,7.6,24)]
    base=lambda X,Z:np.clip((np.maximum(np.abs(X-30)-215,np.abs(Z-36)-215))/60,0,1)*7
    def cam(t):
        k=t.d-t.w; C_=np.zeros(t.H.shape+(4,)); em=lambda x0,z0,x1,z1:(t.X>=x0)&(t.X<=x1)&(t.Z>=z0)&(t.Z<=z1); C_[...,0]=1
        for z in((-230,-126,260,-72),(-100,-74,96,10),(76,-100,100,-60)): C_[em(*z)]=(0,0,1,0)
        for z in((-46,2,0,62),(-114,60,-68,150),(100,6,140,40)): C_[em(*z)]=(0,0,0,1)
        p=k<2.2; C_[p]=C_[p]*.3+np.array([0,0,0,.7]); return C_
    ex=dict(ceu='dia',camadas=['relva','rk_asfalto','rk_calcada','rk_betao'],muro='granito',sol='fff0d8',solInt=2.4,solAlt=42,solRumo=35,ceuTopo='5a9ae4',ceuChao='f4f2ea',nevoeiroCor='e4e6e4',nevIni=260,nevFim=950,estradaInterior='piso_escola',estradaInterior2='madeira',ambiente='b4b8b8',estrada='rk_estrada_asfalto',ceuHdri='kloofendal')
    c=novo('ITM_Colgaia','colgaia',poli(pts,18),3,ex,base,cam,margem=130); P=c.P; c.oc=[]; F=lambda n,x,z,ry=0,e=1,col=0,y=0:c.kr(n,x,y,z,ry,e,col,True); kf=lambda x,z:int(P.arvore.query((x,z))[1])
    def lote(n,x,z,ry=0,e=1,col=1):
        ok=c.por(n,x,z,ry,e,col,folga=1.2,y=0); print('NAO COUBE',n,x,z) if not ok else 0; return ok
    # ---- 1. RUA: passeio, gradeamento, bloco comprido com o 166 (à esquerda de quem o vê da rua), mural e portão
    for i,x in enumerate((-38,-13.1,11.8,36.7,61.6)): lote('cg_rua166' if i==0 else 'cg_rua',x,-79.4,180)
    lote('cg_mural',-57.5,-85.5,180); [c.por('cg_gradim',x,-89.6,0,1,0,folga=.4,y=0) for x in range(-60,72,8)]; lote('cg_portal',0,0) if False else 0
    k=kf(-82,-80); p=P.P[k]; F('cg_gate',p[0],p[2],float(P.yaw[k]))
    x=-196
    while x<206:
        n=c.r.choice(PT); lo,hi=tam(n); w=hi[0]-lo[0]; c.por(n,x+w/2,-113.5-hi[2],0,1,1,folga=1.5,y=0); x+=w+.05
    for x in range(-188,200,17): c.m.add('carro',(x,0,-110.7),90,(1,1,1),c.r.randrange(6)) if c.r.random()<.55 and P.arvore.query((x,-110.7))[0]>9.2 else 0
    c.por('cg_paragem',20,-110.6,0,1,0,folga=.8); 
    # ---- 2. PÁTIO: ala norte, escadaria ao fundo da reta (nascente), alas do lado
    for x in(-.4,24.5,49.4): lote('cg_ala',x,12.3,180)
    lote('cg_ala',-47.6,12.3,180); lote('cg_ala',-72.6,12.3,180); lote('cg_corpo',82.5,-33.5,-90); lote('cg_ala',84.5,-57,-90); lote('cg_ala',84.5,-10,-90)
    lote('cg_xadrez',34,-33.5); lote('cg_jogo',12,-24.5,0,1,0)
    for x in(-52,-46.8,-41.6,-36.4,-31.2,-26,-20.8): lote('cg_tenda',x,-22.5,180); lote('cg_tenda',x,-45.5,0)
    lote('gt_plateia',-6,-41,0); lote('gt_plateia',4,-41,0); lote('gt_plateia',14,-41,0)
    for x,z in((-60,-33),(22,-45),(46,-24),(46,-45),(24,-21.5),(-12,-33)): c.por('cg_arvore',x,z,x*9,1.15,1,folga=1,y=0)
    for x in(12,36,60): c.por('cg_vaso',x,3.2,0,.7,1,folga=.6,y=0)
    for z in(-24.4,-42.6): c.por('cg_vaso',74.3,z,0,.8,1,folga=.6,y=0)
    for x in(-48,-30,-10,18,40): lote('jm_candeeiro',x,-34 if x not in(-30,) else -30,0,1,0)
    print('alunos',gente(c,['gt_escola0','gt_escola1','gt_escola0','gt_pe0'],34,(-62,-48,48,-19),y=0)); gente(c,['gt_escola0','gt_escola1'],8,(68,-24,78,-1),y=0)
    # ---- 3. CORREDOR DO SETOR D: edifício inteiro por cima da pista, cacifos, portas, quadros de avisos
    a,b=kf(-24,7.5),kf(-24,46); ks=list(range(a,b,4)); 
    for k in ks: p=P.P[k]; F('cg_tunel',p[0],p[2],float(P.yaw[k]))
    F('cg_portal',P.P[a-3][0],P.P[a-3][2],float(P.yaw[a-3])); F('cg_portal',P.P[ks[-1]+3][0],P.P[ks[-1]+3][2],float(P.yaw[ks[-1]+3])); zona(c,-35,0,-13,52)
    for j,k in enumerate(range(a-1,ks[-1]+3,2)):
        for s in(-1,1):
            q=P.ponto(k,s*(P.W[k]+2.1)); yw=float(P.yaw[k])-90*s; t=(j+(s>0)*2)%4
            if t in(0,2): F('cg_cacifos',q[0],q[2],yw)
            elif t==1: q=P.ponto(k,s*(P.W[k]+2.34)); c.m.add('painel:'+('porta_sala' if j%3 else 'porta_lab'),(q[0],0,q[2]),yw,(1.4,2.7,.08),0x24543f)
            else: q=P.ponto(k,s*(P.W[k]+2.34)); c.m.add('painel:quadro_avisos',(q[0],1.3,q[2]),yw,(2.4,1.5,.06),0x5a3a20)
        if j%4==1: c.luz(k,0,4.2,20,2.0,'fff0d8')
    for k in range(a-2,ks[-1]+3): P.flags[k]|=INTERIOR
    # ---- 4. PAVILHÃO (a pista passa por dentro), balneários e ginásio
    c.m.add('pavilhao',(-92,0,116),0,(36,10,56)); zona(c,-111,87,-73,145)
    for k in range(kf(-92,90),kf(-92,142)): P.flags[k]|=INTERIOR2
    lote('cg_tras',-128,60,90); lote('cg_ginasio',-132,112,90,1.05); lote('cg_piscina',-60,38,90,.9)
    # ---- 5. CAMPO, bancadas, balizas, vedação, pista de atletismo
    c.m.add('campo',(4,.04,122),90,(52,1,96)); zona(c,-47,94,55,150); F('cg_baliza',-42.5,122,-90,1,1,.06); F('cg_baliza',50.5,122,90,1,1,.06)
    for x in(-24,-2,20): lote('cg_bancada',x,88.5,0)
    for x in range(-45,58,6): c.por('cg_grade',x,152.5,0,1,1,folga=1,y=0)
    for z in range(97,150,6): c.por('cg_grade',58.5,z,90,1,1,folga=1,y=0)
    c.m.add('pista_vermelha',(70,.05,122),0,(10,1,60)); zona(c,64,91,76,153)
    for _ in range(9): F('gt_pe1',c.r.uniform(-34,42),c.r.uniform(100,144),c.r.uniform(0,360))
    # ---- 6. VOLTA POR TRÁS: bloco das traseiras, capela, barreira acústica da via rápida e bairro
    lote('cg_tras',119,-34,90); lote('cg_tras',119,2,90); lote('cg_capela',116,-72,-90,.95); lote('cg_estatua',102,-86) ; lote('cg_tras',30,54,0); lote('cg_tras',62,54,0) or lote('cg_tras',60,52,0); 
    for i in range(0,P.N,4):
        p=P.P[i]
        if p[0]>140 and -80<p[2]<50: x,z=c.lado(i,P.W[i]*1.0+4.6); x2,z2=c.lado(i,-P.W[i]-4.6); c.por('cg_barreira',x if x>p[0] else x2,p[2],-90,1,1,folga=2,y=0)
    zona(c,-112,-75,100,20); n=0
    for _ in range(9000):
        if n>=230: break
        x,z=c.r.uniform(-215,270),c.r.uniform(-205,275)
        if -112<x<166 and -112<z<184: continue
        n+=bool(c.por(c.r.choice(PT+VILA+['sp_predio1']),x,z,math.degrees(math.atan2(30-x,36-z))//15*15,1,1,folga=4))
    # ---- jardins e alunos
    c.oc.pop(-1-n) if False else 0
    c.enche(['cg_arvore'],60,3,24,(1.0,1.5),1,area=(-112,20,150,180)); c.enche(['cg_arvore','av_velha_verde'],26,3,18,(.8,1.0),1,area=(-140,-90,175,190)); c.enche(['g_oliveira'],8,3,18,(.8,1),0,area=(90,-100,140,100))
    for _ in range(60): i=c.r.randrange(P.N); x,z=c.lado(i,c.r.choice((-1,1))*(P.W[i]+c.r.uniform(2.6,6))); c.por(c.r.choice(['gt_escola0','gt_escola1','gt_chao0'] if z>-90 else ['gt_escola0','gt_pe0','gt_pe1']),x,z,P.yaw[i]+c.r.choice((90,-90)),1,0,folga=1.3)
    for x,z,r in((-14,-28,90),(14,-28,-90)): c.m.add('cesto',(x,0,z),r,(1,1,1)) if False else 0
    jogo(c,candeeiros=14,rampas=((.86,5),)); k=kf(100,130); c.m.add('bola_gigante',P.ponto(k),P.yaw[k],(3.6,4.4,4.6),COLIDE); c.gravar()
def livre(c,o,r):
    x,z=o['p'][0],o['p'][2]; q=[(x-r,z-r),(x+r,z-r),(x+r,z+r),(x-r,z+r)]; return not any((x-a[0])**2+(z-a[1])**2<(R_+r*1.5)**2 and sat(q,k) for a,R_,k in c.oc)

def yawp(P,a,b): return math.degrees(math.atan2(b[0]-a[0],b[1]-a[1]))
def monaco():
    """MÓNACO com a ordem verdadeira do circuito: reta, Sainte-Dévote, Beau Rivage, Massenet, Casino, Mirabeau, gancho, Portier, túnel, chicane, Tabac, piscina, Rascasse, Noghès"""
    pts=[(-118,-150,3,7.6,20),(-108,20,3,7.6,60),(-96,66,4,7.2,16),(-30,112,13,7,40),(60,150,22,7,40),(112,176,25,7,20),(156,166,25,7.2,24),(206,112,20,7,18),(172,82,17,7.2,9),(212,58,12,7,10),(196,16,4,7,22),(110,6,3,7.4,90),(26,14,3,7.2,18),(8,30,3,6.8,14),(-22,22,3,7,18),(-54,14,3,7,18),(-58,-34,3,7,18),(-42,-52,3,6.8,14),(-42,-92,3,6.8,14),(-60,-110,3,6.8,14),(-62,-152,3,7,16),(-80,-184,3,7,14),(-110,-184,3,7,14)]
    agua=lambda X,Z:np.clip(np.minimum((X+22)/5,(-4-Z)/5),0,1)*(Z>-400)
    def base(X,Z):
        h=2.4+np.clip((Z-20)/150,0,1.7)*24+np.clip((-150-X)/110,0,1)*30+1.2*ruido2(X,Z,60,3)*(Z>30); r=np.hypot((X+20)/1.5,Z+262); h=np.where(r<62,np.maximum(h,3+30*np.clip((62-r)/16,0,1)),h); w=agua(X,Z)*(r>=60); return h*(1-w)-6*w
    def cam(t): k=t.d-t.w; C_=np.zeros(t.H.shape+(4,)); C_[...,2]=np.clip(1-(k-9)/4,0,1); C_[...,3]=(t.H<.5); C_[...,2]*=1-C_[...,3]; C_[...,0]=1-C_[...,2]-C_[...,3]; return C_
    ex=dict(ceu='dia',agua=0.0,camadas=['relva','rk_calcada','rk_betao','rk_areia'],muro='barreira',estrada='rk_estrada_asfalto',sol='fff0d0',solInt=2.5,solAlt=48,solRumo=150,ceuTopo='3a8ae0',ceuChao='d8ecff',nevoeiroCor='cfe4f8',nevIni=260,nevFim=1100,ambiente='b8c4d4',ceuHdri='kloofendal',curvas=1)
    c=novo('ITM_Monaco','monaco',poli(pts,20),5,ex,base,cam,margem=140); P=c.P; F=lambda n,x,y,z,ry=0,e=1,col=0:c.kr(n,x,y,z,ry,e,col,True); B=['mc_belle%d'%i for i in range(4)]; T=['mc_torre%d'%i for i in range(3)]
    c.m.add('mar',(338,0,-204),0,(720,1,400)); 
    kf=lambda x,z:int(P.arvore.query((x,z))[1])
    # túnel à beira-mar (Portier -> chicane): lado +x da peça = direita da pista
    a,b=kf(186,10),kf(56,8); 
    for k in range(a,b,4): p=P.P[k]; F('mc_tunel',p[0],p[1]-.05,p[2],float(P.yaw[k]))
    for k in range(a,b,7): c.luz(k,0,4.8,20,2.0,'ffe0a8')
    q0,q1=P.P[a],P.P[b]; zona(c,q1[0]-3,min(q0[2],q1[2])-11,q0[0]+3,max(q0[2],q1[2])+11)
    # boxes entre a reta e a piscina, bancadas e piscina olímpica
    for z in(-140,-115,-90): F('mc_box',-86.5,3,z,-90,.94,1); zona(c,-93,z-12,-81,z+12)
    F('mc_piscina',-74.5,2.9,-44,0,.8,1); zona(c,-83,-60,-66,-28)
    for z in(-128,-106,-84,-20): c.por('mc_bancada',-29.5,z,-90,.62,1,folga=1.2,y=3) if z!=-20 else c.por('mc_bancada',-45,z,-90,.62,1,folga=1.2,y=3)
    for x,z,ry in((-128,-120,90),(-128,-60,90),(-126,-30,90),(-126,0,90)): c.por('mc_bancada',x-6,z,ry,.9,1,folga=1.5)
    # porto: cais, iates nas passadeiras, iates grandes ao largo
    for z in range(-150,-6,10): F('mc_cais',-23,3,z,-90,1,1)
    for x in range(-14,52,10): F('mc_cais',x,3,-5.5,0,1,1)
    for i,z in enumerate(range(-145,-15,10)): F('mc_iate%d'%(i%2),-8,-.5,z,90+(i%2)*180,.72)
    for i,x in enumerate(range(8,50,9)): F('mc_iate%d'%(i%2),x,-.5,-22,180*(i%2),.72)
    for x,z,n,e,r in((60,-70,'mc_iate2',1.3,20),(30,-110,'mc_iate2',1.1,-30),(110,-60,'g_iate',1.0,70),(150,-120,'mc_iate2',1.6,100),(60,-160,'mc_iate1',1.2,10),(220,-50,'mc_iate2',1.2,-60),(120,-190,'g_iate',1.2,40),(24,-52,'mc_iate0',1.0,60),(90,-28,'mc_iate1',.9,90)): F(n,x,-.8,z,r,e)
    # rochedo com o palácio, casino na praça
    F('mc_palacio',-20,c.y(-20,-262)-.4,-262,0,1,1); zona(c,-56,-280,16,-246)
    for x,z,ry in((128,118,0),(130,122,20),(120,125,0)):
        if c.por('mc_casino',x,z,ry,.82,1,folga=2): print('casino',x,z); break
    zona(c,-49,-178,0,5); zona(c,-4,-16,62,2); c.agua=1.6
    # prédios à volta, torres na encosta
    for l in(1,-1): c.rua(B,l,recuo=4.5,gap=.6,folga=2.4,prob=.95)
    c.enche(B+T,70,16,130,alinha=True,ymin=2.2,incl=.9); c.enche(T,34,34,170,ymin=8,incl=1.1)
    for i in range(0,P.N,8):
        for l in(1,-1):
            x,z=c.lado(i,l*(P.W[i]+3.0))
            if P.dist_pista(x,z)[0]>P.W[i]+2 and livre(c,dict(p=(x,0,z)),.7) and c.y(x,z)>1.5: c.add('palmeira',x,c.y(x,z),z,c.r.uniform(0,360),(1,c.r.uniform(1,1.35),1))
    gente(c,['gt_pe0','gt_pe1','gt_pe2'],26,(-60,-160,-24,10),y=3); gente(c,['gt_pe0','gt_pe1'],14,(60,110,170,160))
    jogo(c,candeeiros=10,rampas=((.29,5),)); k=kf(-58,-10); c.m.add('bola_gigante',P.ponto(k),P.yaw[k],(3.8,4.7,4.7),COLIDE); [c.m.add('poste',P.ponto(kf(x,z),l),P.yaw[kf(x,z)]) for x,z,l in((-108,-40,2.6),(-110,-10,-2.6))]; c.gravar()
def linha(c,x0,z0,x1,z1,h):
    """parede de sala: maciça onde a pista não passa, portal onde passa"""
    P=c.P; L=math.hypot(x1-x0,z1-z0); n=int(L/1.0); al=x1!=x0; est=[]
    for i in range(n+1):
        x,z=x0+(x1-x0)*i/n,z0+(z1-z0)*i/n; d,k=P.arvore.query((x,z)); est.append(d<P.W[k]+1.4)
    i=0; port=[]
    while i<n:
        j=i
        while j<n and est[j]==est[i]: j+=1
        t=(i+j)/2/n; x,z=x0+(x1-x0)*t,z0+(z1-z0)*t; w=(j-i)*L/n
        c.m.add('portal' if est[i] else 'parede',(x,0,z),0 if al else -90,(w,h,.8)); port+= [(x,z,w,0 if al else 90)] if est[i] else []
        a=(w/2,.5) if al else (.5,w/2); zona(c,x-a[0],z-a[1],x+a[0],z+a[1]) if not est[i] else 0
        i=j
    return port
def pizzaria():
    """PIZZARIA v3 (22/12, 22h): 404 x 330 m e 13 salas, com a planta da FNAF 1. A pista é toda de alcatifa roxa.
    palco + sala de festas · bastidores · enseada do pirata · arrumos · corredor oeste · gabinete · corredor este · sala de jogos · cozinha · corredor das casas de banho · 2 casas de banho · sala das máquinas (no meio, vê-se dos corredores)"""
    H=12; W=6.2
    pts=[(72,100),(-74,100),(-112,120),(-166,112),(-168,26),(-128,2),(-124,-62),(-50,-66),(-50,-145),(48,-146),(100,-136),(168,-148),(166,-66),(112,-52),(120,12),(176,28),(178,114),(125,122),(124,62),(76,34),(-70,22),(-78,60),(76,62)]
    pts=[(x,z,0,W,14) for x,z in pts]
    c=novo('ITM_Pizzaria','pizzaria',poli(pts,14,6),4,{"ceu":"interior","area":[-202,-180,404],"curvas":1,"estrada":"alcatifa","muroCor":"c8b8e8","ambiente":"b4a4bc"},None); P=c.P; c.oc=[]; F=lambda n,x,z,ry=0,e=1,y=0,col=1:c.kr(n,x,y,z,ry,e,col,True); dist=lambda x,z:P.arvore.query((x,z))[0]; kf=lambda x,z:int(P.arvore.query((x,z))[1])
    c.m.add('edificio',(0,0,-15),0,(404,H,330))
    for q in((-100,0,-100,150),(100,-10,100,150),(-100,0,-70,0),(-30,0,30,0),(70,0,100,0),(-202,60,-100,60),(-202,-20,-100,-20),(-160,-100,-160,-20),(-160,-100,-70,-100),(-70,-180,-70,-100),(-70,-100,-70,0),(-30,-180,-30,-110),(-30,-110,-30,0),(30,-180,30,-110),(30,-110,30,0),(-30,-110,30,-110),(70,-180,70,-100),(70,-100,70,0),(70,-100,202,-100),(70,-10,202,-10),(150,-10,150,150),(150,70,202,70),(-100,120,-52,120),(52,120,100,120)): linha(c,*q,H)
    T=lambda n,x,z,ry=0,e=1,f=.9:c.por(n,x,z,ry,e,1,folga=f,y=0) or print('NAO COUBE',n,x,z)
    # palco e sala de festas
    F('pz_show',0,135.5,180,1.5); zona(c,-22,126,22,146); c.m.add('g_kr:pz_tapete',(0,0,60),0,(1,1,9),0)
    for x in(-34,-43,34,43): c.m.add('g_kr:pz_estrelas',(x,2,119.4),180,(1,1,1),0) if abs(x)>50 else 0
    for x in(-62,-46,46,62): T('pz_festa',x,113,90) 
    for z in(80.5,42,8):   # mesas compridas em grupos, como na planta (3 filas)
        for x in range(-90,95,9): c.por('pz_festa',x,z,90,1,1,folga=1.3,y=0)
    for x in(-95,95):
        for z in range(4,118,4): 
            if dist(x,z)>W+3 and livre(c,dict(p=(x,0,z)),1.0): c.m.add('arcade',(x+(-3 if x<0 else 3),0,z),90 if x<0 else -90,(1,1,1),c.r.randrange(6)); zona(c,x-4,z-1,x+4,z+1)
    # bastidores (cabeças suplentes a toda a volta)
    for x in(-190,-177,-164,-151,-138,-125,-112): c.por('pz_oficina',x,146.5,180,1,1,folga=.9,y=0)
    for z in(137,124,111,98,85,72): c.por('pz_oficina',-198.4,z,90,1,1,folga=.9,y=0); c.por('pz_oficina',-103.4,z,-90,1,1,folga=.9,y=0)
    for x,z in((-138,84),(-126,92),(-140,98)): c.por('pz_oficina',x,z,20,1,1,folga=1.2,y=0)
    # enseada do pirata
    T('pz_enseada',-196,20,90,1.35); T('pz_enseada',-114,34,-90,1.0); [c.por('caixote' if False else 'ga_pipas',x,z,x*7,.9,1,folga=1,y=0) for x,z in((-196,50),(-188,54),(-150,54),(-140,50),(-196,-12),(-186,-14),(-150,-14),(-110,50),(-108,14),(-146,30),(-140,38),(-148,10))]
    # arrumos
    for x in(-150,-139,-105,-94,-83): c.por('pz_estante',x,-97.4,0,1,1,folga=.9,y=0); c.por('pz_estante',x,-22.6,180,1,1,folga=.9,y=0)
    for z in(-90,-79,-68,-57,-46,-35): c.por('pz_estante',-157.4,z,90,1,1,folga=.9,y=0)
    for z in(-30,-42,-86): c.por('pz_estante',-73.4,z,-90,1,1,folga=.9,y=0)
    for _ in range(40): x,z=c.r.uniform(-152,-78),c.r.uniform(-94,-26); c.m.add('caixote',(x,0,z),c.r.uniform(0,90),(1.6,)*3,0) if dist(x,z)>9.5 and livre(c,dict(p=(x,0,z)),1.3) else 0; zona(c,x-1.2,z-1.2,x+1.2,z+1.2)
    # corredores: estrelas, desenhos e cartazes nas paredes; luzes frias
    for x,ry in((-69.4,90),(-30.6,-90),(30.6,90),(69.4,-90)):
        for z in range(-168,-4,18):
            if dist(x,z)>W+1.2: F('pz_estrelas',x,z,ry,1,.2,0)
    for x in(-34,34,-66,66):
        for z in range(-170,-10,7): c.m.add('arcade',(x,0,z),90 if x in(34,-66) else -90,(1,1,1),c.r.randrange(6)) if dist(x,z)>W+3 and livre(c,dict(p=(x,0,z)),1) and c.r.random()<.4 else 0
    # gabinete do segurança: portas blindadas dos dois lados
    for x in(-30,30): k=kf(x,-146); p=P.P[k]; F('pz_porta',p[0],p[2],float(P.yaw[k]),.9,0,0)
    T('pz_seguranca',0,-170,0,1.5); [c.por('pz_estante',x,-113.4,180,1,1,folga=.9,y=0) for x in(-20,20)]; F('pz_estrelas',0,-111,180,1,2,0)
    # sala das máquinas, no meio: vê-se pelas portas
    for _ in range(26): x,z=c.r.uniform(-26,26),c.r.uniform(-104,-6); c.m.add('caixote',(x,0,z),c.r.uniform(0,90),(1.8,)*3,0)
    # sala de jogos
    T('pz_premios',84,-176,0,1.2); T('pz_premios',196,-120,-90,1.2); c.m.add('piscina_bolas',(120,0,-116),0,(26,1.6,14),0); zona(c,106,-124,134,-108); c.m.add('piscina_bolas',(134,0,-169),0,(22,1.6,12),0); zona(c,122,-176,146,-162)
    for z in(-103.5,-176.5):
        for x in range(76,200,4): c.m.add('arcade',(x,0,z),180 if z>-150 else 0,(1,1,1),c.r.randrange(6)) if dist(x,z)>W+2.6 and livre(c,dict(p=(x,0,z)),1.2) else 0
    for z in range(-170,-106,4): c.m.add('arcade',(198,0,z),-90,(1,1,1),c.r.randrange(6)) if dist(198,z)>W+2.6 and livre(c,dict(p=(198,0,z)),1.2) else 0
    # cozinha
    for x in(82,99,137,154,171,188): c.por('pz_cozinha',x,-13.6,180,1,1,folga=.9,y=0); c.por('pz_cozinha',x,-96.4,0,1,1,folga=.9,y=0)
    for z in(-84,-67,-50,-33): c.por('pz_cozinha',198.4,z,-90,1,1,folga=.9,y=0); c.por('pz_cozinha',73.6,z,90,1,1,folga=.9,y=0)
    for x,z in((140,-34),(140,-84),(158,-36),(92,-78),(116,-80)): c.por('pz_cozinha',x,z,0,.9,1,folga=1.5,y=0)
    # casas de banho
    for x in(158,171,184,196): c.por('pz_wc',x,-7.6,0,1,1,folga=.9,y=0); c.por('pz_wc',x,67.6,180,1,1,folga=.9,y=0); c.por('pz_wc',x,72.6,0,1,1,folga=.9,y=0); c.por('pz_wc',x,146.6,180,1,1,folga=.9,y=0)
    for z in(4,17,30,43,56,82,95,108,121,134): c.por('pz_wc',198.6,z,-90,1,1,folga=.9,y=0); c.por('pz_wc',153.0,z,90,1,1,folga=.9,y=0)
    for x,ry in((100.6,90),(149.4,-90)):
        for z in range(4,146,18):
            if dist(x,z)>W+1.2: F('pz_estrelas',x,z,ry,1,.2,0)
    for z in(30,44,86,98): c.por('pz_festa',142,z,0,1,1,folga=1.2,y=0)
    # luzes: quentes na sala, frias nos corredores, uma cor por sala
    for x in(-75,-25,25,75):
        for z in(20,60,104): c.m.add('luz_teto',(x,H-1.2,z),0,(1,1,1),0)
    for x,z,cor,al,it in((-50,-30,'9ac0a8',30,1.4),(-50,-74,'9ac0a8',30,1.5),(-50,-118,'8ab0a0',28,1.2),(-50,-150,'9ac0a8',30,1.5),(50,-40,'9ac0a8',30,1.3),(50,-96,'8ab0a0',28,1.2),(50,-148,'9ac0a8',30,1.5),(0,-146,'ffe0a0',36,2.2),(0,-60,'ff8a5a',40,1.3),(-150,20,'9a6aff',50,2.6),(-120,34,'5a8aff',40,1.8),(-150,104,'ffb87a',52,2.1),(-118,130,'ffb87a',34,1.5),(-118,-60,'ffd8a0',50,1.8),(-90,-66,'ffd8a0',34,1.3),(110,-142,'ff6ad0',46,2.2),(166,-140,'5ad8ff',46,2.2),(110,-56,'fff0d0',44,2.2),(166,-56,'fff0d0',44,2.2),(124,30,'ffd8a0',36,1.7),(124,100,'ffd8a0',36,1.7),(176,30,'c8f0ff',44,2.0),(176,110,'c8f0ff',44,2.0),(0,116,'ff9ad0',46,2.8),(-60,90,'8ac8ff',44,1.7),(60,90,'ffd84a',44,1.7),(-60,40,'ff9ad0',44,1.6),(0,40,'ffd8a0',46,1.7),(60,30,'8ac8ff',44,1.6)): c.m.add('g_luz',(x,8.2,z),0,(al*1.3,it*2.8,1),int(cor,16))
    for x in(-13,0,13): c.m.add('g_luz',(x,8.5,124),0,(28,3.4,1),0xffe0b0)
    gente(c,['gt_pe0','gt_pe1'],22,(-92,6,92,116),y=0)
    jogo(c,chevrons=True,dirigivel=False,rampas=((.9,4.6),)); k=kf(-50,-104); c.m.add('esmagador',(P.P[k,0],6.1,P.P[k,2]),P.yaw[k],(P.W[k],4,0)); k=kf(138,-60); c.m.add('bola_gigante',P.ponto(k),P.yaw[k],(3.2,3.8,4.6),9478); c.gravar()
def inside(P,x,z):
    """dentro do circuito?"""
    A_=P.P[:,[0,2]]; B=np.roll(A_,-1,0); c=((A_[:,1]>z)!=(B[:,1]>z))&(x<(B[:,0]-A_[:,0])*(z-A_[:,1])/(B[:,1]-A_[:,1]+1e-9)+A_[:,0]); return c.sum()%2==1
def arena():
    """Neo Química Arena como nas fotografias: cobertura branca em moldura, topos abertos e baixos, fachadas de placas brancas, painel de LED, parques de estacionamento, comboio e o bairro na encosta"""
    import mapas56a as A
    pts=[(-62,-46),(62,-46),(66,-8,0,6.6,12),(66,46),(14,46),(-4,16,0,6.4,14),(-30,16,0,6.4,14),(-46,46,0,6.6,14),(-66,46,0,7,16),(-66,118,0,7,22),(40,118,0,7.4,20),(62,146,0,7,20),(150,146,0,7,26),(150,20,0,7,24),(124,-20,0,6.8,20),(150,-60,0,6.8,20),(150,-128,0,7,26),(-20,-128,0,7.2,20),(-46,-104,0,7,18),(-120,-104,0,7,24),(-120,-46,0,7,20)]
    def cam(t): C_=np.zeros(t.H.shape+(4,)); d=(np.abs(t.X)<56)&(np.abs(t.Z)<37); C_[...,0]=d; C_[...,1]=(~d)&(np.abs(t.X)<98)&(np.abs(t.Z)<86); g=np.clip((np.hypot(t.X-10,t.Z-10)-205)/12,0,1); C_*=(1-g)[...,None]; C_[...,3]=g; C_[...,2]=1-C_[...,0]-C_[...,1]-g; return C_
    LJ=['sp_loja%d'%i for i in range(6)]; FV=['fv_casa_laje','fv_casa_tijolo','fv_casa_escada']
    c=novo('ITM_Arena','arena',poli(pts,16),11,dict(ceu='tarde',camadas=['relva_estadio','rk_betao','k5_mosaico_sp','relva'],estrada='rk_estrada_asfalto',muro='muro_pb',camadasTam=[0,0,6,0],sol='ffc890',solInt=2.1,solAlt=24,solRumo=-55,ceuTopo='5a4a9a',ceuChao='ffb888',ceuExposicao=1.1,ambiente='9a8aa8',nevoeiroCor='e0b8b0',nevIni=200,nevFim=900,curvas=1),lambda X,Z:0*X+14*np.clip((np.hypot(X-10,Z-10)-200)/110,0,1)*np.clip((np.abs(Z-196)-14)/30,0,1),cam); P=c.P; c.oc=[]
    for x in range(-72,73,24): c.por('ar_bancada',x,-60,0,1,1,folga=2.0); c.por('ar_bancada',x,60,180,1,1,folga=2.0)
    for z in(-36,-12,12,36): c.por('ar_topo',-80,z,90,1,1,folga=2); c.por('ar_topo',80,z,-90,1,1,folga=2)
    print('led',c.por('ar_led',4,93.5,0,1,1,folga=2),c.por('ar_led',0,-93,180,.95,1,folga=2)); c.oc.append(((0,0),130,[(-98,-86),(98,-86),(98,86),(-98,86)]))
    # moldura da cobertura por cima de tudo (a pista passa por baixo) e fachadas
    c.kr('ar_cobertura',0,0,0,0,1,0,True); FA=lambda n,x,z,ry:(c.kr(n,x,0,z,ry,1,0 if 'tunel' in n else 1,True),zona(c,x-23,z-3,x+23,z+3))
    FA('ar_facha_tunel',-66,95,0); FA('ar_facha',70,95,0); FA('ar_facha',-70,-92.6,180); FA('ar_facha',66,-95,180)
    c.kr('ar_telao',-101,0,12,90,.95,1,True); c.kr('ar_telao',101,0,0,-90,.95,1,True); zona(c,-104,-2,-98,26); zona(c,98,-14,104,14)
    for x in range(-270,300,60): zona(c,x-30,186,x+30,206); c.kr('ar_comboio',x,c.y(x,196)-.1,196,0,1,0,True)
    print('campo5',c.por('ar_campo5',-122,2,90,1,1,folga=2) or c.por('ar_campo5',-126,20,90,1,1,folga=2))
    fora=1 if math.hypot(*np.subtract(c.lado(350,20),(0,0)))>math.hypot(*np.subtract(c.lado(350,-20),(0,0))) else -1
    # estacionamento a toda a volta do estádio, do lado de dentro da pista
    pk=0
    for x in range(-150,151,25):
        for z in range(-130,150,18):
            if max(abs(x)-104,abs(z)-98)<8: continue
            for dx,dz in((0,0),(6,0),(-6,0),(0,5),(0,-5)):
                if inside(P,x+dx,z+dz) and c.por(c.r.choice(['ar_parque','ar_parque1']),x+dx,z+dz,0,1,1,folga=3.4): pk+=1; break
    print('parques',pk)
    # rua a sério: lojas encostadas às duas margens, depois prédios e casas a subir
    c.rua(['ar_parque','ar_parque1'],-fora,recuo=4,gap=1,folga=3.4,prob=.8); c.rua(LJ,fora,recuo=5.2,gap=.1,folga=3.4,prob=.9)
    for l in(fora,): c.rua(LJ+['sp_predio0','sp_predio1','sp_predio3']+FV,l,recuo=20,gap=1.5,folga=4,prob=.9)
    c.enche(['sp_predio%d'%i for i in range(8)],34,34,150,alinha=True); c.enche(FV+LJ,220,24,170,alinha=True)
    c.enche(['sp_metro','sp_banca'],10,1.4,5,alinha=True); c.enche(['sp_barraca'],18,1.2,5,alinha=True)
    for _ in range(46): i=c.r.randrange(P.N); x,z=c.lado(i,c.r.choice((-1,1))*(P.W[i]+c.r.uniform(2.6,4.6))); c.por(c.r.choice(['gt_pe0','gt_pe1','gt_pe2']),x,z,0,1,0,folga=1.0)
    c.enche(['av_ipe_am0','av_ipe_rx1','av_velha_verde'],22,2,40,(.7,1.0),1)
    for i in range(0,P.N,10):
        for l in(1,-1):
            x,z=c.lado(i,l*(P.W[i]+3)); 
            if abs(x)>90 or abs(z)>90: c.por('br_bandeira',x,z,P.yaw[i],.7,0,folga=1,ocupa=False) if c.r.random()<.25 else 0
    c.m.add('campo',(0,.05,0),90,(66,1,104)); jogo(c,candeeiros=16,rampas=((.5,5),))
    for i,am in((.36,4.6),(.82,4.8)): p=P.ponto(int(P.N*i)); c.m.add('bola_gigante',p,P.yaw[int(P.N*i)],(3.8,4.6,4.6),COLIDE)
    k=int(P.N*.62); c.m.add('comboio',P.ponto(k),P.yaw[k],(P.W[k],11,.3)); [c.m.add('poste',P.ponto(int(P.N*f),l),P.yaw[int(P.N*f)]) for f,l in((.18,2.6),(.2,-2.6),(.72,0))]; c.gravar()
def batalha():
    """DINO vs MAGMA: a selva viva e o forte do Dino de um lado, as terras queimadas e o vulcão do Magma do outro; um só gigante de cada, frente a frente no meio"""
    pts=[(-130,-140,3,8),(40,-150,4,8.4,30),(70,-110,5,7.8,20),(150,-110,8,8,28),(170,-20,14,7.8,26),(110,10,18,7.6,20),(120,80,14,7.8,22),(60,110,8,8,22),(20,60,5,7.6,18),(-40,60,4,7.8,22),(-50,130,6,8,26),(-150,130,9,8,30),(-170,40,6,7.8,26),(-110,0,4,7.8,20),(-120,-60,3,7.8,22),(-180,-90,3,8,26)]
    def base(X,Z): r=np.hypot(X-250,Z-230); return 2+3.5*ruido2(X,Z,90,5)+60*np.clip((300-r)/230,0,1)**1.6+22*np.clip((np.hypot(X,Z)-230)/110,0,1)
    lado=lambda x,z:x*.92+z*.4-26   # <0 Dino, >0 Magma
    def cam(t):
        k=t.d-t.w; C_=np.zeros(t.H.shape+(4,)); n=ruido2(t.X,t.Z,46,3); M=np.clip((lado(t.X,t.Z)+14*(n-.5))/16+.5,0,1); L=np.clip((n-.72)*5,0,1)*(k>5)*(M>.8); C_[...,1]=L; b=np.clip(1-(k-1)/3,0,1)*(1-L); C_[...,2]=b; C_[...,3]=M*(1-L-b); C_[...,0]=np.clip(1-C_[...,1:].sum(-1),0,1); return C_
    ex=dict(ceu='tarde',camadas=['relva','lava','rk_terra','k5_cinza'],estrada='rk_estrada_fissurado',muro='barreira',muroCor='8a7060',sol='ffb070',solInt=2.4,solAlt=20,solRumo=-130,ambiente='8a6a62',nevoeiroCor='a86a4a',nevIni=130,nevFim=820,ceuTopo='3a2a50',ceuChao='ff8a4a',ceuExposicao=1.0,curvas=1)
    c=novo('ITM_Batalha','batalha',poli(pts,24),13,ex,base,cam); P=c.P; c.oc=[]; c.kr('dm_vulcao',262,30,240,0,1.55,0,True); RU=['dm_ruina%d'%i for i in range(4)]
    d,m=(-28,-46),(40,6); y1,y2=c.y(*d),c.y(*m); r=yawp(P,d,m); c.m.add('gigante:5',(d[0],y1-1,d[1]),r,(46,1,1),0); c.m.add('gigante:13',(m[0],y2-1,m[1]),r+180,(50,1,1),0); zona(c,d[0]-13,d[1]-13,d[0]+13,d[1]+13); zona(c,m[0]-14,m[1]-14,m[0]+14,m[1]+14)
    X1=(-260,-250); dino=lambda x,z:lado(x,z)<-6
    def esp(ns,n,dmin,dmax,e=(1,1),col=1,lad=-1,dy=0,incl=.7,olha=None):
        f=0
        for _ in range(n*16):
            if f>=n: break
            i=c.r.randrange(P.N); s=c.r.choice((-1,1)); x,z=c.lado(i,s*(P.W[i]+c.r.uniform(dmin,dmax))); 
            if (lado(x,z)<0)!=(lad<0): continue
            q=c.P.arvore.query((x,z)); 
            if q[0]<P.W[q[1]]+dmin or max(abs(c.y(x+2,z)-c.y(x,z)),abs(c.y(x,z+2)-c.y(x,z)))/2>incl: continue
            f+=bool(c.por(c.r.choice(ns),x,z,yawp(P,(x,z),olha)+c.r.uniform(-15,15) if olha else c.r.uniform(0,360),c.r.uniform(*e),col,dy=dy))
        print(ns[0],f)
    # DINO: forte, catapultas apontadas ao Magma, estandartes azuis, selva cerrada
    for x,z in((-72,-100),(-78,92),(-215,0),(-215,-30),(-60,-100)): print('forte',c.por('dm_forte',x,z,yawp(P,(x,z),m),.9 if x>-200 else 1,1,folga=2,dy=-.3))
    esp(['dm_catapulta'],9,3,22,(1,1.2),1,-1,olha=m); esp(['dm_estandarte'],26,1.6,5,(.8,1),0,-1); esp(['av_velha_verde'],26,3,60,(.9,1.5),1); esp(['dm_ovo'],9,3,14,(1,1),1); esp(['dm_feto'],170,1.8,40,(.8,1.6),0,-1,incl=1); esp(['dm_barricada'],16,1.6,8)
    # MAGMA: ruínas a arder, estandartes vermelhos, árvores queimadas, ossos
    esp(['dm_estandarte2'],22,1.6,5,(.8,1),0,1); esp(RU,46,6,110,(.8,1.2),1,1,-.4); esp(['dm_osso'],3,6,40,(1,1.4),1,1); esp(['dm_arvore'],80,3,100,(.7,1.6),0,1,incl=1); esp(['dm_escudo'],8,2.5,9,(1,1),1,1); esp(['dm_rocha'],80,3,110,(.6,2.2),1,1,-.4,1.6)
    esp(['dm_rocha'],16,6,100,(.6,1.6),1,-1,-.4,1.6); c.enche(['av_velha_verde','g_oliveira'],50,30,120,(1,1.7),1,area=(-300,-300,-40,300),incl=1)
    n=0
    for _ in range(900):
        if n>=80: break
        i=c.r.randrange(P.N); x,z=c.lado(i,c.r.choice((-1,1))*(P.W[i]+c.r.uniform(4,40)))
        if lado(x,z)>0 and P.dist_pista(x,z)[0]>P.W[i]+3: c.m.g('fogo',x,c.y(x,z)-.2,z,3,c.r.uniform(3,7),3,'ff8a2a',0,BRILHA); n+=1
    for i in range(0,P.N,16): p=P.P[i]; c.luz(i,0,8,34,1.5,'ff7a3a' if lado(p[0],p[2])>0 else 'c8e8ff')
    jogo(c,dirigivel=False,rampas=((.3,5),(.74,5))); [c.m.add('bomba',P.ponto(int(P.N*f)),P.yaw[int(P.N*f)],(6,8,.4*i)) for i,f in enumerate((.1,.4,.62))]; k=int(P.N*.52); c.m.add('esmagador',P.ponto(k),P.yaw[k],(P.W[k],5,0)); k=int(P.N*.88); c.m.add('bola_gigante',P.ponto(k),P.yaw[k],(4,4.8,4.8),COLIDE); c.gravar()
def gaia():
    """RIBEIRA DE GAIA: cais largo com esplanadas, caves com o nome no telhado, casas coloridas, rabelos, teleférico e a ponte"""
    pts=[(-170,-92,3,8),(110,-92,3,8.4,20),(160,-60,3,7.6,18),(150,-20,4,7.4,16),(90,-10,6,7.2,14),(80,30,9,7.2,14),(140,50,13,7.4,18),(150,100,17,7.6,22),(60,118,20,7.6,20),(40,80,17,7.2,14),(0,76,15,7.2,14),(-16,40,11,7.2,14),(-60,36,10,7.2,14),(-76,84,14,7.4,18),(-150,92,16,7.6,22),(-172,30,11,7.4,18),(-120,4,7,7.2,14),(-130,-34,5,7.2,14),(-205,-40,4,7.6,20),(-210,-86,3,7.8,20)]
    base=lambda X,Z:np.where(Z<-121,-5,2.9)+np.clip((Z+40)/190,0,1.6)*17+1.0*ruido2(X,Z,70,2)*np.clip((Z+70)/40,0,1)
    ex=dict(ceu='tarde',agua=0.0,camadas=['relva','rk_calcada','rk_calcada','rk_areia'],estrada='rk_estrada_calcada',muro='granito',sol='ffd09a',solInt=2.3,solAlt=24,solRumo=140,ceuHdri='kloofendal',curvas=1)
    def cam(t): k=t.d-t.w; C_=np.zeros(t.H.shape+(4,)); C_[...,2]=np.clip(1-(k-6)/4,0,1); C_[...,2]=np.maximum(C_[...,2],(t.Z<-66)&(t.Z>-122)); C_[...,3]=(t.Z<=-122); C_[...,2]*=1-C_[...,3]; C_[...,0]=1-C_[...,2]-C_[...,3]; return C_
    c=novo('ITM_CavesGaia','caves',poli(pts,17),16,ex,base,cam,margem=130); P=c.P; c.oc=[]; c.m.add('mar',(0,0,-213),0,(900,1,186)); F=lambda n,x,y,z,ry=0,e=1,col=0:c.kr(n,x,y,z,ry,e,col,True)
    # do lado de terra do cais: caves intercaladas com casas coloridas
    x=-186; k=0
    while x<118:
        if k%3==0: c.por('gr_cave%d'%(k//3%3),x+15.4,-64.5,180,1,1,folga=2); x+=31.2
        else:
            for _ in range(3): n=c.r.choice(PT); lo,hi=tam(n); w=hi[0]-lo[0]; c.por(n,x+w/2,-79+lo[2]*0+hi[2],180,1,1,folga=2); x+=w+.05
        k+=1
    # cais: esplanadas, gradeamento com cadeados, gente, candeeiros, bancas, árvores
    for x in range(-196,150,16): c.por('gr_esplanada',x,-108.5,0,1,1,folga=1.4) if (x//16)%4!=1 else 0
    for x in range(-206,170,8): F('gr_gradeamento',x,2.9,-120,0,1,1)
    for x in range(-200,160,20): c.por('jm_candeeiro',x+4,-117.5,0,1,0,folga=1)
    gente(c,['gt_pe0','gt_pe1','gt_pe2'],44,(-205,-118,165,-101),y=2.9); c.enche(['ga_pipas'],7,1.4,8,area=(-205,-118,165,-100)); c.enche(['ga_esplanada'],14,1.6,8,area=(-205,-118,165,-60))
    for i in range(7): c.por('av_velha_dourada' if i%2 else 'av_velha_verde',-172+i*50,-113.5,0,.42,1,folga=1.3)
    zona(c,-230,-124,200,-100.5)
    for l in(1,-1): c.rua(PT+VILA+['g_armazem'],l,recuo=3,gap=.2,folga=1.8,prob=.97)
    for l in(1,-1): c.rua(PT+VILA,l,60,recuo=17,gap=1.0,folga=2.4)
    # rio: rabelos com pipas, barcos das seis pontes, barquinhos
    for i,x in enumerate(range(-200,190,26)): F('pt_rabelo',x,-.2,-128-(i%3)*3,90+(i%2)*5,1.05)
    for x,z,r in((-120,-160,90),(20,-176,-90),(130,-158,95)): F('gr_turismo',x,-.3,z,r,1.35)
    F('g_barco_vapor',-40,-1.2,-196,90,1.1); [F('g_barco_remos',x,-.1,-125,x*3) for x in(-150,-88,-20,44,120)]
    c.enche(PT+VILA,150,14,110,alinha=True,ymin=2,incl=.55); c.enche(['g_oliveira'],26,3,60,(.8,1.2),0,ymin=2)
    for k in range(3):
        for i in range(46): F(c.r.choice(PT),-300+i*13.2+c.r.uniform(-1,1),-1+k*7,-308-k*15,0,1.15)
    F('ga_ponte',235,0,-213,0,1); F('ga_teleferico',-20,2,-84,90,1); F('ga_teleferico',-20,2,56,90,1) if False else 0
    jogo(c,candeeiros=13,rampas=((.33,5),)); k=int(P.N*.5); c.m.add('esmagador',P.ponto(k),P.yaw[k],(P.W[k],5,0)); k=int(P.N*.16); c.m.add('bola_gigante',P.ponto(k),P.yaw[k],(3.8,4.6,4.6),COLIDE); k=int(P.N*.07); c.m.add('comboio',P.ponto(k),P.yaw[k],(P.W[k],11,.3)); [c.m.add('poste',P.ponto(int(P.N*f),l),P.yaw[int(P.N*f)]) for f,l in((.6,2.4),(.86,-2.4))]; c.gravar()
def porto():
    """por cima do mapa atual: Jardim do Morro à saída da ponte (relvado em declive com gente sentada, plátanos de outono, coreto, lago, miradouro) e catenária do metro no tabuleiro"""
    c=C.abrir('ITM_Porto',set(),2,lambda o:not o['t'][5:8] in('jm_','gt_')); P=c.P; X0,Z0,X1,Z1=13,-97,66,-50
    fora=lambda o:(o['t'].startswith(('g_kr:pt_','g_kr:g_','g_kr:av_')) and 'rabelo' not in o['t'] and 'metro' not in o['t'] or o['t'] in('arvore','carro','banco')) and X0-9<o['p'][0]<X1+7 and Z0-6<o['p'][2]<Z1+4
    n=len(c.m.objs); c.m.objs=[o for o in c.m.objs if not fora(o)]; print('tirados',n-len(c.m.objs)); c.oc=[]; zona(c,66,-90,100,-55)
    F=lambda n,x,z,ry=0,e=1,col=0,dy=0:c.kr(n,x,c.y(x,z)+dy,z,ry,e,col,True)
    def pos(n,x,z,ry=0,e=1,col=1): ok=c.por(n,x,z,ry,e,col,folga=1.0,assenta=col==1); print('nao',n,x,z) if not ok else 0
    pos('jm_placa',24,-92,180); pos('jm_coreto',56,-84,180,.8); pos('jm_lago',38,-86,0,.62)
    for x in(20,28.4,36.8,45.2,53.6): pos('jm_miradouro',x,-75.5,180)
    for i,(x,z) in enumerate(((18,-84),(47,-92),(62,-93),(30,-81),(47,-79),(16,-70),(62,-70),(60,-58),(18,-58))): c.por(['av_velha_outono','av_velha_dourada','av_velha_outono'][i%3],x,z,i*50,.5,1,folga=1.2)
    for x in range(16,64,9): c.por('jm_candeeiro',x,-88.5,0,1,0,folga=.8)
    print('gente',gente(c,['gt_chao0','gt_chao1','jm_manta','gt_chao0'],34,(X0,-74,X1,-54)),gente(c,['gt_pe0','gt_pe1','jm_manta'],12,(X0,-95,X1,-77)))
    for i in range(P.N):
        if abs(P.P[i,0])<3 and abs(P.P[i,2])<62 and P.P[i,1]>25 and i%12==0: c.kr('jm_catenaria',-2.75,28.4,float(P.P[i,2]),0,1.16,0,True)
    c.gravar()
def mechaespectro():
    """MECHA vs ESPECTRO: dois mundos rasgados ao meio por uma fenda. Poente: cidade destruída com o Mecha Dino e o Mecha Paulo; nascente: reino do Espectro com ele e o Magma possuído"""
    pts=[(-70,-150,5,8.2),(-190,-150,3,8,30),(-196,-50,4,7.8,24),(-128,-18,6,7.6,22),(-134,44,8,7.6,20),(-200,70,9,7.8,24),(-176,152,11,7.8,30),(-60,150,14,7.8,24),(70,150,14,7.6,24),(176,156,12,7.8,30),(204,76,16,7.8,26),(134,46,20,7.6,20),(130,-20,18,7.6,20),(200,-52,12,7.8,24),(186,-152,7,8,30),(70,-150,5,8.2,24)]
    P0=Pista(poli(pts,24),suave_y=25); f0=[i/P0.N for i in range(P0.N) if abs(P0.P[i,0])<40]; g=[(min(q),max(q)) for q in([v for v in f0 if P0.P[int(v*P0.N+.5)%P0.N,2]>0],) if q]; s_=[v for v in f0 if P0.P[int(v*P0.N+.5)%P0.N,2]<0]; hi=[v for v in s_ if v>.5]; lo=[v for v in s_ if v<=.5]; g+=[(min(hi),max(hi))] if hi else []; g+=[(min(lo),max(lo))] if lo else []
    fenda=lambda X,Z:X-14*np.sin(Z/38.)-6*np.sin(Z/13.)
    def base(X,Z):
        q=np.abs(fenda(X,Z)); r=np.hypot(X,Z); h=3+2.5*ruido2(X,Z,80,4)+np.clip((X-60)/120,0,1)*6+30*np.clip((r-250)/110,0,1)*(X<0); k=np.clip((q-15)/9,0,1); k=k*k*(3-2*k); return h*k-46*(1-k)
    def cam(t):
        k=t.d-t.w; q=fenda(t.X,t.Z); C_=np.zeros(t.H.shape+(4,)); L=np.clip((-t.H-6)/8,0,1); b=np.clip(1-(k-2)/3,0,1)*(1-L); o=np.clip(q/8+.5,0,1)*(1-L-b); C_[...,3]=L; C_[...,2]=b; C_[...,1]=o; C_[...,0]=np.clip(1-L-b-o,0,1); return C_
    ex=dict(ceu='tarde',camadas=['k5_cinza','k5_sombra','rk_rocha','lava'],camadasTam=[0,9,0,0],estrada='k5_estrada_mecha',muro='muro_neon',sol='ffb0d8',solInt=1.7,solAlt=30,solRumo=-70,ambiente='7a6a9a',nevoeiroCor='4a2a6a',nevIni=140,nevFim=820,ceuTopo='140a30',ceuChao='c0508a',ceuExposicao=.95,curvas=1)
    c=novo('ITM_MechaEspectro','mecha',poli(pts,24),23,ex,base,cam,margem=130,sem_aterro=tuple(g)); P=c.P; c.oc=[]; F=lambda n,x,y,z,ry=0,e=1,col=0:c.kr(n,x,y,z,ry,e,col,True)
    zona(c,-24,-290,24,290)
    G=[(6,-74,34,48),(2,-78,-58,46),(21,80,26,58),(13,76,-74,46)]
    for i,(idp,x,z,h) in enumerate(G): o=G[(i+2)%4]; c.m.add('gigante:%d'%idp,(x,c.y(x,z)-1,z),yawp(P,(x,z),(o[1],o[2])),(h,1,1),0); zona(c,x-13,z-13,x+13,z+13)
    RU=['dm_ruina%d'%i for i in range(4)]; W=(-330,-300,-26,300); E_=(26,-300,330,300)
    for l in(1,-1):   # ruas da cidade destruída
        P_=P.P
        for i in range(0,P.N,9):
            if P_[i,0]<-40:
                n=c.r.choice(RU); lo,hi_=tam(n); lat=l*(P.W[i]+5+hi_[2]); x,z=c.lado(i,lat); c.por(n,x,z,P.yaw[i]+(-90 if l>0 else 90),1,1,folga=2.4,dy=-.4) if x<-30 else 0
    c.enche(RU,46,18,140,(.9,1.5),dy=-.5,area=W,incl=.7); c.enche(['me_missil','me_reator'],14,3,22,(.8,1.1),area=W,incl=.4); c.enche(['me_contentor'],40,1.8,20,area=W,incl=.4); c.enche(['g_nave_c','g_nave_b'],5,4,40,(.8,1),area=W,incl=.4); c.enche(['dm_barricada'],22,1.6,7,area=W); c.enche(['g_robo'],9,3,24,(.9,1.2),area=W,incl=.3); c.enche(['dm_rocha'],26,4,90,(.6,1.6),dy=-.4,area=W,incl=1.4)
    c.enche(['er_estatua'],14,2.4,8,(.9,1.3),area=E_); c.enche(['er_torre1','er_torre2'],22,5,70,(.9,1.6),dy=-1,area=E_); c.enche(['er_lapide'],90,2.2,24,(.9,1.5),0,area=E_); c.enche(['er_cristal'],54,2.6,80,(.6,1.8),area=E_,incl=1.4,dy=-.4); c.enche(['er_arvore'],90,2.6,60,(.8,1.8),0,area=E_)
    for f in (.0,):
        for i in range(P.N):
            if abs(abs(P.P[i,0])-34)<1.2 and i%3==0 and P.P[i,0]>0: p=P.P[i]; F('er_arco',p[0],p[1]-1.2,p[2],P.yaw[i],1,2); break
    for k in range(16): R_=c.r.uniform(230,430); a=c.r.uniform(-1.35,1.35); F('er_ilha',R_*math.cos(a),c.r.uniform(20,90),R_*math.sin(a),k*50,c.r.uniform(.8,2.2))
    F('g_mao',22,-20,60,-90,1.7); F('g_mao',20,-18,-60,-90,1.5); F('er_castelo',300,c.y(290,0)-3,10,-90,1.5)
    n=0
    for _ in range(900):
        if n>=60: break
        i=c.r.randrange(P.N); x,z=c.lado(i,c.r.choice((-1,1))*(P.W[i]+c.r.uniform(4,40)))
        if x<-34 and P.dist_pista(x,z)[0]>P.W[i]+3: c.m.g('fogo',x,c.y(x,z)-.2,z,3,c.r.uniform(3,7),3,'ff8a2a',0,BRILHA); n+=1
    for i in range(0,P.N,14): c.luz(i,0,8,32,1.6,'8ac8ff' if P.P[i,0]<0 else ('b45aff' if (i//14)%2 else 'ff5af0'))
    for z in range(-200,201,50): c.m.add('g_luz',(14*math.sin(z/38),-20,z),0,(60,2.4,1),0xff6a2a)
    jogo(c,dirigivel=False,rampas=((.22,5),(.63,5))); [c.m.add('esmagador',P.ponto(int(P.N*f)),P.yaw[int(P.N*f)],(P.W[int(P.N*f)],5,f)) for f in(.3,.74)]; c.m.add('bomba',P.ponto(int(P.N*.12)),P.yaw[int(P.N*.12)],(6,8,0)); k=int(P.N*.86); c.m.add('bola_gigante',P.ponto(k),P.yaw[k],(4,4.8,4.8),COLIDE); c.gravar()
if __name__=='__main__':
    for n in sys.argv[1].split(','): globals()[n]()
