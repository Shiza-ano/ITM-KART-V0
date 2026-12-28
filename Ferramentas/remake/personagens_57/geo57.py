"""geometria da proposta 5.7: madeixas em lâmina (técnica do vídeo), costuras ponto a ponto, tubos e fechos, tudo colado às superfícies"""
import numpy as np, math
A=lambda *a:np.array(a if len(a)>1 else a[0],float)
nrm=lambda v:v/(np.linalg.norm(v,axis=-1,keepdims=True)+1e-9)
def ss(a,b,x): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
def grad(f,p,e=.003):
    p=np.asarray(p,'f4'); G=np.stack([f(p+d)-f(p-d) for d in np.eye(3,dtype='f4')*e],-1); return nrm(G.astype(float))
def cola(f,p,alt=0.,it=7,d=None):
    """leva pontos para a superfície f=alt; d = direção fixa (senão, a normal)"""
    p=A(p).copy()
    for _ in range(it): g=grad(f,p); v=(f(p.astype('f4')).astype(float)-alt); p=p-(v[...,None]*g*.9 if d is None else (v/np.clip((g@A(d)),.25,1))[...,None]*A(d)*.8)
    return p
def lisa(P,n):
    """Catmull-Rom por comprimento de arco"""
    P=A(P); Q=np.concatenate([[2*P[0]-P[1]],P,[2*P[-1]-P[-2]]]); R=[]
    for i in range(1,len(Q)-2):
        t=np.linspace(0,1,14,endpoint=False)[:,None]; a,b,c,d=Q[i-1:i+3]; R.append(.5*(2*b+(c-a)*t+(2*a-5*b+4*c-d)*t**2+(3*b-a-3*c+d)*t**3))
    R=np.concatenate(R+[P[-1:]]); s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(R,axis=0),axis=1))]; u=np.linspace(0,s[-1],n); return np.stack([np.interp(u,s,R[:,k]) for k in range(3)],1)
class Malha:
    def __init__(s): s.V=[];s.F=[];s.C=[];s.U=[];s.n=0
    def junta(s,v,f,c,u=None):
        v=A(v); s.V.append(v); s.F+=[tuple(int(k)+s.n for k in q) for q in f]; s.C.append(np.broadcast_to(A(c),(len(v),3)).copy()); s.U.append(np.zeros((len(v),2)) if u is None else A(u)); s.n+=len(v)
    def dados(s): return np.concatenate(s.V),s.F,np.concatenate(s.C),np.concatenate(s.U)
    # -------- madeixa: lâmina com vinco ao meio, espessura e pontas afiadas
    def madeixa(s,P,fora,W,E,cor,n=18,raiz=.35,meio=.42,vinco=.32,tom=0.,torce=0.,ponta=1.):
        P=lisa(P,n); fora=nrm(lisa(fora,n)); T=nrm(np.gradient(P,axis=0)); S=nrm(np.cross(T,fora)); N=nrm(np.cross(S,T)); t=np.linspace(0,1,n)
        if torce: a=(torce*t)[:,None]; S,N=S*np.cos(a)+N*np.sin(a),N*np.cos(a)-S*np.sin(a)
        w=W*np.where(t<meio,raiz+(1-raiz)*np.sin(np.pi/2*t/meio),np.maximum(0,1-np.clip((t-meio)/(1-meio),0,1)**(1.9*ponta))**.85); e=E*np.minimum(1,(w/W)**.6)
        # secção: 8 pontos (em cima curva com vinco, em baixo mais plana)
        X=A([-1,-.62,-.24,0,.24,.62,1,.5,0,-.5]); Y=A([0,.62,.96,1-vinco,.96,.62,0,-.42,-.55,-.42]); k=len(X)
        V=(P[:,None]+S[:,None]*(X[None,:,None]*w[:,None,None])+N[:,None]*((Y[None,:,None]-.22*X[None,:,None]**2)*e[:,None,None])).reshape(-1,3); F=[(i*k+j,i*k+(j+1)%k,(i+1)*k+(j+1)%k,(i+1)*k+j) for i in range(n-1) for j in range(k)]+[tuple(range(k))[::-1],tuple(range((n-1)*k,n*k))]
        U=np.stack([np.tile((X+1)/2*W*9+tom*7.3,n),np.repeat(t,k)],1); cr=A(cor)*(1+.30*tom); c=cr[None]*(.60+.40*ss(0,.35,np.repeat(t,k))+.16*ss(.55,1,np.repeat(t,k)))[:,None]*np.where(np.tile(Y,n)<0,.62,np.where(np.tile(np.abs(X),n)<.1,.80,1))[:,None]; s.junta(V,F,np.clip(c,0,1),U)
    def tubo(s,P,r,cor,n=None,k=8,fora=None,acha=1.,fecha=False,r2=None):
        P=A(P); P=lisa(P,n) if n else P; m=len(P); T=np.roll(P,-1,0)-np.roll(P,1,0) if fecha else np.gradient(P,axis=0); T=nrm(T); ref=nrm(A(fora)) if fora is not None else np.tile(A(.31,.2,.93),(m,1)); S=nrm(np.cross(T,ref)); N=nrm(np.cross(S,T)); a=np.arange(k)*2*np.pi/k; rr=np.full(m,r) if r2 is None else np.linspace(r,r2,m)
        V=(P[:,None]+S[:,None]*(np.cos(a)[None,:,None]*rr[:,None,None])+N[:,None]*(np.sin(a)[None,:,None]*rr[:,None,None]*acha)).reshape(-1,3); q=m if fecha else m-1; F=[(i*k+j,i*k+(j+1)%k,(i+1)%m*k+(j+1)%k,(i+1)%m*k+j) for i in range(q) for j in range(k)]; F+=[] if fecha else [tuple(range(k))[::-1],tuple(range((m-1)*k,m*k))]; s.junta(V,F,cor)
    def caixinhas(s,P,T,N,tam,cor):
        """uma caixinha por ponto: comprimento ao longo de T, altura ao longo de N"""
        S=nrm(np.cross(T,N)); a,b,h=np.array(tam)/2; q=A([(-1,-1,-1),(1,-1,-1),(1,1,-1),(-1,1,-1),(-.7,-.6,1),(.7,-.6,1),(.7,.6,1),(-.7,.6,1)]); F=[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]
        for p,t,u,n in zip(P,T,S,N): s.junta(p+q[:,:1]*a*t+q[:,1:2]*b*u+q[:,2:]*h*n,F,cor)
    def pesponto(s,f,P,cor,passo=.017,comp=.0105,r=.0021,alt=.0012,fecha=False):
        """costura: um ponto de linha a cada passo, colado à superfície f"""
        P=A(P); P=np.vstack([P,P[:1]]) if fecha else P; L=np.linalg.norm(np.diff(P,axis=0),axis=1).sum(); n=max(3,int(L/passo)); s_=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]; u=np.linspace(0,s_[-1],n); Q=np.stack([np.interp(u,s_,P[:,k]) for k in range(3)],1); Q=cola(f,Q,alt); T=nrm(np.gradient(Q,axis=0)); N=grad(f,Q); s.caixinhas(Q,T,N,(comp,r*2,r*1.8),cor)
    def bola(s,c,r,cor,n=10,m=7):
        a=np.linspace(-np.pi/2,np.pi/2,m); u=np.arange(n)*2*np.pi/n; V=A([(math.cos(i)*math.cos(j),math.sin(i),math.cos(i)*math.sin(j)) for i in a for j in u])*A(r)+A(c); s.junta(V,[(i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j) for i in range(m-1) for j in range(n)],cor)
# ---------------------------------------------------------------- cabeça e penteados
class Cabeca:
    def __init__(s,C,R,corpo=None): s.C=A(C); s.R=A(R); s.corpo=corpo
    def dir(s,a,f):   # a: ângulo a partir do topo (graus); f: 0 = frente, 90 = lado direito (x+), 180 = nuca
        a,f=np.radians(a),np.radians(f); return np.stack([np.sin(a)*np.sin(f),np.cos(a),np.sin(a)*np.cos(f)],-1)
    def pt(s,a,f,h=0.): d=s.dir(np.asarray(a,float),np.asarray(f,float)); n=nrm(d/s.R); return s.C+s.R*d+n*np.asarray(h)[...,None],n
    def fio(s,a0,f0,a1,f1,h=(.012,.03,.02),n=7,cai=0.,bico=(0,0,0),onda=0.,fase=0.,nond=2.,gira=0.):
        """caminho pela cabeça de (a0,f0) a (a1,f1); depois cai 'cai' a direito; bico = desvio da ponta; onda = S lateral"""
        t=np.linspace(0,1,n); a=a0+(a1-a0)*t; f=f0+(f1-f0)*t**1.15; hh=np.interp(t,(0,.5,1),h); P,N=s.pt(a,f,hh)
        if cai>0:
            m=max(3,int(cai/.05)); T=nrm(P[-1]-P[-2]); q=P[-1]; k=N[-1]*A(1,0,1); k=nrm(k); Ps=[];Ns=[]; d=T
            for i in range(m):
                d=nrm(d*.55+A(0,-1,0)*.45); q=q+d*cai/m
                if s.corpo is not None:
                    for _ in range(3):
                        v=float(s.corpo(q[None].astype('f4'))[0]); 
                        if v<.030: q=q+(.030-v)*grad(s.corpo,q[None])[0]
                Ps.append(q);Ns.append(k)
            P=np.vstack([P,Ps]);N=np.vstack([N,Ns])
        n=len(P); t=np.linspace(0,1,n); 
        if onda: L=nrm(np.cross(np.gradient(P,axis=0),N)); P=P+L*(onda*np.sin(t*np.pi*nond+fase)*ss(.1,.5,t))[:,None]+N*(onda*.55*np.cos(t*np.pi*nond+fase)*ss(.2,.6,t))[:,None]
        P=P+A(bico)[None]*(ss(.55,1,t)**1.3)[:,None]; return P,N
def caracol(M,H,a,f,cor,rng,r=.030,voltas=1.6,alto=.045,W=.019,E=.012):
    """caracol: madeixa enrolada em hélice que nasce no couro cabeludo"""
    p,n=H.pt(a,f,.0); d=nrm(n+rng.normal(0,.35,3)+A(0,.15,.1)); u=nrm(np.cross(d,A(.3,.2,.9))); v=np.cross(d,u); f0=rng.uniform(0,6.3); m=int(9*voltas)+3; t=np.linspace(0,1,m); sg=rng.choice((-1,1)); an=f0+sg*t*voltas*2*np.pi; rr=r*(.55+.75*np.sin(np.pi*np.clip(t*.85+.12,0,1))); P=p+n*(-.006)+d*(alto*(t**.85))[:,None]+u*(np.cos(an)*rr)[:,None]+v*(np.sin(an)*rr)[:,None]; N=nrm(P-(p+d*(alto*t)[:,None])+d*.35); M.madeixa(P,N,W,E,cor,n=24,raiz=.6,meio=.5,tom=rng.uniform(-.5,.5))
