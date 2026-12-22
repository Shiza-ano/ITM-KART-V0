"""Descidas A-B com o KIT 5.6. python3 mapas56b.py [nomes]   (22/12)"""
from mapa56 import *; from mapas56a import PT,SP,SPN,VILA,KEN,livre,arv
import ab_comum as AB
class M56(AB.MapaAB):
    """MapaAB só com pista, terreno, moedas e obstáculos: o cenário vem todo do kit"""
    def cenario_trocos(s): pass
def ajusta(ordens):
    L=AB.comprimento(AB.tartaruga(ordens)); k=AB.COMPRIMENTO/L; return [('r',o[1]*k) if o[0]=='r' else ('c',o[1],o[2]*k) for o in ordens]
def novo_ab(cena,tema,ordens,seed,ex,trocos,cam=None,parede=45.,canal=3.5,saltos=3,estilos=None,**k):
    ab=M56(cena,tema,ajusta(ordens),seed,ex,regresso_lado=0,trocos=trocos,canal=canal,parede=parede,incl_max=22.,saltos=saltos,camadas_fn=cam,**k); c=C(ab.m,seed); c.ab=ab; c.est=estilos or {}; return c
def fim_ab(c):
    n=len(c.m.objs); c.ab.corrida(tipo_bola=7,estilos=c.est); velho=('g_caixa','g_cil','g_cone','g_esf','g_pir','g_cilh'); c.m.objs=[o for i,o in enumerate(c.m.objs) if i<n or o['t'].split(':')[0] not in velho]; c.gravar()
def tubo(c,peca,f0,f1,luz=None,passo=3,dy=0):
    """aros de túnel de f0 a f1 (frações da descida)"""
    P=c.P; F=c.fim; i0,i1=int(f0*F),int(f1*F)
    for i in range(i0,i1,passo):
        p=P.P[i]; c.kr(peca,p[0],p[1]+dy,p[2],P.yaw[i]+(180 if (i//passo)%2 and peca not in('er_nave','es_corredor') else 0),1.0,0,True)
        if luz and (i-i0)%18==0: c.luz(i,0,7,30,2.0,luz[((i-i0)//18)%len(luz)])
    for j in range(max(0,i0-6),i1+6): 
        if j%2==0: c.oc.append(((P.P[j,0],P.P[j,2]),20,[(P.P[j,0]-17,P.P[j,2]-17),(P.P[j,0]+17,P.P[j,2]-17),(P.P[j,0]+17,P.P[j,2]+17),(P.P[j,0]-17,P.P[j,2]+17)]))
def arco(c,n,f,e=1.7,dy=-1.2):
    i=int(f*c.fim); p=c.P.P[i]; c.kr(n,p[0],p[1]+dy,p[2],c.P.yaw[i],e,2,True)
def muralha(c,f0,f1,n='er_ponte',e=.98):
    for i in range(int(f0*c.fim),int(f1*c.fim),6):
        for l in(1,-1): p=c.ab.lado(i,l*(c.P.W[i]+1.9)); c.kr(n,p[0],p[1]-.9,p[2],c.P.yaw[i]+(-90 if l>0 else 90),e,0,True)
def espectro():
    """QUEDA DO ESPECTRO: do alto do castelo, pela ponte do abismo, nave da catedral, cemitério, gruta de cristais e as mãos, até aos pés do Espectro"""
    velho=json.load(open(MAPAS+'ITM_EspectroAB.json')); ex=json.loads(velho['extra']) if isinstance(velho['extra'],str) else velho['extra']
    o=[('r',300),('c',-60,130),('r',140),('c',110,85),('r',260),('c',-120,75),('r',180),('c',60,130),('r',330),('c',90,80),('r',150),('c',-150,75),('r',240),('c',70,110),('r',300)]
    tr=[dict(tipo='ponte',f0=.09,f1=.17,fundo=80.,w=10.5),dict(tipo='fenda',f0=.24,f1=.33,w=11),dict(tipo='vale',f0=.40,f1=.52),dict(tipo='fenda',f0=.57,f1=.66,w=11),dict(tipo='ponte',f0=.72,f1=.80,fundo=70.,w=10.5)]
    def cam(t): k=t.d-t.w; C_=np.zeros(t.H.shape+(4,)); C_[...,2]=np.clip(1-(k-2)/3,0,1); n=np.clip(.42+ruido2(t.X,t.Z,60,4),0,1); C_[...,1]=n*(1-C_[...,2]); C_[...,0]=1-C_[...,1]-C_[...,2]; return C_
    ex.update(camadas=['k5_sombra','k5_sombra2','k5_pedra_esp','rocha_vulcanica'],camadasTam=[14,14,0,14],estrada='k5_estrada_espectro',muro='muro_neon'); ex.pop('estradaCor',None)
    c=novo_ab('ITM_EspectroAB','espectro_ab',o,6656,ex,tr,cam,parede=55.,saltos=4,salto_alt=11.,estilos=dict(poste=3,bomba=4,esmag=1,comboio=-1)); P=c.P; F=c.fim; T=c.ab.trocos
    c.m.objs+=[q for q in velho['objs'] if q['t']=='espectro_gigante'][:0]
    p=P.P[0]; c.kr('er_castelo',p[0],p[1]-6,p[2]-92,0,1.5,0,True); e=P.P[F]; f=P.F[F]; c.add('espectro_gigante',e[0]+f[0]*330,e[1]-70,e[2]+f[2]*330,P.yaw[F]+180,(1,230,1))
    tubo(c,'er_nave',T[1]['f0'],T[1]['f1'],('c46aff','ff6ae0')); tubo(c,'er_gruta',T[3]['f0'],T[3]['f1'],('8a6aff','e08aff'))
    for t in(T[0],T[4]):
        muralha(c,t['f0'],t['f1']); 
        for i in range(t['i0']+8,t['i1']-6,16): q=P.P[i]; c.kr('er_torre1',q[0],q[1]-52,q[2],P.yaw[i],2.0,0,True) if False else None
        for k in range(12): i=c.r.randrange(t['i0'],t['i1']); q=c.ab.lado(i,c.r.choice((-1,1))*c.r.uniform(45,120)); c.kr('er_ilha',q[0],q[1]+c.r.uniform(-40,18),q[2],c.r.uniform(0,360),c.r.uniform(.9,2.),0,True); q=c.ab.lado(i,c.r.choice((-1,1))*c.r.uniform(28,70)); c.kr('er_corrente',q[0],q[1]+46,q[2],0,1.8,0,True)
    for f_ in(.004,.2,.36,.54,.69,.83,.93): arco(c,'er_arco',f_,1.75)
    for f_ in(.38,.86,.96): i=int(f_*F); q=P.P[i]; c.kr('g_mao',q[0],q[1]+17,q[2],P.yaw[i]+180,2.2,0,True)
    a=int(.40*F),int(.52*F)
    for k in range(420):
        i=c.r.randrange(*a); q=c.ab.lado(i,c.r.choice((-1,1))*(P.W[i]+c.r.uniform(3,48))); c.por('er_lapide',q[0],q[2],P.yaw[i]+c.r.uniform(-20,20)+180,c.r.uniform(1.1,1.8),0,folga=2)
    c.enche(['er_estatua'],70,3,12,(1.2,1.9)); c.enche(['er_torre1','er_torre2'],90,8,70,(1,1.9),dy=-1.5,incl=1.5); c.enche(['er_arvore'],330,3.5,55,(1,2.3),0,incl=1.5); c.enche(['er_cristal'],260,3,60,(.8,2.4),0,incl=2,dy=-.5); c.enche(['er_lapide'],160,3,30,(1,1.7),0)
    for i in range(20,F,46): c.luz(i,0,9,34,1.6,('b45aff','ff5af0')[(i//46)%2]) if c.ab.em_troco(i,('fenda',)) is None else 0
    fim_ab(c)
def reentrada():
    """GALACTIC WAR · REENTRADA: sai do hangar da nave-mãe, atravessa o campo de destroços, a colónia bombardeada e aterra na base"""
    velho=json.load(open(MAPAS+'ITM_Reentrada.json')); ex=json.loads(velho['extra']) if isinstance(velho['extra'],str) else velho['extra']
    o=[('r',380),('c',80,120),('r',200),('c',-60,100),('r',140),('c',-100,80),('r',320),('c',130,80),('r',160),('c',-70,140),('r',280),('c',50,100),('r',120),('c',-90,85),('r',340)]
    tr=[dict(tipo='fenda',f0=.0,f1=.085,w=11,canal=2.,parede=8.),dict(tipo='ponte',f0=.2,f1=.27,fundo=70.,w=11),dict(tipo='vale',f0=.36,f1=.5),dict(tipo='fenda',f0=.6,f1=.68,w=11),dict(tipo='vale',f0=.85,f1=.98)]
    def cam(t): k=t.d-t.w; C_=np.zeros(t.H.shape+(4,)); C_[...,1]=np.clip(1-(k-2)/3,0,1); q=np.clip(.5+ruido2(t.X,t.Z,80,9),0,1)*(1-C_[...,1]); C_[...,3]=q; C_[...,0]=1-C_[...,1]-q; return C_
    ex.update(camadas=['k5_lua','k5_painelchao','k5_lua','k5_lua2'],camadasTam=[20,8,0,20],estrada='k5_estrada_espaco'); ex.pop('estradaCor',None)
    c=novo_ab('ITM_Reentrada','galactico_ab',o,7717,ex,tr,cam,parede=40.,estilos=dict(poste=2,bomba=3,esmag=2,comboio=1)); P=c.P; F=c.fim; T=c.ab.trocos; p=P.P[0]
    tubo(c,'es_corredor',.0,.08,('8ad8ff','ffffff')); tubo(c,'es_corredor',T[3]['f0'],T[3]['f1'],('ff8a5a','8ad8ff')); c.kr('g_nave_d',p[0],p[1]+44,p[2]+20,0,9,0,True); c.kr('es_planeta',900,520,1900,20,2.4,0,True)
    muralha(c,T[1]['f0'],T[1]['f1'],'er_ponte',0) if False else None
    for f_ in(.12,.33,.55,.8,.99): arco(c,'es_portao',f_,1.35,-.4)
    c.enche(['es_destroco'],110,4,40,(.8,1.9),incl=1.5); [c.kr('es_fogo',o_['p'][0]+c.r.uniform(-2,2),o_['p'][1]+.3,o_['p'][2]+c.r.uniform(-2,2),0,c.r.uniform(.9,1.9),0) for o_ in list(c.m.objs) if o_['t']=='g_kr:es_destroco' and P.dist_pista(o_['p'][0],o_['p'][2])[0]>18]
    for q in 'abcd': c.enche(['g_nave_%s'%q],7,6,60,(.8,1.6),dy=-.6,incl=1)
    a=lambda ns,n,f0,f1,*k,**z:zona(c,ns,n,f0,f1,*k,**z)
    a(['es_cupula','es_torre'],44,.34,.52,6,50,(.9,1.5)); a(['es_ruina'],26,.3,.6,7,50,(.9,1.4)); a(['es_hangar','es_cupula','es_torre'],40,.82,1.,6,50,(.9,1.3)); c.enche(['es_canhao'],50,4,24,(1,1.7)); c.enche(['es_cristal'],150,4,70,(.7,2.2),0,incl=2); c.enche(['es_rocha'],240,4,80,(.6,2.6),incl=2.5,dy=-.5); c.enche(['es_cratera'],50,16,80,(.8,1.6),0)
    for k in range(70): i=c.r.randrange(F); q=c.ab.lado(i,c.r.choice((-1,1))*c.r.uniform(10,160)); c.kr('g_nave_'+'abc'[k%3],q[0],q[1]+c.r.uniform(26,90),q[2],c.r.uniform(0,360),c.r.uniform(1.0,2.2),0,True)
    for i in range(20,F,60): c.luz(i,0,9,32,1.4,('58d8ff','ff7a4a')[(i//60)%2]) if c.ab.em_troco(i,('fenda',)) is None else 0
    fim_ab(c)
def zona(c,ns,n,f0,f1,dmin,dmax,e=(1,1),col=1,incl=1.,dy=0,alinha=True):
    f=0
    for _ in range(n*14):
        if f>=n: break
        i=c.r.randrange(int(f0*c.fim),int(f1*c.fim)); ld=c.r.choice((-1,1)); q=c.ab.lado(i,ld*(c.P.W[i]+c.r.uniform(dmin,dmax))) if hasattr(c,'ab') else c.P.ponto(i,ld*(c.P.W[i]+c.r.uniform(dmin,dmax))); y=c.y(q[0],q[2])
        if max(abs(c.y(q[0]+2,q[2])-y),abs(c.y(q[0],q[2]+2)-y))/2>incl: continue
        f+=c.por(c.r.choice(ns),q[0],q[2],c.P.yaw[i]+(-90 if ld>0 else 90) if alinha else c.r.uniform(0,360),c.r.uniform(*e),col,dy=dy,folga=2)
def autodestruicao():
    """BASE MECHA · AUTODESTRUIÇÃO: corredores em alarme, silos de mísseis, passadiço sobre o reator e a fuga cá fora com a base a cair"""
    velho=json.load(open(MAPAS+'ITM_Autodestruicao.json')); ex=json.loads(velho['extra']) if isinstance(velho['extra'],str) else velho['extra']
    o=[('r',260),('c',90,70),('r',180),('c',-90,70),('r',260),('c',-90,70),('r',150),('c',90,70),('r',300),('c',60,100),('r',140),('c',-120,85),('r',260),('c',90,75),('r',180),('c',-30,150),('r',260)]
    tr=[dict(tipo='fenda',f0=.0,f1=.10,w=11,canal=2.,parede=14.),dict(tipo='vale',f0=.11,f1=.2),dict(tipo='fenda',f0=.22,f1=.34,w=11,canal=3.),dict(tipo='ponte',f0=.38,f1=.46,fundo=60.,w=11),dict(tipo='fenda',f0=.52,f1=.62,w=11,canal=3.),dict(tipo='vale',f0=.66,f1=.8)]
    def cam(t): k=t.d-t.w; C_=np.zeros(t.H.shape+(4,)); C_[...,1]=np.clip(1-(k-14)/8,0,1); n=np.clip((ruido2(t.X,t.Z,60,3)-.5)*4,0,1)*(1-C_[...,1])*(k>20); C_[...,3]=n; C_[...,0]=1-C_[...,1]-n; return C_
    ex.update(camadas=['k5_cinza','k5_painelchao','metal_chao','lava'],camadasTam=[14,9,0,0],estrada='k5_estrada_mecha'); ex.pop('estradaCor',None)
    c=novo_ab('ITM_Autodestruicao','mecha_ab',o,8818,ex,tr,cam,parede=30.,estilos=dict(poste=2,bomba=3,esmag=2,comboio=1)); P=c.P; F=c.fim; T=c.ab.trocos
    for k in(0,2,4): tubo(c,'me_corredor',T[k]['f0'],T[k]['f1'],('ff3a2a','ffb05a'))
    p=P.P[0]; [c.kr('me_parede',p[0]+x,p[1]-4,p[2]-26,0,1.2,0,True) for x in(-28.6,0,28.6)]
    zona(c,['me_missil'],40,.1,.22,4,40,(1.4,2.4)); zona(c,['me_reator'],14,.34,.5,8,40,(1.3,2.0)); zona(c,['me_baia'],12,.1,.5,6,40,(1,1.3),2); zona(c,['g_mecha','g_robo'],24,.1,.98,5,30,(1.2,2.0)); zona(c,['me_reator'],10,.63,.98,10,50,(1,1.5))
    c.enche(['me_contentor'],150,3,34,(1,1.5),alinha=True,incl=1.4); c.enche(['me_consola'],40,3,10,(1.2,1.8),alinha=True); c.enche(['g_kuma'],34,3,16,(1,1.5)); c.enche(['es_ruina'],60,8,70,(1,1.8),incl=1.6,dy=-.4); c.enche(['es_destroco'],60,4,50,(.8,1.6),0,incl=2)
    c.enche(['es_fogo'],260,3,46,(.8,2.8),0,incl=2.5,dy=-.2); c.enche(['dm_rocha'],160,4,80,(.7,2.6),incl=2.5,dy=-.5)
    m=T[3]
    for i in range(m['i0'],m['i1'],6): 
        q=P.P[i]; c.kr('me_reator',q[0]+P.D[i,0]*c.r.choice((-46,46)),q[1]-48,q[2]+P.D[i,2]*46,0,3.2,0,True) if i%18==0 else 0
    e=P.P[F]; f=P.F[F]; r=P.D[F]; c.m.add('gigante:6',(e[0]+f[0]*70+r[0]*34,c.y(e[0]+f[0]*70+r[0]*34,e[2]+f[2]*70+r[2]*34)-2,e[2]+f[2]*70+r[2]*34),P.yaw[F]+190,(60,1,1),0)
    for i in range(20,F,54): c.luz(i,0,9,34,1.7,('ff4a2a','ffa04a')[(i//54)%2]) if c.ab.em_troco(i,('fenda',)) is None else 0
    fim_ab(c)
def riolava():
    """DINO vs MAGMA · RIO DE LAVA: da cratera do vulcão, ao lado do rio de lava, pelos tubos de lava e pela cidade em ruínas"""
    velho=json.load(open(MAPAS+'ITM_RioLava.json')); ex=json.loads(velho['extra']) if isinstance(velho['extra'],str) else velho['extra']
    o=[('r',220),('c',-70,110),('r',240),('c',130,80),('r',130),('c',-80,90),('r',160),('c',-90,85),('r',320),('c',60,150),('r',200),('c',110,80),('r',160),('c',-110,90),('r',260),('c',50,120),('r',240)]
    tr=[dict(tipo='vale',f0=.05,f1=.16),dict(tipo='fenda',f0=.2,f1=.29,w=11),dict(tipo='ponte',f0=.36,f1=.44,fundo=46.,w=11),dict(tipo='fenda',f0=.55,f1=.62,w=11),dict(tipo='vale',f0=.68,f1=.92)]
    def cam(t):
        k=t.d-t.w; C_=np.zeros(t.H.shape+(4,)); n=ruido2(t.X,t.Z,70,3); L=np.clip(1-np.abs(k-15-7*n)/5.5,0,1)**.5*(k>5.5); L=np.maximum(L,np.clip((ruido2(t.X,t.Z,50,8)-.9)*5,0,1)*(k>24)); C_[...,1]=L; C_[...,2]=np.clip(1-(k-2)/3,0,1)*(1-L); C_[...,3]=np.clip(.35+ruido2(t.X,t.Z,80,5),0,1)*(1-C_[...,1]-C_[...,2]); C_[...,0]=1-C_[...,1:].sum(-1); return C_
    ex.update(camadas=['k5_cinza','lava','rk_terra','rocha_vulcanica'],camadasTam=[14,0,0,14]); ex.pop('estradaCor',None)
    c=novo_ab('ITM_RioLava','batalha_ab',o,9919,ex,tr,cam,parede=50.,estilos=dict(poste=3,bomba=2,esmag=0,comboio=-1)); P=c.P; F=c.fim; T=c.ab.trocos; p=P.P[0]
    c.kr('dm_vulcao',p[0]-30,p[1]-26,p[2]-190,0,1.7,0,True); [tubo(c,'dm_gruta',T[k]['f0'],T[k]['f1'],('ff7a2a','ffb04a')) for k in(1,3)]; muralha(c,T[2]['f0'],T[2]['f1'],'er_ponte2') if os.path.exists(KR+'kr_er_ponte2.bytes') else None
    RU=['dm_ruina%d'%i for i in range(4)]; zona(c,RU,90,.64,1.,7,60,(1,1.6),dy=-.5); zona(c,RU,30,.0,.6,10,60,(1,1.5),dy=-.5); c.enche(['dm_osso'],12,8,50,(1.3,2.2)); c.enche(['dm_escudo'],20,4,14,(1.2,1.6)); c.enche(['dm_barricada'],44,3,9,(1.1,1.6),alinha=True); c.enche(['dm_ovo'],22,4,20,(1,1.6)); c.enche(['dm_arvore'],420,3.5,70,(1,2.2),0,incl=1.6); c.enche(['dm_rocha'],360,4,80,(.8,3.4),incl=2.6,dy=-.5); c.enche(['es_fogo'],160,3.5,40,(.7,2.2),0,incl=2)
    e=P.P[F]; f=P.F[F]; r=P.D[F]
    for id_,s,d,h in((5,-1,60,54),(13,1,95,64)): x,z=e[0]+f[0]*d+r[0]*36*s,e[2]+f[2]*d+r[2]*36*s; c.m.add('gigante:%d'%id_,(x,c.y(x,z)-2,z),P.yaw[F]+(180 if s>0 else 60),(h,1,1),0)
    for i in range(20,F,54): c.luz(i,0,9,34,1.6,'ff8a4a') if c.ab.em_troco(i,('fenda',)) is None else 0
    fim_ab(c)
JAB={'moeda','caixa','rampa','arco','chevron','bola_gigante','poste','tnt','bomba','esmagador','comboio','dirigivel','mar','mar_verde','candeeiro'}
def abre(n,seed,extra): c=C.abrir(n,JAB,seed,extra); c.ab=None; del c.ab; return c
def canyon():
    c=abre('ITM_CanyonAB',21,lambda o:o['t'] in('malha:vedacao','malha:arco_partida') or(KEN(o) and o['t'][5:8] not in('fw_','es_'))); P=c.P; F=c.fim; M_=['fw_mesa%d'%i for i in range(3)]
    for f in(.12,.3,.52,.74,.9): i=int(F*f); p=P.P[i]; c.kr('fw_arco',p[0],p[1]-1.5,p[2],P.yaw[i],2.0,2,True)
    for l in(1,-1): c.rua(['fw_saloon%d'%i for i in range(4)],l,F-190,F-14,recuo=6,gap=1.2,folga=4); c.rua(['fw_saloon%d'%i for i in range(4)],l,10,70,recuo=6,gap=1.2,folga=4)
    c.enche(M_,190,8,90,(1,2.6),dy=-2.5,incl=2.5); c.enche(['fw_mesa3'],24,60,170,(1.2,2.2),dy=-6,incl=9); c.enche(['fw_cacto'],330,3,46,(1,2),0,incl=.8); c.enche(['fw_agua'],8,6,26,(1.1,1.4)); c.enche(['dm_arvore2'],0,3,4); c.enche(['cy_torre_vigia'],8,6,22,(1.1,1.4)); c.gravar()
def descida():
    c=abre('ITM_Descida',22,lambda o:o['t'] in('malha:vedacao','malha:arco_partida','pinheiro') or(KEN(o) and o['t'][5:8]!='ac_')); P=c.P; F=c.fim; pn=[o for o in c.m.objs if o['t']=='pinheiro']; c.m.objs=[o for o in c.m.objs if o['t']!='pinheiro']
    for o in c.m.objs:   # a água nunca fica por cima da estrada
        if o['t'] in('mar','mar_verde') and o['p'][1]>1:
            a=math.radians(-o['r']); dx,dz=P.P[:,0]-o['p'][0],P.P[:,2]-o['p'][2]; u=dx*math.cos(a)+dz*math.sin(a)*1; v=-dx*math.sin(a)+dz*math.cos(a); u,v=dx*math.cos(math.radians(o['r']))-dz*math.sin(math.radians(o['r'])),dx*math.sin(math.radians(o['r']))+dz*math.cos(math.radians(o['r'])); k=(abs(u)<o['s'][0]/2+14)&(abs(v)<o['s'][2]/2+14)
            if k.any(): y=min(o['p'][1],P.P[k,1].min()-2.0-P.W[k].max()*math.tan(math.radians(abs(P.incl[k]).max()))); print('  água',o['t'],o['p'][1],'->',round(y,1)); o['p'][1]=round(float(y),3)
    c.enche(['ac_hortensia'],420,2.6,9,(1,1.6),0,alinha=True,incl=.9); c.enche(['ac_miradouro'],5,5,16,(1,1.2),alinha=True); c.enche(['ac_igreja'],2,8,40,alinha=True); zona(c,['pt_casa4','pt_casa9','pt_casa7'],34,.82,1.,6,50); zona(c,['ac_miradouro','ac_igreja'],3,.9,1.,8,40); c.enche(['ac_rocha'],150,5,60,(.6,2.2),incl=2.5,dy=-.5)
    c.m.objs+=[o for o in pn if livre(c,o,2)]; n=0
    for _ in range(9000):
        if n>=700: break
        i=c.r.randrange(F); x,z=c.lado(i,c.r.choice((-1,1))*(P.W[i]+c.r.uniform(6,90))); d,j=P.arvore.query((x,z)); y=c.y(x,z)
        if d<P.W[j]+5 or y<2 or not livre(c,dict(p=(x,0,z)),2): continue
        c.add('pinheiro',x,y-.2,z,c.r.uniform(0,360),(1,c.r.uniform(1,1.7),1)); n+=1
    c.gravar()
def evereste():
    c=abre('ITM_Evereste',23,lambda o:o['t'] in('malha:arco_partida','pinheiro') or o['t'].split(':')[0] in('g_monte','g_montneve','g_luz') or(KEN(o) and o['t'][5:8] not in('ev_','nv_'))); P=c.P; F=c.fim; pn=[o for o in c.m.objs if o['t']=='pinheiro']; c.m.objs=[o for o in c.m.objs if o['t']!='pinheiro']; c.oc=[]
    for f in(.03,.2,.38,.6,.81): i=int(F*f); p=P.P[i]; c.kr('ev_bandeiras',p[0],p[1],p[2],P.yaw[i],2.0,0,True)
    c.enche(['ev_seracs'],150,5,46,(.9,2.2),incl=2,dy=-.8); zona(c,['ev_tenda'],46,.0,.07,4,34,(1.2,1.7)); zona(c,['ev_tenda'],24,.45,.5,4,30,(1.2,1.7)); zona(c,['ev_tenda','lp_cabana1','lp_cabana2'],36,.9,1.,5,40,(1,1.4)); c.enche(['nv_bola'],60,4,30,(.5,1.6),dy=-.5); c.enche(['ev_pico'],20,90,260,(.6,1.3),incl=9,dy=-14); c.enche(['ac_rocha'],120,5,60,(.7,2.4),incl=2.5,dy=-.5); c.m.objs+=[o for o in pn if livre(c,o,2)]; c.gravar()
def porto():
    c=abre('ITM_PortoAB',24,lambda o:o['t'] in('se','torre_clerigos','mosteiro','malha:arco_partida','arvore','g_luz') or(KEN(o) and o['t'][5:8] not in('pt_','g_v','g_a'))); P=c.P; F=c.fim; ar=[o for o in c.m.objs if o['t']=='arvore']; c.m.objs=[o for o in c.m.objs if o['t']!='arvore']; c.agua=.5
    for o in c.m.objs:
        if o['t'] in('se','torre_clerigos','mosteiro'): x,z=o['p'][0],o['p'][2]; c.oc.append(((x,z),42,[(x-28,z-28),(x+28,z-28),(x+28,z+28),(x-28,z+28)]))
    for l in(1,-1): c.rua(PT,l,6,F-6,recuo=4.2,gap=.0,folga=2.6); c.rua(PT,l,6,F-6,recuo=20,gap=2,folga=4,prob=.55)
    c.enche(VILA+PT,90,34,110,alinha=True,ymin=1.5,incl=.8); c.enche(['g_armazem'],10,5,50,alinha=True,ymin=.8); 
    for o in [o for o in json.load(open(MAPAS+'ITM_PortoAB.json'))['objs'] if o['t']=='rabelo']: c.kr('pt_rabelo',o['p'][0],o['p'][1]-.25,o['p'][2],o['r'],1.1,0,True)
    c.m.objs+=[o for o in ar if livre(c,o,2.2)]; c.gravar()
def rio():
    d=json.load(open(MAPAS+'ITM_RioAB.json')); n=0
    for o in d['objs']:
        if o['t']=='cristo': o['t']='g_kr:g_cristo'; o['s']=[1.0,1,9]; o['c']=0; n+=1
    json.dump(d,open(MAPAS+'ITM_RioAB.json','w'),ensure_ascii=False); print('RioAB cristo',n)
def minhocao():
    c=C.abrir('ITM_Minhocao',set(),25,lambda o:not o['t'].startswith('g_predio') and not o['t'].startswith('g_kr:cd_') and o['t'][5:8]!='sp_'); P=c.P; F=c.fim; pr=['sp_predio0n','sp_predio2n','sp_predio3n','sp_predio5n']; import re
    d=json.load(open(MAPAS+'ITM_Minhocao.json')); 
    for l in(1,-1): c.rua(pr,l,4,F-4,recuo=9,gap=2,folga=7,prob=.96); c.rua(pr,l,4,F-4,recuo=36,gap=6,folga=9,prob=.5,e=1.35)
    c.gravar()
T=dict(espectro=espectro,reentrada=reentrada,autodestruicao=autodestruicao,riolava=riolava,canyon=canyon,descida=descida,evereste=evereste,porto=porto,rio=rio,minhocao=minhocao)
if __name__=='__main__': [T[n]() for n in(sys.argv[1:] or T)]
