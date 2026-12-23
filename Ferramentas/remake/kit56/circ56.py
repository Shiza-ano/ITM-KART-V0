"""23/12: PEÇAS DO CIRCUITO que aparecem em todos os mapas (eram cubos e cilindros lisos): pórtico da partida, arco dos setores, candeeiro de rua e placas
de curva. python3 circ56.py   -> kr_cr_*.bytes"""
import sys
from k56 import *
from colegio56 import texto
ACO,ESC='m_b8bec8','m_3a4048'
def trelica(m,mat,a,b,l,passo,r=.07,rt=.04):
    """viga em treliça quadrada de a até b"""
    a,b=A(a,float),A(b,float); d=b-a; L=np.linalg.norm(d); d/=L; u=np.cross(d,[0,0,1.]); u=u if np.linalg.norm(u)>.1 else np.cross(d,[1.,0,0]); u/=np.linalg.norm(u); v=np.cross(d,u); C=[(s*u+t*v)*l/2 for s,t in((1,1),(1,-1),(-1,-1),(-1,1))]
    for c in C: m.tubo(mat,[a+c,b+c],r,6)
    n=max(1,int(round(L/passo)))
    for k in range(4):
        c0,c1=C[k],C[(k+1)%4]
        for i in range(n): p=a+d*L*i/n; q=a+d*L*(i+1)/n; m.tubo(mat,[p+(c0 if i%2 else c1),q+(c1 if i%2 else c0)],rt,4,fecho=False)
@mod
def cr_candeeiro(m):
    """candeeiro de rua com braço curvo para a estrada (+z)"""
    m.cil('f_betao@c8c4bc',(0,-.2,0),.34,.34,12); m.torno(ESC,[(.24,.14),(.24,.3),(.17,.42),(.17,1.25),(.13,1.4)],n=12); m.cx(ACO,(0,.62,.165),(.13,.36,.03),b=.01)
    m.tubo(ESC,[(0,1.3,0),(0,5.4,0),(0,6.1,.12),(0,6.55,.5),(0,6.72,1.0),(0,6.74,1.35)],.075,8,raios=[.115,.085,.075,.065,.06,.055])
    m.tubo(ESC,[(0,5.2,.03),(0,5.75,.42),(0,6.66,.95)],.03,5); m.cx(ESC,(0,6.62,1.75),(.38,.14,1.0),b=.06); m.cx('e_fff0cc',(0,6.585,1.8),(.28,.04,.76)); m.cx(ACO,(0,6.76,1.55),(.16,.07,.3),b=.02)
def placa(m,s):
    """placa de curva: a frente (-z) olha para a pista; s = lado para onde apontam as setas (+x ou -x)"""
    for x in(-1.25,1.25): m.cx('f_betao@a8a49c',(x,-.1,.12),(.5,.24,.7),b=.04); m.cx(ACO,(x,.1,.14),(.09,2.0,.09)); m.tubo(ACO,[(x,.16,.42),(x,1.3,.17)],.03,5)
    m.cx('c_f4f4f0',(0,.62,0),(3.5,1.44,.1),b=.03); m.cx('c_16181c',(0,.69,-.052),(3.36,1.3,.02)); m.cx('m_8a909a',(0,.68,.056),(3.3,1.3,.02)); [m.cx(ACO,(0,y,.09),(3.4,.07,.05)) for y in(.85,1.7)]
    for i in range(3):
        c=(i-1)*1.08; P=[(-.44,.0),(-.04,.0),(.42,.56),(-.04,1.12),(-.44,1.12),(.02,.56)]; Q=[(c+s*x,.78+y) for x,y in P]; T=[(0,1,2),(0,2,5),(5,2,3),(5,3,4)]
        V=[]
        for t in T:
            q=[(Q[k][0],Q[k][1],-.068) for k in t]; n=np.cross(A(q[1])-A(q[0]),A(q[2])-A(q[0])); V+=q if n[2]<0 else [q[0],q[2],q[1]]
        m.tri('e_ffcf1a' if i==1 else 'c_ffcf1a',V)
@mod
def cr_placa_d(m): placa(m,1)
@mod
def cr_placa_e(m): placa(m,-1)
@mod
def cr_partida(m):
    """pórtico da partida: 2 torres em treliça a ±9 m, faixa azul com friso dourado, semáforos e projetores"""
    AZ='c_16327e'; OU='m_f2b83a'
    for x in(-9,9):
        m.cx('f_betao@b8b4ac',(x,-.3,0),(2.8,.75,2.8),b=.12); m.cx(AZ,(x,.45,0),(2.1,.5,2.1),b=.1); trelica(m,ACO,(x,.9,0),(x,8.7,0),1.35,1.3,.085,.045)
        for k in range(8):
            y=1.1+k*.92; [m.cx('c_f4f4f0' if (k+j)%2 else 'c_16181c',(x+(j-.5)*.62,y,s*.72),(.62,.92,.05)) for j in(0,1) for s in(-1,1)]
        m.cx(OU,(x,8.45,0),(1.9,.22,1.9),b=.05); s_=1 if x>0 else -1; m.tubo('c_c81e2e',[(x+s_*.95,11.9,0),(x+s_*.95,14.4,0)],.05,6); m.grelha('c_ffc81e' if x>0 else 'c_e8283a',lambda u,v:(x+s_*(.95+1.7*u),14.3-1.0*v,.14*math.sin(u*7)*u),8,3); m.grelha('c_ffc81e' if x>0 else 'c_e8283a',lambda u,v:(x+s_*(.95+1.7*(1-u)),14.3-1.0*v,.14*math.sin((1-u)*7)*(1-u)-.01),8,3)
    trelica(m,ACO,(-10.2,8.95,0),(10.2,8.95,0),.9,1.1,.07,.04); m.cx(AZ,(0,9.25,0),(21,2.55,1.5),b=.12); m.cx(OU,(0,11.72,0),(21.5,.24,1.75),b=.06); m.cx(OU,(0,9.05,0),(21.5,.22,1.75),b=.06)
    for s in(-1,1):
        for lado in(-1,1):
            for i in range(9):
                for j in range(3): m.cx('c_f4f4f0' if (i+j)%2 else 'c_16181c',(lado*(4.75+i*.58),9.5+j*.62,s*.755),(.58,.62,.03))
        [m.cx('e_40d0ff',(0,y,s*.77),(20.6,.07,.04)) for y in(9.32,11.6)]
    for x in(-6.4,-2.2,2.2,6.4): m.cil(ESC,(x,8.42,-.75),.26,.42,12,rx=-115,r2=.2); m.cil('e_fff4d8',(x,8.4,-.79),.2,.03,12,rx=65)
@mod
def cr_setor(m):
    """arco de setor (escala-se em x à largura da pista): 20 m de vão, 7,4 m de altura, fita de luz e pés em betão"""
    f=lambda t,k=0:(-(10-k)*math.cos(t),(7.4-k)*max(0,math.sin(t))**.72); T=np.linspace(0,math.pi,25)
    for z in(-.42,.42): m.tubo(ACO,[(*f(t),z) for t in T],.1,7); m.tubo(ACO,[(*f(t,.62),z) for t in T],.07,6)
    for i in range(24): a,b=T[i],T[i+1]; m.tubo(ACO,[(*f(a),-.42),(*f(b,.62),-.42)],.035,4,fecho=False); m.tubo(ACO,[(*f(a),.42),(*f(b,.62),.42)],.035,4,fecho=False); m.tubo(ACO,[(*f(a),-.42),(*f(a),.42)],.035,4,fecho=False)
    for z in(-.56,.56): m.tubo('e_40d8ff',[(*f(t,.3),z) for t in T],.075,6)
    for x in(-9.7,9.7): m.cx('f_betao@b8b4ac',(x,-.4,0),(1.7,1.0,1.8),b=.12); m.cx('c_16327e',(x,.6,0),(1.2,.5,1.35),b=.08)
    m.cx('c_16327e',(0,6.35,0),(5.6,1.5,1.16),b=.16); [m.cx('m_f2b83a',(0,y,0),(5.75,.12,1.26),b=.03) for y in(6.3,7.8)]
    texto(m,'c_ffffff','SETOR',(0,6.72,.6),.78,.05)
    with m.em((0,0,0),180): texto(m,'c_ffffff','SETOR',(0,6.72,.6),.78,.05)
if __name__=='__main__': fazer(sys.argv[1:] or ['cr_'])
