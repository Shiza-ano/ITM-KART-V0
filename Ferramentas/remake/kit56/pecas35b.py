"""25/12: peças novas — gelo (lago, degelo, gruta), aeroporto, sambódromo e Porto Seguro."""
import sys
from k56 import *
from gente56 import pessoa
GL='c_a8dcf4'; GL2='c_6ab4e0'; GL3='c_d8f2ff'; NV='c_f2f7fc'
def lasca(m,mt,x,y,z,r,h,inc=0,rum=0,n=6,sem=0):
    """cristal/lasca de gelo facetada"""
    g=random.Random(sem); a0=g.uniform(0,6); P=[(math.cos(a0+k*math.tau/n)*r*g.uniform(.75,1.15),math.sin(a0+k*math.tau/n)*r*g.uniform(.75,1.15)) for k in range(n)]; hh=[h*g.uniform(.62,.86) for _ in range(n)]
    with m.em((x,y,z),rum,inc):
        for k in range(n): a,b=P[k],P[(k+1)%n]; m.quad(mt,(a[0],0,a[1]),(a[0]*.92,hh[k],a[1]*.92),(b[0]*.92,hh[(k+1)%n],b[1]*.92),(b[0],0,b[1])); m.tri(mt,[(a[0]*.92,hh[k],a[1]*.92),(0,h,0),(b[0]*.92,hh[(k+1)%n],b[1]*.92)])
@mod
def lg_cabana(m):
    """barracão de pesca no gelo, sobre patins, com chaminé, janela acesa e canas"""
    m.predio(3.6,2.7,3.0,lambda l,L:dict(mat='f_k5_tabuas@c8584a',vaos=[(L/2-.55,.05,1.1,2.1,'p','c_e8dcc0')] if l==0 else [(L/2-.5,1.05,1,.9,'a')],esp=.12,moldura='c_f0ece0',barras=(1,1)),(0,.35,0))
    m.telhado2('c_f2f7fc',3.6,3.0,1.1,(0,3.05,0),.4,'f_k5_tabuas@c8584a',esp=.28); [m.cx('f_k5_tabuas@7a5a3a',(s*1.5,.12,0),(.24,.26,4.4),b=.05) for s in(-1,1)]; m.cil('m_4a4e56',(.9,3.4,-.5),.15,1.5,8); m.cx('c_f2f7fc',(.9,4.9,-.5),(.4,.12,.4))
    for i,x in enumerate((-2.4,2.6)): m.torno('c_1a4a6a',[(0,.05),(.42,.05)],(x,0,1.6),16); m.toro(NV,(x,.06,1.6),.5,.13,16,6); m.tubo('c_8a5a2a',[(x+.8,.1,1.6),(x+.55,1.2,1.6),(x+.05,1.7,1.6)],.03,5); m.tubo('c_e8e8e8',[(x+.05,1.7,1.6),(x,.05,1.6)],.008,3); m.cx('c_3a6ac0',(x+.9,0,2.2),(.5,.42,.36),b=.05)
    m.cx('e_ffd08a',(0,2.75,1.72),(.22,.3,.16))
@mod
def lg_barco(m):
    """navio velho preso no gelo, tombado"""
    with m.em((0,-.6,0),0,0,13):
        S=[(-13,.5,3.6,7),(-11,3,1.2,6),(-6,4.2,.3,5.4),(3,4.2,.3,5.4),(9,2.8,1.0,6.4),(13.4,.2,3.8,8)]
        def f(u,v):
            z=-13+26.4*u; w=np.interp(z,[s[0] for s in S],[s[1] for s in S]); y0=np.interp(z,[s[0] for s in S],[s[2] for s in S]); y1=np.interp(z,[s[0] for s in S],[s[3] for s in S]); a=(v-.5)*math.pi; return (w*math.sin(a)*1.0,y1-(y1-y0)*max(0,math.cos(a))**.6,z)
        m.grelha('f_k5_tabuas@6a4a34',f,18,14); m.grelha('f_k5_tabuas@4a3426',lambda u,v:f(1-u,v),18,14); m.cx('f_k5_tabuas@8a6a4a',(0,4.9,-1),(7.4,.2,19)); m.cx('f_k5_tabuas@7a5238',(0,5.1,-8.4),(5.6,2.6,4.6),b=.1); m.cx(NV,(0,7.7,-8.4),(6,.35,5),b=.12); [m.cx('v_1c2a38',(x,6,-6.08),(.9,.9,.1)) for x in(-1.7,0,1.7)]
        for z,h in((5,17),(-3,20)): m.cil('f_k5_tabuas@5a4030',(0,5,z),.28,h,8,r2=.13); m.tubo('f_k5_tabuas@5a4030',[(-4.6,5+h*.62,z),(4.6,5+h*.66,z)],.14,6); m.tubo('c_d8ccb0',[(-4.2,5+h*.6,z+.1),(-1.5,5+h*.5,z+.7),(.6,5+h*.56,z+.3),(3.8,5+h*.63,z+.1)],.35,6); [m.tubo('c_2a2420',[(s*3.6,5.4,z-1.4),(0,5+h*.94,z)],.03,4) for s in(-1,1)]
        [m.cx(NV,(r_*3.7,5.0,z),(.8,.3,2.2),b=.1) for r_,z in((1,2),(-1,-3),(1,-5),(-1,6))]
    for k in range(20): a=k*math.tau/20; lasca(m,(GL,GL3,GL2)[k%3],math.cos(a)*5.4,-.2,math.sin(a)*14,1.1,2.2+1.1*math.sin(k*2.3),24,math.degrees(math.atan2(math.cos(a),math.sin(a))),5,k)
@mod
def lg_crista(m):
    """placas de gelo empurradas umas contra as outras"""
    r=m.r
    for k in range(11): m.cx((GL,GL3,GL2)[k%3],(r.uniform(-3.4,3.4),-.35,r.uniform(-.9,.9)),(r.uniform(1.4,2.8),.34,r.uniform(1.6,2.6)),ry=r.uniform(-25,25),rx=r.uniform(-62,-24)*r.choice((1,-1)),rz=r.uniform(-14,14),b=.05)
    m.cx(NV,(0,-.36,0),(8.0,.3,3.0),b=.14)
@mod
def lg_patinadores(m):

    for x,z,ry,c in((-1.3,0,40,'e04a3a'),(1.2,.6,-60,'2a7ad8'),(.1,-1.5,170,'f2b83a')): pessoa(m,x,z,ry,0,c); [m.cx('m_d8dee8',(x+s*.13,0,z),(.03,.09,.42),ry=ry) for s in(-1,1)]
    m.toro('c_c8e8f8',(0,.012,0),2.3,.025,30,4); m.toro('c_c8e8f8',(.4,.012,.3),1.4,.02,24,4)
@mod
def lg_cristal(m):
    [lasca(m,mt,x,-.3,z,r,h,i,q,6,k) for k,(mt,x,z,r,h,i,q) in enumerate((('c_8ad0f4',0,0,1.0,5.6,4,20),(GL3,1.1,.3,.7,3.9,18,70),(GL2,-1.0,.4,.75,3.6,20,-70),(GL,.3,-1.1,.6,2.9,22,170),('e_7ae4ff',-.3,1.0,.35,1.9,20,0)))]; m.cx(NV,(0,-.2,0),(3.6,.4,3.2),b=.18)
# ---------- O DEGELO
@mod
def dg_placa(m):
    """placa de neve partida, a boiar em água, com lama por baixo"""
    P=[(-4,-2.6),(-1,-3.6),(3,-2.9),(4.4,0),(3.2,2.8),(-.6,3.5),(-3.9,2.1)]
    with m.em((0,.35,0),0,0,7): m.prisma(NV,P,.5,(0,.3,0),rx=90,lado=GL2); m.prisma('c_7a9ab0',[(x*.96,y*.96) for x,y in P],.5,(0,-.15,0),rx=90)
@mod
def dg_geiser(m):
    """fenda redonda com lava a borbulhar no meio do gelo"""
    r=m.r
    for k in range(15): a=k*math.tau/15; m.pedra('f_rocha_vulcanica',(math.cos(a)*2.7,-.35,math.sin(a)*2.7),(1.5,r.uniform(.9,2.1),1.3),k,1)
    m.torno('f_lava',[(0,.5),(2.2,.42),(2.7,.1)][::-1],(0,0,0),18); [m.esf('e_ff8a2a',(r.uniform(-1.4,1.4),.45,r.uniform(-1.4,1.4)),r.uniform(.25,.55),8,5) for _ in range(6)]; m.torno('e_ff6a1a',[(.5,.4),(.36,1.6),(.2,3.1),(0,4.2)],(0,0,0),8); [m.esf('e_ffb04a',(r.uniform(-1.6,1.6),r.uniform(1.6,4.8),r.uniform(-1.6,1.6)),r.uniform(.08,.24),6,4) for _ in range(14)]
    for k in range(9): a=k*math.tau/9+.3; m.cx(NV,(math.cos(a)*4.1,-.12,math.sin(a)*4.1),(1.9,.36,1.4),ry=-math.degrees(a),rx=r.uniform(-9,9),b=.12)
@mod
def dg_cabana(m):
    """casa da Lapónia a afundar-se no gelo que derrete"""
    with m.em((0,-1.5,0),0,-11,13):
        m.predio(7,4.4,6,lambda l,L:dict(mat='f_k5_tabuas@9a5a34',vaos=[(L*.2,1.7,1.3,1.4),(L*.62,1.7,1.3,1.4)],esp=.2,moldura='c_e8dcc0',barras=(1,1),vidro='v_2a3a4a')); m.telhado2('f_k5_tabuas@5a3a26',7,6,3,(0,4.4,0),.6,'f_k5_tabuas@9a5a34'); m.cx(NV,(1.4,6.0,1.3),(3.4,.5,2.4),rx=44,b=.18); m.cx('f_k5_tijolo@a86a54',(-2,5.6,-1),(1,2.9,1))
    m.torno('c_3a6a8a',[(5.6,.04),(0,.06)],(0,0,0),20); [m.cx(NV if k%2 else GL,(math.cos(k)*5.3,-.12,math.sin(k)*5.3),(2.2,.34,1.5),ry=k*50,rx=m.r.uniform(-8,8),b=.12) for k in range(8)]
@mod
def dg_boneco(m):
    """boneco de neve a derreter"""
    m.torno('c_9ac4dc',[(1.9,.02),(1.6,.09),(0,.1)],(0,0,0),18); m.esf(NV,(0,.42,0),(1.1,.7,1.0),16,10); m.esf(NV,(.18,1.15,.08),(.66,.52,.62),14,9); m.esf(NV,(.42,1.62,.18),(.42,.36,.4),14,9); m.cil('c_f28a2a',(.5,1.6,.52),.07,.42,7,rx=70,r2=.01); [m.esf('c_1a1a1c',(.42+s*.15,1.72,.54),.05,6,4) for s in(-1,1)]; m.cx('c_c83a34',(.33,1.32,.14),(.86,.14,.8),rz=-12,b=.05); m.cil('c_1a1c24',(.9,.1,.9),.34,.36,12,rx=40); m.tubo('c_5a3a22',[(-.6,1.1,0),(-1.3,.5,.3),(-1.6,.12,.5)],.045,5)
# ---------- GRUTA DE GELO
def gelo_teto(u,sem): return .55*math.sin(u*9+sem)+.4*math.sin(u*17+sem*2)
@mod
def gg_aro(m):
    """troço de túnel de gelo (6 m): abóbada facetada com veios acesos e pingentes"""
    N=16; L=6.4; r=random.Random(5); C=[]
    for i in range(3):
        z=-L/2+L*i/2; q=[]
        for k in range(N+1): a=math.pi*k/N; R_=15.5+gelo_teto(k/N,(i%2)*1.7)*1.3; q.append((math.cos(a)*R_,max(-1.5,math.sin(a)*R_*.86-(1.5 if k in(0,N) else 0)),z))
        C.append(q)
    for i in range(2):
        for k in range(N): m.quad((GL2,'c_4a94cc','c_78c0e8','c_5aa4d8')[(k*3+i*5)%4],C[i][k],C[i][k+1],C[i+1][k+1],C[i+1][k])
    for k in(4,8,12): a=math.pi*k/N; m.tubo('e_5ad8ff' if k!=8 else 'e_b07aff',[(math.cos(a)*14.7,math.sin(a)*12.6,-3.2),(math.cos(a+.06)*14.3,math.sin(a+.06)*12.3,0),(math.cos(a)*14.7,math.sin(a)*12.6,3.2)],.13,5)
    for k in range(9): a=math.pi*(.22+.56*r.random()); lasca(m,(GL3,GL)[k%2],math.cos(a)*14.4,math.sin(a)*12.6,r.uniform(-2.8,2.8),r.uniform(.25,.6),r.uniform(1.4,3.6),180,0,5,k)
    for s in(-1,1): [lasca(m,(GL,GL3,GL2)[k%3],s*r.uniform(11.4,13.8),-1,r.uniform(-2.8,2.8),r.uniform(.5,1.1),r.uniform(2,4.4),r.uniform(0,16),-90*s,5,k+20) for k in range(4)]
@mod
def gg_coluna(m):
    """estalactite e estalagmite unidas"""
    m.torno('c_78c0e8',[(3.4,-2),(2.4,1.6),(1.3,5),(.9,9),(1.2,13),(2.4,17.5),(4.4,22)],(0,0,0),9,liso=False); [lasca(m,(GL3,GL,GL2)[k%3],math.cos(k*1.05)*2.9,-1.4,math.sin(k*1.05)*2.9,.7,3.4+math.sin(k*2)*1.2,8,0,5,k) for k in range(6)]; m.tubo('e_7ae4ff',[(1.7,2,.9),(1.1,6,.5),(1.0,10,.4),(1.5,14,.6)],.1,5)
@mod
def gg_teto(m):
    """nuvem de estalactites gigantes (fica por cima, longe da pista)"""
    r=m.r; m.pedra('c_2a6a9a',(0,0,0),(34,8,30),3,2)
    for k in range(22): lasca(m,(GL,GL2,'c_4a94cc')[k%3],r.uniform(-13,13),1.4,r.uniform(-11,11),r.uniform(.9,2.4),r.uniform(5,15),180,0,6,k)
@mod
def gg_cristais(m):
    """cristais roxos do Espectro a romper o gelo"""
    [lasca(m,mt,x,-.5,z,r,h,i,q,6,k) for k,(mt,x,z,r,h,i,q) in enumerate((('c_7a3ad0',0,0,1.1,6.4,6,30),('e_a85aff',1.3,.4,.6,4.2,22,75),('c_5a2aa8',-1.3,.2,.9,4.6,20,-80),('c_9a5af0',.2,-1.3,.7,3.4,24,180),('e_c88aff',-.4,1.1,.35,2.4,18,10)))]
@mod
def gg_dragao(m):
    """dragão azul adormecido no gelo: cabeça e garra a sair da parede"""
    m.esf('c_2a6ad8',(0,3.2,0),(3.2,2.6,4.2),18,12); m.esf('c_3a7af0',(0,2.7,4.6),(2.1,1.6,2.8),16,10); [m.esf('c_1a4aa8',(s*1.0,3.6,6.6),(.45,.35,.5),8,6) for s in(-1,1)]; [m.tubo('c_e8f4ff',[(s*1.6,5,-.8),(s*2.7,6.8,-2.4),(s*3.0,8.6,-4.6),(s*2.6,10,-6)],.6,7,raios=[.7,.55,.35,.05]) for s in(-1,1)]
    for s in(-1,1): m.esf('c_1a3a8a',(s*1.9,4.3,2.2),(.95,.42,1.1),12,8); m.tubo('c_0c1a3a',[(s*1.1,3.75,3.6),(s*1.9,3.7,3.2),(s*2.5,3.9,2.4)],.12,5)
    for k in range(9): s=-1 if k%2 else 1; m.cil('c_f4faff',(s*(1.6-k*.06),2.0,3.9+k*.38),.18,.75,6,rx=180,r2=.02)
    for k in range(6): m.prisma('c_7ab8ff',[(-.1,0),(.9,0),(.1,1.5-k*.1)],.22,(0,5.5-k*.16,-.4-k*.9),ry=90)
    for k in range(4): x=5.4+k*.95; m.tubo('c_2a6ad8',[(x,.2,1),(x+.1,1.3,2.0),(x,.7,3.3)],.48,7); m.cil('c_f4faff',(x,.65,3.3),.26,1.2,6,rx=108,r2=.02)
    [lasca(m,(GL,GL3,GL2)[k%3],math.cos(k*.42)*6.4,-.6,math.sin(k*.42)*5.2-1.5,1.0,3.4+1.4*math.sin(k*1.7),14,math.degrees(math.pi/2-k*.42),6,k) for k in range(15)]
# ---------- AEROPORTO
B='c_f4f6f8'
@mod
def ae_aviao(m):
    """avião de passageiros com as cores do ITM"""
    P=[(0,0),(.5,.25),(1.3,1.1),(1.95,2.6),(2.15,4.6),(2.15,27),(1.95,30),(1.3,34),(.55,37.4),(0,38.4)]
    m.torno(B,P,(0,3.9,20),22,rx=-90); m.torno('c_1b3aa8',[(2.17,4.6),(2.17,27)],(0,3.86,20),22,rx=-90,ang=0) if False else None
    for s in(-1,1):
        m.quad('c_1b3aa8',*([(s*2.13,3.2,-8),(s*2.18,3.75,-8),(s*2.18,3.75,15),(s*2.13,3.2,15)][::s])); m.quad('c_f2c21f',*([(s*2.18,3.78,-8),(s*2.17,3.92,-8),(s*2.17,3.92,15),(s*2.18,3.78,15)][::s]))
        [m.cx('c_1c2a3a',(s*2.06,4.38,-6.5+i*.86),(.12,.36,.3),b=.03) for i in range(25)]; [m.cx('c_c8ccd4',(s*2.06,3.6,z),(.13,1.5,.8),b=.03) for z in(13.6,-7.6)]
        m.prisma('c_d8dce2',[(1.5,3.5),(16.5,-3.4),(16.9,-5.0),(6,-1.2),(1.5,-3.0)] if s>0 else [(-1.5,3.5),(-16.5,-3.4),(-16.9,-5.0),(-6,-1.2),(-1.5,-3.0)],.34,(0,3.15,1.5),rx=90); m.prisma('c_1b3aa8',[(s*16.3,0),(s*17.0,2.0),(s*16.9,0)],1.5,(0,3.2,-2.8))
        m.torno('c_1b3aa8',[(0,0),(.95,.1),(1.12,.9),(1.05,2.3),(.62,3.4),(0,3.5)],(s*5.6,1.95,3.8),16,rx=-90); m.torno('c_c8ccd4',[(1.12,.0),(1.2,.3),(1.14,.8)],(s*5.6,1.95,3.86),16,rx=-90); m.cil('c_24262c',(s*5.6,1.95,3.9),.9,.06,16,rx=90); m.cx('c_c8ccd4',(s*5.6,2.7,2.4),(.22,.7,2)); m.prisma('c_d8dce2',[(s*.4,1.6),(s*6.2,-.8),(s*6.2,-1.7),(s*.4,-1.2)],.22,(0,4.6,-14.6),rx=90)
        [m.cil('c_1a1a1c',(s*2.5+dx*.35,.55,-1.4),.55,.3,14,rz=90) for dx in(-1,1)]; m.cx('c_a8acb4',(s*2.5,.55,-1.4),(.2,2.6,.2))
    m.prisma('c_1b3aa8',[(-2.6,0),(2.4,0),(-1.6,6.4),(-3.6,6.4)],.34,(0,5.6,-14.6),ry=90); m.prisma('c_f2c21f',[(-2.9,3.6),(-.35,3.6),(-.9,4.5),(-3.1,4.5)],.38,(0,5.6,-14.6),ry=90); m.cx('c_1c2a3a',(0,4.75,17.3),(2.5,.62,.9),b=.2,rx=24); [m.cil('c_1a1a1c',(dx*.22,.4,13.4),.4,.22,12,rz=90) for dx in(-1,1)]; m.cx('c_a8acb4',(0,.4,13.4),(.16,2.0,.16))
@mod
def ae_terminal(m):
    """aerogare: fachada de vidro inclinada, cobertura em onda, letreiro e portas"""
    W=48; m.cx('c_c8ccd2',(0,0,-9),(W,.3,24)); m.cx('c_e4e6ea',(0,0,-14),(W,11,14))
    for i in range(16): x=-W/2+3*i; m.quad('v_7ab0cc',(x+2.86,.4,0),(x+2.86,9.6,2.6),(x+.14,9.6,2.6),(x+.14,.4,0)); m.tubo('c_f4f6f8',[(x,.2,.05),(x,9.8,2.75)],.11,5); [m.cx('c_dfe3e8',(x+1.5,y,.28*(y/1.0)*.98),(3,.1,.14)) for y in(3.2,6.4)]
    m.tubo('c_f4f6f8',[(W/2,.2,.05),(W/2,9.8,2.75)],.11,5); m.grelha('c_f4f6f8',lambda u,v:(-W/2-1.5+(W+3)*(1-u),10.2+1.5*math.sin(u*math.pi*3)+2.4*(1-v),6-27*v),36,4); m.grelha('c_b8bec8',lambda u,v:(-W/2-1.5+(W+3)*u,9.9+1.5*math.sin((1-u)*math.pi*3)+2.4*(1-v),6-27*v),36,4)
    m.cx('c_1b3aa8',(0,4.5,2.0),(15,1.7,.3),b=.06); m.em((0,4.85,2.2)); letras(m,'PORTO AIRPORT','e_f4f8ff',1.0); m.__exit__()
    for x in(-12,0,12): m.cx('c_2a3040',(x,.3,.5),(4.4,2.8,.9),b=.08); m.quad('e_cfe8ff',(x+1.9,.5,.98),(x+1.9,2.8,.98),(x-1.9,2.8,.98),(x-1.9,.5,.98)); m.cx('c_f2c21f',(x,3.1,1.0),(4.4,.16,1.2))
FT={'Y':['10001','01010','00100','00100','00100'],'W':['10001','10001','10101','11011','10001'],'A':['0110','1001','1111','1001','1001'],'B':['1110','1001','1110','1001','1110'],'C':['0111','1000','1000','1000','0111'],'D':['1110','1001','1001','1001','1110'],'E':['1111','1000','1110','1000','1111'],'G':['0111','1000','1011','1001','0111'],'I':['1','1','1','1','1'],'J':['0011','0001','0001','1001','0110'],'L':['1000','1000','1000','1000','1111'],'M':['10001','11011','10101','10001','10001'],'N':['1001','1101','1011','1001','1001'],'O':['0110','1001','1001','1001','0110'],'P':['1110','1001','1110','1000','1000'],'R':['1110','1001','1110','1010','1001'],'S':['0111','1000','0110','0001','1110'],'T':['111','010','010','010','010'],'U':['1001','1001','1001','1001','0110'],'V':['10001','10001','01010','01010','00100'],' ':['00']*5,'0':['0110','1001','1001','1001','0110'],'1':['01','11','01','01','01'],'2':['1110','0001','0110','1000','1111'],'3':['1110','0001','0110','0001','1110'],'5':['1111','1000','1110','0001','1110'],'8':['0110','1001','0110','1001','0110'],'9':['0110','1001','0111','0001','0110'],'H':['1001','1001','1111','1001','1001'],'X':['101','101','010','101','101'],'Q':['0110','1001','1001','0110','0001'],'F':['1111','1000','1110','1000','1000'],'Z':['1111','0001','0110','1000','1111'],'K':['1001','1010','1100','1010','1001'],'-':['000','000','111','000','000']}
def letras(m,t,mt,h,z=0):
    p=h/5; w=sum(len(FT[c][0])+1 for c in t)-1; x=-w*p/2
    for c in t:
        for j,l in enumerate(FT[c]):
            i=0
            while i<len(l):
                if l[i]=='1':
                    k=i
                    while k<len(l) and l[k]=='1': k+=1
                    m.cx(mt,(-(x+(i+k)/2*p),(4-j)*p,z),((k-i)*p,p*1.02,.1)); i=k
                else: i+=1
        x+=(len(FT[c][0])+1)*p
@mod
def ae_torre(m):
    """torre de controlo"""
    m.torno('c_e8eaee',[(3.4,0),(2.4,3),(2.0,16),(2.3,20),(4.8,23)],(0,0,0),18); m.torno('v_4a88a8',[(4.8,23.2),(5.9,27)],(0,0,0),18); [m.tubo('c_f4f6f8',[(4.8*math.cos(k*math.tau/18),23.2,4.8*math.sin(k*math.tau/18)),(5.95*math.cos(k*math.tau/18),27,5.95*math.sin(k*math.tau/18))],.09,4) for k in range(18)]
    m.torno('c_1b3aa8',[(6.4,27),(6.5,27.8),(5.4,28.2),(0,28.5)],(0,0,0),18); m.torno('c_c8ccd2',[(5.6,22.4),(5.7,23.2),(4.7,23.2)],(0,0,0),18); m.cil('m_c8ccd2',(0,28.4,0),.12,6,6); m.esf('e_ff4a3a',(0,34.5,0),.34,8,6); m.cx('m_c8ccd2',(1.6,29.2,0),(2.6,1.0,.3),ry=20); m.cx('c_d8dade',(0,0,-3),(9,4.4,8),b=.1); [m.cx('v_2a4a60',(x,1.6,1.02),(1.6,1.4,.1)) for x in(-3.4,3.4)]; [m.cx('v_2a4a60',(0,5+i*3.6,2.15),(.9,1.6,.3)) for i in range(4)]
@mod
def ae_hangar(m):
    W,D=34,30; N=14; f=lambda R_:(lambda u,v:(math.cos(math.pi*u)*R_,math.sin(math.pi*u)*R_*.72,D/2-D*v)); m.grelha('c_b8c0ca',f(W/2),N*2,10); m.grelha('c_7a828c',lambda u,v:f(W/2-.4)(1-u,v),N*2,10); [m.tubo('c_e84a3a' if k in(0,4) else 'c_dfe3e8',[(math.cos(math.pi*u)*(W/2+.1),math.sin(math.pi*u)*(W/2+.1)*.72,D/2-k*D/4) for u in np.linspace(0,1,17)],.2,5) for k in range(5)]
    P=[(math.cos(math.pi*u)*(W/2-.3),math.sin(math.pi*u)*(W/2-.3)*.72) for u in np.linspace(0,1,17)]; m.prisma('c_98a0aa',P,.3,(0,0,-D/2+.3)); m.cx('c_1b3aa8',(0,8.8,D/2+.1),(12,1.8,.3)); m.em((0,9.15,D/2+.3)); letras(m,'HANGAR 3','c_f4f8ff',1.1); m.__exit__(); [m.cx('c_c8ccd2',(s*13,0,D/2-.6),(5,7,.3)) for s in(-1,1)]
@mod
def ae_manga(m):
    """manga de embarque"""
    m.cx('c_dfe3e8',(0,3.2,0),(2.8,2.9,15),b=.1); [m.cx('v_5a90aa',(s*1.42,4.2,0),(.06,1.1,13)) for s in(-1,1)]; [m.cx('c_a8b0ba',(0,3.12,z),(2.95,3.06,.2)) for z in(-6,-3,0,3,6)]; m.cx('c_2a3040',(0,3.0,8),(3.4,3.3,1.6),b=.2); m.cx('c_f2c21f',(0,6.1,3),(1.6,.8,.2)); [m.cil('c_8a929c',(s*1.0,0,5),.17,3.3,8) for s in(-1,1)]; m.cx('c_4a525c',(0,.1,5),(3,.5,1.2),b=.08); [m.cil('c_1a1a1c',(s*1.5,.45,5),.45,.3,12,rz=90) for s in(-1,1)]; m.cil('c_a8b0ba',(0,0,-7),1.3,3.3,14)
def mala(m,x,y,z,r): t=r.uniform(.5,.85); m.cx('c_'+r.choice(['c83a34','2a6ad8','f2b83a','3aa86a','6a4ac8','2a2c34','e87aa8']),(x,y,z),(t,t*.62,.42),ry=r.uniform(-25,25),b=.05)
@mod
def ae_bagagem(m):
    """trator de bagagem com 3 carrinhos cheios de malas"""
    m.cx('c_f2c21f',(0,.35,5.4),(1.5,.7,2.4),b=.12); m.cx('c_24262c',(0,1.05,4.9),(1.3,.5,.5),b=.08); m.cx('c_f2c21f',(0,2.1,5.1),(1.5,.12,1.6)); [m.cil('c_4a525c',(sx*.65,1,5.1+sz*.65),.04,1.1,5) for sx in(-1,1) for sz in(-1,1)]; [m.cil('c_1a1a1c',(sx*.7,.36,5.4+sz*.75),.36,.26,12,rz=90) for sx in(-1,1) for sz in(-1,1)]
    for k in range(3):
        z=2.2-k*3.0; m.cx('c_5a626c',(0,.42,z),(1.7,.16,2.5)); [m.cil('c_1a1a1c',(sx*.7,.26,z+sz*.8),.26,.2,10,rz=90) for sx in(-1,1) for sz in(-1,1)]; [m.cil('c_dfe3e8',(sx*.8,.5,z+sz*1.2),.035,1.8,5) for sx in(-1,1) for sz in(-1,1)]; m.cx('c_1b3aa8',(0,2.3,z),(1.8,.08,2.6)); m.cx('c_4a525c',(0,.45,z+1.55),(.1,.08,.7)); [mala(m,m.r.uniform(-.4,.4),.58+j*.52,z-.8+i*.55,m.r) for i in range(4) for j in range(3)]
@mod
def ae_escada(m):
    m.cx('c_f4f6f8',(0,.3,-1.5),(1.9,.5,5),b=.08); [m.cil('c_1a1a1c',(sx*.85,.36,-1.5+sz*1.6),.36,.24,10,rz=90) for sx in(-1,1) for sz in(-1,1)]; [m.cx('c_c8ccd2',(0,.6+i*.27,-3.6+i*.42),(1.5,.3,.46)) for i in range(11)]; m.prisma('c_a8b0ba',[(-3.8,.5),(1.0,.5),(1.0,3.4)],1.3,(0,0,0),ry=-90); m.cx('c_c8ccd2',(0,3.5,1.6),(1.7,.12,1.4)); [m.tubo('c_1b3aa8',[(s*.8,1.6,-3.7),(s*.8,4.5,.8),(s*.8,4.5,2.2)],.05,5) for s in(-1,1)]; [m.cil('c_1b3aa8',(s*.8,.6+i*.8,-3.4+i*1.25),.04,1.05,4) for s in(-1,1) for i in range(4)]
@mod
def ae_tanque(m):
    m.cx('c_c83a34',(0,.7,4),(2.3,2.0,1.9),b=.2); m.cx('v_2a4a60',(0,1.7,4.92),(1.9,.75,.1)); m.torno('c_e8eaee',[(0,0),(1.05,.15),(1.15,.6),(1.15,6.2),(1.05,6.7),(0,6.85)],(0,1.95,2.9),18,rx=-90); m.cx('c_2a2c34',(0,.55,0),(1.9,.35,8.4)); [m.cil('c_1a1a1c',(s*.95,.48,z),.48,.34,12,rz=90) for s in(-1,1) for z in(3.9,-.8,-2.5)]; [m.cx('c_c83a34',(s*1.15,1.8,-.6),(.06,.4,5.6)) for s in(-1,1)]; m.cx('c_f2c21f',(0,.9,-4.1),(1.8,.7,.2))
@mod
def ae_manga_vento(m): m.cil('c_f4f6f8',(0,0,0),.09,6.2,8); m.cil('c_c8ccd2',(0,0,0),.5,.2,12); m.toro('m_c8ccd2',(.35,6.0,0),.45,.04,14,5,rz=90); [m.torno('c_ff6a1a' if k%2==0 else 'c_f4f6f8',[(.45-k*.05,k*.5),(.40-k*.05,k*.5+.5)],(.35,6.0,0),12,rz=-104) for k in range(6)]
@mod
def ae_placa0(m): _pl(m,'01-19','c_c8202e')
@mod
def ae_placa1(m): _pl(m,'GATE A','c_1a1a1c')
@mod
def ae_placa2(m): _pl(m,'VOO 35','c_1b3aa8')
def _pl(m,t,c): m.cx(c,(0,.4,0),(4.2,1.3,.4),b=.05); [m.cil('c_f2c21f',(s*1.5,0,0),.07,.45,6) for s in(-1,1)]; m.em((0,.62,.22)); letras(m,t,'e_fff2c0',.86); m.__exit__(); m.em((0,.62,-.22),180); letras(m,t,'e_fff2c0',.86); m.__exit__()
@mod
def ae_sala(m):
    """troço de 8 m da aerogare por cima da pista: cobertura em madeira e vidro, luzes, letreiros de voo"""
    [m.cx('c_f4f6f8',(s*13.4,0,z),(.6,8.2,.6),b=.08) for s in(-1,1) for z in(-3.7,3.7)]; [m.quad('v_7ab0cc',*([(s*13.7,.3,-4),(s*13.7,8.2,-4),(s*13.7,8.2,4),(s*13.7,.3,4)][::s])) for s in(-1,1)]
    m.grelha('c_e8eaee',lambda u,v:(-14.2+28.4*(1-u),8.2+2.6*math.sin(math.pi*u),4-8*v),14,1); m.grelha('f_k5_tabuas@d8b080',lambda u,v:(-14.2+28.4*u,8.0+2.6*math.sin(math.pi*u),4-8*v),14,1); [m.tubo('c_f4f6f8',[(-13.6+27.2*u,7.9+2.6*math.sin(math.pi*u),z) for u in np.linspace(0,1,13)],.16,5) for z in(-3.8,0,3.8)]; [m.cx('e_fff4d8',(x,9.2 if abs(x)>5 else 10.1,0),(2.6,.1,.5)) for x in(-8,0,8)]
@mod
def ae_painel(m):
    """painel de partidas suspenso: CANCELADO"""
    m.cx('c_14161c',(0,0,0),(7.2,3.0,.4),b=.08); m.cx('c_f2c21f',(0,2.45,.21),(7,.45,.04)); m.em((0,2.52,.25)); letras(m,'PARTIDAS','c_14161c',.32); m.__exit__()
    for i,(a,b) in enumerate((('PORTO SAO','OK'),('LAPONIA','OK'),('MONACO','X'),('CANYON','X'),('ESPECTRO','X'))):
        m.em((1.4,1.98-i*.42,.23)); letras(m,a,'e_ffd86a',.26); m.__exit__(); m.em((-2.6,1.98-i*.42,.23)); letras(m,b,'e_4aff8a' if b=='OK' else 'e_ff4a3a',.26); m.__exit__()
    [m.tubo('c_8a929c',[(s*3,3,0),(s*3,5,0)],.05,5) for s in(-1,1)]
@mod
def ae_balcao(m):
    """check-in com tapete e malas"""
    for x in(-2.4,0,2.4): m.cx('c_f4f6f8',(x-.4,0,0),(1.5,1.15,.8),b=.06); m.cx('c_1b3aa8',(x-.4,.2,.42),(1.4,.5,.04)); m.cx('c_24262c',(x-.6,1.15,0),(.5,.36,.06),rx=-10); m.cx('c_3a4048',(x+.8,.25,-.2),(.75,.2,1.8)); mala(m,x+.8,.46,.2,m.r)
    m.cx('c_dfe3e8',(0,0,-1.4),(7.6,2.9,.2)); m.cx('e_8ac8ff',(0,2.2,-1.28),(7.2,.5,.04)); m.em((0,2.3,-1.24)); letras(m,'CHECK-IN','c_1b3aa8',.32); m.__exit__()
@mod
def ae_bancos(m): [(m.cx('c_1b3aa8',(x,.42,0),(.58,.1,.55),b=.03),m.cx('c_1b3aa8',(x,.5,-.27),(.58,.6,.08),rx=-10,b=.03)) for x in np.arange(-1.9,2.0,.64)]; m.cx('m_c8ccd2',(0,.34,0),(4.4,.08,.12)); [m.cx('m_c8ccd2',(x,0,0),(.08,.36,.6)) for x in(-1.8,0,1.8)]; mala(m,2.7,0,.2,m.r); mala(m,-2.7,0,-.1,m.r)
@mod
def ae_tapete(m):
    """tapete das bagagens"""
    def f(R_,y): return [(math.copysign(3,math.cos(a))+R_*math.cos(a) if abs(math.cos(a))>1e-6 else 3+0,y,R_*math.sin(a)) for a in np.linspace(0,math.tau,33)]
    P=[(x,z) for x,_,z in f(1.7,0)]; m.prisma('c_2a2c34',P,.62,(0,.31,0),rx=90); m.prisma('m_c8ccd2',[(x*1.06,z*1.1) for x,z in P],.34,(0,.17,0),rx=90); m.prisma('c_dfe3e8',[(x*.8,z*.35) for x,z in P],.9,(0,.45,0),rx=90)
    for k in range(11): a=k*math.tau/11; mala(m,(3*max(-1,min(1,math.cos(a)*1.6)))+1.2*math.cos(a),.64,1.18*math.sin(a),m.r)
# ---------- SAMBÓDROMO
CV=['f2c21f','e83a8a','2ab87a','2a7ae0','ff7a1a','8a3ad0','f4f4f4','e8302a']
@mod
def sb_bancada(m):
    """arquibancada de betão com público e bandeiras"""
    W=16; r=m.r; n=9
    for i in range(n): m.cx('c_c8c0b4' if i%2 else 'c_b8b0a4',(0,0,-i*.95-.5),(W,1.8+i*.62,.95))
    m.cx('c_a8a094',(0,0,-n*.95-.4),(W,1.8+n*.62+1,.4)); m.cx('c_e8302a',(0,.3,.02),(W,1.2,.12)); m.em((0,.55,.12)); letras_(m,'CARNAVAL','c_f8f0e0',.7); m.__exit__()
    for i in range(n):
        for k in range(int(W/.72)):
            if r.random()<.8:
                x=-W/2+.5+k*.72+r.uniform(-.1,.1); y=1.8+i*.62; z=-i*.95-.5; c='c_'+r.choice(CV); p='c_'+r.choice(['8a5a3a','c8946a','5a3a28','e0b48a']); m.cx(c,(x,y,z),(.4,.62,.28),b=0,fundo=False); m.cx(p,(x,y+.64,z),(.24,.26,.24),fundo=False); 
                if r.random()<.4: [m.cx(p,(x+s*.26,y+.5,z+.04),(.1,.5,.1),rz=-s*14,fundo=False) for s in(-1,1)]
letras_=letras
@mod
def sb_camarote(m):
    """camarotes de 2 andares com luzes"""
    W=16
    for y in(1.6,4.8): m.cx('c_e8e0d4',(0,y,-2.4),(W,.24,5)); m.gradeamento('c_f4f0e8',W,1,(0,y+.24,0)); m.cx('e_ffe0a0',(0,y+3.0,-.6),(W-.4,.07,.14))
    m.cx('c_7a2a6a',(0,0,-2.4),(W,1.6,4.8)); m.cx('c_f2c21f',(0,1.2,.04),(W,.3,.1)); m.cx('c_2a1a3a',(0,1.8,-4.7),(W,6.2,.3)); m.cx('c_e83a8a',(0,8,-2.2),(W+.6,.4,5.6),b=.08); [m.cil('c_f4f0e8',(x,1.6,-.3),.13,6.4,8) for x in(-7.8,-2.6,2.6,7.8)]
    for y in(1.84,5.04):
        for k in range(16): x=-7.3+k*.97; c='c_'+m.r.choice(CV); p='c_'+m.r.choice(['8a5a3a','c8946a','5a3a28']); m.cx(c,(x,y,-.8-m.r.random()),(.42,1.1,.3),fundo=False); m.cx(p,(x,y+1.12,-.9),(.25,.28,.25),fundo=False)
    [m.prisma('c_'+CV[k%6],[(-.9,0),(.9,0),(0,-1.1)],.05,(-7+k*2,8.0,.7)) for k in range(8)]
@mod
def sb_apoteose(m):
    """arco parabólico branco da praça da apoteose (desenho nosso, em M)"""
    P=lambda R_,H,n=26:[(R_*(1-2*k/n),H*(1-(1-2*k/n)**2),0) for k in range(n+1)]
    m.tubo('c_f8f6f0',P(13.5,25),1,12,raios=[1.7-.9*math.sin(math.pi*k/26) for k in range(27)]); m.tubo('e_ffd86a',[(x,y,1.05) for x,y,_ in P(12.6,23.8)],.1,5); m.tubo('c_ff6a8a',[(x,y,-3.4) for x,y,_ in P(12.2,17)],1,10,raios=[1.2-.6*math.sin(math.pi*k/26) for k in range(27)])
    m.torno('c_f2c21f',[(0,0),(1.6,.5),(2.2,2.2),(1.2,4),(0,4.6)],(0,17.6,-1.4),12); m.esf('e_ff5aa8',(0,20,.2),1.2,12,8)
@mod
def sb_refletor(m): m.cil('m_a8b0ba',(0,0,0),.26,15,8,r2=.16); m.cx('m_8a929c',(0,14.4,0),(4.4,2.4,.3)); [(m.cil('c_2a2c34',(-1.6+i*1.06,14.9+j*1.1,.1),.42,.3,10,rx=90),m.cil('e_fff6e0',(-1.6+i*1.06,14.9+j*1.1,.4),.38,.05,10,rx=90)) for i in range(4) for j in range(2)]
def pluma(m,x,y,z,h,az,inc,c1,c2,w=.5):
    with m.em((x,y,z),az,0,inc): m.prisma('c_'+c1,[(-w*.3,0),(w*.3,0),(w,h*.55),(w*.7,h*.85),(0,h),(-w*.7,h*.85),(-w,h*.55)],.07); m.prisma('c_'+c2,[(-w*.55,h*.62),(w*.55,h*.62),(w*.4,h*.8),(0,h*.88),(-w*.4,h*.8)],.13)
def carro(m,c1,c2,L=11):
    m.cx('c_'+c1,(0,.45,0),(5.4,1.5,L),b=.25); m.cx('c_'+c2,(0,1.95,-.3),(4.6,.9,L-1.6),b=.2); m.cx('c_f2c21f',(0,.4,0),(5.6,.22,L+.2),b=.06); m.cx('c_f2c21f',(0,1.8,0),(5.55,.2,L+.15),b=.06)
    for s in(-1,1): [m.esf('e_ffe08a',(s*2.76,1.15,-L/2+.6+k*(L-1.2)/9),.17,8,5) for k in range(10)]; [m.toro('c_f2c21f',(s*2.74,1.1,-L/2+1.1+k*(L-2.2)/4),.42,.07,12,5,rz=90) for k in range(5)]
def passista(m,x,y,z,ry,c1,c2,p='8a5a3a',e=1.0):
    with m.em((x,y,z),ry,0,0,e):
        [m.tubo('c_'+p,[(s*.12,.95,0),(s*.2,.5,.1),(s*.16,.04,0)],.085,6) for s in(-1,1)]; m.esf('c_'+c1,(0,1.0,0),(.22,.16,.17),10,6); m.esf('c_'+p,(0,1.2,0),(.15,.2,.12),10,6); m.esf('c_'+c1,(0,1.36,.04),(.2,.12,.15),10,6); m.esf('c_'+p,(0,1.74,0),(.17,.19,.17),12,8); m.esf('c_2a1a14',(0,1.78,-.05),(.19,.2,.18),10,7); m.torno('c_f2c21f',[(.18,0),(.24,.22),(.12,.2)],(0,1.86,0),8,liso=False)
        [m.tubo('c_'+p,[(s*.2,1.42,0),(s*.5,1.55,.1),(s*.66,1.95,.05)],.055,5) for s in(-1,1)]
        for k in range(9): a=-72+k*18; pluma(m,0,1.35,-.16,1.25,0,a,c1 if k%2 else c2,'f2c21f',.17)
@mod
def sb_carro0(m):
    """carro alegórico: arara gigante"""
    carro(m,'2ab87a','e83a8a'); m.esf('c_e8302a',(0,6.2,-.6),(1.9,3.2,2.0),18,12); m.esf('c_e8302a',(0,9.6,.4),(1.5,1.5,1.6),16,10); m.esf('c_f8f4ea',(0,9.6,1.1),(1.1,1.0,1.1),12,8); m.tubo('c_2a2420',[(0,9.8,1.9),(0,9.6,2.9),(0,8.7,3.1)],.6,8,raios=[.75,.55,.1]); [m.esf('c_14141a',(s*.72,10,1.75),.2,8,6) for s in(-1,1)]
    for s in(-1,1):
        for k in range(8): pluma(m,s*1.5,6.4,-.8,5.4-k*.28,12*s,-s*(28+k*13),('2a7ae0','f2c21f','e8302a')[k%3],('f2c21f','2a7ae0','2a7ae0')[k%3],.62)
    for k in range(7): pluma(m,0,4.6,-3,5,0,-36+k*12,('2a7ae0','e8302a')[k%2],'f2c21f',.6)
    [passista(m,s*1.8,2.85,3.2,0,'f2c21f','2ab87a') for s in(-1,1)]
@mod
def sb_carro1(m):
    """carro alegórico: coroa e sol"""
    carro(m,'2a7ae0','f2c21f'); 
    for k in range(20): a=k*18; pluma(m,0,6.6,-1.6,4.6 if k%2 else 3.7,0,a,('ff7a1a','f2c21f')[k%2],'f8f0c0',.5)
    m.cil('c_f2c21f',(0,6.6,-1.5),2.5,.5,28,rx=90); m.esf('c_ffe08a',(0,6.6,-1.0),(2.1,2.1,.7),20,10); [m.esf('c_2a1a14',(s*.7,7.0,-.42),(.22,.32,.14),8,6) for s in(-1,1)]; m.tubo('c_c8302a',[(-.9,6,-.4),(0,5.5,-.34),(.9,6,-.4)],.13,6); m.torno('c_e8c84a',[(1.5,0),(1.6,.5),(1.9,1.8),(1.4,.9)],(0,8.9,-1.2),14,liso=False)
    [passista(m,x,2.85,z,0,c,'f4f4f4') for x,z,c in((-1.7,3.2,'e83a8a'),(1.7,3.2,'e83a8a'),(0,4.0,'2ab87a'))]
@mod
def sb_carro2(m):
    """carro alegórico: Dino de fato branco (Team Dino) a tocar pandeiro"""
    carro(m,'8a3ad0','2ab87a'); m.esf('c_2a6ae0',(0,5.8,-.8),(2.0,2.6,1.8),18,12); m.esf('c_8ac8f0',(0,5.5,.4),(1.4,2.0,1.1),14,9); m.esf('c_2a6ae0',(0,9.0,-.1),(1.6,1.4,1.8),18,12); m.esf('c_3a7af0',(0,8.6,1.6),(1.2,.8,1.2),14,9); [m.esf('c_f8f8f8',(s*.8,9.8,.9),(.42,.5,.4),10,7) for s in(-1,1)]; [m.esf('c_14141a',(s*.82,9.8,1.26),.2,8,6) for s in(-1,1)]; [m.cil('c_f8f8f8',(-.8+k*.32,8.1,2.4),.12,.32,5,rx=180,r2=.02) for k in range(6)]
    m.tubo('c_2a6ae0',[(0,4,-2),(0,3.4,-4),(.6,4.6,-5.4)],.9,9,raios=[1.3,.8,.15]); [m.tubo('c_2a6ae0',[(s*1.7,7,-.3),(s*3,7.6,.6),(s*3.3,9,1)],.45,8) for s in(-1,1)]; m.toro('c_e8302a',(3.5,9.9,1.1),1.0,.2,20,7,rx=80); m.cil('c_f8f0e0',(3.5,9.9,1.05),.95,.1,20,rx=80); [m.cil('c_f2c21f',(3.5+math.cos(k)*1.05,9.9+math.sin(k)*1.05,1.1),.18,.1,8,rx=90) for k in np.arange(0,6.2,.9)]; m.torno('c_f8f8f8',[(1.9,0),(1.9,.15),(1.1,.2),(1.0,1.1),(0,1.2)],(0,10.1,-.2),18)
    [passista(m,s*1.9,2.85,3.6,0,'ff7a1a','f2c21f') for s in(-1,1)]; [pluma(m,0,3.4,-3.4,4.4,0,-50+k*20,CV[k%5],'f8f0c0',.55) for k in range(6)]
@mod
def sb_passistas(m): [passista(m,x,0,z,m.r.uniform(-20,20),*c,p) for x,z,c,p in((-1.8,0,('e83a8a','f4f4f4'),'8a5a3a'),(0,.7,('f2c21f','2ab87a'),'5a3a28'),(1.8,0,('2a7ae0','f2c21f'),'c8946a'))]
@mod
def sb_bateria(m):

    for i in range(6): x=-2.6+(i%3)*2.6; z=-(i//3)*1.8; pessoa(m,x,z,0,0,'2ab87a' if i%2 else 'f2c21f'); m.cil('c_f4f0e8',(x,.75,z+.5),.42,.5,14); m.toro('c_e8302a',(x,1.25,z+.5),.42,.05,14,5); m.toro('c_e8302a',(x,.77,z+.5),.42,.05,14,5)
@mod
def sb_portico(m):
    """pórtico de luzes por cima da avenida"""
    [m.cx('m_c8ccd2',(s*11.4,0,0),(.7,10,.7)) for s in(-1,1)]; m.cx('m_c8ccd2',(0,9.6,0),(23.6,.8,.7)); m.cx('c_e83a8a',(0,7.8,.1),(15,1.9,.3),b=.1); m.em((0,8.15,.3)); letras(m,'SAMBA ITM','e_ffe08a',1.2); m.__exit__(); [m.esf('e_'+('ffe08a','ff5aa8','5affc8')[k%3],(-11+k*1.0,10.5,0),.16,7,5) for k in range(23)]; [m.prisma('c_'+CV[k%8],[(-.55,0),(.55,0),(0,-1.3)],.05,(-10.4+k*1.3,9.6,.4)) for k in range(17) if abs(-10.4+k*1.3)>7.6]
# ---------- PORTO SEGURO
@mod
def ps_janela(m):
    """parede da base com janela gigante para a guerra lá fora"""
    m.cx('c_d8dee8',(0,0,0),(16,1.4,1.0),b=.1); m.cx('c_d8dee8',(0,10.6,0),(16,2,1.0),b=.1); [m.cx('c_c0c8d4',(s*7.6,1.4,0),(.8,9.2,1.1),b=.1) for s in(-1,1)]; [m.cx('c_aab4c2',(x,1.4,0),(.22,9.2,.4)) for x in(-2.7,2.7)]; m.cx('e_7ad8ff',(0,1.42,.52),(15.8,.1,.06)); m.cx('e_ffd08a',(0,10.7,.52),(15.8,.12,.06)); m.cx('c_4a5464',(0,.2,.54),(14,.5,.1))
@mod
def ps_teto(m):
    """costela da cúpula (12 m de vão para cada lado)"""
    m.tubo('c_d8dee8',[(math.cos(a)*19,math.sin(a)*13.5,0) for a in np.linspace(0,math.pi,19)],.42,8); m.tubo('e_8ae0ff',[(math.cos(a)*18.4,math.sin(a)*13,.0) for a in np.linspace(.1,math.pi-.1,17)],.07,4); [m.cx('c_aab4c2',(s*19,0,0),(1.6,1.8,1.6),b=.16) for s in(-1,1)]
@mod
def ps_jardim(m):
    """horta em prateleiras com luz roxa e legumes"""
    for j in range(3):
        y=.3+j*1.15; m.cx('c_e4e8ee',(0,y,0),(4.6,.26,1.3),b=.05); m.cx('c_5a3e2a',(0,y+.24,0),(4.4,.06,1.1)); m.cx('e_e08aff',(0,y+1.02,0),(4.4,.05,.2))
        for k in range(9): x=-2+k*.5; c=m.r.choice(['4ab83a','6ad04a','2a9a4a']); m.esf('c_'+c,(x,y+.42,m.r.uniform(-.3,.3)),(.22,.2,.22),7,5); m.r.random()<.5 and m.esf('c_'+m.r.choice(['e83a2a','f28a1a','f2d23a']),(x+.1,y+.5,.25),.1,6,4)
    [m.cx('c_c0c8d4',(s*2.35,0,z),(.12,3.7,.12)) for s in(-1,1) for z in(-.6,.6)]
@mod
def ps_banca(m):
    """banca do mercado da base"""
    m.cx('f_k5_tabuas@c89a6a',(0,0,.6),(3.6,1.0,1.0),b=.05); [m.cil('c_e4e8ee',(s*1.75,0,z),.06,2.7,6) for s in(-1,1) for z in(-1,1.1)]; c=m.r.choice(['e84a4a','2a8ad8','f2a83a'])
    for k in range(6): m.quad('c_'+(c if k%2 else 'f8f4ea'),(-1.5+k*.67,2.35,1.6),(-1.5+k*.67,3.0,-1.1),(-2.17+k*.67,3.0,-1.1),(-2.17+k*.67,2.35,1.6)); m.quad('c_8a8074',(-2.17+k*.67,2.33,1.6),(-2.17+k*.67,2.98,-1.1),(-1.5+k*.67,2.98,-1.1),(-1.5+k*.67,2.33,1.6))
    for k in range(14): m.esf('c_'+m.r.choice(['e83a2a','f28a1a','6ad04a','f2d23a','8a4ad0']),(-1.5+m.r.random()*3,1.08,.3+m.r.random()*.7),.15,7,5)
    m.cx('e_ffd08a',(0,2.5,-.4),(2.4,.08,.12)); m.cx('c_8a6a4a',(1.2,0,-.7),(.9,.8,.8),b=.04)
@mod
def ps_capsulas(m):
    """dormitório: 2 x 3 cápsulas"""
    m.cx('c_c8d0dc',(0,0,-.6),(7.2,4.6,2.4),b=.12)
    for i in range(3):
        for j in range(2): x,y=-2.3+i*2.3,.5+j*2.1; m.cx('c_3a4454',(x,y,.62),(1.95,1.6,.1),b=.1); m.cx('e_ffd8a0' if (i+j)%2 else 'e_a0d8ff',(x,y+.12,.68),(1.7,1.32,.05)); m.cx('c_f4f0e8',(x,y+.12,.72),(1.65,.36,.06),b=.04); m.cx('c_'+CV[(i*2+j)%5],(x+.3,y+.42,.72),(1.0,.24,.08),b=.04)
@mod
def ps_fonte(m):
    m.torno('c_e4e8ee',[(3.2,0),(3.3,.7),(2.95,.75),(2.9,.4)],(0,0,0),26); m.torno('c_3ab8e8',[(2.9,.5),(0,.52)],(0,0,0),26); m.torno('c_e4e8ee',[(.5,.4),(.35,1.6),(1.4,2.0),(1.45,2.2),(0,2.1)],(0,0,0),18); m.torno('c_8ae0ff',[(1.35,2.2),(1.7,1.6),(1.85,.5)],(0,0,0),18); m.tubo('c_c8f4ff',[(0,2.1,0),(0,3.4,0)],.14,7); m.esf('e_7ae4ff',(0,3.5,0),.34,12,8)
@mod
def ps_sofa(m): m.cx('c_3a6ad8',(0,.2,0),(3.2,.5,1.2),b=.14); m.cx('c_3a6ad8',(0,.6,-.5),(3.2,.8,.36),b=.14); [m.cx('c_3a6ad8',(s*1.55,.3,0),(.36,.75,1.2),b=.14) for s in(-1,1)]; m.cx('c_f2c21f',(-.8,.72,-.1),(.5,.45,.2),rx=-14,b=.08); m.cx('f_k5_tabuas@c89a6a',(0,0,1.7),(1.6,.45,.8),b=.05); m.cil('c_f4f4f4',(.3,.45,1.7),.09,.16,8)
@mod
def ps_faixa(m):
    """BEM-VINDOS por cima da pista"""
    [m.cil('c_c0c8d4',(s*10.6,0,0),.22,8.6,8) for s in(-1,1)]; m.cx('c_f8f4ea',(0,6.4,0),(20.6,1.9,.14)); m.cx('c_2a6ad8',(0,6.4,.0),(20.8,.22,.2)); m.cx('c_2a6ad8',(0,8.1,.0),(20.8,.22,.2)); [ (m.em((0,6.85,.1 if q>0 else -.1),0 if q>0 else 180),letras(m,'BEM VINDOS',('e_ff7a3a'),1.05),m.__exit__()) for q in(1,-1)]
if __name__=='__main__': fazer(sys.argv[1].split(',') if len(sys.argv)>1 else ['lg_','dg_','gg_','ae_','sb_','ps_'])
