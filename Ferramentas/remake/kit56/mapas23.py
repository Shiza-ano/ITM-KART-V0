"""Mapas refeitos com o feedback da noite de 22/12. python3 mapas23.py colgaia,monaco,..."""
from mapa56 import *
import subprocess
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
    velho=json.loads(subprocess.check_output(['git','show','8e7d8d7f4:Assets/ITM_Jogo/Editor/Mapas/ITM_Colgaia.json'],cwd=AQ+'/../../..'))['objs']
    c=C.abrir('ITM_Colgaia',JOGO|{'candeeiro','campo','pavilhao','pista_vermelha','cesto','placa_itm','pintura_chao'},3,lambda o:o['t'].startswith('painel') and o['t'][7:] not in('placa_internato','placa_setor_a','cartaz_escola')); P=c.P; F=lambda n,x,y,z,ry=0,e=1,col=0:c.kr(n,x,y,z,ry,e,col,True)
    def lote(n,x,z,ry=0,e=1,col=1):
        ok=c.por(n,x,z,ry,e,col,folga=1.4); print('NAO COUBE',n,x,z) if not ok else 0; return ok
    # ---- corredor do Setor D: o edifício inteiro passa por cima da pista
    ks=list(range(85,135,4)); 
    for k in ks: p=P.P[k]; F('cg_tunel',p[0],p[1],p[2],float(P.yaw[k]))
    for k,s in((82,-1),(137,1)): p=P.P[k]; F('cg_portal',p[0],p[1],p[2],float(P.yaw[k]))
    zona(c,-78,-72,26,-49)
    for n_,k in enumerate(range(85,135,2)):
        for s in(-1,1):
            q=P.ponto(k,s*(P.W[k]+2.02)); 
            if not any(o['t'].startswith('painel') and math.hypot(o['p'][0]-q[0],o['p'][2]-q[2])<2.9 for o in c.m.objs): F('cg_cacifos',q[0],q[1],q[2],float(P.yaw[k])-90*s) 
        if n_%5==2: c.luz(k,0,4.2,20,1.9,'fff0d8')
    # ---- pátio em U (ExpoColgaia): ala nascente do corredor + corpo central com a escadaria + alas
    F('cg_corpo',-52,0,-19,90,1,1); zona(c,-62,-32,-36,-7); lote('cg_ala',-56,-38.5,90,.9) if False else 0
    # ala ao lado do corpo central (poente), virada para o pátio
    
    
    # tendas em fila dupla e alunos
    for x in range(-24,26,5): lote('cg_tenda',x,-42.5,0)
    for x in range(-24,30,5): lote('cg_tenda',x,2.5,180)
    lote('cg_canteiro',30,-20); lote('gt_plateia',-22,-19,-90); lote('gt_plateia',-14,-19,-90)
    c.por('av_velha_verde',30,-20,0,.45,0,folga=1,ocupa=False,forca=True)
    for o in c.m.objs:
        if o['t'] in('cesto','pintura_chao'): x,z=o['p'][0],o['p'][2]; zona(c,x-1.5,z-1.5,x+1.5,z+1.5) if o['t']=='cesto' else 0
    gente(c,['gt_escola0','gt_escola1','gt_pe0','gt_escola0'],26,(-32,-37,38,-2))
    # ---- capela, adro da rua com árvores, muro e portão
    lote('cg_capela',77,-54,-90); lote('cg_ala',74,-18,-90); lote('cg_rua166',-54.5,-88.2,180,.95); lote('cg_rua',-30.4,-88.2,180,.95); lote('cg_rua',-6.3,-88.2,180,.95); lote('cg_rua',17.8,-88.2,180,.95); lote('cg_mural',37,-95,180); lote('cg_mural',49.2,-95,180); [lote('cg_gradim',x,-99.2,0) for x in range(-62,54,8)]
    # ---- Setor A por trás da galeria do 1.º andar, e colunata por baixo
    for x in(-27,-1,25): lote('cg_ala',x,33.5,180,.96)
    # ---- campo: bancada, balizas, vedação, público
    ca=next(o for o in c.m.objs if o['t']=='campo'); cx,cz=ca['p'][0],ca['p'][2]; 
    lote('cg_bancada',cx-10,cz-32.5,0) ; lote('cg_bancada',cx+12,cz-32.5,0)
    zona(c,cx-50,cz-27,cx+50,cz+27)
    F('cg_baliza',cx-46.5,.06,cz,-90,1); F('cg_baliza',cx+46.5,.06,cz,90,1)
    for x in range(-48,49,6):
        for z in(-28.5,28.5): lote('cg_grade',cx+x,cz+z,0) if abs(z)>0 and z>0 else 0
    # ---- pavilhão e atletismo reservados, ginásio, piscina
    for o in c.m.objs:
        if o['t'] in('pavilhao','pista_vermelha'): x,z=o['p'][0],o['p'][2]; a,b=o['s'][0]/2+1,o['s'][2]/2+1; zona(c,x-a,z-b,x+a,z+b)
    lote('cg_piscina',131,-46,90); lote('cg_ginasio',-127,62,90,1.1); lote('cg_ginasio',140,-2,-90,1); lote('cg_tras',150,82,-90,1); lote('cg_tras',-124,-34,90); lote('cg_tras',-124,-3,90); lote('cg_estatua',86,-76); [c.por('cg_barreira',160,z,-90,1,1) for z in range(-90,60,8)]
    # ---- rua: casas de Gaia só do lado de fora do colégio
    velhas=[o for o in velho if o['t']=='casa_porto']
    x=-186
    while x<186:
        n=c.r.choice(PT); lo,hi=tam(n); w=hi[0]-lo[0]; c.por(n,x+w/2,-124-hi[2],0,1,1,folga=1.5); x+=w+.05
    for i in range(P.N):   # muro só junto à rua
        if i%4==0 and P.P[i,2]<-95:
            for l in(1,-1):
                x,z=c.lado(i,l*(P.W[i]+3.0)); 
                if z>-103 and not(-104<x<54): c.por('cg_muro',x,z,P.yaw[i]+(-90 if l>0 else 90),1,1,folga=1.6)
    c.enche(['cg_paragem'],3,1.2,4,area=(-150,-125,150,-116))
    # vizinhança por fora do campus
    c.enche(PT+VILA,130,26,130,alinha=True,area=(-230,-230,250,250),incl=.7) if False else 0
    n=0
    for _ in range(7000):
        if n>=190: break
        x,z=c.r.uniform(-225,230),c.r.uniform(-215,240)
        if -150<x<170 and -118<z<146: continue
        if c.por(c.r.choice(PT+VILA),x,z,math.degrees(math.atan2(10-x,10-z))//15*15,1,1,folga=5): n+=1
    # jardins: árvores a sério, bancos, alunos sentados na relva
    c.enche(['av_velha_verde','av_velha_verde','av_velha_dourada'],16,4,22,(.5,.7),1,area=(-108,-98,150,146)); c.enche(['g_oliveira'],10,3,18,(.8,1),0,area=(-108,-98,150,146))
    for _ in range(26): i=c.r.randrange(P.N); x,z=c.lado(i,c.r.choice((-1,1))*(P.W[i]+c.r.uniform(3.2,8))); c.por(c.r.choice(['gt_chao0','gt_chao1','gt_escola1']),x,z,P.yaw[i]+c.r.choice((90,-90)),1,0,folga=1.6)
    c.m.objs+=[o for o in velho if o['t'] in('arvore','carro','banco') and livre(c,o,2) and (o['t']!='carro' or o['p'][2]<-95)]
    c.m.objs=[o for o in c.m.objs if not(o['t']=='arvore' and o['p'][1]<-1)]
    c.gravar()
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
    """PIZZARIA com a planta da FNAF 1: palco ao fundo, sala de festas, bastidores, enseada do pirata, dois corredores compridos, gabinete do segurança, cozinha, arrumos e casas de banho"""
    H=11; pts=[(56,64,0,6.2,14),(-50,64,0,6.2,14),(-86,84,0,5.8,14),(-128,78,0,5.6,14),(-128,16,0,5.6,16),(-92,8,0,5.6,12),(-46,-8,0,5.6,16),(-44,-104,0,5.6,16),(44,-104,0,5.6,16),(46,-56,0,5.6,12),(78,-34,0,5.6,14),(134,-40,0,5.6,14),(132,34,0,5.6,16),(92,22,0,5.6,12),(62,4,0,5.8,14),(-16,4,0,5.8,16),(-34,30,0,5.8,14),(-8,36,0,5.8,12),(70,34,0,5.8,14),(76,60,0,6,12)]
    c=novo('ITM_Pizzaria','pizzaria',poli(pts,14,6),4,{"ceu":"interior","area":[-152,-126,304],"curvas":1},None); P=c.P; c.oc=[]; F=lambda n,x,z,ry=0,e=1,y=0,col=1:c.kr(n,x,y,z,ry,e,col,True)
    def lote(n,x,z,ry=0,e=1,col=1):
        ok=c.por(n,x,z,ry,e,col,folga=.9,y=0); print('NAO COUBE',n,x,z) if not ok else 0; return ok
    c.m.add('edificio',(0,0,-7),0,(304,H,238))
    port=[]
    for q in((-80,-12,-80,112),(80,-12,80,112),(-80,-12,80,-12),(-152,46,-80,46),(-152,-12,-80,-12),(80,-12,152,-12),(-58,-126,-58,-12),(-30,-90,-30,-12),(30,-90,30,-12),(58,-126,58,-12),(-30,-90,30,-90),(58,-76,152,-76),(-104,-60,-58,-60),(-104,-60,-104,-12)): port.append(linha(c,*q,H))
    # portas blindadas do gabinete: uma de cada lado, por cima da pista
    kf=lambda x,z:int(P.arvore.query((x,z))[1])
    for x in(-26,26): k=kf(x,-104); p=P.P[k]; F('pz_porta',p[0],p[2],float(P.yaw[k]),.86,0,0)
    lote('pz_seguranca',0,-122.4,0) ; lote('pz_show',0,104,180) if not c.cabe('pz_show',0,104,180,1,.9) or True else 0
    c.m.add('g_kr:pz_tapete',(0,0,28),0,(1,1,9),0)
    lote('pz_enseada',-147,18,90,.9); lote('pz_oficina',-108,108.5,180); lote('pz_oficina',-149,100,90,.8) if False else 0
    lote('pz_cozinha',104,-73.5,0); lote('pz_cozinha',104,-14.6,180); lote('pz_wc',149.8,16,-90); lote('pz_wc',149.8,-0+38,-90); lote('pz_wc',104,-9.4,0)
    # mesas compridas da sala (como na planta: 3 filas), balões, fliperamas encostados às paredes
    for z in(49,20,-4):
        for x in range(-66,75,10): c.por('pz_festa',x,z,90,1,1,folga=1.0,y=0)
    for x in range(-70,71,9): c.por('pz_festa',x,78,0,1,1,folga=1.2,y=0)
    for x in(-76.5,76.5):
        for z in range(-6,92,3): 
            if P.arvore.query((x,z))[0]>P.W[kf(x,z)]+2.2 and livre(c,dict(p=(x,0,z)),1.0): c.m.add('arcade',(x,0,z),90 if x<0 else -90,(1,1,1),c.r.randrange(6)); zona(c,x-1,z-1,x+1,z+1)
    # arrumos e parede dos corredores com cartazes, sala vazia do meio com caixotes
    for _ in range(70): x,z=c.r.choice([(c.r.uniform(-102,-61),c.r.uniform(-57,-15)),(c.r.uniform(-27,27),c.r.uniform(-86,-16))]); c.m.add('caixote',(x,0,z),c.r.uniform(0,90),(1.6,)*3,0) if P.arvore.query((x,z))[0]>9 and livre(c,dict(p=(x,0,z)),1.2) else 0; zona(c,x-1.2,z-1.2,x+1.2,z+1.2)
    k=0
    for x,ry in((-57.5,90),(-30.5,-90),(30.5,90),(57.5,-90)):
        for z in(-30,-58,-86): 
            if P.arvore.query((x,z))[0]>P.W[0]+1: F('pz_placa%d'%(k%8),x,z,ry,.62,3.6,0)
            k+=1
    # luzes: quentes na sala, frias e a piscar para o verde nos corredores
    for x in(-60,-20,20,60):
        for z in(12,46,80): c.m.add('luz_teto',(x,H-1.2,z),0,(1,1,1),0)
    for x,z,cor,al,it in((-44,-30,'9ac0a8',26,1.5),(-44,-62,'8ab0a0',24,1.1),(-44,-96,'9ac0a8',24,1.4),(44,-30,'9ac0a8',26,1.5),(44,-62,'8ab0a0',24,1.1),(44,-96,'9ac0a8',24,1.4),(0,-104,'ffe0a0',26,2.0),(-118,24,'9a6aff',34,2.4),(-116,78,'ffb87a',32,1.8),(104,-44,'fff0d0',36,2.2),(116,16,'c8f0ff',34,1.9),(0,96,'ff9ad0',34,2.6),(0,28,'ffd8a0',40,1.6),(-46,40,'8ac8ff',34,1.6),(48,40,'ffd84a',34,1.6)): c.m.add('g_luz',(x,7.6,z),0,(al,it,1),int(cor,16))
    gente(c,['gt_pe0','gt_pe1'],10,(-70,-8,70,86),y=0)
    jogo(c,chevrons=True,dirigivel=False,rampas=((.86,4.6),)); k=kf(-44,-58); c.m.add('esmagador',(P.P[k,0],6.1,P.P[k,2]),P.yaw[k],(P.W[k],4,0)); k=kf(100,-38); c.m.add('bola_gigante',P.ponto(k),P.yaw[k],(3.2,3.8,4.6),9478); c.gravar()
def arena():
    """Neo Química Arena: topos norte/sul abertos e baixos, laterais com cobertura, fachada de LED; por fora a rua com lojas, sobrados, prédios e o metro"""
    import mapas56a as A
    pts=[(-62,-46),(62,-46),(66,-8,0,6.6,12),(66,46),(14,46),(-4,16,0,6.4,14),(-30,16,0,6.4,14),(-46,46,0,6.6,14),(-66,46,0,7,16),(-66,118,0,7,22),(40,118,0,7.4,20),(62,146,0,7,20),(150,146,0,7,26),(150,20,0,7,24),(124,-20,0,6.8,20),(150,-60,0,6.8,20),(150,-128,0,7,26),(-20,-128,0,7.2,20),(-46,-104,0,7,18),(-120,-104,0,7,24),(-120,-46,0,7,20)]
    def cam(t): C_=np.zeros(t.H.shape+(4,)); d=(np.abs(t.X)<56)&(np.abs(t.Z)<37); C_[...,0]=d; C_[...,1]=(~d)&(np.abs(t.X)<98)&(np.abs(t.Z)<86); C_[...,2]=1-C_[...,0]-C_[...,1]; return C_
    LJ=['sp_loja%d'%i for i in range(6)]; FV=['fv_casa_laje','fv_casa_tijolo','fv_casa_escada']
    c=novo('ITM_Arena','arena',poli(pts,16),11,dict(ceu='tarde',camadas=['relva_estadio','rk_betao','k5_mosaico_sp','rk_asfalto'],estrada='rk_estrada_asfalto',muro='muro_pb',camadasTam=[0,0,6,0],sol='ffc890',solInt=2.1,solAlt=24,solRumo=-55,ceuTopo='5a4a9a',ceuChao='ffb888',ceuExposicao=1.1,ambiente='9a8aa8',nevoeiroCor='e0b8b0',nevIni=200,nevFim=900,curvas=1),lambda X,Z:0*X+8*np.clip((np.hypot(X-10,Z-10)-190)/90,0,1),cam); P=c.P; c.oc=[]
    for x in range(-72,73,24): c.por('ar_bancada',x,-60,0,1,1,folga=2.0); c.por('ar_bancada',x,60,180,1,1,folga=2.0)
    for z in(-36,-12,12,36): c.por('ar_topo',-80,z,90,1,1,folga=2); c.por('ar_topo',80,z,-90,1,1,folga=2)
    print('led',c.por('ar_led',4,93.5,0,1,1,folga=2),c.por('ar_led',0,-93,180,.95,1,folga=2)); c.oc.append(((0,0),130,[(-98,-86),(98,-86),(98,86),(-98,86)]))
    for x,ry in((-50,45),(50,-45)): c.kr('ar_telao',x*1.7,0,-88 if x>0 else 92,ry,1.1,1)
    # rua a sério: lojas encostadas às duas margens, depois prédios e casas a subir
    for l in(1,-1): c.rua(LJ,l,recuo=5.2,gap=.1,folga=3.4,prob=.96)
    for l in(1,-1): c.rua(LJ+['sp_predio0','sp_predio1','sp_predio3']+FV,l,recuo=20,gap=1.5,folga=4,prob=.9)
    c.enche(['sp_predio%d'%i for i in range(8)],70,34,150,alinha=True); c.enche(FV+LJ,150,26,170,alinha=True)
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
if __name__=='__main__':
    for n in sys.argv[1].split(','): globals()[n]()
