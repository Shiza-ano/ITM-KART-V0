"""Espaço (Galactic), Base Mecha, Dino vs Magma e Reino do Espectro."""
from k56 import *
P5='f_k5_painel@'
# ------------------------------------------------ espaço
@mod
def es_cupula(m):
    """estufa lunar com cúpula de vidro"""
    m.torno(P5+'c8d0dc',[(12.6,0),(12.6,1.6),(11.6,2.2)],n=28); f=lambda t,k=1:(11.4*k*math.cos(t),2.1+8.6*k*math.sin(t))
    m.torno('v_4a7fb0',[f(t) for t in np.linspace(0,math.pi/2,8)],n=28); 
    for i in range(14): a=2*math.pi*i/14; m.tubo('c_e8ecf2',[(f(t,1.012)[0]*math.cos(a),f(t,1.012)[1],f(t,1.012)[0]*math.sin(a)) for t in np.linspace(0,math.pi/2,7)],.14,4)
    for t in(.45,.9): m.toro('c_e8ecf2',(0,f(t)[1],0),f(t,1.012)[0],.13,28,5)
    m.toro('e_37e0ff',(0,1.75,0),12.5,.14,32,5); m.cx(P5+'aab4c4',(0,0,13),(4.4,3.6,4),b=.3); m.cx('v_1c2838',(0,.2,15.05),(2.4,2.7,.1)); m.cx('e_ffb43a',(0,3.1,15.05),(2.6,.25,.12)); m.cx(P5+'c8d0dc',(-13,0,0),(4,2.6,5),b=.3)
@mod
def es_torre(m):
    """torre de comando com antenas"""
    m.torno(P5+'8a94a8',[(6,0),(5,2),(3,4),(2.4,16),(3.4,18.5),(7.4,20.5),(7.8,22)],n=16); m.torno('v_2a5f8a',[(7.8,22),(7.2,25)],n=16); m.torno(P5+'aeb8ca',[(7.2,25),(6.4,26.2),(2,27),(0,27.2)],n=16); m.toro('e_ff4fd0',(0,21.9,0),7.9,.16,30,5); [m.toro('e_37e0ff',(0,y,0),2.6,.1,20,5) for y in(7,10,13)]
    m.torno('c_e8ecf2',[(0,0),(2.6,.9),(3.4,2.2)],(2.4,29,0),18,rz=-35,rx=20); m.torno('c_9aa4b8',[(3.3,2.2),(2.5,.98),(0,.1)],(2.4,29,0),18,rz=-35,rx=20); m.cil('c_9aa4b8',(2.4,26.8,0),.3,2.6,8); m.tubo('c_9aa4b8',[(-3,26.6,1),(-3,36,1)],.14,6); m.esf('e_ff3a3a',(-3,36,1),.35,8,6)
@mod
def es_canhao(m):
    """bateria antiaérea dupla"""
    m.torno(P5+'6a7488',[(5,0),(5,1.2),(3.8,2.2),(3.2,4)],n=8,liso=False); m.cx(P5+'8a94a8',(0,4,0),(5,3.4,6),b=.6); m.cx('e_ff5a3a',(0,5.6,3.02),(2.6,.3,.1))
    for x in(-1.4,1.4): m.torno('m_7a8494',[(.55,0),(.55,3),(.38,3.2),(.38,9),(.6,9.1),(.6,10),(.3,10),(.3,9.4)],(x,6,2),12,rx=48); m.torno('e_37e0ff',[(.45,4),(.45,4.4)],(x,6,2),12,rx=48)
    m.cx(P5+'6a7488',(3.4,4.4,-.5),(1.6,2.6,3.4),b=.3); m.cx(P5+'6a7488',(-3.4,4.4,-.5),(1.6,2.6,3.4),b=.3)
@mod
def es_hangar(m):
    """hangar aberto 30x18"""
    n=14; f=lambda u,k=0:(-(15-k)*math.cos(math.pi*u),(12-k)*math.sin(math.pi*u)**.8)
    m.grelha(P5+'aab4c8',lambda u,v:(*f(u),-13+26*(1-v)),n*2,6,uvk=(6,4)); m.grelha(P5+'5a6478',lambda u,v:(*f(u,.6),-13+26*v),n*2,6,uvk=(6,4))
    for z in(-13,-4.3,4.3,13): m.tubo('c_e0e6f0',[(*f(u,-.1),z) for u in np.linspace(0,1,22)],.5,6); m.tubo('e_37e0ff' if z==13 else 'e_ffb43a',[(*f(u,.9),z) for u in np.linspace(.04,.96,20)],.12,5)
    m.tri(P5+'5a6478',[q for i in range(20) for q in((0,0,-12.6),(*f((i+1)/20,.3),-12.6),(*f(i/20,.3),-12.6))] if True else []); m.cx(P5+'4a5468',(0,-.2,0),(28,.25,26)); [m.cx('e_ffd23f',(x,.06,0),(.25,.04,24)) for x in(-5,5)]
    for x in(-10,10): m.cx('c_c87a2a',(x,.05,-6),(3,2.4,3),b=.15); m.cx('c_3a6fa8',(x,.05,-1),(3,1.8,4),b=.15)
@mod
def es_ruina(m):
    """nave caída: casco partido, costelas e fumo aceso"""
    r=m.r; f=lambda u,v,k=0:((6-k)*math.cos(u)*(1-.35*v),2.4+(5-k)*math.sin(u)*(1-.35*v),-14+28*v)
    m.grelha(P5+'8a94a8',lambda u,v:f(-.4+3.2*(1-u),v),16,8,uvk=(4,6)); m.grelha(P5+'3a4252',lambda u,v:f(-.4+3.2*u,v,.35),16,8,uvk=(4,6))
    for v in np.linspace(0,.95,7): m.tubo('m_5a6474',[f(u,v,.5) for u in np.linspace(-.6,3.5,16)],.22,5)
    for i in range(9): m.prisma(P5+'6a7488',[(0,0),(r.uniform(1.5,4),.3),(r.uniform(1,3),r.uniform(1.5,3.5)),(-.4,r.uniform(1,2))],.25,(r.uniform(-9,9),0,r.uniform(-17,-9)),r.uniform(0,360),r.uniform(-30,30))
    m.esf('e_ff8a3a',(0,1.6,-13.5),(3,1.6,1.2),12,8); m.prisma('c_c83a3a',[(0,0),(8,1),(7,4),(0,7)],.6,(4.5,2,6),ry=20,rz=-14)
@mod
def es_cristal(m):
    r=m.r
    for i in range(9):
        a=r.uniform(0,6.28); q=r.uniform(0,2.6); h=r.uniform(3,9)*(1.3-q/4); w=h*.16
        m.torno(('e_9a5aff','c_c8a0ff','e_5ae0ff')[i%3],[(w*.7,-.5),(w,h*.3),(w*.92,h*.75),(0,h)],(q*math.cos(a),0,q*math.sin(a)),6,rx=r.uniform(-24,24),rz=r.uniform(-24,24),liso=False)
    m.pedra('f_k5_rocha@5a4a80',(0,-.6,0),(7,2,7),3,2)
def cratera(m,R0,sem,cor):
    rg=np.random.default_rng(sem); f=lambda u,v:(lambda a,q:(q*math.cos(a),R0*.24*math.exp(-((q/R0-1)/.22)**2)*(1+.25*math.sin(5*a+sem)+.15*math.sin(11*a))-(R0*.1 if q<R0*.6 else 0)-.4,q*math.sin(a)))(-2*math.pi*u,R0*(1.75-1.7*v)); m.grelha('f_k5_rocha@'+cor,f,36,14,uvk=(10,4))
@mod
def es_cratera(m): cratera(m,13,2,'8a7ab0')
@mod
def es_rocha(m): [m.pedra('f_k5_rocha@8a7ab0',(x,-.5,z),(a,b,a*.9),i+4,2) for i,(x,z,a,b) in enumerate(((0,0,8,7),(4.5,2,4,3),(-4,2.5,3.4,2)))]
@mod
def es_planeta(m):
    f=lambda u,v:(lambda a,t:(100*math.cos(t)*math.cos(a),100*math.sin(t),100*math.cos(t)*math.sin(a)))(-2*math.pi*u,-math.pi/2+math.pi*v)
    for a,b,c in((0,.18,'d08a5a'),(.18,.3,'e8b07a'),(.3,.44,'c8764a'),(.44,.55,'f0c898'),(.55,.7,'d08a5a'),(.7,.84,'b8643e'),(.84,1,'e8b07a')): m.grelha('f_k5_rocha@'+c,lambda u,v:f(u,a+(b-a)*v),48,4,uvk=(5,.7))
    for r0,r1,c in((130,152,'d8c8e8'),(156,186,'a890d0'),(190,200,'e8d8f0')):
        for s in(1,-1): m.grelha('c_'+c,lambda u,v:(lambda a,q:(q*math.cos(a),q*.28*math.cos(a)+s*.3,q*math.sin(a)))(2*math.pi*u*-s,r1+(r0-r1)*v),72,1)
@mod
def es_portao(m):
    """portão da frota por cima da pista (vão de 28 m)"""
    for s in(-1,1): m.prisma(P5+'8a94a8',[(0,0),(5,0),(3.6,9),(2.2,15),(0,15)],5,(s*15,0,0),ry=0 if s>0 else 180); m.cx('e_37e0ff',(s*14.9,2,2.55),(.35,10,.1)); m.cx('e_37e0ff',(s*14.9,2,-2.55),(.35,10,.1))
    m.cx(P5+'aeb8ca',(0,12.4,0),(33,3.2,5.4),b=.5); m.cx('v_101828',(0,13,2.74),(18,2,.1)); [m.cx('e_ffd23f',(-7.4+i*1.65,13.35,2.82),(1.05,1.3 if i%3 else 1.0,.06)) for i in range(10)]; [m.cx('e_ff4fd0',(x,12.2,z),(.4,.3,.4)) for x in(-10,-5,0,5,10) for z in(-2,2)]
# ------------------------------------------------ Base Mecha
@mod
def me_parede(m):
    """módulo de parede de hangar 24 x 22 m"""
    m.cx(P5+'5a6a84',(0,0,-1),(24,22,1)); 
    for x in(-12,0): m.prisma(P5+'3f4c64',[(-1.1,0),(1.1,0),(.8,20),(-.8,20)],2.2,(x+.0,0,0)); m.cx('e_37e0ff',(x,2,1.12),(.22,14,.06)); m.cx('c_ffc83a',(x,0,1.15),(2.3,1.4,.1)); [m.cx('c_1c2028',(x-1+k*.55,.0,1.21),(.26,1.4,.05),rz=0) for k in range(4)]
    m.cx('v_16202e',(6,13.5,-.45),(9.4,4.6,.3)); [m.cx('m_9aa6ba',(6-4.7+k*2.35,13.5,-.25),(.2,4.6,.2)) for k in range(5)]; m.cx('e_cfeeff',(6,18.3,-.3),(9.4,.25,.3)); m.cx(P5+'3f4c64',(0,20.4,0),(24,1.8,2.6),b=.2)
    m.cx('m_8a96aa',(0,8.6,1.8),(24,.25,3.4)); m.gradeamento('c_ffc83a',24,1.1,(0,8.85,3.4),passo=1.2); [m.tubo('m_6a7488',[(-12,y,.2),(12,y,.2)],q,7) for y,q in((5.6,.28),(6.4,.18),(11.4,.35))]
    m.cx('c_c83a3a',(6,0,.3),(4.2,5.6,1.0),b=.15); m.cx('c_a82a2a',(6,.1,.85),(3.6,5.1,.1)); [m.cx('c_7a1c1c',(6,.6+k*.9,.92),(3.4,.1,.06)) for k in range(5)]
@mod
def me_teto(m):
    """tramo de teto 24 x 60 com treliça e luzes"""
    m.cx(P5+'2c3648',(0,1.6,0),(24,.6,60)); 
    for x in(-10,10):
        m.tubo('m_7a869a',[(x,1.4,-30),(x,1.4,30)],.2,5); m.tubo('m_7a869a',[(x,-.4,-30),(x,-.4,30)],.2,5); P=[(x,1.4 if k%2 else -.4,-30+k*3) for k in range(21)]; m.tubo('m_7a869a',P,.12,4)
    for z in(-24,-12,0,12,24): m.cx('e_eaf6ff',(0,1.1,z),(9,.3,1.3),b=.05); m.cx('m_7a869a',(0,-.5,z+6),(22,.35,.5))
@mod
def me_baia(m):
    """doca de manutenção com andaimes (o mecha fica no meio)"""
    m.torno(P5+'4a566e',[(9,0),(9,.9),(8.4,1.2),(0,1.2)],n=8,liso=False); m.toro('e_ffb43a',(0,1.05,0),8.7,.12,32,5)
    for s in(-1,1):
        for z in(-5,5): m.cx('c_ffc83a',(s*8.6,0,z),(.6,17,.6),b=.08)
        for y in(5,10,15): m.cx('m_7a869a',(s*8.6,y,0),(2.6,.2,11)); m.gradeamento('c_ffc83a',10.6,1,(s*7.5,y+.2,0),90,passo=1.2)
        [m.tubo('c_ffc83a',[(s*8.6,y,-5),(s*8.6,y+5,5)],.12,5) for y in(0,5,10)]; m.tubo('c_23262e',[(s*8,12,0),(s*5.5,9.5,.5),(s*3,10.5,0)],.22,7); m.cx('c_c83a3a',(s*8.6,10.2,3),(1.4,1.6,1.4),b=.1)
    m.cx('m_7a869a',(0,17,0),(18.4,.8,1.4)); m.cx('c_ffc83a',(0,16.2,0),(2.2,1.2,2.2),b=.15); m.tubo('c_23262e',[(0,16.2,0),(0,14.6,0)],.1,5)
@mod
def me_consola(m):
    m.cx(P5+'4a566e',(0,0,0),(7,1.1,2.2),b=.15); m.prisma(P5+'6a7890',[(-1.1,1.1),(1.1,1.1),(-.7,2.1)],7,(0,0,0),ry=90); 
    for i in range(5): m.cx('e_'+('37e0ff','ff5a3a','3affa0','ffd23f','37e0ff')[i],(-2.7+i*1.35,1.5,.42),(1.1,.75,.06),rx=-62)
    for i in range(3): m.cx('v_101828',(-2.4+i*2.4,2.6,-.8),(2.2,1.5,.12),b=.03); m.cx('e_1f8fd0',(-2.4+i*2.4,2.72,-.72),(2.0,1.25,.05)); m.cx('m_7a869a',(-2.4+i*2.4,1.9,-.85),(.15,.8,.15))
    m.cx('c_c83a3a',(0,0,1.9),(.9,.9,.8),b=.15); m.cx('c_c83a3a',(0,.9,2.2),(.9,1.1,.2),b=.08)
@mod
def me_contentor(m):
    c=m.r.choice(['c83a3a','2f6fb8','e8a02a','3f8a5a'])
    m.cx('c_'+c,(0,0,0),(2.5,2.7,6.2)); [m.cx('c_'+c,(s*1.27,.2,-2.9+k*.36),(.08,2.3,.16)) for s in(-1,1) for k in range(17)]; [m.cx('m_9aa6ba',(x,.1,3.13),(.09,2.5,.09)) for x in(-.9,-.3,.3,.9)]; [m.cx('m_6a7488',(x,y,z),(.26,.26,.26)) for x in(-1.2,1.2) for y in(0,2.48) for z in(-3.05,3.05)]; m.cx('c_f4f4f4',(1.33,1.0,0),(.04,.9,2.4))
@mod
def me_reator(m):
    """reator central 26 m"""
    m.torno(P5+'4a566e',[(9,0),(9,2),(7,3.4),(4.4,4.2)],n=16); m.torno('e_4affd8',[(3.2,4.2),(3.6,9),(3.2,14),(3.6,19),(3.2,22)],n=16); m.torno(P5+'4a566e',[(4.4,21.6),(7,23),(8,26),(0,26)],n=16)
    for i in range(8): a=2*math.pi*i/8; m.tubo('m_8a96aa',[(4.6*math.cos(a),4,4.6*math.sin(a)),(5.4*math.cos(a),13,5.4*math.sin(a)),(4.6*math.cos(a),22,4.6*math.sin(a))],.35,6)
    for y in(8,13,18): m.toro(P5+'8a96aa',(0,y,0),5.2,.5,28,7); m.toro('e_ffb43a',(0,y+.6,0),5.2,.12,28,4)
    for i in range(4): a=2*math.pi*i/4+.4; m.tubo('c_c83a3a',[(8*math.cos(a),1.4,8*math.sin(a)),(12*math.cos(a),1.8,12*math.sin(a)),(13*math.cos(a),0,13*math.sin(a))],.7,8)
@mod
def me_missil(m):
    m.cx('m_6a7488',(0,0,0),(3.4,.6,9),b=.1); [m.cx('m_6a7488',(s*1.1,.6,z),(.3,1,.4)) for s in(-1,1) for z in(-2.6,2.6)]; m.torno('c_e8ecf2',[(.75,0),(.9,.6),(.9,6.4),(0,9)],(0,2.1,-4),14,rx=90); m.torno('c_c83a3a',[(.92,5),(.92,5.6)],(0,2.1,-4),14,rx=90); [m.prisma('c_c83a3a',[(0,0),(1.4,-.6),(1.4,.6),(0,2.2)],.12,(0,2.1,-3.6),rx=90,ry=0,rz=k*90) for k in range(0)]
    for k in range(4):
        with m.em((0,2.1,0),rz=45+k*90): m.prisma('c_c83a3a',[(.8,-4),(2,-4.4),(2,-3.2),(.8,-1.8)],.12,rx=90)
# ------------------------------------------------ Dino vs Magma
@mod
def dm_vulcao(m):
    """vulcão 150 m com cratera e rios de lava"""
    fa=np.random.default_rng(4).uniform(0,6.28,9)
    def h(a,q):
        t=q/130; y=118*max(0,1-t)**1.7*1.18; y*=1+.10*math.sin(7*a+fa[0]+3*t)*min(1,t*3)+.06*math.sin(13*a+fa[1])*min(1,t*3); 
        if q<21: y=min(y,72+18*(q/21)**2)
        return y-1
    n=96; cl=lambda a:min(abs((a-c+math.pi)%(2*math.pi)-math.pi) for c in(.5,1.6,2.9,4.4,5.4))
    Q=[130*(1-v)**1.15 for v in np.linspace(0,1,30)]
    V={k:[] for k in('r','b','l')}
    for j in range(29):
        for i in range(n):
            a0,a1=-2*math.pi*i/n,-2*math.pi*(i+1)/n; p=lambda a,q:(q*math.cos(a),h(a,q),q*math.sin(a)); q=[p(a0,Q[j]),p(a0,Q[j+1]),p(a1,Q[j+1]),p(a1,Q[j])]; am=((a0+a1)/2+.25*math.sin(Q[j]/14))%(2*math.pi); k='l' if (cl(am)<.045+2.2/max(8,Q[j]) and Q[j]<112) or Q[j+1]<17 else('b' if Q[j]<52 else 'r'); V[k]+=[q[0],q[1],q[2],q[0],q[2],q[3]]
    [m.tri(t,V[k],UV=[(p[0]/9,p[2]/9) for p in V[k]]) for t,k in(('f_k5_rocha@5a4640','r'),('f_k5_rocha@3a2c2a','b'),('f_lava','l'))]
def ruina(m,w,d,a,sem,cor):
    """prédio destruído: cortado na diagonal, lajes à vista, ferros e entulho"""
    r=random.Random(sem); h=3.2; T='f_k5_reboco@'+cor; ph=r.uniform(0,6)
    corta=lambda x,z:max(1.2,a*h*(.62+.38*math.sin(x*.32+z*.25+ph)))
    for ax,L,o in((0,w,d/2),(1,d,w/2),(0,w,-d/2),(1,d,-w/2)):
        n=int(L/1.6)
        for i in range(n):
            u=-L/2+L*(i+.5)/n; x,z=(u,o) if ax==0 else(o,u); H=corta(x,z); f=0
            while f*h<H:
                y0=f*h; y1=min(H,y0+h); jan=i%2==1
                t=(L/n+.01,0,.32) if ax==0 else(.32,0,L/n+.01)
                def bl(a_,b_):
                    if b_-a_>.05: m.cx(T,(x,a_,z),(t[0],b_-a_,t[2]))
                if jan: bl(y0,min(y1,y0+.9)); bl(y0+2.4,y1); 
                else: bl(y0,y1)
                if jan and y1>y0+2.4 and r.random()<.35 and (i*7+f*5+sem)%9==0: m.cx('e_ff7a30',(x*(1-.03),y0+.9,z*(1-.03)),(t[0]*.9,1.5,t[2]*.3))
                f+=1
    for f in range(1,a+1):   # lajes partidas
        k=5
        for i in range(k):
            for j in range(k):
                x=-w/2+w*(i+.5)/k; z=-d/2+d*(j+.5)/k
                if corta(x,z)>f*h+.4*((i*7+j*3)%4): m.cx('f_betao@a8a09a',(x,f*h-.2,z),(w/k,.22,d/k)); 
                elif r.random()<.25 and corta(x,z)>(f-1)*h+1: [m.tubo('m_7a4a34',[(x+q*.3,f*h-.3,z),(x+q*.3+r.uniform(-.5,.5),f*h+r.uniform(.3,1),z+r.uniform(-.5,.5))],.03,4) for q in(-1,0,1)]
    for i in range(16): e=r.uniform(.6,2); a_=r.uniform(0,6.28); q=r.uniform(.45,.75)*max(w,d); m.pedra(T if i%2 else 'f_betao@a8a09a',(q*math.cos(a_),-.2,q*math.sin(a_)),(e*1.5,e*.8,e*1.2),i,1)
for i,(w,d,a,c) in enumerate(((12,10,6,'c8b8a0'),(10,9,4,'b0b8c0'),(15,11,8,'c89a80'),(9,9,3,'a8b8a0'))): MODELOS['dm_ruina%d'%i]=(lambda w,d,a,c,i:lambda m:ruina(m,w,d,a,i+2,c))(w,d,a,c,i)
@mod
def dm_barricada(m):
    r=m.r
    for j in range(3):
        for i in range(9-j): m.cx('f_areia@d8c49a',(-3.6+i*.86+j*.43,j*.36,r.uniform(-.06,.06)),(.84,.38,.55),r.uniform(-6,6),b=.13)
    for s in(-1,1):
        with m.em((s*4.4,0,.2),25*s): [m.cx('f_k5_tabuas@8a6a4a',(0,.05,0),(.18,2.6,.18),rz=q) for q in(-38,38)]; m.tubo('m_8a8a90',[(-.9,1.9,0),(.9,1.9,0)],.04,4)
    m.cil('f_k5_tabuas@6a4a34',(0,0,-.5),.06,5,6); P=[(0,0),(2.2,-.15),(1.9,.65),(2.2,1.4),(0,1.3)]; m.prisma('c_2f6bea',P,.05,(0,3.5,-.5)); m.prisma('c_ffffff',[(.5,.35),(1.1,.35),(1.1,.95),(.5,.95)],.07,(0,3.5,-.5))
@mod
def dm_escudo(m):
    """gerador de escudo da equipa Dino: pilar com anéis e barreira azul"""
    m.torno(P5+'4a6a9a',[(2.4,0),(2.4,.8),(1.4,1.6),(.9,6),(1.5,7.4)],n=10,liso=False); m.esf('e_4ab8ff',(0,8.4,0),1.25,14,10); [m.toro('m_9ab0d0',(0,8.4,0),1.9,.13,24,5,rx=q,rz=q*.6) for q in(0,60,120)]; [m.toro('e_4ab8ff',(0,y,0),1.3,.08,18,4) for y in(2.6,3.8,5)]
@mod
def dm_ovo(m):
    for i,(x,z,e) in enumerate(((0,0,1),(1.7,.6,.75),(-1.4,1,.65))): m.torno('c_f0e8d0',[(e*.95*math.cos(t)*(1-.18*math.sin(t)),e*1.35+e*1.35*math.sin(t)) for t in np.linspace(-1.57,1.57,12)],(x,0,z),14); [m.esf('c_2f6bea',(x+e*.86*math.cos(a)*math.cos(b),e*1.35+e*1.2*math.sin(b),z+e*.86*math.sin(a)*math.cos(b)),e*.2,7,5) for a,b in((.6,.1),(2,.5),(3.4,-.2),(4.6,.4),(5.6,-.3),(1.4,-.5))]
    [m.tubo('f_k5_tabuas@a8834a',[(2.9*math.cos(a),.1,2.9*math.sin(a)),(2.7*math.cos(a+.5),.5,2.7*math.sin(a+.5)),(2.9*math.cos(a+1),.1,2.9*math.sin(a+1))],.16,5) for a in np.linspace(0,6.28,14)]
@mod
def dm_osso(m):
    """costelas e crânio de dinossauro gigante"""
    c='f_k5_reboco@e8dcc0'
    m.tubo(c,[(0,1+3*math.sin(math.pi*t),-14+26*t) for t in np.linspace(0,1,14)],.7,8)
    for i in range(8):
        z=-9+i*2.3; q=4.2+1.6*math.sin(math.pi*i/7); y=1+3*math.sin(math.pi*(z+14)/26)
        for s in(-1,1): m.tubo(c,[(0,y,z),(s*q*.8,y+1.4,z+.3),(s*q,y-1,z+.7),(s*q*.75,-.6,z+1)],.32,6,raios=[.4,.36,.28,.12])
    m.esf(c,(0,2.4,15),(2.6,2.1,3.4),14,10); m.cx(c,(0,.6,18),(3.2,1.5,3.6),b=.6); [m.esf('c_1a1412',(s*1.7,3.1,16.4),.75,8,6) for s in(-1,1)]; [m.torno(c,[(.22,0),(0,-.9)],(s*1.4,.8,16.6+k*.7),5) for s in(-1,1) for k in range(5)]
@mod
def dm_arvore(m):
    """árvore queimada com brasas"""
    r=m.r; c='f_k5_tabuas@3a2c28'
    def ramo(p,d,l,e,n):
        q=A(p)+A(d)*l; m.tubo(c,[p,(A(p)+q)/2+A([r.uniform(-.2,.2)*l,0,r.uniform(-.2,.2)*l]),q],e,6 if n>1 else 4,raios=[e,e*.8,e*.55])
        if n==0: m.esf('e_ff7a2a',q,e*.9,6,4) if r.random()<.4 else None; return
        for _ in range(r.choice((2,3))): v=A(d)+A([r.uniform(-.8,.8),r.uniform(-.1,.5),r.uniform(-.8,.8)]); ramo(q,v/np.linalg.norm(v),l*r.uniform(.55,.78),e*.55,n-1)
    ramo(A([0,-.3,0]),A([.05,1,0]),3.4,.5,3)
# ------------------------------------------------ Reino do Espectro
PG='f_k5_pedra@5a4a7a'; PE='f_k5_pedra@3a2f56'; OU='m_b08a4a'
def janela_g(m,w,h,c=(0,0,0),cor='e_b45aff'):
    P=[(-w/2,0),(w/2,0),(w/2,h*.62),(w*.32,h*.84),(0,h),(-w*.32,h*.84),(-w/2,h*.62)]; m.prisma('c_1a1230',[(x*1.22,(y-h*.4)*1.1+h*.4) for x,y in P],.35,c); m.prisma(cor,P,.42,c); m.cx('c_1a1230',(c[0],c[1],c[2]+.2),(.12,h*.95,.12)); m.cx('c_1a1230',(c[0],c[1]+h*.45,c[2]+.2),(w,.12,.12))
def torre_g(m,R0,H,c=(0,0,0),n=8,pin=True):
    with m.em(c):
        m.torno(PG,[(R0*1.35,0),(R0*1.35,1.6),(R0*1.1,3),(R0,4),(R0*.94,H*.8),(R0*1.2,H*.86),(R0*1.2,H*.97)],n=n,liso=False); [m.toro(PE,(0,y,0),R0*1.03,R0*.09,n,5) for y in(H*.3,H*.55)]
        for k in range(n): a=2*math.pi*(k+.5)/n; m.cx(PG,(R0*1.12*math.cos(a),H*.97,R0*1.12*math.sin(a)),(R0*.32,R0*.42,R0*.32),ry=-math.degrees(a))
        m.torno('f_k5_tabuas@2a2146',[(R0*1.32,0),(R0*.7,R0*1.7),(R0*.28,R0*3.6),(0,R0*5.2)],(0,H,0),n,liso=False)
        for k in range(0,n,2):
            a=2*math.pi*(k+.5)/n; ap=R0*math.cos(math.pi/n)
            for y in(H*.16,H*.4,H*.64):
                with m.em((ap*.97*math.sin(a),y,ap*.97*math.cos(a)),math.degrees(a)): janela_g(m,R0*.3,R0*.85)
        if pin: m.cil(OU,(0,H+R0*5.1,0),.1,R0*.9,5); m.esf('e_ff5af0',(0,H+R0*6.0,0),R0*.12,8,6)
@mod
def er_castelo(m):
    """castelo do Espectro: 5 torres, nave com rosácea, pontes e o trono no topo (90 m)"""
    torre_g(m,9,58,(0,0,-10),12); [torre_g(m,5.5,38,(x,0,4),10) for x in(-22,22)]; [torre_g(m,4,46,(x,0,-24),8) for x in(-17,17)]; [torre_g(m,3,24,(x,0,22),8) for x in(-9,9)]
    m.cx(PG,(0,0,2),(34,24,22)); m.telhado2('f_k5_tabuas@2a2146',22,34,13,(0,24,2),1,PG,90)
    m.predio(18,21,18,lambda l,L:dict(mat=PG),(0,0,12)); m.telhado2('f_k5_tabuas@2a2146',18,18,13,(0,21,12),.8,PG,90)
    with m.em((0,0,21.2)):
        P=[(-5,0),(5,0),(5,7),(3.2,10.5),(0,12.6),(-3.2,10.5),(-5,7)]; m.prisma(PE,[(x*1.3,y*1.12) for x,y in P],.8); m.prisma('c_140c26',P,1.0); [m.cx(OU,(x,0,.5),(.16,9 if abs(x)>2 else 11,.16)) for x in(-3.6,-2.4,-1.2,0,1.2,2.4,3.6)]; m.torno('e_c86aff',[(0,-.3),(3.6,-.3),(3.6,.3),(0,.3)],(0,17.4,.1),24,rx=90); m.toro(PE,(0,17.4,.35),3.9,.5,24,6,rx=90); [m.cx(PE,(0,17.4-3.6,.45),(.2,7.2,.2),rz=0) if k==0 else m.tubo(PE,[(3.6*math.cos(k*.785),17.4+3.6*math.sin(k*.785),.45),(-3.6*math.cos(k*.785),17.4-3.6*math.sin(k*.785),.45)],.12,4) for k in range(4)]
    for s in(-1,1):
        for z in(-6,2,10):   # arcobotantes
            m.tubo(PG,[(s*17,18,z),(s*22,15,z),(s*25,9,z),(s*26,0,z)],1.0,5); m.cx(PG,(s*26,0,z),(2.6,11,2.6),b=.2); m.torno(PE,[(1.6,0),(0,5)],(s*26,11,z),4,liso=False)
            with m.em((s*17.05,6,z+(4 if z<10 else -4)),90*s): janela_g(m,3,10)
        m.tubo(PE,[(s*16,30,-20),(s*8,36,-16),(0,38,-12)],1.1,6)
@mod
def er_torre1(m): torre_g(m,4,26)
@mod
def er_torre2(m): torre_g(m,2.8,17,n=6)
@mod
def er_arco(m):
    """portal gótico por cima da pista (vão 26 m)"""
    for s in(-1,1): torre_g(m,2.6,17,(s*16,0,0),8)
    f=lambda t,k=0:((13.4+k)*-math.cos(t)*1.0,3+(14+k)*math.sin(t)**.72); T=np.linspace(0,math.pi,25)
    for a,b in zip(T[:-1],T[1:]):
        o0,o1,i0,i1=f(a,3),f(b,3),f(a),f(b)
        for z,q in((1.5,1),(-1.5,-1)): p=[(*i0,z),(*o0,z),(*o1,z),(*i1,z)]; p=p if np.cross(A(p[1])-A(p[0]),A(p[2])-A(p[0]))[2]*q>0 else p[::-1]; m.quad(PG,*p)
        for (u,v),q in(((o0,o1),1),((i0,i1),-1)): p=[(*u,1.5),(*u,-1.5),(*v,-1.5),(*v,1.5)]; n_=np.cross(A(p[1])-A(p[0]),A(p[2])-A(p[0])); fora=A([(u[0]+v[0])/2,(u[1]+v[1])/2-3,0])*q; m.quad(PE if q>0 else PG,*(p if n_@fora>0 else p[::-1]))
    for t in T[2:-2:3]: x,y=f(t,3); m.torno(PE,[(.6,0),(0,3)],(x,y-.2,0),4,liso=False)
    x,y=f(math.pi/2,1.5); m.esf('e_ff5af0',(0,y,1.6),1.1,14,9); [m.prisma(OU,[(0,0),(s*4.6,2.4),(s*3.6,.3),(s*4,-1),(s*2,-.6)],.35,(s*1.2,y,1.7)) for s in(-1,1)]
@mod
def er_ponte(m):
    """módulo de parapeito com gárgulas 12 m"""
    for i in range(5): m.cx(PG,(-4.8+i*2.4,0,0),(1.3,1.9,.9),b=.08); 
    m.cx(PG,(0,0,0),(12,1.1,.8)); m.cx(PE,(-6,0,0),(1.5,3,1.5),b=.1); m.torno(PE,[(1.0,0),(0,2.4)],(-6,3,0),4,liso=False); m.esf('e_c86aff',(-6,5.6,0),.3,8,6)
@mod
def er_corrente(m):
    """corrente gigante presa ao céu 60 m"""
    for i in range(22): m.toro('m_4a3f66',(0,1.8+i*2.7,0),1.15,.34,16,7,rx=90,ry=90*(i%2))
@mod
def er_lapide(m):
    r=m.r
    for i,(x,z) in enumerate(((0,0),(2.2,.7),(-2.1,.4),(1,-2.2),(-1.4,-2.4))):
        with m.em((x,-.1,z),r.uniform(-14,14),r.uniform(-9,5),r.uniform(-8,8)): m.prisma(PG,[(-.6,0),(.6,0),(.6,1.2),(.42,1.6),(0,1.8),(-.42,1.6),(-.6,1.2)],.24); m.prisma('e_b45aff',[(-.05,.6),(.05,.6),(.05,1.4),(-.05,1.4)],.27); m.cx('e_b45aff',(0,1.12,0),(.5,.1,.27)); m.cx('f_k5_terra@4a3a5a',(0,-.05,.9),(1.3,.3,1.7),b=.1)
@mod
def er_cristal(m):
    r=m.r
    for i in range(11): a=r.uniform(0,6.28); q=r.uniform(0,2.4); h=r.uniform(3,11)*(1.25-q/4); w=h*.13; m.torno(('e_a040ff','c_7a4ac8','e_ff5af0')[i%3],[(w*.6,-.6),(w,h*.28),(w*.9,h*.72),(0,h)],(q*math.cos(a),0,q*math.sin(a)),5,rx=r.uniform(-26,26),rz=r.uniform(-26,26),liso=False)
    m.pedra('f_k5_rocha@3a2f56',(0,-.7,0),(7,2.2,7),6,2)
@mod
def er_ilha(m):
    """ilha flutuante com torre em ruínas"""
    m.grelha('f_k5_rocha@4a3d6a',lambda u,v:(lambda a,q:(q*math.cos(a),-22*(1-v)**1.6*(1+.2*math.sin(5*a))+0,q*math.sin(a)))(-2*math.pi*u,14*max(.02,v)**.7*(1+.12*math.sin(3*2*math.pi*u)+.07*math.sin(22*math.pi*u))),40,9,uvk=(10,3)); T=[(lambda a,q:(q*math.cos(a),0,q*math.sin(a)))(-2*math.pi*u,14*(1+.12*math.sin(6*math.pi*u)+.07*math.sin(22*math.pi*u))) for u in np.linspace(0,1,41)]; m.tri('f_k5_terra@5a4a78',[q for i in range(40) for q in((0,.8,0),T[i],T[i+1])]); torre_g(m,3,15,(2,.2,-2),8); m.cx(PG,(-6,.1,4),(5,3,1),20); m.cx(PG,(-8,.1,-3),(1,5,1),10)
@mod
def er_estatua(m):
    """guardião encapuzado de pedra com lanterna (14 m)"""
    m.cx(PE,(0,0,0),(6,2.2,6),b=.3); m.torno(PG,[(2.6,0),(2.1,3),(1.5,6),(1.8,7.6),(1.1,8.8)],(0,2.2,0),14); m.esf(PG,(0,11.4,0),(1.3,1.6,1.4),14,10); m.esf('c_0c0818',(0,11.3,.55),(.9,1.15,1.0),12,8); [m.esf('e_ff5af0',(s*.36,11.4,1.42),.15,7,5) for s in(-1,1)]
    m.tubo(PG,[(-1.5,9.4,0),(-2.6,8,1.2),(-1.6,7,2.4)],.62,8); m.tubo(PG,[(1.5,9.4,0),(2.8,8.2,1),(3,8,2.6)],.62,8); m.tubo(OU,[(3,8.6,2.8),(3,2.4,2.8)],.03,3); m.cx(OU,(3,5.4,2.8),(.9,1.3,.9),b=.1); m.cx('e_c86aff',(3,5.6,2.8),(.95,.9,.6)); m.tubo('m_6a5a8a',[(-1.4,3.4,2.6),(-1.6,13,2.4)],.12,6); m.prisma('m_8a7ab0',[(0,0),(3.4,-.6),(4.4,-2.6),(2.6,-1.3),(0,-1)],.14,(-1.6,13,2.4))
