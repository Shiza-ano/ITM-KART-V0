"""Bolsa Cripto, Liberdade, Açores e Evereste."""
from k56 import *
@mod
def lb_sakura(m):
    """cerejeira em flor: tronco ramificado e nuvens de pétalas em cartões"""
    r=m.r; c='f_k5_tabuas@6a4a44'; pt=[]
    def ramo(p,d,l,e,n):
        q=A(p)+A(d)*l; m.tubo(c,[p,(A(p)+q)/2+A([r.uniform(-.12,.12)*l,0,r.uniform(-.12,.12)*l]),q],e,7,raios=[e,e*.82,e*.6])
        if n<=1: pt.append(q)
        if n==0: return
        for k in range(3): a=r.uniform(0,6.28)+k*2.1; v=A(d)*.55+A([math.cos(a)*.75,r.uniform(.05,.45),math.sin(a)*.75]); ramo(q,v/np.linalg.norm(v),l*r.uniform(.62,.82),e*.55,n-1)
    ramo(A([0,-.3,0]),A([.08,1,.03]),2.3,.42,3); V={}
    for q in pt:
        for _ in range(15):
            o=q+A([r.gauss(0,.75),r.gauss(.15,.5),r.gauss(0,.75)]); e=r.uniform(.28,.5); ax=A([r.gauss(0,1),r.gauss(0,1)+.6,r.gauss(0,1)]); ax/=np.linalg.norm(ax); u=np.cross(ax,[.3,.5,.8]); u/=np.linalg.norm(u); w=np.cross(ax,u); L=V.setdefault(r.choice(['c_ffb7d5','c_ffc8e0','c_ff9ec8','c_ffe0ee']),[]); P=[o+e*(u*math.cos(t)+w*math.sin(t)) for t in np.linspace(0,6.28,6)[:-1]]
            for i in(1,2,3): L+=[P[0],P[i],P[i+1]] if np.cross(P[i]-P[0],P[i+1]-P[0])@ax>0 else [P[0],P[i+1],P[i]]; L+=[P[0],P[i+1],P[i]] if np.cross(P[i]-P[0],P[i+1]-P[0])@ax>0 else [P[0],P[i],P[i+1]]
    [m.tri(k,L) for k,L in V.items()]; [m.cx('c_ffc8e0',(r.uniform(-3,3),.02,r.uniform(-3,3)),(.16,.015,.12),r.uniform(0,90)) for _ in range(26)]
@mod
def lb_torii(m):
    """torii vermelho gigante por cima da pista (vão 24 m)"""
    c='c_d8321e'
    for s in(-1,1): m.torno(c,[(1.25,0),(1.0,15)],(s*13.4,0,0),18); m.torno('c_1c1c22',[(1.6,0),(1.6,1.8),(1.3,2.2)],(s*13.4,0,0),18)
    m.cx(c,(0,10.6,0),(30,1.3,1.2),b=.1); m.cx('c_1c1c22',(0,11.9,0),(2.2,3,1.0)); m.cx('m_d8b04a',(0,12.2,.1),(1.8,2.4,1.1))
    f=lambda x:15+1.6*(abs(x)/18)**2.2
    X=np.linspace(-18,18,17)
    for a,b in zip(X[:-1],X[1:]): 
        for y0,y1,z,cc in((0,1.4,1.0,c),(1.4,2.2,1.5,'c_1c1c22')):
            p=[(a,f(a)+y0),(b,f(b)+y0),(b,f(b)+y1),(a,f(a)+y1)]; m.prisma(cc,p,z*2)
@mod
def lb_lanterna(m):
    """candeeiro da Liberdade: poste vermelho com 3 globos em cacho"""
    m.torno('c_1c1c22',[(.34,0),(.34,.5),(.16,.8)],n=12); m.cil('c_d8321e',(0,.6,0),.13,5.4,10); m.torno('c_d8321e',[(.3,0),(.12,.5)],(0,6,0),10)
    for a in(0,120,240):
        x,z=math.cos(math.radians(a)),math.sin(math.radians(a)); m.tubo('c_d8321e',[(0,5.4,0),(x*.6,6.1,z*.6),(x*1.05,5.9,z*1.05)],.055,6); m.torno('e_fff0d0',[(0,0),(.36,.12),(.46,.45),(.3,.8),(.12,.9)],(x*1.05,4.95,z*1.05),14); m.torno('c_d8321e',[(.2,0),(.05,.16)],(x*1.05,5.82,z*1.05),10)
@mod
def lb_loja(m):
    """loja japonesa com telhado de cauda, letreiros verticais e lanternas (10 m)"""
    r=m.r; m.predio(10,8.2,9,lambda l,L:dict(mat='f_k5_reboco@f0e4cc',vaos=[(.6,.2,3.8,3,'a'),(5.6,.2,3.8,3,'a'),(1,4.8,2.2,2,'a'),(3.9,4.8,2.2,2,'a'),(6.8,4.8,2.2,2,'a')] if l==0 else [(L*.12,.9,1.6,1.5),(L*.42,.9,1.6,1.5),(L*.72,.9,1.6,1.5),(L*.12,4.9,1.8,1.8),(L*.42,4.9,1.8,1.8),(L*.72,4.9,1.8,1.8)],esp=.25,moldura='f_k5_tabuas@5a3428',barras=(3,2)))
    for y,e in((3.7,1.7),(8.2,1.4)):
        w,d=10+2*e,9+2*e; f=lambda u,v,s,y=y,e=e,w=w,d=d:(-w/2*(1-.0)+w*u,y+.1+(1.9 if y>5 else .9)*(1-v)**1.6+.5*abs(2*u-1)**4*v,s*(d/2*(.30+.70*v) if y>5 else (4.4+e*v)))
        for s in(1,-1): m.grelha('f_telha@5a6a7a',(lambda u,v,s=s:f(u if s>0 else 1-u,v,s)),14,5,uvk=(5,1)); m.grelha('c_5a3428',(lambda u,v,s=s:(lambda p:(p[0],p[1]-.18,p[2]))(f(1-u if s>0 else u,v,s))),14,5)
    m.cx('f_telha@5a6a7a',(0,9.7,0),(12.8,.7,3.4),b=.2)
    for i,c in enumerate(('d8321e','1c1c22','2a6f60')): m.cx('c_'+c,(-4.4+i*4.4,4.3,5.3),(.9,3.6,.25),b=.05); [m.cx('e_fff4d8',(-4.4+i*4.4,4.6+k*.8,5.45),(.5,.5,.04),rz=45*(k%2)) for k in range(4)]
    for i in range(5): m.torno('e_ff5a3a',[(.1,0),(.32,.12),(.38,.45),(.32,.78),(.1,.9)],(-4+i*2,2.85,6.1),12); m.cil('c_1c1c22',(-4+i*2,3.7,6.1),.12,.1,8)
    [m.cx('c_'+c,(-3.9+i*2.6,.0,5.4),(1.8,1.0,.9),b=.05) for i,c in enumerate(('8a5a3a','c8643a','8a5a3a','c8643a'))]
def coin(m,cor,sim):
    m.torno('m_'+cor,[(0,-.7),(6.2,-.7),(6.6,-.4),(6.6,.4),(6.2,.7),(0,.7)],(0,7.4,0),36,rx=90); m.toro('m_fff0b0',(0,7.4,.72),5.4,.25,36,5,rx=90); m.toro('m_fff0b0',(0,7.4,-.72),5.4,.25,36,5,rx=90)
    for z in(.85,-.85):
        with m.em((0,7.4,z),0 if z>0 else 180):
            if sim==0:
                for q in(-1.1,.1): m.tubo('c_ffffff',[(q,-3.4,0),(q,3.4,0)],.24,5)
                m.tubo('c_ffffff',[(-1.8,-2.6,0),(1,-2.6,0),(2.1,-1.4,0),(1,-.1,0),(-1.2,-.1,0)],.38,6); m.tubo('c_ffffff',[(-1.8,2.6,0),(.8,2.6,0),(1.8,1.3,0),(.8,-.1,0)],.38,6); m.tubo('c_ffffff',[(-1.2,-2.6,0),(-1.2,2.6,0)],.38,6)
            elif sim==1: m.prisma('c_ffffff',[(0,3.8),(2.3,.2),(0,-1),(-2.3,.2)],.25); m.prisma('c_e0e8ff',[(0,-3.8),(2.3,-.5),(0,-1.7),(-2.3,-.5)],.25)
            else: m.prisma('c_ffffff',[(-3,-1.6),(-1.4,1.4),(0,-.4),(1.4,1.4),(3,-1.6),(2,-2.4),(1.2,-.9),(0,-2.5),(-1.2,-.9),(-2,-2.4)],.25); m.toro('c_ffffff',(0,2.4,0),.8,.22,14,5,rx=90)
    m.cx('f_k5_marmore@3a4458',(0,0,0),(6,.9,4),b=.2)
for i,(c,s) in enumerate((('f2a83a',0),('6a7ae8',1),('3ac0a0',2))): MODELOS['bc_moeda%d'%i]=(lambda c,s:lambda m:coin(m,c,s))(c,s)
@mod
def bc_touro(m):
    """touro de bronze da bolsa (9 m) por malha de revolução"""
    c='m_b8783a'
    def tr(P,R_,n=12): 
        for p,r in zip(P,R_): pass
        m.tubo(c,P,1,n,raios=R_)
    tr([(0,3.4,-4.6),(0,3.9,-4),(0,4.0,-2),(0,4.1,0),(0,4.7,1.8),(0,4.4,3.2),(0,3.6,4.4)],[.5,1.5,1.55,1.6,2.0,1.5,.9]); tr([(0,3.8,4),(0,3.0,5.2),(0,2.3,6.0)],[1.0,.8,.55]); m.esf(c,(0,2.3,6.0),(.6,.5,.45),10,7)
    for s in(-1,1): tr([(s*.6,3.7,4.6),(s*1.8,3.9,4.7),(s*2.4,4.6,5.4),(s*2.3,5.2,6)],[.3,.26,.17,.03],8); [tr(P,[.75,.5,.32,.36],9) for P in(([(s*1.0,3.4,2.4),(s*1.3,2,2.8),(s*1.3,1,2.4),(s*1.3,0,2.7)]),([(s*1.0,3.6,-3.4),(s*1.3,2,-3.6),(s*1.3,1.1,-4.4),(s*1.3,0,-4.2)]))]; m.esf('c_1a1008',(s*.62,3.3,5.0),.14,6,5)
    tr([(0,4,-4.8),(0,5.4,-5.8),(.8,6.2,-5),(1.2,6,-4)],[.22,.18,.14,.3],7); m.cx('f_k5_marmore@3a4458',(0,-1.4,0),(6,1.4,13),b=.2)
@mod
def bc_torre(m):
    """arranha-céus da bolsa com gráfico de velas luminoso (70 m)"""
    r=m.r; m.cx('v_1c3048',(0,0,0),(18,70,18)); [m.cx('m_6a7a94',(0,y,0),(18.3,.3,18.3)) for y in range(0,70,5)]; [m.cx('m_6a7a94',(x,0,z),(.6,71,.6)) for x in(-9,9) for z in(-9,9)]; m.cx('f_k5_marmore@c8ccd8',(0,0,0),(20,6,20),b=.3); [m.cx('v_101c2c',(0,.4,0),(20.2,4,14)),m.cx('v_101c2c',(0,.4,0),(14,4,20.2))]
    for ry in(0,90,180,270):
        with m.em(ry=ry):
            y=14
            for i in range(9): dy=r.uniform(-3,7); up=dy>0; c='e_2af08a' if up else 'e_ff4a5a'; x=-7+i*1.75; m.cx(c,(x,min(y,y+dy),9.1),(1.1,max(.8,abs(dy)),.2)); m.cx(c,(x,min(y,y+dy)-1.4,9.08),(.2,abs(dy)+2.8,.12)); y=max(10,min(48,y+dy))
            m.cx('e_f2a83a',(0,60,9.1),(14,5,.25)); [m.cx('v_101c2c',(-5.6+k*1.6,61.2,9.3),(1,2.6 if k%2 else 2.1,.1)) for k in range(8)]; m.cx('e_3ab0ff',(0,8,10.05),(19,1.1,.15))
    m.torno('m_8a9ab4',[(2,0),(1,8),(.2,16)],(0,70,0),8)
@mod
def bc_banca(m):
    """mesa de trader com 6 ecrãs"""
    r=m.r; m.cx('c_2a3448',(0,0,0),(6,.9,2),b=.1); 
    for i in range(3):
        for j in range(2):
            with m.em((-2+i*2,1.1+j*1.2,-.4),(i-1)*-14): m.cx('c_14181f',(0,0,0),(1.85,1.12,.1),b=.03); m.cx('e_0a3a5a',(0,.06,.06),(1.72,1.0,.02)); y=.4; [m.cx('e_2af08a' if q else 'e_ff4a5a',(-.7+k*.18,.2+.5*r.random(),.08),(.1,.12+.25*r.random(),.02)) for k in range(9) for q in[r.random()<.6]]
    m.cx('c_14181f',(0,.9,.5),(1.2,.06,.5)); m.cx('c_e84a5a',(0,0,1.7),(.8,.9,.7),b=.15); m.cx('c_e84a5a',(0,.9,2.0),(.8,1.1,.18),b=.06)
@mod
def ac_miradouro(m):
    m.cx('f_rk_calcada',(0,0,0),(10,.4,7)); [m.cx('f_granito@6a6a6a',(x,0,3.3),(.5,1.5,.5),b=.05) for x in np.linspace(-4.75,4.75,6)]; m.cx('f_granito@6a6a6a',(0,.4,3.3),(10,.7,.35)); m.cx('c_fbfbf6',(0,.4,-2),(5,2.9,3.4)); m.telhado4('f_telha',5,3.4,1.2,(0,3.3,-2),.4); m.cx('f_granito@5a5a5a',(0,.4,-.28),(5.05,.7,.1)); m.cx('c_2e6a4a',(0,.4,-.25),(1,2.1,.1)); [m.cx('v_86b0c8',(x,1.5,-.28),(.9,1,.1)) for x in(-1.6,1.6)]
@mod
def ac_igreja(m):
    """igrejinha açoriana branca com basalto"""
    b='f_granito@5a5a60'; w='f_k5_reboco@fbfbf6'; m.predio(8,7,14,lambda l,L:dict(mat=w,vaos=[(3.2,.1,1.6,3.2,'p','c_7a2a22'),(3.3,4.4,1.4,1.8)] if l==0 else [(L/3*i+1.6,2.6,1.1,2.2) for i in range(3)] if l!=2 else [],esp=.3,moldura=b)); m.telhado2('f_telha',14,8,3,(0,7,0),.3,w,90); [m.cx(b,(s*4,0,7),(.6,7.2,.3)) for s in(-1,1)]
    m.predio(3.6,12,3.6,lambda l,L:dict(mat=w,vaos=[(1.1,9,1.4,2.2,'n')],esp=.3,moldura=b),(-5.8,0,5.2)); m.cx(b,(-5.8,12,5.2),(4.2,.4,4.2),b=.06); m.torno(w,[(1.7,0),(1.4,1),(.5,1.9),(0,2.2)],(-5.8,12.4,5.2),12); m.cx('m_3a3a40',(-5.8,14.5,5.2),(.12,1.4,.12)); m.cx('m_3a3a40',(-5.8,15.2,5.2),(.8,.12,.12)); m.torno('m_b08a4a',[(.5,0),(.3,.7),(0,.8)],(-5.8,9.5,5.2),10)
@mod
def ac_hortensia(m):
    r=m.r; [m.pedra('f_relva@5f9a4a',(x,-.2,0),(1.7,1.1,1.5),i,1,.4) for i,x in enumerate((-2.4,-.9,.7,2.2))]
    for i in range(46): x=r.uniform(-3,3); a=r.uniform(-1.3,1.3); m.esf('c_'+r.choice(['5a7ad8','7a90e8','8a78d8','6a9ae0','b0b8f0']),(x,.45+.55*math.cos(a),.72*math.sin(a)),(.25,.2,.25),6,4)
@mod
def ev_tenda(m):
    r=m.r; c=r.choice(['f2a02a','e8502a','f2c83a']); n=8
    m.torno('c_'+c,[(2.4*math.cos(t),1.75*math.sin(t)) for t in np.linspace(0,1.57,7)],n=12); [m.tubo('c_2a3040',[(2.45*math.cos(t)*math.cos(a),1.8*math.sin(t),2.45*math.cos(t)*math.sin(a)) for t in np.linspace(0,3.14,14)],.05,4) for a in(.4,1.45,2.5)]; m.prisma('c_2a3040',[(-.7,0),(.7,0),(.5,1.0),(0,1.3),(-.5,1.0)],.2,(0,0,2.25),rx=-16); m.pedra('f_neve',(-2,-.1,-1.4),(2,.7,1.8),2,1,.1); m.cx('c_2a6fdb',(3,0,.6),(.9,.6,.6),20,b=.15); m.cil('c_c83a3a',(3.1,0,-.8),.22,.9,10)
@mod
def ev_bandeiras(m):
    """mastro com 4 cordas de bandeiras de oração"""
    m.cx('f_k5_pedra@d8d8d8',(0,0,0),(2.4,1.2,2.4),b=.15); m.cil('f_k5_tabuas@8a6242',(0,1,0),.12,9,8); C=['2a6fdb','f4f4f4','e63946','2f9a4a','f2c12e']
    for q in range(4):
        a=q*1.57+.5; e=A([13*math.cos(a),.3,13*math.sin(a)]); P=[A([0,9.8,0])*(1-t)+e*t+A([0,-2.2*4*t*(1-t)*.6,0]) for t in np.linspace(0,1,25)]; m.tubo('c_e8e0d0',P,.02,3); d=e/np.linalg.norm(e)
        for i in range(1,24): p=P[i]; u=A([d[0],0,d[2]])*.2; w=A([0,-.42,0]); s=[p-u,p+u,p+u+w,p-u+w]; m.quad('c_'+C[i%5],*s); m.quad('c_'+C[i%5],*s[::-1])
@mod
def ev_seracs(m):
    """bloco de gelo do glaciar com fendas azuis"""
    r=m.r
    for i in range(7): w=r.uniform(3,6); h=r.uniform(6,15); m.pedra('f_gelo' if i%2 else 'f_neve',(r.uniform(-6,6),-1,r.uniform(-4,4)),(w,h,w*r.uniform(.7,1.1)),i+3,1,.35,False)
@mod
def nv_bola(m):
    """bola de neve gigante (6 m)"""
    m.grelha('f_neve',lambda u,v:(lambda a,t,k:(3*k*math.cos(t)*math.cos(a),3+3*k*math.sin(t),3*k*math.cos(t)*math.sin(a)))(-2*math.pi*u,-math.pi/2+math.pi*v,1+.035*math.sin(9*u*6.283+5*v)*math.sin(11*v)+.02*math.sin(17*v+4*math.sin(12.566*u))),30,18,uvk=(3,1.5)); [m.pedra('f_neve',(3.4*math.cos(a),0,3.4*math.sin(a)),(1.2,.6,1.0),k,1,.15) for k,a in enumerate(np.linspace(0,5.4,7))]
@mod
def ev_pico(m):
    """pico nevado 90 m: rocha com neve nas faces de cima"""
    rg=np.random.default_rng(8); f0=rg.uniform(0,6.28,8); n=64; Q=np.linspace(1,0,20)
    def p(i,j): a=-2*math.pi*i/n; q=Q[j]; R_=62*q**1.15*(1+.22*math.sin(3*a+f0[0])+.12*math.sin(7*a+f0[1]+4*q)+.07*math.sin(15*a+f0[2]+9*q)); y=92*(1-q)**.92+5*math.sin(5*a+f0[3]+8*q)*q*(1-q)*2; return(R_*math.cos(a)+7*(1-q)*math.sin(4*q),y-2,R_*math.sin(a)*.8)
    V={'f_neve':[],'f_k5_rocha@8a7f78':[]}
    for j in range(19):
        for i in range(n):
            q=[p(i,j),p(i,j+1),p(i+1,j+1),p(i+1,j)]
            for t in((0,1,2),(0,2,3)): v=[A(q[k]) for k in t]; nn=np.cross(v[1]-v[0],v[2]-v[0]); nn/=np.linalg.norm(nn)+1e-9; V['f_neve' if nn[1]>.40-.1*(1-Q[j])+.07*math.sin(i*1.7+j) else 'f_k5_rocha@8a7f78']+=v
    [m.tri(k,v,UV=[(q[0]/8+q[2]/9,q[1]/8) for q in v]) for k,v in V.items()]
