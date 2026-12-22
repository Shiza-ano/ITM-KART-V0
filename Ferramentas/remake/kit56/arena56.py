"""Neo Química Arena, 2.ª volta (22/12, 22h) a partir das fotografias: cobertura branca em moldura, fachadas de azulejo branco com o canto inclinado,
parques de estacionamento, linha do comboio e campo de 5 com rede. Sem emblema nem marca do patrocinador: só ARENA em letras."""
from k56 import *
from colegio56 import texto
import obst
B_,B2,JU='c_f6f6f4','c_e6e8e8','c_c4c8ca'
@mod
def ar_cobertura(m):
    """moldura da cobertura (208 x 196 m): duas abas largas ao comprido e duas vigas finas em arco nos topos"""
    X=104; y0=30
    alt=lambda x:y0+4.2*(1-(x/X)**2)            # arco ligeiro ao comprido
    for s in(-1,1):
        zi,ze=44*s,98*s; n=24
        P=lambda x,t,d=0:(x,alt(x)-t*4.0-d,zi+(ze-zi)*t)    # desce 4 m para fora
        for i in range(n):
            a,b=-X+2*X*i/n,-X+2*X*(i+1)/n
            for k in range(6):
                t0,t1=k/6,(k+1)/6; q=[P(a,t0),P(b,t0),P(b,t1),P(a,t1)]; q=q if s>0 else q[::-1]; m.quad(B_ if k not in(0,) else 'c_cfccc2',*q[::-1])
                q=[P(a,t0,2.4),P(b,t0,2.4),P(b,t1,2.4),P(a,t1,2.4)]; q=q if s>0 else q[::-1]; m.quad(B2,*q)
            for t,inv in((0,s>0),(1,s<0)):
                q=[P(a,t),P(b,t),P(b,t,2.4),P(a,t,2.4)]; q=q if inv else q[::-1]; m.quad(B_,*q)
            for k in(1,2,3,4,5): m.cx(JU,((a+b)/2,P((a+b)/2,k/6)[1]-.02,P(a,k/6)[2]),(b-a+.05,.06,.1))
        with m.em((0,0,0),0 if s>0 else 180):
            with m.em((-s*58 if s<0 else 58,alt(58)-1.0,70),0,-86 if s>0 else -86,0): texto(m,'c_2a2c30','ARENA',(0,0,.35),7.5,.12)
        for x in np.arange(-96,97,16): m.cx(B2,(x,6,ze-s*5),(1.0,alt(x)-4-2.4-6,1.0)) if not(-82<x<-50) else 0; m.tubo(B_,[(x,alt(x)-6.2,ze-s*6),(x,alt(x)-3.6,zi+s*6)],.45,6)
        for x in np.arange(-88,89,11): m.cx('e_fffbe8',(x,alt(x)-2.75,zi+s*1.2),(5,.25,.8))
    for s in(-1,1):   # vigas dos topos: 9 m de largura, sobem 3,5 m ao meio
        n=20; Q=lambda t,u,d=0:(s*(X-9+9*u),y0+3.6*math.sin(math.pi*t)-d,-46+92*t)
        for i in range(n):
            a,b=i/n,(i+1)/n
            for f,inv in(((lambda:[Q(a,0),Q(a,1),Q(b,1),Q(b,0)]),s>0),((lambda:[Q(a,0,2.6),Q(a,1,2.6),Q(b,1,2.6),Q(b,0,2.6)]),s<0),((lambda:[Q(a,1),Q(a,1,2.6),Q(b,1,2.6),Q(b,1)]),s>0),((lambda:[Q(a,0),Q(a,0,2.6),Q(b,0,2.6),Q(b,0)]),s<0)): q=f(); m.quad(B_,*(q if not inv else q[::-1]))
        for k in range(9): z=-40+k*10; t=(z+46)/92; m.tubo('c_dfe2e4',[(s*(X-9),y0+3.6*math.sin(math.pi*t)-2.6,z),(s*(X-9),y0-4.6,z)],.16,5)
        m.tubo('c_dfe2e4',[(s*(X-9),y0-4.6,-44),(s*(X-9),y0-4.6,44)],.3,6)
def azulejo(m,x0,x1,y0,y1,z=0,inc=0):
    """parede de placas brancas; inc = quanto o canto direito avança em cima"""
    P=[(x0,y0),(x1,y0),(x1+inc,y1),(x0,y1)]; m.prisma(B_,P,1.6,(0,0,z-.8)); n=int((y1-y0)/1.5)
    for k in range(1,n): y=y0+(y1-y0)*k/n; e=x1+inc*(y-y0)/(y1-y0); m.cx(JU,((x0+e)/2,y,z+.01),(e-x0-.1,.06,.06))
    r=m.r
    for _ in range(int((x1-x0)*(y1-y0)/30)): x,y=r.uniform(x0+1,x1-3),y0+1.5*r.randrange(max(1,n-1))*(y1-y0)/n/1.5; m.cx(r.choice(['c_eceeee','c_f0f2f2','c_e2e8ea']),(x,y+.06,z+.005),(r.uniform(2,6),(y1-y0)/n-.1,.03)) if x<x1-7 else 0
@mod
def ar_facha(m):
    """fachada lateral (46 m x 27): placas brancas, canto inclinado, corpo azulado ao lado e ARENA em relevo"""
    azulejo(m,-23,14,5.2,27,0,5); m.prisma('c_dfeaee',[(16,1),(23,1),(23,26),(21.2,26)],1.4,(0,0,-1.6)); m.cx('c_dcdfe0',(0,0,-2.4),(46,26,2)); m.cx(B_,(-4,4.6,.6),(38,.7,3.4)); m.cx('c_cfe2ea',(-13,0,-.4),(20,4.6,1)); m.cx('c_2a3038',(8,0,-.8),(20,4.4,.6)); [m.cx(B2,(x,0,1.6),(.7,4.6,.7)) for x in(-22,-14,-6,2,10,18)]
    texto(m,'c_24262a','ARENA',(-3,17,.12),3.6,.3); m.toro('c_24262a',(-14.5,18.8,.15),1.9,.28,24,6,rx=90); m.prisma('c_24262a',[(math.sin(k*1.2566)*.95,math.cos(k*1.2566)*.95) for k in range(5)],.25,(-14.5,18.8,.1)); [m.tubo('c_24262a',[(-14.5+math.sin(a)*.9,18.8+math.cos(a)*.9,.15),(-14.5+math.sin(a)*1.8,18.8+math.cos(a)*1.8,.15)],.13,5) for a in np.arange(0,6.28,1.2566)]
@mod
def ar_facha_tunel(m):
    """a mesma fachada com o túnel por onde passa a pista (vão 19 x 10)"""
    azulejo(m,-23,23,10.4,27,0,0); [azulejo(m,a,b,0,10.4,0) for a,b in((-23,-9.6),(9.6,23))]; m.cx('c_dcdfe0',(0,10.4,-2.4),(46,16,2)); m.cx('c_f2b41e',(0,9.9,.3),(20.4,.6,2.2)); [m.cx('c_1c1c20',(-9+i*2,9.88,.33),(1,.64,2.2)) for i in range(10)]; [m.cx('e_fff4d8',(s*9.9,2+k*2.2,.4),(.25,1.2,.5)) for s in(-1,1) for k in range(4)]; texto(m,'c_24262a','ARENA',(0,17,.12),3.6,.3)
@mod
def ar_parque(m): _parque(m)
def _parque(m):
    """parque de estacionamento 24 x 17 m: asfalto, riscas brancas e carros"""
    m.cx('f_rk_asfalto@8a8c92',(0,-.3,0),(24,.36,17)); r=m.r
    for s in(-1,1):
        for i in range(9): m.cx('c_f0f0ec',(-10.8+i*2.7,.06,s*5.6),(.12,.02,4.8))
        for i in range(8):
            if r.random()<.62:
                with m.em((-9.45+i*2.7,.06,s*5.5),0 if r.random()<.5 else 180): obst.carro(m,'c_'+r.choice(['f4f4f2','c8ccd2','1c1c22','8a2028','2a4a7a','6a6e76','e8e8e8','3a3c42']))
    m.cil('m_8a8e96',(0,0,0),.12,8,6); m.cx('e_fff4d8',(0,7.9,.7),(.5,.12,1.3)); m.cx('e_fff4d8',(0,7.9,-.7),(.5,.12,1.3))
@mod
def ar_parque1(m): m.r.seed(5); _parque(m)
@mod
def ar_comboio(m):
    """linha do comboio e do metro (60 m): balastro, 4 carris, catenária e uma composição parada"""
    m.prisma('f_k5_terra@8a8480',[(-9,0),(9,0),(7.6,.8),(-7.6,.8)],60,(0,0,0),ry=90)
    for z in(-4,4):
        for s in(-.75,.75): m.cx('m_8a8e96',(0,.95,z+s),(60,.16,.12))
        for i in range(60): m.cx('f_betao@b8b4ac',(-29.5+i,.8,z),(.3,.14,2.6))
    for x in(-20,10):
        m.cx('m_6a6e76',(x,0,-8.4),(.35,8,.35)); m.cx('m_6a6e76',(x,0,8.4),(.35,8,.35)); m.cx('m_6a6e76',(x,7.6,0),(.3,.3,17))
    [m.tubo('c_1c1c20',[(-30,7,z),(30,7,z)],.03,4) for z in(-4,4)]
    for k in range(3):
        x=-19.4+k*19.4; m.cx('c_f0f0ee',(x,1.35,4),(18.8,3.3,2.8),b=.25); m.cx('c_c8202e',(x,1.7,4),(18.84,.5,2.86)); m.cx('v_2a3a48',(x,2.8,4),(17.6,1.1,2.88)); [m.cx('c_c8ccd2',(x-6+i*6,1.5,4),(1.6,2.7,2.9)) for i in range(3)]; m.cx('c_8a8e96',(x,4.65,4),(9,.4,1.8)); m.cx('c_1c1c20',(x,1.0,4),(17,.4,2.2))
@mod
def ar_campo5(m):
    """campo de 5 com rede (26 x 16): piso escuro, linhas, balizas, vedação de 5 m e projetores"""
    m.cx('c_34383e',(0,-.3,0),(26,.36,16)); L=lambda x,z,w,d:m.cx('c_f0f0ec',(x,.06,z),(w,.02,d))
    L(0,-7.4,24,.1); L(0,7.4,24,.1); L(-12,0,.1,14.8); L(12,0,.1,14.8); L(0,0,.1,14.8); m.toro('c_f0f0ec',(0,.05,0),2.2,.05,28,4); [m.toro('c_f0f0ec',(s*12,.045,0),3,.05,28,4) for s in(-1,1)]
    for s in(-1,1): m.tubo('c_f4f4f4',[(s*12,0,-1.5),(s*12,2,-1.5),(s*12,2,1.5),(s*12,0,1.5)],.06,6); [m.tubo('c_e8e8e8',[(s*12,2,z),(s*13,0,z)],.02,3) for z in np.arange(-1.5,1.6,.5)]
    for x0,z0,x1,z1 in((-13,-8,13,-8),(13,-8,13,8),(13,8,-13,8),(-13,8,-13,-8)):
        d=math.hypot(x1-x0,z1-z0); n=int(d/3.2)
        for i in range(n+1): t=i/n; m.cil('c_2a2c32',(x0+(x1-x0)*t,0,z0+(z1-z0)*t),.06,5,5)
        for y in np.arange(.4,5.1,.46): m.tubo('c_4a4e56',[(x0,y,z0),(x1,y,z1)],.012,3)
        for i in range(int(d/.8)): t=i*.8/d; m.tubo('c_4a4e56',[(x0+(x1-x0)*t,0,z0+(z1-z0)*t),(x0+(x1-x0)*t,5,z0+(z1-z0)*t)],.012,3)
    for x in(-9,0,9): m.cil('c_8a8e96',(x,0,8.3),.08,7.4,6); m.cx('e_fffbe8',(x,7.3,8.0),(.9,.4,.3),rx=30)
    for i,(x,z) in enumerate(((-4,2),(1,-3),(5,3),(-7,-2),(8,-1),(2,4))): c=['f4f4f4','1c1c20'][i%2]; m.cx('c_'+c,(x,.75,z),(.42,.6,.26),b=.06); m.esf('c_c98a62',(x,1.55,z),(.15,.17,.15),8,6); m.cx('c_1c1c20',(x,.45,z),(.38,.32,.24)); [m.cx('c_f4f4f4',(x+s*.1,.05,z),(.13,.42,.14)) for s in(-1,1)]
    m.esf('c_f4f4f4',(0,.2,.6),.14,8,6)
