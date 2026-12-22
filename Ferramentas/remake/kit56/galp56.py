"""Peças novas do Galpão-hub (gal_*): portas dos biomas, balcão da loja, palco da banda, vedação do pátio, rochas do menu."""
import faz; from k56 import *
G={}
def g(f): G[f.__name__]=f; return f
T='f_k5_tabuas@'; PE='f_k5_pedra@'; RB='f_k5_reboco@'
@g
def porta(m):
    """arco de pedra com 5,4 x 6,2 m; vão de 3,6 x 4,6; degraus, tochas e moldura"""
    for s in(-1,1): m.cx(PE+'b8aea0',(s*2.25,0,0),(.9,4.7,1.1),b=.08); m.cx(PE+'d0c6b6',(s*2.25,0,0),(1.15,.5,1.35),b=.08); m.cx(PE+'d0c6b6',(s*2.25,4.5,0),(1.15,.35,1.35),b=.08); m.tubo('m_3a3c44',[(s*2.25,2.6,.55),(s*2.25,2.75,.85)],.05,6); m.cil('m_3a3c44',(s*2.25,2.75,.88),.07,.3,8,r2=.14); m.torno('e_ff9a2a',[(.0,3.02),(.13,3.08),(.10,3.3),(.0,3.55)],(s*2.25,0,.88),8)
    n=9
    for i in range(n): a=math.pi*(i+.5)/n; m.cx(PE+('c4baaa' if i%2 else 'b0a698'),(math.cos(a)*2.3,4.7+math.sin(a)*1.05-.36,0),(.86,.72,1.05),rz=math.degrees(a)-90,b=.06)
    m.cx(PE+'d8cebe',(0,5.55,.1),(.7,.95,1.25),b=.08); [m.cx(PE+'a89e90',(0,0,.8+k*.42),(4.2+k*.3,.32-k*.15,.44),b=.03) for k in range(2)]
    m.cx('c_14161e',(0,0,-.35),(3.7,4.75,.12))
@g
def balcao(m):
    """balcão da loja: 4 m, tampo de madeira, montra, caixa registadora, campainha e prateleiras atrás"""
    m.cx(T+'7a4a28',(0,0,0),(4.2,1.0,.8),b=.04); m.cx(T+'c89050',(0,1.0,0),(4.5,.09,1.0),b=.03); [m.cx('c_ffc23d',(-1.6+k*.8,.18,.41),(.62,.66,.03),b=.01) for k in range(5)]; [m.cx('c_14284f',(-1.6+k*.8,.22,.425),(.54,.58,.03)) for k in range(5)]
    m.cx('m_c0392b',(-1.3,1.09,0),(.55,.28,.45),b=.05); m.cx('m_c0392b',(-1.3,1.36,-.08),(.5,.24,.2),b=.04,rx=-20); m.cx('e_7fff9a',(-1.3,1.44,.04),(.36,.12,.02),rx=-20); m.torno('m_e8b84a',[(.0,.12),(.09,.02),(.11,0),(0,0)],(.3,1.09,.25),12); m.esf('m_e8b84a',(.3,1.22,.25),.02,6,5)
    m.torno('v_bfe4f4',[(0,0),(.3,0),(.3,.34),(.0,.42)],(1.4,1.09,0),16); [m.esf(c,(1.4+x,1.16,z),.07,8,6) for x,z,c in((-.1,0,'c_e63946'),(.1,.05,'c_ffd23f'),(0,.12,'c_2a6fdb'))]
    for y in(.5,1.2,1.9,2.6): m.cx(T+'8a5a34',(0,y,-2.0),(4.4,.07,.5),b=.01)
    for x in(-2.2,-.73,.73,2.2): m.cx(T+'6a4426',(x,0,-2.0),(.09,3.0,.5))
    r=m.r; cs=['c_e63946','c_2a6fdb','c_ffc23d','c_2f9a4a','c_8a3ab0','c_ff8a1a','c_f4f4f0']
    for y in(.57,1.27,1.97):
        for k in range(12):
            x=-2.0+k*.36; q=r.random()
            if q<.45: m.cx(r.choice(cs),(x,y,-2.0),(.26,r.uniform(.2,.42),.3),r.uniform(-8,8),b=.02)
            elif q<.75: m.torno(r.choice(cs),[(0,0),(.1,0),(.1,.24),(.04,.32),(.04,.38),(0,.38)],(x,y,-1.95),10)
            else: m.toro('c_2a2c32',(x,y+.16,-1.98),.13,.05,14,6,rx=90)
    m.cx('c_14284f',(0,3.05,-1.95),(4.6,.8,.12),b=.05); [m.esf('e_ffd86a',(-2.1+k*.42,3.12+.66*(k%2),-1.87),.05,8,6) for k in range(11)]
@g
def palco(m):
    m.cx(T+'5a3a24',(0,0,0),(8,.55,4.6),b=.04); m.cx(T+'a8703c',(0,.55,0),(8.1,.06,4.7)); [m.cx('c_ffc23d' if k%2 else 'c_14161e',(-3.75+k*.5,.12,2.33),(.5,.3,.03)) for k in range(16)]
    for s in(-1,1):
        m.cx('c_1a1c24',(s*3.4,.61,1.2),(.95,1.7,.8),b=.04); [m.cil('c_4a4e5a',(s*3.4,y,1.61),q,.04,16,rx=90) for y,q in((1.05,.3),(1.75,.3))]; [m.cil('m_8a909c',(s*3.4,y,1.64),q*.4,.04,12,rx=90) for y,q in((1.05,.3),(1.75,.3))]
        for x in(s*3.8,): m.cil('m_5a606c',(x,.5,-2.0),.09,4.6,8)
    m.cil('m_5a606c',(-3.8,5.0,-2.0),.09,7.6,8,rz=-90); [(m.cil('c_1a1c24',(-3+k*1.5,4.9,-1.9),.17,.35,10,rx=115,r2=.24),m.cil(('e_ff5a5a','e_ffd23f','e_5ad8ff','e_7aff8a','e_ff7ad0')[k],(-3+k*1.5,4.75,-1.58),.2,.03,10,rx=115)) for k in range(5)]
    m.cx('c_7a1c2c',(0,.6,-2.15),(7.4,4.3,.06)); [m.cx('c_8f2436',(-3.4+k*.62,.6,-2.1),(.28,4.3,.08),b=.03) for k in range(12)]
    # bateria
    with m.em((0,.61,-.7)):
        m.torno('c_c8281a',[(.42,-.26),(.42,.26)],(0,.44,.35),22,rx=90); m.torno('c_f4f0e4',[(0,.27),(.42,.27)],(0,.44,.35),22,rx=90); m.toro('m_c8ccd2',(0,.44,.62),.43,.03,22,6,rx=90)
        for x,y,z,q,h in((-.32,.86,.3,.2,.2),(.32,.86,.3,.2,.2),(.72,.28,-.05,.27,.4),(-.68,.52,-.05,.24,.16)): m.cil('c_c8281a',(x,y,z),q,h,16); m.cil('c_f4f0e4',(x,y+h,z),q*.97,.015,16)
        for x,y,z in((-.9,1.15,.35),(.95,1.2,.3),(-1.0,.85,-.25)): m.cil('m_8a909c',(x,0,z),.02,y,6); m.torno('m_e8b84a',[(0,.05),(.05,.04),(.32,0),(.32,-.01),(0,.0)],(x,y,z),18)
    m.cil('m_8a909c',(1.6,.61,1.3),.02,1.25,6); m.esf('c_2a2c34',(1.6,1.9,1.34),.07,10,8)
@g
def vedacao(m):
    for x in(-2,2): m.cx('m_4a505c',(x,0,0),(.12,2.6,.12),b=.02); m.esf('c_ffc23d',(x,2.66,0),.1,8,6)
    for y in(.35,2.35): m.cx('m_4a505c',(0,y,0),(4,.07,.07))
    m.gradeamento('m_5a606c',3.9,2.3,(0,.1,0),0,.24)
@g
def poste(m):
    m.torno('m_2f343e',[(.2,0),(.2,.15),(.08,.3),(.06,3.4)],n=10); m.tubo('m_2f343e',[(0,3.4,0),(0,3.8,0),(.35,4.0,0),(.7,3.8,0)],.05,7); m.torno('m_2f343e',[(.3,0),(.06,.22),(0,.24)],(.7,3.55,0),12); m.esf('e_ffe2a0',(.7,3.5,0),.17,10,8)
@g
def rocha_menu(m):
    """promontório onde o elenco posa: três degraus largos de rocha"""
    R_=RC='f_k5_rocha@8a5a4a'
    for i,(x,y,z,a,b,c) in enumerate(((0,-3.2,0,15,3.2,6),(-4.8,-3.2,-1.6,8,4.0,5),(4.9,-3.2,-1.7,8,4.1,5),(0,-3.2,-3.4,10,4.9,5),(-8.5,-3.4,-3,7,5.2,6),(8.7,-3.4,-3,7,5.0,6),(-2.5,-3.2,-6,8,6.4,5),(3.5,-3.2,-6.4,8,6.2,5))): m.pedra(R_ if i%2 else 'f_k5_rocha@9a6652',(x,y,z),(a,b,c),i+61,2,.12)
@g
def oficina(m):
    """garagem do free play: armazém de tijolo com o portão aberto para a rua. A câmara olha para -z; no ecrã a direita é -x."""
    TJ='f_k5_tijolo@c98a6c'; TA='f_k5_tabuas@a8703c'; r=m.r
    for i in range(-8,7):
        for j in range(-4,7): m.cx('c_c2bdb2' if (i*5+j*3)%4 else 'c_b4aea2',(i*2+1,-.12,j*2-4.9),(1.97,.12,1.97),fundo=False)
    m.cx('c_4c4a48',(0,-.2,2),(34,.1,24),fundo=False)
    for x,c in((-1.0,'c_ffc23d'),(1.0,'c_ffc23d')): pass
    # parede do fundo com vão do portão (x -5.4..-2.2, 3.1 m) e janela alta de fábrica (x 1.0..4.6)
    def par(x0,x1,y0,y1,z=-6.2,mt=TJ): m.cx(mt,((x0+x1)/2,y0,z),(x1-x0,y1-y0,.4))
    par(-7,-5.5,0,5.4); par(-5.5,-2.1,3.1,5.4); par(-2.1,.9,0,5.4); par(.9,4.9,0,1.9); par(.9,4.9,3.9,5.4); par(4.9,16,0,5.4)
    for a,b in((-7,-5.62),(-1.98,16)): m.cx('c_1d3f86',((a+b)/2,0,-5.97),(b-a,1.1,.06)); m.cx('c_ffc23d',((a+b)/2,1.1,-5.96),(b-a,.09,.09))
    for x in(-6.0,-1.6,.55,5.2): m.cx('m_39404e',(x,0,-5.92),(.28,5.4,.26),b=.03); m.cx('m_39404e',(x,0,-5.85),(.5,.12,.5),b=.02)
    m.cx('m_39404e',(4,4.75,-5.86),(24,.3,.2),b=.02); [m.cx('m_2c323e',(-5+k*1.0,4.45,-5.8),(.1,.3,.1)) for k in range(20)]
    # portão: aro, rolo, calhas; rua com casas do Porto, passeio e céu
    for x in(-5.55,-2.05): m.cx('m_39404e',(x,0,-5.95),(.16,3.15,.3)); [m.cx('c_ffc23d' if k%2 else 'c_1a1c22',(x,.1+k*.2,-5.79),(.17,.2,.02)) for k in range(8)]
    m.cil('m_8a92a0',(-2.0,3.28,-5.85),.26,3.6,18,rz=90); m.cx('m_9aa2b0',(-3.8,2.86,-6.0),(3.4,.34,.06)); [m.cx('m_7a828e',(-3.8,2.9+k*.1,-5.96),(3.4,.03,.03)) for k in range(3)]
    m.cx('c_7cbcf0',(-3.8,-1,-15.5),(22,12,.1)); m.cx('c_a7d4f6',(-3.8,-1,-15.4),(22,5.4,.1)); m.cx('c_8d8a86',(-3.8,-.14,-9.2),(20,.1,5.6)); m.cx('c_d2cabb',(-3.8,-.1,-12.4),(20,.2,1.6))
    for k,(c,h) in enumerate((('c_f2c94c',5.4),('c_4a8ed0',6.2),('c_e8705a',5.0),('c_f4efe2',5.8),('c_5aa86a',5.2),('c_e8a0b0',6))):
        x=-9.6+k*2.1; m.cx(c,(x,0,-14),(2.05,h,1.4)); m.cx('c_b5532f',(x,h,-13.9),(2.2,.22,1.8)); m.cx('c_f6f2ea',(x,.05,-13.29),(.72,1.75,.05)); m.cx('c_2f5a3a' if k%2 else 'c_7a2e24',(x,.05,-13.26),(.56,1.62,.05))
        for y in(2.35,4.0):
            if y+1<h:
                for s in(-.48,.48): m.cx('c_f6f2ea',(x+s,y,-13.29),(.56,1.05,.05)); m.cx('c_5a86a8',(x+s,y+.07,-13.26),(.42,.9,.05)); m.cx('m_2a2e36',(x+s,y-.02,-13.12),(.6,.05,.3)); [m.cx('m_2a2e36',(x+s-.27+q*.09,y,-12.99),(.02,.38,.02)) for q in range(7)]
    # janela de fábrica
    m.cx('v_cfe8f6',(2.9,1.9,-6.2),(4,2.0,.05)); [m.cx('m_39404e',(.9+k*.5,1.9,-6.05),(.06,2,.08)) for k in range(9)]; [m.cx('m_39404e',(2.9,1.9+k*.5,-6.05),(4,.06,.08)) for k in range(5)]
    # parede da direita (x=-6.2): tijolo, quadro de ferramentas, armários
    m.cx(TJ,(-6.4,0,0),(.4,5.4,14)); m.cx('c_1d3f86',(-6.17,0,0),(.06,1.1,14)); m.cx('c_ffc23d',(-6.16,1.1,0),(.09,.09,14))
    # quadro de ferramentas (parede do fundo, x -1.9..0.6 fica escondido pelo piloto; põe-se mais alto)
    m.cx(TA,(-.55,1.65,-5.93),(1.75,1.35,.06),b=.01); m.cx('m_39404e',(-.55,1.6,-5.95),(1.86,1.46,.04))
    for k in range(6):   # chaves de bocas
        x=-1.3+k*.13; h=.34+k*.05; m.cx('m_c9ced6',(x,2.75-h,-5.88),(.035,h,.02)); m.toro('m_c9ced6',(x,2.78,-5.88),.035,.014,10,5,rx=90); m.toro('m_c9ced6',(x,2.75-h-.03,-5.88),.03,.013,10,5,rx=90,ang=260)
    for k in range(4): m.cil('c_d8302e' if k%2 else 'c_ffc23d',(-.4+k*.11,2.55,-5.87),.024,.2,8); m.cil('m_c9ced6',(-.4+k*.11,2.3,-5.87),.009,.26,6)
    m.cil(TA,(.17,2.1,-5.87),.02,.55,8); m.cx('m_39404e',(.17,2.62,-5.87),(.26,.1,.1),b=.02); m.toro('c_d8302e',(-.95,1.95,-5.86),.13,.03,18,6,rx=90); m.cx('m_c9ced6',(-.25,1.85,-5.87),(.44,.13,.02),rz=8); m.cx('c_ff8a1a',(-.52,1.78,-5.87),(.15,.24,.05),rz=8,b=.03)
    # bancada com torno, gavetas e motor em cima
    m.cx(TA,(-.55,.92,-5.5),(2.2,.1,.85),b=.02); m.cx('m_39404e',(-.55,0,-5.55),(2.05,.12,.7)); [m.cx('c_d8302e',(-1.25+k*.7,.12,-5.52),(.66,.78,.7),b=.02) for k in range(3)]; [m.cx('m_d8dce2',(-1.25+k*.7,.32+j*.24,-5.15),(.4,.035,.03),b=.01) for k in range(3) for j in range(3)]; [m.cx('c_8e1a1c',(-1.25+k*.7,.42+j*.24,-5.165),(.62,.014,.01)) for k in range(3) for j in range(2)]
    m.cx('m_4a6aa8',(-1.35,1.02,-5.4),(.22,.16,.2),b=.02); m.cx('m_4a6aa8',(-1.35,1.14,-5.27),(.24,.1,.06),b=.01); m.cx('m_4a6aa8',(-1.35,1.14,-5.45),(.24,.1,.06),b=.01); m.cil('m_c9ced6',(-1.35,1.13,-5.05),.015,.2,6,rx=-90)
    with m.em((-.35,1.02,-5.5)):   # bloco de motor em V
        m.cx('m_8a92a0',(0,0,0),(.5,.24,.36),b=.03)
        for s in(-1,1): m.cx('m_c9ced6',(0,.2,s*.13),(.5,.22,.16),rx=s*32,b=.02); m.cx('c_d8302e',(0,.38,s*.25),(.48,.06,.17),rx=s*32,b=.02); [m.tubo('m_e0a040',[(-.18+k*.12,.3,s*.27),(-.18+k*.12,.26,s*.4),(-.2+k*.12,.08,s*.42)],.024,7) for k in range(4)]
        m.torno('m_c9ced6',[(.13,0),(.13,.08),(.05,.1),(.05,.14),(.17,.15),(.17,.19),(0,.19)],(0,.42,0),16)
    # torre de ferramentas vermelha (direita) e estante de pneus
    m.cx('c_d8302e',(-5.6,.12,-4.6),(.85,1.35,.7),b=.03); [m.cx('c_b32224',(-5.6,.2+k*.2,-4.24),(.78,.18,.03),b=.01) for k in range(6)]; [m.cx('m_e4e8ee',(-5.6,.3+k*.2,-4.21),(.6,.03,.03),b=.01) for k in range(6)]; m.cx('c_1a1c22',(-5.6,1.47,-4.6),(.9,.05,.74),b=.01); [m.cil('c_1a1c22',(-5.6+sx*.33,.06,-4.6+sz*.28),.06,.05,10,rz=90) for sx in(-1,1) for sz in(-1,1)]
    def pneu(p,rx=0,ry=0,rz=0,q=.33,c='m_c9ced6'):
        with m.em(p,ry,rx,rz): m.torno('c_1e2026',[(.58*q,-.36*q),(.92*q,-.36*q),(q,-.24*q),(q,.24*q),(.92*q,.36*q),(.58*q,.36*q)],n=22); m.torno(c,[(0,.2*q),(.2*q,.22*q),(.24*q,.1*q),(.5*q,.14*q),(.6*q,.34*q)],n=22); [m.cx(c,(math.cos(a)*.36*q,.1*q,math.sin(a)*.36*q),(.44*q,.1*q,.1*q),ry=-math.degrees(a),b=.01) for a in np.arange(5)*2*math.pi/5]
    for y in(.5,1.35,2.2): m.tubo('m_ffc23d',[(-6.1,y,-3.3),(-5.5,y,-3.3),(-5.5,y,-.7),(-6.1,y,-.7)],.03,6)
    for z in(-3.3,-.7): m.cx('m_39404e',(-5.5,0,z),(.07,2.9,.07)); m.cx('m_39404e',(-6.08,0,z),(.07,2.9,.07))
    for j,y in enumerate((.86,1.71,2.56)): [pneu((-5.76,y,-2.95+k*.44),rz=90,q=.35,c=('m_c9ced6','m_e8b84a','m_d8302e')[j]) for k in range(6)]
    # pneus empilhados, barris, jerricans, macaco, cones, compressor
    for k in range(4): pneu((-2.15+.02*(k%2),.13+k*.245,-4.65),ry=k*20)
    pneu((-2.75,.34,-4.35),rx=70,ry=25,c='m_e8b84a')
    for x,z,c in((.95,-5.3,'c_1d4fc0'),(1.6,-5.35,'c_ffc23d')): m.torno(c,[(0,0),(.29,0),(.3,.02),(.3,.28),(.315,.3),(.3,.32),(.3,.58),(.315,.6),(.3,.62),(.3,.88),(.27,.9),(0,.9)],(x,0,z),22); m.cil('m_39404e',(x+.12,.9,z),.04,.03,8)
    m.cx('c_d8302e',(2.25,0,-5.2),(.36,.46,.2),b=.04); m.tubo('c_b32224',[(2.12,.45,-5.2),(2.14,.54,-5.2),(2.32,.54,-5.2),(2.34,.45,-5.2)],.02,6)
    with m.em((3.3,0,-4.9),ry=12): m.cil('c_1d4fc0',(-.5,.42,0),.25,1.0,18,rz=-90); m.esf('c_1d4fc0',(-.5,.42,0),.25,14,8); m.esf('c_1d4fc0',(.5,.42,0),.25,14,8); m.cx('m_39404e',(.1,.66,0),(.5,.3,.3),b=.03); m.torno('m_c9ced6',[(.02,0),(.17,0),(.17,.05),(.02,.05)],(-.28,.82,.02),16,rx=90); [pneu((s*.4,.12,.24),rx=90,q=.12) for s in(-1,1)]
    for x,z in((-3.1,-2.6),(3.0,-3.0),(-4.5,-3.7)): m.cx('c_ff6a1a',(x,0,z),(.36,.03,.36),b=.01); m.torno('c_ff6a1a',[(.14,.03),(.095,.22)],(x,0,z),16); m.torno('c_f6f6f2',[(.095,.22),(.07,.34)],(x,0,z),16); m.torno('c_ff6a1a',[(.07,.34),(.03,.52),(0,.52)],(x,0,z),16)
    with m.em((-3.6,0,-.9),ry=35): m.cx('c_d8302e',(0,.06,0),(.26,.13,.75),b=.03); m.cil('m_c9ced6',(0,.15,-.22),.1,.05,12); m.tubo('m_39404e',[(0,.15,.3),(0,.8,.75)],.025,6); m.cx('c_1a1c22',(0,.78,.74),(.26,.05,.05),rx=-40); [m.cil('m_39404e',(sx*.13-.02,.06,sz),.06,.05,10,rz=-90) for sx in(-1,1) for sz in(-.3,.3)]
    # letreiro ITM e tubos de luz no teto
    m.cx('c_12224f',(-.55,3.35,-5.86),(2.3,.95,.12),b=.05)
    for a,b in(((-1.72,3.33),(.62,3.33)),((-1.72,4.32),(.62,4.32)),((-1.72,3.33),(-1.72,4.32)),((.62,3.33),(.62,4.32))): m.tubo('e_ffd23f',[(a[0],a[1],-5.76),(b[0],b[1],-5.76)],.024,7)
    for x in(-4.2,-.8,2.6): m.tubo('m_39404e',[(x,5.6,-3.6),(x,4.3,-3.6)],.012,5); m.torno('c_1d3f86',[(.42,0),(.4,.05),(.14,.24),(.05,.34),(0,.34)],(x,4.0,-3.6),20); m.torno('c_f6f2ea',[(.04,.22),(.38,.02)],(x,4.0,-3.6),20); m.esf('e_fff0c0',(x,4.05,-3.6),.12,12,8)
    # linhas pintadas à volta do prato: quadrado de box com cantos e faixa xadrez
    for s in(-1,1): m.cx('c_ffc23d',(s*2.5,0,0),(.12,.006,5.0)); m.cx('c_ffc23d',(0,0,s*2.5),(5.12,.006,.12))
    [m.cx('c_f6f6f2' if (i+j)%2 else 'c_1a1c22',(-2.3+i*.2,0,2.75+j*.2),(.2,.005,.2)) for i in range(24) for j in range(2)]
    m.tubo('c_ff8a1a',[(3.2+.38*math.cos(a),.03+a*.004,-3.9+.38*math.sin(a)) for a in np.linspace(0,14,60)],.025,6)
for n,f in G.items(): q=Mod(sum(map(ord,n))); f(q); print(n,*q.gravar(n,'gal_'))
@mod
def gx_fora(m):
    """o galpão visto de fora (assenta por fora das paredes 44 x 30 x 9): tijolo em baixo, chapa azul, janelas acesas, telhado, letreiro e portão às riscas"""
    from colegio56 import texto
    L,P,H=22.35,15.35,9.3; TJ='c_b8583a'; CH='c_2c4a78'; CH2='c_355890'; r=m.r
    def lado(w,ry,p,frente=False):
        a=math.radians(ry)
        with m.em((math.sin(a)*p,0,math.cos(a)*p),ry):
            for x0,x1 in(((-w/2,-4.3),(4.3,w/2)) if frente else ((-w/2,w/2),)):
                m.cxf(TJ,((x0+x1)/2,0,0),(x1-x0,2.4,.22)); m.cxf('c_e8e0d0',((x0+x1)/2,2.4,0),(x1-x0,.16,.34)); m.cxf('c_8a8478',((x0+x1)/2,0,0),(x1-x0,.35,.32))
                for j in range(7):
                    n=int((x1-x0)/.9)
                    for i in range(n+1): 
                        x=x0+.25+i*.9+(.45 if j%2 else 0)
                        if x+.4<x1 and r.random()<.35: m.cxf('c_'+r.choice(['c86a48','a84a30','c4704e']),(x,.45+j*.27,.02),(.42,.2,.22))
            x0,x1=-w/2,w/2
            if frente:
                for a0,a1,y0 in((x0,-4.3,2.5),(4.3,x1,2.5),(-4.3,4.3,5.2)): chapa(a0,a1,y0,H)
            else: chapa(x0,x1,2.5,H)
            m.cxf('c_e8e0d0',(0,H,0),(w+.5,.35,.6)); m.cxf('c_f2b41e',(0,H-.5,0),(w,.22,.3))
            for x in np.arange(x0+3,x1-2,5.6):
                if frente and abs(x)<7.4: continue
                m.cxf('c_1c2230',(x,4.4,.02),(2.7,1.9,.2)); [m.cxf('e_ffd88a' if r.random()<.75 else 'v_3a5a78',(x-.63+q*1.26,4.52+s*.85,.16),(1.14,.76,.08)) for q in(0,1) for s in(0,1)]; m.cxf('c_e8e0d0',(x,4.2,.1),(3.0,.18,.4))
            for x in(x0+.4,x1-.4): m.tubo('c_e8e0d0',[(x,H-.1,.35),(x,.1,.35)],.09,6)
    def chapa(x0,x1,y0,y1):
        n=int((x1-x0)/.62); 
        for i in range(n): m.cxf(CH if i%2 else CH2,(x0+(i+.5)*(x1-x0)/n,y0,0),((x1-x0)/n+.01,y1-y0,.18 if i%2 else .1))
    lado(2*L,0,P,True); lado(2*L,180,P); lado(2*P,90,L); lado(2*P,-90,L)
    m.telhado2('c_4a5568',2*L,2*P,3.2,(0,H+.35,0),.6,'c_2c4a78'); 
    for x in(-15,-5,5,15): m.torno('c_c8ccd2',[(.5,0),(.5,.9),(.8,1.0),(.8,1.3),(0,1.7)],(x,H+3.4,0),12)
    for s in(-1,1): m.cx('c_c8ccd2',(s*18,H+1.4,6),(2.2,1.3,1.6),b=.08); m.cil('c_2a2c34',(s*18,H+1.75,6.82),.5,.05,14,rx=90)
    # portão: moldura às riscas, letreiro com lâmpadas e holofotes
    for s in(-1,1): m.cx('c_2a2c34',(s*4.35,0,P+.15),(.6,5.3,.6),b=.05); [m.cx('c_f4c81e' if k%2 else 'c_1c1c20',(s*4.35,.2+k*.5,P+.46),(.5,.5,.05)) for k in range(10)]
    m.cx('c_12224f',(0,6.2,P+.4),(15,2.5,.45),b=.2); m.cx('c_f2b41e',(0,6.05,P+.3),(15.5,2.8,.3),b=.2); texto(m,'e_ffffff','GALPÃO ITM',(0,6.75,P+.68),1.5,.16)
    for i in range(24):
        for y in(6.32,8.5): m.esf('e_ffd84a',(-7.15+i*.622,y,P+.66),.09,6,4)
    for x in(-6.5,0,6.5): m.tubo('c_2a2c34',[(x,8.8,P+.3),(x,9.5,P+1.2)],.05,5); m.cx('e_fff0c8',(x,9.35,P+1.3),(.6,.25,.4),rx=35)
    # mural da bandeira de xadrez de um lado e das riscas do outro
    for i in range(12):
        for j in range(4): m.cxf('c_f4f4f0' if (i+j)%2 else 'c_1c1c22',(-20.6+i*1.1,.4+j*.5,P+.16),(1.1,.5,.08))
    for j,c in enumerate(('c8202e','f4f4f0','f2b41e','2a6fdb')): m.cxf('c_'+c,(14,.4+j*.5,P+.16),(14,.5,.08))
    texto(m,'c_1c1c22','OFICINA',(14,1.0,P+.28),.95,.06)
@mod
def gx_canto(m):
    """arrumos de rua da oficina: contentor, pneus, bidões, paletes e carrinha"""
    m.cx('c_c8482a',(0,0,0),(2.6,2.7,6.2)); [m.cx('c_a83820',(s*1.31,.1,-2.9+i*.45),(.05,2.45,.2)) for i in range(14) for s in(-1,1)]; [m.cx('c_e8e0d0',(x,.1,3.14),(1.2,2.5,.06)) for x in(-.63,.63)]; [m.cx('m_8a909a',(x,.3,3.2),(.06,2.1,.06)) for x in(-.2,.2)]
    for x,z,n in((3,2,4),(3.9,1.4,3),(3.2,.8,2)): [m.toro('c_1e1e24',(x,.16+i*.3,z),.38,.17,14,7) for i in range(n)]
    for x,z,c in((3,-1,'2a6fdb'),(3.8,-1.3,'f2b41e'),(3.3,-2,'c8202e')): m.cil('c_'+c,(x,0,z),.36,1.05,14); [m.toro('c_e8e8e8',(x,y,z),.37,.03,14,4) for y in(.35,.7)]
    for i in range(5): m.cx('f_k5_tabuas@c89a5a',(3.6,.05+i*.16,-3.6),(1.4,.1,1.2),ry=i*4)
