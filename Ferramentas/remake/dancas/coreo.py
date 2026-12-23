"""Motor das danças (22/12, noite): cada dança é feita de TRILHOS (bacia, tronco, cabeça, pés, mãos) com chaves em tempos da música.
Os pés e as mãos são alvos: os joelhos e os cotovelos dobram sozinhos (cinemática inversa), por isso os pés ficam mesmo assentes no chão.
python3 danca.py ver <nome|tudo>   |   python3 danca.py gravar   -> Resources/ITM_Teste/dancas.bytes (30 poses por segundo)"""
import numpy as np, math
def eul(rx,ry,rz):
    rx,ry,rz=map(math.radians,(rx,ry,rz)); c,s=math.cos,math.sin
    X=np.array([[1,0,0],[0,c(rx),-s(rx)],[0,s(rx),c(rx)]]);Y=np.array([[c(ry),0,s(ry)],[0,1,0],[-s(ry),0,c(ry)]]);Z=np.array([[c(rz),-s(rz),0],[s(rz),c(rz),0],[0,0,1]]); return Y@X@Z
nn=lambda v:v/(np.linalg.norm(v)+1e-9)
A=lambda *v:np.array(v,float)
H=.56; L1,L2=.2687,.291; HX=.115; SX,SY=.265,.33; A1,A2=.2225,.195; TY=.62
BASE=dict(pel=A(0,-.02,0),pr=A(0,0,0),tr=A(0,0,0),cab=A(0,0,0),fE=A(-.13,0,.0),fD=A(.13,0,.0),yE=A(-9),yD=A(9),mE=A(-.40,-.02,.05),mD=A(.40,-.02,.05),pE=A(-.6,-.5,-.6),pD=A(.6,-.5,-.6),mun=A(0),solto=A(0))
ESP=dict(fE='fD',fD='fE',yE='yD',yD='yE',mE='mD',mD='mE',pE='pD',pD='pE')
def esp(d):   # o mesmo passo para o outro lado
    r={}
    for k,v in d.items():
        v=np.atleast_1d(np.array(v,float)).copy()
        if k in('pel','fE','fD','mE','mD','pE','pD'): v[0]*=-1
        elif k in('pr','tr','cab'): v[1]*=-1; v[2]*=-1
        elif k in('yE','yD'): v*=-1
        r[ESP.get(k,k)]=v
    return r
class Danca:
    def __init__(s,nome,ind,bpm,tempos,atk=.5,over=.0,bal=.0,balf=1.,fn=None,base=None):
        s.nome,s.ind,s.bpm,s.n,s.atk,s.over,s.bal,s.balf,s.fn=nome,ind,bpm,tempos,atk,over,bal,balf,fn; s.tr={k:[] for k in BASE}; s.base={**BASE,**{k:np.atleast_1d(np.array(v,float)) for k,v in (base or {}).items()}}
    def k(s,t,atk=None,over=None,**c):
        for q,v in c.items(): s.tr[q].append((t%s.n,np.atleast_1d(np.array(v,float)),atk or s.atk,s.over if over is None else over))
        return s
    def par(s,t,d,meio,atk=None):   # passo + espelho
        s.k(t,atk,**d); s.k(t+meio,atk,**esp(d)); return s
    def val(s,q,t):
        K=sorted(s.tr[q],key=lambda x:x[0])
        if not K: return s.base[q].copy()
        t=t%s.n; n=len(K); i=max([j for j in range(n) if K[j][0]-K[j][2]<=t+1e-9],default=-1)
        def res(i,t):   # valor a caminho da chave i (chega em K[i].t, começa atk antes)
            tk,v,a,o=K[i%n]; tk+=s.n*(i//n); u=np.clip((t-(tk-a))/a,0,1)
            if u>=1: return v
            ant=res(i-1,tk-a) if (tk-a)<K[(i-1)%n][0]+s.n*((i-1)//n) and i-1>-2*n else K[(i-1)%n][1]
            if q in('pr',) : ant=ant+360*np.round((v-ant)/360) if s.volta else ant
            e=u*u*(3-2*u) if o<0 else 1-(1-u)**3+o*math.sin(u*math.pi)*(1-u)*2
            return ant+(v-ant)*e
        # a primeira chave da volta seguinte pode começar antes do fim
        if K[0][0]-K[0][2]<0 and t>=s.n+K[0][0]-K[0][2]: return res(n,t)
        return res(i if i>=0 else -1,t)
    volta=False
    def pose(s,t):   # t em tempos
        c={q:s.val(q,t-(.07 if q=='cab' else .03 if q in('mE','mD') else 0)) for q in BASE}
        if s.bal: c['pel'][1]-=s.bal*(.5+.5*math.cos(2*math.pi*t*s.balf))
        if s.fn: s.fn(t,c)
        return ik(c)
def curto(a,b):   # a rotação mais curta de a para b
    v=np.cross(a,b); c=float(a@b)
    if c<-.9999: e=nn(np.cross(a,A(1,0,0) if abs(a[0])<.9 else A(0,0,1))); return 2*np.outer(e,e)-np.eye(3)
    K=np.array([[0,-v[2],v[1]],[v[2],0,-v[0]],[-v[1],v[0],0]]); return np.eye(3)+K+K@K/(1+c)
def torce(e,co,se,f):   # só uma parte (f) da torção pedida, no máximo 35 graus (o ombro deixa de "derreter")
    a=max(-35.,min(35.,math.degrees(math.atan2(se,co))*f)); a=math.radians(a); K=np.array([[0,-e[2],e[1]],[e[2],0,-e[0]],[-e[1],e[0],0]]); return np.eye(3)+math.sin(a)*K+(1-math.cos(a))*K@K
def ik(c):
    Rr=eul(*c['pr']); P=A(0,H,0)+c['pel']; root=P-Rr@A(0,H,0); W=lambda p:root+Rr@p; o={}
    for s_,q in((-1,'E'),(1,'D')):
        hp=W(A(s_*HX,H,0)); alvo=c['f'+q].copy(); yw=math.radians(c['y'+q][0]); solto=c['solto'][0]
        fr0=Rr@A(math.sin(yw),0,math.cos(yw)); fr=nn(A(math.sin(yw)+Rr[0,2]*.0,0,math.cos(yw))) if not solto else fr0; y0=alvo[1]
        if solto: alvo=W(alvo)
        for _ in range(4):
            d=alvo-hp; D=np.clip(np.linalg.norm(d),.12,L1+L2-.002); u=nn(d); a=(L1*L1-L2*L2+D*D)/(2*D); h=math.sqrt(max(0,L1*L1-a*a)); pol=nn(fr-u*(fr@u)); K=hp+u*a+pol*h; F=hp+u*D
            up=nn(K-hp); lo=nn(F-K); x=nn(np.cross(pol,up)); 
            Rt=np.stack([x,-up,np.cross(x,-up)],1); Rs=np.stack([x,-lo,np.cross(x,-lo)],1)
            if solto: break
            low=min((K+Rs@A(dx,-L2+(0 if abs(dz)<.15 else .015),dz))[1] for dx in(-.08,.08) for dz in(-.11,.20)); 
            if low<y0-.001: alvo[1]+=(y0-low)*.9
            elif low>y0+.004 and alvo[1]>y0: alvo[1]=max(y0,alvo[1]-(low-y0)*.5)
        o['Perna'+q]=Rr.T@Rt; o['Canela'+q]=Rt.T@Rs
    Rc=Rr@eul(*c['tr']); Tc=W(A(0,TY,0)); o['Tronco']=eul(*c['tr']); o['Cabeca']=eul(*c['cab'])
    for s_,q in((-1,'E'),(1,'D')):
        S=Tc+Rc@A(s_*SX,SY,0); alvo=c['m'+q]; alvo=alvo*c['mun'][0]+(1-c['mun'][0])*(Tc+Rc@alvo) if c['mun'][0] else Tc+Rc@alvo
        pol=Rc@nn(c['p'+q]); d=alvo-S; D=np.clip(np.linalg.norm(d),.17,A1+A2-.002); u=nn(d); a=(A1*A1-A2*A2+D*D)/(2*D); h=math.sqrt(max(0,A1*A1-a*a)); pol=nn(pol-u*(pol@u)); E=S+u*a+pol*h; F=S+u*D; up=nn(E-S); lo=nn(F-E); x=nn(np.cross(up,pol))
        Rb=Rc@eul(0,0,12*s_); r1=Rc@nn(A(s_*1.,-1.,.6)); Rt=curto(r1,up)@curto(Rb@A(0,-1,0),r1)@Rb; Rt=torce(up,x@Rt[:,0],x@np.cross(up,Rt[:,0]),.25)@Rt; Rs=curto(up,lo)@Rt; o['Braco'+q]=Rb.T@Rt; o['Antebraco'+q]=Rt.T@Rs
    return o,(Rr,root)
