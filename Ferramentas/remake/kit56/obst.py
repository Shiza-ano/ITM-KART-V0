"""Obstáculos ÚNICOS por mapa: Resources/ITM_Teste/ob_<mapa>_<s|b|c|p|r|t>.bytes
s esmagador (5,5 m de largo, base em y=0, haste até 12 m) · b o que cai (~3 m) · c o que atravessa (comprido em z, frente +z) · p fixo (raio 0,75, ~2 m) · r bola (raio 1, centrada) · t explosivo (~1,5 m)"""
import faz; from k56 import *; import sys
O={}
def ob(mapa,p):
    def d(f): O[(mapa,p)]=f; return f
    return d
def usa(m,n,p=(0,0,0),ry=0,e=1,rx=0,rz=0):
    with m.em(p,ry,rx,rz,e): MODELOS[n](m)
TB='f_k5_tabuas@';PN='f_k5_painel@';PD='f_k5_pedra@';RC='f_k5_rocha@';RB='f_k5_reboco@';MM=math
def haste(m,c='m_5a606c',r=.32,n=1): [m.cil(c,(x,2.2,0),r,11,10) for x in((0,) if n==1 else (-1.6,1.6))]
def prensa(m,c1,c2,h=1.6): m.cx(c1,(0,.25,0),(5.5,h,4.3),b=.18); m.cx(c2,(0,0,0),(5.2,.3,4.0),b=.06); m.cx(c2,(0,h+.2,0),(2.4,.5,2.4),b=.1); [m.cx('c_f2b41e' if k%2 else 'c_1a1c20',(-2.45+k*.7,.5,2.16),(.62,.4,.05)) for k in range(8)]; haste(m)
def disco(m,c,r,h,y=0,n=24): m.cil(c,(0,y,0),r,h,n)
def bola(m,mat,n=22,k=14): m.esf(mat,(0,0,0),1,n,k)
def barril(m,c='f_k5_reboco@c8281a',f='c_f2f2ee',s='c_1a1a1e'): m.torno(c,[(.0,0),(.6,0),(.62,.1),(.62,1.4),(.6,1.5),(0,1.5)],n=18); [m.toro(s,(0,y,0),.63,.05,18,6) for y in(.08,.5,1.0,1.44)]; m.torno(f,[(.632,.58),(.632,.94)],n=18); m.prisma('c_1a1a1e',[(0,.92),(.2,.6),(-.2,.6)],.04,(0,0,.64))
def carro(m,cor,L=4.2,w=1.8,h=1.45,teto=True):
    m.cx(cor,(0,.35,0),(w,.62,L),b=.14); m.prisma('v_1c2a38',[(-L*.24,0),(L*.3,0),(L*.17,h-.95),(-L*.13,h-.95)],w*.84,(0,.96,0),ry=90); m.cx(cor,(0,h-.02,-.02*L),(w*.8,.08,L*.3),b=.03)
    for z in(-L*.32,L*.32):
        for x in(-w/2,w/2): m.cil('c_1a1a1e',(x-.1*(1 if x>0 else -1),.34,z),.34,.22,14,rz=-90 if x>0 else 90); m.cil('m_c8ccd2',(x+.12*(1 if x>0 else -1),.34,z),.18,.02,10,rz=-90 if x>0 else 90)
    for x in(-w*.34,w*.34): m.cx('e_fff4d0',(x,.62,L/2),(.32,.16,.05)); m.cx('e_ff2a2a',(x,.62,-L/2),(.32,.14,.05))
def carga(m,cab,caixa,L=8): carro_c(m,cab,caixa,L)
def carro_c(m,cab,caixa,L=8.):
    m.cx(caixa,(0,1.0,-1.1),(2.4,2.5,L-2.4),b=.1); m.cx(cab,(0,.6,L/2-1.0),(2.3,2.1,1.9),b=.22); m.cx('v_1c2a38',(0,1.65,L/2-.08),(2.0,.8,.1)); m.cx('m_3a3e46',(0,.5,0),(1.9,.4,L-.3)); [m.cil('c_1a1a1e',(x*1.2,.5,z),.5,.3,14,rz=-90*x) for x in(-1,1) for z in(-L*.36,-L*.2,L*.34)]; [m.cx('e_fff4d0',(x,.95,L/2-.03),(.4,.22,.06)) for x in(-.8,.8)]
def rodas(m,x,zs,r=.3,c='c_2a2a2e'): [m.cil(c,(s*x,r,z),r,.12,12,rz=-90*s) for s in(-1,1) for z in zs]
def caixote(m,c=TB+'8a5a34',e=TB+'6a4426',s=1.5): m.cx(c,(0,0,0),(s,s,s)); [m.cx(e,(x*s/2,0,z*s/2),(.16,s+.02,.16)) for x in(-1,1) for z in(-1,1)]; [m.cx(e,(0,y,0),(s+.08,.16,s+.08)) for y in(0,s-.16)]
# ---------------------------------------------------------------- Rio (Favela, RioAB)
def pipa_papagaio(m): pass
@ob('Favela','r')
def _(m):
    """bola de futebol de trapos: gomos pretos e brancos"""
    bola(m,'c_f4f2ea'); ph=(1+5**.5)/2
    for v in [(0,a,b*ph) for a in(-1,1) for b in(-1,1)]+[(a,b*ph,0) for a in(-1,1) for b in(-1,1)]+[(b*ph,0,a) for a in(-1,1) for b in(-1,1)]:
        d=A(v,float); d/=np.linalg.norm(d); ry=MM.degrees(MM.atan2(d[0],d[2])); rx=MM.degrees(MM.acos(d[1])); 
        with m.em((0,0,0),ry,rx): m.torno('c_1c1c22',[(.36,.95),(.18,1.004),(0,1.016)],n=5,liso=False)
@ob('Favela','c')
def _(m):
    """mototáxi com colete laranja"""
    m.tubo('m_c8322a',[(0,1.0,-.9),(0,1.1,0),(0,1.15,.6),(0,.9,1.0)],.24,10,raios=[.16,.26,.3,.18]); m.cx('c_1a1a1e',(0,1.18,-.45),(.42,.18,1.2),b=.07); [m.toro('c_1a1a1e',(0,.42,z),.36,.12,20,8,rz=90) for z in(-.95,1.15)]; [m.cil('m_c8ccd2',(-.06,.42,z),.26,.12,12,rz=-90) for z in(-.95,1.15)]; m.cx('m_5a5e66',(0,.4,0),(.4,.5,.6),b=.08); [m.tubo('m_c8ccd2',[(x,.42,1.15),(x,1.1,.85),(x*2.4,1.45,.62)],.045,6) for x in(-.13,.13)]; m.esf('e_fff4d0',(0,1.12,1.02),(.17,.17,.1),10,8); m.tubo('m_9aa0a8',[(.25,.35,.3),(.28,.4,-1.2)],.08,8)
    m.cx('c_2a3a6a',(0,1.3,-.3),(.42,.3,.5),b=.1); m.cx('c_ff8a1a',(0,1.55,-.25),(.54,.72,.36),b=.12,rx=12); m.cx('e_f8f060',(0,1.8,-.03),(.5,.1,.04),rx=12); m.esf('c_1a1a1e',(0,2.5,0),(.25,.28,.27),14,10); m.cx('v_7ab0d8',(0,2.44,.2),(.34,.18,.12),b=.04); [m.tubo('c_ff8a1a',[(s*.3,2.05,-.1),(s*.4,1.65,.25),(s*.32,1.48,.6)],.1,7) for s in(-1,1)]; [m.tubo('c_2a3a6a',[(s*.18,1.35,-.3),(s*.34,1.15,.2),(s*.28,.6,.05)],.12,7) for s in(-1,1)]
O[('RioAB','c')]=O[('Favela','c')]; O[('RioAB','r')]=O[('Favela','r')]
@ob('RioAB','s')
def _(m):
    """laje de betão com ferros à espera, pendurada em cabos"""
    m.cx('f_k5_reboco@b0aca2',(0,0,0),(5.5,.5,4.4),b=.04); [m.cx('f_k5_tijolo@c86a42',(-1.8+i*1.8,.5,0),(1.6,1.2,3.8)) for i in range(3)]; [m.cil('m_6a4a3a',(x,.5,z),.04,1.9,5) for x in(-2.6,-1.3,0,1.3,2.6) for z in(-2.0,2.0)]; [m.tubo('m_3a3a3e',[(x,.5,z),(0,6,0)],.05,5) for x in(-2.6,2.6) for z in(-2,2)]; m.cil('m_3a3a3e',(0,6,0),.09,7,6)
@ob('RioAB','b')
def _(m):
    """caixa de água azul a transbordar"""
    m.torno('c_2a6fc0',[(0,0),(1.15,0),(1.45,1.5),(1.55,1.5),(1.55,1.65),(0,1.65)],n=22); m.torno('c_3a86dc',[(1.6,1.62),(1.55,1.8),(.6,2.05),(0,2.1)],n=22); [m.toro('c_1c55a0',(0,y,0),1.18+y*.19,.04,22,5) for y in(.4,.9)]
@ob('RioAB','p')
def _(m):
    """pilha de grades de cerveja com colunas de som em cima"""
    [m.cx('c_c8281a' if k%2 else 'c_f2b41e',(0,k*.42,0),(1.1,.4,.9),k*7,b=.05) for k in range(3)]; m.cx('c_1c1c22',(0,1.26,0),(.95,1.0,.7),b=.05); [(m.cil('c_5a5a64',(0,y,.33),r,.07,16,rx=90),m.cil('m_9aa0a8',(0,y,.38),r*.42,.05,12,rx=90),m.cil('c_5a5a64',(0,y,-.40),r,.07,16,rx=90),m.cil('m_9aa0a8',(0,y,-.43),r*.42,.05,12,rx=90)) for y,r in((1.62,.30),(2.05,.17))]
@ob('RioAB','t')
def _(m): barril(m,'f_k5_reboco@2a7a3a','c_ffd23f')
# ---------------------------------------------------------------- Porto / Gaia
@ob('Porto','r')
def _(m):
    """pipa de vinho do Porto"""
    m.torno(TB+'9a6238',[(0,-1),(.74,-1),(.9,-.5),(.98,0),(.9,.5),(.74,1),(0,1)],n=22,rz=90); [m.torno('m_3a3c42',[(r+.015,y),(r+.03,y+.05),(r+.015,y+.1)],n=22,rz=90) for r,y in((.8,-.86),(.94,-.35),(.94,.25),(.8,.76))]; [m.cx('c_8a1a2a',(s*1.0,-.18,0),(.02,.36,.9)) for s in(-1,1)]
@ob('Porto','c')
def _(m): usa(m,'pt_metro',(0,-.1,0),0,.42)
@ob('PortoAB','c')
def _(m):
    """elétrico antigo amarelo e branco"""
    m.cx('c_e8b41e',(0,.7,0),(2.3,1.1,7),b=.12); m.cx('c_f8f0dc',(0,1.8,0),(2.28,.95,6.9),b=.05); [m.cx('v_2a3a4a',(s*1.13,1.9,-2.7+k*.9),(.06,.72,.7)) for s in(-1,1) for k in range(7)]; [m.cx('v_2a3a4a',(x,1.9,s*3.45),(.62,.72,.06)) for s in(-1,1) for x in(-.72,0,.72)]; m.cx('c_8a3a22',(0,2.75,0),(2.5,.2,7.3),b=.08); m.cx('c_f8f0dc',(0,2.95,0),(1.4,.3,5),b=.08); m.tubo('m_3a3a3e',[(0,3.2,-.5),(0,4.6,-2.4)],.05,5); m.esf('e_fff4d0',(0,1.25,3.55),(.2,.2,.1),12,8); rodas(m,.9,(-1.8,-1.0,1.0,1.8),.36); m.cx('m_2a2c32',(0,.3,0),(1.9,.4,5.4))
@ob('PortoAB','r')
def _(m): O[('Porto','r')](m)
@ob('PortoAB','s')
def _(m):
    """bloco de granito com azulejo preso por correntes"""
    m.cx(PD+'b8b0a4',(0,0,0),(5.5,1.8,4.3),b=.12); m.cx('f_azulejo',(0,.3,2.16),(4.6,1.2,.06)); m.cx('f_azulejo',(0,.3,-2.16),(4.6,1.2,.06)); [m.tubo('m_3a3c42',[(x,1.7,z),(0,5.4,0)],.07,5) for x in(-2.4,2.4) for z in(-1.8,1.8)]; m.cil('m_3a3c42',(0,5.4,0),.12,8,8)
@ob('PortoAB','b')
def _(m):
    """francesinha gigante com ovo e molho"""
    disco(m,'c_f4f2ec',1.9,.14); disco(m,'c_c84a1a',1.65,.12,.1); m.cx('c_d8a050',(0,.2,0),(2,1.3,1.8),b=.12); m.cx('c_f8c83a',(0,1.4,0),(2.15,.24,1.95),b=.1); [m.cx('c_f8c83a',(x,.9,.98),(.36,.6,.08),b=.03) for x in(-.6,.1,.7)]; m.cx('c_a84a2a',(0,.7,0),(2.06,.2,1.86)); m.torno('c_ffffff',[(.75,1.62),(.5,1.72),(0,1.74)],n=16); m.esf('c_ffb01a',(0,1.72,0),(.34,.24,.34),14,8)
@ob('PortoAB','p')
def _(m):
    """frade de granito com gaivota"""
    m.torno(PD+'c0b8aa',[(.72,0),(.72,.2),(.5,.35),(.44,1.3),(.6,1.4),(.6,1.55),(.3,1.8),(0,1.85)],n=16); m.esf('c_f8f8f6',(0,2.08,0),(.2,.18,.38),12,8); m.esf('c_f8f8f6',(0,2.32,.28),.13,10,8); m.cil('c_f2a81e',(0,2.3,.38),.045,.2,6,rx=90,r2=.005); [m.cx('c_9aa2ac',(s*.18,2.1,-.08),(.05,.14,.5),rz=s*12) for s in(-1,1)]
@ob('PortoAB','t')
def _(m): barril(m,TB+'8a5230','c_8a1a2a','m_3a3c42')
O[('CavesGaia','r')]=O[('Porto','r')]
@ob('CavesGaia','s')
def _(m):
    """lagar: prensa de uvas de madeira com fuso"""
    m.cx(TB+'8a5a34',(0,0,0),(5.5,.7,4.3),b=.06); [m.cx(TB+'6a4426',(x,.7,0),(.4,.35,4.3)) for x in(-2.2,0,2.2)]; m.cx(TB+'9a6a3e',(0,1.05,0),(4.6,.6,1.1),b=.06); m.torno('m_6a6e78',[(.3,1.6)]+[(.3+.07*(k%2),1.6+k*.2) for k in range(52)],n=12); [m.esf('c_5a1a6a',(m.r.uniform(-2.6,2.6),-.02,m.r.uniform(-2,2)),.16,8,6) for _ in range(26)]
@ob('CavesGaia','c')
def _(m):
    """carrinha de caixa aberta carregada de pipas"""
    m.cx('c_2a5a3a',(0,.6,2.6),(2.1,1.7,1.6),b=.25); m.cx('v_2a3a4a',(0,1.5,3.38),(1.8,.6,.08)); m.cx(TB+'8a5a34',(0,.75,-1),(2.3,.16,5.4)); [m.cx(TB+'6a4426',(s*1.1,.9,-1),(.1,.5,5.4)) for s in(-1,1)]; rodas(m,1.0,(-2.4,2.6),.45)
    for z in(-3,-1.6,-.2,1.1): m.torno(TB+'9a6238',[(0,-.95),(.5,-.95),(.64,0),(.5,.95),(0,.95)],(0,1.5,z),16,rz=90); [m.torno('m_3a3c42',[(r,y),(r+.02,y+.08)],(0,1.5,z),16,rz=90) for r,y in((.6,-.5),(.6,.42))]
    [m.esf('e_fff4d0',(x,1.0,3.42),(.16,.16,.08),10,6) for x in(-.7,.7)]
@ob('CavesGaia','p')
def _(m):
    """garrafão empalhado"""
    m.torno('v_2a6a3a',[(0,0),(.7,0),(.78,.6),(.62,1.2),(.22,1.6),(.2,2.0),(.26,2.0),(.26,2.1),(0,2.1)],n=18); m.torno(TB+'c8a060',[(.72,0),(.8,.1),(.86,.55),(.74,1.05),(.7,1.05)],n=18); m.cil('c_c8a878',(0,2.08,0),.17,.2,10); [m.toro('c_a8803c',(0,y,0),r,.05,18,5) for y,r in((.12,.8),(.55,.86),(1.02,.75))]
# ---------------------------------------------------------------- Colgaia, Pizzaria, Arena, Mónaco
def andebol(m,c=(0,0,0),r=1.,n=20):
    """25/12: bola de andebol (a modalidade do Colégio): azul, 12 gomos amarelos, costuras brancas"""
    m.esf('c_1f58c4',c,(r,r,r),n,max(8,n*2//3)); f=(1+5**.5)/2; V=[np.array(v,float)/np.hypot(1,f) for a in(-1,1) for b in(-f,f) for v in((0,a,b),(a,b,0),(b,0,a))]
    for v in V:
        u=np.cross(v,(.31,.87,.13)); u/=np.linalg.norm(u); w=np.cross(v,u); k=lambda q,e:[tuple(np.array(c)+r*e*(lambda p:p/np.linalg.norm(p))(v+q*(u*MM.cos(a)+w*MM.sin(a)))) for a in np.arange(0,6.3,MM.pi/3)]
        P=k(.36,1.03); C=tuple(np.array(c)+r*1.045*v); T=[]
        for a in range(6): t=[C,P[a],P[(a+1)%6]]; T+=t if np.dot(np.cross(np.subtract(t[1],t[0]),np.subtract(t[2],t[0])),v)>0 else [t[0],t[2],t[1]]
        m.tri('c_ffc21e',np.array(T))
        if n>12: m.tubo('c_f6f6f0',P[:6]+[P[0]],.022*r,4)
@ob('Colgaia','r')
def _(m): andebol(m)
@ob('Colgaia','b')
def _(m): andebol(m,(0,1.35,0),1.35)
@ob('Colgaia','c')
def _(m):
    """carrinho de bolas de andebol do ginásio"""
    A_='m_3a6ad8'; [m.tubo(A_,[(x,.45,-1.6),(x,.45,1.6),(x,1.75,1.75),(x,1.75,-1.75),(x,.45,-1.6)],.06,6) for x in(-.95,.95)]; [m.tubo(A_,[(-.95,y,z),(.95,y,z)],.06,6) for y,z in((.45,-1.6),(.45,1.6),(1.75,1.75),(1.75,-1.75))]
    [m.tubo('m_c8ccd2',[(x,.45,z),(x,1.75,z*1.08)],.028,5) for x in(-.95,.95) for z in np.linspace(-1.2,1.2,7)]; [m.tubo('m_c8ccd2',[(x,.45,z),(x,1.75,z*1.09)],.028,5) for z in(-1.6,1.6) for x in(-.5,0,.5)]
    m.cx('m_c8ccd2',(0,.40,0),(1.9,.06,3.2)); rodas(m,.8,(-1.35,1.35),.22)
    r=np.random.default_rng(5); [andebol(m,(x+r.uniform(-.05,.05),y,z),.36,12) for y,Z in((.84,(-1.2,-.4,.4,1.2)),(1.42,(-.85,0,.85)),(1.95,(-.4,.45))) for z in Z for x in((-.46,.46) if y<1.9 else (0,))]
    m.tubo(A_,[(-.7,1.75,-1.75),(-.7,2.1,-2.1),(.7,2.1,-2.1),(.7,1.75,-1.75)],.06,6)
@ob('Colgaia','p')
def _(m):
    """boneco defensor de andebol, de braços no ar"""
    Z='f_k5_reboco@1f58c4'; m.torno('c_1a1a1e',[(0,0),(.68,0),(.70,.10),(.55,.20),(.16,.24)],n=20); m.toro('c_ffc21e',(0,.13,0),.64,.035,24,5); m.cil('m_8a909c',(0,.2,0),.09,.45,10)
    m.torno(Z,[(0,.55),(.30,.58),(.36,.85),(.34,1.2),(.42,1.62),(.36,1.80),(.14,1.88),(0,1.9)],n=20); m.torno('c_ffc21e',[(.368,.86),(.374,.90),(.368,.98)],n=20)
    m.esf('c_e8b48a',(0,2.12,0),(.25,.28,.25),16,12); m.torno('c_ffc21e',[(.256,2.18),(.262,2.22),(.248,2.27)],n=16); [m.esf('c_1a1a1e',(x,2.13,.235),(.032,.045,.02),8,6) for x in(-.09,.09)]; m.cx('c_1a1a1e',(0,1.98,.235),(.14,.03,.02))
    for s_ in(-1,1): m.tubo(Z,[(s_*.36,1.66,0),(s_*.62,1.92,.02),(s_*.62,2.42,.10)],.12,10); m.esf('c_e8b48a',(s_*.62,2.56,.12),(.13,.17,.07),10,8)
    m.cx('c_f6f6f0',(-.02,1.12,.375),(.10,.38,.03)); m.cx('c_f6f6f0',(.07,1.40,.375),(.09,.08,.03)); m.cx('c_f6f6f0',(-.02,1.08,.375),(.26,.07,.03))
@ob('Colgaia','s')
def _(m):
    """o carimbo de FALTA da MJC"""
    MD='f_k5_madeira@8a4a26' if False else 'c_9a5a30'; m.cx('c_c8202a',(0,0,0),(5.5,.35,4.3),b=.08); m.cx('c_2a2c34',(0,.35,0),(5.5,.55,4.3),b=.12); m.cx(MD,(0,.9,0),(5.0,.5,3.8),b=.16); m.torno(MD,[(.95,1.35),(.62,1.7),(.50,2.5),(.72,3.1),(.95,3.5),(.80,4.0),(0,4.2)],n=22); m.toro('m_d8b050',(0,1.62,0),.70,.09,22,8)
    L={'F':((0,.5,.12,1),(.28,.94,.56,.12),(.24,.55,.45,.12)),'A':((0,.45,.12,.9),(.5,.45,.12,.9),(.25,.94,.5,.12),(.25,.45,.5,.12)),'L':((0,.5,.12,1),(.28,.06,.56,.12)),'T':((.25,.5,.12,1),(.25,.94,.62,.12))}
    for z,sg in((2.17,-1),(-2.17,1)):
        for k,q in enumerate('FALTA'):
            for x,y,w,h in L[q]: m.cx('c_f6f6f0',(sg*((k-2)*.95+x*1.0-.25),.40+.46*(y-h/2),z),(w,h*.46,.03))
@ob('Pizzaria','r')
def _(m):
    """almôndega com molho e queijo"""
    m.pedra('f_k5_terra@a85a34',(0,-1,0),(2,2,2),3,2,.12,False,corte=.92); [m.esf('c_c8281a',tuple(A([MM.sin(a)*MM.cos(b),MM.sin(b),MM.cos(a)*MM.cos(b)])*.9),(.3,.24,.3),8,6) for a,b in((0,.6),(2,.2),(4,-.3),(1,-.8),(5.4,1.1),(3,1))]; [m.cx('c_ffd86a',tuple(A([MM.sin(a),MM.cos(a*1.7)*.7,MM.cos(a)])*.86),(.5,.06,.08),a*60,rz=a*40) for a in range(7)]
@ob('Pizzaria','s')
def _(m):
    """rolo da massa gigante preso a dois braços do animatrónico"""
    m.cil(TB+'c89a60',(-2.75,1.1,0),1.1,5.5,20,rz=-90); [m.cil(TB+'8a5a34',(s*2.75,1.1,0),.34,.8,12,rz=-90*s) for s in(-1,1)]; [m.tubo('m_6a6e78',[(s*3.2,1.1,0),(s*3.0,5,0),(s*1.2,12,0)],.24,8) for s in(-1,1)]; [m.esf('c_c8281a',(s*3.0,5,0),.42,10,8) for s in(-1,1)]
@ob('Arena','r')
def _(m): O[('Favela','r')](m)
@ob('Arena','c')
def _(m):
    """maca elétrica do estádio com macas e bandeira"""
    m.cx('c_f4f4f2',(0,.5,.2),(1.7,.5,4.4),b=.16); m.cx('c_1a1a1e',(0,.95,.9),(1.5,.22,.7),b=.08); m.cx('c_1a1a1e',(0,1.1,.55),(1.5,.7,.16),b=.05,rx=-8); m.cx('v_9fc4dc',(0,1.0,2.1),(1.5,.8,.06),rx=-18); [m.cil('m_c8ccd2',(x,.9,z),.035,1.4,6) for x in(-.75,.75) for z in(.3,1.95)]; m.cx('c_f4f4f2',(0,2.28,1.1),(1.8,.1,2.1),b=.04); m.cx('e_ff8a1a',(0,2.38,1.1),(.6,.16,.2)); m.cx('c_e85a1a',(0,1.05,-1.1),(.8,.14,2.2),b=.05); m.cx('c_2aa88a',(0,1.2,-1.1),(.18,.03,.7)); m.cx('c_2aa88a',(0,1.2,-1.1),(.7,.03,.18)); rodas(m,.8,(-1.3,1.6),.36)
@ob('Arena','p')
def _(m):
    """boneco de barreira de treino (três jogadores em chapa)"""
    for x in(-.5,0,.5): m.prisma('c_1a1a1e' if x else 'c_f4f4f2',[(-.22,.15),(.22,.15),(.22,1.35),(.3,1.35),(.3,1.6),(.12,1.75),(-.12,1.75),(-.3,1.6),(-.3,1.35),(-.22,1.35)],.08,(x,0,0)); m.cil('c_d8a078',(x,1.92,-.04),.17,.08,14,rx=90)
    m.cx('m_6a6e78',(0,0,0),(1.6,.15,.6),b=.04)
@ob('Monaco','r')
def _(m):
    """ficha de casino em bola: vermelha com cunhas brancas"""
    for k in range(8):
        with m.em(ry=k*45): m.torno('c_c81a2a' if k%2 else 'c_f8f4ea',[(MM.cos(t),MM.sin(t)) for t in np.linspace(-1.57,1.57,12)],n=4,ang=45)
    m.toro('m_e8c04a',(0,0,0),1.0,.05,32,6)
@ob('Monaco','p')
def _(m):
    """pilha de fichas de casino com dado em cima"""
    [(m.cil(('c_c81a2a','c_1a1a1e','c_2a5ac8','c_1c7a3a')[k%4],(m.r.uniform(-.05,.05),k*.2,0),.7,.18,24),[m.cx('c_f8f4ea',(MM.sin(a)*.69,k*.2+.03,MM.cos(a)*.69),(.2,.12,.06),MM.degrees(a)) for a in np.arange(6)*1.047]) for k in range(6)]; m.cx('c_f8f4ea',(0,1.2,0),(.8,.8,.8),25,b=.1); [m.cil('c_1a1a1e',(0,1.6,0),.09,.42,8,rx=90,ry=25+k*90) for k in range(4)]
# ---------------------------------------------------------------- neve
def neve(m,c='c_eef4fc',s=3): m.pedra(c,(0,-1,0),(2,2,2),s,3,.10,False,corte=.92)
@ob('Evereste','r')
def _(m): neve(m); [m.pedra(RC+'6a6a72',tuple(A(v)*.86),(.3,.26,.3),i+3,1) for i,v in enumerate(((.7,.3,.6),(-.6,.5,.6),(.1,-.6,.8),(-.7,-.4,-.5),(.5,.6,-.6)))]
@ob('Evereste','s')
def _(m):
    """bloco de gelo do glaciar"""
    m.pedra('c_a8d4f4',(0,0,0),(5.6,2.8,4.4),12,2,.16); m.pedra('c_f4faff',(0,2.0,0),(5.0,1.2,3.9),13,2,.12); [m.cil('c_c8e8ff',(-2+k*.8,.35,2.0-(k%3)*.25),.18,.9,6,rx=180,r2=.01) for k in range(6)]; m.cil('m_5a606c',(0,2.8,0),.14,10,6)
@ob('Evereste','b')
def _(m): m.pedra('c_b8dcf8',(0,0,0),(2.6,2.7,2.5),5,2,.2); m.pedra('c_f8fcff',(0,1.9,0),(2.2,1.1,2.1),6,2,.12)
@ob('Evereste','p')
def _(m):
    """garrafas de oxigénio e corda na neve"""
    m.pedra('c_f4f8fe',(0,-.1,0),(1.8,.6,1.7),4,2,.1); [m.torno(c,[(0,.2),(.2,.2),(.2,1.4),(.1,1.6),(.06,1.75),(0,1.75)],(x,0,z),12,rz=q) for x,z,c,q in((-.3,0,'c_f2a81e',6),(.12,.15,'c_c8281a',-4),(.42,-.2,'c_2a7ac8',-12))]; m.toro('c_e85a8a',(.1,.62,.5),.3,.08,16,6,rx=70)
@ob('Evereste','t')
def _(m): barril(m,'f_k5_reboco@d8621a'); m.pedra('c_f8fcff',(0,1.42,0),(1.2,.3,1.2),3,1,.1)
@ob('Natal','r')
def _(m):
    """bola de Natal vermelha com neve e estrela dourada"""
    bola(m,'m_d81a2a'); m.toro('m_f2c84a',(0,0,0),1.0,.05,36,6); [m.esf('c_ffffff',(MM.cos(a)*.93,.38*(1 if k%2 else -1),MM.sin(a)*.93),.07,8,6) for k,a in enumerate(np.arange(12)*.5236)]; m.cil('m_f2c84a',(0,.95,0),.2,.22,12)
@ob('Natal','b')
def _(m):
    """prenda gigante"""
    m.cx('c_1c8a4a',(0,0,0),(2.4,2,2.4),b=.06); m.cx('c_d81a2a',(0,0,0),(.4,2.02,2.42)); m.cx('c_d81a2a',(0,0,0),(2.42,2.02,.4)); m.cx('c_24a05a',(0,1.9,0),(2.56,.36,2.56),b=.05); m.cx('c_d81a2a',(0,1.9,0),(.42,.38,2.58)); m.cx('c_d81a2a',(0,1.9,0),(2.58,.38,.42)); [m.toro('c_e83a4a',(s*.42,2.6,0),.36,.13,16,8,rx=90,rz=s*20) for s in(-1,1)]; m.esf('c_e83a4a',(0,2.36,0),.2,10,8)
@ob('Natal','p')
def _(m):
    """bengala doce espetada na neve"""
    m.pedra('c_f4f8fe',(0,-.1,0),(1.5,.5,1.4),4,2,.1); P=[(0,.1+k*.17,0) for k in range(9)]+[(.38-.38*MM.cos(t),1.46+.38*MM.sin(t),0) for t in np.linspace(.3,3.1,9)]; [m.tubo('c_d81a2a' if k%2 else 'c_fbfbfb',P[k:k+2],.15,10) for k in range(17)]
# ---------------------------------------------------------------- Canyon
@ob('Canyon','r')
def _(m):
    """bola de feno seco (tumbleweed)"""
    r=np.random.default_rng(3); bola(m,'c_8a6a3a',12,8) if 0 else m.esf('c_6a4e2a',(0,0,0),.72,12,8); [m.toro(('c_b8904a','c_a07a3a','c_c8a45a')[k%3],(0,0,0),r.uniform(.78,.98),.035,18,4,rx=r.uniform(0,180),rz=r.uniform(0,180)) for k in range(26)]
@ob('Canyon','b')
def _(m): m.pedra(RC+'b8623c',(0,0,0),(2.9,2.8,2.7),9,2,.22)
def comboio_velho(m):
    m.torno('m_2a2c32',[(0,-2.4),(.85,-2.4),(.85,1.8),(.7,2.0),(0,2.0)],(0,1.7,.6),18,rx=90); m.cx('c_a8281a',(0,1.2,-2.8),(2.2,2.3,2.2),b=.08); m.cx('v_2a3a4a',(0,2.3,-1.68),(1.6,.7,.06)); m.cx('c_2a2c32',(0,3.5,-2.8),(2.6,.2,2.7),b=.06); m.torno('m_2a2c32',[(.26,2.4),(.26,3.3),(.55,3.9),(.5,4.0)],(0,0,1.9),14); m.esf('m_e8b84a',(0,2.55,.3),(.4,.5,.4),12,8); m.prisma('c_a8281a',[(-1.1,.1),(1.1,.1),(0,1.1)],.3,(0,0,3.1)); [m.cx('m_e8b84a',(0,1.0,z),(1.9,.1,.1)) for z in(-1,1.4)]; m.esf('e_fff0c0',(0,2.4,2.7),(.28,.28,.14),12,8); rodas(m,.95,(-3,-1.3,0,1.3),.6,'m_a8281a'); m.cx('m_2a2c32',(0,.7,-.4),(1.7,.4,6.4))
@ob('Canyon','c')
def _(m): comboio_velho(m)
@ob('CanyonAB','c')
def _(m):
    """diligência"""
    m.cx(TB+'a8482a',(0,1.0,0),(1.9,1.5,2.8),b=.2); [m.cx('c_2a1c14',(s*.96,1.65,z),(.04,.65,.7)) for s in(-1,1) for z in(-.7,.7)]; m.cx(TB+'5a3a22',(0,2.5,0),(2.1,.14,3.1),b=.05); [m.cx('f_k5_terra@8a5a34',(x,2.64,z),(.7,.5,.9),x*20,b=.08) for x,z in((-.4,-.7),(.5,.3))]; m.cx(TB+'5a3a22',(0,1.4,1.7),(1.7,.15,.7)); m.cx('m_e8b84a',(0,1.75,1.42),(1.2,.08,.05))
    for z,r in((-1.4,.75),(1.5,.6)):
        for s in(-1,1): m.toro(TB+'6a4426',(s*1.15,r,z),r-.07,.075,22,6,rz=90); [m.tubo(TB+'c8a060',[(s*1.15,r,z),(s*1.15,r+MM.sin(a)*(r-.06),z+MM.cos(a)*(r-.06))],.035,4) for a in np.arange(8)*.785]; m.cil('m_e8b84a',(s*1.1,r,z),.12,.18,8,rz=-90*s)
O[('CanyonAB','r')]=O[('Canyon','r')]
@ob('CanyonAB','s')
def _(m):
    """rochedo atado com cordas"""
    m.pedra(RC+'b8623c',(0,0,0),(5.6,2.7,4.4),14,2,.18); [m.tubo('c_d8b880',[(x*.8,.5,1.5),(x*.8,2.4,1.1),(0,4.4,0)],.07,5) for x in(-1.6,1.6)]; [m.tubo('c_d8b880',[(x*.8,.5,-1.5),(x*.8,2.4,-1.1),(0,4.4,0)],.07,5) for x in(-1.6,1.6)]; m.tubo('c_d8b880',[(0,4.4,0),(0,13,0)],.1,6)
@ob('CanyonAB','b')
def _(m): caixote(m,s=2.2); m.cx('c_c8281a',(0,.8,1.13),(1.2,.6,.05))
@ob('CanyonAB','p')
def _(m): usa(m,'fw_cacto',(0,-.05,0),0,.62)
@ob('CanyonAB','t')
def _(m):
    """molho de dinamite"""
    [m.cil('c_c8281a',(x,0,z),.24,1.35,12) for x,z in((0,0),(.5,0),(-.5,0),(.25,.43),(-.25,.43),(.25,-.43),(-.25,-.43))]; [m.toro('c_e8d8a8',(0,y,0),.76,.05,18,5) for y in(.4,.95)]; m.tubo('c_e8e0d0',[(0,1.3,0),(.1,1.6,.1),(.3,1.75,0)],.04,5); m.esf('e_ffc83a',(.3,1.78,0),.12,8,6)
# ---------------------------------------------------------------- Açores
@ob('Descida','r')
def _(m):
    """queijo de São Jorge a rolar"""
    m.torno('c_d89a2a',[(0,-.55),(.9,-.55),(1,-.45),(1,.45),(.9,.55),(0,.55)],n=30,rz=90); [m.cx('c_f8e8b0',(s*.56,-.3,0),(.03,.6,.8)) for s in(-1,1)]; m.torno('c_c8281a',[(1.005,-.12),(1.005,.12)],n=30,rz=90)
@ob('Descida','s')
def _(m): m.pedra(RC+'6a6a66',(0,0,0),(5.6,2.6,4.4),23,2,.2); m.pedra('f_relva',(0,1.9,0),(4.8,1.0,3.6),24,2,.15); m.cil(TB+'6a4426',(0,2.4,0),.2,10,8)
@ob('Descida','b')
def _(m): m.pedra(RC+'4a4644',(0,0,0),(2.8,2.6,2.6),19,2,.22); [m.pedra('f_relva',(x,1.9,z),(1,.6,1),i+2,1,.1) for i,(x,z) in enumerate(((0,0),(.5,.4)))]
@ob('Descida','c')
def _(m):
    """vaca açoriana (preta e branca)"""
    m.esf('c_f8f6f0',(0,1.55,0),(.72,.72,1.35),16,10); [m.esf('c_1c1a1c',(s*.5,1.7,z),(.3,.42,.45),10,8) for s,z in((1,.5),(-1,-.3),(1,-.8),(-1,.75))]; m.cx('c_f8f6f0',(0,1.75,1.45),(.55,.6,.8),b=.16,rx=-12); m.cx('c_e8a8a0',(0,1.75,1.9),(.46,.36,.3),b=.1); [m.esf('c_1c1a1c',(s*.24,2.12,1.72),.07,8,6) for s in(-1,1)]; [m.cil('c_e8dcc0',(s*.24,2.3,1.35),.07,.3,6,rz=-30*s,r2=.02) for s in(-1,1)]; [m.esf('c_1c1a1c',(s*.42,2.15,1.35),(.2,.09,.12),8,6) for s in(-1,1)]; [m.cil('c_f8f6f0' if z>0 else 'c_1c1a1c',(x,0,z),.15,1.1,8,r2=.2) for x in(-.4,.4) for z in(-.8,.85)]; m.esf('c_f0b0a8',(0,.98,-.5),(.3,.24,.34),10,6); m.tubo('c_1c1a1c',[(0,1.9,-1.3),(0,1.5,-1.55),(0,.8,-1.5)],.05,5); m.toro('c_c8281a',(0,1.72,1.12),.42,.05,14,5,rx=70); m.torno('m_e8b84a',[(.05,.2),(.16,0),(0,0)],(0,1.12,1.3),8)
@ob('Descida','p')
def _(m):
    m.pedra('f_relva',(0,-.05,0),(1.5,1.5,1.5),4,2,.1,corte=.85); r=np.random.default_rng(6)
    for k in range(26): a,b=r.uniform(0,6.28),r.uniform(.1,1.35); m.esf(('c_7a9af0','c_9ab4ff','c_b8a0f0')[k%3],(MM.cos(a)*MM.cos(b)*.7,.68+MM.sin(b)*.72,MM.sin(a)*MM.cos(b)*.7),.19,8,6)
@ob('Descida','t')
def _(m): barril(m)
# ---------------------------------------------------------------- São Paulo
@ob('Paulista','r')
def _(m):
    """bola de trânsito em peças de semáforo e alumínio amolgado"""
    m.pedra('m_b8bcc4',(0,-1,0),(2,2,2),7,2,.2,False,corte=.92); [m.cx(c,tuple(A(d)*.86),(.5,.5,.3),MM.degrees(MM.atan2(d[0],d[2])),b=.05) for c,d in(('e_ff2a2a',(0,0,1)),('e_ffc82a',(.87,0,-.5)),('e_2ae86a',(-.87,0,-.5)))]
@ob('Paulista','c')
def _(m):
    """autocarro urbano articulado"""
    for z in(-3.2,3.2): m.cx('c_c8281a',(0,.45,z),(2.5,2.5,5.6),b=.2); [m.cx('v_1c2a38',(s*1.24,1.5,z-1.9+k*1.25),(.06,.95,1.05)) for s in(-1,1) for k in range(4)]; m.cx('c_f4f4f2',(0,.75,z),(2.54,.3,5.2))
    m.cx('c_2a2a2e',(0,.6,0),(2.2,2.1,1.0)); m.cx('v_1c2a38',(0,1.4,5.98),(2.1,1.1,.08)); m.cx('e_ffb02a',(0,2.55,5.98),(1.7,.25,.08)); [m.cx('e_fff4d0',(x,.75,6.0),(.4,.2,.06)) for x in(-.85,.85)]; rodas(m,1.18,(-4.6,-1.6,4.4),.48)
@ob('Paulista','s')
def _(m): prensa(m,PN+'c8ccd2','m_4a4e58'); [m.cx('v_2a4a6a',(-2+k*1.0,.5,2.2),(.8,1.0,.04)) for k in range(5)]
@ob('Minhocao','c')
def _(m): carro(m,'c_f4f4f2'); m.cx('c_1a1a1e',(0,1.5,-.1),(.8,.2,.3),b=.04); m.cx('e_ffe8a0',(0,1.53,.06),(.6,.12,.02)); m.cx('c_1a1a1e',(.91,.7,0),(.02,.1,3.4)); m.cx('c_1a1a1e',(-.91,.7,0),(.02,.1,3.4))
@ob('Minhocao','r')
def _(m): O[('Paulista','r')](m)
@ob('Minhocao','s')
def _(m): m.cx(RB+'a8a49a',(0,0,0),(5.5,1.7,4.3),b=.1); [m.prisma('c_f2b41e',[(-.3,0),(.1,0),(.5,1.2),(.1,1.2)],.05,(-2.2+k*1.05,.25,2.17)) for k in range(5)]; [m.tubo('m_3a3c42',[(x,1.6,z),(0,5,0)],.06,5) for x in(-2.4,2.4) for z in(-1.8,1.8)]; m.cil('m_3a3c42',(0,5,0),.1,8,8)
@ob('Minhocao','b')
def _(m): m.cx('m_c8ccd2',(0,0,0),(2.3,1.8,1.7),b=.08); m.cil('c_2a2c32',(-.4,.9,.8),.66,.08,20,rx=90); [m.cx('m_9aa0a8',(-.4,.86,.9),(1.2,.05,.04),rz=a) for a in(0,45,90,135)]; [m.cx('c_4a4e58',(.8,.3+k*.2,.86),(.5,.08,.03)) for k in range(6)]
@ob('Minhocao','p')
def _(m): m.torno('c_e8621a',[(.62,0),(.62,.1),(.34,.12),(.14,1.7),(0,1.72)],n=16); [m.torno('c_f8f8f4',[(.34-.2*(y-.12)/1.58+.015,y),(.34-.2*(y+.12)/1.58+.015,y+.24)],n=16) for y in(.5,1.05)]; m.cx('c_1a1a1e',(0,0,0),(1.4,.12,1.4),b=.04); m.esf('e_ffb02a',(0,1.8,0),.13,10,8)
@ob('Minhocao','t')
def _(m): m.torno('c_2a5ac8',[(0,.05),(.42,.05),(.5,.15),(.5,1.0),(.3,1.25),(0,1.25)],n=18); m.torno('c_2a5ac8',[(.34,1.2),(.34,1.45),(.28,1.45)],n=14); m.cil('m_c8a84a',(0,1.2,0),.1,.2,8); m.torno('c_ffd23f',[(.505,.45),(.505,.75)],n=18); m.cil('m_4a4e58',(0,0,0),.44,.08,18)
@ob('25Marco','r')
def _(m):
    """fardo de roupa e tecidos enrolados"""
    cs=['c_e63946','c_ffd23f','c_2f9a4a','c_2a6fdb','c_ff8ad0','c_f4f4f0','c_8a3ab0']; bola(m,'c_d8c8a8',14,10) if 0 else m.esf('c_c8b898',(0,0,0),.86,14,10); [m.toro(cs[k%7],(0,0,0),.86,.13,20,6,rx=k*37,rz=k*61) for k in range(10)]
@ob('25Marco','c')
def _(m):
    """carrinho de carga puxado à mão, cheio de caixas"""
    m.cx(TB+'8a5a34',(0,.6,0),(1.6,.12,3.2)); rodas(m,.85,(0,),.6); [m.tubo('m_6a6e78',[(s*.6,.65,1.5),(s*.6,1.0,2.8)],.05,6) for s in(-1,1)]; m.tubo('m_6a6e78',[(-.6,1.0,2.8),(.6,1.0,2.8)],.05,6); r=m.r
    for y in range(3):
        for z in range(3): [m.cx('f_k5_reboco@'+('c89a60','b8844a','d8ac74')[(x+y+z)%3],(-.4+x*.8,.72+y*.62,-1.0+z*.98),(.74,.6,.92),r.uniform(-5,5),b=.02) for x in range(2)]; m.cx('c_e63946',(0,1.0+y*.62,.0),(1.62,.06,3.0))
@ob('25Marco','s')
def _(m):
    """rolo de tecidos numa caixa de mercadoria pendurada"""
    [m.cil(c,(-2.75,.6+(k%2)*.95,-1.6+k*.8),.62,5.5,16,rz=-90) for k,c in enumerate(('c_e63946','c_ffd23f','c_2a6fdb','c_2f9a4a','c_ff8ad0'))]; m.cx('m_4a4e58',(0,-.05,0),(5.5,.14,4.4)); [m.tubo('m_3a3c42',[(x,.1,z),(0,5,0)],.06,5) for x in(-2.7,2.7) for z in(-2.1,2.1)]; m.cil('m_3a3c42',(0,5,0),.1,8,8)
@ob('Liberdade','r')
def _(m):
    """lanterna de papel redonda"""
    m.torno('e_d8241a',[(MM.cos(t)*(1+.035*(k%2)),MM.sin(t)*.92) for k,t in enumerate(np.linspace(-1.35,1.35,21))],n=26); [m.cil('c_1a1a1e',(0,y,0),.26,.12,14) for y in(-1.0,.88)]; [m.cx('c_ffd23f',(MM.sin(a)*1.02,-.3,MM.cos(a)*1.02),(.12,.6,.04),MM.degrees(a)) for a in(0,1.57,3.14,4.71)]
@ob('Liberdade','s')
def _(m):
    """sino de templo"""
    m.torno('m_6a7a4a',[(0,.15),(2.1,.15),(2.4,0),(2.45,.3),(2.1,.9),(1.9,2.4),(1.5,3.0),(.4,3.3),(0,3.3)],n=26); [m.toro('m_8a9a5a',(0,y,0),r,.09,26,6) for y,r in((.75,2.2),(1.6,2.02),(2.5,1.86))]; m.cx(TB+'a8281a',(0,3.2,0),(5.5,.5,.6),b=.08); m.cil('m_4a4e3a',(0,3.5,0),.2,9,8)
@ob('Liberdade','c')
def _(m):
    """dragão de festa oriental com quatro pares de pernas"""
    P=[(MM.sin(k*.9)*.35,1.6+.3*MM.sin(k*1.1),-3.6+k*.6) for k in range(12)]; m.tubo('c_d8241a',P,.6,12,raios=[.15,.35,.5]+[.6]*7+[.55,.5]); [m.prisma('c_ffd23f',[(-.25,0),(.25,0),(0,.5)],.08,(p[0],p[1]+.5,p[2]),ry=90) for p in P[1:-1]]; h=P[-1]; m.cx('c_d8241a',(h[0],h[1]-.45,h[2]+.5),(1.1,.95,1.2),b=.25); m.cx('c_ffd23f',(h[0],h[1]-.35,h[2]+1.15),(.95,.4,.4),b=.12); [m.esf('c_f8f8f4',(h[0]+s*.36,h[1]+.55,h[2]+.75),.2,10,8) for s in(-1,1)]; [m.esf('c_1a1a1e',(h[0]+s*.36,h[1]+.57,h[2]+.92),.09,8,6) for s in(-1,1)]; [m.tubo('c_ffd23f',[(h[0]+s*.3,h[1]+.5,h[2]+.2),(h[0]+s*.6,h[1]+1.0,h[2]-.1)],.07,5) for s in(-1,1)]; [m.cil('c_ffffff' if k%2 else 'c_1c6a4a',(P[k][0]+s*.25,0,P[k][2]),.12,1.2,8) for k in(2,4,7,9) for s in(-1,1)]
# ---------------------------------------------------------------- Cripto
@ob('BolsaCripto','r')
def _(m): bola(m,'m_e8b42a'); m.toro('m_f8d86a',(0,0,0),1.0,.06,32,6,rx=90); [m.torno('m_f8d86a',[(.62,.86),(.62,.92),(.5,.92),(.5,.86)],n=24,rx=a) for a in(90,-90)]; [m.prisma('m_a87a1a',[(0,.4),(.35,-.1),(.12,-.1),(.12,-.4),(-.12,-.4),(-.12,-.1),(-.35,-.1)],.16,(0,0,s*.93)) for s in(-1,1)]
@ob('BolsaCripto','s')
def _(m):
    """vela vermelha do gráfico (a queda)"""
    m.cx('e_e82a3a',(0,0,0),(5.5,2.6,4.2),b=.12); m.cx('c_8a1420',(0,.3,2.12),(4.8,.2,.04)); m.cx('c_8a1420',(0,2.0,2.12),(4.8,.2,.04)); m.prisma('c_ffffff',[(0,.6),(.7,1.3),(.25,1.3),(.25,1.85),(-.25,1.85),(-.25,1.3),(-.7,1.3)],.06,(0,0,2.13)); m.cx('e_e82a3a',(0,2.6,0),(.35,10,.35))
@ob('BolsaCripto','b')
def _(m): m.cx('m_5a606c',(0,0,0),(2.4,2.2,2.0),b=.12); m.cil('m_8a909c',(0,1.1,1.0),.7,.14,24,rx=90); m.toro('m_c8ccd2',(0,1.1,1.25),.36,.06,18,6,rx=90); [m.cx('m_c8ccd2',(0,1.05,1.25),(.8,.08,.06),rz=a) for a in(0,60,120)]; m.cx('e_2af08a',(.85,1.7,1.0),(.3,.14,.04))
# ---------------------------------------------------------------- Clube e Hospital (salas gigantes)
@ob('ClubeLiteratura','r')
def _(m):
    """novelo de papel amarrotado com corações"""
    m.pedra('a_fffaf0',(0,-1,0),(2,2,2),6,2,.24,False,corte=.92); [m.esf('a_ff6a94',tuple(A(d)*.88),(.18,.18,.18),10,8) for d in((0,0,1),(1,0,0),(-.7,.3,-.6),(0,.95,.2),(.3,-.8,-.5))]
@ob('ClubeLiteratura','s')
def _(m):
    """furador de papel gigante cor-de-rosa"""
    m.cx('a_ff8ab0',(0,1.0,0),(5.5,1.2,4.2),b=.3); m.cx('a_5a6680',(0,.25,0),(5.2,.8,3.8),b=.1); [m.cil('m_c8ccd2',(x,0,0),.4,1,12) for x in(-1.6,1.6)]; m.prisma('a_ff6a94',[(-2.4,0),(2.4,0),(1.9,1.0),(-1.9,1.0)],2.6,(0,2.1,0)); m.cil('a_5a6680',(0,3,0),.25,10,8)
@ob('ClubeLiteratura','c')
def _(m):
    """chá e bolachas num carrinho de livros"""
    m.cx('a_d8a878',(0,.6,0),(2.2,.2,5),b=.06); m.cx('a_d8a878',(0,2.0,0),(2.2,.2,5),b=.06); [m.cx('a_5a6680',(x,.4,z),(.14,2.4,.14)) for x in(-1,1) for z in(-2.4,2.4)]; rodas(m,1.0,(-2,2),.36); [m.cx('a_'+c,(0,.8,-2.1+k*.42),(1.6,1.0+.12*(k%3),.38),b=.04) for k,c in enumerate(['e8607a','5a8ad8','f2c14a','6ab88a','9a78d0','ff9a6a','5ac0c0','e8607a','5a8ad8','f2c14a','6ab88a'])]; m.torno('a_fbfbff',[(0,0),(.5,.05),(.65,.4),(.6,.75),(.2,.9),(0,.95)],(0,2.2,.6),16); m.toro('a_ff9ab8',(0,2.6,1.4),.22,.07,12,6,rz=90); m.torno('a_ff9ab8',[(.52,.2),(.665,.42)],(0,2.2,.6),16); [m.cil('a_e8b070',(x,2.2,-1.2),.35,.14,14) for x in(-.5,.4)]
@ob('Hospital','r')
def _(m):
    """rolo de ligadura em bola"""
    m.esf('c_f4f0e6',(0,0,0),.88,16,12); [m.toro('c_fbf8f0' if k%2 else 'c_e8e2d4',(0,0,0),.86,.12,24,6,rx=k*41,rz=k*67) for k in range(9)]; [m.cx('m_c8ccd2',(0,.1,.99),(.4,.08,.06),rz=30)]
@ob('Hospital','s')
def _(m):
    """carimbo gigante de receitas"""
    m.cx('c_2a6f9a',(0,.3,0),(5.5,1.0,4.2),b=.2); m.cx('c_c82a4a',(0,0,0),(5.1,.32,3.9),b=.04); m.torno(TB+'b8743c',[(1.0,1.3),(.7,2.0),(.6,3.2),(1.1,4.0),(1.1,4.6),(.6,5.0),(.3,5.0)],n=18); m.cil('m_8a909c',(0,4.9,0),.2,8,8)
@ob('Hospital','c')
def _(m):
    """ambulância de brincar"""
    m.cx('c_f8fafa',(0,.55,-.7),(2.3,2.3,4.2),b=.18); m.cx('c_f8fafa',(0,.55,2.0),(2.2,1.3,1.6),b=.2); m.cx('v_2a4a5a',(0,1.65,1.75),(1.9,.75,.9),b=.12); m.cx('c_2aa88a',(0,1.15,-.7),(2.34,.28,4.1)); [m.cx('c_2aa88a',(s*1.16,1.7,-.9),(.03,.8,.26)) for s in(-1,1)]; [m.cx('c_2aa88a',(s*1.16,1.97,-.9),(.03,.26,.8)) for s in(-1,1)]; [m.cx(c,(x,2.85,.9),(.5,.24,.3),b=.05) for x,c in((-.5,'e_ff2a3a'),(.5,'e_2a7aff'))]; rodas(m,1.08,(-1.9,1.9),.45); [m.cx('e_fff4d0',(x,.95,2.8),(.36,.2,.05)) for x in(-.75,.75)]
# ---------------------------------------------------------------- Espaço
@ob('Galactico','r')
def _(m): m.pedra(RC+'8a7ab0',(0,-1,0),(2,2,2),11,2,.2,False,corte=.92); [m.cil('e_58d8ff',tuple(A(d)*.75),.1,.4,6,ry=MM.degrees(MM.atan2(d[0],d[2])),rx=MM.degrees(MM.acos(d[1])),r2=.02) for d in((0,0,1.),(.8,.6,0.),(-.7,-.3,.6),(0,-.8,-.6),(-.3,.7,-.65))]
@ob('Galactico','s')
def _(m): prensa(m,PN+'8a94b0','m_3a4258'); [m.cx('e_4ad0ff',(x,.7,2.2),(1.2,.16,.05)) for x in(-1.7,1.7)]; [m.torno('e_4ad0ff',[(0,0),(.4,.0),(.5,.15)],(x,-.02,z),12) for x in(-1.8,1.8) for z in(-1.2,1.2)]
@ob('Galactico','b')
def _(m): usa(m,'g_capsula',(0,0,0),0,.42)if 'g_capsula' in MODELOS else(m.torno(PN+'c4ccdc',[(0,0),(1.3,.1),(1.4,.4),(.6,2.4),(0,2.6)],n=18),m.cx('v_2a4a6a',(0,1.2,.95),(.7,.6,.3),b=.08,rx=-22),m.torno('c_5a3a2a',[(1.32,0),(1.42,.38)],n=18))
O[('Reentrada','r')]=O[('Galactico','r')]
@ob('Reentrada','s')
def _(m): m.cx(PN+'8a5a4a',(0,0,0),(5.5,2.0,4.3),b=.25); [m.torno('e_ff7a2a',[(0,0),(.7,0),(.9,.4)],(x,-.05,0),16) for x in(-1.5,1.5)]; m.cx('m_3a4258',(0,2,0),(3,.6,3),b=.1); haste(m,'m_3a4258',.4)
@ob('Reentrada','b')
def _(m): m.pedra(RC+'5a4a5a',(0,0,0),(2.8,2.6,2.7),15,2,.2,corte=.8); m.pedra('e_ff6a1a',(0,.12,0),(2.5,2.3,2.4),45,2,.2,corte=.8)
@ob('Reentrada','c')
def _(m):
    """veículo lunar blindado"""
    m.cx(PN+'a8b0c4',(0,.8,0),(2.4,1.0,5),b=.3); m.cx(PN+'c4ccdc',(0,1.7,.6),(1.8,.9,2.4),b=.3); m.cx('v_2a4a7a',(0,1.95,1.75),(1.4,.45,.2),b=.05); m.cil('m_5a6270',(0,2.3,-1.2),.7,.4,14); m.tubo('m_3a4258',[(0,2.6,-1.1),(0,2.9,1.2)],.13,8); rodas(m,1.2,(-1.8,0,1.8),.62,'c_2a2c38'); [m.cx('e_58d8ff',(s*1.21,1.25,0),(.04,.12,4)) for s in(-1,1)]
@ob('Reentrada','p')
def _(m): m.cil('m_4a5268',(0,0,0),.72,.25,12); m.torno(PN+'c4ccdc',[(.4,.25),(.28,1.7),(.5,1.8),(.5,1.95),(0,2.0)],n=12); m.esf('e_ff5a3a',(0,2.15,0),.3,12,8); [m.cx('e_58d8ff',(MM.sin(a)*.4,.6,MM.cos(a)*.4),(.1,.8,.05),MM.degrees(a)) for a in np.arange(4)*1.571]
@ob('Reentrada','t')
def _(m): m.cil('m_3a4258',(0,0,0),.6,.15,12); m.torno('e_4aff9a',[(.42,.15),(.48,.7),(.42,1.25)],n=14); [m.cil('m_5a6270',(MM.sin(a)*.55,.1,MM.cos(a)*.55),.07,1.25,6) for a in np.arange(5)*1.257]; m.cil('m_3a4258',(0,1.25,0),.6,.2,12)
# ---------------------------------------------------------------- Mecha
@ob('Mecha','r')
def _(m): m.pedra(PN+'8a929e',(0,-1,0),(2,2,2),4,2,.06,False,corte=.92); m.toro('e_4ad0ff',(0,0,0),1.0,.07,32,6); m.toro('c_f2b41e',(0,0,0),1.0,.06,32,6,rx=90)
@ob('Mecha','s')
def _(m): prensa(m,PN+'c89a2a','m_3a3e48',1.9); [m.cil('m_8a909c',(x,2.0,z),.22,10,8) for x in(-2.2,2.2) for z in(-1.6,1.6)]
@ob('Mecha','c')
def _(m):
    """empilhador com míssil"""
    m.cx('c_f2b41e',(0,.5,-.8),(1.7,1.0,2.4),b=.14); m.cx('c_1a1a1e',(0,1.45,-1.1),(1.0,.5,.8),b=.08); [m.cx('m_3a3e48',(x,1.4,z),(.1,1.5,.1)) for x in(-.75,.75) for z in(-1.8,.2)]; m.cx('m_3a3e48',(0,2.9,-.8),(1.7,.1,2.2)); [m.cx('m_3a3e48',(x,.3,.6),(.16,2.8,.16)) for x in(-.55,.55)]; [m.cx('m_5a5e68',(x,.7,1.5),(.2,.1,1.9)) for x in(-.55,.55)]; m.torno('c_f4f4f2',[(0,-1.4),(.42,-1.4),(.42,.7),(.25,1.2),(0,1.5)],(0,1.25,1.7),14,rz=-90); m.torno('c_c8281a',[(.43,.5),(.43,.72),(.25,1.21),(0,1.51)],(0,1.25,1.7),14,rz=-90); rodas(m,.8,(-1.6,.2),.36); m.cx('e_ff8a1a',(0,3.0,-.8),(.3,.2,.3))
@ob('Mecha','p')
def _(m): m.cx('m_3a3e48',(0,0,0),(1.4,.3,1.4),b=.08); m.cil(PN+'6a7282',(0,.3,0),.45,1.5,12); m.cx('e_4ad0ff',(0,.8,.44),(.4,.6,.08)); m.cil('c_f2b41e',(0,1.8,0),.55,.2,12); m.esf('e_ff3a2a',(0,2.08,0),.2,10,8)
for k in 'rscp': O[('Autodestruicao',k)]=O[('Mecha',k)]
@ob('Autodestruicao','r')
def _(m): O[('Mecha','r')](m); m.toro('e_ff3a1a',(0,0,0),1.01,.09,32,6,rz=60)
@ob('Autodestruicao','b')
def _(m): m.cx(PN+'5a606c',(0,0,0),(2.8,.8,2.4),12,b=.08,rx=6); m.cx('m_8a5a2a',(.3,.7,0),(.35,.35,3.6),-25,rx=10); m.cx('m_8a5a2a',(-.4,1.0,.2),(3.4,.3,.35),15,rz=12); m.pedra(RB+'8a8a90',(0,.7,-.5),(1.6,1.2,1.4),6,1)
@ob('Autodestruicao','t')
def _(m): barril(m,'f_k5_reboco@f2b41e','c_1a1a1e')
# ---------------------------------------------------------------- Dino vs Magma
@ob('Batalha','r')
def _(m): m.pedra(RC+'4a3c3a',(0,-1,0),(2,2,2),21,2,.16,False,corte=.92); r=np.random.default_rng(2); [m.toro('e_ff6a1a',(0,0,0),.93,.05,20,4,rx=k*47,rz=k*71) for k in range(5)]
@ob('Batalha','b')
def _(m): m.pedra(RC+'4a3836',(0,0,0),(2.8,2.6,2.7),17,2,.2,corte=.8); m.pedra('e_ffa03a',(0,.12,0),(2.66,2.42,2.56),47,2,.2,corte=.8)
@ob('Batalha','s')
def _(m):
    """pata de dinossauro gigante"""
    G='f_k5_rocha@4a8a4a'; m.pedra(G,(0,0,-.3),(4.6,2.2,3.6),8,2,.1); [(m.esf(G,(x,.7,1.5),(.8,.65,1.0),12,8),m.torno('c_f0e8d0',[(.34,0),(.26,.5),(.02,1.1)],(x,.45,2.2),8,rx=80)) for x in(-1.7,0,1.7)]; m.torno(G,[(1.7,1.2),(1.35,3),(1.6,6),(2.2,12)],(0,0,-.5),14)
@ob('RioLava','r')
def _(m): O[('Batalha','r')](m)
@ob('RioLava','s')
def _(m):
    """punho de magma"""
    m.pedra(RC+'4a3432',(0,0,0),(5.4,2.6,4.3),26,2,.12); [m.pedra(RC+'5a3e38',(-1.8+k*1.2,.2,2.0),(1.15,1.7,1.0),k+9,1,.1) for k in range(4)]; [m.cx('e_ff6a1a',(-1.2+k*1.2,.4,2.2),(.12,1.3,.3)) for k in range(3)]; m.torno(RC+'4a3432',[(1.5,2),(1.2,5),(1.6,12)],n=12); m.toro('e_ff7a2a',(0,2.7,0),1.45,.14,16,6)
@ob('RioLava','b')
def _(m): O[('Batalha','b')](m)
@ob('RioLava','p')
def _(m):
    """caveira de dinossauro numa estaca"""
    m.pedra(RC+'4a3c3a',(0,-.1,0),(1.6,.6,1.5),4,1); m.cil(TB+'5a4030',(0,0,0),.12,1.3,8); m.cx('c_e8dcc0',(0,1.2,.1),(.75,.6,.8),b=.16); m.cx('c_e8dcc0',(0,1.15,.7),(.55,.36,.6),b=.1); [m.esf('e_ff6a1a',(s*.24,1.6,.46),.12,8,6) for s in(-1,1)]; [m.cil('c_f8f0dc',(x,1.18,.95),.05,.2,5,rx=180,r2=.005) for x in(-.18,0,.18)]; [m.torno('c_d8c8a0',[(.12,0),(.02,.6)],(s*.3,1.7,0),7,rz=-28*s) for s in(-1,1)]
@ob('RioLava','t')
def _(m):
    """ovo de lava prestes a rebentar"""
    m.torno(RC+'5a3a34',[(0,0),(.45,.05),(.68,.5),(.55,1.1),(.25,1.5),(0,1.58)],n=14); [m.tubo('e_ff7a1a',[(MM.sin(a)*.6,.35,MM.cos(a)*.6),(MM.sin(a+.4)*.62,.7,MM.cos(a+.4)*.62),(MM.sin(a+.1)*.46,1.2,MM.cos(a+.1)*.46)],.05,5) for a in range(6)]
# ---------------------------------------------------------------- Espectro
@ob('Espectro','r')
def _(m):
    """crânio do Espectro com cristais"""
    m.esf('c_c8bce0',(0,.1,0),(.95,.9,.95),20,14); m.cx('c_c8bce0',(0,-.85,.35),(1.0,.5,.8),b=.14); [m.esf('c_1a1028',(s*.36,.1,.74),(.27,.3,.22),12,8) for s in(-1,1)]; [m.esf('e_e08aff',(s*.36,.1,.9),.09,8,6) for s in(-1,1)]; m.prisma('c_1a1028',[(0,-.05),(.13,-.32),(-.13,-.32)],.3,(0,0,.85)); [m.cx('c_1a1028',(-.35+k*.175,-.8,.76),(.035,.3,.03)) for k in range(5)]; [m.cil('e_b04aff',(x,.85,z),.13,.5,6,rz=q,r2=.01) for x,z,q in((0,-.2,0),(.4,-.2,-25),(-.4,-.2,25))]
@ob('Espectro','s')
def _(m):
    """lápide-guilhotina com correntes e runas acesas"""
    m.cx(PD+'5a4c80',(0,.5,0),(5.5,1.8,4.0),b=.15); m.prisma('m_8a7ab0',[(-2.6,.6),(2.6,.6),(2.6,.25),(0,0),(-2.6,.25)],3.6); [m.cx('e_c46aff',(-1.8+k*1.2,1.0,2.02),(.5,.7,.05),b=.02,rz=45*(k%2)) for k in range(4)]; [m.toro('m_4a4260',(s*2,2.6+k*.75,0),.3,.09,12,6,rx=90,ry=90*(k%2)) for s in(-1,1) for k in range(13)]
O[('EspectroAB','r')]=O[('Espectro','r')]
@ob('EspectroAB','s')
def _(m):
    """mão esquelética que bate na pista"""
    C_='c_c8bce0'; m.pedra(C_,(0,.2,-.6),(3.6,1.2,2.4),5,2,.08); [m.tubo(C_,[(x,.8,.4),(x*1.25,1.2,1.3),(x*1.4,.25,2.2)],.34,8,raios=[.4,.36,.14]) for x in(-1.7,-.6,.6,1.7)]; m.tubo(C_,[(1.6,.7,-1),(2.6,.8,-.2),(2.7,.2,.7)],.34,8,raios=[.4,.34,.14]); [m.tubo(C_,[(x,.8,-1.2),(x*.7,5,-1.0),(x,12,-.6)],.42,8) for x in(-.6,.6)]; m.toro('e_b04aff',(0,1.6,-1.1),1.2,.13,20,6)
@ob('EspectroAB','b')
def _(m): m.cx(PD+'5a4c80',(0,0,0),(2.6,.5,1.6),b=.1); m.cx(PD+'6e6494',(0,.5,0),(2.0,1.7,.6),b=.1); m.cil(PD+'6e6494',(0,2.2,-.28),.99,.56,20,rx=90); m.cx('e_c46aff',(0,1.0,.32),(.18,1.3,.05)); m.cx('e_c46aff',(0,1.75,.32),(.8,.18,.05)); [m.cil('e_c46aff',(x,.3,z),.2,1.2,6,rz=q,r2=.02) for x,z,q in((-1.1,.5,18),(1.1,.4,-18))]
@ob('EspectroAB','p')
def _(m):
    """candelabro com velas roxas"""
    m.torno('m_3a3050',[(.6,0),(.6,.12),(.16,.25),(.1,1.2),(.2,1.3),(0,1.35)],n=12); [m.tubo('m_3a3050',[(0,1.1,0),(s*.4,1.05,0),(s*.6,1.4,0)],.06,6) for s in(-1,1)]; [(m.cil('c_e8dcf8',(x,y,0),.1,.4,8),m.cil('e_d06aff',(x,y+.42,0),.09,.28,7,r2=.005)) for x,y in((-.6,1.4),(0,1.35),(.6,1.4))]
@ob('EspectroAB','t')
def _(m): m.cx('m_2a2240',(0,0,0),(1.3,.2,1.3),b=.05); m.torno('e_b04aff',[(.5,.2),(.62,.7),(.35,1.3),(0,1.6)],n=6,liso=False); [m.cil('m_4a3a6a',(x,.1,z),.06,1.3,6,rz=x*-14) for x in(-.55,.55) for z in(-.55,.55)]
def fazer_obs(f=None):
    for (mp,p),fn in O.items():
        if f and not any((mp+'_'+p).startswith(q) for q in f): continue
        m=Mod(sum(map(ord,mp+p))); fn(m); print(mp,p,*m.gravar(f'{mp}_{p}','ob_'))
if __name__=='__main__': fazer_obs(sys.argv[1].split(',') if len(sys.argv)>1 else None)
