"""Casas e peças portuguesas (Porto, Gaia, Colgaia, Mónaco aproveita algumas)."""
from k56 import *
AZ=['azulejo','azulejo@cfe0f0','azulejo@d8ecd0','azulejo@f0e2b8']; CORES=['f3e9d2','e8c26a','d98a5a','c9584a','8fb0c4','9fbf9a','e6b0a4','f7f3ea','b9c9d6','d9b38c','7a9bb5','e3d5b0']; PORTAS=['c_2e5a3a','c_7a2a22','c_24436b','c_5a3a24','c_1f4d4a']
def casa_pt(m,w,andares,estilo,sem,d=9.,loja=False):
    r=random.Random(sem); h0,h1=3.6,3.05; H=h0+h1*(andares-1); mp=('f_'+r.choice(AZ)) if estilo==1 else 'c_'+r.choice(CORES) if estilo==2 else 'c_'+r.choice(CORES); gr='f_granito@d9d2c4'; ar=r.choice(['c_f7f5ee','c_f7f5ee','c_2e5a3a','c_7a2a22']); po=r.choice(PORTAS); fo=r.choice([None,None,'c_2e5a3a','c_24436b']) if estilo!=1 else None
    n=max(2,round(w/2.1)); pw=w/n
    vz=[]
    ip=r.randrange(n)
    for i in range(n):
        x=pw*(i+.5)
        if loja and i!=ip: vz.append((x-pw*.42,.35,pw*.84,2.55,'v'))
        elif i==ip: vz.append((x-.55,.1,1.1,2.55,'p',po))
        else: vz.append((x-.5,1.0,1.0,1.65,'j'))
    # frente: rés do chão em granito
    with m.em((0,0,d/2)): m.parede('f_granito' if (loja or r.random()<.6) else mp,w,h0,vz,.28,ar,moldura=gr,barras=(1,2))
    vs=[]
    for a in range(andares-1):
        for i in range(n): x=pw*(i+.5); alta=a==0 or r.random()<.3; vs.append((x-.5,h1*a+(.12 if alta else .75),1.0,2.25 if alta else 1.6,'n' if r.random()<.15 else 'j'))
    with m.em((0,h0,d/2)):
        m.parede(mp,w,H-h0,vs,.25,ar,moldura=gr,folhas=fo); feitos=set()
        for a in range(andares-1):
            if r.random()<.55 and all(vs[a*n+i][1]-h1*a<.2 for i in range(n)): m.varanda((0,h1*a+.1,0),w-.5,.62)
            else:
                for i in range(n):
                    v=vs[a*n+i]
                    if v[1]-h1*a<.2: m.varanda((-w/2+v[0]+.5,h1*a+.1,0),1.45,.5)
                    elif r.random()<.25: m.cx('c_a8573a',(-w/2+v[0]+.5,v[1]-.02,.18),(.8,.18,.22),b=.03); [m.esf(r.choice(['c_d8405a','c_4f8a3a','c_e89ab0']),(-w/2+v[0]+.25+k*.17,v[1]+.24,.2),.12,7,5) for k in range(4)]
        for y in(0,): m.cx(gr,(0,y-.12,.05),(w+.1,.24,.22),b=.03)
        m.cx(gr,(0,H-h0-.05,.12),(w+.25,.3,.5),b=.06); m.cx(gr,(0,H-h0+.25,.2),(w+.35,.12,.7),b=.03)
    for sx in(-1,1): m.cx(gr,(sx*(w/2-.13),0,d/2+.02),(.3,H,.12),b=.02)
    # lados e trás
    for sx in(-1,1):
        with m.em((sx*w/2,0,0),90*sx): m.parede('c_e9e3d6' if r.random()<.5 else 'c_c9b8a0',d,H,[(d*.62,h0+h1*a+.9,.8,1.2) for a in range(andares-1) if r.random()<.45],.2,ar); m.cx('c_7a7f86',(d*.3,0,.08),(.12,H,.12))
    with m.em((0,0,-d/2),180): m.parede('c_e9e3d6',w,H,[(pw*(i+.5)-.45,h0+h1*a+.8,.9,1.4) for a in range(andares-1) for i in range(n)],.2,ar)
    alt=1.9+r.random()*.5; ry=90 if w<7.5 else 0
    m.telhado2('f_telha',d if ry else w,w if ry else d,alt,(0,H+.3,0),.4,mp if estilo!=1 else 'c_f3e9d2',ry)
    ch=(w*.28*r.choice((-1,1)),H+.9,-d*.18); m.cx('c_e4dccb',ch,(.8,2.4,.6),b=.04); m.cx('f_telha',(ch[0],ch[1]+2.4,ch[2]),(1.0,.16,.8))
    if r.random()<.4 and ry==0:   # água-furtada
        with m.em((r.uniform(-w*.2,w*.2),H+.75,d*.22)): m.cx(mp,(0,0,0),(1.7,1.5,2)); m.telhado2('f_telha',2.2,1.9,.55,(0,1.5,0),.15,mp,90); 
        with m.em((0,0,0)): pass
    if loja:
        c1,c2=r.choice([('c8102e','f7f3ea'),('1f6b4a','f7f3ea'),('24436b','f0d48a')]); 
        for k in range(int(w/.5)):
            x=-w/2+.35+k*.5; m.quad('c_'+(c1 if k%2 else c2),(x+.5,2.95,d/2+1.25),(x+.5,3.4,d/2+.12),(x,3.4,d/2+.12),(x,2.95,d/2+1.25)); m.quad('c_'+(c1 if k%2 else c2),(x,2.75,d/2+1.25),(x,2.95,d/2+1.25),(x+.5,2.95,d/2+1.25),(x+.5,2.75,d/2+1.25)) if False else m.cx('c_'+(c1 if k%2 else c2),(x+.25,2.72,d/2+1.25),(.5,.24,.03))
for i,(w,a,e,l) in enumerate([(4.6,4,1,0),(5.2,5,0,1),(6.4,4,2,0),(6.6,5,1,1),(4.4,5,0,0),(8.6,3,0,0),(6.4,3,1,0),(5.0,4,2,1),(8.4,4,0,1),(4.8,3,2,0)]):
    MODELOS['pt_casa%d'%i]=(lambda w,a,e,l,i:lambda m:casa_pt(m,w,a,e,11+i*7,loja=bool(l)))(w,a,e,l,i)
@mod
def pt_rabelo(m):
    """barco rabelo do Douro com vela, pipas e espadela (20 m)"""
    L=18.; f=lambda t:(math.sin(math.pi*min(1,max(0,t)))**.55)
    def casco(e):
        def g(u,v):
            t=u; z=(t-.5)*L; w=2.35*max(.04,f(t))*e; a=math.pi*v; y=1.15-1.25*math.sin(a)*(.55+.45*f(t))+1.7*abs(t-.5)**2.4*4*(1.25 if t<.5 else .9); return(w*math.cos(a),y,z)
        return g
    m.grelha('f_k5_tabuas@6b4a30',casco(1),30,12); m.grelha('f_k5_tabuas@8a6a48',lambda u,v:casco(.94)(u,1-v),30,12)
    for sx in(-1,1): m.tubo('c_c8a24a',[casco(1.0)(t,0 if sx>0 else 1) for t in np.linspace(.02,.98,24)],.09,6)
    m.cx('f_k5_tabuas@8a6242',(0,.55,0),(3.6,.1,9.5))
    for i in range(3):
        for j in(-1,0,1):
            for k in range(2 if j else 1): m.torno('f_k5_tabuas@9a6a3c',[(.0,-.75),(.42,-.75),(.55,0),(.42,.75),(0,.75)],(j*1.05 if not k else j*.52,1.15+k*.92,-3.2+i*1.75),14,rx=90); [m.toro('c_3a3a3e',(j*1.05 if not k else j*.52,1.15+k*.92,-3.2+i*1.75+q),.5,.035,14,4,rx=90) for q in(-.45,.45)]
    m.cil('f_k5_tabuas@7a5636',(0,.5,2.6),.17,9.4,10,r2=.1); m.tubo('f_k5_tabuas@7a5636',[(-3.4,8.7,2.6),(3.4,8.7,2.6)],.1,8)
    def vela(q): return lambda u,v:((u-.5)*6.5,2.4+6.2*v,2.75+1.1*math.sin(math.pi*u)*math.sin(math.pi*(.15+.7*v))+q)
    m.grelha('c_f4ecd8',vela(0),14,10); m.grelha('c_f4ecd8',lambda u,v:vela(-.03)(1-u,v),14,10); m.grelha('c_7a1f2a',lambda u,v:((u-.5)*3,4.6+1.8*v,3.96+.12*math.cos((u-.5)*3)),10,3)
    for sx in(-1,1): m.tubo('c_d8c8a0',[(sx*3.3,8.6,2.6),(sx*1.9,1.6,-1)],.03,4); m.tubo('c_d8c8a0',[(0,9.6,2.6),(sx*2,1.5,-4)],.03,4)
    for x in(-1.2,1.2):
        for z in(-7,-5.4): m.cil('f_k5_tabuas@6b4a30',(x,.9,z),.08,2.6,6)
    m.cx('f_k5_tabuas@8a6242',(0,3.3,-6.2),(2.9,.1,2.2)); m.tubo('f_k5_tabuas@6b4a30',[(0,3.9,-5.4),(0,2.4,-9),(0,.2,-13.5)],.1,6); m.cx('f_k5_tabuas@6b4a30',(0,-.4,-13.6),(.12,1.5,2.8))
@mod
def pt_metro(m):
    """Metro do Porto (Flexity Outlook, 2 módulos, 24 m) amarelo/azul/branco"""
    for q in(-1,1):
        z=q*6.4; L=11.6
        def corpo(u,v):
            zz=(u-.5)*L; a=2*math.pi*v; e=.22; ca,sa=math.cos(a),math.sin(a); t=max(0,(abs(zz)-(L/2-2.2))/2.2) if zz*q>0 else 0; w=1.32*(1-.28*t**2); h=1.55*(1-.42*t**2.2); return(w*math.copysign(abs(ca)**e,ca),1.95-(.35*t*t)+h*math.copysign(abs(sa)**e,sa),z+zz)
        N=60;K=32
        cor=lambda u,v:0
        def faixa(mat,v0,v1,u0=0,u1=1): m.grelha(mat,lambda u,v:corpo(u0+(u1-u0)*u,v0+(v1-v0)*v),40,max(2,int((v1-v0)*K)+1))
        # v: 0 direita, .25 cima, .5 esquerda, .75 baixo
        faixa('c_f2f3f5',.12,.38); 
        for a,b,c_,d in((-.045,.12,0,0),(.38,.545,0,0)): faixa('v_1a2430',a,b)
        for a,b in((.545,.60),(-.10,-.045)): faixa('c_f6c21c',a,b)
        for a,b in((.60,.75),(.75,.90)): faixa('c_2a6fb8' if False else 'c_e9ebee',a,b)
        for sx in(-1,1):
            for dz in(-3.4,-.2,3.0):
                if dz*q>2.9: continue
                m.cx('c_f6c21c',(sx*1.31,.62,z+dz),(.05,2.5,1.4),b=.02); m.cx('v_18222e',(sx*1.335,1.35,z+dz),(.05,1.6,1.2),b=.02); m.cx('c_c79a10',(sx*1.345,.7,z+dz),(.04,2.3,.04))
        e=z+q*(L/2); m.quad('c_e9ebee',*[(x,y,z+q*(-L/2)) for x,y in((1.2,.5),(1.2,3.3),(-1.2,3.3),(-1.2,.5))][::q])
        m.prisma('v_141c26',[(-.95,.7),(.95,.7),(1.0,2.2),(.8,2.75),(-.8,2.75),(-1.0,2.2)],.5,(0,0,e-q*.32)); m.cx('c_f6c21c',(0,.45,e-q*.2),(1.9,.5,.45),b=.15)
        m.cx('e_ffd23f',(0,2.95,e-q*.62),(1.5,.28,.3),b=.05); 
        for sx in(-1,1): m.esf('e_fff6d8',(sx*.62,1.1,e-q*.12),(.17,.12,.1),10,6)
        for dz in(-3.6,3.4):
            m.cx('c_2c2f36',(0,.18,z+dz),(2.2,.5,2.4),b=.08)
            for sx in(-1,1):
                for k in(-.75,.75): m.torno('m_70747c',[(0,-.06),(.34,-.06),(.34,.06),(0,.06)],(sx*.78,.36,z+dz+k),16,rz=90)
        m.cx('c_c9ccd2',(0,3.5,z-q*1),(1.7,.32,4.2),b=.1)
    for k in range(7): m.cx('c_2b2e34',(0,.6,-.6+k*.2),(2.45-(k%2)*.16,2.7,.14),b=.05)
    m.tubo('m_40444c',[(-.7,3.8,3.4),(0,4.6,2.2),(-.7,5.35,3.2)],.05,5); m.tubo('m_40444c',[(.7,3.8,3.4),(0,4.6,2.2),(.7,5.35,3.2)],.05,5); m.cx('m_60646c',(0,5.35,3.2),(1.7,.07,.3))
