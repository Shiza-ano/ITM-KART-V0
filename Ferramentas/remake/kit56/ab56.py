"""Peças dos A-B: aros de túnel (6,4 m de comprido, meia-largura 14, altura ~13; a pista passa por dentro ao longo de z)."""
from k56 import *
L=6.6
def _aro(m,mat,f,n=22,ext=True):
    """casca: f(t) -> (x,y), t 0..1 da esquerda para a direita; normal para dentro"""
    P=[f(i/n) for i in range(n+1)]
    for i in range(n): a,b=P[i],P[i+1]; m.quad(mat,(a[0],a[1],-L/2),(b[0],b[1],-L/2),(b[0],b[1],L/2),(a[0],a[1],L/2)); 
def dentro(m,mat,f,n=22):
    P=[f(i/n) for i in range(n+1)]
    for i in range(n): a,b=P[i],P[i+1]; m.quad(mat,(a[0],a[1],L/2),(b[0],b[1],L/2),(b[0],b[1],-L/2),(a[0],a[1],-L/2)); q=1.09; m.quad(mat,(a[0]*q,a[1]*q,-L/2),(b[0]*q,b[1]*q,-L/2),(b[0]*q,b[1]*q,L/2),(a[0]*q,a[1]*q,L/2))
@mod
def er_nave(m):
    """tramo da nave da catedral do Espectro: arco quebrado, vitrais acesos e lustre de velas"""
    S='f_k5_pedra@5a4c80'; ogiva=lambda t:(-14+28*t,7+9.5*(1-abs(2*t-1)**1.7)) ; dentro(m,S,ogiva,18)
    for s in(-1,1):
        with m.em((s*14,-2,0),-90*s): m.parede(S,L,9,[(1.5,3.4,3.6,5.0,'v')],.6,'c_2a2244',vidro='e_c04aff',barras=(2,2),moldura='f_k5_pedra@3a2f5c'); 
        m.quad(S,*[(s*15.2,y,z) for y,z in(((-2,L/2),(-2,-L/2),(8,-L/2),(8,L/2)) if s>0 else ((-2,-L/2),(-2,L/2),(8,L/2),(8,-L/2)))])
        m.torno('f_k5_pedra@7466a8',[(.9,-2),(.9,-.6),(.62,-.2),(.62,6),(.95,6.8),(.95,7.4)],(s*13.2,0,-L/2+.4),10); m.cx('e_ff6af0',(s*12.9,4.2,-L/2+1.3),(.22,.5,.22)); m.cx('m_2a2438',(s*13.1,3.9,-L/2+1.1),(.6,.2,.5))
    m.tubo('f_k5_pedra@7466a8',[(x,y-.15,-L/2+.4) for x,y in(ogiva(i/18) for i in range(19))],.42,6); m.tubo('f_k5_pedra@7466a8',[(0,16.2,-L/2),(0,16.2,L/2)],.3,6)
@mod
def er_gruta(m):
    """gruta de cristais roxos"""
    r=np.random.default_rng(4); R_='f_k5_rocha@54467c'; q=1+r.uniform(-.09,.09,19); q[0]=q[-1]=1; f=lambda t:(lambda a,k:(-math.cos(a)*15.4*k,-2.5+15.2*math.sin(a)**.8*k))(math.pi*t,q[int(round(t*18))]); dentro(m,R_,f,18)
    for i in range(13):
        t=r.uniform(.04,.96); t=round(t*18)/18; x,y=f(t); s=r.uniform(1.0,2.8) if abs(x)>12 else r.uniform(.6,1.5); d=A([-x,4-y,r.uniform(-3,3)]); d/=np.linalg.norm(d); c=('e_b04aff','e_e08aff','e_6a7aff')[i%3]; z=r.uniform(-L/2,L/2); m.tubo(c,[(x-d[0]*.4,y-d[1]*.4,z),(x+d[0]*s*.7,y+d[1]*s*.7,z+d[2]*s*.7),(x+d[0]*s,y+d[1]*s,z+d[2]*s)],.3,6,raios=[.24*s,.2*s,.02])
    for s in(-1,1): m.pedra(R_,(s*14.6,-1.5,s*1.5),(3,4,4.5),5+s,1)
@mod
def me_corredor(m):
    """corredor da base em autodestruição: painéis, luzes vermelhas, tubos e grelhas"""
    f=lambda t:[(-14,-1),(-14,8),(-10.5,12),(10.5,12),(14,8),(14,-1)][int(round(t*5))]; dentro(m,'f_k5_painel@5a606c',f,5)
    for z in(-L/2+.5,): 
        P=[(-13.7,-1,z),(-13.7,7.9,z),(-10.3,11.7,z),(10.3,11.7,z),(13.7,7.9,z),(13.7,-1,z)]; m.tubo('f_k5_painel@8a5a2a',P,.45,4)
    for s in(-1,1):
        m.cx('e_ff2a1a',(s*13.8,5.6,.6),(.25,.35,4.6)); m.cx('m_3a3e48',(s*13.6,1.0,.6),(.7,2.6,4.4),b=.15); [m.cx('e_ffb02a',(s*13.2,2.0+.0,z),(.1,.3,.7)) for z in(-.8,2.0)]; m.tubo('m_a8683a',[(s*12.4,9.2,-L/2),(s*12.4,9.2,L/2)],.32,8); m.tubo('m_5a6270',[(s*11.6,9.9,-L/2),(s*11.6,9.9,L/2)],.24,8); m.cx('c_f2b41e',(s*13.55,-.2,.6),(.3,.7,L))
    m.cx('e_ff5a3a',(0,11.75,.6),(8,.2,.7)); m.cx('m_2a2e38',(0,11.6,2),(5,.35,1.4),b=.1)
@mod
def es_corredor(m):
    """corredor de lançamento da nave-mãe: aro hexagonal claro com néon azul"""
    P=[(-14,3),(-12.4,-1.5),(-14,3),(-9.5,12.4),(9.5,12.4),(14,3),(12.4,-1.5)]; Q=[(-12.4,-1.5),(-14,3),(-9.5,12.4),(9.5,12.4),(14,3),(12.4,-1.5)]; dentro(m,'f_k5_painel@c4ccdc',lambda t:Q[int(round(t*5))],5)
    m.tubo('f_k5_painel@6a7490',[(x*.975,y*.975,-L/2+.6) for x,y in Q],.6,4); m.tubo('e_4ad0ff',[(x*.95,y*.95,-L/2+1.35) for x,y in Q],.14,4)
    for s in(-1,1): m.cx('e_ffffff',(s*13.2,4.4,1.2),(.15,.5,2.8),rz=s*25); m.cx('m_4a5268',(s*13.2,1.2,1.2),(.6,1.4,3),b=.12); [m.cx('e_ff8a3a' if k%2 else 'e_4aff9a',(s*12.88,1.7,.2+k*.6),(.06,.22,.36)) for k in range(4)]
@mod
def dm_gruta(m):
    """tubo de lava: rocha negra com veios incandescentes"""
    r=np.random.default_rng(8); q=1+r.uniform(-.08,.1,19); f=lambda t:(lambda a,k:(-math.cos(a)*15.6*k,-2.5+15*math.sin(a)**.8*k))(math.pi*t,q[int(round(t*18))]); dentro(m,'f_k5_rocha@4a3c3a',f,18)
    for i in range(9):
        t=r.integers(1,17)/18; a,b=f(t),f(t+1/18); u=[(a[0]*.985*(1-k)+b[0]*.985*k,a[1]*.985*(1-k)+b[1]*.985*k) for k in(.1,.5,.9)]; z=r.uniform(-L/2,L/2-2.5); m.tubo('e_ff6a1a',[(u[0][0],u[0][1],z),(u[1][0],u[1][1],z+r.uniform(.4,1.4)),(u[2][0],u[2][1],z+r.uniform(1.6,2.8))],.13,4)
    for i in range(6): x=r.uniform(-9,9); y=f(round((x/31+.5)*18)/18)[1]; m.cil('f_k5_rocha@4a3c3a',(x,y+.3,r.uniform(-3,3)),.55,r.uniform(1.2,3.2),7,rx=180,r2=.04)
    for s in(-1,1): m.pedra('f_k5_rocha@3a2e2e',(s*14.6,-1.5,s),(3,3.4,5),5+s,1)
@mod
def es_destroco(m):
    """asa e motor de nave despenhados, a arder"""
    m.prisma('f_k5_painel@7a8090',[(-5,0),(4,.6),(6,3.6),(1,4.4),(-4,2.2)],.9,(0,-.6,0),ry=25,rx=14); m.cil('f_k5_painel@4a5060',(3,-.5,3.4),1.5,4.4,14,rx=62,r2=1.1); m.torno('e_ff7a2a',[(0,0),(1.0,.05),(1.0,.2),(0,.3)],(3.0,1.5,7.2),14,rx=62); 
    for k in range(7): a=k*.9; m.pedra('f_k5_painel@5a606c',(math.cos(a)*(4+k%3),-.3,math.sin(a)*(3+k%2*2)),(1.2,.9,1),k+3,1)
@mod
def es_fogo(m):
    """chamas facetadas (labaredas) para destroços"""
    def lingua(x,z,h,q,cor,giro,n=7):   # labareda torcida que acaba em bico
        A_=[]; N=8
        for j in range(N+1):
            t=j/N; ra=q*(math.sin(min(1,t*1.9+.25)*math.pi/2)*(1-t)**.8); a0=giro+t*1.6; cx_=x+.32*h*.3*math.sin(t*3.1+giro); cz_=z+.22*h*.3*math.sin(t*2.3+giro*1.7); A_.append([(cx_+ra*math.cos(a0+6.283*k/n)*(1+.18*(k%2)),t*h-.15,cz_+ra*math.sin(a0+6.283*k/n)*(1+.18*(k%2))) for k in range(n)])
        for j in range(N):
            for k in range(n): a,b,c,d=A_[j][k],A_[j][(k+1)%n],A_[j+1][(k+1)%n],A_[j+1][k]; m.quad(cor,a,d,c,b)
    for k,(x,z,h,q) in enumerate(((0,0,3.6,.85),(.85,.25,2.2,.55),(-.8,.3,2.5,.6),(.15,-.75,1.8,.5),(.2,.8,1.5,.42))): lingua(x,z,h,q,'e_c2330c',k*1.3)
    for k,(x,z,h,q) in enumerate(((.05,.42,2.5,.55),(.85,.62,1.5,.36),(-.75,.66,1.7,.4),(.1,-1.0,1.2,.33),(-.2,-.55,2.2,.5))): lingua(x,z,h,q,'e_ef7a12',k*1.3+.5,6)
    for k,(x,z,h,q) in enumerate(((.05,.75,1.4,.32),(.8,.85,.8,.2),(-.7,.95,.9,.22),(-.2,-.95,1.2,.3))): lingua(x,z,h,q,'e_ffc94a',k*1.3+1,5)
    for k in range(6): a=k*1.05; m.cx('c_2a1c16',(1.0*math.cos(a),-.05,1.0*math.sin(a)),(.9,.16,.2),-math.degrees(a)+20)
