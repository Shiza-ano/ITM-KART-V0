"""Peças que faltavam para montar os mapas (22/12)."""
from k56 import *
import sala
@mod
def cl_parede2(m):
    """tramo liso da parede da sala (44 x 66), com rodapé de madeira e quadros pendurados"""
    m.cx('a_fff4e4',(0,0,-1.2),(44,66,2)); m.cx('a_c89a70',(0,0,.2),(44,9,.8)); m.cx('a_a87850',(0,9,.4),(44,.9,1.2)); m.cx('a_d8c4b0',(0,63.5,.4),(44,2.5,1.4))
    for x,y,c in((-11,30,'a_9ad0ff'),(11,32,'a_ffc4d8')): m.cx('a_8a5a3c',(x,y,.3),(14,18,.9),b=.2); m.cx('a_fffdf6',(x,y+1.4,.6),(11.6,15.2,.8)); m.cil(c,(x,y+9,1.02),3.6,.06,24,rx=90); m.esf('a_ffe08a',(x+2,y+11,1.05),(1,1,.15),12,8)
@mod
def cl_lado(m):
    """parede ao lado do quadro (88 x 66): janela alta do corredor, relógio de pontos e vasos"""
    m.cx('a_fff4e4',(0,0,-1.2),(88,66,2)); m.cx('a_c89a70',(0,0,.2),(88,9,.8)); m.cx('a_a87850',(0,9,.4),(88,.9,1.2)); m.cx('a_d8c4b0',(0,63.5,.4),(88,2.5,1.4))
    for x in(-26,0,26): m.cx('a_8a5a3c',(x,40,.2),(20,14,1.1),b=.25); m.cx('e_e4f4ff',(x,41.4,.5),(17.6,11.2,1)); m.cx('a_8a5a3c',(x,41,.7),(.7,12,1.1))
    m.cx('a_c8884a',(0,14,.2),(52,20,1),b=.3); m.cx('a_e8c08a',(0,15.2,.5),(49.6,17.6,1))
    for i in range(14): c=('a_fffbe8','a_ffd8e4','a_d8ecff','a_e4f8d8')[i%4]; m.cx(c,(-22+i%7*7.3+m.r.uniform(-.6,.6),17+(i//7)*8,1.1),(5.6,6.4,.2),rz=m.r.uniform(-6,6)); m.esf('a_ff6a94',(-22+i%7*7.3,22.6+(i//7)*8,1.4),.35,8,6)
CL=('a_e86a8a','a_6aa8e8','a_ffc85a','a_7ac88a','a_a88ae0','a_ff9a6a','a_5ac0c0')
def _livro(m,w,h,d,c,ry,y,x=0):
    with m.em((x,y,0),ry): m.cx(c,(0,0,0),(w,h*.12,d),b=.08); m.cx(c,(0,h*.88,0),(w,h*.12,d),b=.08); m.cx(c,(0,0,-d/2+.15),(w,h,.3),b=.1); m.cx('a_fffaf0',(0,h*.1,.1),(w-.7,h*.8,d-.6)); [m.cx('a_fff0c8',(q*w*.32,h*.02,-d/2+.0),(.5,h*.96,.34)) for q in(-1,1)]
def _bloco(k):
    def f(m):
        """pilha de livros gigante que segura a pista (19 x 17 x 11; o topo fica à altura 17)"""
        y=0.; i=0
        while y<16.99: h=min(17-y,m.r.uniform(1.9,2.9)); h=17-y if 17-y-h<1.2 else h; w=19+m.r.uniform(-1.2,.8); _livro(m,w,h,11+m.r.uniform(-1,.8),CL[(i*3+k)%7],m.r.uniform(-4,4) if y+h<16.9 else 0,y); y+=h; i+=1
    f.__name__='cl_bloco%d'%k; mod(f)
for k in range(4): _bloco(k)
@mod
def ho_comprimido(m):
    k=m.r; m.torno('c_f4f6f8',[(0,0),(1.5,0),(1.7,.2),(1.7,.7),(1.5,.9),(0,.9)],(0,0,0),20); m.cx('c_c8d0d8',(0,.88,0),(2.6,.05,.14))
    for x,c in((-1,'c_e84a5a'),(1,'c_fff4d8')): m.torno(c,[(0,0),(.7,.05),(.95,.35),(1,.8),(1,2.2)] if x<0 else [(0,0),(.7,.05),(.95,.35),(1,.8),(1,2.2)],(3.4+x*2.2 if 0 else 3.6,1,x*2.2),14,rx=90*(-x) if 0 else (90 if x<0 else -90))
@mod
def dm_rocha(m): [m.pedra('f_k5_rocha@5a4a48',(x,-.4,z),(a,b,a*.9),i+31,2) for i,(x,z,a,b) in enumerate(((0,0,6,6.5),(3.6,1.4,3.4,3),(-3,2,3,2.2)))]
@mod
def er_arvore(m):
    """árvore morta do reino: tronco retorcido, ramos finos e cristais pendurados"""
    r=m.r
    def ramo(p,d,l,ra,n):
        P=[p]; 
        for i in range(5): d=d+A([r.uniform(-.28,.28),r.uniform(-.05,.22),r.uniform(-.28,.28)]); d/=np.linalg.norm(d); P.append(P[-1]+d*l/5)
        m.tubo('c_3a2c56',P,ra,7 if ra>.14 else 5,raios=[ra*(1-.62*i/5) for i in range(6)])
        if n>0:
            for q in range(3 if n>1 else 2): a=r.uniform(0,6.28); ramo(P[2+q%3+1],A([math.cos(a),r.uniform(.2,.9),math.sin(a)]),l*r.uniform(.5,.75),ra*.42,n-1)
        else: m.cil('e_c46aff',tuple(P[-1]-A([0,.5,0])),.02,.5,5,r2=.12) if r.random()<.5 else None
    ramo(A([0,-.4,0.]),A([.1,1,0]),6.5,.5,2)
    for a in range(5): m.tubo('c_3a2c56',[(0,.7,0),(math.cos(a*1.26)*.8,.2,math.sin(a*1.26)*.8),(math.cos(a*1.26)*1.7,-.3,math.sin(a*1.26)*1.7)],.2,6,raios=[.3,.22,.08])
@mod
def ga_pipas(m):
    """pilha de pipas de vinho do Porto com torneira e copos"""
    def pipa(x,y,z):
        with m.em((x,y,z),0,90): m.torno('f_k5_tabuas@9a6238',[(.62,-1),(.72,-.6),(.78,0),(.72,.6),(.62,1)],n=20); [m.torno('m_3a3c42',[(ra+.012,y0),(ra+.02,y0+.04),(ra+.012,y0+.08)],n=20) for ra,y0 in((.65,-.9),(.735,-.5),(.735,.42),(.65,.82))]; [m.cil('f_k5_tabuas@b07a48',(0,s*.93-(.03 if s>0 else 0),0),.61,.04,20) for s in(1,-1)]
    for x in(-1.7,0,1.7): pipa(x,.8,0)
    for x in(-.85,.85): pipa(x,2.12,0)
    pipa(0,3.44,0); m.cx('f_k5_tabuas@6a4426',(0,0,.5),(5.2,.18,.2)); m.cx('f_k5_tabuas@6a4426',(0,0,-.5),(5.2,.18,.2))
@mod
def ga_esplanada(m):
    """mesa de esplanada com guarda-sol, quatro cadeiras, garrafa e copos"""
    m.cil('m_4a4c52',(0,0,0),.06,.72,8); m.cil('c_d8b888',(0,.72,0),.6,.05,20); m.cil('c_f4f0e8',(0,.77,0),.035,2.0,8)
    for k in range(8): 
        a0,a1=k*math.pi/4,(k+1)*math.pi/4; c='f_k5_reboco@a81e3a' if k%2 else 'f_k5_reboco@f8f0e0'; p=lambda a,ra,y:(math.cos(a)*ra,y,math.sin(a)*ra); m.tri(c,[(0,3.05,0),p(a1,1.75,2.45),p(a0,1.75,2.45),(0,3.0,0),p(a0,1.75,2.42),p(a1,1.75,2.42)]); m.quad(c,p(a0,1.75,2.45),p(a1,1.75,2.45),p(a1,1.75,2.25),p(a0,1.75,2.25)); m.quad(c,p(a0,1.74,2.25),p(a1,1.74,2.25),p(a1,1.74,2.45),p(a0,1.74,2.45))
    for k in range(4):
        with m.em((math.sin(k*1.571)*1.05,0,math.cos(k*1.571)*1.05),k*90): m.cx('f_k5_tabuas@8a5a34',(0,.44,0),(.44,.05,.44),b=.015); m.cx('f_k5_tabuas@8a5a34',(0,.62,.21),(.44,.34,.04),b=.015); [m.cx('m_3a3c42',(x,0,z),(.035,.45 if z<0 else .95,.035)) for x in(-.19,.19) for z in(-.19,.21)]
    m.torno('v_2a5a34',[(0,0),(.045,0),(.045,.2),(.016,.27),(.016,.34),(0,.34)],(.12,.77,.1),12); [m.torno('v_a83a4a',[(.03,0),(.006,.02),(.006,.09),(.04,.13),(.035,.2)],(x,.77,z),10) for x,z in((-.2,.15),(.25,-.18),(-.12,-.22))]
@mod
def ga_ponte(m):
    """ponte de ferro em arco sobre o Douro (180 m, dois tabuleiros), atravessa em z"""
    F='c_6a7480'; L=180; h=46; arc=lambda z:4+(h-4)*(1-(2*z/L*1.04)**2)
    for x in(-5,5):
        Z=np.linspace(-L/2*.95,L/2*.95,29); T=[(x,arc(z),z) for z in Z]; B_=[(x,arc(z)-(3+5*abs(2*z/L)**2),z) for z in Z]; m.tubo(F,T,.55,6); m.tubo(F,B_,.55,6)
        for i in range(28): m.tubo(F,[T[i],B_[i+1]] if i%2 else [B_[i],T[i+1]],.22,4); m.tubo(F,[T[i],B_[i]],.25,4)
        for i in range(2,27,2):
            z=Z[i]; y=arc(z)
            if y>14: m.tubo('c_7a8490',[(x,arc(z)-(3+5*abs(2*z/L)**2),z),(x,10.5,z)],.14,4)
            m.tubo(F,[(x,y,z),(x,h+1.6,z)],.3,4) if y<h-1 else None
    for i in range(0,29,2): z=np.linspace(-L/2*.95,L/2*.95,29)[i]; m.tubo(F,[(-5,arc(z),z),(5,arc(z),z)],.25,4)
    for y in(10,h+1.6):
        m.cx('f_k5_reboco@a8aab0',(0,y,0),(11 if y>20 else 9,1.0,L+(70 if y>20 else 10))); [m.cx(F,(x,y+1,0),(.12,1.1,L+(70 if y>20 else 10))) for x in(-5.2,5.2)] if y>20 else [m.cx(F,(x,y+1,0),(.12,1,L+10)) for x in(-4.3,4.3)]
    for z in(-L/2-6,L/2+6): m.cx('f_k5_pedra@c8b89a',(0,-4,z),(15,h+5.4,9),b=.4); m.cx('f_k5_pedra@d8c8a8',(0,h-1,z),(16.4,1.2,10.4),b=.2)
    with m.em((1.8,h+2.6,18)): m.cx('c_f2c81e',(0,.3,0),(2.7,3,24),b=.5); m.cx('v_1c2a38',(0,1.5,0),(2.74,1.1,22))
@mod
def ga_teleferico(m):
    """teleférico: dois postes, cabos e três cabines (140 m ao longo de x)"""
    for x,h in((-70,16),(70,30)): m.cx('f_k5_reboco@e8e4dc',(x,-1,0),(3,2.5,3),b=.2); m.torno('c_f4f4f2',[(.7,0),(.35,h)],(x,0,0),12); m.cx('c_c8ccd2',(x,h-.3,0),(.6,.6,6),b=.1); [m.cil('c_2a2c32',(x,h+.2,z-.1),.5,.2,14,rx=90) for z in(-2.6,2.6)]
    for z in(-2.6,2.6): m.tubo('c_2a2c32',[(-70+140*t,16.6+14*t-4*4*t*(1-t),z) for t in np.linspace(0,1,17)],.05,4)
    for t,z,c in((.2,-2.6,'c_e84a3a'),(.55,2.6,'c_2a6fdb'),(.8,-2.6,'c_f2b41e')):
        with m.em((-70+140*t,16.6+14*t-16*t*(1-t),z)): m.tubo('m_3a3c42',[(0,0,0),(0,-1.2,.5),(0,-2,0)],.06,5); m.cx(c,(0,-4.6,0),(2.6,.9,1.9),b=.25); m.cx('v_9fc4dc',(0,-3.75,0),(2.4,1.2,1.7),b=.2); m.cx(c,(0,-2.6,0),(2.6,.6,1.9),b=.25); [m.cx(c,(x,-3.9,z_),(.12,1.5,.12)) for x in(-1.2,0,1.2) for z_ in(-.86,.86)]
@mod
def cy_torre_vigia(m):
    """torre de vigia de madeira"""
    W='f_k5_tabuas@8a5a34'
    for x in(-1.6,1.6):
        for z in(-1.6,1.6): m.tubo(W,[(x*1.4,-1,z*1.4),(x*.85,8,z*.85)],.2,6)
    for y in(1.2,3.6,6):
        k=1.4-.55*(y+1)/9; q=1.6*k
        for a in range(4):
            with m.em(ry=a*90): m.cx(W,(0,y,q),(2*q,.2,.14)); m.tubo(W,[(-q,y,q),(q*.93,y+2.2,q*.93)],.07,4)
    m.cx(W,(0,7.8,0),(4.4,.2,4.4)); [m.gradeamento('f_k5_tabuas@6a4426',4.2,1.0,(math.sin(a)*2.1,8,math.cos(a)*2.1),math.degrees(a),.5) for a in(0,1.571,3.142,4.712)]
    for x in(-1.9,1.9):
        for z in(-1.9,1.9): m.cx(W,(x,8,z),(.16,2.6,.16))
    m.telhado4('f_k5_tabuas@a8583a',4.4,4.4,1.7,(0,10.7,0),.4); m.cil('m_c8963a',(0,9.8,0),.22,.4,12,r2=.12)
PZ=('c_e63946','c_2f9a4a','c_f2a81e','c_2a6fdb','c_8a3ab0','c_e8663a','c_1c7a7a','c_c8285a')
def _placa(k):
    def f(m):
        """letreiros da pizzaria, todos diferentes: 0 pizza 1 fatia 2 cogumelo 3 refrigerante 4 azeitona 5 tomate 6 queijo 7 rolo"""
        c=PZ[k]; m.cx('f_k5_tabuas@6a4426',(0,0,0),(4.6,3.4,.24),b=.1); m.cx(c,(0,.2,.1),(4.2,3.0,.24),b=.08)
        for i in range(9): [m.esf('e_ffe8a0',(-1.9+i*.475,y,.24),.075,8,6) for y in(.33,3.07)]
        with m.em((0,1.7,.3)):
            if k==0: m.cil('c_d89a4a',(0,0,0),1.1,.14,28,rx=90); m.cil('c_f8d06a',(0,0,.1),.95,.08,28,rx=90); [m.cil('c_c8322a',(math.cos(a)*r_,math.sin(a)*r_,.16),.2,.05,12,rx=90) for a,r_ in((0,.6),(1.3,.55),(2.5,.62),(3.7,.5),(5,.62),(0,0))]
            if k==1: m.prisma('c_f8d06a',[(0,-1.1),(.85,.8),(-.85,.8)],.14); m.tubo('c_d89a4a',[(-.9,.85,0),(0,1.02,0),(.9,.85,0)],.17,8); [m.cil('c_c8322a',(x,y,.06),.19,.06,12,rx=90) for x,y in((-.35,.45),(.32,.4),(0,-.2))]
            if k==2: m.esf('c_e8dcc8',(0,.1,0),(1.1,.8,.3),18,8,de=0); m.cx('c_f8f0e0',(0,-.95,0),(.55,1.1,.24),b=.1)
            if k==3: m.cil('c_e63946',(0,-1.1,0),.5,1.9,18,r2=.68); m.cil('c_f8f8f4',(0,.8,0),.74,.14,18); m.tubo('c_f8f8f4',[(.1,.9,0),(.25,1.35,0),(.6,1.4,0)],.06,6)
            if k==4: [(m.esf('c_3a5a2a',(x,y,0),(.62,.5,.4),16,10),m.esf('c_c8322a',(x+.45,y+.08,.12),.17,10,8)) for x,y in((-.55,-.35),(.45,.35))]
            if k==5: m.esf('c_e0342a',(0,-.1,0),(1.0,.88,.42),20,12); [m.tubo('c_2f8a3a',[(0,.72,.1),(math.cos(a)*.5,.8+.1*math.sin(a),.25)],.07,5) for a in np.linspace(0,6.28,6)[:-1]]
            if k==6: m.prisma('c_ffd04a',[(-1.2,-.7),(1.2,-.7),(1.2,.2),(-1.2,.75)],.5); [m.esf('c_e0a82a',(x,y,.25),(r_,r_,.06),12,6) for x,y,r_ in((-.6,-.1,.2),(.1,-.35,.15),(.65,-.15,.22))]
            if k==7: m.cil('c_d8a868',(-.95,0,0),.36,1.9,18,rz=-90); [m.cil('c_9a6238',(x,0,0),.13,.5,10,rz=-90) for x in(-1.45,.95)]
    f.__name__='pz_placa%d'%k; mod(f)
for k in range(8): _placa(k)
@mod
def ac_rocha(m): [m.pedra('f_k5_rocha@8a867c',(x,-.4,z),(a,b,a*.9),i+51,2) for i,(x,z,a,b) in enumerate(((0,0,6,4.6),(3.4,1.4,3.4,2.4),(-3,2,3,1.8)))]
