"""Clube de Literatura (sala de aula gigante em estilo ANIME: a_ = toon com contorno) e Hospital do Doutor (consultório gigante). Tudo à escala: 1 m real = 22 m (os karts são miniaturas)."""
from k56 import *
W1='a_d8a878'; W2='a_b07a50'; W3='a_8a5a3c'; ME='a_5a6680'; CR='a_fff4e4'; RS='a_ff9ab8'; K=22.
@mod
def cl_mesa(m):
    """carteira escolar gigante: tampo de madeira, gaveta, pés de metal azul (13 x 16 x 9)"""
    m.cx(W1,(0,15.2,0),(14,.8,9.6),b=.25); m.cx('a_e8bc8c',(0,15.95,0),(13.4,.1,9.0)); m.cx(ME,(0,12.2,.6),(12.2,3.0,7.6),b=.2); m.cx('a_3a4460',(0,12.6,4.45),(11,2.2,.1))
    for x in(-5.9,5.9):
        for z in(-3.9,3.9): m.cil(ME,(x,0,z),.42,15.2,10); m.cil('a_2a3048',(x,0,z),.62,.7,10)
        m.cx(ME,(x,2.4,0),(.5,.5,7.8)); 
    m.cx(ME,(0,2.4,-3.9),(11.8,.5,.5)); m.cil('a_c8ccd8',(6.3,11,0),.18,1.6,8)
@mod
def cl_cadeira(m):
    m.cx(W2,(0,9.2,0),(8.6,.6,8.4),b=.25); m.grelha(W2,lambda u,v:(-4.2+8.4*u,14+5.2*v,-4.2-.5*math.cos(math.pi*(u-.5))),10,3); m.grelha(W2,lambda u,v:(4.2-8.4*u,14+5.2*v,-4.55-.5*math.cos(math.pi*(u-.5))),10,3); m.cx(W2,(0,19.1,-4.8),(8.5,.3,.7),b=.1); m.cx(W2,(0,13.8,-4.7),(8.5,.3,.6),b=.1)
    for x in(-3.7,3.7): m.tubo(ME,[(x,0,3.7),(x,9.1,3.3)],.35,9); m.tubo(ME,[(x,0,-4.6),(x,9.2,-4),(x,19,-4.9)],.35,9); m.tubo(ME,[(x,3,3.6),(x,3,-4.4)],.25,7)
@mod
def cl_janela(m):
    """tramo de parede com janelas altas, cortinas e sol (44 x 66)"""
    m.parede(CR,44,66,[(3,20,18,38,'v'),(23,20,18,38,'v')],2.2,'a_fbfbff',vidro='e_cfeaff',barras=(0,1),moldura='a_e8d8c4'); m.cx('a_c89a70',(0,0,.4),(44,9,.8),b=.2); m.cx('a_a87850',(0,9,.5),(44,.9,1.2),b=.2); m.cx('a_e8d8c4',(0,18.3,1.2),(44,1.2,3.2),b=.3); m.cx('a_d8c4b0',(0,63.5,.6),(44,2.5,1.6),b=.3); m.tubo('a_8a7a6a',[(-21.5,60.5,1.8),(21.5,60.5,1.8)],.35,8)
    for c in(-20,-1.2,1.2,20): 
        for k in range(5): x=c+(k-2)*.9*(1 if abs(c)>5 else .6); m.grelha('a_ffc4d0' if k%2 else 'a_ffb0c4',lambda u,v,x=x:(x-.6+1.2*u,60.5-43*v,1.9+.5*math.sin(math.pi*u)+.25*math.sin(9*v+x)),4,8); 
        m.toro(RS,(c,34,2.0),2.0,.3,14,6)
@mod
def cl_quadro(m):
    """parede do quadro verde (88 x 66) com frase a giz, relógio e estrado"""
    m.cx(CR,(0,0,-1.2),(88,66,2)); m.cx('a_c89a70',(0,0,.2),(88,9,.8)); m.cx('a_a87850',(0,9,.4),(88,.9,1.2)); m.cx(W3,(0,17.5,.3),(66,30,1.2),b=.3); m.cx('a_2f6a50',(0,19,.6),(63,27,1.1)); m.cx(W3,(0,16.6,1.6),(60,.9,2.6),b=.2)
    for x,c in((-20,'a_ffffff'),(-17,'a_ff9ab8'),(-14.5,'a_ffe08a'),(12,'a_ffffff')): m.cil(c,(x,17.9,2),.4,2.4,8,rz=90)
    m.cx('a_4a5a90',(20,17.5,2.2),(5,1.8,2),b=.3)
    def risco(P,c='a_f6fff8',e=.28): m.tubo(c,[(x,y,1.78) for x,y in P],e,5)
    risco([(.0+q*math.cos(t),0) for q,t in()]) if False else None
    H=[(16*math.sin(t)**3*.42,(13*math.cos(t)-5*math.cos(2*t)-2*math.cos(3*t)-math.cos(4*t))*.42+33) for t in np.linspace(0,6.28,30)]; risco([(x+18,y) for x,y in H],'a_ff9ab8',.34)
    for j in range(4): 
        L=(26,22,28,16)[j]; x=-29
        while x<-29+L: w=m.r.uniform(1.6,4.2); risco([(x+q*w,40-j*4.6+.7*math.sin(q*9+x)) for q in np.linspace(0,1,8)]); x+=w+1.2
    risco([(-29,21.5),(5,21.5)],'a_ffe08a')
    for i in range(3): m.cx(('a_fffbe8','a_ffd8e4','a_d8ecff')[i],(-38,24+i*9,.1),(7,7.6,.3),0,.05,rz=(i-1)*4) 
    m.torno('a_fbfbff',[(0,0),(4.6,0),(4.6,.8),(4,1),(0,1)],(0,55,0),26,rx=90); m.toro(W3,(0,55,.9),4.6,.4,26,6,rx=90); m.cx('a_2a2a3a',(0,55,1.1),(.4,3.2,.2)); m.cx('a_2a2a3a',(1.1,54.9,1.1),(2.2,.4,.2))
@mod
def cl_parede(m):
    """parede do fundo com cacifos, cortiça com papéis e armário (88 x 66)"""
    r=m.r; m.cx(CR,(0,0,-1.2),(88,66,2)); m.cx('a_c89a70',(0,0,.2),(88,9,.8)); m.cx('a_d8a878',(0,24,.3),(60,24,.8),b=.2); m.cx('a_c8905a',(0,25,.7),(57.6,21.6,.6))
    for i in range(16): m.cx('a_'+r.choice(['fffbe8','ffd8e4','d8ecff','e4ffd8','ffffff']),(-25+(i%8)*7.2+r.uniform(-1,1),27+(i//8)*10+r.uniform(-1,1),1.35),(5,6.6,.2),rz=r.uniform(-8,8)); m.esf('a_ff5a7a',(-25+(i%8)*7.2,33.4+(i//8)*10,1.7),.4,7,5)
    for i in range(8):
        for j in range(2): m.cx(W2,(-24.5+i*7,j*8.6,3.6),(6.8,8.4,7),b=.2); m.cx('a_6a4430',(-24.5+i*7,j*8.6+.8,7.0),(5.6,6.8,.3)); m.cx('a_'+r.choice(['ff9ab8','8ab8ff','ffe08a','9ae0b0']),(-24.5+i*7,j*8.6+.9,5.4),(3.4,r.uniform(2,5),3),r.uniform(-15,15),b=.3)
    m.cx('a_e8d0b0',(0,17.4,3.6),(56.8,.6,7.6),b=.15)
@mod
def cl_porta(m):
    m.cx(CR,(0,0,-1.2),(44,66,2)); m.cx('a_c89a70',(0,0,.2),(44,9,.8)); 
    for x in(-9.5,9.5): m.cx(W1,(x,0,.6),(18,46,1.2),b=.2); m.cx('e_fff0d0',(x,24,1.0),(11,17,.8)); m.cx(W2,(x,5,1.0),(12,15,.7),b=.2)
    m.cx(W3,(0,46,.8),(40,2.4,2),b=.2); m.cx('a_fbfbff',(-15,52,1.2),(10,5,.6),b=.2); [m.cx('a_ff6a90',(-18+i*2,53,1.6),(1.2,2.6 if i%2 else 2.1,.3)) for i in range(4)]
@mod
def cl_estante(m):
    """estante gigante com livros (44 x 48 x 9)"""
    r=m.r; m.cx(W3,(0,0,-4),(44,48,1)); [m.cx(W2,(x,0,0),(1.2,48,9),b=.15) for x in(-21.4,0,21.4)]; [m.cx(W2,(0,y,0),(44,1.1,9),b=.15) for y in(0,11.6,23.2,34.8,46.9)]
    for y in(1.1,12.7,24.3,35.9):
        for s in(-1,1):
            x=(-20.6 if s<0 else .8)
            while x<(-1.6 if s<0 else 19.8):
                w=r.uniform(.9,2.0); h=r.uniform(7,9.8); c='a_'+r.choice(['e8607a','5a8ad8','f2c14a','6ab88a','9a78d0','f4f0e8','ff9a6a','4a5a90']); q=0 if r.random()<.88 else -9; m.cx(c,(x+w/2,y,.6),(w*.94,h,6.4),b=.1,rz=q); m.cx('a_fffbe8',(x+w/2,y+h*.7,3.82),(w*.6,.7,.06)); x+=w+(1.2 if q else .04)
def livro(m,c,p,t,ry,ab=False):
    with m.em(p,ry): m.cx('a_'+c,(0,0,0),t,b=.1); m.cx('a_fffbe8',(.12,.18,.12),(t[0],t[1]-.36,t[2]-.1)); m.cx('a_'+c,(0,t[1]-.2,0),(t[0]+.3,.24,t[2]+.3),b=.05); m.cx('a_'+c,(0,0,0),(t[0]+.3,.24,t[2]+.3),b=.05); m.cx('a_fff4c8',(0,t[1]+.04,t[2]*.15),(t[0]*.6,.04,t[2]*.14))
for i,cs in enumerate((('e8607a','5a8ad8','f2c14a'),('6ab88a','9a78d0'),('ff9a6a','4a5a90','ffc4d8','6ab88a'))):
    def f(m,cs=cs,i=i): [livro(m,c,(m.r.uniform(-.5,.5),k*1.9,m.r.uniform(-.4,.4)),(7.4,1.9,10),m.r.uniform(-18,18)) for k,c in enumerate(cs)]
    MODELOS['cl_livros%d'%i]=f
@mod
def cl_livroaberto(m):
    m.cx('a_e8607a',(0,0,0),(20,.4,14),b=.1); 
    for s in(-1,1): m.grelha('a_fffbe8',lambda u,v:(s*9.6*u if s>0 else -9.6*(1-u),.4+1.5*math.sin(math.pi*(.5*(1-(u if s>0 else 1-u))))**2+.2,6.6-13.2*v),10,2); [m.cx('a_8a90a8',(s*5.2,1.05+(.0),-5+k*1.5),(6.6,.05,.25)) for k in range(7)]
    m.grelha('a_ff5a7a',lambda u,v:(-.5+1*u,2.2-1.6*v*v,6+4*v),2,5)
@mod
def cl_lapis(m):
    with m.em((0,.95,0),rx=90): m.torno('a_ffc83a',[(.95,-9),(.95,7)],n=6,liso=False); m.torno('a_f0d0a0',[(.95,7),(.28,9.6)],n=6,liso=False); m.torno('a_3a3a48',[(.28,9.6),(0,10.4)],n=6); m.torno('a_c8ccd8',[(1.0,-10.2),(1.0,-9)],n=12); m.torno('a_ff8aa8',[(0,-11.8),(.9,-11.6),(.95,-10.2)],n=12)
@mod
def cl_borracha(m): m.cx('a_fbfbff',(0,0,0),(5,2.6,8.4),b=.5); m.cx('a_4a7ad8',(0,-.05,-1.4),(5.2,2.75,5.2),b=.3); m.cx('a_ffffff',(0,2.71,-1.4),(3,.05,1))
@mod
def cl_cha(m):
    """chávena de chá e bule da Yuri/Monika-free: serviço de porcelana"""
    m.torno('a_fbfbff',[(0,0),(4.6,.2),(5.4,.9)],n=24); m.torno('a_fbfbff',[(1.4,.6),(2.4,1.2),(3.4,3.2),(3.8,5)],n=24); m.torno('a_e8e4f0',[(3.6,5),(3.1,3.2),(2.2,1.5),(0,1.3)],n=24); m.torno('a_c8783a',[(3.4,4.3),(0,4.3)][::1],n=24); m.toro('a_ff9ab8',(0,5,0),3.7,.14,24,6); m.toro('a_fbfbff',(4.6,3,0),1.2,.32,16,7,rx=90)
@mod
def cl_cupcake(m):
    n=14
    m.torno('a_ff9ab8',[(2.4,0),(3.3,3)],n=n,liso=False); [m.torno('a_fff0f6',[(r_,0),(r_*1.05,.7),(r_*.6,1.5)],(0,2.9+k*1.15,0),18) for k,r_ in enumerate((3.5,2.7,1.7))]; m.esf('a_e83a5a',(0,6.9,0),.8,12,8); [m.cx('a_'+c,(2.6*math.cos(a),4.1+.3*(i%2),2.6*math.sin(a)),(.2,.7,.2),rz=40*i) for i,(a,c) in enumerate(zip(np.linspace(0,5.8,9),['5a8ad8','ffe08a','6ab88a']*3))]
@mod
def cl_mochila(m):
    m.cx('a_e8607a',(0,0,0),(11,13,7),b=2.2); m.cx('a_d04a68',(0,.8,3.6),(8.4,6.4,2.4),b=.9); m.cx('a_ffe08a',(0,6.2,4.9),(2,.6,.3)); m.toro('a_d04a68',(0,13,0),1.8,.4,14,6,rx=90); m.tubo('a_8a3a50',[(-5.4,8,2),(0,10.6,4.2),(5.4,8,2)],.22,6); m.esf('a_fbfbff',(4.2,8,4.4),1.1,10,8)
@mod
def cl_chao(m):
    """soalho anime: 44 x 44, tacos de madeira clara"""
    r=m.r
    for i in range(11):
        z=-22+i*4; x=-22; x-=r.uniform(0,9)
        while x<22: w=r.uniform(9,15); a,b=max(-22,x),min(22,x+w-.12); m.quad('a_'+r.choice(['d9a070','d49a68','dfa878','cf9462']),(b,0,z),(a,0,z),(a,0,z+3.88),(b,0,z+3.88)) if b>a else None; x+=w
    m.quad('a_a86f48',(22,-.03,-22),(-22,-.03,-22),(-22,-.03,22),(22,-.03,22))
@mod
def cl_teto(m):
    m.quad('a_f4ecdf',(-22,0,-22),(22,0,-22),(22,0,22),(-22,0,22)); [m.cx('a_dccfbc',(0,-.4,z),(44,.5,.6)) for z in(-22,0,22)]; m.cx('a_dccfbc',(0,-.4,0),(.6,.5,44)); m.cx('a_fbfbff',(11,-1.4,0),(12,1.4,26),b=.4); m.cx('e_fffbe8',(11,-1.6,0),(10.4,.4,24))
# ------------------------------------------------ consultório do Doutor
BR='c_f4f7fa'; VE='c_5ac0a8'; AZ_='c_3a7fc0'
@mod
def ho_chao(m):
    m.quad('f_k5_vinil@d8ecec',(22,0,-22),(-22,0,-22),(-22,0,22),(22,0,22),uv=[(4,0),(0,0),(0,4),(4,4)])
@mod
def ho_teto(m):
    m.quad('c_eef2f4',(-22,0,-22),(22,0,-22),(22,0,22),(-22,0,22)); [m.cx('m_b8c0c8',(x,-.2,0),(.4,.3,44)) for x in(-22,-7.3,7.3)]; [m.cx('m_b8c0c8',(0,-.2,z),(44,.3,.4)) for z in(-22,-7.3,7.3)]; m.cx('e_f4fbff',(0,-.5,0),(13.5,.5,13.5)); m.cx('m_b8c0c8',(-14.6,-.4,14.6),(10,.4,10)); [m.cx('c_5a666e',(-14.6,-.5,10+k*1.5),(9,.2,.6)) for k in range(7)]
@mod
def ho_parede(m):
    """parede do consultório 44 x 60: azulejo em baixo, faixa verde, calha técnica"""
    m.cx('f_k5_reboco@e4f0ee',(0,0,-1),(44,60,1.6)); m.cx('f_azulejo_balneario@f4ffff',(0,0,.1),(44,20,.6)); m.cx(VE,(0,20,.2),(44,1.6,.8)); m.cx('c_c8d4d8',(0,0,.5),(44,2.4,.5),b=.1); m.cx('m_b8c0c8',(0,30,.6),(44,1.6,1.4),b=.2); [m.cx('c_f4f7fa',(x,28,.9),(4,4,1),b=.3) for x in(-14,10)]; [m.cil('c_3a4048',(x+q,29.6,1.9),.4,.2,8,rx=90) for x in(-14,10) for q in(-.8,.8)]
@mod
def ho_janela(m):
    m.parede('f_k5_reboco@e4f0ee',44,60,[(5,24,34,26,'v')],2,'c_f4f7fa',vidro='e_bfe4ff',barras=(2,0)); m.cx('f_azulejo_balneario@f4ffff',(0,0,.1),(44,20,.6)); m.cx(VE,(0,20,.2),(44,1.6,.8)); [m.cx('c_f4f7fa',(0,48-k*1.5,1.2),(36,.16,1.2),rx=28) for k in range(8)]; m.cx('c_f4f7fa',(0,50,1.0),(37,1.6,2),b=.2); [m.torno('c_c8643a',[(1.8,0),(2.6,4)],(x,22,2.8),12) for x in(-12,12)]; [m.tubo('c_4f9a4a',[(x,26,2.8),(x+math.cos(a)*2,30,2.8+math.sin(a)*2),(x+math.cos(a)*4,29,2.8+math.sin(a)*3)],.35,5,raios=[.3,.6,.1]) for x in(-12,12) for a in np.linspace(0,5.5,8)]
@mod
def ho_porta(m):
    m.parede('f_k5_reboco@e4f0ee',44,60,[(8,0,28,46,'p','c_8ac8bc')],2,moldura='c_f4f7fa'); m.cx('v_9fd0e0',(0,26,-1.0),(10,14,.5)); m.cx('m_c8d0d8',(0,1,-1.0),(24,5,.4)); m.cx('c_f4f7fa',(0,50,.6),(26,6,.8),b=.3); [m.cx('c_2a6f60',(-9.6+i*2.1,51.6,1.1),(1.3,2.8 if i%3 else 2.3,.2)) for i in range(10)]
@mod
def ho_raiox(m):
    """negatoscópio com radiografias (parede)"""
    m.cx('c_3a4650',(0,24,.6),(34,20,1.6),b=.4); 
    for x in(-8.2,8.2): m.cx('e_bfe8ff',(x,25.4,1.3),(14.6,17,.5)); m.cx('v_16324a',(x,26,1.7),(12.4,15.6,.2))
    for k in range(8): [m.tubo('e_dff4ff',[(-8.2,39-k*1.5,2.0),(-8.2+s*3.6,38.6-k*1.5,2.0),(-8.2+s*4.6,36.4-k*1.4,2.0)],.26,4) for s in(-1,1)]
    m.tubo('e_dff4ff',[(-8.2,40.4,2),(-8.2,27,2)],.5,5); m.esf('e_dff4ff',(8.2,36.4,1.9),(3.8,4.2,.4),18,10); m.cx('e_dff4ff',(8.2,29.6,1.8),(4,3.4,.4),b=.3); [m.esf('v_16324a',(8.2+s*1.5,36.2,2.2),(1.0,1.2,.3),10,6) for s in(-1,1)]; [m.cx('v_16324a',(6.7+i*.75,31.6,2.05),(.12,1.4,.2)) for i in range(5)]
@mod
def ho_marquesa(m):
    """marquesa gigante com papel, almofada e pés cromados (18 x 17 x 44): a pista passa por baixo"""
    for x in(-7.4,7.4):
        for z in(-19,19): m.cil('m_c8d0d8',(x,0,z),.6,12.6,10); m.cil('c_2a3038',(x,0,z),1.0,1.4,10)
        m.cx('m_c8d0d8',(x,4,0),(.7,.7,38))
    m.cx(BR,(0,12.4,0),(17,1.8,43),b=.4); m.cx(VE,(0,14.2,0),(17.6,2.8,43.6),b=1.0); m.cx('c_fbfdff',(0,16.95,2),(11,.2,39)); m.cx('c_4aa894',(0,16.8,-17),(14,2.2,8),b=1.0); [m.cx('c_f4f7fa',(0,8.4,z),(15.6,3.6,10),b=.3) for z in(-11,0,11)]; [m.cx('m_9aa6b0',(7.9,10,z),(.3,.5,3)) for z in(-11,0,11)]
@mod
def ho_secretaria(m):
    """secretária do Doutor com computador, processos e candeeiro (40 x 17 x 20)"""
    m.cx('f_k5_tabuas@e0c49a',(0,16,0),(42,1.2,20),b=.3); [m.cx('c_f4f7fa',(s*16,0,0),(9,16,18),b=.3) for s in(-1,1)]; [m.cx('c_dfe8ec',(s*16,1+k*5,9.1),(8,4.4,.4),b=.2) for s in(-1,1) for k in range(3)]; [m.cx('m_9aa6b0',(s*16,3+k*5,9.5),(3,.4,.4)) for s in(-1,1) for k in range(3)]
    m.cx('c_2a3038',(-4,17.2,-4),(6,.4,4),b=.1); m.cx('c_2a3038',(-4,17.4,-4.6),(1,3,.8)); m.cx('c_2a3038',(-4,20,-4),(17,10,.9),b=.3); m.cx('e_3ab0d8',(-4,20.6,-3.5),(16,8.8,.1)); [m.cx('e_d8f8ff',(-4,27-k*1.4,-3.4),(12-k*1.3,.5,.1)) for k in range(5)]; m.cx('c_f4f7fa',(-4,17.2,2.4),(13,.6,4.4),b=.15); [m.cx('c_c8d4dc',(-9.3+i*1.2,17.75,1+j*1.1),(1,.2,.9)) for i in range(10) for j in range(3)]
    [m.cx('c_'+c,(12,17.2+k*.9,0),(7.4,.85,10),m.r.uniform(-9,9)) for k,c in enumerate(('f2d06a','8ac8bc','f4a88a','f2d06a','9ab8e0'))]; m.tubo('m_c8d0d8',[(18,17.2,-6),(18,25,-7),(14,29,-4)],.3,7); m.torno(VE,[(2.6,0),(.8,2.4)],(13.4,26.8,-3.6),14,rz=-24)
@mod
def ho_banco(m):
    m.torno(VE,[(0,0),(4.4,0),(4.8,.7),(4.6,1.8),(3.8,2.2),(0,2.3)],(0,10,0),20); m.cil('m_c8d0d8',(0,2,0),.6,8,10); [m.tubo('m_c8d0d8',[(0,2.6,0),(5*math.cos(a),1.4,5*math.sin(a))],.4,7) for a in np.linspace(0,5.03,5)]; [m.esf('c_2a3038',(5*math.cos(a),.7,5*math.sin(a)),.7,8,6) for a in np.linspace(0,5.03,5)]
@mod
def ho_armario(m):
    """armário de medicamentos com portas de vidro (30 x 44 x 10)"""
    r=m.r; m.cx(BR,(0,0,-4.4),(30,44,.8)); [m.cx(BR,(x,0,0),(.9,44,10),b=.15) for x in(-14.6,0,14.6)]; [m.cx(BR,(0,y,0),(30,.9,10),b=.15) for y in(0,12,20,28,36,43.4)]; m.cx('c_dfe8ec',(0,.9,4.6),(29,11,.5),b=.2); m.cx('m_9aa6b0',(0,6,5),(.5,4,.4))
    for y in(12.9,20.9,28.9,36.9):
        for i in range(12):
            x=-13.4+i*2.35+(.6 if i>5 else 0); c=r.choice(['c_e8843a','c_f4f7fa','c_5ac0a8','c_3a7fc0','c_e84a5a'])
            if i%2: m.cil(c,(x,y,0),.9,r.uniform(3,4.6),12); m.cil('c_f4f7fa',(x,y+4.4,0),.75,.8,12)
            else: m.cx(c,(x,y,0),(1.8,r.uniform(3,5.4),3),b=.08); m.cx('c_ffffff',(x,y+1.2,1.55),(1.4,1,.06))
    m.cx('c_e63a4a',(0,38.4,4.9),(1.6,4.6,.4)); m.cx('c_e63a4a',(0,39.9,4.9),(4.6,1.6,.4))
@mod
def ho_soro(m):
    m.cil('m_c8d0d8',(0,1,0),.35,42,8); [m.tubo('m_c8d0d8',[(0,1.6,0),(5*math.cos(a),1,5*math.sin(a))],.35,6) for a in np.linspace(0,5.03,5)]; [m.esf('c_2a3038',(5*math.cos(a),.6,5*math.sin(a)),.6,8,6) for a in np.linspace(0,5.03,5)]; m.tubo('m_c8d0d8',[(-3,42,0),(-3,43,0),(3,43,0),(3,42,0)],.25,6); m.torno('v_bfe8f4',[(0,0),(1.5,.6),(1.9,2),(1.9,7),(.8,8.4),(0,8.4)],(3,33.4,0),14); m.torno('c_e84a5a',[(0,0),(1.4,.6),(1.8,2),(1.8,5)],(-3,34,0),14); m.torno('v_e8d0d4',[(1.8,5),(1.8,6.6),(.7,7.8),(0,7.8)],(-3,34,0),14); m.tubo('v_dff4ff',[(3,33.4,0),(3.4,24,1),(1,14,3),(4,6,5)],.14,5)
@mod
def ho_frasco(m):
    """frasco de comprimidos tombado com cápsulas"""
    m.torno('c_e8843a',[(0,0),(3.6,0),(3.6,9),(3,10),(3,11)],(-4,3.6,0),18,rz=90); m.torno('c_ffffff',[(3.62,2.2),(3.62,7.4)],(-4,3.6,0),18,rz=90); m.cil('c_f4f7fa',(6,0,5),3.5,1.8,18); [capsula(m,x,z,ry,c) for x,z,ry,c in((2,1,20,'e63a4a'),(4.4,-2.4,80,'3a7fc0'),(7,.6,-35,'f2c14a'),(1.6,-3.6,140,'5ac0a8'),(9,-3.2,10,'e63a4a'))]
def capsula(m,x,z,ry,c):
    with m.em((x,.85,z),ry): m.torno('c_'+c,[(0,-1.9)]+[(.85*math.cos(t),-1.05+.85*math.sin(t)) for t in np.linspace(-1.4,0,5)]+[(.85,0)],n=12,rx=90); m.torno('c_ffffff',[(.8,0)]+[(.8*math.cos(t),1.05+.8*math.sin(t)) for t in np.linspace(0,1.57,6)],n=12,rx=90)
@mod
def ho_seringa(m):
    with m.em((0,1.5,0),rx=90): m.torno('v_cfeaf4',[(1.4,-7),(1.4,5),(.5,6)],n=16); m.torno('c_8ae0b0',[(1.2,-1),(1.2,4.8)],n=16); m.torno('m_c8d0d8',[(.18,6),(.12,13)],n=6); m.torno(BR,[(2.3,-7.6),(2.3,-7)],n=16); m.torno(BR,[(.5,-13),(.5,-7)],n=10); m.torno(BR,[(0,-13.8),(1.9,-13.8),(1.9,-13)],n=16); m.torno('c_2a3038',[(1.3,-1.6),(1.3,-1)],n=16); [m.cx('c_2a6f60',(0,-5+k*1.4,1.42),(1.2,.12,.05)) for k in range(7)]
@mod
def ho_esteto(m):
    P=[(9*math.cos(t)*(1-.1*t),.8,7*math.sin(t)*(1-.08*t)) for t in np.linspace(0,4.6,18)]; m.tubo('c_2a3a5a',P,.55,8); e=P[-1]; m.tubo('m_c8d0d8',[e,(e[0]-3,.8,e[2]-4),(e[0]-3,1,e[2]-9)],.32,7); m.tubo('m_c8d0d8',[e,(e[0]+3,.8,e[2]-4),(e[0]+3,1,e[2]-9)],.32,7); [m.esf('c_2a3038',(e[0]+s*3,1,e[2]-9.3),.6,8,6) for s in(-1,1)]; m.torno('m_c8d0d8',[(0,0),(2.6,0),(2.8,.7),(1.4,1.7),(0,1.9)],(9,0,-1),20)
@mod
def ho_balanca(m): m.cx('c_dfe8ec',(0,0,0),(12,2,12),b=.5); m.cx('c_2a3038',(0,2,0),(9.6,.2,9.6)); m.cx('m_c8d0d8',(0,1,-5.6),(1.2,30,1)); m.cx(BR,(0,31,-5.4),(9,4,2),b=.4); m.cx('e_8affc0',(0,32,-4.3),(6,2,.2))
@mod
def ho_esqueleto(m):
    """esqueleto de aula (38 m) no suporte"""
    c='c_f0e8d4'; m.cil('m_9aa6b0',(0,0,-2),.4,37,8); m.cx('c_2a3038',(0,0,-2),(9,.8,9),b=.3); m.esf(c,(0,34.6,0),(2.5,2.9,2.7),16,10); m.cx(c,(0,31.4,.8),(2.6,1.6,2.2),b=.4); [m.esf('c_1a1a20',(s*.95,34.6,2.0),(.7,.8,.8),8,6) for s in(-1,1)]; [m.cx('c_1a1a20',(-.9+k*.45,31.9,1.95),(.07,.7,.1)) for k in range(5)]
    [m.cx(c,(0,18+k*1.0,-.4),(1.2,.75,1.2),b=.15) for k in range(13)]
    for k in range(9): y=29-k*1.15; q=3+1.2*math.sin(math.pi*(k+1)/10); [m.tubo(c,[(0,y,-.6),(s*q,y-.3,-.2),(s*q*.85,y-1.1,1.6),(s*.4,y-1.3,2.2)],.26,5) for s in(-1,1)]
    m.torno(c,[(1.4,0),(3.4,2.4),(3.0,3)],(0,16,0),14); 
    for s in(-1,1): m.tubo(c,[(s*.6,29.6,0),(s*4.8,29.4,0),(s*5.2,22.6,.2),(s*5.5,16,1)],.42,6); [m.tubo(c,[(s*5.5,16,1),(s*(5.1+k*.35),14,1.4+k*.2)],.16,4) for k in range(4)]; m.tubo(c,[(s*2.2,16.4,0),(s*2.3,9,.3),(s*2.2,1.8,0)],.55,7); m.esf(c,(s*2.3,9,.3),.85,8,6); m.cx(c,(s*2.2,.9,1.2),(1.5,.9,4),b=.3)
