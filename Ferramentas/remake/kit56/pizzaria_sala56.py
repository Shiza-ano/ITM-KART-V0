"""23/12: mobila a Pizzaria sala a sala com as peças novas (piz56). Tira a mobília repetida, encosta às paredes o que é de encostar, enche o meio perto da
pista e afasta as peças iguais umas das outras. Marca "pi":1. python3 pizzaria_sala56.py"""
from mapa56 import *
FORA=('g_kr:pz_festa','g_kr:pz_wc','g_kr:pz_estante','g_kr:pz_oficina','g_kr:pz_cozinha','g_kr:ga_pipas','g_kr:pz_enseada','g_kr:pz_premios','caixote','arcade','g_kr:pz_estrelas','g_kr:gt_')
c=C.abrir('ITM_Pizzaria',set(),23,lambda o:not o.get('pi') and not o['t'].startswith(FORA)); O=c.m.objs; r=c.r; n0=len(O); P=c.P
port=[(o['p'][0],o['p'][2]) for o in O if o['t']=='portal']
for o in O:
    if o['t'] in('moeda','caixa','chevron','g_luz','edificio','luz_teto','parede','portal','arco','bola_gigante','esmagador','rampa'): continue
    if o['t'].startswith('g_kr:'):
        if 'tapete' in o['t'] or 'porta' in o['t']: continue
        q=c.cantos(o['t'][5:],o['p'][0],o['p'][2],o['r'],o['s'][0],0)
    else: x,z=o['p'][0],o['p'][2]; a,b=o['s'][0]/2,o['s'][2]/2; q=[(x-a,z-b),(x+a,z-b),(x+a,z+b),(x-a,z+b)]
    c.oc.append((((q[0][0]+q[2][0])/2,(q[0][1]+q[2][1])/2),math.dist(q[0],q[2])/2,q))
onde={}; cont={}
ESC=lambda n:1 if n in('pi_navio','pi_coluna','pz_enseada','pi_carrossel','pi_parque') else 1.5
def poe(n,x,z,ry,e=None,col=1,dy=0,longe=15,folga=1.5):
    e=e or ESC(n); longe=max(longe,dict(pi_estatua=75,pi_carrossel=60,pi_parque=50,pi_balcao=48,pi_foto=42,pi_danca=36,pi_vitrina=34,pi_limpeza=30,pi_venda=38,pi_basquete=34).get(n,0))
    if any(math.dist((x,z),q)<longe for q in onde.get(n,[])): return False
    if n=='arcade':
        q=[(x-1,z-1),(x+1,z-1),(x+1,z+1),(x-1,z+1)]; d,i=P.arvore.query((x,z))
        if d<P.W[i]+1.8 or any((x-u[0][0])**2+(z-u[0][1])**2<(1+u[1])**2 and sat(q,u[2]) for u in c.oc): return False
        c.oc.append(((x,z),1.,q)); c.add('arcade',x,dy,z,ry,(1.35,1.35,1.35),r.randrange(6))
    elif not c.por(n,x,z,ry,e,col,folga=folga,y=dy): return False
    onde.setdefault(n,[]).append((x,z)); cont[n]=cont.get(n,0)+1; return True
def parede(sala,ns,passo,longe=16,prob=1.,lados='NSEO'):
    """encosta peças às 4 paredes da sala, por ordem baralhada"""
    x0,x1,z0,z1=sala; k=0; L=list(ns); r.shuffle(L)
    for ld in lados:
        a,b=(x0,x1) if ld in'NS' else (z0,z1); t=a+r.uniform(3,6)
        while t<b-3:
            if r.random()>prob: t+=passo; continue
            ok=False
            for _ in range(len(L)):
                n=L[k%len(L)]; k+=1; lo,hi=(np.array([-1.,0,-.9]),np.array([1.,4,.9])) if n=='arcade' else [q*ESC(n) for q in tam(n)]; w=hi[0]-lo[0]; f=.55-lo[2]; u=t+w/2
                if u+w/2>b-1.5: continue
                x,z,ry=(u,z1-f,180) if ld=='N' else (u,z0+f,0) if ld=='S' else (x1-f,u,270) if ld=='E' else (x0+f,u,90)
                if sala is SAL and ld=='N' and abs(x)<52: t+=3; ok=None; break
                if any(math.dist((x,z),p)<9.5+w/2 for p in port): t+=2; ok=None; break
                if poe(n,x,z,ry,longe=longe if n!='arcade' else 1.5): t+=w+passo*r.uniform(.6,1.4); ok=True; break
            if ok is False: t+=2.5
def meio(sala,ns,q,dmin=2.4,dmax=15,longe=17,vira=True):
    if dmax<=17: q=round(q*1.7); longe*=.72; dmax=34 if sala not in(C1,C2,C3) else 15
    x0,x1,z0,z1=sala; idx=[i for i in range(P.N) if x0<P.P[i,0]<x1 and z0<P.P[i,2]<z1]; f=0; L=list(ns)
    if not idx: return
    for t in range(q*60):
        if f>=q: break
        i=r.choice(idx); ld=r.choice((-1,1)); x,z=c.lado(i,ld*(P.W[i]+dmin+(dmax-dmin)*r.random()**1.5)); n=L[t%len(L)]
        if not(x0+3<x<x1-3 and z0+3<z<z1-3) or any(math.dist((x,z),p)<8 for p in port): continue
        d,k=P.arvore.query((x,z)); ry=math.degrees(math.atan2(P.P[k,0]-x,P.P[k,2]-z))+r.uniform(-28,28) if vira else r.uniform(0,360)
        if poe(n,x,z,ry,longe=longe): f+=1
SAL,OFI,ENS,ARM=(-100,100,0,120),(-202,-100,60,150),(-202,-100,-20,60),(-160,-70,-100,-20); C1,SEG,C2=(-70,-30,-180,0),(-30,30,-180,-110),(30,70,-180,0); PRE,COZ,C3,WC1,WC2=(70,202,-180,-100),(70,202,-100,-10),(100,150,-10,150),(150,202,-10,70),(150,202,70,150)
FEST=['pi_mesa0','pi_mesa1','pi_mesa2','pi_booth']
# salão: colunas, mesas todas diferentes à volta da pista, jogos encostados
for x in(-78,-40,0,40,78):
    for z in(22,64,100): poe('pi_coluna',x,z,0,longe=5) 
meio(SAL,['pi_carrossel','pi_parque','pi_estatua'],5,3.5,14,38); parede(SAL,['pi_balcao','pi_garra','pi_basquete','arcade','pi_foto','pi_booth','pi_danca','pi_venda','arcade','pi_vitrina','pi_hoquei','pi_espera'],1.6,24)
meio(SAL,FEST+['pi_mesa0','pi_booth','pi_baloes','pi_mesa1','pi_mesa2','pi_hoquei','pi_estatua'],58,2.2,13,11)
# oficina
parede(OFI,['pi_bancada','pi_fatos','pi_monitores','pi_pecas','pi_endo0','pi_bancos','pz_oficina','pi_limpeza'],2.2,24); meio(OFI,['pi_endo1','pi_pecas','pi_endo0','pi_bancada','pi_fatos','pi_estatua','wb_caixa','wb_palete','pi_monitores'],26,2.4,15,17)
# enseada do pirata
for x,z,ry in((-178,14,75),(-120,42,-110)): poe('pi_navio',x,z,ry,1.75)
poe('pz_enseada',-196,-4,90); parede(ENS,['pi_ondas','pi_palmeira','pi_barris','pi_bau','pi_ondas'],2,15); meio(ENS,['pi_palmeira','pi_barris','pi_canhao','pi_bau','pi_ondas','ga_pipas','pi_mesa1'],30,2.2,14,12)
# armazém
parede(ARM,['pz_estante','wb_caixa_alta','pi_farinha','pz_estante','wb_bobine','pi_fatos','pi_tabuleiros'],1.2,13); meio(ARM,['wb_caixa','wb_caixote','wb_palete','wb_bobine','pi_pecas','wb_caixa_longa','wb_cartao','pi_baloes','pi_mesa2','wb_caixa_alta','pi_endo0','pi_farinha'],42,2.2,14,10)
# corredores
for S_ in(C1,C2,C3): parede(S_,['pi_venda','pi_espera','arcade','pi_limpeza','pi_foto','pi_garra','arcade','pi_bancos','pi_baloes','pi_vitrina','pi_danca','pi_estatua'],5.5,40,.9,'EO')
meio(C3,['pi_booth','pi_mesa1','pi_baloes','pi_limpeza','pi_hoquei','pi_mesa2'],10,2.2,9,18); meio(C1,['pi_limpeza','pi_baloes','pi_espera'],5,2.2,8,22); meio(C2,['pi_limpeza','pi_hoquei','pi_mesa2'],5,2.2,8,22)
parede(SEG,['pi_monitores','pi_bancada','pi_espera','pz_estante'],4,20)
# prémios
parede(PRE,['pi_vitrina','arcade','pi_basquete','pi_garra','arcade','pi_danca','pi_foto','pz_premios','arcade','pi_garra'],1.8,22); meio(PRE,['pi_hoquei','pi_basquete','pi_garra','pi_parque','pi_mesa1','pi_carrossel','pi_baloes','pi_booth','pi_danca','pi_mesa0'],30,2.4,16,16)
# cozinha
parede(COZ,['pi_lava','pi_arca','pi_forno','pi_tabuleiros','pz_cozinha','pi_farinha','pi_arca','pi_lava'],1.6,17); meio(COZ,['pi_ilha','pi_forno','pi_tabuleiros','pi_farinha','pi_ilha','pi_mesa2','pi_arca','pi_limpeza'],32,2.4,15,12)
# balneários
for S_ in(WC1,WC2): parede(S_,['pi_cabines','pi_lavatorios','pi_bancos','pi_cabines','pz_wc','pi_limpeza'],1.4,9); meio(S_,['pi_bancos','pi_limpeza','pi_mesa2','pi_baloes'],6,2.2,10,14)
# luzes de festa entre as vigas (20 m), placas nas portas e cartazes de estrelas aqui e ali
for x in range(-82,100,20):
    for z in(14,46,78,108): 
        if r.random()<.8: c.add('g_kr:pi_fios',x,11.0,z,0,(1.43,1,1))
for x,z in((-62,-30),(-42,-70),(-62,-120),(42,-40),(62,-90),(42,-140),(118,20),(138,60),(118,100),(98,-150),(138,-130),(178,-150)): c.add('g_kr:pi_fios',x,11.0,z,0,(1.43,1,1))
for o in list(O):
    if o['t']=='portal': c.add('g_kr:pi_saida',o['p'][0],7.35,o['p'][2],o['r'],(1.25,1,1))
# 24/12: cada sala com o seu chão e as suas paredes, e candeeiros a sério no teto
SALAS=dict(OFI=((-202,-100,60,150),'rk_betao','c8c2ba',5,'k5_tijolo','b0705a',4),ENS=((-202,-100,-20,60),'k5_tabuas','c89a68',4.5,'k5_tabuas','5a8a9a',5),ARM=((-202,-70,-180,-20),'rk_betao','9a948c',6,'k5_tijolo','8a8078',4),
 COZ=((70,202,-100,-10),'k5_vinil','e8e4dc',5,'azulejo_balneario','f0ece0',4),WC1=((150,202,-10,70),'azulejo_balneario','a8d0d0',3,'azulejo_balneario','8ac8c4',3),WC2=((150,202,70,150),'azulejo_balneario','e0c0c8',3,'azulejo_balneario','e8a8b4',3),
 PRE=((70,202,-180,-100),'alcatifa','ff9a8a',9,None,'',0),SEG=((-30,30,-180,-110),'k5_painelchao','a0a4b0',4,'k5_painel','8a90a0',5))
cor=lambda h:int(h,16)
for k_,((x0,x1,z0,z1),ch,cc,m_,pa,cp,mp) in SALAS.items(): c.add('piso:'+ch,(x0+x1)/2,0,(z0+z1)/2,0,(x1-x0,m_,z1-z0),cor(cc))
def sala_de(x,z): return next((k_ for k_,v in SALAS.items() if v[0][0]<x<v[0][1] and v[0][2]<z<v[0][3]),None)
def forra(px,pz,yaw,L,esp,y0,h,lados=(1,-1)):
    a=math.radians(yaw); ux,uz=math.cos(a),-math.sin(a); nx,nz=math.sin(a),math.cos(a)
    for s_ in lados:
        ini=None; ant=None; N_=max(1,int(L))
        for i in range(N_+1):
            u=-L/2+L*(i+.5)/N_; k_=sala_de(px+ux*u+nx*s_*1.5,pz+uz*u+nz*s_*1.5) if i<N_ else None
            if k_!=ant:
                if ant and SALAS[ant][4]:
                    a0,a1=-L/2+L*ini/N_,-L/2+L*i/N_; mu=(a0+a1)/2; v=SALAS[ant]; c.add('forro:'+v[4],px+ux*mu+nx*s_*(esp/2+.04),y0,pz+uz*mu+nz*s_*(esp/2+.04),yaw,(a1-a0,h,v[6]),cor(v[5]))
                ini=i; ant=k_
for o in list(O):
    if o['t']=='parede': forra(o['p'][0],o['p'][2],o['r'],o['s'][0],o['s'][2],0,12)
    elif o['t']=='portal': forra(o['p'][0],o['p'][2],o['r'],o['s'][0],o['s'][2]+.2,9.3,2.7)
forra(0,150,0,404,0,0,12,(-1,)); forra(0,-180,0,404,0,0,12,(1,)); forra(202,-15,90,330,0,0,12,(-1,)); forra(-202,-15,90,330,0,0,12,(1,))
for x in range(-190,200,20):
    for z in range(-168,146,24): c.add('g_kr:pi_lampada',x,8.4,z,0,(1.1,1,9))
k=0
for x0,x1,z0,z1 in(SAL,C1,C2,C3,PRE,OFI):
    for a in(90,270):
        for z in np.arange(z0+12,z1-8,26):
            x=(x0+.45) if a==90 else (x1-.45)
            if any(math.dist((x,z),p)<13 for p in port): continue
            k+=1; c.add('g_kr:pz_estrelas' if k%2 else 'g_kr:pz_placa%d'%(k//2%8),x,0 if k%2 else 6.0,float(z),a)
for o in O[n0:]: o['pi']=1
print(cont); c.gravar()
