"""23/12: DESTROÇOS para os mapas de destruição (não são só prédios): carros e camiões queimados, muros partidos, montes de entulho, vigas, postes e semáforos
caídos, placas dobradas, vedação amassada, bidões, lajes da estrada levantadas, autocarro tombado, sofá e coisas de casa na rua."""
import sys
from k56 import *
FER=['6a3a22','7a4a2c','4a2e22','5a5048']; BET=['8a8680','78746e','9a958c','6a6660']
def carro(m,nome,tinta,x=0,y=0,z=0,ry=0,rx=0,rz=0,e=2.05,am=.0):
    b=open(PASTA+'/'+nome+'.bytes','rb').read(); nv,ns=struct.unpack('<ii',b[4:12]); V=np.frombuffer(b,dtype=[('f','<f4',8),('c','u1',4)],count=nv,offset=12)['f'][:,:3].astype(float).copy(); o=12+nv*36
    q=V*e; r=np.random.default_rng(len(nome)*7+int(abs(ry))); h=q[:,1].max(); alto=np.clip((q[:,1]-.35*h)/(h*.65),0,1); q[:,1]-=alto*am*h; q+=np.stack([np.sin(q[:,2]*2.3+1)*.06*alto,np.sin(q[:,0]*3+q[:,2]*1.9)*.05*alto,np.cos(q[:,0]*2.1)*.05*alto],1)
    with m.em((x,y,z),ry,rx,rz):
        for _ in range(ns):
            l=struct.unpack_from('<i',b,o)[0]; nm=b[o+4:o+4+l].decode(); o+=4+l; k=struct.unpack_from('<i',b,o)[0]; I=np.frombuffer(b,'<i4',k,o+4).reshape(-1,3); o+=4+4*k
            if nm.startswith('p_'): mt=['c_'+tinta,'c_'+FER[0],'c_2a2624']
            elif nm=='c_606060': mt=['c_1e1c1c','c_2a2624']
            elif nm=='c_ffffff' or nm.startswith('w_'): mt=['c_'+FER[1],'c_3a3634']
            else: mt=['c_1a1a1c']
            T=q[I]; c=T.mean(1); s=((np.sin(c[:,0]*3.1+c[:,2]*2.3)+np.sin(c[:,1]*5+c[:,2]*4.1))*.7+1.2).astype(int)%len(mt)
            for a in range(len(mt)):
                if (s==a).any(): m.tri(mt[a],T[s==a])
def ferros(m,x,y,z,n,l=.8):
    for i in range(n): a=m.r.uniform(-.5,.5); m.tubo('c_5a3424',[(x+(i-n/2)*.16,y,z),(x+(i-n/2)*.16+a*.2,y+l*.6,z+a*.2),(x+(i-n/2)*.16+a*.6,y+l*m.r.uniform(.8,1.1),z+a*.5)],.018,4)
def monte(m,R,h,n,s0=0,tij=.35):
    r=m.r
    for i in range(n):
        a=i*2.4; q=R*math.sqrt((i+.3)/n); y=h*(1-(q/R)**1.4)*.75; t=r.uniform(.28,.8)*(1.15-q/R*.5); k=r.random()
        if k<tij: m.cx('f_k5_tijolo@'+r.choice(['b86a50','9a5a48','c07a60']),(math.cos(a)*q,y,math.sin(a)*q),(t*1.1,t*.5,t*.6),ry=r.uniform(0,360),rx=r.uniform(-35,35),rz=r.uniform(-35,35),b=.03)
        elif k<.75: m.pedra('c_'+r.choice(BET),(math.cos(a)*q,y+t*.25,math.sin(a)*q),(t*1.2,t*.75,t),i+s0,1)
        else: m.cx('c_'+r.choice(BET),(math.cos(a)*q,y,math.sin(a)*q),(t*1.7,t*.28,t*1.1),ry=r.uniform(0,360),rx=r.uniform(-30,30),rz=r.uniform(-30,30),b=.03)
def muro_(m,L,H,mat,esp=.32,sem=0,reb=None):
    r=random.Random(sem); n=int(L/.55); P=[(-L/2,0)]; hs=[H*max(.18,min(1,.55+.45*math.sin(i*.55+sem)+r.uniform(-.2,.2))) for i in range(n+1)]
    for i in range(n+1): x=-L/2+L*i/n; P.append((x,hs[i])); P.append((min(L/2,x+L/n*.5),hs[i]-r.uniform(.05,.4)))
    P.append((L/2,0)); m.prisma(mat,P,esp,(0,0,0)); 
    if reb: Q=[(x,min(y,max(0,y*.86-.12))) for x,y in P]; m.prisma(reb,Q,esp+.06,(0,0,0))
@mod
def de_carro0(m): carro(m,'kc_sedan','8a3a2c',am=.12,rz=2,rx=-2); monte(m,1.6,.25,9,3)
@mod
def de_carro1(m): carro(m,'kc_suv','4a5a5e',ry=12,rz=176,y=1.95,am=.08); monte(m,1.9,.3,10,5)
@mod
def de_carro2(m): carro(m,'kc_taxi','a8862c',rz=-32,y=.55,am=.06); m.cx('c_787470',(1.0,0,0),(1.2,.9,1.6),ry=14,rz=12,b=.05); monte(m,1.8,.35,12,7)
@mod
def de_carrinha(m): carro(m,'kc_van','5a4a6a',am=.18,rx=4,e=2.3); carro(m,'kc_hatchbackSports','3a4a3a',x=2.3,z=.7,ry=68,rx=-14,y=.35,am=.1); monte(m,2.4,.3,14,9)
@mod
def de_camiao(m): carro(m,'kc_garbageTruck','6a6a5a',rz=84,y=1.35,e=3.0,am=.05); monte(m,3,.6,26,11); [m.cx('c_'+m.r.choice(['3a5a7a','7a6a4a','8a3a3a']),(m.r.uniform(-3,3),0,m.r.uniform(-3,3)),(.6,.45,.5),ry=m.r.uniform(0,360),rz=20,b=.04) for _ in range(6)]
@mod
def de_autocarro(m):
    """autocarro tombado de lado, sem vidros e com o tejadilho à mostra"""
    with m.em((0,1.35,0),0,0,82):
        W,H,L=2.5,2.9,9.6
        m.cx('c_9a3a30',(0,-1.45+.35,0),(W,1.05,L),b=.12); m.cx('c_c8b8a0',(0,-1.45+2.5,0),(W,.4,L),b=.12); [m.cx('c_9a3a30',(s*(W/2-.05),-.1,-L/2+.25+i*1.55),(.1,1.2,.16)) for s in(-1,1) for i in range(7)]; m.cx('c_2a2624',(0,-1.25,0),(W-.2,.2,L-.2))
        [m.cx('c_4a3a5a',(s*.65,-.05,-3.6+i*1.2),(.85,.75,.14),rx=-8,b=.04) for s in(-1,1) for i in range(7) if m.r.random()<.75]
        for z in(-3,3): [m.cil('c_1a1a1c',(s*(W/2-.18),-1.1,z),.5,.3,14,rz=90) for s in(-1,1)]
    monte(m,4.2,.5,34,13)
@mod
def de_entulho0(m): monte(m,2.2,1.3,46,1); ferros(m,.2,.7,0,5,1.1)
@mod
def de_entulho1(m): monte(m,3.4,2.0,80,2,.2); ferros(m,-.6,1.2,.3,6,1.3); m.cx('c_7a7670',(1.2,.9,.4),(3.0,.22,1.6),rz=-28,ry=30,b=.03); m.tubo('m_8a5038',[(-1.6,.5,-1),(.6,1.6,.4),(1.9,2.3,1.2)],.09,6)
@mod
def de_entulho2(m): monte(m,1.4,.6,22,3,.6)
@mod
def de_muro0(m): muro_(m,6,2.8,'f_k5_tijolo@b06a54',.32,3,'f_k5_reboco@b8b0a0'); m.r.seed(4); [m.cx('f_k5_tijolo@b06a54',(m.r.uniform(-3,3),0,m.r.uniform(.4,1.6)),(.5,.24,.3),ry=m.r.uniform(0,360),b=.02) for _ in range(14)]
@mod
def de_muro1(m):
    muro_(m,5,3.4,'c_8a8680',.4,8); ferros(m,-1.2,2.4,0,6,.9); ferros(m,1.5,1.4,0,5,1.); m.cx('c_7a7670',(.8,0,1.3),(2.2,.35,1.5),ry=20,rx=12,b=.04); monte(m,1.6,.3,12,15)
@mod
def de_laje(m):   # placas do chão levantadas
    for x,z,ry,rx,t in((-1.1,0,8,-22,2.1),(.9,.5,-14,17,1.9),(.1,-1.5,30,-12,1.6)): m.cx('f_rk_asfalto',(x,.05,z),(t,.32,t*.9),ry=ry,rx=rx,b=.04)
    monte(m,1.9,.25,16,17,.1)
@mod
def de_poste(m): m.cil('m_5a5e66',(0,0,0),.16,.5,8); m.tubo('m_5a5e66',[(0,.4,0),(.25,1.0,0),(1.4,1.25,.1),(4.6,.28,.5),(5.4,.22,.9)],.075,7); m.cx('c_2a2c30',(5.6,.12,1.05),(.8,.16,.32),ry=25,b=.03); m.tubo('c_1a1a1c',[(.1,.9,0),(.9,.4,.6),(2.2,.05,1.2),(3.4,.04,.9)],.02,4); m.pedra('c_8a8680',(-.2,.1,.2),(.8,.35,.7),4,1)
@mod
def de_semaforo(m):
    m.tubo('m_4a4e56',[(0,0,0),(.05,2.1,0),(.5,3.0,0),(1.5,3.3,.1)],.085,7); m.tubo('c_1a1a1c',[(1.5,3.3,.1),(1.35,2.6,.1)],.02,4)
    with m.em((1.55,1.75,.1),10,0,24): m.cx('c_1c1e22',(0,0,0),(.36,.98,.3),b=.04); [m.esf(c,(0,.2+i*.29,.15),(.11,.11,.05),10,5) for i,c in enumerate(('c_2a6a3a','c_7a6020','e_ff3a2a'))]
    monte(m,.9,.15,7,19)
@mod
def de_placa(m): m.tubo('m_8a9098',[(0,0,0),(.05,1.0,.02),(.5,1.75,.15),(.8,2.1,.19)],.05,6); m.cx('c_2a5a9a',(.75,1.7,.2),(1.3,.8,.05),rz=-42,ry=14,b=.02); m.cx('c_e8e8e8',(.75,1.98,.235),(.9,.09,.02),rz=-42,ry=14); m.cx('c_e8e8e8',(.88,2.1,.235),(.6,.08,.02),rz=-42,ry=14)
@mod
def de_viga(m): [ (m.cx('c_'+FER[i%4],(x,y,z),(l,.07,.3),ry=ry,rz=rz),m.cx('c_'+FER[i%4],(x,y+.27,z),(l,.07,.3),ry=ry,rz=rz),m.cx('c_'+FER[(i+1)%4],(x,y+.04,z),(l,.27,.05),ry=ry,rz=rz)) for i,(x,y,z,l,ry,rz) in enumerate(((0,.05,0,5.2,12,3),(.4,.5,.3,4.2,-38,8),(-.6,.2,-.7,3.4,64,-6)))]; monte(m,1.3,.25,10,21)
@mod
def de_bidao(m):
    for i,(x,z,rz) in enumerate(((0,0,0),(.75,.2,0),(1.7,-.3,88))): c=['7a3a24','3a5a4a','8a6a2a'][i]; y=.31 if rz else 0; [m.torno('c_'+c,[(0,0),(.29,0),(.30,.05),(.285,.3),(.30,.32),(.285,.34),(.285,.6),(.30,.62),(.285,.64),(.30,.86),(.27,.88),(.25,.80 if not rz else .88),(0,.80 if not rz else .88)],(x,y,z),12,rz=rz)]
    m.cil('c_1a1614',(1.6,.0,.5),.7,.02,12); m.cx('c_6a5038',(-.7,0,.4),(1.0,.12,.9),ry=20,b=.02)
@mod
def de_vedacao(m):
    for i in range(6): x=-3+i*1.2; m.tubo('m_7a8088',[(x,0,0),(x+.05*i,1.0,.1*i),(x+.12*i,1.75-.16*i,.25*i)],.035,5)
    for h in(.35,.8,1.25): m.tubo('m_9aa0a8',[(-3+i*1.2+.07*i,h*(1-.07*i),.15*i*h) for i in range(6)],.016,4)
    for k in range(17): t=k/17*5; x=-3+t*1.2+.06*t; m.tubo('m_9aa0a8',[(x,.1,.03*t),(x+.25,1.45*(1-.08*t),.2*t)],.009,3); m.tubo('m_9aa0a8',[(x+.25,.1,.03*t),(x,1.45*(1-.08*t),.2*t)],.009,3)
@mod
def de_casa(m):   # coisas de casa espalhadas: sofá, frigorífico tombado, televisão, cadeira, boneco
    with m.em((0,0,0),18,0,-7): m.cx('c_6a4a5a',(0,.12,0),(1.9,.34,.85),b=.08); m.cx('c_6a4a5a',(0,.4,-.34),(1.9,.55,.22),b=.08); [m.cx('c_6a4a5a',(s*.9,.12,0),(.2,.6,.85),b=.07) for s in(-1,1)]; m.cx('c_8a6a7a',(-.4,.46,.05),(.8,.16,.62),b=.06)
    m.cx('c_c8ccc8',(2.0,0,.5),(1.7,.68,.7),ry=-32,b=.06); m.cx('c_4a4e50',(2.0,.69,.5),(.04,.02,.6),ry=-32); m.cx('c_1c1c20',(-1.7,0,.7),(.95,.6,.09),ry=30,rx=-24,b=.02); m.cx('v_2a3a4a',(-1.71,.05,.76),(.85,.5,.02),ry=30,rx=-24)
    m.cx('c_8a5a30',(.7,.0,1.3),(.45,.07,.45),rz=60,b=.02); [m.cx('c_8a5a30',(.7+x*.2,.1,1.3+z*.2),(.05,.5,.05),rz=60) for x in(-1,1) for z in(-1,1)]; monte(m,1.6,.12,9,23)
@mod
def de_tronco(m): m.tubo('c_241c18',[(0,-.3,0),(.1,1.1,.05),(.0,2.2,.1),(.35,3.6,.0),(.3,4.6,.2)],.26,7,raios=[.34,.24,.2,.13,.04]); [m.tubo('c_241c18',[(.05,a,.05),(math.cos(b)*l*.5,a+l*.45,math.sin(b)*l*.5),(math.cos(b)*l,a+l*.6,math.sin(b)*l)],.08,5,raios=[.1,.06,.02]) for a,b,l in((1.5,.4,1.2),(2.1,2.6,1.4),(2.7,4.4,1.1),(3.2,1.2,.9),(3.6,3.4,.8))]; m.tubo('c_2a201a',[(.8,.16,.6),(2.6,.22,1.4),(3.8,.12,1.3)],.16,6,raios=[.17,.13,.05])
if __name__=='__main__': fazer(sys.argv[1:] or ['de_'])
