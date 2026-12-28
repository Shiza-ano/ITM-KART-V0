"""25/12: os 9 mapas que faltavam à história.  python3 mapas35.py portoruinas,paulistaruinas,...   (depois: 2b no Unity)"""
from mapas23 import *
import shutil
def copia(de,para,tema=None,ex=None,sem=()):
    """começa num mapa que já existe: mesma pista, terreno e obstáculos; devolve C com os objetos por filtrar"""
    d=json.load(open(MAPAS+de+'.json')); d['nome']=para; d['tema']=tema or d['tema']; e=json.loads(d['extra']) if isinstance(d['extra'],str) else d['extra']
    [e.pop(k,None) for k in sem]; e.update(ex or {}); d['extra']=json.dumps(e,ensure_ascii=False); json.dump(d,open(MAPAS+para+'.json','w'),ensure_ascii=False)
    for s in('_altura.bytes','_camadas.bytes'): shutil.copy(MAPAS+de+s,MAPAS+para+s)
    return C.abrir(para,set(),51,lambda o:True)
def arruina(c,tira=(),troca={},queima=(),prob_tira={}):
    """prédio -> ru_prédio; árvores -> queimadas; tira a gente e o que não faz sentido"""
    O=[]; r=c.r; cont={}
    for o in c.m.objs:
        t=o['t']; n=t[5:] if t.startswith('g_kr:') else t; b=n[:-2] if n.endswith('_l') else n; b2=b[:-1] if b.startswith('sp_predio') and b.endswith('n') else b
        if b.startswith(tuple(tira)) or r.random()<prob_tira.get(b,0): continue
        if n!=t and os.path.exists(KR+'kr_ru_'+b2+'.bytes'):
            o['t']='g_kr:ru_'+b2; q=c.cantos(b2,o['p'][0],o['p'][2],o['r'],o['s'][0]); d,i=c.P.arvore.query(np.array(q+[(o['p'][0],o['p'][2])])); 
            if (d-c.P.W[i]).min()>13: o['t']+='_l'
        elif b in troca:
            nv=troca[b]; nv=r.choice(nv) if isinstance(nv,list) else nv
            if nv is None: continue
            o['t']='g_kr:'+nv
            if not n.startswith(('dm_','av_')) and t==n: o['s']=[r.uniform(.8,1.3),1,1]; o['c']=0
        cont[o['t']]=cont.get(o['t'],0)+1; O.append(o)
    c.m.objs[:]=O; return cont
def ocupa(c,ignora=('moeda','caixa','chevron','g_luz','mar','malha','arco','dirigivel')):
    for o in c.m.objs:
        if o['t'].startswith('g_kr:'):
            try: q=c.cantos(o['t'][5:],o['p'][0],o['p'][2],o['r'],o['s'][0],-.1)
            except FileNotFoundError: continue
        elif o['t'].split(':')[0] in ignora: continue
        else: x,z=o['p'][0],o['p'][2]; q=[(x-1.5,z-1.5),(x+1.5,z-1.5),(x+1.5,z+1.5),(x-1.5,z+1.5)]
        c.oc.append((((q[0][0]+q[2][0])/2,(q[0][1]+q[2][1])/2),math.dist(q[0],q[2])/2,q))
def berma(c,ns,q,a,b,folga=1.2,e=(.9,1.15),col=1,vira=0,incl=.5,dy=-.06,ymin=-999,teste=None,i0=0,i1=None):
    """espalha à beira da pista; vira: 0 ao calhas, 1 de frente para a pista, 2 ao comprido"""
    r=c.r; P=c.P; f=0; lim=i1 or (P.N if c.fim<=0 else c.fim); S=[]
    for _ in range(q*30):
        if f>=q: break
        i=r.randrange(i0,lim); x,z=c.lado(i,r.choice((-1,1))*(P.W[i]+a+(b-a)*r.random()**1.4)); d,k=P.arvore.query((x,z))
        if d<P.W[k]+a or P.flags[k]&(64|128): continue
        y=c.y(x,z)
        if y<ymin or abs(y-P.P[k,1])>12 or max(abs(c.y(x+2,z)-y),abs(c.y(x,z+2)-y))/2>incl or(teste and not teste(x,z)): continue
        ry=math.degrees(math.atan2(P.P[k,0]-x,P.P[k,2]-z))+r.uniform(-18,18) if vira==1 else P.yaw[k]+r.choice((0,180))+r.uniform(-10,10) if vira==2 else r.uniform(0,360)
        if c.por(r.choice(ns),x,z,ry,round(r.uniform(*e),3),col,folga=folga,dy=dy): f+=1; S.append((x,y,z,P.yaw[k]))
    return S
def fogos(c,S,n,hmin=1.6,hmax=3.2):
    r=c.r; S=list(S); r.shuffle(S)
    for x,y,z,_ in S[:n]: h=r.uniform(hmin,hmax); c.m.add('g_fogo',(x+r.uniform(-.4,.4),y+.25,z+r.uniform(-.4,.4)),r.uniform(0,360),(round(h*.62,2),round(h,2),round(h*.62,2)),33524266)
from destroi56 import RUA,PEQ,GR as GRD
def destrocos(c,nc=22,ng=44,np_=64,nf=16):
    a=berma(c,GRD,ng,2.2,26,1.4); b=berma(c,RUA,nc,3,18,1.6,(1,1.08)); berma(c,PEQ,np_,1.4,14,.9); fogos(c,a[::3]+b,nf)
MORTA=['dm_arvore']
def portoruinas():
    c=copia('ITM_Porto','ITM_PortoRuinas',ex=dict(ceu='tarde',camadas=['k5_cinza','rk_terra','rk_calcada','k5_cinza'],estrada='rk_estrada_fissurado',sol='ff9a5a',solInt=2.1,solAlt=16,solRumo=-140,ambiente='86665c',nevoeiroCor='8a5846',nevIni=110,nevFim=760,ceuTopo='3a2430',ceuChao='ff8a4a',ceuExposicao=.9),sem=('ceuHdri',))
    O=c.m.objs
    for o in O:   # os monumentos passam a peças partidas
        if o['t'] in('se','torre_clerigos','mosteiro'): print(o); o['t'],e={'se':('g_kr:ru_pt_se',1.0),'torre_clerigos':('g_kr:ru_pt_clerigos',1.05),'mosteiro':('g_kr:ru_pt_serra',1.1)}[o['t']]; o['s']=[e,1,9]; o['c']=COLIDE; o['p'][1]-=.6; o['p'][2]+=22 if 'serra' in o['t'] else 0   # 28/12: a Serra do Pilar tapava a estrada
    ct=arruina(c,('gt_','av_tufo','av_flores','jm_manta','g_barco_remos','dirigivel','flagCheckers','jm_candeeiro'),{'arvore':MORTA,'palmeira':MORTA,'av_arbusto':['de_entulho2','dm_rocha'],'av_sebe':['de_entulho2'],'av_velha_outono':MORTA,'av_velha_dourada':MORTA,'av_rua1':MORTA,'g_oliveira':MORTA,'candeeiro':[None],'banco':['de_casa'],'jm_coreto':['de_entulho1'],'pt_metro':['pt_metro']},prob_tira={'arvore':.45,'palmeira':.4})
    ocupa(c); c.agua=.4; destrocos(c,26,60,80,30); berma(c,['ba_cratera'],20,1.6,20,1.2,(.7,1.2),0)
    for i in range(0,c.P.N,22): c.luz(i,0,8,30,1.3,'ff7a3a')
    c.gravar()
def paulistaruinas():
    c=copia('ITM_Paulista','ITM_PaulistaRuinas',ex=dict(ceu='tarde',camadas=['k5_cinza','lava','rk_betao','k5_cinza'],camadasTam=[0,0,0,0],estrada='rk_estrada_fissurado',sol='ffcaa0',solInt=1.7,solAlt=34,solRumo=60,ambiente='8a8078',nevoeiroCor='9a8a7c',nevIni=70,nevFim=620,ceuTopo='5a5048',ceuChao='c8a080',ceuExposicao=1.0))
    # o Magma rebentou a avenida: veios de lava fora do asfalto
    T=c.d['terreno']; n=T['res']; X,Z=np.meshgrid(T['x0']+np.arange(n)*T['tam']/(n-1),T['z0']+np.arange(n)*T['tam']/(n-1)); d,i=c.P.arvore.query(np.stack([X.ravel(),Z.ravel()],1)); k=(d-c.P.W[i]).reshape(n,n); q=np.abs(ruido2(X,Z,34,3)-.5); L=np.clip((.034-q)/.012,0,1)*np.clip((k-2.5)/2,0,1); b=np.clip(1-(k-5)/3,0,1)*(1-L); A_=np.zeros((n,n,4)); A_[...,1]=L; A_[...,2]=b; A_[...,0]=1-L-b
    open(MAPAS+'ITM_PaulistaRuinas_camadas.bytes','wb').write((A_*255+.5).astype('u1').tobytes())
    lava=lambda x,z:A_[min(n-1,max(0,int((z-T['z0'])/T['tam']*(n-1)))),min(n-1,max(0,int((x-T['x0'])/T['tam']*(n-1)))),1]>.5
    arruina(c,('gt_','av_tufo','av_flores','dirigivel','sp_banca','g_luz'),{'arvore':MORTA,'av_arbusto':['de_entulho2','de_placa'],'av_sebe':['de_entulho2'],'candeeiro':[None],**{k:MORTA for k in('av_rua0','av_rua3','av_ipe_rx0','av_ipe_rx2','av_ipe_am0','av_ipe_am1','av_velha_verde')}},prob_tira={'arvore':.4})
    ocupa(c); destrocos(c,36,60,80,26); berma(c,['ba_cratera'],24,1.6,22,1.2,(.7,1.3),0); 
    for _ in range(260):
        x,z=c.lado(c.r.randrange(c.P.N),c.r.choice((-1,1))*c.r.uniform(12,34)); d_,i_=c.P.arvore.query((x,z))
        if lava(x,z) and d_>c.P.W[i_]+3: h=c.r.uniform(1.6,4); c.m.add('g_fogo',(x,c.y(x,z)-.1,z),0,(h*.6,h,h*.6),33524266)
    for i in range(0,c.P.N,20): c.luz(i,0,8,30,1.2,('ff8a4a','ffc08a')[(i//20)%2])
    c.gravar()
def colegioruinas():
    c=copia('ITM_Colgaia','ITM_ColegioRuinas',ex=dict(ceu='noite',camadas=['k5_cinza','rk_asfalto','rk_calcada','rk_betao'],estrada='rk_estrada_fissurado',sol='b89aff',solInt=1.15,solAlt=38,solRumo=35,ambiente='6a6488',nevoeiroCor='2c2448',nevIni=90,nevFim=620,ceuTopo='120c28',ceuChao='5a3a8a',ceuExposicao=.85),sem=('ceuHdri',))
    arruina(c,('gt_','av_tufo','av_flores','dirigivel','cg_vaso','cg_jogo'),{'av_arbusto':['de_entulho2','vr_cubos1'],'av_sebe':['de_entulho2'],'cg_tenda':['ba_tenda','de_entulho0'],'candeeiro':[None],'jm_candeeiro':['de_poste'],'g_oliveira':MORTA,'av_rua0':MORTA,'av_rua1':MORTA,'av_rua2':MORTA,'cg_grade':['cg_grade','de_vedacao'],'cg_gradim':['cg_gradim','de_vedacao'],'carro':['de_carro0','de_carro1','de_carro2']},prob_tira={'av_rua0':.3,'cg_tenda':.5,'cg_grade':.35})
    for o in c.m.objs:
        if o['t'].startswith('g_kr:de_carro'): o['s']=[1,1,1]; o['c']=COLIDE
        if o['t']=='g_kr:ba_tenda': o['s']=[.7,1,1]
    ocupa(c); destrocos(c,12,40,50,10); a=berma(c,['vr_cubos0','vr_cubos1'],46,1.6,22,1.2,(.7,1.5)); b=berma(c,['vr_coluna'],12,8,44,2,(.8,1.6)); berma(c,['vr_erro'],9,2.4,9,1.4,(.9,1.3),1,1)
    for x,y,z,_ in b[:10]: c.m.add('g_luz',(x,y+5,z),0,(30,2.6,1),0xff2ad4)
    for i in range(0,c.P.N,24): c.luz(i,0,7,28,1.5,('ff5ae0','5affc8','a07aff')[(i//24)%3])
    c.gravar()

def gelo_cam(t,crista=9):
    """camadas neve/gelo/rocha"""
    gy,gx=np.gradient(t.H); inc=np.hypot(gx,gy)/(t.tam/(t.res-1)); C_=np.zeros(t.H.shape+(4,)); return inc,C_
def obst(c,L):
    """L: (tipo, fração, extra) com os tamanhos de sempre"""
    P=c.P; N=P.N if c.fim<=0 else c.fim
    for t,f,*x in L:
        k=int(N*f)%P.N; w=float(P.W[k]); x=x[0] if x else 0
        if t=='bola': c.m.add('bola_gigante',P.ponto(k),P.yaw[k],(3.8,w*.6,4.6),COLIDE)
        elif t=='bomba': c.m.add('bomba',P.ponto(k),P.yaw[k],(6,8,x))
        elif t=='esm': c.m.add('esmagador',P.ponto(k),P.yaw[k],(w,5,x))
        elif t=='com': c.m.add('comboio',P.ponto(k),P.yaw[k],(w,11,.3+x))
        elif t=='poste': c.m.add('poste',P.ponto(k,x),P.yaw[k])
def pinhal(c,n,dmin,dmax,ymin=-99,e=(1,1.7),teste=None):
    f=0; P=c.P
    for _ in range(n*14):
        if f>=n: break
        i=c.r.randrange(P.N if c.fim<=0 else c.fim); x,z=c.lado(i,c.r.choice((-1,1))*(P.W[i]+c.r.uniform(dmin,dmax))); d,j=P.arvore.query((x,z)); y=c.y(x,z)
        if d<P.W[j]+dmin or y<ymin or (teste and not teste(x,z)) or not livre(c,dict(p=(x,0,z)),1.8): continue
        c.add('pinheiro',x,y-.2,z,c.r.uniform(0,360),(1,c.r.uniform(*e),1),1); f+=1
def grutagelo():
    """GRUTA DE GELO: o traçado dos Açores, agora dentro da montanha: túneis de gelo, salões com colunas, cristais roxos e o Dragão Azul ao fundo"""
    c=copia('ITM_Descida','ITM_GrutaGelo','evereste_ab',dict(ceu='noite',camadas=['neve','gelo','gelo','gelo'],camadasTam=[0,0,0,0],muro='granito',muroCor='9ad0ec',estrada='k5_estrada_gelo',sol='8ac8ff',solInt=.75,solAlt=62,solRumo=-60,ceuTopo='061830',ceuChao='1a4a68',ambiente='5a88ac',nevoeiroCor='1c4a6c',nevIni=50,nevFim=430,ceuExposicao=.8),sem=('ceuHdri',))
    fica=('moeda','poste','malha','tnt','bola_gigante','bomba','esmagador','comboio','chevron','arco','caixa','rampa','mar','mar_verde'); c.m.objs[:]=[o for o in c.m.objs if o['t'].split(':')[0] in fica]
    P=c.P; F=c.fim; c.oc=[]; tun=((.05,.17),(.24,.36),(.45,.56),(.64,.74),(.82,.90)); K=1.06
    for a,b in tun:
        for i in range(int(a*F),int(b*F),3): p=P.P[i]; c.kr('gg_aro',p[0],p[1]-.6,p[2],P.yaw[i]+(180 if i%2 else 0),K,0,True)
        for i in range(int(a*F),int(b*F),16): c.luz(i,0,7,30,1.7,'5ad0ff' if (i//16)%3 else 'b07aff')
        for i in range(int(a*F)-4,int(b*F)+4,2): x,z=P.P[i%P.N,0],P.P[i%P.N,2]; c.oc.append(((x,z),18,[(x-15,z-15),(x+15,z-15),(x+15,z+15),(x-15,z+15)]))
    fora=lambda i:not any(a*F-6<i<b*F+6 for a,b in tun)
    for i in range(20,F-10,11):   # salões: colunas e teto de estalactites
        if not fora(i): continue
        for l in(-1,1):
            x,z=c.lado(i,l*(P.W[i]+c.r.uniform(9,24))); c.por('gg_coluna',x,z,c.r.uniform(0,360),c.r.uniform(1.0,1.9),1,folga=5,dy=-1) if c.r.random()<.7 else 0
        if (i//11)%2==0: p=P.ponto(i,c.r.uniform(-14,14)); c.kr('gg_teto',p[0],p[1]+c.r.uniform(30,40),p[2],c.r.uniform(0,360),c.r.uniform(1.2,2.0),0,True)
        c.luz(i,c.r.choice((-1,1))*9,8,38,1.5,'6ad8ff')
    c.enche(['lg_cristal'],150,3,34,(.8,2.4),0,dy=-.3,incl=2.4); c.enche(['ev_seracs'],70,6,44,(1,2.2),1,dy=-.8,incl=2.2); c.enche(['nv_bola'],24,4,20,(.5,1.3),1,dy=-.4)
    f=0   # os cristais roxos vão aumentando até ao fundo
    for _ in range(3000):
        if f>=130: break
        i=int(F*c.r.random()**.55); 
        if i<F*.3: continue
        x,z=c.lado(i,c.r.choice((-1,1))*(P.W[i]+c.r.uniform(2.6,22))); f+=bool(c.por('gg_cristais',x,z,c.r.uniform(0,360),c.r.uniform(.6,1.2+1.4*i/F),0,folga=2.4,dy=-.4))
    for i in range(int(F*.4),F,30): c.luz(i,c.r.choice((-1,1))*8,3,26,1.6,'b04aff')
    for fr in(.60,.78,.965):
        for k in range(40):
            i=int(F*fr)+k; l=1 if k%2 else -1; x,z=c.lado(i,l*(P.W[i]+13)); 
            if fora(i) and c.por('gg_dragao',x,z,P.yaw[i]+(-90 if l>0 else 90),1.35 if fr>.9 else 1.0,1,folga=2.4,dy=-.5): print('dragão',i); break
    c.gravar()
def lagogelado():
    """LAGO GELADO à noite: a pista é o próprio lago; aldeia de pesca, navio preso no gelo, patinadores, aurora boreal"""
    pts=[(-150,-120,.35,8.6),(60,-132,.35,9,34),(150,-90,.35,8.4,34),(120,-30,.35,8,24),(40,-20,.35,8.2,26),(30,40,.35,8,22),(110,60,.35,8,26),(176,20,1.6,7.6,20),(214,70,5,7.4,24),(180,138,7,7.4,26),(90,150,4,7.6,26),(30,112,1,8,24),(-50,130,.35,8.4,30),(-70,60,.35,8,24),(-150,80,.35,8,28),(-206,20,3,7.6,26),(-196,-50,2,7.8,26),(-110,-40,.35,8,24),(-100,-86,.35,8,20),(-196,-100,.35,8,16)]
    pts=pts[:18]+[(-104,-78,.35,8,18),(-196,-96,.35,8.2,18)] if False else pts[:17]+[(-206,-104,.35,8.4,22)]
    lago=lambda X,Z:np.hypot((X+4)/196,(Z-4)/150)+.07*np.sin(np.arctan2(Z,X)*3+1)+.045*np.sin(np.arctan2(Z,X)*7)
    def base(X,Z): q=lago(X,Z); return np.where(q<1,0,0)+np.clip((q-1)/.55,0,1)**1.25*26+np.clip(q-1.1,0,2)*18+3*ruido2(X,Z,46,3)*np.clip((q-1)/.2,0,1)
    def cam(t):
        q=lago(t.X,t.Z); inc,C_=gelo_cam(t); k=t.d-t.w; g=np.clip((1.0-q)/.03,0,1); C_[...,2]=np.clip((inc-.62)*4,0,1)*(1-g); C_[...,1]=g; C_[...,0]=1-C_[...,1]-C_[...,2]; return C_
    ex=dict(ceu='neve',camadas=['neve','gelo','rk_rocha','neve'],camadasTam=[0,14,0,0],estrada='k5_estrada_gelo',muro='granito',muroCor='c8e8fa',sol='9ab8ff',solInt=1.15,solAlt=40,solRumo=-40,ambiente='5a74a4',nevoeiroCor='1c3458',nevIni=150,nevFim=900,ceuTopo='0a1438',ceuChao='2a5a80',ceuExposicao=.9,curvas=1)
    c=novo('ITM_LagoGelado','natal',poli(pts,24),41,ex,base,cam,margem=140); P=c.P; c.oc=[]; noL=lambda x,z:lago(x,z)<.97; terra=lambda x,z:lago(x,z)>1.04
    for x,z,r,e in((-20,-72,65,1.5),(-20,88,-50,1.0)): print('navio',c.por('lg_barco',x,z,r,e,1,folga=3,y=.1))
    # aldeia de pesca na margem norte e cabanas em cima do gelo
    for l in(1,-1): c.rua(['lp_cabana%d'%i for i in range(4)],l,int(P.N*.40),int(P.N*.60),recuo=5,gap=3,folga=2.6,prob=.8)
    f=0
    for _ in range(1500):
        if f>=26: break
        i=c.r.randrange(P.N); x,z=c.lado(i,c.r.choice((-1,1))*(P.W[i]+c.r.uniform(3,22))); f+=bool(noL(x,z) and c.por('lg_cabana',x,z,c.r.uniform(0,360),c.r.uniform(1.1,1.5),1,folga=2.6,y=-.02))
    berma(c,['lg_patinadores','gt_pe0','gt_pe1','gt_pe2'],22,3,14,1.6,(1,1.1),0,teste=noL); berma(c,['lg_crista'],34,2.6,24,1.6,(.8,1.6),1,2,teste=noL,dy=-.1); berma(c,['lg_cristal'],44,3.4,40,1.4,(.6,1.7),1,teste=noL,dy=-.3); berma(c,['lp_boneco'],10,2.4,8,1.2,(.9,1.3),1,1)
    c.enche(['ev_seracs'],26,8,60,(.9,1.8),dy=-.8,incl=2); c.enche(['nv_bola'],22,4,30,(.5,1.1),dy=-.4); c.enche(['ac_rocha'],30,6,60,(.7,1.8),incl=2.4,dy=-.5)
    pinhal(c,520,5,110,teste=terra); 
    for x,z in((-96,-14),(84,8),(-10,34),(-120,120)): c.por('ba_fogueira',x,z,0,1.3,0,folga=2,y=.02) and (c.m.add('g_fogo',(x,.4,z),0,(1.2,2,1.2),33524266),c.m.add('g_luz',(x,2.4,z),0,(24,2.4,1),0xff9a4a))
    for i in range(0,P.N,20): c.luz(i,0,8,30,1.0,('6affc8','8ab0ff')[(i//20)%2])
    jogo(c,dirigivel=False,candeeiros=0,rampas=((.12,5),(.68,5))); obst(c,(('bola',.22),('esm',.34),('com',.52),('bomba',.77),('bola',.9),('poste',.29,2.6),('poste',.31,-2.6),('poste',.84,2.4))); c.gravar()
def degelo():
    """O DEGELO: a Lapónia a derreter; rios de água, placas a boiar, casas a afundar-se e a lava do Magma a rebentar por baixo"""
    pts=[(-160,-130,6,8.2),(20,-136,5,8.4,26),(80,-90,3,7.8,22),(170,-100,5,7.8,26),(206,-30,9,7.6,24),(150,10,13,7.6,22),(180,80,17,7.6,24),(130,150,14,8,28),(30,140,9,7.8,24),(10,80,5,7.6,20),(60,30,3,7.6,20),(20,-30,2.6,7.6,20),(-50,-30,3,7.8,20),(-60,50,5,7.6,22),(-40,120,9,7.6,24),(-120,150,13,7.8,26),(-190,100,12,7.8,26),(-150,30,8,7.6,20),(-210,-20,6,7.8,24),(-206,-104,6,8,24)]
    rio=lambda X,Z:np.abs(Z*.62-X*.5+18*np.sin(X/40.)+6)
    def base(X,Z):
        r=np.hypot(X,Z); q=rio(X,Z); h=5+5*ruido2(X,Z,70,4)+34*np.clip((r-225)/120,0,1)**1.2+np.clip((Z+20)/170,0,1)*7; k=np.clip((q-11)/12,0,1); return h*k-5*(1-k)
    def cam(t):
        inc,C_=gelo_cam(t); k=t.d-t.w; q=np.abs(ruido2(t.X,t.Z,40,3)-.5); L=np.clip((.026-q)/.010,0,1)*np.clip((k-3)/2,0,1)*(t.H>.8); A_=np.clip((.075-q)/.03,0,1)*np.clip((k-1)/2,0,1)*(1-L); b=np.clip(1-(k-1)/2.5,0,1)*(1-L); C_[...,3]=L; C_[...,2]=np.maximum(A_,b)*(1-L); C_[...,1]=np.clip((ruido2(t.X,t.Z,24,2)-.62)*6,0,1)*(1-L-C_[...,2]); C_[...,0]=np.clip(1-C_[...,1:].sum(-1),0,1); c_lava[0]=(t,L); return C_
    c_lava=[None]
    ex=dict(ceu='tarde',agua=0.0,camadas=['neve','gelo','k5_cinza','lava'],estrada='k5_estrada_degelo',muro='tabuas',sol='ffd0a0',solInt=2.1,solAlt=22,solRumo=120,ambiente='9aa0b4',nevoeiroCor='d8c0b4',nevIni=140,nevFim=820,ceuTopo='4a6aa8',ceuChao='ffc8a0',ceuExposicao=1.0,curvas=1)
    c=novo('ITM_Degelo','natal',poli(pts,22),42,ex,base,cam,margem=135,sem_aterro=()); P=c.P; c.oc=[]; c.agua=.3; c.m.add('mar',(0,0,0),0,(860,1,860)); t,L=c_lava[0]; n=t.res
    lava=lambda x,z:L[min(n-1,max(0,int((z-t.z0)/t.tam*(n-1)))),min(n-1,max(0,int((x-t.x0)/t.tam*(n-1))))]>.5
    print('géiseres',len(berma(c,['dg_geiser'],18,5,26,2.4,(.8,1.5),1,incl=.35,ymin=1)))
    for o in [o for o in c.m.objs if o['t']=='g_kr:dg_geiser'][:18]: c.m.add('g_luz',(o['p'][0],o['p'][1]+3,o['p'][2]),0,(24,2.6,1),0xff7a2a)
    berma(c,['dg_cabana'],15,4,34,2.4,(.9,1.15),1,1,ymin=.6,incl=.45,dy=.1); berma(c,['lp_cabana0','lp_cabana2'],8,6,30,2.4,(1,1),1,1,ymin=2,incl=.3); berma(c,['dg_boneco'],16,2,10,1.2,(.9,1.4),0,1,ymin=.8); 
    f=0
    for _ in range(4000):   # placas a boiar no rio
        if f>=60: break
        x,z=c.r.uniform(-240,240),c.r.uniform(-190,200)
        if c.y(x,z)<-1.2 and P.dist_pista(x,z)[0]>12 and rio(x,z)<16: c.kr('dg_placa',x,-.35,z,c.r.uniform(0,360),c.r.uniform(.8,1.9),0,True); f+=1
    print('placas',f); c.enche(['ev_seracs'],44,4,60,(.8,1.8),dy=-.7,incl=2,ymin=1); c.enche(['dm_rocha'],40,3,50,(.6,1.8),dy=-.4,incl=1.6,ymin=.6); berma(c,['dm_osso','de_tronco'],10,3,18,1.4,(1,1.3),1,ymin=.8); c.enche(['dm_arvore'],50,4,60,(.8,1.6),0,incl=1,ymin=1)
    for _ in range(500):
        x,z=c.lado(c.r.randrange(P.N),c.r.choice((-1,1))*c.r.uniform(12,40)); d_,i_=P.arvore.query((x,z))
        if lava(x,z) and d_>P.W[i_]+3 and sum(o['t']=='g_fogo' for o in c.m.objs)<40: h=c.r.uniform(1.2,3); c.m.add('g_fogo',(x,c.y(x,z)-.1,z),0,(h*.6,h,h*.6),33524266)
    pinhal(c,260,5,100,ymin=1.2)
    for i in range(0,P.N,26): c.luz(i,0,7,28,1.0,'ffa86a')
    jogo(c,dirigivel=False,rampas=((.17,5),(.58,5))); obst(c,(('bola',.1),('bomba',.27),('esm',.42),('com',.66),('bomba',.75,.4),('bola',.88),('poste',.36,2.6),('poste',.38,-2.6))); c.gravar()
def aeroporto():
    """AEROPORTO: descola-se na pista 01-19, táxi entre aviões, volta por dentro da aerogare (check-in, tapetes) e pela zona de carga. O céu está estranho."""
    pts=[(-250,-130,0,10),(190,-130,0,10,26),(232,-90,0,8.4,24),(190,-52,0,8,22),(60,-52,0,8,18),(50,-14,0,7.8,18),(150,2,0,7.6,18),(150,70,0,7.4,18),(110,86,0,7.2,16),(-70,86,0,7.2,18),(-86,130,0,7.4,20),(-180,130,0,7.8,24),(-196,60,0,7.6,20),(-130,34,0,7.6,18),(-124,-20,0,7.6,18),(-20,-22,0,7.6,18),(-30,-62,0,7.6,18),(-180,-62,0,7.8,20),(-256,-20,0,7.8,24),(-290,-76,0,8.4,26)]
    pista=lambda X,Z:(np.abs(Z+130)<24)&(X>-300)&(X<262)
    def base(X,Z): r=np.maximum(np.abs(X+20)-330,np.abs(Z)-215); return np.clip(r/80,0,1)**1.4*16
    def cam(t):
        C_=np.zeros(t.H.shape+(4,)); k=t.d-t.w; A_=pista(t.X,t.Z); pl=(t.Z>-80)&(t.Z<64)&(np.abs(t.X)<212)|(k<9); pl&=~A_; te=(t.Z>=64)&(t.Z<110)&(np.abs(t.X-20)<112); C_[...,1]=A_; C_[...,3]=pl&~te; C_[...,2]=te&~A_; C_[...,0]=np.clip(1-C_[...,1:].sum(-1),0,1); return C_
    ex=dict(ceu='tarde',camadas=['relva','rk_asfalto','rk_ladrilho','rk_betao'],estrada='k5_estrada_pista',muro='barreira',estradaInterior='k5_vinil',sol='ffe6b8',solInt=1.9,solAlt=26,solRumo=-120,ambiente='98a4b0',nevoeiroCor='c0c4c0',nevIni=200,nevFim=950,ceuTopo='4a6a88',ceuChao='e0d0b0',ceuExposicao=1.0,curvas=1)
    c=novo('ITM_Aeroporto','comercio',poli(pts,20),43,ex,base,cam,margem=140,faixa=6); P=c.P; c.oc=[]; kf=lambda x,z:int(P.arvore.query((x,z))[1]); F=lambda n,x,y,z,ry=0,e=1,col=0:c.kr(n,x,y,z,ry,e,col,True)
    def lote(n,x,z,ry=0,e=1,col=1,folga=1.6):
        for k in range(14):
            a=k*2.4; q=k*1.4
            if c.por(n,x+q*math.cos(a),z+q*math.sin(a),ry,e,col,folga=folga,y=0): return True
        print('sem lugar',n,x,z)
    # marcas da pista: zebras das cabeceiras e aproximação
    for x0 in(-272,214):
        for k in range(12): z=-130+(k-5.5)*3.7; c.m.g('caixa',x0,.03,z,15,.05,1.7,'f4f6f8',0) if abs(z+130)>11 else 0
    for x in range(-240,210,34):
        for l in(-1,1): c.m.g('caixa',x,.03,-130+l*17,14,.05,1.3,'f4f6f8',0); c.m.g('esf',x+12,.25,-130+l*22.6,.5,.5,.5,'ffe6a0',0,BRILHA)
    # AEROGARE: a pista entra pela ponta nascente, 180 m por dentro, e sai a poente
    a,b=sorted((kf(100,86),kf(-62,86))); 
    for i in range(a,b,4): p=P.P[i]; F('ae_sala',p[0],0,p[2],P.yaw[i])
    for i in range(a-2,b+3): P.flags[i]|=INTERIOR
    zona(c,-68,69,106,103)
    for j,i in enumerate(range(a+3,b-2,6)):
        for s in(-1,1):
            q=P.ponto(i,s*(P.W[i]+3.4)); n=(('ae_balcao','ae_bancos','ae_tapete','ae_bancos') if s>0 else('ae_bancos','ae_tapete','ae_balcao','ae_bancos'))[j%4]; F(n,q[0],0,q[2],P.yaw[i]+(-90 if s>0 else 90),1 if n!='ae_tapete' else .62)
            q=P.ponto(i+3,s*(P.W[i]+c.r.uniform(1.8,3))); F(c.r.choice(['gt_pe0','gt_pe1','gt_pe2']),q[0],0,q[2],c.r.uniform(0,360))
        if j%4==1: p=P.P[i]; F('ae_painel',p[0],5.6,p[2],P.yaw[i]+180)
        if j%3==0: c.luz(i,0,6.4,24,1.6,'fff4e0')
    for x in(-44,6,56): F('ae_terminal',x+14,0,122,0,1.0,1); zona(c,x-12,100,x+40,138)
    lote('ae_torre',132,112,180); 
    # aviões nas mangas e a rolar
    for x,z,r,m_ in((-60,46,0,1),(-14,48,0,1),(34,44,0,1),(84,46,0,1)): 
        if lote('ae_aviao',x,z,r,.92,1): lote('ae_escada',x+7,z+14,200,1,1,1); lote('ae_bagagem',x-9,z-6,r+90,1,1,1)
    for x,z,r in((104,-26,90),(6,-86,90),(-90,-92,84),(-160,4,20),(196,30,200),(-250,60,140),(-150,86,90)): lote('ae_aviao',x,z,r,.95,1)
    for x,z,r in((-236,152,180),(-286,130,180),(226,120,180)): lote('ae_hangar',x,z,r,1.05)
    F('ae_aviao',60,58,-250,82,1.15); F('ae_aviao',-230,30,-190,75,1.0)
    for x in range(-280,250,40): c.por('ae_manga_vento' if x%80 else c.r.choice(['ae_placa0','ae_placa1','ae_placa2']),x,-158,0,1.2,0,folga=1,y=0)
    berma(c,['ae_placa0','ae_placa1','ae_placa2'],22,2,5,1.2,(1,1.2),0,1); berma(c,['ae_tanque','ae_bagagem','ae_escada'],34,3,18,1.8,(1,1.1),1,2); berma(c,['me_contentor','wb_palete','wb_caixa_longa'],40,3,22,1.6,(1,1.2),1,2,teste=lambda x,z:x<-120)
    for i in range(6): lote('me_contentor',-214+i*7,96,90,1.1)
    berma(c,['gt_pe0','gt_pe1','gt_pe2'],26,2,9,1.4,(1,1),0,1); c.enche(['av_rua0','av_rua1','av_rua2'],60,20,90,(.9,1.3),0,area=(-330,140,330,260)); c.enche(['sp_predio1','sp_predio5','g_armazem','sp_predio6'],46,60,190,(.8,1.1),1,alinha=True)
    for i in range(0,P.N,22): 
        if not P.flags[i]&64: c.luz(i,0,9,30,.7,'ffe8c0')
    jogo(c,dirigivel=False,candeeiros=20,rampas=((.05,6),(.86,5))); obst(c,(('com',.13),('bola',.24),('bomba',.31),('esm',.67),('com',.75,.4),('bola',.93),('poste',.37,2.4),('poste',.72,-2.4))); c.gravar()
def sambodromo():
    """SAMBÓDROMO: 340 m de avenida entre arquibancadas cheias, o arco da apoteose, e a volta pelos barracões e pelo morro"""
    pts=[(-190,-60,0,9.2),(170,-60,0,9.2,24),(216,-24,0,8.4,22),(200,40,1,7.6,20),(130,52,3,7.4,18),(124,110,8,7.4,18),(190,140,11,7.4,22),(150,200,12,7.6,24),(40,190,10,7.6,22),(20,130,7,7.4,18),(-40,110,5,7.4,18),(-60,170,6,7.4,20),(-150,180,5,7.6,24),(-190,110,3,7.6,20),(-130,60,1,7.6,18),(-140,16,0,7.6,16),(-226,8,0,8,20),(-240,-50,0,8.4,20)]
    def base(X,Z): return np.clip((Z-30)/150,0,1.4)*9+2.5*ruido2(X,Z,60,3)*np.clip((Z-40)/40,0,1)+np.clip((Z-215)/90,0,1)**1.2*60
    def cam(t): C_=np.zeros(t.H.shape+(4,)); k=t.d-t.w; b=(t.Z<20)|(k<6); C_[...,1]=b; C_[...,0]=~b; return C_
    ex=dict(ceu='noite',camadas=['relva','rk_calcada','rk_terra','rk_betao'],estrada='k5_estrada_samba',muro='barreira',sol='b0b8ff',solInt=.9,solAlt=42,solRumo=-60,ambiente='7a6a9a',nevoeiroCor='2a2050',nevIni=160,nevFim=800,ceuTopo='141a50',ceuChao='9a4a90',ceuExposicao=.9,curvas=1)
    c=novo('ITM_Sambodromo','saopaulo_ab' if False else 'comercio',poli(pts,18),44,ex,base,cam,margem=130); P=c.P; c.oc=[]; F=lambda n,x,y,z,ry=0,e=1,col=0:c.kr(n,x,y,z,ry,e,col,True)
    for k,x in enumerate(range(-176,160,17)):
        for z,ry in((-60-13.4,0),(-60+13.4,180)): n='sb_camarote' if k%4==(1 if ry else 3) else 'sb_bancada'; print('avenida',n,x) if not c.por(n,x,z,ry,1,1,folga=2.4,y=0) else 0
    for k,x in enumerate(range(-168,170,42)): 
        for z in(-60-25,-60+25): c.por('sb_refletor',x,z,0 if z<-60 else 180,1.15,1,folga=2,y=0)
    for f_,x in enumerate((-100,-10,80)): i=int(P.arvore.query((x,-60))[1]); F('sb_portico',P.P[i,0],0,P.P[i,2],P.yaw[i]+180,1.0,2)
    i=int(P.arvore.query((168,-60))[1]); F('sb_apoteose',P.P[i,0]-2,0,P.P[i,2],P.yaw[i]+180,1.05,2)
    # carros alegóricos à espera, passistas e baterias
    for x,z,r,n in((-206,-94,90,0),(-226,-120,60,1),(216,-84,-90,2),(246,-50,-120,0),(236,24,-150,1),(-176,40,150,2),(-262,-16,100,1),(160,8,200,0)): 
        for k in range(16):
            if c.por('sb_carro%d'%n,x+k*1.6*math.cos(k*2.4),z+k*1.6*math.sin(k*2.4),r,1.15,1,folga=2,y=None): break
        else: print('carro sem lugar',x,z)
    berma(c,['sb_passistas','sb_bateria','sb_passistas'],40,2.2,8,1.6,(1,1.15),0,1); berma(c,['gt_pe0','gt_pe1','gt_pe2'],34,2,8,1.4,(1,1),0,1)
    # praça da dispersão: tendas, bancas e gente à volta dos carros alegóricos
    praca=lambda x,z:x>150 and z<60 or x<-190; berma(c,['sp_barraca','fv_birosca','br_bandeira','sp_banca'],46,3,30,2.0,(1,1.1),1,1,teste=praca); berma(c,['av_rua1','av_ipe_am0'],22,6,40,2.0,(.9,1.2),0,teste=praca); berma(c,['sb_refletor'],7,5,20,2,(1,1),1,1,teste=praca)
    # barracões e o morro
    for l in(1,-1): c.rua(['g_armazem','sp_loja0','sp_loja2','sp_loja4','fv_birosca'],l,int(P.N*.30),int(P.N*.97),recuo=4,gap=.8,folga=2.4,prob=.85); c.rua(['fv_casa_tijolo','fv_casa_laje','fv_casa_escada'],l,int(P.N*.30),int(P.N*.85),recuo=15,gap=.6,folga=2.6,prob=.95)
    c.enche(['fv_casa_tijolo','fv_casa_laje','fv_casa_escada'],240,16,130,(1,1.2),1,alinha=True,area=(-260,70,260,330),incl=.9); c.enche(['br_bandeira','sp_barraca'],26,1.8,8,(1,1),1,alinha=True); c.enche(['sp_predio0n','sp_predio2n','sp_predio5n','sp_predio6n'],44,34,130,(.8,1.2),1,alinha=True,area=(-300,-200,320,-84))
    F('br_morro1',-120,0,370,20,1.2); F('br_morro2',170,0,380,120,1.2); F('g_cristo',-110,84,372,180,1.0)
    for i in range(4,P.N,14):   # bandeirolas nas ruas de trás
        if P.P[i,2]<30: continue
        a=P.ponto(i,-(P.W[i]+2.6),7.4);b=P.ponto(i,P.W[i]+2.6,7.4)
        for t in np.linspace(.04,.96,13): c.m.g('caixa',a[0]+(b[0]-a[0])*t,a[1]-3.4*t*(1-t)-.5,a[2]+(b[2]-a[2])*t,.7,.75,.05,('e63946','ffd23f','2f9a4a','2a6fdb','ff8ad0')[int(t*40)%5],P.yaw[i])
    for i in range(0,P.N,13): c.luz(i,0,9,30,1.5,('ffe0a0','ff8ac8','8affd0','ffd06a')[(i//13)%4])
    jogo(c,candeeiros=0,rampas=((.4,5),(.72,5))); obst(c,(('com',.14),('bola',.27),('esm',.45),('bomba',.58),('com',.66,.4),('bola',.83),('poste',.52,2.4),('poste',.78,-2.4))); c.gravar()
def portoseguro():
    """PORTO SEGURO: a parte calma da base; quem já foi libertado está cá à espera, há horta, mercado e dormitório, e pelas janelas vê-se a guerra"""
    pts=[(-150,-100,0,8),(90,-100,0,8,30),(150,-60,0,7.6,28),(150,30,3,7.4,26),(96,60,6,7.4,20),(100,120,8,7.6,24),(20,140,8,7.6,24),(-6,80,6,7.4,20),(-60,70,4,7.4,18),(-70,130,6,7.4,22),(-150,140,5,7.6,24),(-176,60,2,7.6,24),(-110,20,0,7.4,18),(-30,14,0,7.4,18),(-24,-40,0,7.4,18),(-110,-46,0,7.4,18),(-196,-50,0,7.8,20)]
    base=lambda X,Z:np.where(np.maximum(np.abs(X+10)-205,np.abs(Z-20)-165)<0,0,-60)+np.clip((Z+10)/150,0,1)*4*(np.maximum(np.abs(X+10)-205,np.abs(Z-20)-165)<0)
    def cam(t): C_=np.zeros(t.H.shape+(4,)); k=t.d-t.w; j=(ruido2(t.X,t.Z,50,2)>.5)&(k>4.5)&(t.H>-3); b=(k<=4.5); C_[...,0]=j; C_[...,2]=b; C_[...,1]=~j&~b&(t.H>-3); C_[...,3]=t.H<=-3; return C_
    ex=dict(ceu='espaco',camadas=['relva','k5_painelchao','rk_ladrilho','k5_lua'],camadasTam=[0,8,0,0],estrada='k5_estrada_espaco',muro='muro_neon',sol='fff0dc',solInt=1.7,solAlt=52,solRumo=30,ambiente='9aa4c4',nevoeiroCor='1a2248',nevIni=260,nevFim=1300,ceuTopo='05060f',ceuChao='1a2248',ceuExposicao=.8,curvas=1)
    c=novo('ITM_PortoSeguro','galactico',poli(pts,22),45,ex,base,cam,margem=110); P=c.P; c.oc=[]; F=lambda n,x,y,z,ry=0,e=1,col=0:c.kr(n,x,y,z,ry,e,col,True); r=c.r
    # paredes da base = janelas gigantes para a guerra
    X0,Z0,X1,Z1=-213,-143,193,183
    for k in range(25): x=X0+8+k*16.2; F('ps_janela',x,c.y(x,Z0+4)-.4,Z0,0,1.02,1); F('ps_janela',x,c.y(x,Z1-4)-.4,Z1,180,1.02,1)
    for k in range(20): z=Z0+8+k*16.2; F('ps_janela',X0,c.y(X0+4,z)-.4,z,90,1.02,1); F('ps_janela',X1,c.y(X1-4,z)-.4,z,-90,1.02,1)
    for i in range(6,P.N,8): p=P.P[i]; F('ps_teto',p[0],p[1]-.6,p[2],P.yaw[i],1.0) if (i//8)%3!=2 else 0
    for f in(.02,.5): i=int(P.N*f); p=P.P[i]; F('ps_faixa',p[0],p[1],p[2],P.yaw[i]+180,1.0,2)
    def lote(n,x,z,ry=0,e=1,col=1,folga=1.8):
        for k in range(16):
            a=k*2.4; q=k*1.5
            if c.por(n,x+q*math.cos(a),z+q*math.sin(a),ry,e,col,folga=folga): return x+q*math.cos(a),z+q*math.sin(a)
    # praça central com fonte e a malta que já foi libertada, a olhar para a pista
    for x,z,e in((-66,-14,1.5),(60,10,1.3),(-120,92,1.2),(50,100,1.0)): lote('ps_fonte',x,z,0,e)
    livres=[15,23,18,22,30,27,28,10,14,20,1,11,34,37,38,31,16,12]; n=0
    for _ in range(600):
        if n>=len(livres): break
        i=r.randrange(P.N); l=r.choice((-1,1)); x,z=c.lado(i,l*(P.W[i]+r.uniform(3,6))); d,j=P.arvore.query((x,z))
        if d<P.W[j]+2.6 or not c.cabe('gt_pe0',x,z,0,1.6,2.0): continue
        c.oc.append(c._u); c.m.add('gigante:%d'%livres[n],(x,c.y(x,z),z),math.degrees(math.atan2(P.P[j,0]-x,P.P[j,2]-z)),(2.3,1,1),0); n+=1
    print('libertados',n)
    berma(c,['ps_jardim'],40,3,20,1.6,(1,1.2),1,2); berma(c,['ps_banca'],30,2.4,7,1.6,(1,1.2),1,1); berma(c,['ps_capsulas'],18,5,18,1.8,(1,1.2),1,1); berma(c,['ps_sofa'],26,2.4,12,1.4,(1,1.1),1,1); berma(c,['gt_pe0','gt_pe1','gt_pe2'],36,2,8,1.3,(1,1.05),0,1)
    berma(c,['av_cerejeira0','av_cerejeira1','av_rua1','av_cerejeira2'],46,4,26,2.2,(.7,1.0),0); berma(c,['me_consola','wb_caixa','gm_aquario','gm_matrecos','gm_vaso'],26,2.4,14,1.4,(1,1.2),1,1)
    for _ in range(3000):
        x,z=r.uniform(X0+8,X1-8),r.uniform(Z0+8,Z1-8)
        if sum(o['t']=='g_kr:av_tufo' for o in c.m.objs)>=220: break
        d,j=P.arvore.query((x,z))
        if d>P.W[j]+3: c.por('av_tufo',x,z,r.uniform(0,360),r.uniform(.7,1.2),0,folga=1,ocupa=False)
    for x,z,n_,e in((250,-40,'g_nave_a',2),(270,90,'g_nave_c',2.4),(-280,20,'g_nave_b',2),(-20,-230,'g_nave_d',2.4),(110,-240,'g_nave_a',1.8),(-150,260,'g_nave_c',2.2),(60,270,'er_nave' if False else 'g_nave_b',2.4)): F(n_,x,r.uniform(24,60),z,r.uniform(0,360),e)
    for k in range(26): a=r.uniform(0,6.28); R_=r.uniform(270,420); c.m.g('caixa',R_*math.cos(a),r.uniform(16,110),R_*math.sin(a),r.uniform(12,34),.35,.35,('ff4a3a','5affa0','6ab8ff')[k%3],r.uniform(0,360),BRILHA)
    for i in range(0,P.N,18): c.luz(i,0,9,32,1.2,('fff0d8','a8d8ff')[(i//18)%2])
    jogo(c,dirigivel=False,candeeiros=0,rampas=((.3,5),)); obst(c,(('bola',.2),('com',.42),('esm',.63),('bola',.8),('poste',.55,2.4),('poste',.9,-2.4))); c.gravar()
if __name__=='__main__':
    for n in sys.argv[1].split(','): globals()[n]()
