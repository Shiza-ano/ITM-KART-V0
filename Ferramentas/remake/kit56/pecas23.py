"""Peças novas dos mapas refeitos em 22/12 à noite: Mónaco, Arena, Ribeira de Gaia, Jardim do Morro, Pizzaria, Dino vs Magma."""
from k56 import *
from colegio56 import texto
import gente56 as g
# ================================================= MÓNACO
def bancada(m,w,filas,cor,cob=True):
    for i in range(filas): m.cx('f_betao@e0dcd4',(0,0,-i*.85),(w,.6+i*.45,.86)); m.cx('c_'+cor if i%2 else 'c_f4f4f2',(0,.6+i*.45,-i*.85-.1),(w-.6,.08,.42))
    for i in range(filas):
        for k in range(int(w/1.1)-1):
            if m.r.random()<.42: g.pessoa(m,-w/2+1+k*1.1,-i*.85-.1,0,2,y=.68+i*.45)
    z=-filas*.85; h=.6+filas*.45
    if cob:
        for k in range(int(w/6)+1): x=-w/2+.3+k*(w-.6)/int(w/6); m.tubo('c_f4f4f4',[(x,0,z),(x,h+3,z-.2),(x,h+3.6,1)],.11,6)
        for s in(1,-1): m.quad('c_'+cor if s>0 else 'c_e8e8e8',*[(w/2,h+3.7,1.2),(w/2,h+3.1,z-.4),(-w/2,h+3.1,z-.4),(-w/2,h+3.7,1.2)][::s])
        m.cx('c_f4f4f2',(0,h+3.4,1.2),(w,.5,.08))
@mod
def mc_bancada(m): bancada(m,18,6,'c8202e')
@mod
def mc_box(m):
    """boxes do Grande Prémio: 24 m, garagens em baixo, varanda e vidro em cima (frente +z)"""
    w=24; m.cx('f_k5_reboco@f2f0ea',(0,0,-5),(w,4.2,.3)); m.cx('c_e4e0d8',(0,4.2,-2.5),(w,.4,7)); [m.cx('c_f4f2ec',(-w/2+k*4,0,-1.6),(.35,4.2,6.6)) for k in range(7)]
    for k in range(6):
        x=-w/2+2+k*4; c='c_'+['c8202e','1a2a5a','e8882a','1c8a7a','f0f0f0','e8c82a'][k]; m.cx(c,(x,3.4,1.72),(3.6,.75,.1)); m.cx(c,(x,0,-4.7),(3.6,2.6,.2)); m.cx('c_c8202e',(x-1.2,0,-3.8),(.9,1.1,.6),b=.05); m.cx('c_2a2c32',(x+1.1,0,-3.4),(.8,.9,.8),b=.05); [m.toro('c_1a1a1e',(x+.9,.18+j*.3,-1.6),.32,.14,12,6) for j in range(3)]; g.pessoa(m,x,-.6,m.r.uniform(-60,60),0,['c8202e','1a2a5a','e8882a','1c8a7a','f0f0f0','e8c82a'][k])
    m.cx('v_33485a',(0,4.6,-3),(w-.4,2.8,4)); [m.cx('c_f4f2ec',(-w/2+k*3,4.6,-.98),(.16,2.8,.12)) for k in range(9)]; m.gradeamento('m_c8ccd2',w,1.0,(0,4.6,.9)); m.cx('c_f4f2ec',(0,7.4,-2.4),(w+.8,.4,7.6),b=.1); m.cx('c_c8202e',(0,7.8,1.0),(w*.6,1.2,.2)); texto(m,'c_ffffff','GRANDE PRÉMIO',(0,8.0,1.14),.8) if 0 else texto(m,'c_ffffff','MONACO GP',(0,8.0,1.14),.8)
@mod
def mc_tunel(m):
    """8,3 m do túnel junto ao mar: terra do lado +x, colunas abertas para o mar do lado -x; a pista corre em z"""
    L=8.3; m.cx('f_betao@c8c4bc',(9.2,0,0),(1.6,6.2,L)); m.cx('c_e8d23a',(8.36,.9,0),(.08,.35,L)); m.cx('c_f4f4f0',(8.37,0,0),(.06,.9,L)); m.cx('f_betao@b8b4ac',(0,6.0,0),(20,.9,L)); m.cx('f_k5_reboco@e8dcc4',(0,6.9,0),(20.4,1.5,L)); m.cx('c_f4efe2',(-10.1,8.3,0),(.5,.3,L)); m.cx('c_f4efe2',(-9.4,0,0),(.7,1.0,L)); m.cx('f_betao@d8d4ca',(-9.2,0,0),(1.3,6.0,1.1),b=.08)
    m.cx('e_fff0c8',(-3.5,5.86,0),(.5,.14,4.5)); m.cx('e_fff0c8',(3.5,5.86,0),(.5,.14,4.5)); m.gradeamento('c_f4f4f2',L,1.0,(-9.6,8.4,0),90); [m.esf('f_k5_pedra@4f8a3a',(8.6-k*2.2,8.6,-2+2*(k%3)),(.8,.7,.8),8,5) for k in range(3)]
@mod
def mc_cais(m):
    """10 m de cais de iates: muro de pedra, passadeira de madeira para o mar (-z) e cabeços"""
    m.cx('f_k5_pedra@d8ccb4',(0,-4,0),(10,4.15,1.6)); m.cx('f_k5_tabuas@b08a5a',(0,-.35,-6.5),(1.8,.18,12)); [m.cil('f_k5_tabuas@6a4a2a',(x,-4,z),.16,4.2,8) for x in(-.8,.8) for z in(-3,-7.5,-12)]; [m.cil('c_2a2c34',(x,.15,.1),.18,.5,10) for x in(-3.5,3.5)]; [m.esf('c_2a2c34',(x,.7,.1),(.28,.12,.28),10,5) for x in(-3.5,3.5)]; m.cx('c_f4f4f2',(1.0,-.17,-11),(.3,.9,.3)); m.cx('e_fff0c8',(1.0,.73,-11),(.22,.2,.22))
@mod
def mc_piscina(m):
    """piscina olímpica ao ar livre do porto, com espreguiçadeiras, chapéus e prancha"""
    m.cx('f_azulejo_balneario@f4f0e4',(0,0,0),(18,.5,36)); m.cx('v_2ab4e0',(0,.42,0),(11,.12,27)); [m.cx('c_f4f4f4',(-5.5+i*1.57,.52,0),(.1,.05,27)) for i in range(8)]; m.cx('c_f8f8f4',(0,.5,13.8),(11.6,.12,.6)); m.cx('c_f8f8f4',(0,.5,-13.8),(11.6,.12,.6)); 
    m.tubo('c_f4f4f2',[(0,.5,16.6),(0,4.5,16.2)],.25,8); m.cx('c_2a6fdb',(0,4.5,14.6),(1.0,.14,4)); 
    for i in range(9):
        for s in(-1,1): z=-14+i*3.5; m.cx('c_f4f4f2',(s*7.2,.8,z),(2.0,.1,.7),b=.03); m.cx('c_f4f4f2',(s*8.0,.85,z),(.1,.6,.7),rz=s*-25); (m.cil('c_f4f4f2',(s*7.4,.5,z+1.2),.04,2.4,6),m.torno('c_'+('c8202e' if i%2 else 'f8f4e8'),[(1.3,0),(.0,.55)],(s*7.4,2.6,z+1.2),8),m.torno('c_e8e4d8',[(0,.52),(1.28,-.02)],(s*7.4,2.6,z+1.2),8)) if i%2==0 else g.pessoa(m,s*7.2,z,90*s,2,y=.9)
@mod
def mc_palacio(m):
    """palácio no alto do rochedo: ameias, torres redondas, relógio e bandeira"""
    P='f_k5_reboco@f0dcb8'; Q='f_k5_pedra@d8c4a0'
    m.predio(44,12,16,lambda l,L:dict(mat=P,vaos=[(L/9*i+1.2,y,L/9-2.4,2.6) for i in range(9) for y in(1.4,6.6)] if l==0 else [],esp=.3,moldura='c_f8f0dc',barras=(1,2)) ); m.telhado4('f_telha',44,16,3.4,(0,12,0),.7)
    for x,h in((-25,18),(25,18),(9,22)): m.torno(Q,[(3.6,0),(3.3,h),(3.9,h+.4),(3.9,h+1.4)],(x,0,2),14); [m.cx(Q,(x+3.6*math.cos(a),h+1.4,2+3.6*math.sin(a)),(1.1,1.1,1.1),ry=-math.degrees(a)) for a in np.arange(0,6.28,.785)]; [m.cx('v_2a3a48',(x+(0),4+k*4,5.45),(.7,1.8,.3)) for k in range(int(h/4.5))]
    m.cil('m_c8ccd2',(9,23,2),.1,7,6); m.cx('c_c8202e',(7.6,28.3,2),(2.8,.9,.05)); m.cx('c_ffffff',(7.6,27.4,2),(2.8,.9,.05)); m.cil('c_f8f4e8',(9,15.5,5.5),1.4,.2,18,rx=90)
# ================================================= ARENA
NOM=[('PADARIA','c8202e','f8f0d8'),('BAR DO ZÉ','2a6a3a','f4d03a'),('MERCADO','1a4a9a','ffffff'),('LANCHES','e8882a','ffffff'),('AÇAÍ','6a2a8a','ffffff'),('PIZZARIA','1c1c20','f4d03a')]
from colegio56 import FN; FN['Í']='1 1 1 1 1'
def _sob(k):
    def f(m):
        """sobrado de bairro: loja em baixo com toldo, casa em cima, caixa de água e antenas"""
        r=m.r; w=[8,9,10,8,9,11][k]; nm,c1,c2=NOM[k]; P='f_k5_reboco@'+['f0e0c0','d8e4d0','f4c8a8','c8d8ec','f0b8b8','e8e4dc'][k]
        m.predio(w,7.4,10,lambda l,L:dict(mat=P,vaos=[(.5,.1,L*.55-.6,2.7,'v'),(L*.62,.05,1.4,2.6,'p','m_8a8e96')]+[(L/3*i+L/6-.75,4.7,1.5,1.4) for i in range(3)] if l==0 else ([(L/2-.6,4.8,1.2,1.2)] if l in(1,3) else []),esp=.2,moldura='c_f4f0e6',barras=(1,0)))
        m.cx('c_'+c1,(0,3.0,5.12),(w-.3,.85,.2)); texto(m,'c_'+c2,nm,(0,3.15,5.25),.52)
        for i in range(int(w*2)): x=-w/2+.25+i*.5; q='c_'+(c1 if i%2 else 'f8f8f4'); m.quad(q,(x+.25,2.95,5.1),(x+.25,2.5,6.3),(x-.25,2.5,6.3),(x-.25,2.95,5.1)); m.quad(q,(x-.25,2.94,5.1),(x-.25,2.49,6.3),(x+.25,2.49,6.3),(x+.25,2.94,5.1))
        m.cx('f_betao@d0ccc4',(0,7.4,0),(w+.2,.25,10.2)); [m.cx(P,(x,7.6,z),(a,.8,b)) for x,z,a,b in((0,5,w+.1,.18),(0,-5,w+.1,.18),(-w/2,0,.18,10),(w/2,0,.18,10))]; m.torno('c_2a6ab8',[(1.0,0),(1.15,1.2),(.9,1.35),(0,1.5)],(w*.25,7.65,-2),14); m.tubo('m_8a8e96',[(-w*.3,7.6,-1),(-w*.3,10.2,-1)],.03,4); [m.cx('m_8a8e96',(-w*.3,9.2+i*.3,-1),(1.0-.2*i,.03,.03)) for i in range(4)]
        for x,z in((w*.32,5.7),(-w*.3,5.8)): m.cx('c_f4d03a',(x,0,z),(.7,.72,.7),b=.05); [m.cx('c_c8202e',(x+s*.75,0,z),(.4,.42,.4),b=.03) for s in(-1,1)]
        g.pessoa(m,-w*.3+.8,6.0,-90,2,y=.42); m.cx('c_1c2a44' if k%2 else 'c_c8ccd0',(w/2-.7,3.95,5.15),(.8,.55,.35),b=.04)
    f.__name__='sp_loja%d'%k; mod(f)
for k in range(6): _sob(k)
@mod
def ar_topo(m):
    """topo aberto do estádio (norte/sul): bancada baixa sem cobertura, 24 m"""
    r=m.r; w=24
    for i in range(16):
        m.cx('f_betao@d4d0cc',(0,0,-i*.95),(w,1.4+i*.5,.96))
        for k in range(38):
            x=-w/2+.6+k*.62
            if abs(abs(x)-6)<.6: continue
            y=1.4+i*.5; m.cx('c_f4f4f4' if (i//4)%2 else 'c_1c1c20',(x,y,-i*.95-.1),(.46,.36,.1))
            if r.random()<.7: m.cx('c_'+r.choice(['1c1c20','f4f4f4','f4f4f4','2a2a30']),(x,y+.1,-i*.95+.05),(.4,.5,.28)); m.cx('c_'+r.choice(['c98a62','8a5a3a','e8b48a','5a3a28']),(x,y+.6,-i*.95+.05),(.24,.26,.24))
    m.cx('c_f2f0ee',(0,0,-15.6),(w,10.6,.5)); [m.tubo('c_c8ccd2',[(x,0,-15.9),(x,10,-15.9)],.12,5) for x in(-11,-4,4,11)]
    for x in(-7,7): m.cil('c_f4f4f4',(x,9.4,-15),.05,5,6); m.cx('c_1c1c20',(x+1.3,12.6,-15),(2.5,1.6,.05)); m.cx('c_f4f4f4',(x+1.3,13.1,-15),(2.5,.5,.07))
@mod
def ar_led(m):
    """fachada nascente: painel de vidro/LED gigante de 72 m, todo branco à volta (frente +z)"""
    w=72; m.cx('c_f6f6f8',(0,0,-3),(w,27,5),b=.6); m.cx('c_14161c',(0,4.5,-.3),(w-6,18,.4)); 
    for i in range(22):
        for j in range(6): m.cx(m.r.choice(['e_ffffff','e_dfe6f0','c_2a2e38','c_2a2e38','e_b8c8e0']) if abs(i-10.5)>5.4 else 'c_1c2028',(-31.5+i*3,5+j*2.9,-.06),(2.8,2.7,.06))
    with m.em((0,8.6,0)):   # bola de futebol estilizada (desenho próprio) no centro do painel
        m.cil('e_ffffff',(0,4.6,.02),5.6,.1,32,rx=90); m.cil('c_14161c',(0,4.6,.08),1.7,.1,5,rx=90); [m.cil('c_14161c',(math.sin(a)*4.3,4.6+math.cos(a)*4.3,.08),1.05,.08,5,rx=90) for a in np.arange(0,6.28,1.2566)]
    m.cx('v_4a5a6a',(0,0,-.3),(w-4,3.9,.6)); [m.cx('c_f6f6f8',(-33+k*6,0,.1),(.5,4.4,.6)) for k in range(12)]; m.cx('c_f6f6f8',(0,4.0,1.4),(w,.4,4),b=.1)
# ================================================= RIBEIRA DE GAIA
def _cave(k):
    nm,c=(('CAVES SANTOS','f4f0e4'),('CAVES PINTO','e8c86a'),('CAVES MOURÃO','f0b48a'))[k]
    def f(m):
        """cave de vinho do Porto: três naves de telha com o nome no telhado (30 x 26), frente +z para o rio"""
        P='f_k5_reboco@'+c
        for i,x in enumerate((-10,0,10)):
            with m.em((x,0,0)):
                m.predio(10,6.4,26,lambda l,L:dict(mat=P,vaos=[(L/2-1.7,.05,3.4,4,'p','f_k5_tabuas@7a2430' if i!=1 else 'f_k5_tabuas@24543f')] if l==0 else [],esp=.4,moldura='f_granito@d8d0c0')); m.telhado2('f_telha',26,10,3.0,(0,6.4,0),.35,P,ry=90); m.cil('v_5a4a3a',(0,7.4,13.02),.75,.08,16,rx=90); m.toro('f_granito@d8d0c0',(0,7.4,13.06),.85,.12,16,6,rx=90)
        m.cx('f_k5_reboco@7a2430',(0,9.8,11.6),(29,.25,.3)); [m.cx('m_4a4c52',(x,8.4,11.3),(.14,4,.14)) for x in(-13,-6.5,0,6.5,13)]; texto(m,'c_ffffff',nm,(0,10.1,11.6),2.6 if len(nm)<12 else 2.3,.3)
        for x in(-14.2,14.2,-5,5): m.torno('f_k5_tabuas@9a6238',[(.42,0),(.52,.5),(.42,1.05),(0,1.05)],(x,0,14),12); m.torno('m_3a3c42',[(.5,.24),(.52,.3)],(x,0,14),12)
    f.__name__='gr_cave%d'%k; mod(f)
for k in range(3): _cave(k)
@mod
def gr_esplanada(m):
    """esplanada do cais: estrado de madeira, 4 chapéus brancos quadrados, mesas com gente e floreiras (12 x 6)"""
    m.cx('f_k5_tabuas@b8905a',(0,0,0),(12,.16,6))
    for x in(-3,3):
        for z in(-1.4,1.4):
            m.cil('c_8a6a44',(x,.16,z),.05,2.7,6); P=[(x+1.5,2.7,z+1.4),(x+1.5,2.7,z-1.4),(x-1.5,2.7,z-1.4),(x-1.5,2.7,z+1.4)]
            for i in range(4): a,b=P[i],P[(i+1)%4]; m.tri('c_fbf8f0',[a,b,(x,3.25,z)]); m.tri('c_e4e0d4',[b,a,(x,3.2,z)]); m.quad('c_f4f0e4',(a[0],2.48,a[2]),(b[0],2.48,b[2]),b,a); m.quad('c_f4f0e4',b,a,(a[0],2.48,a[2]),(b[0],2.48,b[2]))
            m.cil('c_f4efe4',(x+.75,.86,z),.5,.05,14); m.cil('m_4a4c52',(x+.75,.16,z),.05,.7,6)
            for s in(-1,1): m.cx('c_c89a5a',(x+.75,.16,z+s*.85),(.45,.46,.45),b=.03); m.cx('c_c89a5a',(x+.75,.62,z+s*1.06),(.45,.42,.05)); (g.pessoa(m,x+.75,z+s*.85,180 if s>0 else 0,2,y=.62) if m.r.random()<.7 else 0)
            m.torno('v_a83a4a',[(.03,0),(.006,.02),(.006,.09),(.04,.13),(.035,.2)],(x+.6,.91,z+.1),8)
    for x in(-5.6,5.6): m.cx('f_k5_tabuas@6a4426',(x,.16,0),(.5,.55,5),b=.03); [m.esf('c_'+q,(x,.85,-2+i*.8),(.32,.28,.32),7,5) for i,q in enumerate(('5a8a3a','c8384a','5a8a3a','e88ab0','5a8a3a','f4d03a'))]
@mod
def gr_gradeamento(m):
    """gradeamento do cais com cadeados do amor (8 m) e bóia"""
    for y in(.12,.55,1.02): m.cx('m_6a7078',(0,y,0),(8,.05,.05))
    for k in range(5): m.cx('m_4a5058',(-4+k*2,0,0),(.09,1.1,.09))
    for i in range(27): m.cx('m_6a7078',(-3.9+i*.3,.12,0),(.02,.9,.02))
    for _ in range(46): x,y=m.r.uniform(-3.8,3.8),m.r.choice((.42,.89)); m.cx('m_'+m.r.choice(['c8a03a','c8384a','2a6fdb','c8ccd2','e88ab0']),(x,y-.02,m.r.choice((-.05,.05))),(.09,.1,.05)); 
    m.toro('c_e85a2a',(2.9,.6,.1),.32,.09,14,6,rx=90)
@mod
def gr_turismo(m):
    """barco de passeio das seis pontes (branco e azul, 20 m ao longo de z)"""
    sec=lambda z:2.6*(1-max(0,(z-4)/6.5)**2)*(1-.12*max(0,(-z-6)/4)); Z=np.linspace(-10,10.3,15)
    for a,b in zip(Z,Z[1:]):
        for s in(1,-1): q=[(s*sec(a),1.5,a),(s*sec(b),1.5,b),(s*sec(b)*.75,-.6,b),(s*sec(a)*.75,-.6,a)]; m.quad('c_f4f6f8',*(q if s>0 else q[::-1])); q=[(s*(sec(a)+.03),1.5,a),(s*(sec(b)+.03),1.5,b),(s*(sec(b)+.03),1.1,b),(s*(sec(a)+.03),1.1,a)]; m.quad('c_1e5aa8',*(q if s>0 else q[::-1]))
        m.quad('f_k5_tabuas@c8a878',(sec(a),1.3,a),(-sec(a),1.3,a),(-sec(b),1.3,b),(sec(b),1.3,b))
    m.quad('c_f4f6f8',(sec(-10),1.5,-10),(sec(-10)*.75,-.6,-10),(-sec(-10)*.75,-.6,-10),(-sec(-10),1.5,-10)); m.cx('v_5a8aa8',(0,1.3,-2.5),(4.4,1.7,11)); [m.cx('c_f4f6f8',(x,1.3,z),(.14,1.75,.14)) for x in(-2.2,2.2) for z in np.arange(-8,3.1,1.83)]; m.cx('c_f4f6f8',(0,3.0,-2.5),(4.9,.22,11.6),b=.06); m.gradeamento('m_c8ccd2',11,.9,(2.35,3.2,-2.5),90); m.gradeamento('m_c8ccd2',11,.9,(-2.35,3.2,-2.5),90)
    for i in range(12): g.pessoa(m,m.r.uniform(-1.7,1.7),-7.5+i*.85,m.r.uniform(0,360),0,y=3.2)
    m.cx('c_f4f6f8',(0,3.2,3.2),(2.6,1.9,1.8),b=.1); m.cx('v_33485a',(0,4.0,3.6),(2.64,.7,1.2))
# ================================================= JARDIM DO MORRO
@mod
def jm_catenaria(m):
    """pórtico da catenária do metro no tabuleiro de cima (vão 17 m), com cabos (24 m ao longo de z)"""
    V='c_4a5a58'
    for s in(-1,1): m.tubo(V,[(s*8.4,0,0),(s*8.4,5.2,0),(s*7.2,6.9,0),(s*4,7.8,0),(0,8.05,0)],.13,6); m.tubo(V,[(s*8.4,4.4,0),(s*5.4,7.4,0)],.07,5); m.tubo('c_1a1c22',[(s*2,6.6,-12),(s*2,6.3,0),(s*2,6.6,12)],.025,3); m.tubo(V,[(s*2,8.0,0),(s*2,6.3,0)],.04,4); m.cx('c_4a5a58',(s*8.4,0,0),(.5,.3,.5)); m.cx('e_ffe8b8',(s*7.6,5.6,0),(.3,.35,.3))
@mod
def jm_candeeiro(m):
    m.torno('c_1e2a2a',[(.22,0),(.2,.4),(.09,.6),(.06,3.4)],n=10); m.tubo('c_1e2a2a',[(-.55,3.4,0),(0,3.6,0),(.55,3.4,0)],.04,5)
    for x in(-.55,0,.55): m.torno('e_ffe6b0',[(.1,0),(.18,.32),(.05,.45)],(x,3.4 if x else 3.75,0),8); m.torno('c_1e2a2a',[(.21,.0),(0,.16)],(x,3.82 if x else 4.17,0),8)
@mod
def jm_coreto(m):
    """coreto do jardim: base de granito, colunas de ferro verdes e cúpula"""
    m.torno('f_granito@d8d4cc',[(3.8,0),(3.8,1.0),(0,1.0)],n=8,liso=False); m.cx('f_granito@c8c4bc',(0,0,3.9),(2,.5,1.0)); [m.cil('c_2a5a4a',(3.3*math.cos(a),1,3.3*math.sin(a)),.09,3.4,8) for a in np.arange(0,6.28,.785)]; m.torno('c_2a5a4a',[(3.9,0),(3.9,.3),(3.4,.7),(1.9,1.6),(.6,2.1),(.2,2.5),(0,3.1)],(0,4.4,0),16); m.torno('c_e8e0cc',[(0,.05),(3.8,.0)],(0,4.38,0),16); [m.cx('c_2a5a4a',(3.3*math.cos(a)*.93,1.9,3.3*math.sin(a)*.93),(.05,.05,2.5),ry=-math.degrees(a)) for a in np.arange(.39,6.28,.785)]
    for a in(0,2.1,4.2): g.pessoa(m,1.4*math.cos(a),1.4*math.sin(a),0,0,'1c1e26',y=1.0)
@mod
def jm_lago(m):
    """lago pequeno do jardim com pedras, nenúfares e patos"""
    m.torno('c_8a867c',[(5.4,0),(5.2,.3),(4.8,.3),(4.7,.1)],n=26); m.cil('v_3a7a8a',(0,.06,0),4.8,.1,26); [m.pedra('f_k5_rocha@a8a49a',(5.2*math.cos(a),.1,5.2*math.sin(a)),(.5,.35,.4),int(a*10),1) for a in np.arange(0,6.28,.55)]; [m.cil('c_4a8a3a',(m.r.uniform(-3,3),.17,m.r.uniform(-3,3)),.35,.03,8) for _ in range(9)]
    for x,z in((1,1.2),(1.9,.4),(-1.5,-1)): m.esf('c_f8f8f4',(x,.35,z),(.34,.2,.22),8,5); m.esf('c_2a6a4a',(x+.3,.62,z),.12,6,4); m.cx('c_e8a02a',(x+.44,.58,z),(.14,.05,.08))
@mod
def jm_placa(m):
    m.cx('f_granito@d8d4cc',(0,0,0),(7.4,.5,.7),b=.05); m.cx('c_1e3a34',(0,.5,0),(7,1.3,.3),b=.05); texto(m,'c_f4efe0','JARDIM DO MORRO',(0,.85,.17),.58)
@mod
def jm_miradouro(m):
    """muro do miradouro (8 m) com gente a ver o rio e um telescópio"""
    m.cx('f_granito@d0ccc2',(0,0,0),(8,.95,.45),b=.05,topo='f_granito@e4e0d6'); m.gradeamento('m_4a5058',8,.5,(0,.95,0)); m.cil('m_4a5058',(2.6,0,1),.08,1.3,8); m.cx('m_2a6fdb',(2.6,1.3,.9),(.25,.3,.7),b=.06)
    for x in(-3,-2.2,-.4,1.2): g.pessoa(m,x,.75+m.r.uniform(0,.3),180+m.r.uniform(-25,25),0)
@mod
def jm_manta(m):
    """manta de piquenique com quatro amigos, guitarra e geladeira"""
    m.cx('c_c8384a',(0,0,0),(2.6,.05,2.2)); [m.cx('c_f4f0e4',(x,.02,0),(.25,.05,2.2)) for x in(-.9,0,.9)]; [g.pessoa(m,x,z,r,1,y=.04) for x,z,r in((-.8,.6,130),(.8,.7,-130),(-.7,-.6,60),(.8,-.6,-50))]; m.cx('c_2a6fdb',(0,.05,0),(.6,.4,.4),b=.04); m.cx('c_f4f4f4',(0,.45,0),(.62,.08,.42)); m.esf('f_k5_tabuas@b8783a',(1.7,.12,.2),(.34,.08,.44),10,5); m.cx('f_k5_tabuas@5a3a22',(1.7,.1,-.55),(.1,.05,.9))
# ================================================= PIZZARIA
def robo(m,bicho,c1,c2,x=0,z=0,ry=0,y=0,pose=0):
    """mascote mecânica (desenho nosso): juntas de metal à vista, olhos acesos"""
    A_,B_='c_'+c1,'c_'+c2; F='m_8a8e96'
    with m.em((x,y,z),ry,e=1.38):
        for s in(-1,1): m.torno(A_,[(.26,0),(.3,.12),(.2,.2),(.2,.62)],(s*.32,0,.03),12); m.esf(F,(s*.32,.72,0),.15,10,7); m.torno(A_,[(.2,0),(.23,.2),(.19,.42)],(s*.32,.8,0),12); m.esf(A_,(s*.34,.1,.2),(.24,.14,.34),10,6)
        m.torno(A_,[(.3,1.2),(.52,1.35),(.6,1.75),(.5,2.2),(.24,2.4)],n=18); m.esf(B_,(0,1.72,.24),(.42,.46,.42),14,9); m.cil(F,(0,2.36,0),.12,.2,10); m.toro(F,(0,1.24,0),.36,.05,18,6)
        for s in(-1,1):
            m.esf(F,(s*.62,2.1,0),.14,10,7); up=pose==1 and s>0; e=(s*.92,1.68,.16) if not up else(s*.98,2.42,.12); h=(s*.74,1.45,.62) if not up else(s*.86,2.98,.24); m.tubo(A_,[(s*.66,2.06,0),e],.13,9); m.esf(F,e,.13,8,6); m.tubo(A_,[e,h],.12,9); m.esf(A_,h,.17,10,7); [m.tubo(A_,[h,(h[0]+d*.12,h[1]+(.2 if up else 0),h[2]+(.2 if not up else .04))],.045,5) for d in(-1,0,1)]
        Y=2.86; m.esf(A_,(0,Y,0),(.5,.46,.46),18,12)
        for s in(-1,1): m.esf('c_f8f8f4',(s*.19,Y+.1,.37),(.13,.15,.1),10,7); m.esf('e_ffd23a',(s*.19,Y+.1,.45),(.055,.075,.04),8,6); m.cx(A_,(s*.19,Y+.2,.42),(.28,.07,.14),rz=s*-10); m.cil('m_4a4c52',(s*.06,Y+.42,0),.02,.1,4) if bicho!='galo' else 0
        if bicho=='capi':
            m.esf(B_,(0,Y-.1,.42),(.3,.24,.3),14,9); m.esf('c_2a1a14',(0,Y+.06,.68),(.14,.08,.07),10,6); m.cx('c_f8f4e8',(0,Y-.26,.62),(.16,.12,.06),b=.02); [m.esf(A_,(s*.36,Y+.4,-.04),(.12,.14,.07),8,6) for s in(-1,1)]; m.torno('c_fbfbf8',[(.3,0),(.3,.26),(.42,.4),(.36,.62),(0,.72)],(0,Y+.38,-.02),16); m.cx('c_fbfbf8',(0,1.3,.52),(.62,.75,.06),b=.02)
        elif bicho=='galo':
            m.prisma('c_f4a82a',[(-.12,0),(.12,0),(0,.3)],.2,(0,Y-.1,.5),rx=90); [m.esf('c_d8282e',(0,Y+.48+.05*(k==1),.16-k*.2),(.08,.2,.14),8,6) for k in range(3)]; m.esf('c_d8282e',(0,Y-.32,.42),(.08,.15,.07),8,6); [m.esf('c_2a6a5a',(d*.18,1.9+abs(d)*-.1,-.6),(.1,.45,.12),8,6,rx=-35) for d in(-1,0,1)]
            with m.em((0,1.55,.62),0,0,-28): m.esf('c_c8202e',(0,0,0),(.38,.3,.09),14,8); m.esf('c_c8202e',(.42,0,0),(.28,.22,.09),14,8); m.cx('c_4a2e1c',(-.9,-.05,.02),(1.2,.1,.06)); m.cil('c_1c1c20',(.15,0,.06),.1,.05,10,rx=90)
        elif bicho=='porco':
            m.cil('c_f8b0b8',(0,Y-.05,.4),.18,.18,14,rx=90); [m.cil('c_6a2a3a',(s*.07,Y-.05,.56),.035,.04,8,rx=90) for s in(-1,1)]; [m.prisma(A_,[(-.12,0),(.12,0),(.03,.28)],.1,(s*.32,Y+.3,-.02),rz=-s*18) for s in(-1,1)]; m.torno('c_1c1c22',[(.4,0),(.4,.04),(.22,.05),(.2,.4),(0,.4)],(0,Y+.4,-.02),16); m.cx('c_c8202e',(0,2.32,.4),(.44,.18,.12),b=.05)
        elif bicho=='croco':
            m.cx(A_,(0,Y-.14,.62),(.5,.18,.8),b=.07); m.cx(B_,(0,Y-.4,.56),(.46,.12,.7),b=.05,rx=12); [m.cx('c_fbfbf4',(s*.2,Y-.2,.35+k*.13),(.05,.08,.06)) for s in(-1,1) for k in range(5)]; [m.prisma('c_3a7a3a',[(-.1,0),(.1,0),(0,.2)],.08,(0,Y+.4-.1*k,-.2-.13*k),ry=90) for k in range(3)]; m.prisma('c_1c1c22',[(-.7,0),(.7,0),(.42,.26),(0,.48),(-.42,.26)],.16,(0,Y+.38,.12)); m.esf('c_f4f4f0',(0,Y+.58,.23),(.1,.1,.03),8,5); m.cil('c_1c1c22',(-.19,Y+.1,.42),.15,.08,12,rx=90); m.tubo('m_c8ccd2',[(-.74,1.45,.62),(-.74,1.3,.8),(-.6,1.18,.8),(-.56,1.32,.8)],.035,5)
def cortina(m,x0,x1,h,z,c='7a1a2a',n=None,y=0):
    n=n or max(4,int((x1-x0)/.45)); f=lambda u,v:(x1+(x0-x1)*u,y+h*v,z+.16*math.sin(u*n*3.14)); m.grelha('c_'+c,f,n*3,1); m.grelha('c_'+c,lambda u,v:(x0+(x1-x0)*u,y+h*v,z-.03+.16*math.sin((1-u)*n*3.14)),n*3,1)
@mod
def pz_show(m):
    """PALCO PRINCIPAL (26 x 9): estrado, cortinas, estrelas, projetores e a banda de três mascotes"""
    m.cx('f_k5_tabuas@a86a3a',(0,0,0),(26,1.3,9)); m.cx('c_7a1a2a',(0,.05,4.56),(26,1.1,.12)); [m.cx('e_ffe08a',(-12.4+i*1.24,.95,4.66),(.2,.2,.1)) for i in range(21)]
    m.cx('c_3a2458',(0,1.3,-4.3),(26,7.6,.2)); 
    for i in range(26): x,y,s=m.r.uniform(-11.5,11.5),m.r.uniform(3.8,8.2),m.r.uniform(.25,.6); m.prisma('c_ffd84a' if i%3 else 'c_f4f4f0',[(math.sin(k*.628)*(s if k%2==0 else s*.42),math.cos(k*.628)*(s if k%2==0 else s*.42)) for k in range(10)],.06,(x,y,-4.14))
    cortina(m,-13,-8.5,7.4,3.6,y=1.3); cortina(m,8.5,13,7.4,3.6,y=1.3); m.cx('c_7a1a2a',(0,8.0,3.7),(26,1.6,.4),b=.1); [m.prisma('c_c8a03a',[(-1.0,0),(1.0,0),(0,-.9)],.12,(-12+i*2,8.0,3.95)) for i in range(13)]; texto(m,'e_ffe08a','PIZZA DO PAULO',(0,8.35,3.95),.95)
    robo(m,'galo','f4c83a','fbeecb',-4.6,.8,12,1.3); robo(m,'capi','8a5a34','c89a68',0,1.6,0,1.3,1); robo(m,'porco','e88a98','f8c0c8',4.6,.8,-12,1.3); m.cil('m_4a4c52',(1.5,1.3,2.9),.03,3.1,6); m.esf('m_2a2c32',(1.5,4.45,2.9),.13,8,6)
    with m.em((6.8,1.3,-1.8)): m.cil('c_c8202e',(0,.1,0),.7,.7,18,rx=90); m.cil('c_f4f4f0',(0,.7,.62),.66,.05,18,rx=90); [m.cil('c_c8202e',(x,.9,.4),.3,.35,12) for x in(-.7,.7)]; [m.cil('m_d8b45a',(x,1.7,.1),.42,.03,14) for x in(-1.1,1.1)]
    for x in(-9,-3,3,9): m.cx('m_2a2c32',(x,7.6,3.2),(.5,.5,.6),b=.05,rx=30); m.cx('e_fff0c0',(x,7.55,3.55),(.36,.36,.05),rx=30)
@mod
def pz_festa(m):
    """mesa comprida de festa: toalha, 8 cadeiras, chapéus, pizzas e balões"""
    m.cx('c_f8f6f0',(0,.9,0),(1.9,.08,5.6)); m.cx('c_f0ece4',(0,.5,0),(1.96,.42,5.66)); [m.cx('m_6a6e76',(x,0,z),(.08,.9,.08)) for x in(-.8,.8) for z in(-2.5,2.5)]
    for i in range(4):
        z=-2.1+i*1.4; m.cil('c_e8c890',(0,.98,z),.42,.05,16); m.cil('c_d8482a',(0,1.03,z),.36,.02,16); [m.cil('c_f4e0a0',(.2*math.cos(a),1.045,z+.2*math.sin(a)),.07,.02,8) for a in(0,2,4)]
        for s in(-1,1):
            m.cx('c_4a2a1e',(s*1.45,.48,z),(.5,.06,.5),b=.02); m.cx('c_4a2a1e',(s*1.7,.54,z),(.06,.6,.5),b=.02); [m.cx('m_6a6e76',(s*1.45+a,0,z+b),(.04,.48,.04)) for a in(-.2,.2) for b in(-.2,.2)]; m.torno('c_'+['e84a6a','3aa0e8','f4c83a','5ac86a'][(i+(s>0))%4],[(.16,0),(0,.42)],(s*.7,.98,z+.1),8)
    for k,c in enumerate(('e84a6a','f4c83a','3aa0e8')): m.tubo('c_e8e8e8',[(0,1,2.4),(-.3+k*.3,2.9+k*.12,2.4)],.01,3); m.esf('c_'+c,(-.35+k*.35,3.15+k*.14,2.4),(.26,.32,.26),10,8)
@mod
def pz_enseada(m):
    """ENSEADA DO PIRATA: casco de navio, cortina roxa de estrelas entreaberta e o crocodilo (14 x 8)"""
    m.cx('f_k5_tabuas@8a5a34',(0,0,0),(14,.9,8)); m.cx('c_1e3a6a',(0,.9,-3.8),(14,7,.2)); [m.esf('c_2a5a9a',(-6.5+i*1.45,1.0,-3.2),(.95,.5,.3),8,5) for i in range(10)]; m.cil('c_f4e8a8',(4.6,6.4,-3.68),1.0,.05,18,rx=90)
    cortina(m,-7,-2.6,6.4,3.2,'4a2a7a',y=.9); cortina(m,4.0,7,6.4,3.2,'4a2a7a',y=.9); m.cx('c_4a2a7a',(0,7.2,3.3),(14,1.2,.35),b=.1); [m.prisma('c_f4d86a',[(math.sin(k*.628)*(.3 if k%2==0 else .13),math.cos(k*.628)*(.3 if k%2==0 else .13)) for k in range(10)],.05,(x,y,3.46)) for x,y in((-6,3),(-4.6,5),(-3.6,2.4),(5.2,4.6),(6.2,2.6),(4.6,2))]; texto(m,'e_ffd23a','ENSEADA PIRATA',(0,7.5,3.52),.6)
    with m.em((-2.4,.9,-1.6),20): m.prisma('f_k5_tabuas@6a4022',[(-2.6,1.6),(-1.8,0),(1.6,0),(3.0,2.0),(2.4,1.7),(-2.2,1.4)],1.9,(0,0,0)); m.cil('f_k5_tabuas@5a3a22',(0,1,0),.12,5,8); m.cx('c_f4efe0',(0,3.2,.16),(2.6,2.0,.05)); m.cil('c_1c1c22',(0,4.2,.2),.4,.05,14,rx=90)
    robo(m,'croco','4a9a4a','b8d88a',1.4,1.4,-10,.9); m.cx('f_k5_tabuas@8a5a2a',(5,.9,1.4),(1.3,.7,.9),b=.05); m.cx('m_d8b45a',(5,1.5,1.4),(1.1,.16,.7)); [m.torno('f_k5_tabuas@9a6238',[(.35,0),(.42,.45),(.35,.9),(0,.9)],(x,.9,-2.2),10) for x in(4.4,5.4)]
@mod
def pz_oficina(m):
    """BASTIDORES: prateleiras com cabeças suplentes, mesa com uma mascote desmontada (12 x 5)"""
    m.cx('m_6a6e76',(0,0,-2.1),(12,.1,1.1)); 
    for y in(1.2,2.7,4.2): m.cx('f_k5_tabuas@7a5a3a',(0,y,-2.1),(12,.1,1.0))
    for x in(-6,-2,2,6): m.cx('m_6a6e76',(x,0,-2.1),(.1,5.2,1.0))
    for j,y in enumerate((1.3,2.8,4.3)):
        for i in range(8):
            x=-5.2+i*1.48; c=['8a5a34','f4c83a','e88a98','4a9a4a','c8ccd2'][(i+j*2)%5]; m.esf('c_'+c,(x,y+.42,-2),(.42,.42,.4),12,8); [m.esf('c_1a1a1e' if (i+j)%3 else 'e_ffd23a',(x+s*.16,y+.5,-1.64),.09,7,5) for s in(-1,1)]; m.esf('c_e8d8b8',(x,y+.3,-1.66),(.2,.14,.16),8,6)
    m.cx('m_8a8e96',(0,.0,1.2),(4.6,.95,1.7)); m.cx('m_b8bcc4',(0,.95,1.2),(4.9,.08,2.0))
    with m.em((1.2,1.2,1.2),-90,-90): m.torno('m_9aa0a8',[(.2,0),(.34,.4),(.3,.9),(.12,1.1)],n=10); [m.tubo('m_6a6e76',[(s*.3,.9,0),(s*.7,.4,.1),(s*.6,-.2,.1)],.07,6) for s in(-1,1)]
    m.esf('m_9aa0a8',(-1.4,1.4,1.2),(.36,.36,.34),12,8); [m.esf('e_ff4a3a',(-1.4+s*.14,1.46,1.52),.07,6,5) for s in(-1,1)]; m.cx('c_c8202e',(3.4,0,1.2),(1.1,1.3,.7),b=.04); [m.cx('c_2a2c32',(3.4,.2+k*.4,1.56),(.9,.04,.03)) for k in range(3)]
@mod
def pz_seguranca(m):
    """SALA DO SEGURANÇA: secretária com ecrãs das câmaras, ventoinha, copo e cartazes (12 x 5, frente +z)"""
    m.cx('m_5a5e66',(0,0,0),(8,1.0,1.7),b=.04); m.cx('m_8a8e96',(0,1.0,0),(8.3,.1,1.9))
    for i,(x,h) in enumerate(((-2.9,.9),(-1.6,1.1),(-.3,.95),(1.0,1.1))):
        with m.em((x,1.1,-.35),(-x)*7): m.cx('c_c8c2b0',(0,0,0),(1.15,h,.9),b=.07); m.cx('e_6ae0a0' if i%2 else 'e_a8c8e8',(0,.14,.46),(.9,h-.3,.03)); [m.cx('c_1a3a2a',(m.r.uniform(-.3,.3),.2+k*.16,.48),(m.r.uniform(.2,.5),.05,.01)) for k in range(4)]
    m.cil('m_4a4c52',(2.7,1.1,0),.28,.06,12); m.cil('m_4a4c52',(2.7,1.1,0),.04,.7,6); m.toro('m_c8ccd2',(2.7,2.1,.1),.5,.03,18,5,rx=90); [m.cx('m_3a5a8a',(2.7+math.cos(a)*.22,2.05+math.sin(a)*.22,.1),(.4,.18,.03),rz=math.degrees(a)) for a in(0,2.09,4.19)]; m.cil('c_f4f4f0',(3.5,1.1,.4),.12,.3,10); m.cil('c_c8202e',(3.5,1.18,.4),.125,.1,10)
    m.cx('c_2a2c32',(0,.6,2.0),(.9,.14,.9),b=.05); m.cx('c_2a2c32',(0,.74,2.45),(.9,1.1,.14),b=.06); m.cil('m_4a4c52',(0,.1,2.0),.06,.5,6); m.torno('m_4a4c52',[(.5,0),(.1,.12)],(0,0,2),5)
    m.cx('f_k5_reboco@6a6a70',(0,0,-1.6),(12,6,.2)); texto(m,'e_ffd23a','SEGURANÇA',(0,5.0,-1.46),.6); [ (m.cx('c_'+c,(x,2.7,-1.47),(1.3,1.8,.04)),m.esf('c_f4efe0',(x,3.7,-1.45),(.4,.42,.04),12,8),m.cx('c_f4efe0',(x,2.85,-1.44),(.9,.12,.02))) for x,c in((-4.6,'c8202e'),(-2.9,'2a6a5a'),(3.4,'e8a02a'),(5.0,'4a2a7a'))]; [m.cx('c_e8e4d8',(m.r.uniform(-5,5),.01,m.r.uniform(1.4,3.5)),(.3,.01,.4),ry=m.r.uniform(0,90)) for _ in range(9)]
@mod
def pz_porta(m):
    """porta blindada do gabinete, meio subida, com riscas e botões (vão 15 m; a pista corre em z)"""
    for s in(-1,1): m.cx('m_4a4e56',(s*8.0,0,0),(1.2,8.6,1.2),b=.05); [m.cx('c_f4c81e' if k%2 else 'c_1c1c20',(s*7.36,k*.6,0),(.06,.6,1.22)) for k in range(14)]; m.cx('c_c8202e',(s*8.0,1.8,.66),(.5,.5,.12),b=.03); m.cx('e_f4f4f0',(s*8.0,2.5,.66),(.5,.5,.12),b=.03)
    m.cx('m_6a6e76',(0,5.9,0),(14.8,2.7,.5)); [m.cx('m_4a4e56',(0,6.1+k*.62,.27),(14.6,.1,.08)) for k in range(4)]; [m.cx('m_4a4e56',(0,6.1+k*.62,-.27),(14.6,.1,.08)) for k in range(4)]
    for i in range(24): m.cx('c_f4c81e' if i%2 else 'c_1c1c20',(-7.08+i*.615,5.86,0),(.615,.32,.56))
    m.cx('m_4a4e56',(0,8.5,0),(17.2,.7,1.3),b=.05); [m.cx('e_ff3a2a',(x,8.2,s*.7),(.6,.25,.14)) for x in(-3,3) for s in(-1,1)]
@mod
def pz_cozinha(m):
    """COZINHA: forno a lenha, bancadas de inox, fogão com tachos, frigorífico e prateleira (16 x 3,4, frente +z)"""
    m.torno('f_k5_tijolo@d8a088',[(2.0,0),(2.0,1.2),(1.9,2.0),(1.3,2.9),(.4,3.3),(.4,5),(0,5)],(-6,0,0),16); m.cx('c_1a1210',(-6,1.1,1.6),(1.7,1.0,.7),b=.2); m.cx('e_ff7a2a',(-6,1.15,1.85),(1.2,.35,.3)); m.cx('f_granito@c8c4bc',(-6,.9,2.0),(2.4,.2,.8)); 
    m.cx('m_a8aeb8',(-.4,0,0),(7,.95,1.4),b=.03); m.cx('m_c8ced8',(-.4,.95,0),(7.2,.07,1.55)); [m.cx('m_8a909a',(-3+i*1.75,.12,.71),(1.6,.7,.04)) for i in range(4)]; [m.cil('c_f0dcb0',(-3+i*.9,1.02,.2),.34,.05,14) for i in range(3)]; [m.cil('c_d8482a',(-3+i*.9,1.07,.2),.28,.02,14) for i in range(3)]; m.torno('m_c8ced8',[(.3,0),(.32,.42),(0,.42)],(.6,1.02,0),14); m.torno('m_b87a4a',[(.36,0),(.36,.6),(.4,.62),(.0,.66)],(1.6,1.02,-.1),14); m.cx('c_c8202e',(2.5,1.02,.1),(.3,.55,.2),b=.05); m.cx('c_f4d03a',(2.9,1.02,.1),(.25,.5,.2),b=.05)
    m.cx('m_8a909a',(-.4,3.4,-.4),(6.4,.9,1.3),b=.2); m.cx('m_8a909a',(-.4,4.2,-.4),(1.6,3,.9)); [m.tubo('m_c8ced8',[(-3+i*.7,2.6,.2),(-3+i*.7,3.3,.2)],.02,4) for i in range(8)]; [m.cil('m_'+('b87a4a' if i%2 else '4a4c52'),(-3+i*.7,2.35,.2),.24,.05,12,rx=90) for i in range(8)]
    m.cx('m_c8ced8',(4.8,0,0),(2.2,4.2,1.7),b=.06); m.cx('m_6a7078',(4.8,.1,.87),(.05,4,.03)); [m.cx('m_4a4c52',(4.8+s*.25,1.6,.9),(.07,1.2,.08)) for s in(-1,1)]; m.cx('f_k5_tabuas@c89a5a',(7.0,0,0),(1.5,1.0,1.4)); [m.cx('c_e8dcc0',(7.0,1.0+k*.12,0),(1.1,.1,1.1),ry=k*4) for k in range(9)]
@mod
def pz_wc(m):
    """CASAS DE BANHO: 4 cabines, 3 lavatórios com espelho (12 x 3, frente +z)"""
    m.cx('f_azulejo_balneario',(0,0,-1.6),(12,5,.2))
    for i in range(4):
        x=-5.1+i*1.7; m.cx('c_3a8a8a',(x-.85,.25,-.5),(.07,2.4,2.0)); m.cx('c_4aa0a0',(x-.1,.3,.5),(1.2,2.2,.06),ry=[0,35,0,-20][i]); m.torno('c_f8f8f8',[(.2,0),(.16,.25),(.32,.55),(.3,.6),(0,.6)],(x,0,-.6),12); m.cx('c_f8f8f8',(x,.6,-1.2),(.6,.7,.3),b=.05)
    m.cx('c_3a8a8a',(1.7,.25,-.5),(.07,2.4,2.0))
    for i in range(3): x=2.7+i*1.3; m.torno('c_f8f8f8',[(.12,0),(.12,.8),(.45,.98),(.48,1.08),(.4,1.0),(0,.95)],(x,0,-1.05),14); m.cx('m_c8ced8',(x,1.08,-1.35),(.08,.3,.25)); m.cx('m_8aa0b0',(x,1.7,-1.48),(.95,1.5,.04)); m.cx('c_f4f4f0',(x,1.62,-1.5),(1.1,1.66,.03))
    m.cx('c_f4c81e',(6.2,0,.7),(.7,.8,.05),rx=14); m.cx('c_f4c81e',(6.2,0,1.05),(.7,.8,.05),rx=-14)
@mod
def pz_tapete(m):
    """alcatifa da sala de festas (198 x 118), igual à da pista mas mais escura"""
    m.cx('f_alcatifa@8a86a8',(0,0,0),(198,.03,118))
@mod
def pz_premios(m):
    """BALCÃO DOS PRÉMIOS (14 x 4, frente +z): vitrina, peluches nas prateleiras e letreiro"""
    m.cx('c_7a1a2a',(0,0,0),(14,1.0,1.6),b=.05); m.cx('v_a8d8f0',(0,1.0,0),(13.8,.5,1.5)); m.cx('m_d8b45a',(0,1.5,0),(14.1,.08,1.7)); m.cx('c_2a1c4a',(0,0,-1.9),(14,7,.2))
    for k in range(3):
        m.cx('f_k5_tabuas@8a5a34',(0,1.7+k*1.35,-1.4),(13.6,.1,.9))
        for i in range(11):
            x=-6.2+i*1.24; c='c_'+['8a5a34','f4c83a','e88a98','5aa84a','6a8ae0','c85ad0'][(i+k*2)%6]; m.esf(c,(x,2.1+k*1.35,-1.35),(.3,.34,.26),10,7); m.esf(c,(x,2.56+k*1.35,-1.32),(.24,.22,.22),10,7); [m.esf(c,(x+s*.18,2.74+k*1.35,-1.34),(.09,.09,.06),6,5) for s in(-1,1)]; [m.esf('c_1a1a1e',(x+s*.09,2.6+k*1.35,-1.1),.035,5,4) for s in(-1,1)]
    m.cx('c_c8202e',(0,5.9,-1.6),(9,1.3,.3),b=.08); texto(m,'e_ffe08a','PRÉMIOS',(0,6.2,-1.42),.8); [m.cx('e_ffe08a',(-4.3+i*.717,5.78,-1.42),(.14,.14,.05)) for i in range(13)]
    for i in range(6): m.cx('c_'+['f4c83a','3aa0e8','e84a6a'][i%3],(-5.8+i*2.3,1.08,.1),(.5,.3,.5),ry=i*20)
@mod
def pz_estante(m):
    """ARRUMOS: estante metálica com caixas, baldes e esfregonas (10 x 3, frente +z)"""
    for y in(.3,1.8,3.3): m.cx('m_6a6e76',(0,y,0),(10,.1,1.4))
    for x in(-5,-1.7,1.7,5): m.cx('m_4a4e56',(x,0,0),(.12,5,1.4))
    for y in(.4,1.9,3.4):
        x=-4.6
        while x<4.2: w=m.r.uniform(.7,1.4); h=m.r.uniform(.6,1.1); m.cx('c_'+m.r.choice(['b88a5a','a87a4a','c89a6a','8a6a4a']),(x+w/2,y,m.r.uniform(-.1,.1)),(w,h,m.r.uniform(.8,1.1)),ry=m.r.uniform(-6,6)); m.cx('c_e8dcc0',(x+w/2,y+h*.3,.56),(w*.4,h*.3,.02)); x+=w+.15
    for x,c in((-3.4,'c8202e'),(-2.2,'2a6fdb')): m.torno('c_'+c,[(.3,0),(.42,.75),(.38,.72)],(x,0,1.4),12); m.cil('f_k5_tabuas@c89a5a',(x+.1,.2,1.3),.04,2.6,6,rz=-6); m.esf('c_e8e4d8',(x+.1,.3,1.3),(.24,.18,.24),8,5)
@mod
def pz_estrelas(m):
    """fita de estrelas e cartazes para a parede dos corredores (16 m, frente +z)"""
    for i in range(12): x,y=-7.4+i*1.35,5.2+.7*math.sin(i*1.9); s=.34+.14*(i%3); m.prisma('c_'+['f4d86a','f4f4f0','e84a6a'][i%3],[(math.sin(k*.628)*(s if k%2==0 else s*.42),math.cos(k*.628)*(s if k%2==0 else s*.42)) for k in range(10)],.05,(x,y,0))
    for i,(x,c) in enumerate(((-5.4,'c8202e'),(-1.9,'2a6a5a'),(1.7,'e8a02a'),(5.2,'4a2a7a'))): m.cx('c_'+c,(x,1.7,0),(1.7,2.4,.05),rz=[3,-2,0,4][i]); m.esf('c_f4efe0',(x,3.0,.03),(.5,.52,.04),12,8); m.cx('c_f4efe0',(x,2.0,.04),(1.2,.14,.02)); m.cx('c_f4efe0',(x,1.8,.04),(.8,.1,.02))
    for i in range(9): m.cx('c_e8e4d8',(m.r.uniform(-7,7),.02,m.r.uniform(.4,2.4)),(.3,.01,.42),ry=m.r.uniform(0,90))
# ================================================= DINO vs MAGMA
@mod
def dm_forte(m):
    """forte do Dino: paliçada, duas torres, portão com bandeiras azuis e tendas (30 x 22, frente +z)"""
    W='f_k5_tabuas@9a6a3a'
    def pal(a,b):
        n=int(math.dist(a,b)/.62)
        for i in range(n+1): t=i/n; x,z=a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t; h=4.2+m.r.uniform(-.25,.25); m.cil(W,(x,-.5,z),.3,h+.5,6); m.torno('f_k5_tabuas@c89a5a',[(.3,0),(0,.7)],(x,h,z),6)
    pal((-15,11),(-3.4,11)); pal((3.4,11),(15,11)); pal((-15,-11),(-15,11)); pal((15,-11),(15,11)); pal((-15,-11),(15,-11))
    for x in(-15,15):
        for dx in(-1.5,1.5):
            for dz in(-1.5,1.5): m.cil(W,(x+dx,0,11+dz),.24,8,6)
        m.cx(W,(x,6.2,11),(4,.3,4)); m.gradeamento(W,4,1.1,(x,6.5,12.9),passo=.4); m.telhado4('f_k5_tabuas@2a5a9a',4,4,2.2,(x,8.6,11),.5); m.cil('m_c8ccd2',(x,10.8,11),.06,3,5); m.cx('c_2a6fdb',(x+1.0,12.5,11),(2,1.2,.06))
    m.cx(W,(0,5.4,11),(8,.7,.7)); [m.cx('c_2a6fdb',(x,2.6,11.4),(1.6,2.8,.06)) for x in(-7,7)]; [m.prisma('c_f4f4f0',[(-.35,0),(0,.5),(.35,0)],.05,(x,3.8+0,11.46)) for x in(-7,7)]
    for x,z in((-8,-4),(0,-6),(8,-4)): m.torno('f_k5_reboco@e8dcc0',[(2.6,0),(2.2,1.4),(0,3.6)],(x,0,z),10); m.cx('c_4a3a2a',(x,0,z+2.4),(1.1,1.7,.2)); m.cx('c_2a6fdb',(x,3.6,z),(.8,.5,.05))
    m.cx(W,(0,.0,3),(1.6,.4,1.6)); m.tri('e_ff9a3a',[(-.5,.4,3),(0,1.8,3.1),(.5,.4,3),(.5,.4,3.05),(0,1.8,3.1),(-.5,.4,3.05)])
@mod
def dm_catapulta(m):
    W='f_k5_tabuas@8a5a34'
    for s in(-1,1): m.cx(W,(s*1.0,.5,0),(.3,.4,4.4)); [m.cil(W,(s*1.2,.55,z-.0),.55,.2,12,rz=-90*s) for z in(-1.6,1.6)]; m.tubo(W,[(s*1.0,.8,-1),(s*.9,3,0),(s*1.0,.8,1.2)],.12,6)
    m.cil(W,(-1.1,2.9,0),.14,2.2,8,rz=-90); m.tubo(W,[(0,1.0,1.7),(0,2.9,0),(0,5.0,-1.9)],.16,8); m.torno(W,[(.1,0),(.6,.3),(.55,.35),(0,.1)],(0,5,-2),10); m.esf('f_k5_rocha@5a4a48',(0,5.5,-2),.5,8,6); m.cx('f_k5_rocha@5a4a48',(0,.3,1.8),(1.1,1.0,.8),b=.1)
@mod
def dm_estandarte(m):
    m.cil('f_k5_tabuas@6a4426',(0,-.5,0),.12,8,6); m.cx('f_k5_tabuas@6a4426',(0,6.6,0),(2.4,.14,.14)); m.grelha('c_2a6fdb',lambda u,v:(1.0-2*u,3.2+3.4*v,.1+.15*math.sin(v*6)),2,8); m.grelha('c_2a6fdb',lambda u,v:(-1.0+2*u,3.2+3.4*v,.08+.15*math.sin(v*6)),2,8); m.torno('c_f4d03a',[(0,0),(.16,.2),(0,.6)],(0,7.5,0),6)
@mod
def dm_estandarte2(m):
    m.cil('c_2a1a18',(0,-.5,0),.14,8,6); m.cx('c_2a1a18',(0,6.6,0),(2.4,.14,.14)); m.grelha('c_c8301a',lambda u,v:(1.0-2*u,3.2+3.4*v,.1+.15*math.sin(v*6)),2,8); m.grelha('c_c8301a',lambda u,v:(-1.0+2*u,3.2+3.4*v,.08+.15*math.sin(v*6)),2,8); m.torno('e_ff7a2a',[(0,0),(.2,.25),(0,.9)],(0,7.5,0),6)
@mod
def dm_feto(m):
    """feto e folhas gigantes da selva do Dino"""
    for i in range(9):
        a=i*.698; h=m.r.uniform(1.4,2.4); L=m.r.uniform(1.8,2.8); c=m.r.choice(['c_3a8a3a','c_4a9a3a','c_2a6a34'])
        with m.em(ry=math.degrees(a)):
            for s in range(5): p=lambda t:(L*t,h*math.sin(t*2.3)); (x0,y0),(x1,y1)=p(s/5),p((s+1)/5); w0,w1=.5*math.sin(3.14*min(1,s/5+.12)),.5*math.sin(3.14*min(.98,(s+1)/5)); [m.quad(c,*[(x0,y0,w0),(x1,y1,w1),(x1,y1,-w1),(x0,y0,-w0)][::q]) for q in(1,-1)]
