"""Rio e São Paulo: rochedos, praia, prédios, lojas, arena."""
from k56 import *
def morro(m,R_,H,sem,verde=.45,esguio=1.0):
    """morro de granito carioca: domo com estrias verticais, mata na base e no topo"""
    rg=np.random.default_rng(sem); fa=rg.uniform(0,6.28,6)
    def f(u,v):
        a=-2*math.pi*u; t=v; r=R_*(math.cos(t*math.pi/2)**(.62*esguio))*(1+.10*math.sin(2*a+fa[0])+.06*math.sin(3*a+fa[1])+.035*math.sin(7*a+fa[2]+3*t)+.02*math.sin(13*a+fa[3]))
        y=H*(math.sin(t*math.pi/2)**(1.15))+H*.018*math.sin(9*t+4*a+fa[4]); return(r*math.cos(a)*1.0+H*.06*t*math.sin(fa[5]),y-1,r*math.sin(a)*.86)
    n=56; G=26
    for v0,v1,mt in((0,.16,'f_relva@7a9a58'),(.16,.86,'f_k5_rocha@a39a90'),(.86,1.0,'f_relva@7a9a58')): m.grelha(mt,lambda u,v:f(u,v0+(v1-v0)*v),n,max(3,int(G*(v1-v0))),uvk=(2*math.pi*R_/9,H*(v1-v0)/9))
    r=random.Random(sem)
    for k in range(int(70*verde*2)):   # tufos de mata nas fendas
        u=r.random(); v=r.choice((r.uniform(.02,.2),r.uniform(.8,.98),r.uniform(.2,.8))); p=f(u,v); e=R_*r.uniform(.05,.11); m.pedra('f_relva@'+r.choice(('5f8a3f','6f9a4a','4f7a38')),(p[0],p[1]-e*.4,p[2]),(e*1.6,e*1.1,e*1.6),k,1,.5)
@mod
def br_pao(m): morro(m,46,96,3,.4,1.15)
@mod
def br_morro1(m): morro(m,70,52,5,.7,.8)
@mod
def br_morro2(m): morro(m,58,78,8,.55,1.0)
@mod
def br_quiosque(m):
    m.cx('c_e9e2d2',(0,0,0),(5.2,.25,5.2),b=.05); m.cx('f_k5_tabuas@9a6a42',(0,.25,0),(3.2,1.1,3.2),b=.05); m.cx('c_f4f1e8',(0,1.35,0),(3.6,.1,3.6),b=.03)
    for x in(-1.6,1.6):
        for z in(-1.6,1.6): m.cil('c_f4f1e8',(x,1.3,z),.07,1.5,8)
    m.telhado4('f_madeira@c89a5a',4.4,4.4,1.5,(0,2.8,0),.5,cum=.01)
    for k in range(4):
        with m.em(ry=k*90): m.cx('c_0f7a4a',(0,2.35,2.2),(4.2,.42,.05)); [m.cx('c_f8d23a',(-1.8+i*.9,2.35,2.24),(.45,.42,.03)) for i in range(5)]
    for i in range(6): m.cil(('c_d8322a','c_2f9a4a','c_f2b52a')[i%3],(-1.2+i*.45,1.45,1.3),.07,.28,8)
    m.esf('c_4f9a3a',(1.1,1.62,1.1),.17,10,7); m.esf('c_4f9a3a',(1.35,1.62,.8),.17,10,7)
    for a in(40,150,270):
        x,z=3.4*math.cos(math.radians(a)),3.4*math.sin(math.radians(a)); m.cil('c_f4f1e8',(x,0,z),.05,.75,8); m.cil('c_f4f1e8',(x,.72,z),.45,.05,16)
        for q in(-1,1): m.cx('c_d8322a',(x+q*.75,0,z),(.42,.42,.42),b=.04); m.cx('c_d8322a',(x+q*.94,.42,z),(.05,.45,.42),b=.02)
def guardasol(m,c1,c2,x=0,z=0,e=1):
    with m.em((x,0,z),e=e):
        m.cil('c_efe9dc',(0,0,0),.035,2.3,6); n=8
        for k in range(n):
            a,b=2*math.pi*k/n,2*math.pi*(k+1)/n; P=lambda r,y,t:(r*math.cos(t),y,r*math.sin(t)); t=(a+b)/2
            for q in((P(1.5,1.78,a),(0,2.4,0),P(1.5,1.78,b)),(P(1.5,1.78,b),(0,2.38,0),P(1.5,1.78,a))): m.tri('c_'+(c1 if k%2 else c2),q)
            m.quad('c_'+(c1 if k%2 else c2),P(1.5,1.6,b),P(1.5,1.78,b),P(1.5,1.78,a),P(1.5,1.6,a)) if False else None
        m.esf('c_efe9dc',(0,2.42,0),.05,6,4)
def cadeira(m,c,x,z,ry):
    with m.em((x,0,z),ry):
        m.quad('c_'+c,(.3,.32,.3),(.3,.28,-.3),(-.3,.28,-.3),(-.3,.32,.3)); m.quad('c_'+c,(-.3,.32,.3),(-.3,.28,-.3),(.3,.28,-.3),(.3,.32,.3)); m.quad('c_'+c,(.3,.28,-.3),(.3,.95,-.65),(-.3,.95,-.65),(-.3,.28,-.3)); m.quad('c_'+c,(-.3,.28,-.3),(-.3,.95,-.65),(.3,.95,-.65),(.3,.28,-.3))
        for sx in(-.32,.32): m.tubo('m_c8ccd2',[(sx,0,.35),(sx,.34,-.2),(sx,.97,-.66)],.02,5); m.tubo('m_c8ccd2',[(sx,0,-.45),(sx,.36,.3)],.02,5)
for i,(a,b) in enumerate((('e63946','ffffff'),('f2c12e','1f7a4a'),('2a6fdb','ffffff'),('ff8a2a','ffe9b0'))):
    def f(m,a=a,b=b):
        guardasol(m,a,b); cadeira(m,a,.9,.5,20); cadeira(m,b if b!='ffffff' else 'f2c12e',-.8,.6,-15); m.cx('c_'+b,(0,.01,1.7),(.9,.03,1.8)); m.cx('c_e8e8e8',(.3,0,-.7),(.55,.4,.35),b=.04); m.cx('c_'+a,(.3,.4,-.7),(.57,.08,.37),b=.02)
    MODELOS['br_praia%d'%i]=f
@mod
def br_volei(m):
    for x in(-4,4): m.cil('c_f2c12e',(x,0,0),.06,2.5,8)
    for i in range(33): m.cx('c_f4f4f4',(-4+i*.25,1.5,0),(.02,.95,.02))
    for i in range(5): m.cx('c_f4f4f4',(0,1.5+i*.23,0),(8,.02+(.05 if i==4 else 0),.02))
    for x,z,w,d in((0,-6,8,.06),(0,6,8,.06),(-4,0,.06,12),(4,0,.06,12)): m.cx('c_2a6fdb',(x,.01,z),(w,.03,d))
@mod
def br_salvavidas(m):
    for x in(-1,1):
        for z in(-1,1): m.tubo('c_f4f1e8',[(x*1.25,0,z*1.25),(x,2.6,z)],.09,6)
    m.cx('f_k5_tabuas@d8322a',(0,2.6,0),(2.9,.14,2.9)); m.cx('c_d8322a',(0,2.74,-.2),(2.1,1.7,1.9),b=.05); m.cx('v_9fd0e8',(0,3.4,.78),(1.7,.8,.05)); m.telhado4('c_f4f1e8',2.3,2.1,.7,(0,4.45,-.2),.3,cum=.01); m.gradeamento('c_f4f1e8',2.8,.8,(0,2.74,1.4))
    for i in range(8): m.cx('f_k5_tabuas@c8a070',(0,.3*i+.15,2.6-.15*i),(.9,.06,.25))
    m.cil('c_efe9dc',(1.2,4,-1.2),.04,3,6); m.quad('c_d8322a',(1.2,7,-1.2),(1.2,6.2,-1.2),(2.4,6.4,-1.1),(2.4,7.1,-1.1)); m.quad('c_d8322a',(2.4,7.1,-1.1),(2.4,6.4,-1.1),(1.2,6.2,-1.2),(1.2,7,-1.2))
# ------------------------------------------------ prédios de São Paulo
def acende(m,r,c,t):
    """janela acesa com casa lá dentro: tons diferentes, cortinas dos lados ou estore a meio (eram quadrados brancos lisos)"""
    q=r.random(); a,b=('e_f0bc6a','e_8a5a30') if q<.34 else ('e_c8904e','e_6e4826') if q<.66 else ('e_8e6238','e_4c3420') if q<.84 else ('e_6f86ac','e_34435e'); x,y,z=c; w,h,d=t; m.cx(a,c,t); k=r.random()
    if k<.5: [m.cx(b,(x+s*w*.37,y,z+.035),(w*.25,h,d)) for s in(-1,1)]
    elif k<.8: m.cx(b,(x,y+h*.5,z+.035),(w,h*.5,d))
def predio_sp(m,w,d,and_,estilo,sem,noite=False,loja=True):
    r=random.Random(sem); h1=3.1; H0=4.6 if loja else 3.4; H=H0+h1*and_; cor=r.choice(['cfc6b4','b8b2a6','d8cdb8','9aa4ae','c4a890','a8b4b0','e0d8c8']); cz=r.choice(['6e6a66','8a8078','5a6068']); ja='v_24303e'
    luz=lambda:r.random()<(.36 if noite else .0)
    acesa=['e_ffdf9a','e_ffd27a','e_cfe6ff']
    for l,(ry,off,L) in enumerate(((0,d/2,w),(90,w/2,d),(180,d/2,w),(270,w/2,d))):
        a=math.radians(ry)
        with m.em((math.sin(a)*off,0,math.cos(a)*off),ry):
            if loja and l in(0,1,3):
                n=max(2,round(L/4)); p=L/n; m.parede('c_'+cz,L,H0,[(p*i+.25,.25,p-.5,3.0,'a' if noite else 'v') for i in range(n)],.5,'c_2a2c30',barras=(2,0))
                for i in range(n):
                    c=r.choice(['d8322a','2a6fdb','2f9a4a','f2b52a','7a3fb8','e8782a']); m.cx('c_'+c,(-L/2+p*(i+.5),3.35,.2),(p-.4,.8,.4),b=.05); 
                    for q in range(r.randint(4,7)): m.cx('e_fff6e0' if noite else 'c_ffffff',(-L/2+p*(i+.5)-(p-1.6)/2+q*(p-1.6)/6,3.58,.42),(.22,.34 if q%2 else .26,.05))
                    if r.random()<.5:
                        for q in range(int((p-.6)/.4)): x=-L/2+p*i+.3+q*.4; f='c_'+(c if q%2 else 'f4f1e8'); m.quad(f,(x+.4,2.75,1.3),(x+.4,3.3,.02),(x,3.3,.02),(x,2.75,1.3)); m.quad(f,(x,2.72,1.3),(x,3.27,.02),(x+.4,3.27,.02),(x+.4,2.72,1.3))
            else: m.parede('c_'+cz,L,H0,[])
            n=max(2,round(L/(3.2 if estilo!=2 else 2.2))); p=L/n
            with m.em((0,H0,0)):
                if estilo==0:   # grelha de betão com janelas recuadas
                    m.quad('c_'+cor,(L/2,0,-.5),(L/2,H-H0,-.5),(-L/2,H-H0,-.5),(-L/2,0,-.5))
                    for f in range(and_):
                        m.cx('c_'+cor,(0,f*h1,-.22),(L,.55,.5))
                        for i in range(n): (acende(m,r,(-L/2+p*(i+.5),f*h1+.55,-.44),(p-.35,h1-.6,.05)) if luz() else m.cx(ja,(-L/2+p*(i+.5),f*h1+.55,-.44),(p-.35,h1-.6,.05))); m.cx('c_e8e6e0',(-L/2+p*(i+.5),f*h1+.55,-.4),(.06,h1-.6,.06))
                    for i in range(n+1): m.cx('c_'+cor,(max(-L/2+.18,min(L/2-.18,-L/2+p*i)),0,-.16),(.36,H-H0,.55))
                elif estilo==1:  # varandas corridas com guarda de vidro
                    vz=[(p*i+.3,h1*f+.1,p-.6,h1-.75,'n') for f in range(and_) for i in range(n)]; m.parede('c_'+cor,L,H-H0,vz,.3,'c_e8e6e0',barras=(1,0))
                    if l in(0,2):
                        for f in range(and_):
                            for i in range(n):
                                if (i+f*(sem%2))%2==0: m.cx('c_'+cz,(-L/2+p*(i+.5),h1*f,.65),(p-.1,.18,1.4),b=.03); m.cx('v_86b8c4',(-L/2+p*(i+.5),h1*f+.18,1.3),(p-.2,.95,.05)); m.cx('m_9aa0a8',(-L/2+p*(i+.5),h1*f+1.1,1.3),(p-.15,.06,.08))
                                if luz(): acende(m,r,(-L/2+p*(i+.5),h1*f+.3,-.2),(p-.7,h1-1.1,.05))
                                elif r.random()<.12: m.cx('c_e8e8e4',(-L/2+p*(i+.12),h1*f+.4,.25),(.8,.55,.45),b=.04)
                elif estilo==2:  # cortina de vidro
                    m.quad('v_3a5f7a',(L/2,0,0),(L/2,H-H0,0),(-L/2,H-H0,0),(-L/2,0,0))
                    for f in range(and_+1): m.cx('m_7a8a98',(0,f*h1-.06,.03),(L,.14,.12))
                    for i in range(n+1): m.cx('m_7a8a98',(-L/2+p*i,0,.03),(.08,H-H0,.14))
                    for f in range(and_):
                        for i in range(n):
                            if luz(): acende(m,r,(-L/2+p*(i+.5),f*h1+.15,.01),(p-.15,h1-.3,.04))
                            elif r.random()<.25: m.cx('v_5f8aa8',(-L/2+p*(i+.5),f*h1+.15,.01),(p-.15,h1-.3,.04))
                elif estilo==3:  # brise-soleil ondulado (tipo Copan)
                    m.quad('v_2a3644',(L/2,0,-.6),(L/2,H-H0,-.6),(-L/2,H-H0,-.6),(-L/2,0,-.6))
                    for f in range(and_):
                        for q in range(3): m.cx('c_e4dccb',(0,f*h1+q*h1/3,.1),(L,.12,1.5))
                        if luz(): acende(m,r,(r.uniform(-L/3,L/3),f*h1+.3,-.55),(p*1.5,h1-.5,.05))
                    for i in(0,n): m.cx('c_e4dccb',(-L/2+L*i/n,0,-.2),(.4,H-H0,1.0))
                elif estilo==4:  # antigo com frisos
                    vz=[(p*i+p*.28,h1*f+.7,p*.44,1.75) for f in range(and_) for i in range(n)]; m.parede('c_'+cor,L,H-H0,vz,.3,'c_f4f1e8',moldura='c_efe8d8',barras=(0,1))
                    for f in range(0,and_+1,3): m.cx('c_efe8d8',(0,h1*f-.1,.12),(L+.2,.3,.4),b=.05)
                    for f in range(and_):
                        for i in range(n):
                            if f%3==1 and l in(0,2): m.varanda((-L/2+p*(i+.5),h1*f+.65,0),p*.7,.6)
                            if luz(): m.cx('e_ffdf9a',(-L/2+p*(i+.5),h1*f+.8,-.2),(p*.4,1.5,.04))
    m.cx('c_'+cz,(0,H,0),(w+.3,.5,d+.3),b=.08,topo='f_betao'); m.cx('c_'+cor,(w*.18,H+.5,-d*.12),(w*.35,3.2,d*.4),b=.05); 
    for k in range(4): m.cx('c_c8ccd0',(r.uniform(-w*.4,w*.05),H+.5,r.uniform(-d*.35,d*.35)),(1.4,1.1,1.0),b=.06)
    m.torno('c_7aa0c0',[(0,0),(1.2,0),(1.2,1.8),(.4,2.1),(0,2.1)],(w*.2,H+3.7,-d*.12),14); m.tubo('m_c0c4ca',[(-w*.25,H+.5,0),(-w*.25,H+8,0)],.06,5); m.esf('e_ff3a2a',(-w*.25,H+8,0),.16,6,4)
ESP=[(16,14,9,0),(14,13,13,1),(18,16,18,2),(26,11,14,3),(15,14,7,4),(12,12,11,0),(15,13,8,1),(20,14,11,4)]
for i,(w,d,a,e) in enumerate(ESP):
    for nt in(0,1): MODELOS['sp_predio%d%s'%(i,'n' if nt else '')]=(lambda w,d,a,e,i,nt:lambda m:predio_sp(m,w,d,a,e,31+i*5,bool(nt)))(w,d,a,e,i,nt)
@mod
def sp_masp(m):
    m.cx('f_betao@c8c4bc',(0,0,0),(80,.5,30),topo='f_rk_calcada'); 
    for x in(-36,36):
        for z in(-9,9): m.cx('c_c8281e',(x,.5,z),(4,19,3),b=.1)
    for z in(-9,9): m.cx('c_c8281e',(0,17.4,z),(76,2.6,3),b=.1)
    m.cx('f_betao@d8d4cc',(0,8,0),(68,.8,28),b=.08); m.cx('f_betao@d8d4cc',(0,16.2,0),(68,1,28),b=.08); m.cx('v_2c4458',(0,8.8,0),(67,7.4,27))
    for i in range(35):
        for z in(-13.6,13.6): m.cx('c_2a2e34',(-33+i*66/34,8.8,z),(.16,7.4,.2))
    for i in range(14):
        for x in(-33.6,33.6): m.cx('c_2a2e34',(x,8.8,-13+i*2),(.2,7.4,.16))
    for i in range(7): m.cx('c_f4f1e8',(-15,.5+i*.1,18-i*.5),(16,.1,.6))
@mod
def sp_metro(m):
    """entrada de metro com cobertura"""
    m.cx('f_betao@b8b8b4',(0,0,0),(5,.3,9)); 
    for x in(-2.3,2.3): m.cx('v_86b8c4',(x,.3,0),(.06,1.3,8)); m.cx('m_8a9098',(x,1.6,0),(.12,.08,8.2)); [m.cil('m_8a9098',(x,.3,z),.07,3.2,8) for z in(-3.8,0,3.8)]
    m.grelha('v_5fa8b8',lambda u,v:(2.9*math.cos(math.pi*(1-u)),3.3+.9*math.sin(math.pi*u),4.6-9.2*v),12,2); m.grelha('v_5fa8b8',lambda u,v:(2.9*math.cos(math.pi*u),3.27+.9*math.sin(math.pi*u),4.6-9.2*v),12,2)
    for i in range(9): m.cx('c_6a6e74',(0,.28-.0*i,3.4-i*.4),(3.8,.06,.32))
    m.cil('c_2a4fa8',(2.9,0,4.8),.09,4.2,8); m.cx('c_2a4fa8',(2.9,3.6,4.8),(1.4,1.4,.2),b=.1); m.cx('c_ffffff',(2.9,3.95,4.92),(.9,.25,.05)); m.cx('c_ffffff',(2.9,4.35,4.92),(.6,.25,.05))
@mod
def sp_banca(m):
    """banca de jornais"""
    m.cx('c_1f6b4a',(0,0,0),(5,2.7,2.6),b=.06); m.cx('c_f4f1e8',(0,2.7,.5),(5.5,.18,3.9),b=.05); r=m.r
    for i in range(9):
        for j in range(3): m.cx('c_'+r.choice(['d8322a','2a6fdb','f2b52a','ffffff','e88ab0','2f9a4a','222222']),(-2.1+i*.52,.6+j*.65,1.34),(.42,.56,.04),rx=-6)
    m.cx('c_c8281e',(0,2.9,1.9),(3.6,.6,.12),b=.04); [m.cx('c_ffffff',(-1.2+i*.34,3.02,1.98),(.2,.34,.04)) for i in range(8)]
@mod
def sp_barraca(m):
    """banca da 25 de Março: toldo às riscas, caixas e mercadoria pendurada"""
    r=m.r; c=r.choice(['d8322a','2a6fdb'])
    for x in(-1.6,1.6):
        for z in(-1,1): m.cil('m_9aa0a8',(x,0,z),.04,2.5 if z<0 else 2.2,6)
    for i in range(9):
        x=-1.9+i*.42; f='c_'+(c if i%2 else 'f8f4ea'); m.quad(f,(x+.42,2.1,1.5),(x+.42,2.7,-1.2),(x,2.7,-1.2),(x,2.1,1.5)); m.quad(f,(x,2.08,1.5),(x,2.68,-1.2),(x+.42,2.68,-1.2),(x+.42,2.08,1.5)); m.cx(f,(x+.21,1.85,1.5),(.42,.26,.03))
    m.cx('f_k5_tabuas@b08a5a',(0,.75,.2),(3.4,.08,1.8)); m.cx('c_'+c,(0,.1,1.05),(3.3,.65,.04))
    for i in range(16): m.cx('c_'+r.choice(['e88ab0','f2b52a','2f9a4a','7a3fb8','ff7a2a','38b0c8']),(-1.45+(i%8)*.41,.83,-.25+(i//8)*.65),(.34,.12+.25*r.random(),.45),b=.03)
    for i in range(9): m.cx('c_'+r.choice(['e63946','2a6fdb','ffd23f','2f9a4a','ff8ad0']),(-1.5+i*.37,1.55,-.95),(.28,.6,.12),b=.05)
