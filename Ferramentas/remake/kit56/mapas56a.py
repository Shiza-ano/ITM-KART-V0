"""Mapas de 3 voltas com o KIT 5.6. python3 mapas56a.py [nomes]   (22/12)"""
from mapa56 import *
PT=['pt_casa%d'%i for i in range(10)]; SP=['sp_predio%d'%i for i in range(8)]; SPN=[x+'n' for x in SP]; VILA=['g_vila1','g_vila2','g_vila3']
KEN=lambda o:o['t'].startswith('g_kr:') and not o['t'].startswith('g_kr:fv_')
def favela():
    keep=lambda o:not(o['t'] in('cristo','rocha') or(o['t']=='g_esf' and max(o['s'])>18) or(o['t'].startswith('g_') and not o['t'].startswith('g_kr:fv') and o['p'][2]<-128 and o['p'][1]<9 and max(o['s'])<9 and not o['t'].startswith('g_predio')) or o['t']=='g_kr:g_cristo' or o['t'][5:8]=='br_')
    c=C.abrir('ITM_Favela',set(),1,keep); m=c.m
    for n,x,z,ry,e in(('br_pao',236,-262,20,1.15),('br_morro2',150,-300,70,.95),('br_morro1',-215,-292,10,.9),('br_morro2',300,-150,140,1.1),('br_morro1',330,40,60,1.3)): c.kr(n,x,-6,z,ry,e,0)
    y=min(c.y(-30+a,290+b) for a in(-9,0,9) for b in(-6,0,6)); c.kr('g_cristo',-30,y-.6,290,180,1.0,0,True)
    # praia: entre a berma do lado do mar e a água (z -138 .. -165)
    c.oc=[]; P=c.P
    praia=lambda n,k,e=(1,1),col=1:c.enche(n,k,5,30,e,col,area=(-190,-172,130,-128),ymin=-.6,ymax=3,incl=.35)
    for x in(-150,-80,-10,60): 
        for dz in range(0,20,3):
            if c.por('br_quiosque',x,-146-dz,0): break
    for x in(-115,20): 
        for dz in range(0,20,3):
            if c.por('br_salvavidas',x,-150-dz,180): break
    praia(['br_volei'],3); praia(['br_praia%d'%i for i in range(4)],90,(.95,1.1),0); praia(['g_barco_remos'],5); 
    for x,z,n in((-60,-215,'g_iate'),(80,-230,'mc_iate1'),(-140,-240,'g_barco_vapor'),(20,-200,'mc_iate0')): c.kr(n,x,-1.2,z,c.r.uniform(0,360),1,0)
    c.gravar()
def porto():
    c=C.abrir('ITM_Porto',JOGO|{'ponte','se','torre_clerigos','mosteiro','arvore','palmeira','banco','candeeiro','carro'},2,lambda o:KEN(o) and o['t'][5:8] not in('pt_','g_v','g_a','g_b')); c.m.objs=[o for o in c.m.objs if o['t'] not in('arvore','carro')]; P=c.P; c.agua=.6
    for x,z,a,b in((0,0,48,90),(82,-73,34,30),(-150,190,12,12),(40,112,22,26)): c.oc.append(((x,z),math.hypot(a,b),[(x-a*.6,z-b*.6),(x+a*.6,z-b*.6),(x+a*.6,z+b*.6),(x-a*.6,z+b*.6)]))
    c.oc.pop(0)
    for l in(1,-1): c.rua(PT,l,recuo=2.6,gap=0,folga=1.6)
    # segunda e terceira filas a subir a encosta, e caves de Gaia na margem sul
    for l in(1,-1): c.rua(PT,l,recuo=17,gap=1.5,folga=3); c.rua(PT,l,recuo=32,gap=3,folga=3,prob=.8)
    c.enche(['g_armazem'],10,3,60,area=(-230,-110,40,-46),alinha=True,ymin=1.2); c.enche(PT,150,14,120,alinha=True,ymin=1.5,incl=.5); c.enche(VILA,40,20,140,alinha=True,ymin=1.5,incl=.5)
    for i,(x,z,r) in enumerate(((-205,-24,92),(-150,-28,-88),(-100,-24,-88),(-62,-26,-80),(62,30,88),(118,26,95),(-120,22,85),(-190,24,100),(170,-20,80))): c.kr('pt_rabelo',x,-.25,z,r,1.05,0)
    c.kr('g_barco_vapor',-165,-1.2,4,90,1,0); c.kr('g_barco_vapor',95,-1.2,-6,-88,1,0); [c.kr('g_barco_remos',x,-.1,z,x*7,1,0) for x,z in((-85,30),(30,-31),(-45,32),(140,32))]
    # metro em cima da ponte, ao lado da pista
    c.kr('pt_metro',-9.2,28.55,40,0,1,1,True); c.kr('pt_metro',-9.2,28.55,-46,180,1,1,True)
    c.enche(['g_oliveira'],16,4,40,(.8,1.1),0,ymin=1.5); c.m.objs+=[o for o in json.load(open(MAPAS+'ITM_Porto.json'))['objs'] if o['t'] in('arvore','carro') and livre(c,o,2.2)]; c.gravar()
def arv(c,n,dmin,dmax,ymin=-99):
    out=[]
    for _ in range(n*20):
        if len(out)>=n: break
        i=c.r.randrange(c.P.N); x,z=c.lado(i,c.r.choice((-1,1))*(c.P.W[i]+c.r.uniform(dmin,dmax))); d,j=c.P.arvore.query((x,z))
        if d<c.P.W[j]+dmin or c.y(x,z)<ymin or not livre(c,dict(p=(x,0,z)),1.6): continue
        c.oc.append(((x,z),1.5,[(x-1,z-1),(x+1,z-1),(x+1,z+1),(x-1,z+1)])); out.append((x,z))
    return out
def livre(c,o,r):
    x,z=o['p'][0],o['p'][2]; q=[(x-r,z-r),(x+r,z-r),(x+r,z+r),(x-r,z+r)]; return not any((x-a[0])**2+(z-a[1])**2<(R_+r*1.5)**2 and sat(q,k) for a,R_,k in c.oc)
def colgaia():
    velho=json.load(open(MAPAS+'ITM_Colgaia.json'))['objs']
    c=C.abrir('ITM_Colgaia',JOGO|{'candeeiro','campo','pavilhao','pista_vermelha','cesto','rede','letreiro','placa_itm','banco','pintura_chao','painel'},3,lambda o:KEN(o) and o['t'][5:8] not in('pt_','cg_','g_v')); P=c.P
    for o in velho:
        if o['t'] in('campo','pavilhao','pista_vermelha'): x,z=o['p'][0],o['p'][2]; a,b=(o['s'][0]/2,o['s'][2]/2) if o['t']!='campo' else(o['s'][2]/2,o['s'][0]/2); c.oc.append(((x,z),math.hypot(a,b),[(x-a,z-b),(x+a,z-b),(x+a,z+b),(x-a,z+b)]))
    for n,x,z,ry,e in(('cg_bloco',-27,28,180,.86),('cg_bloco',1,28.6,180,.86),('cg_bloco',29,28.6,180,.86),('cg_ginasio',-50,-27,0,1.05),('cg_bloco',-124,58,90,1.2),('cg_bloco',160,100,-90,1.1),('cg_bloco',-170,100,90,1),('cg_ginasio',160,-10,-90,1)):
        ok=False
        for k in range(12):
            if c.por(n,x+(k%4-1.5)*1.5*(k>0),z+(k//4-1)*3*(k>0),ry,e*(1-.03*k)): ok=True; break
        print(n,x,z,ok) if not ok else 0
    for l in(1,-1): c.rua(PT+['g_vila1','g_vila3'],l,recuo=5,gap=.0,prob=.93,folga=2.2)
    c.enche(['cg_paragem'],5,1.2,4,alinha=False)
    for i in range(0,P.N,4):
        for l in(1,-1): x,z=c.lado(i,l*(P.W[i]+3.0)); c.por('cg_muro',x,z,P.yaw[i]+(-90 if l>0 else 90),1,1,folga=1.6) if c.r.random()<.55 else 0
    c.enche(['sp_predio1','sp_predio5'],8,60,130,(.7,.9),alinha=True); c.enche(PT+VILA,110,16,130,alinha=True); c.enche(['g_oliveira'],10,6,60,(.8,1),0); c.m.objs+=[o for o in velho if o['t'] in('arvore','carro') and livre(c,o,2)]; c.gravar()
def pizzaria():
    c=C.abrir('ITM_Pizzaria',set(),4,lambda o:o['t']!='cartaz' and not(o['t'].startswith('painel')) and not o['t'].startswith('g_kr:pz_')); d=json.load(open(MAPAS+'ITM_Pizzaria.json')); ca=[o for o in d['objs'] if o['t']=='cartaz']; 
    # placas novas, todas diferentes: um letreiro por zona
    if not ca: ca=[]
    for k,o in enumerate(ca[:8]): c.kr('pz_placa%d'%k,o['p'][0],o['p'][1],o['p'][2],o['r'],1,0,True)
    c.gravar()
def monaco():
    c=C.abrir('ITM_Monaco',JOGO|{'palmeira','candeeiro'},5,lambda o:KEN(o) and o['t'][5:8]!='mc_'); c.m.objs=[o for o in c.m.objs if o['t']!='palmeira']; P=c.P; B=['mc_belle%d'%i for i in range(4)]; T=['mc_torre%d'%i for i in range(3)]
    for z in(-108,-72):   # marina
        for k in range(12): c.kr('mc_iate%d'%(k%2),-22+k*7.4,-.6,z+(4 if z<-90 else -4),0 if z<-90 else 180,.72,0) if P.dist_pista(-22+k*7.4,z)[0]>16 else 0
    c.enche(['mc_casino'],1,4,30,alinha=True); 
    for l in(1,-1): c.rua(B,l,recuo=5.5,gap=1.2,folga=3,prob=.9)
    c.enche(B+T,46,16,120,alinha=True,ymin=.6,incl=.6); c.enche(T,14,40,150,ymin=.6,incl=.7)
    for x,z,n in((-150,-215,'mc_iate2'),(-70,-230,'g_iate'),(10,-210,'mc_iate2'),(90,-240,'mc_iate1'),(160,-210,'g_barco_romano'),(-210,-190,'mc_iate1')): c.kr(n,x,-.8,z,c.r.uniform(0,360),1.1,0)
    for i in range(0,P.N,9):
        for l in(1,-1):
            x,z=c.lado(i,l*(P.W[i]+3.2)); q=[(x-.7,z-.7),(x+.7,z-.7),(x+.7,z+.7),(x-.7,z+.7)]
            if P.dist_pista(x,z)[0]>P.W[i]+2 and not any((x-a[0])**2+(z-a[1])**2<(R_+1)**2 and sat(q,k) for a,R_,k in c.oc) and c.y(x,z)>.3: c.add('palmeira',x,c.y(x,z),z,c.r.uniform(0,360),(1,c.r.uniform(1,1.4),1))
    c.gravar()
def natal():
    c=C.abrir('ITM_Natal',JOGO|{'pinheiro'},6,lambda o:KEN(o) and o['t'][5:8] not in('lp_','nv_')); pn=[o for o in c.m.objs if o['t']=='pinheiro']; c.m.objs=[o for o in c.m.objs if o['t']!='pinheiro']; L=['lp_cabana%d'%i for i in range(4)]; P=c.P
    x,z=c.lado(20,-(P.W[20]+16)); c.por('lp_arvore_natal',x,z,0,1.15)
    for l in(1,-1): c.rua(L,l,0,130,recuo=4,gap=2.2,folga=2.4); c.rua(L,l,P.N-60,P.N,recuo=4,gap=2.2,folga=2.4); c.rua(L,l,0,120,recuo=17,gap=5,folga=3,prob=.8); c.rua(L,l,130,P.N-60,recuo=6,gap=8,prob=.18)
    c.enche(['lp_boneco'],16,2,12,(.8,1.3)); c.enche(['nv_bola'],14,3,26,(.35,.8)); c.enche(L,26,16,80,incl=.5); c.m.objs+=[o for o in pn if livre(c,o,2)]; c.gravar()
def canyon():
    c=C.abrir('ITM_Canyon',JOGO,7,lambda o:KEN(o) and o['t'][5:8]!='fw_'); P=c.P; F=['fw_saloon%d'%i for i in range(4)]; M_=['fw_mesa%d'%i for i in range(4)]
    for l in(1,-1): c.rua(F,l,0,90,recuo=3.5,gap=.6,folga=2.4); c.rua(F,l,P.N-45,P.N,recuo=3.5,gap=.6,folga=2.4)
    for f in(.42,.7): i=int(P.N*f); c.kr('fw_arco',P.P[i,0],P.P[i,1]-1,P.P[i,2],P.yaw[i],1.15,2,True)
    c.enche(['fw_mesa3'],7,40,140,(.9,1.4),dy=-4); c.enche(M_[:3],34,9,110,(.7,1.25),dy=-1.5,incl=1.2); c.enche(['fw_agua'],3,4,24); c.enche(['cy_torre_vigia'],3,5,24); c.enche(['fw_cacto'],80,2.5,60,(.7,1.35),0,incl=.6)
    c.enche(['es_rocha'],0,3,30); c.gravar()
def arena():
    """Neo Química Arena de raiz: traçado novo que entra e sai do estádio; bancadas em toda a volta do relvado"""
    # relvado 105x68 centrado em (0,0); bancadas à volta; a pista dá a volta ao relvado por dentro, sai pelo túnel e anda na esplanada
    pts=[(-62,-46),(62,-46),(66,-8,0,6.6,12),(66,46),(14,46),(-4,16,0,6.4,14),(-30,16,0,6.4,14),(-46,46,0,6.6,14),(-66,46,0,7,16),(-66,118,0,7,22),(40,118,0,7.4,20),(62,146,0,7,20),(150,146,0,7,26),(150,20,0,7,24),(124,-20,0,6.8,20),(150,-60,0,6.8,20),(150,-128,0,7,26),(-20,-128,0,7.2,20),(-46,-104,0,7,18),(-120,-104,0,7,24),(-120,-46,0,7,20)]
    def cam(t): C_=np.zeros(t.H.shape+(4,)); d=(np.abs(t.X)<56)&(np.abs(t.Z)<37); C_[...,0]=d; C_[...,1]=(~d)&(np.abs(t.X)<84)&(np.abs(t.Z)<60); C_[...,2]=1-C_[...,0]-C_[...,1]; return C_
    c=novo('ITM_Arena','arena',poli(pts,16),11,dict(ceu='tarde',camadas=['relva_estadio','rk_betao','k5_mosaico_sp','rk_asfalto'],estrada='rk_estrada_asfalto',muro='muro_pb',camadasTam=[0,0,6,0],sol='ffc890',solInt=2.1,solAlt=24,solRumo=-55,ceuTopo='5a4a9a',ceuChao='ffb888',ceuExposicao=1.1,ambiente='9a8aa8',nevoeiroCor='e0b8b0',nevIni=200,nevFim=900,curvas=1),lambda X,Z:0*X,cam); P=c.P
    # bancadas: 4 lados; onde a pista passa fica o vão
    c.oc=[]; n=0
    for x in range(-72,73,24):
        n+=c.por('ar_bancada',x,-60,0,1,1,folga=2.0); n+=c.por('ar_bancada',x,60,180,1,1,folga=2.0)
    for z in(-36,-12,12,36): n+=c.por('ar_bancada',-80,z,90,1,1,folga=2); n+=c.por('ar_bancada',80,z,-90,1,1,folga=2)
    print('bancadas',n)
    c.oc.append(((0,0),130,[(-88,-68),(88,-68),(88,68),(-88,68)]))
    for x,ry in((-50,45),(50,-45)): c.kr('ar_telao',x*1.7,0,-88 if x>0 else 92,ry if x<0 else ry,1.1,1)
    c.enche(['ar_fachada'],9,10,70,alinha=True); c.enche(['sp_predio0','sp_predio1','sp_predio3','sp_predio6'],36,30,130,alinha=True); c.enche(['sp_metro','sp_banca'],7,2.5,12,alinha=True); c.enche(['sp_barraca'],22,1.5,9,alinha=True)
    for x,z in arv(c,60,2.5,40): c.add('arvore',x,0,z,c.r.uniform(0,360),(1,c.r.uniform(.8,1.3),1))
    c.m.add('campo',(0,.05,0),90,(66,1,104)); jogo(c,candeeiros=16,rampas=((.5,5),))
    for i,am in((.36,4.6),(.82,4.8)): p=P.ponto(int(P.N*i)); c.m.add('bola_gigante',p,P.yaw[int(P.N*i)],(3.8,4.6,4.6),COLIDE)
    k=int(P.N*.62); c.m.add('comboio',P.ponto(k),P.yaw[k],(P.W[k],11,.3)); [c.m.add('poste',P.ponto(int(P.N*f),l),P.yaw[int(P.N*f)]) for f,l in((.18,2.6),(.2,-2.6),(.72,0))]; c.gravar()
def galactico():
    velho=json.load(open(MAPAS+'ITM_Galactico.json'))
    pts=[(-150,-130,6,8),(-20,-150,8,8,30),(60,-90,14,7.6,24),(150,-120,10,8,30),(190,-20,6,8,34),(110,20,3,7.6,18),(120,90,3,7.8,22),(40,130,9,8,26),(0,60,15,7.4,18),(-50,60,15,7.4,18),(-80,140,8,8,28),(-190,120,4,8,32),(-150,40,6,7.6,20),(-200,-40,6,8,28)]
    def base(X,Z): h=2+3*ruido2(X,Z,150,4); r=np.hypot(X-20,Z+20); return h+26*np.clip((r-230)/90,0,1)**1.4
    ex=json.loads(velho['extra']) if isinstance(velho['extra'],str) else velho['extra']; ex['camadas']=['k5_lua','k5_painelchao','k5_lua','k5_lua2']; ex['estrada']='k5_estrada_espaco'; ex.pop('estradaCor',None); ex['camadasTam']=[14,8,0,14]
    def cam(t): k=t.d-t.w; C_=np.zeros(t.H.shape+(4,)); C_[...,1]=np.clip(1-(k-2)/2,0,1); q=np.clip(.5+ruido2(t.X,t.Z,60,9),0,1)*(1-C_[...,1]); C_[...,3]=q; C_[...,0]=1-C_[...,1]-q; return C_
    c=novo('ITM_Galactico','galactico',poli(pts,26),12,ex,base,cam); P=c.P
    ceu=[o for o in velho['objs'] if o['t']=='painel' or(o['p'][1]>120)]; c.m.objs+=[o for o in ceu if not o['t'].startswith('g_kr')]
    c.kr('es_planeta',-520,230,560,20,1.5,0,True); c.kr('es_planeta',640,150,-420,120,.6,0,True)
    for f in(0.004,.33,.66): i=int(P.N*f); p=P.P[i]; c.kr('es_portao',p[0],p[1]-.4,p[2],P.yaw[i],1.0+.0,2,True)
    c.por('g_estacao',20,-20,30,1.0,2); [c.enche([n],k,a,b,e) for n,k,a,b,e in(('es_hangar',5,5,30,(.8,1)),('es_torre',7,4,26,(.8,1.1)),('es_cupula',9,4,50,(.7,1.1)),('es_canhao',12,3,22,(.8,1.1)),('es_ruina',5,5,50,(.8,1.2)))]
    [c.enche(['g_nave_%s'%q],2,5,60,(.7,.9)) for q in 'abcd']; c.enche(['g_robo'],4,4,20,(.7,.9)); c.enche(['es_cristal'],46,3,80,(.6,1.6),incl=1); c.enche(['es_cratera'],16,14,110,(.7,1.4),0,dy=.1); c.enche(['es_rocha'],70,3,120,(.5,2.2),incl=1.5)
    for k in range(16):   # frota em combate no céu
        a=k*.4; R_=c.r.uniform(110,260); c.kr('g_nave_'+'abcd'[k%4],R_*math.cos(a),c.r.uniform(46,110),R_*math.sin(a),c.r.uniform(0,360),c.r.uniform(.9,2.0),0,True)
    c.kr('g_nave_d',-60,95,-260,70,6,0,True); c.kr('g_nave_c',260,120,120,200,5,0,True); c.kr('g_capsula',60,40,40,30,1.4,0,True)
    jogo(c,chevrons=True,dirigivel=False,rampas=((.48,5),)); b=[.14,.57]; [c.m.add('bomba',P.ponto(int(P.N*f)),P.yaw[int(P.N*f)],(6,8,.4)) for f in b]; k=int(P.N*.4); c.m.add('bola_gigante',P.ponto(k),P.yaw[k],(4,4.8,4.8),COLIDE); k=int(P.N*.86); c.m.add('esmagador',P.ponto(k),P.yaw[k],(P.W[k],5,0)); c.gravar()
def batalha():
    pts=[(-130,-140,3,8),(40,-150,4,8.4,30),(70,-110,5,7.8,20),(150,-110,8,8,28),(170,-20,14,7.8,26),(110,10,18,7.6,20),(120,80,14,7.8,22),(60,110,8,8,22),(20,60,5,7.6,18),(-40,60,4,7.8,22),(-50,130,6,8,26),(-150,130,9,8,30),(-170,40,6,7.8,26),(-110,0,4,7.8,20),(-120,-60,3,7.8,22),(-180,-90,3,8,26)]
    def base(X,Z): r=np.hypot(X-250,Z-230); return 2+3.5*ruido2(X,Z,90,5)+60*np.clip((300-r)/230,0,1)**1.6+22*np.clip((np.hypot(X,Z)-230)/110,0,1)
    def cam(t): k=t.d-t.w; C_=np.zeros(t.H.shape+(4,)); n=ruido2(t.X,t.Z,46,3); L=np.clip((n-.75)*5,0,1)*(k>5)*(np.hypot(t.X-250,t.Z-230)<330); C_[...,1]=L; C_[...,2]=np.clip(1-(k-1)/3,0,1)*(1-L); C_[...,3]=np.clip(.4+ruido2(t.X,t.Z,70,8),0,1)*(1-C_[...,1]-C_[...,2]); C_[...,0]=1-C_[...,1:].sum(-1); return C_
    ex=dict(ceu='tarde',camadas=['k5_cinza','lava','rk_terra','rk_rocha'],estrada='rk_estrada_fissurado',muro='barreira',muroCor='8a7060',sol='ff9a5a',solInt=2.2,solAlt=16,solRumo=-130,ambiente='7a4a4a',nevoeiroCor='8a4634',nevIni=90,nevFim=780,ceuTopo='2a1420',ceuChao='ff7a3a',ceuExposicao=.95,curvas=1)
    c=novo('ITM_Batalha','batalha',poli(pts,24),13,ex,base,cam); P=c.P; c.kr('dm_vulcao',262,30,240,0,1.55,0,True); RU=['dm_ruina%d'%i for i in range(4)]
    for n,x,z,ry,h in(('estatua_dino',-40,-30,55,46),('estatua_magma',95,55,-125,52)): pass
    c.m.add('gigante:5',(-60,c.y(-60,-60)-1,-60),50,(44,1,1),0); c.m.add('gigante:13',(66,c.y(66,30)-1,34),-130,(50,1,1),0); c.oc+=[((-60,-60),14,[(-72,-72),(-48,-72),(-48,-48),(-72,-48)]),((66,34),14,[(54,22),(78,22),(78,46),(54,46)])]
    for l in(1,-1): c.rua(RU,l,recuo=6,gap=5,prob=.55,folga=2.6,dy=-.3)
    c.enche(['dm_osso'],3,6,40,(1,1.5)); c.enche(['dm_escudo'],10,2.5,9,area=(-240,-240,20,240)); c.enche(['dm_barricada'],22,1.6,8,(.9,1.1),area=(-240,-240,40,240)); c.enche(['dm_ovo'],7,4,20,area=(-240,-240,0,240)); c.enche(RU,60,16,120,(.8,1.3),alinha=False,dy=-.4,incl=.6); c.enche(['dm_arvore'],90,3,110,(.7,1.6),0,incl=.8); c.enche(['es_rocha2'],0,3,30); c.enche(['g_mecha'],3,5,30,area=(-240,-240,0,240)); c.enche(['dm_rocha'],90,3,120,(.6,2.4),dy=-.4,incl=1.6)
    for i in range(0,P.N,16): c.luz(i,0,8,34,1.5,'ff8a4a')
    for _ in range(70): i=c.r.randrange(P.N); x,z=c.lado(i,c.r.choice((-1,1))*(P.W[i]+c.r.uniform(4,40))); c.m.g('fogo',x,c.y(x,z)-.2,z,3,c.r.uniform(3,7),3,'ff8a2a',0,BRILHA) if P.dist_pista(x,z)[0]>P.W[i]+3 else 0
    jogo(c,dirigivel=False,rampas=((.3,5),(.74,5))); [c.m.add('bomba',P.ponto(int(P.N*f)),P.yaw[int(P.N*f)],(6,8,.4*i)) for i,f in enumerate((.1,.4,.62))]; k=int(P.N*.52); c.m.add('esmagador',P.ponto(k),P.yaw[k],(P.W[k],5,0)); k=int(P.N*.88); c.m.add('bola_gigante',P.ponto(k),P.yaw[k],(4,4.8,4.8),COLIDE); c.gravar()
def mecha():
    pts=[(-130,-88,0,8),(40,-88,0,8,20),(60,-50,0,7.6,16),(110,-50,0,7.6,16),(130,-88,0,7.8,16),(180,-88,0,7.8,22),(180,10,0,7.8,20),(140,40,7,7.6,18),(180,70,9,7.6,18),(180,104,9,7.8,20),(60,104,9,7.8,20),(40,70,9,7.4,16),(-10,70,7,7.4,16),(-30,104,2,7.8,18),(-120,104,0,8,22),(-120,40,0,7.6,18),(-80,20,0,7.4,16),(-90,-20,0,7.6,18),(-180,-20,0,7.8,20),(-180,-88,0,8,24)]
    def cam(t): k=t.d-t.w; C_=np.zeros(t.H.shape+(4,)); C_[...,1]=np.clip(1-(k-2)/1.5,0,1); C_[...,0]=1-C_[...,1]; return C_
    ex=dict(ceu='tarde',camadas=['k5_painelchao','metal_chao','metal_chao','metal_chao'],camadasTam=[9,5,0,0],estrada='k5_estrada_mecha',muro='muro_neon',sol='a8c8ff',solInt=1.1,solAlt=62,solRumo=-40,ambiente='6a7a9a',nevoeiroCor='1a2a44',nevIni=140,nevFim=620,ceuTopo='0a1224',ceuChao='1a2a44',ceuExposicao=.7,curvas=1)
    c=novo('ITM_Mecha','mecha',poli(pts,18),14,ex,lambda X,Z:0*X,cam,margem=60,sem_aterro=((.36,.66),)); P=c.P; X0,X1,Z0,Z1=-216,216,-120,144
    for i in range(18): x=X0+12+i*24; c.kr('me_parede',x,0,Z0,0,1.45*0+1.0,0,True) if False else(c.kr('me_parede',x,0,Z0,0,1,1,True),c.kr('me_parede',x,0,Z1,180,1,1,True),c.kr('me_parede',x,21.9,Z0,0,1,0,True),c.kr('me_parede',x,21.9,Z1,180,1,0,True))
    for i in range(11): z=Z0+12+i*24; [(c.kr('me_parede',xx,y,z,ry,1,1 if y==0 else 0,True)) for xx,ry in((X0,90),(X1,-90)) for y in(0,21.9)]
    for i in range(18):
        for j in range(5): c.kr('me_teto',X0+12+i*24,43,Z0+30+j*56,0,1,0,True)
    c.oc=[]; BA=[]
    for x,z,n,ry in((-40,-50,'g_robo',0),(10,-52,'g_mecha',0),(-140,-54,'g_mecha',0),(-150,70,'g_robo',90),(-40,40,'g_robo',180),(20,20,'g_mecha',0),(80,10,'g_robo',90),(110,74,'g_mecha',180),(-20,-10,'g_mecha',90),(86,-86,'g_robo',0)):
        if c.por('me_baia',x,z,ry,1,2,folga=1.5): c.kr(n,x,1.2,z,ry,1.05,1,True)
    for x,z in((-60,72),(150,-20),(48,-14),(-150,20)): c.por('me_reator',x,z,0,1.2,1,folga=1)
    c.enche(['g_kuma'],12,2,14,(.8,1.05)); c.enche(['me_consola'],16,1.6,9,(.9,1.2),alinha=True); c.enche(['me_missil'],12,2,16,(.9,1.3),alinha=True); c.enche(['me_contentor'],60,1.5,30,alinha=True); c.enche(['g_nave_c','g_nave_b'],4,3,30,(.8,.9),alinha=True)
    for i in range(0,P.N,14): c.luz(i,0,9,30,1.5,('8ac8ff','ffd8a0')[(i//14)%2])
    # Mecha Dino e Mecha Paulo gigantes ao fundo
    c.m.add('gigante:6',(200,0,-20),-90,(26,1,1),0); c.m.add('gigante:2',(-202,0,60),90,(26,1,1),0)
    jogo(c,dirigivel=False,rampas=((.12,5),)); [c.m.add('esmagador',P.ponto(int(P.N*f)),P.yaw[int(P.N*f)],(P.W[int(P.N*f)],5,f)) for f in(.24,.8)]; k=int(P.N*.05); k=int(P.N*.7); c.m.add('comboio',P.ponto(k),P.yaw[k],(P.W[k],11,.3)); [c.m.add('poste',P.ponto(int(P.N*f),l),P.yaw[int(P.N*f)]) for f,l in((.33,2.6),(.9,-2.6))]; c.gravar()
def espectro():
    """REINO DO ESPECTRO: ilha-fortaleza; a pista sobe à muralha, atravessa a nave do castelo, salta entre ilhas e desce pelo cemitério"""
    velho=json.load(open(MAPAS+'ITM_Espectro.json')); ex=json.loads(velho['extra']) if isinstance(velho['extra'],str) else velho['extra']
    pts=[(-60,-170,2,8.4),(70,-170,2,8.4,24),(110,-130,5,7.8,22),(180,-130,10,7.8,26),(190,-50,18,7.6,26),(140,-20,22,7.6,20),(150,50,22,7.6,22),(210,90,18,7.6,24),(190,170,12,7.8,30),(90,180,16,7.6,26),(60,130,20,7.4,18),(10,120,20,7.4,18),(-20,170,17,7.6,24),(-110,180,12,7.8,30),(-160,130,8,7.6,24),(-120,80,6,7.4,20),(-150,30,5,7.6,22),(-210,10,4,7.8,24),(-210,-70,3,7.8,26),(-150,-90,3,7.6,20),(-150,-150,2,8,26)]
    P0=Pista(poli(pts,22)); 
    def base(X,Z):
        d,i=P0.dist_pista(X,Z); h=P0.P[i,1]; r=np.hypot(X/1.12,Z); a=np.arctan2(Z,X); borda=252+16*np.sin(3*a+1)+9*np.sin(7*a); f=np.clip((borda-r)/16,0,1); f=f*f*(3-2*f); return -46+(46+2+.55*h*np.clip(1-d/90,0,1)+2.6*ruido2(X,Z,60,6)+9*np.exp(-((X-10)**2+(Z-10)**2)/60**2))*f
    def cam(t): k=t.d-t.w; C_=np.zeros(t.H.shape+(4,)); C_[...,2]=np.clip(1-(k-2)/2.5,0,1); n=np.clip(.4+ruido2(t.X,t.Z,40,4),0,1); C_[...,1]=n*(1-C_[...,2]); C_[...,0]=1-C_[...,1]-C_[...,2]; return C_
    ex.update(camadas=['k5_sombra','k5_sombra2','k5_pedra_esp','rocha_vulcanica'],camadasTam=[9,9,0,9],estrada='k5_estrada_espectro',muro='muro_neon',agua=-99); ex.pop('estradaCor',None)
    c=novo('ITM_Espectro','espectro',poli(pts,22),15,ex,base,cam,margem=150,sem_aterro=((.40,.52),),rampa=16); P=c.P
    eg=[o for o in velho['objs'] if o['t']=='espectro_gigante']
    yc=c.y(10,20); c.kr('er_castelo',10,yc-2.5,22,200,1.18,1,True); q=c.cantos('er_castelo',10,22,200,1.18); c.oc.append(((10,22),46,q))
    for o in eg: o['p']=[0,c.y(0,0)*0-60,430]; o['r']=180; c.m.objs.append(o)
    for f in(.003,.2,.36,.58,.78): i=int(P.N*f); p=P.P[i]; c.kr('er_arco',p[0],p[1]-1.2,p[2],P.yaw[i],1,2,True)
    for i in range(0,P.N,6):   # muralha com ameias dos dois lados nos troços altos
        for l in(1,-1):
            if .1<i/P.N<.62: x,z=c.lado(i,l*(P.W[i]+1.9)); c.kr('er_ponte',x,P.P[i,1]-.9,z,P.yaw[i]+(-90 if l>0 else 90),.98,0,True) if P.dist_pista(x,z)[0]>P.W[i]+1.2 else 0
    c.enche(['er_estatua'],24,2.4,8,(.9,1.25)); c.enche(['er_torre1','er_torre2'],20,6,60,(.9,1.5),dy=-1,ymin=-2); c.enche(['er_lapide'],170,2.4,24,(.9,1.5),0,ymin=-2); c.enche(['er_cristal'],44,3,60,(.6,1.7),ymin=-6,incl=1.4,dy=-.4); c.enche(['dm_arvore'],0,3,40); c.enche(['er_arvore'],110,3,50,(.8,1.8),0,ymin=-3); c.enche(['er_torre1','er_torre2'],16,3,12,(.6,.9),dy=-1,ymin=-2)
    for k in range(18): a=k*.36+.1; R_=c.r.uniform(300,460); c.kr('er_ilha',R_*1.1*math.cos(a),c.r.uniform(-20,70),R_*math.sin(a),k*50,c.r.uniform(.9,2.4),0,True)
    for k in range(14): a=k*.45; R_=c.r.uniform(150,330); c.kr('er_corrente',R_*math.cos(a),c.r.uniform(40,60),R_*math.sin(a),k*40,1.6,0,True)
    c.kr('g_mao',-235,26,-60,90,1.6,0,True); c.kr('g_mao',215,46,30,-60,1.8,0,True); c.kr('g_mao',60,48,215,190,1.6,0,True)
    for i in range(0,P.N,15): c.luz(i,0,8,30,1.7,('b45aff','ff5af0')[(i//15)%2])
    jogo(c,dirigivel=False,rampas=((.46,5),(.9,5))); [c.m.add('esmagador',P.ponto(int(P.N*f)),P.yaw[int(P.N*f)],(P.W[int(P.N*f)],5,f)) for f in(.27,.7)]; k=int(P.N*.84); c.m.add('bola_gigante',P.ponto(k),P.yaw[k],(4,4.8,4.8),COLIDE); c.gravar()
def gaia():
    """GAIA · CAIS: marginal com o Douro, rampas pelo meio das caves e miradouro da Serra do Pilar"""
    pts=[(-170,-92,3,8),(110,-92,3,8.4,20),(160,-60,3,7.6,18),(150,-20,4,7.4,16),(90,-10,6,7.2,14),(80,30,9,7.2,14),(140,50,13,7.4,18),(150,100,17,7.6,22),(60,118,20,7.6,20),(40,80,17,7.2,14),(0,76,15,7.2,14),(-16,40,11,7.2,14),(-60,36,10,7.2,14),(-76,84,14,7.4,18),(-150,92,16,7.6,22),(-172,30,11,7.4,18),(-120,4,7,7.2,14),(-130,-34,5,7.2,14),(-205,-40,4,7.6,20),(-210,-86,3,7.8,20)]
    base=lambda X,Z:np.where(Z<-112,-5,2.4)+np.clip((Z+40)/190,0,1.6)*17+1.0*ruido2(X,Z,70,2)*np.clip((Z+90)/40,0,1)
    ex=dict(ceu='tarde',agua=0.0,camadas=['relva','rk_calcada','rk_calcada','rk_areia'],estrada='rk_estrada_calcada',muro='granito',sol='ffd09a',solInt=2.3,solAlt=24,solRumo=140,ceuHdri='kloofendal',curvas=1)
    def cam(t): k=t.d-t.w; C_=np.zeros(t.H.shape+(4,)); C_[...,2]=np.clip(1-(k-6)/4,0,1); C_[...,2]=np.maximum(C_[...,2],(t.Z<-70)&(t.Z>-112)); C_[...,3]=(t.Z<=-112); C_[...,2]*=1-C_[...,3]; C_[...,0]=1-C_[...,2]-C_[...,3]; return C_
    c=novo('ITM_CavesGaia','caves',poli(pts,17),16,ex,base,cam,margem=130); P=c.P; c.m.add('mar',(0,0,-205),0,(900,1,186)); A_=['g_armazem']
    for x in range(-190,150,19): c.por('g_armazem',x,-72,180,1.0,1,folga=2)
    for l in(1,-1): c.rua(PT+VILA+['g_armazem'],l,recuo=3,gap=.3,folga=1.8,prob=.95)
    for l in(1,-1): c.rua(PT+VILA,l,60,recuo=17,gap=1.5,folga=2.4)
    for i,x in enumerate(range(-200,190,30)): c.kr('pt_rabelo',x,-.2,-124-(i%3)*3,90+(i%2)*4,1.05,0,True)
    c.kr('g_barco_vapor',-60,-1.2,-160,90,1.1,0,True); c.kr('g_barco_vapor',100,-1.2,-178,-90,1.1,0,True); [c.kr('g_barco_remos',x,-.1,-118,x*3,1,0,True) for x in(-150,-88,-20,44,120)]
    for i in range(0,P.N,1): 
        x,z=c.lado(i,-(P.W[i]+3.4)); 
        if i%7==0 and z<-100: c.por('ga_pipas',x,z,P.yaw[i],1,1,folga=1)
    c.enche(['ga_esplanada'],12,1.6,10,area=(-215,-112,170,-60)); c.enche(PT+VILA,120,14,110,alinha=True,ymin=2,incl=.5); c.enche(['g_oliveira'],26,3,60,(.8,1.2),0,ymin=2)
    # outra margem: o Porto em escada
    for k in range(3):
        for i in range(46): c.kr(c.r.choice(PT),-300+i*13.2+c.r.uniform(-1,1),-1+k*7,-300-k*15,0,1.15,0,True)
    c.kr('ga_ponte',235,0,-205,0,1,0,True); c.kr('ga_teleferico',-20,0,-60,90,1,0,True)
    jogo(c,candeeiros=13,rampas=((.33,5),)); k=int(P.N*.5); c.m.add('esmagador',P.ponto(k),P.yaw[k],(P.W[k],5,0)); k=int(P.N*.16); c.m.add('bola_gigante',P.ponto(k),P.yaw[k],(3.8,4.6,4.6),COLIDE); k=int(P.N*.07); c.m.add('comboio',P.ponto(k),P.yaw[k],(P.W[k],11,.3)); [c.m.add('poste',P.ponto(int(P.N*f),l),P.yaw[int(P.N*f)]) for f,l in((.6,2.4),(.86,-2.4))]; c.gravar()
def sala(nome,tema,X,Z,pts,seed,ex,chao,ter=None,**k):
    c=novo(nome,tema,poli(pts,15),seed,ex,ter or(lambda X_,Z_:0*X_),lambda t:np.dstack([np.ones(t.H.shape),*[np.zeros(t.H.shape)]*3]),margem=70,**k); c.oc=[]; return c
def clube():
    """CLUBE DE LITERATURA: a sala inteira (264 x 220 m); os karts são miniaturas entre as pernas das carteiras e por cima dos livros"""
    pts=[(-104,-84,0,7.4),(-30,-84,0,7.4,14),(-22,-46,0,6.8,13),(22,-46,0,6.8,13),(30,-84,0,7,14),(104,-84,0,7.4,20),(104,-30,2,7,16),(66,-14,8,6.8,14),(66,22,16.6,6.8,14),(104,40,16.6,7,16),(104,84,16.6,7,18),(20,84,16.6,7,16),(14,46,14,6.8,13),(-24,40,8,6.8,13),(-30,84,2,7,15),(-104,84,0,7.4,20),(-104,30,0,7,16),(-66,14,0,6.6,14),(-66,-24,0,6.6,14),(-104,-40,0,7,16)]
    ex=dict(ceu='dia',camadas=['k5_soalho_anime']*1+['k5_soalho_anime2','k5_soalho_anime2','k5_soalho_anime2'],camadasTam=[44,44,0,0],estrada='k5_estrada_caderno',muro='k5_muro_clube',sol='fff0d8',solInt=1.9,solAlt=38,solRumo=100,ambiente='c8b8c8',nevoeiroCor='fff0e4',nevIni=400,nevFim=1400,curvas=1,interior=True)
    c=sala('ITM_ClubeLiteratura','escola_jp',264,220,pts,17,ex,None,sem_aterro=((.30,.72),),suave=15); P=c.P
    for i in range(6): x=-110+i*44; [c.kr('cl_teto',x,66,-88+j*44,0,1,0,True) for j in range(5)]
    for j in range(5): z=-88+j*44; c.kr('cl_janela',132,0,z,-90,1,1,True); c.kr('cl_porta' if j in(0,4) else 'cl_parede2',-132,0,z,90,1,1,True)
    for x in(-88,0,88): c.kr('cl_quadro',x,0,110,180,1,1,True) if x==0 else c.kr('cl_lado',x,0,110,180,1,1,True); c.kr('cl_parede',x,0,-110,0,1,1,True)
    for z in(-60,20): c.por('cl_estante',-125,z,90,1,1,folga=.5)
    # carteiras: em grelha, só onde a pista não bate nos pés (a mesa tem 16 m de altura: a pista passa por baixo)
    n=0
    for i in range(7):
        for j in range(6):
            x,z=-102+i*34+c.r.uniform(-2,2),-78+j*31+c.r.uniform(-2,2); ry=180+c.r.uniform(-5,5)
            if c.por('cl_mesa',x,z,ry,1.05,1,folga=1.0): n+=1; c.por('cl_cadeira',x,z-9.5 if True else z,0+c.r.uniform(-12,12),1.05,1,folga=.8); 
            else: continue
            for nm,p in((c.r.choice(['cl_livros0','cl_livros1','cl_livros2','cl_cha','cl_cupcake','cl_livroaberto']),.75),('cl_lapis',.4)):
                if c.r.random()<p and not nm=='cl_livroaberto' or(nm=='cl_livroaberto'): c.kr(nm,x+c.r.uniform(-2.5,2.5),16.85,z+c.r.uniform(-1.5,1.5),c.r.uniform(0,360),.42 if nm!='cl_livroaberto' else .55,0,True)
    print('carteiras',n)
    # a subida e o troço alto assentam em pilhas de livros e réguas gigantes
    i0,i1=int(P.N*.27),int(P.N*.74)
    for i in range(i0,i1,5):
        y=P.P[i,1]
        if y<2.2: continue
        k=y-1.0; c.kr('cl_pilar%d'%(i//5%3),P.P[i,0],0,P.P[i,2],P.yaw[i]+c.r.uniform(-7,7),1,0,True) if False else c.m.add('g_kr:cl_bloco%d'%(i//5%4),(P.P[i,0],y-1.2-17.0-6.5*abs(P.P[(i+3)%P.N,1]-P.P[i-3,1])/12,P.P[i,2]),P.yaw[i]+c.r.uniform(-6,6),(1,1,9),0)
    c.enche(['cl_livros0','cl_livros1','cl_livros2'],26,1.5,30,(.8,1.2)); c.enche(['cl_lapis','cl_borracha'],30,1.2,26,(.8,1.2)); c.enche(['cl_livroaberto'],10,1.5,26,(.7,1)); c.enche(['cl_cupcake','cl_cha'],16,1.5,26,(.7,1.1)); c.enche(['cl_mochila'],9,2,30,(1,1.4))
    for i in range(0,P.N,26): c.luz(i,0,9,34,.7,'ffe8d0')
    c.m.add('gigante:38',(-46,0,103),180,(34,1,1),0); jogo(c,dirigivel=False,candeeiros=0,rampas=((.1,5),)); k=int(P.N*.2); c.m.add('bola_gigante',P.ponto(k),P.yaw[k],(3.4,4.6,4.4),COLIDE); k=int(P.N*.9); c.m.add('esmagador',P.ponto(k),P.yaw[k],(P.W[k],5,0)); k=int(P.N*.8); c.m.add('comboio',P.ponto(k),P.yaw[k],(P.W[k],9,.3)); c.gravar()
def hospital():
    """HOSPITAL DO DOUTOR: dentro do consultório gigante (264 x 220 m)"""
    pts=[(-108,-88,0,7.4),(10,-88,0,7.4,16),(20,-52,0,6.8,13),(64,-52,0,6.8,13),(74,-88,0,7,14),(108,-88,0,7.4,16),(108,-10,0,7,16),(70,0,0,6.8,14),(70,40,0,6.8,14),(108,50,0,7,14),(108,88,0,7.4,16),(34,88,0,7,16),(26,30,0,6.8,14),(-14,24,0,6.8,14),(-22,-24,0,6.8,14),(-60,-30,0,6.8,14),(-64,20,0,6.8,14),(-30,60,0,6.8,14),(-40,88,0,7,14),(-108,88,0,7.4,18),(-108,0,0,7,16),(-92,-44,0,6.8,14)]
    ex=dict(ceu='dia',camadas=['k5_vinil_h']*1+['k5_vinil','k5_vinil','k5_vinil'],camadasTam=[22,22,0,0],estrada='k5_estrada_hospital',muro='k5_muro_hosp',sol='f4fbff',solInt=1.9,solAlt=44,solRumo=100,ambiente='b8c8d0',nevoeiroCor='e4f0f4',nevIni=400,nevFim=1400,curvas=1,interior=True)
    c=sala('ITM_Hospital','hospital',264,220,pts,18,ex,None); P=c.P
    for i in range(6): x=-110+i*44; [c.kr('ho_teto',x,60,-88+j*44,0,1,0,True) for j in range(5)]; c.kr('ho_parede',x,0,-110,0,1,1,True); c.kr('ho_parede' if i not in(2,3) else 'ho_janela',x,0,110,180,1,1,True)
    for j in range(5): z=-88+j*44; c.kr('ho_janela',132,0,z,-90,1,1,True); c.kr('ho_porta' if j==0 else 'ho_parede',-132,0,z,90,1,1,True)
    for x in(-66,66): c.kr('ho_raiox',x,2,-108.6,0,1.2,0,True)
    def tenta(n,x,z,ry,e=1,col=2):
        for k in range(30):
            a=k*2.4; r=k*1.1
            if c.por(n,x+r*math.cos(a),z+r*math.sin(a),ry,e,col,folga=1): return
        print('sem lugar',n)
    tenta('ho_marquesa',48,-18,90,1.1); tenta('ho_secretaria',-80,55,150,1.0); tenta('ho_secretaria',90,20,-90,.8); tenta('ho_armario',-122,50,90,1.1,1); tenta('ho_armario',-122,-50,90,1.1,1); tenta('ho_armario',0,104,180,1.1,1); tenta('ho_banco',-60,64,0,1.2,1); tenta('ho_banco',50,18,0,1.1,1); tenta('ho_soro',84,-26,0,1.1,1); tenta('ho_soro',0,-60,0,1.1,1); tenta('ho_balanca',-40,-60,20,1.3,1); tenta('ho_esqueleto',-120,96,130,1.15,1); tenta('ho_esqueleto',44,60,200,1,1); tenta('ho_marquesa',-42,0,0,.9)
    c.enche(['ho_frasco'],16,1.5,30,(.8,1.3)); c.enche(['ho_seringa'],14,1.5,30,(.7,1.1)); c.enche(['ho_esteto'],8,1.5,30,(.8,1.2)); c.enche(['ho_comprimido'],40,1.3,24,(1,1.8),0)
    for i in range(0,P.N,26): c.luz(i,0,9,34,.6,'e4f8ff')
    c.m.add('gigante:34',(-118,0,-96),35,(40,1,1),0); jogo(c,dirigivel=False,rampas=((.09,5),(.62,5))); k=int(P.N*.3); c.m.add('bola_gigante',P.ponto(k),P.yaw[k],(3.4,4.6,4.4),COLIDE); k=int(P.N*.52); c.m.add('esmagador',P.ponto(k),P.yaw[k],(P.W[k],5,0)); k=int(P.N*.84); c.m.add('comboio',P.ponto(k),P.yaw[k],(P.W[k],9,.3)); c.gravar()
def cidade(nome,tema,pts,seed,ex,PR,decor,raio=16,noite=False,trave=.93,anel=70,base=None):
    c=novo(nome,tema,poli(pts,raio),seed,ex,base or(lambda X,Z:.0*X),None,margem=130); P=c.P; decor(c,0)
    for l in(1,-1): c.rua(PR,l,recuo=5.2,gap=.6,folga=3.4,prob=trave)
    decor(c,1); c.enche(PR,anel,20,130,(.9,1.35),alinha=True); return c
def cripto():
    """BOLSA CRIPTO: quarteirões em ziguezague de gráfico de velas"""
    pts=[(-190,-120,2,8),(-130,-120,2,8,14),(-130,-60,6,7.4,14),(-80,-60,6,7.4,14),(-80,-120,3,7.4,14),(-10,-120,3,7.8,14),(-10,-40,10,7.4,14),(40,-40,10,7.4,14),(40,-96,6,7.4,14),(110,-96,6,7.6,14),(110,0,14,7.4,16),(180,0,14,7.6,16),(180,110,8,8,20),(90,110,6,7.6,16),(90,60,6,7.4,14),(30,60,5,7.4,14),(30,120,3,7.6,16),(-60,120,3,7.6,16),(-60,30,6,7.4,14),(-120,30,6,7.4,14),(-120,110,3,7.6,16),(-190,110,2,8,18)]
    ex=dict(ceu='tarde',camadas=['k5_painelchao','rk_ladrilho','rk_ladrilho','rk_betao'],camadasTam=[10,0,0,0],estrada='k5_estrada_cripto',muro='muro_neon',sol='8aa0ff',solInt=.8,solAlt=45,solRumo=-40,ambiente='4a5a8a',nevoeiroCor='0e1a38',nevIni=130,nevFim=700,ceuTopo='060c20',ceuChao='1a3060',ceuExposicao=.8,curvas=1)
    def dec(c,k):
        if k==0: [c.por('bc_torre',x,z,0,1) for x,z in((60,10),(-30,-10),(140,60),(-155,-10),(-20,80),(75,-70))]; [c.por('bc_touro',x,z,r,1.3) for x,z,r in((0,30,40),(-160,60,90),(130,30,180))]
        else: c.enche(['bc_moeda0','bc_moeda1','bc_moeda2'],34,2.4,18,(.6,1.2)); c.enche(['bc_banca'],26,1.6,8,(1,1.4),alinha=True)
    c=cidade('ITM_BolsaCripto','cripto',pts,19,ex,['sp_predio2n','sp_predio7n','sp_predio0n','sp_predio5n','bc_torre'],dec,14); P=c.P
    for i in range(0,P.N,18): c.luz(i,0,9,30,1.2,('3ab0ff','2af08a','f2a83a')[(i//18)%3])
    jogo(c,candeeiros=0,rampas=((.2,5),(.55,5))); k=int(P.N*.4); c.m.add('bola_gigante',P.ponto(k),P.yaw[k],(3.6,4.6,4.6),COLIDE); k=int(P.N*.75); c.m.add('esmagador',P.ponto(k),P.yaw[k],(P.W[k],5,0)); k=int(P.N*.9); c.m.add('bomba',P.ponto(k),P.yaw[k],(6,8,.3)); c.gravar()
def paulista():
    """AVENIDA PAULISTA: a reta grande da avenida, alças para as alamedas e volta pelo Trianon"""
    pts=[(-230,-40,6,9),(170,-40,6,9,18),(200,-10,6,8,18),(200,50,3,7.6,18),(140,60,1,7.4,16),(130,110,-2,7.4,16),(60,120,-3,7.6,18),(50,64,1,7.4,16),(-10,56,2,7.4,16),(-20,120,-3,7.4,16),(-90,124,-4,7.6,18),(-100,60,1,7.4,16),(-160,56,2,7.4,16),(-170,110,-1,7.6,18),(-240,104,0,7.6,20),(-262,20,5,8,24)]
    ex=dict(ceu='tarde',camadas=['relva','k5_mosaico_sp','k5_mosaico_sp','rk_betao'],camadasTam=[0,5,5,0],estrada='rk_estrada_asfalto',muro='barreira',sol='a8b8ff',solInt=.7,solAlt=40,solRumo=-40,ambiente='5a6488',nevoeiroCor='1a2238',nevIni=140,nevFim=760,ceuTopo='0a1024',ceuChao='3a3058',ceuExposicao=.8,curvas=1)
    def dec(c,k):
        if k==0: c.por('sp_masp',-30,-86,0,1,2,folga=2); c.por('sp_masp',-30,-92,0,1,2,folga=2) if not c.oc else 0
        else: c.enche(['sp_metro','sp_banca'],12,2,9,alinha=True); [c.add('arvore',x,c.y(x,z),z,0,(1,c.r.uniform(.8,1.2),1)) for x,z in arv(c,60,2,5)]
    c=cidade('ITM_Paulista','paulista',pts,20,ex,SPN,dec,16,True,.95,90,lambda X,Z:4-.045*np.clip(Z,-60,150)+0*X); P=c.P
    for i in range(0,P.N,20): c.luz(i,0,9,30,1.1,('ffe0a8','a8c8ff')[(i//20)%2])
    jogo(c,candeeiros=12,rampas=((.42,5),)); k=int(P.N*.3); c.m.add('bola_gigante',P.ponto(k),P.yaw[k],(3.6,4.6,4.6),COLIDE); k=int(P.N*.12); c.m.add('comboio',P.ponto(k),P.yaw[k],(P.W[k],11,.3)); k=int(P.N*.66); c.m.add('esmagador',P.ponto(k),P.yaw[k],(P.W[k],5,0)); c.gravar()
def marco():
    """25 DE MARÇO: ruas de comércio estreitas, ladeira Porto Geral e o Mercadão"""
    pts=[(-150,-130,0,7.6),(20,-130,0,7.6,16),(30,-80,2,7,14),(100,-80,5,7,14),(110,-130,3,7.2,15),(190,-130,2,7.6,20),(190,-20,8,7.2,16),(130,-14,11,7,14),(124,40,13,7,14),(190,50,12,7.2,16),(186,130,8,7.6,20),(60,130,5,7.4,16),(54,70,7,7,14),(0,64,7,7,14),(-6,0,4,7,14),(-60,-4,3,7,14),(-66,60,3,7,14),(-20,120,2,7,16),(-150,130,0,7.6,20),(-160,20,0,7.2,16),(-120,-30,0,7,14),(-190,-70,0,7.4,18)]
    ex=dict(ceu='dia',camadas=['rk_calcada','k5_mosaico_sp','k5_mosaico_sp','rk_betao'],camadasTam=[0,5,5,0],estrada='rk_estrada_asfalto',muro='barreira',sol='fff0d0',solInt=2.3,solAlt=48,solRumo=-35,ceuHdri='kloofendal',curvas=1)
    def dec(c,k):
        if k==1: c.enche(['sp_barraca'],70,1.3,4.4,alinha=False); c.enche(['sp_banca'],8,1.6,6,alinha=True)
    c=cidade('ITM_25Marco','comercio',pts,21,ex,['sp_predio0','sp_predio4','sp_predio5','sp_predio6','sp_predio1'],dec,14,False,.97,80); P=c.P
    # bandeirolas de lado a lado
    for i in range(10,P.N,16):
        a=P.ponto(i,-(P.W[i]+3),9);b=P.ponto(i,P.W[i]+3,9)
        for t in np.linspace(.04,.96,15): c.m.g('caixa',a[0]+(b[0]-a[0])*t,a[1]-1.6*4*t*(1-t)*.6-.7,a[2]+(b[2]-a[2])*t,.7,.75,.05,('e63946','ffd23f','2f9a4a','2a6fdb','ff8ad0')[int(t*40)%5],P.yaw[i])
    jogo(c,candeeiros=14,rampas=((.35,5),)); k=int(P.N*.25); c.m.add('bola_gigante',P.ponto(k),P.yaw[k],(3.4,4.6,4.6),COLIDE); k=int(P.N*.6); c.m.add('comboio',P.ponto(k),P.yaw[k],(P.W[k],9,.3)); k=int(P.N*.83); c.m.add('esmagador',P.ponto(k),P.yaw[k],(P.W[k],5,0)); c.gravar()
def liberdade():
    """LIBERDADE: ruas do bairro japonês, torii no viaduto, jardim oriental com sakuras"""
    pts=[(-130,-130,4,8),(60,-130,4,8,20),(80,-90,6,7.2,16),(150,-90,9,7.4,20),(160,0,14,7.2,18),(100,20,16,7,15),(90,80,14,7.2,16),(150,100,10,7.4,18),(130,150,7,7.6,20),(0,150,4,7.6,20),(-20,90,3,7,16),(-70,80,3,7,16),(-90,140,3,7.4,18),(-190,130,3,7.6,24),(-190,40,4,7.2,18),(-130,20,5,7,15),(-120,-40,5,7,15),(-30,-50,6,7,15),(-26,10,5,7,15),(30,16,6,7,15),(36,-46,7,7,15),(10,-86,6,7,14),(-90,-84,5,7,16),(-190,-80,4,7.6,20)]
    ex=dict(ceu='tarde',camadas=['relva','k5_mosaico_sp','k5_mosaico_sp','rk_betao'],camadasTam=[0,5,5,0],estrada='rk_estrada_asfalto',muro='barreira',muroCor='ffb0a0',sol='ff9a6a',solInt=2.0,solAlt=14,solRumo=-70,ambiente='9a7a8a',nevoeiroCor='e8a088',nevIni=150,nevFim=800,ceuTopo='5a4a8a',ceuChao='ffb080',ceuExposicao=1.1,curvas=1)
    c=novo('ITM_Liberdade','liberdade',poli(pts,16),22,ex,lambda X,Z:4+4*np.exp(-((X-110)**2+Z**2)/90**2),None,margem=120); P=c.P
    for f in(.004,.2,.42,.62,.86): i=int(P.N*f); p=P.P[i]; c.kr('lb_torii',p[0],p[1]-.4,p[2],P.yaw[i],1.0,2,True)
    for i in range(0,P.N,8):
        l=1 if (i//8)%2 else -1; x,z=c.lado(i,l*(P.W[i]+1.9)); c.por('lb_lanterna',x,z,P.yaw[i],1.1,0,folga=.7); x,z=c.lado(i+4,-l*(P.W[(i+4)%P.N]+4.0)); c.por('lb_sakura',x,z,c.r.uniform(0,360),c.r.uniform(.85,1.15),0,folga=1.4,ocupa=False) if (i//8)%2 else 0
    for l in(1,-1): c.rua(['lb_loja','lb_loja','sp_predio4','sp_predio6','lb_loja'],l,recuo=5.4,gap=.8,folga=3.4,prob=.95)
    c.enche(['lb_loja'],24,14,60,alinha=True); c.enche(['sp_predio0','sp_predio1','sp_predio3','sp_predio5','sp_predio6'],70,20,130,(.9,1.3),alinha=True); c.enche(['lb_sakura'],40,3,40,(.9,1.4),0)
    for i in range(0,P.N,22): c.luz(i,0,8,26,.9,'ffb070')
    jogo(c,rampas=((.3,5),(.75,5))); k=int(P.N*.5); c.m.add('bola_gigante',P.ponto(k),P.yaw[k],(3.4,4.6,4.6),COLIDE); k=int(P.N*.12); c.m.add('esmagador',P.ponto(k),P.yaw[k],(P.W[k],5,0)); k=int(P.N*.92); c.m.add('comboio',P.ponto(k),P.yaw[k],(P.W[k],9,.3)); c.gravar()
T=dict(favela=favela,porto=porto,colgaia=colgaia,pizzaria=pizzaria,monaco=monaco,natal=natal,canyon=canyon,arena=arena,galactico=galactico,batalha=batalha,mecha=mecha,espectro=espectro,gaia=gaia,clube=clube,hospital=hospital,cripto=cripto,paulista=paulista,marco=marco,liberdade=liberdade)
if __name__=='__main__': [T[n]() for n in(sys.argv[1:] or T)]
