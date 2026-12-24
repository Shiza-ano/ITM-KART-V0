"""24/12: peças do acampamento de guerra do Team Dino (o lado verde do Dino contra Magma tinha relva vazia). python3 ba56.py -> kr_ba_*.bytes"""
import sys
from k56 import *
MA,ME,PA='f_k5_tabuas@8a6a4a','f_k5_tabuas@5e442e','f_k5_terra@7a5c3c'
@mod
def ba_tenda(m):
    """tenda de campanha azul com abas abertas e caixotes"""
    P=[(-2.6,0),(-2.3,1.5),(0,3.1),(2.3,1.5),(2.6,0)]
    for (x0,y0),(x1,y1) in zip(P,P[1:]):
        for k in range(4):
            z0,z1=-3+k*1.5,-1.5+k*1.5; c='c_2f5fb8' if k%2 else 'c_3a72d2'; m.quad(c,(x0,y0,z1),(x0,y0,z0),(x1,y1,z0),(x1,y1,z1)); m.quad('c_24488c',(x0*.985,y0-.03,z0),(x0*.985,y0-.03,z1),(x1*.985,y1-.03,z1),(x1*.985,y1-.03,z0))
    m.tri('c_2f5fb8',[(-2.6,0,-3),(-2.3,1.5,-3),(0,3.1,-3),(-2.6,0,-3),(0,3.1,-3),(2.3,1.5,-3),(-2.6,0,-3),(2.3,1.5,-3),(2.6,0,-3)][::1]); m.tri('c_24488c',[(2.6,0,-2.98),(2.3,1.5,-2.98),(0,3.1,-2.98),(2.6,0,-2.98),(0,3.1,-2.98),(-2.3,1.5,-2.98),(2.6,0,-2.98),(-2.3,1.5,-2.98),(-2.6,0,-2.98)])
    for s in(-1,1): m.tri('c_3a72d2',[(s*2.6,0,3),(s*2.3,1.5,3),(s*1.2,2.27,3)][::s]); m.tri('c_24488c',[(s*2.6,0,2.98),(s*2.3,1.5,2.98),(s*1.2,2.27,2.98)][::-s])
    m.tubo(ME,[(0,0,3.02),(0,3.7,3.02)],.07,6); m.tubo(ME,[(0,3.1,-3.1),(0,3.1,3.1)],.06,6); m.prisma('c_ffc81e',[(0,0),(1.3,.12),(1.1,.4),(1.3,.72),(0,.7)],.04,(0,3.0+.05,3.05))
    for s in(-1,1): [m.tubo('c_d8ccb0',[(s*2.3,1.5,z),(s*3.7,0,z)],.02,3) for z in(-2.8,0,2.8)]
    m.cx(MA,(-1.3,0,1.6),(.9,.8,.9),12,b=.03); m.cx(ME,(1.4,0,.6),(1.1,.7,.8),-20,b=.03); m.cx(MA,(1.4,.7,.6),(.6,.5,.6),15,b=.03); m.cx('c_8a6a4a',(0,.02,-1),(1.1,.25,2.1),b=.08); m.cx('c_e8e0cc',(0,.27,-1.8),(.7,.14,.4),b=.05)
@mod
def ba_estacas(m):
    """barreira de estacas afiadas viradas para a pista"""
    r=m.r; m.tubo(ME,[(-3.4,.7,0),(3.4,.75,0)],.12,7)
    for i in range(9): x=-3.2+i*.8+r.uniform(-.1,.1); s=1 if i%2 else -1; h=r.uniform(1.9,2.4); m.tubo(MA,[(x,-.1,-s*.75),(x+.05,h*.8,s*.55),(x+.06,h,s*.78)],.12,7,raios=[.13,.12,.01]); m.toro('c_c8b48a',(x+.02,.72,0),.17,.035,8,5,rx=90,rz=30*s)
    for i in range(4): m.pedra(PA,(-3+i*2,-.15,r.uniform(-.5,.5)),(1.3,.5,1.1),i,1)
@mod
def ba_cratera(m):
    """cratera de explosão com terra levantada, pedras e brasas"""
    r=m.r; n=26; f=lambda a:1+.13*math.sin(a*3+1)+.08*math.sin(a*7)
    H=[(0,-.0),(.8,.03),(1.7,.12),(2.4,.62),(2.9,.72),(3.6,.36),(4.6,-.08)]; m.grelha('f_k5_terra@4a3626',lambda u,v:(lambda a,q,h:(q*f(a)*math.cos(a),h*(1+.35*math.sin(a*5)),q*f(a)*math.sin(a)))(-2*math.pi*u,float(np.interp(v*6,range(7),[p[0] for p in H])),float(np.interp(v*6,range(7),[p[1] for p in H]))),n,12)
    for i in range(16): a=r.uniform(0,6.28); q=r.uniform(2.2,4.8); e=r.uniform(.25,.75); m.pedra('f_k5_rocha@5a4a3e',(q*math.cos(a),.1,q*math.sin(a)),(e*1.3,e*.9,e),i,1)
    for i in range(7): a=r.uniform(0,6.28); q=r.uniform(.2,1.4); m.pedra('e_ff6a1e' if i%2 else 'c_1c1612',(q*math.cos(a),.02,q*math.sin(a)),(.35,.2,.3),i,1)
@mod
def ba_torre(m):
    """torre de vigia de madeira com telhado de colmo e escada"""
    H=5.2
    for sx in(-1,1):
        for sz in(-1,1): m.tubo(ME,[(sx*1.6,-.2,sz*1.6),(sx*1.2,H+2.2,sz*1.2)],.13,7)
    for k,(y0,y1) in enumerate(((.4,2.6),(2.6,4.9))):
        w=lambda y:1.6-.4*y/(H+2.2)
        for a in range(4):
            with m.em((0,0,0),90*a): m.tubo(MA,[(-w(y0),y0,w(y0)),(w(y1),y1,w(y1))],.07,5); m.tubo(MA,[(w(y0),y0,w(y0)),(-w(y1),y1,w(y1))],.07,5)
    [m.cx(MA,(-1.5+i*.5,H-.1,0),(.46,.12,3.5)) for i in range(7)]
    for a in range(4):
        with m.em((0,0,0),90*a): m.cx(MA,(0,H+.75,1.6),(3.4,.14,.1)); [m.cx(ME if i%2 else MA,(-1.35+i*.54,H,1.6),(.44,.72,.07)) for i in range(6)]
    m.torno('c_c8a45a',[(2.6,H+2.0),(2.5,H+2.15),(1.2,H+3.2),(.1,H+3.9),(0,H+3.95)],n=10,liso=False); m.torno('c_8a6a34',[(0,H+2.3),(2.6,H+2.0)],n=10,liso=False)
    [m.tubo(MA,[(x,0,2.5),(x,H+.2,1.75)],.05,5) for x in(-.35,.35)]; [m.tubo(MA,[(-.35,.35+i*.42,2.45-i*.057),(.35,.35+i*.42,2.45-i*.057)],.035,4) for i in range(12)]
    m.tubo(ME,[(0,H+3.8,0),(0,H+5.4,0)],.05,5); m.prisma('c_2f6bea',[(0,0),(1.7,.1),(1.4,.45),(1.7,.9),(0,.85)],.05,(0,H+4.4,0)); m.torno('c_b88a3a',[(.0,0),(.16,.02),(.2,.3),(.05,.4)],(1,H+1.4,1),8); m.esf('e_ffc060',(1,H+1.55,1),.13,8,6)
@mod
def ba_fogueira(m):
    """fogueira do acampamento com troncos à volta e caldeirão"""
    r=m.r; [m.pedra('f_k5_rocha@6a6058',(1.05*math.cos(i*.7),-.05,1.05*math.sin(i*.7)),(.5,.4,.45),i,1) for i in range(9)]
    for i in range(6): a=i*1.05; m.tubo('c_3a2418',[(.75*math.cos(a),.05,.75*math.sin(a)),(.08*math.cos(a),.75,.08*math.sin(a))],.09,6)
    m.pedra('e_ff8a2a',(0,.02,0),(.9,.3,.9),2,1)
    for s in(-1,1): m.tubo(ME,[(s*1.5,0,-.3),(s*1.4,2.1,0)],.06,5); m.tubo(ME,[(s*1.5,0,.3),(s*1.4,2.1,0)],.06,5)
    m.tubo(ME,[(-1.7,2.05,0),(1.7,2.05,0)],.06,5); m.tubo('c_1c1c20',[(0,2.05,0),(0,1.5,0)],.02,4); m.torno('m_2a2c30',[(0,.75),(.34,.82),(.48,1.1),(.42,1.42),(.5,1.48),(.4,1.48),(.38,1.35)],n=14)
    for a in(20,140,260): m.cil('f_k5_tabuas@6a4a30',(2.6*math.cos(math.radians(a)),.28,2.6*math.sin(math.radians(a))),.28,1.9,9,ry=-a,rx=90); 
@mod
def ba_carroca(m):
    """carroça de mantimentos"""
    m.cx(MA,(0,.85,0),(1.9,.12,3.4)); [m.cx(ME,(s*.95,.95,0),(.08,.6,3.4)) for s in(-1,1)]; m.cx(ME,(0,.95,-1.7),(1.9,.6,.08))
    for s in(-1,1):
        for z in(-1.0,1.1): m.toro(ME,(s*1.12,.72,z),.64,.07,20,6,rz=90); [m.tubo(MA,[(s*1.12,.72,z),(s*1.12,.72+.62*math.cos(a),z+.62*math.sin(a))],.035,4) for a in np.arange(0,6.2,.785)]; m.cil('m_4a4a50',(s*1.12-.1,.72,z),.12,.2,8,rz=-90)
    [m.tubo(ME,[(s*.5,.85,1.6),(s*.45,.5,3.8)],.06,5) for s in(-1,1)]; r=m.r
    for i in range(6): m.esf(('c_d8c49a','c_c8b080')[i%2],(r.uniform(-.55,.55),1.2+.28*(i//4),-1.2+i%4*.75),(.42,.32,.5),10,7)
    m.cil(MA,(.35,.97,1.15),.36,.85,12); m.toro('m_6a6a70',(.35,1.2,1.15),.37,.025,14,4,rx=0)
if __name__=='__main__': fazer(sys.argv[1:] or ['ba_'])
