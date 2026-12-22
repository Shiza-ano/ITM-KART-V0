"""Mónaco, Colégio de Gaia, Arena, Lapónia e faroeste."""
from k56 import *
from pt import casa_pt
from br import predio_sp
# ------------------------------------------------ Mónaco: belle époque + torres com terraços
def belle(m,w,d,a,sem):
    r=random.Random(sem); cor='c_'+r.choice(['f6ead2','f4d9b8','f2c9b0','f7f2e6','e9d0a8','f3dfe0']); mo='c_fbf7ec'; h=3.3; H0=4.4; H=H0+h*a; fo=r.choice([None,'c_5f8f7a','c_7a9ab0'])
    for l,(ry,off,L) in enumerate(((0,d/2,w),(90,w/2,d),(180,d/2,w),(270,w/2,d))):
        q=math.radians(ry); n=max(3,round(L/2.9)); p=L/n
        with m.em((math.sin(q)*off,0,math.cos(q)*off),ry):
            m.parede('c_efe3cc',L,H0,[(p*i+.45,.2,p-.9,3.3,'v') for i in range(n)],.4,'c_2f4a44',moldura=mo,barras=(1,1)); m.cx(mo,(0,H0-.35,.15),(L+.3,.4,.5))
            for i in range(n):
                if l==0: c='c_'+r.choice(['1f5a4a','a8322a','24436b']); m.quad(c,(-L/2+p*(i+1)-.3,2.9,1.4),(-L/2+p*(i+1)-.3,3.7,.05),(-L/2+p*i+.3,3.7,.05),(-L/2+p*i+.3,2.9,1.4)); m.cx(c,(-L/2+p*(i+.5),2.6,1.4),(p-.6,.32,.04))
            with m.em((0,H0,0)):
                m.parede(cor,L,H-H0,[(p*i+p*.3,h*f+.25,p*.4,2.35) for f in range(a) for i in range(n)],.28,'c_fbf7ec',moldura=mo,folhas=fo if l in(0,2) else None,barras=(1,1))
                for f in range(a):
                    if l==0 and f in(0,a-1): m.varanda((0,h*f+.2,0),L-.6,.9,'c_2a2c30',mo)
                    elif l in(0,2):
                        for i in range(n): m.varanda((-L/2+p*(i+.5),h*f+.2,0),p*.62,.55,'c_2a2c30',mo)
                    m.cx(mo,(0,h*f-.06,.06),(L,.14,.16))
    m.cx(mo,(0,H,0),(w+1.1,.45,d+1.1),b=.1); n=int(w/1.1)
    # mansarda
    P=[(-w/2,0),(w/2,0),(w/2-1.1,2.7),(-w/2+1.1,2.7)]; m.prisma('c_5a6872',P,d-2.0,(0,H+.45,0)); m.prisma('c_5a6872',[(-d/2,0),(d/2,0),(d/2-1.1,2.7),(-d/2+1.1,2.7)],w-2.0,(0,H+.45,0),ry=90); m.cx('c_46525a',(0,H+3.1,0),(w-2,.25,d-2))
    for i in range(max(2,int(w/3.4))):
        x=-w/2+w*(i+.5)/max(2,int(w/3.4))
        for sg in(0,180):
            with m.em((0,H+.45,0),sg): m.cx(mo,(x,0,d/2-.75),(1.4,2.1,1.0)); m.cx('v_86b0c8',(x,.35,d/2-.23),(.85,1.35,.05)); m.telhado2('c_46525a',1.7,1.1,.55,(x,2.1,d/2-.75),.1,mo,90)
    for x in(-w*.3,w*.3): m.cx('c_c98a6a',(x,H+3.3,-d*.2),(1.2,1.4,.7))
def torre_mc(m,w,d,a,sem):
    r=random.Random(sem); cor='c_'+r.choice(['f7f3ea','f1e4d0','e9edf0']); h=3.1
    m.cx('c_d8cfc0',(0,0,0),(w+2,3.6,d+2),b=.1); m.cx('v_2f4656',(0,3.6,0),(w-.6,h*a,d-.6)); 
    for f in range(a+1):
        y=3.6+f*h; m.cx(cor,(0,y-.15,0),(w+2.4,.32,d+2.4),b=.12)
        if f<a:
            for ry,L,o in((0,w+2.2,d/2+1.1),(90,d+2.2,w/2+1.1),(180,w+2.2,d/2+1.1),(270,d+2.2,w/2+1.1)):
                q=math.radians(ry)
                with m.em((math.sin(q)*o,y+.17,math.cos(q)*o),ry):
                    m.cx('v_a9ccd6',(0,0,0),(L,.9,.05)); m.cx('m_d0d4d8',(0,.9,0),(L,.06,.09))
                    for k in range(int(L/4)): m.cx(cor,(-L/2+4*k+2,0,-1.1),(.3,h-.3,1.1))
                    if r.random()<.6: x=r.uniform(-L/2+1,L/2-1); m.pedra('f_relva@6f9a4a',(x,0,-.45),(1.3,1.0,.8),k+f,1)
    H=3.6+a*h; m.cx(cor,(0,H,0),(w*.5,3,d*.5),b=.15); m.cx('v_5fb8d0',(w*.32,H+.05,0),(w*.25,.25,d*.6)); [m.cil('m_c8ccd2',(-w*.35,H,z),.05,5,6) for z in(-2,2)]
for i,(w,d,a) in enumerate(((15,12,4),(19,13,5),(12,12,5),(23,13,4))): MODELOS['mc_belle%d'%i]=(lambda w,d,a,i:lambda m:belle(m,w,d,a,50+i*3))(w,d,a,i)
for i,(w,d,a) in enumerate(((16,14,11),(20,14,15),(14,14,18))): MODELOS['mc_torre%d'%i]=(lambda w,d,a,i:lambda m:torre_mc(m,w,d,a,70+i))(w,d,a,i)
def iate(m,L,sem):
    r=random.Random(sem); B=L*.23; cor=r.choice(['c_f6f7f9','c_1d2c44','c_f6f7f9']); f=lambda t:min(1,(1-t)**.5*1.45) if t>.52 else .93+.07*t
    def casco(u,v):
        z=(u-.5)*L; w=B/2*max(.02,f(u)); a=v*math.pi; y=1.9+.9*max(0,u-.45)*1.6-2.4*math.sin(a)**.7; return(w*math.cos(a)*(1-.25*math.sin(a)*u),y,z+max(0,u-.8)*(1-math.sin(a))*3)
    m.grelha(cor,casco,30,12); dk=[(B/2*max(.02,f(t))*.98,1.88+.9*max(0,t-.45)*1.6,(t-.5)*L+max(0,t-.8)*3) for t in np.linspace(0,1,22)]
    for a,b in zip(dk[:-1],dk[1:]): m.quad('f_k5_tabuas@d2a878',(b[0],b[1],b[2]),(a[0],a[1],a[2]),(-a[0],a[1],a[2]),(-b[0],b[1],b[2])) if np.cross(A(a)-A(b),A((-a[0],a[1],a[2]))-A(b))[1]>0 else m.quad('f_k5_tabuas@d2a878',(-b[0],b[1],b[2]),(-a[0],a[1],a[2]),(a[0],a[1],a[2]),(b[0],b[1],b[2]))
    m.quad(cor,(B*.46,1.9,-L/2),(B*.46,-.3,-L/2),(-B*.46,-.3,-L/2),(-B*.46,1.9,-L/2)); 
    def cab(y,h,z0,z1,w): m.prisma('c_fbfcfd',[(z0,0),(z1,0),(z1-h*1.1,h),(z0+.2,h)],w,(0,y,0),ry=-90); m.prisma('v_141c26',[(z0+.8,h*.32),(z1-h*.55,h*.32),(z1-h*.95,h*.8),(z0+.8,h*.8)],w+.06,(0,y,0),ry=-90)
    cab(1.9,2.1,-L*.34,L*.22,B*.78); cab(4.0,1.9,-L*.28,L*.08,B*.62); m.cx('c_fbfcfd',(0,5.95,-L*.12),(B*.5,.16,L*.24),b=.07)
    for sx in(-1,1): m.cil('m_d8dce0',(sx*B*.2,4.1,-L*.31),.05,1.9,6)
    m.tubo('c_fbfcfd',[(-B*.22,6,-L*.12),(-B*.12,7.4,-L*.17),(B*.12,7.4,-L*.17),(B*.22,6,-L*.12)],.1,6); m.torno('c_fbfcfd',[(0,0),(.5,.05),(.5,.35),(0,.6)],(0,7.45,-L*.17),12)
    for sx in(-1,1):
        P=[(sx*d[0]*.96,d[1]+.75,d[2]) for d in dk[8:21]]; m.tubo('m_d8dce0',P,.03,5); [m.cil('m_d8dce0',(p[0],p[1]-.75,p[2]),.02,.75,5) for p in P]
    m.cx('c_e8dcc8',(0,1.95,-L*.42),(B*.6,.4,1.2),b=.1); m.cx('c_2a6fdb',(0,2.35,-L*.42),(B*.5,.12,.9),b=.05)
for i,L in enumerate((18,26,36)): MODELOS['mc_iate%d'%i]=(lambda L,i:lambda m:iate(m,L,i))(L,i)
@mod
def mc_casino(m):
    cor,mo='c_f0dfbf','c_fbf5e6'
    m.predio(46,11,22,lambda l,L:dict(mat=cor,vaos=[(L/9*i+L/9*.22,1.2,L/9*.56,5.2) for i in range(9)] if l!=2 else [],esp=.5,moldura=mo,aro='c_3a5a50',barras=(1,3)))
    m.cx(mo,(0,11,0),(47.4,.9,23.4),b=.15); m.telhado4('c_7fa89a',44,20,3,(0,11.9,0),.2)
    for x in(-17,17):
        m.predio(9,17,9,lambda l,L:dict(mat=cor,vaos=[(L/3*i+L/3*.25,8.5,L/3*.5,4.5) for i in range(3)],esp=.4,moldura=mo),(x,0,9)); m.cx(mo,(x,17,9),(10,.8,10),b=.12); m.torno('c_7fa89a',[(4.4,0),(4.2,1.6),(3.2,3.4),(1.4,4.6),(.6,5.0),(.6,6.2),(0,7.6)],(x,17.8,9),20); m.cil('c_e8c25a',(x,25,9),.08,1.8,6)
    for i in range(6): m.torno(mo,[(.55,0),(.42,.3),(.38,5.6),(.55,6)],(-6.5+i*2.6,1,13.4),12)
    m.cx(mo,(0,7,12.6),(17,1.1,4),b=.12); m.prisma(mo,[(-8,0),(8,0),(0,3)],3.4,(0,8.1,12.4)); m.torno('e_fff0c0',[(0,-.08),(1,-.08),(1,.08),(0,.08)],(0,9.3,14.2),20,rx=90)
    for i in range(6): m.cx('c_e8e0d0',(0,i*.17,17-i*.45),(18,.17,.5)); 
    for x in(-20,-12,12,20): m.pedra('f_relva@4f8a3a',(x,0,15),(2.2,2.2,2.2),x+30,1,.2); m.cx('c_c8b89a',(x,-.1,15),(2,.7,2),b=.1)
# ------------------------------------------------ Colégio de Gaia
@mod
def cg_bloco(m):
    """bloco de aulas de 3 pisos do colégio (branco e verde) 30 m"""
    a='c_f1f2ec'; v='c_7fae8a'; w,d,h=30,11,3.5
    for l,(ry,o,L) in enumerate(((0,d/2,w),(90,w/2,d),(180,d/2,w),(270,w/2,d))):
        q=math.radians(ry); n=max(2,round(L/3)); p=L/n
        with m.em((math.sin(q)*o,0,math.cos(q)*o),ry):
            m.parede('f_granito',L,1.0,[]); 
            with m.em((0,1,0)): m.parede(a,L,h*3-.4,[(p*i+.3,h*f+.5,p-.6,1.9) for f in range(3) for i in range(n)] if l in(0,2) else [(p*i+1,h*f+.9,p-2,1.3) for f in range(3) for i in range(1,n-1)],.3,'c_4a6a58',barras=(2,1))
            if l in(0,2):
                for f in range(3): m.cx(v,(0,1+h*f+.1,.05),(L,.38,.14)); m.cx(v,(0,1+h*f+2.42,.32),(L,.14,.8),b=.04)
                for i in range(n+1): m.cx(a,(max(-L/2+.15,min(L/2-.15,-L/2+p*i)),0,.12),(.3,h*3+.7,.35))
    m.cx(a,(0,h*3+.6,0),(w+.6,.9,d+.6),b=.06,topo='f_betao'); m.cx('c_4a6a58',(0,0,d/2+1.3),(5,.15,3)); m.cx(v,(0,3.3,d/2+1.4),(6,.3,3.2),b=.08); [m.cil('c_f1f2ec',(x,.1,d/2+2.6),.14,3.2,10) for x in(-2.5,2.5)]
    m.cx('v_5a86a0',(0,.15,d/2+.05),(3.6,3,.12)); m.cx('c_24436b',(0,h*3+1.6,d/2+.2),(9,1.3,.25),b=.08); [m.cx('c_ffffff',(-3.6+i*.62,h*3+1.9,d/2+.36),(.36,.7 if i%3 else .55,.05)) for i in range(13)]
    for i in range(5): m.cx('c_c8ccd0',(-12+i*6,h*3+1.5,-2),(1.6,1.0,1.2),b=.05)
@mod
def cg_ginasio(m):
    m.predio(28,8,18,lambda l,L:dict(mat='f_tijolo@e0b090',vaos=[(L/8*i+.4,5,L/8-.8,1.8) for i in range(8)]+([(L/2-2,.05,4,3,'v')] if l==0 else []),esp=.3,moldura='c_f1f2ec',barras=(1,0)))
    m.grelha('c_5a7a8a',lambda u,v:(-14.6+29.2*v,8+4.2*math.sin(math.pi*u),-9.6+19.2*u),18,2); m.grelha('c_c8d0d4',lambda u,v:(-14.6+29.2*(1-v),7.9+4.2*math.sin(math.pi*u),-9.6+19.2*u),18,2)
    for x in(-14,14): m.tri('c_f1f2ec',[p for i in range(18) for p in (lambda q:(q if np.cross(A(q[1])-A(q[0]),A(q[2])-A(q[0]))[0]*x>0 else q[::-1]))([(x,8,0),(x,8+4.1*math.sin(math.pi*i/18),-9+18*i/18),(x,8+4.1*math.sin(math.pi*(i+1)/18),-9+(i+1))])])
    m.cx('c_7fae8a',(0,3.2,9.6),(8,.3,1.8),b=.06)
@mod
def cg_paragem(m):
    m.cx('f_rk_calcada',(0,0,0),(5,.15,2.2)); [m.cx('c_3a4048',(x,.15,-.8),(.1,2.5,.1)) for x in(-2.2,0,2.2)]; m.cx('v_9fc4dc',(0,.4,-.82),(4.3,1.9,.05)); m.cx('c_3a4048',(0,2.62,-.1),(4.9,.12,1.8),b=.04); m.cx('f_k5_tabuas@a87a4a',(-.4,.6,-.45),(2.8,.08,.45)); m.cx('c_2a6fdb',(2.25,.5,-.05),(.12,1.9,1.3),b=.03); m.cx('e_f4f6ff',(2.18,.65,-.05),(.04,1.6,1.05))
@mod
def cg_muro(m):
    m.cx('f_granito',(0,0,0),(8,1.1,.4),topo='c_d8d2c6'); 
    for i in range(33): m.cx('c_2f6a4a',(-3.9+i*.24,1.1,0),(.04,1.5,.04))
    m.cx('c_2f6a4a',(0,2.4,0),(8,.06,.07)); m.cx('c_2f6a4a',(0,1.35,0),(8,.05,.05)); [m.cx('f_granito',(x,0,0),(.55,2.9,.55),b=.05) for x in(-4,)]
# ------------------------------------------------ Arena
@mod
def ar_bancada(m):
    """módulo de bancada coberta 24 m: degraus, cadeiras, público, anel e cobertura"""
    r=m.r; w=24
    for i in range(12): m.cx('f_betao@d4d0cc',(0,0,-i*.95),(w,1.6+i*.52,.96)); 
    for i in range(12):
        for k in range(38):
            x=-w/2+.6+k*.62
            if abs(x)<.9 or abs(abs(x)-8)<.6: continue
            y=1.6+i*.52; q=r.random(); c='c_'+('f4f4f4' if (i//4)%2 else '1c1c20')
            m.cx(c,(x,y,-i*.95-.1),(.46,.36,.1)); 
            if q<.62: m.cx('c_'+r.choice(['1c1c20','f4f4f4','f4f4f4','c8281e','2a2a30']),(x,y+.1,-i*.95+.05),(.4,.5,.28)); m.cx('c_'+r.choice(['c98a62','8a5a3a','e8b48a','5a3a28']),(x,y+.6,-i*.95+.05),(.24,.26,.24))
    y=1.6+12*.52; m.cx('c_f2f0ee',(0,0,-13.2),(w,y+1.5,3),b=.1); m.cx('v_33404c',(0,y+1.5,-13.4),(w,3.2,2.2)); [m.cx('c_f2f0ee',(-w/2+k*4,y+1.5,-12.4),(.3,3.2,.4)) for k in range(7)]; m.cx('c_1c1c20',(0,y+4.7,-13.2),(w,1.0,3.2),b=.08)
    for i in range(9): m.cx('f_betao@d4d0cc',(0,y+4.4+i*.62,-14-i*.95),(w,1.0,.96)); [m.cx('c_'+r.choice(['1c1c20','f4f4f4','c8281e','c98a62','8a5a3a']),(-w/2+.5+k*.6,y+5.4+i*.62,-14-i*.95),(.42,.62,.3)) for k in range(39) if r.random()<.75]
    yt=y+15.5
    for x in(-w/2,0): m.tubo('c_f4f4f6',[(x+.6,0,-24),(x+.6,yt,-23),(x+.6,yt+1.8,-12),(x+.6,yt+.4,4)],.42,8); m.tubo('c_f4f4f6',[(x+.6,yt-3,-23),(x+.6,yt+1.2,-10)],.2,6)
    m.grelha('c_fbfbfc',lambda u,v:(-w/2+w*u,yt+.6+1.8*math.sin(math.pi*(.15+.75*v)),-24+29*v),2,10); m.grelha('c_dcdee2',lambda u,v:(w/2-w*u,yt+.4+1.8*math.sin(math.pi*(.15+.75*v)),-24+29*v),2,10)
    m.cx('e_ffffff',(0,yt+.9,4.6),(w,.45,.3)); [m.cx('e_fff8e0',(-w/2+2+k*4,yt+.3,3.6),(1.5,.2,.9)) for k in range(6)]
    m.cx('c_f4f4f6',(0,0,-24.6),(w,y+8,.5)); [m.cx('v_33404c',(-w/2+2+k*4,1+j*4.6,-24.9),(3.2,3.4,.15)) for k in range(6) for j in range(3)]
@mod
def ar_telao(m):
    m.cx('c_1c1c20',(0,14,0),(26,11,1.6),b=.2); m.cx('e_2a7a3a',(0,15,.85),(24,9,.05)); m.cx('e_f4f4f4',(-6,20.6,.95),(8,2,.05)); m.cx('e_ffd23f',(6,20.6,.95),(8,2,.05)); [m.cx('e_ffffff',(-9+i*3.6,16.2,.95),(2.2,2.8,.05)) for i in range(6)]
    for x in(-9,9): m.cx('c_c8ccd2',(x,0,-.6),(1,14.5,1),b=.1)
    for i in range(10): m.cil('e_fffbe8',(-11.2+i*2.5,25.2,.4),.55,.5,10,rx=60)
@mod
def ar_fachada(m):
    """fachada branca de lâminas com LED, 30 m"""
    m.grelha('c_f7f7f9',lambda u,v:(-15+30*u,26*v,1.5*math.sin(math.pi*v)*1.3),2,14); m.cx('c_e4e6ea',(0,0,-5),(30,26,9.8))
    for i in range(13): m.cx('e_e8f0ff' if i%3==1 else 'c_dfe3e8',(0,1.6+i*1.9,1.95*math.sin(math.pi*(1.6+i*1.9)/26)+.1),(30,.22,.4))
    for ry,L,z in((90,9.8,15),(-90,9.8,15),(180,30,9.9)):   # lados e traseira: faixas de vidro e pilares
        with m.em((0,0,0) if ry!=180 else (0,0,0),ry):
            off=0 if ry==180 else (5 if ry==90 else -5)
            for k in range(4): m.cx('v_2a3a48',(off,2.2+k*6,z+.02),(L-1.6,3.4,.12)); m.cx('c_c9ced6',(off,1.6+k*6,z+.1),(L,.35,.5))
            for i in range(int(L/3)+1): m.cx('c_dfe3e8',(off-L/2+i*L/int(L/3),0,z+.12),(.35,26,.4))
    m.cx('v_2a3a48',(0,0,.6),(26,4.6,1)); m.cx('c_1c1c20',(0,4.6,1.2),(27,.5,2.6),b=.1)
# ------------------------------------------------ Lapónia
def cabana(m,w,d,sem):
    r=random.Random(sem); c=r.choice(['b5402e','8a4a2a','a86a3a','3f6a5a','c08a4a']); h=2.9
    m.cx('f_pedra_castelo',(0,0,0),(w+.3,.5,d+.3),b=.05)
    for l,(ry,o,L) in enumerate(((0,d/2,w),(90,w/2,d),(180,d/2,w),(270,w/2,d))):
        q=math.radians(ry)
        with m.em((math.sin(q)*o,.5,math.cos(q)*o),ry):
            vz=[(L/2-.55,.05,1.1,2.1,'p','c_3a2a20'),(.7,.9,1.2,1.15,'a'),(L-1.9,.9,1.2,1.15,'a')] if l==0 else [(L/2-.6,.9,1.2,1.15,'a')]
            m.parede('f_k5_tabuas@'+c,L,h,vz,.2,'c_f6f2e8',moldura='c_f6f2e8',barras=(1,1))
            for k in range(8): 
                y=k*.36
                for sx in(-1,1): m.cil('f_k5_tabuas@'+c,(sx*(L/2+.05),y+.18,.35),.17,.7,8,rx=-90)
    alt=d*.62; m.telhado2('f_k5_tabuas@6a4a34',w,d,alt,(0,.5+h,0),.7,'f_k5_tabuas@'+c)
    # neve no telhado, grossa e a cair no beiral
    a=d/2+.8; W=w/2+.65
    for sg in(0,180):
        with m.em((0,.5+h,0),sg):
            f=lambda k:lambda u,v:(-W-.05+(2*W+.1)*u,alt-(alt/(d/2))*a*v+.32+k+(-.35 if v>.97 else 0)+.06*math.sin(u*19+3*v),a*v+(.1 if v>.97 else 0)); m.grelha('f_neve',f(0),16,8); 
            for s2 in(-1,1): m.quad('f_neve',*([(s2*W,alt+.32,0),(s2*W,alt+.1,0),(s2*W,alt-(alt/(d/2))*a+.05,a),(s2*W,alt-(alt/(d/2))*a+.32,a)][::(1 if s2<0 else -1)]))
            for k in range(int(w/.35)): x=-W+.2+k*.35; q=r.uniform(.15,.55); m.torno('f_gelo',[(0,-q),(.05,0)],(x,alt-(alt/(d/2))*a+.0,a),5)
            for k in range(int(w/.8)): m.esf(('e_ffd23f','e_ff4a3a','e_4ad06a','e_5ac8ff')[k%4],(-W+.4+k*.8,alt-(alt/(d/2))*a-.12,a+.05),.09,6,4)
    x=w*.27; m.cx('f_pedra_castelo',(x,h+1,-d*.12),(1.1,alt+1.2,1.0),b=.05); m.cx('f_neve',(x,h+2.2+alt,-d*.12),(1.3,.25,1.2),b=.1)
    m.cx('f_k5_tabuas@6a4a34',(0,0,d/2+1.0),(w*.6,.4,1.8)); m.toro('c_2f6a3a',(0,2.35,d/2+.12),.33,.1,16,6,rx=90); m.esf('c_c8281e',(0,2.05,d/2+.2),.11,8,6)
    for s2 in(-1,1): m.pedra('f_neve',(s2*w*.45,0,d/2+.5),(1.8,.7,1.3),sem+s2,1,.15)
for i,(w,d) in enumerate(((7,6),(9,6.5),(6,5.5),(11,7))): MODELOS['lp_cabana%d'%i]=(lambda w,d,i:lambda m:cabana(m,w,d,20+i))(w,d,i)
@mod
def lp_arvore_natal(m):
    m.cil('f_k5_tabuas@6a4a34',(0,0,0),.7,3,10); r=m.r
    for k in range(9):
        y=1.8+k*2.0; R0=7.2*(1-k/9.6); n=22
        for i in range(n):
            a=2*math.pi*(i+.5*(k%2))/n; ca,sa=math.cos(a),math.sin(a); q=[(ca*R0*.2,y+2.9,sa*R0*.2),(math.cos(a-.17)*R0*.75,y+.8,math.sin(a-.17)*R0*.75),(ca*R0,y-.25,sa*R0),(math.cos(a+.17)*R0*.75,y+.8,math.sin(a+.17)*R0*.75)]
            V=[q[0],q[1],q[2],q[0],q[2],q[3]]; n_=np.cross(A(V[1])-A(V[0]),A(V[2])-A(V[0])); V=V if n_[1]>0 else [V[0],V[2],V[1],V[3],V[5],V[4]]; m.tri('c_'+('2f6a44' if i%3 else '3a7a50'),V); m.tri('c_1f4a30',[V[0],V[2],V[1],V[3],V[5],V[4]])
            if i%2==0: m.esf(('e_ff4a3a','e_ffd23f','e_5ac8ff','e_ff8ad0')[(i//2+k)%4],(ca*R0*.98,y-.35,sa*R0*.98),.22,8,6)
            if i%3==0: m.pedra('f_neve',(ca*R0*.72,y+.75,sa*R0*.72),(1.1,.3,1.1),i+k,1,.1)
    P=[]; [P.append(((1.5 if i%2==0 else .65)*math.sin(math.pi*i/5),(1.5 if i%2==0 else .65)*math.cos(math.pi*i/5))) for i in range(10)]; m.prisma('e_ffd84a',P,.4,(0,20.6,0))
@mod
def lp_boneco(m):
    m.esf('f_neve',(0,.75,0),(.95,.85,.95),16,10); m.esf('f_neve',(0,1.95,0),.65,14,10); m.esf('f_neve',(0,2.8,0),.45,14,10); m.torno('c_ff8a2a',[(.09,0),(0,.5)],(0,2.8,.4),8,rx=90)
    for x in(-.15,.15): m.esf('c_1a1a1e',(x,2.92,.4),.055,6,5)
    for y in(1.7,1.95,2.2): m.esf('c_1a1a1e',(0,y,.62),.06,6,5)
    m.cil('c_1a1a1e',(0,3.1,0),.5,.06,14); m.cil('c_1a1a1e',(0,3.1,0),.33,.5,14); m.cil('c_c8281e',(0,3.15,0),.345,.12,14); m.toro('c_c8281e',(0,2.42,0),.42,.11,16,6)
    for s in(-1,1): m.tubo('f_k5_tabuas@6a4a34',[(s*.55,2.1,0),(s*1.3,2.6,.1)],.04,5); m.tubo('f_k5_tabuas@6a4a34',[(s*1.1,2.46,.07),(s*1.2,2.85,.2)],.03,5)
# ------------------------------------------------ faroeste
def saloon(m,w,sem,nome=None):
    r=random.Random(sem); c=r.choice(['b5683a','8a5a3a','c89a5a','a8483a','6a7a6a','d0a878']); d,h=8,3.3; T='f_k5_tabuas@'+c
    n=max(2,int(w/2.4)); p=w/n; ip=n//2
    m.predio(w,h*2,d,lambda l,L:dict(mat=T,vaos=([(p*i+p/2-.6,.1,1.2,2.4,'p','c_5a3a24') if i==ip else (p*i+p/2-.6,.9,1.2,1.4) for i in range(n)]+[(p*i+p/2-.55,h+.7,1.1,1.6) for i in range(n)]) if l==0 else [],esp=.2,moldura='c_e8dcc0',barras=(1,1)))
    m.telhado2('f_k5_tabuas@6a5040',d,w,1.4,(0,h*2,0),.3,T,90)
    P=[(-w/2-.2,0),(w/2+.2,0),(w/2+.2,2.0),(w*.3,2.0),(w*.3,2.8),(w*.12,3.5),(-w*.12,3.5),(-w*.3,2.8),(-w*.3,2.0),(-w/2-.2,2.0)]; m.prisma(T,P,.3,(0,h*2-.2,d/2+.1)); m.cx('c_f0e0b8',(0,h*2+.5,d/2+.3),(w*.7,1.0,.1),b=.04); k=int(w*.7/.5); [m.cx('c_5a2a1a',(-w*.35+.4+i*.5,h*2+.72,d/2+.37),(.3,.55 if i%2 else .45,.04)) for i in range(k)]
    m.cx('f_k5_tabuas@9a7a58',(0,0,d/2+1.2),(w,.22,2.5)); m.cx('f_k5_tabuas@7a5a40',(0,h-.1,d/2+1.2),(w+.2,.16,2.6)); m.gradeamento('f_k5_tabuas@e0c8a0',w,.9,(0,h+.06,d/2+2.4),passo=.3)
    for i in range(n+1): x=-w/2+.12+(w-.24)*i/n; m.cx('f_k5_tabuas@e0c8a0',(x,.2,d/2+2.35),(.18,h-.3,.18)); [m.tubo('f_k5_tabuas@e0c8a0',[(x,h-.9,d/2+2.35),(x+q*.7,h-.15,d/2+2.35)],.05,4) for q in(-1,1)]
    m.torno('f_k5_tabuas@9a6a3c',[(0,0),(.36,0),(.46,.5),(.36,1.0),(0,1.0)],(w/2-.7,.22,d/2+1.4),12); m.cx('f_k5_tabuas@a87a4a',(-w/2+1.1,.22,d/2+.6),(1.5,.45,.5))
for i,w in enumerate((7,9,8,11)): MODELOS['fw_saloon%d'%i]=(lambda w,i:lambda m:saloon(m,w,40+i))(w,i)
def mesa_rocha(m,R0,H,sem,arco=False):
    rg=np.random.default_rng(sem); fa=rg.uniform(0,6.28,8); C=['f_k5_rocha@e8935a','f_k5_rocha@d0703e','f_k5_rocha@f0b080','f_k5_rocha@b85c34']; y=0; r=R0; k=0
    while y<H:
        h=min(H-y,H*rg.uniform(.10,.22)); sal=rg.uniform(.93,1.03)
        f=lambda u,v,y=y,h=h,r=r,sal=sal:(lambda a,q:(q*math.cos(a),y+h*v-(.6 if y==0 else 0),q*math.sin(a)*.8))(-2*math.pi*u,r*(sal+(.0 if .08<v<.92 else -.03))*(1+.10*math.sin(3*u*6.283+fa[0])+.06*math.sin(5*u*6.283+fa[1])+.045*abs(math.sin(9*u*6.283+fa[2]))+.025*math.sin(17*u*6.283+fa[3])))
        m.grelha(C[k%4],f,44,4); T=[f(i/44,1) for i in range(44)]; ce=(0,y+h-(.6 if y==0 else 0),0); m.tri(C[(k+1)%4],[q for i in range(44) for q in(ce,T[i],T[(i+1)%44])] if np.cross(A(T[0])-A(ce),A(T[1])-A(ce))[1]>0 else [q for i in range(44) for q in(ce,T[(i+1)%44],T[i])]); y+=h; r*=rg.uniform(.86,.97); k+=1
    for i in range(14): a=rg.uniform(0,6.28); q=R0*rg.uniform(.95,1.25); e=R0*rg.uniform(.08,.2); m.pedra('f_k5_rocha@d8946a',(q*math.cos(a),-.3,q*.85*math.sin(a)),(e*1.5,e,e*1.3),i,1)
for i,(a,b) in enumerate(((11,34),(20,26),(7,30),(34,40))): MODELOS['fw_mesa%d'%i]=(lambda a,b,i:lambda m:mesa_rocha(m,a,b,i+3))(a,b,i)
@mod
def fw_arco(m):
    """arco natural de pedra (cabe a pista por baixo: 26 m de vão)"""
    def f(u,v):
        a=math.pi*u; q=2*math.pi*v; R1=17; r=(5.5-2.2*math.sin(a))*(1+.16*math.sin(3*q+7*u)+.1*math.sin(9*u+2*q)); return((R1+r*math.cos(q)*.8)*-math.cos(a)*1.0,(R1+r*math.cos(q)*.8)*math.sin(a)*1.05-1.5,r*math.sin(q))
    m.grelha('f_k5_rocha@e09a6a',f,34,16); [m.pedra('f_k5_rocha@d8946a',(s*(18+k*2),-.3,(-1)**k*4),(4,3,4),k*2+s+1,2) for s in(-1,1) for k in range(3)]
@mod
def fw_cacto(m):
    def col(p,r): m.tubo('c_4f8a4a',p,r,8); [m.tubo('c_7ab06a',[(q[0]+r*math.cos(a),q[1],q[2]+r*math.sin(a)) for q in p],.025,3) for a in np.linspace(0,6.28,7)[:-1]]; m.esf('c_4f8a4a',p[-1],r,9,6)
    col([(0,-.2,0),(0,5,0)],.42); col([(.3,2,0),(1.3,2.1,0),(1.45,2.6,0),(1.45,4,0)],.26); col([(-.3,2.8,0),(-1.1,2.9,0),(-1.25,3.3,0),(-1.25,4.3,0)],.24); [m.esf('c_ff7ab0',(x,y,0),.14,6,5) for x,y in((0,5.45),(1.45,4.3),(-1.25,4.6))]
@mod
def fw_agua(m):
    for x in(-1.4,1.4):
        for z in(-1.4,1.4): m.tubo('f_k5_tabuas@9a7a58',[(x*1.3,0,z*1.3),(x,7,z)],.14,6)
    for y in(2.4,4.8): [m.cx('f_k5_tabuas@9a7a58',(0,y,z),(3.3,.12,.12)) for z in(-1.55,1.55)]; [m.cx('f_k5_tabuas@9a7a58',(x,y,0),(.12,.12,3.3)) for x in(-1.55,1.55)]
    m.cx('f_k5_tabuas@7a5a40',(0,7,0),(3.8,.2,3.8)); m.torno('f_k5_tabuas@a8744a',[(0,0),(1.75,0),(1.85,1.6),(1.75,3.2),(0,3.2)],(0,7.2,0),18); [m.toro('c_3a3a3e',(0,y,0),1.84,.05,20,5) for y in(7.6,8.8,10)]; m.torno('c_8a5a3a',[(2.1,0),(0,1.4)],(0,10.4,0),18)
