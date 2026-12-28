"""rosto com expressões: pálpebras que fecham, boca escavada na cabeça (dentes + língua), sobrancelhas de pelo. No jogo seria a MESMA malha com blendshapes."""
import numpy as np, math, refaz
from geo57 import *; from refaz import smin,smax,ell
# boca: w meia largura, y altura, sobe = cantos, ab = abertura · pálpebras: cima/baixo 0..1, inc = inclinação · sobrancelha: dy, inc, arco · olho: escala
E0=dict(w=.085,y=1.262,sobe=.018,ab=.012,cima=.06,baixo=0.,inc=0.,dy=0.,binc=0.,arco=.014,olho=1.,dentes=1,lingua=1,assim=0.,redonda=0.,pisca1=0)
EX=dict(
 neutro=dict(w=.062,sobe=.010,ab=.006),
 piscar=dict(w=.062,sobe=.010,ab=.006,cima=1.02,dy=-.006),
 contente=dict(w=.105,y=1.270,sobe=.030,ab=.078,cima=.05,baixo=.14,dy=.010,arco=.022),
 gargalhada=dict(w=.118,y=1.283,sobe=.034,ab=.125,cima=.62,baixo=.50,dy=.026,arco=.030),
 zangado=dict(w=.080,y=1.232,sobe=-.026,ab=.046,cima=.30,baixo=.16,inc=.55,dy=-.030,binc=.46,arco=.004,lingua=0,dentes=2),
 assustado=dict(w=.052,y=1.262,sobe=.000,ab=.100,cima=0.,dy=.040,binc=-.22,arco=.024,olho=1.12,dentes=0,redonda=1.),
 triste=dict(w=.062,y=1.236,sobe=-.024,ab=.006,cima=.34,baixo=.04,inc=-.42,dy=.004,binc=-.50,arco=.006),
 malandro=dict(w=.075,y=1.256,sobe=.016,ab=.010,cima=.36,baixo=.10,dy=.004,assim=.013,binc=.10,arco=.016,pisca1=1),
)
def rosto(expr,pele,cc,ce,olhos,eR=(.0525,.075,.030),boca=(.24,.03,.035),lab=None,fem=False,mult=1.,barba=False):
    """devolve [(nome, tipo, sdf|Malha...)] — olhos = [(x,y,z)...]; tudo no espaço da personagem"""
    p_={**E0,**EX.get(expr,{})}; w,y0,sb,ab=p_['w']*mult,p_['y'],p_['sobe'],p_['ab']; C,R=cc; L=[]
    cab=lambda q:ell(q,C,R)
    def yu(x): t=np.clip(x/w,-1.3,1.3); return y0+sb*t*t+p_['assim']*t+(ab*.5*np.sqrt(np.clip(1-t*t,0,1)) if p_['redonda'] else 0)
    def yl(x): t=np.clip(x/w,-1,1); return y0+sb*t*t+p_['assim']*t-(ab*(.5 if p_['redonda'] else 1.))*np.sqrt(np.clip(1-t*t,0,1))-.0015
    def cav(q): x,y=q[...,0],q[...,1]; return np.where(q[...,2]>.1,np.maximum(np.maximum(y-yu(x),yl(x)-y)*.75,np.abs(x)-w),.05)
    def cabeca(q):
        d=cab(q); x,y,z=q[...,0],q[...,1],q[...,2]
        b=cav(q); d=d-(.0085 if ab>.02 else .005)*np.exp(-((b-.008)/.010)**2)*(z>.1)          # lábio
        d=d-.012*np.exp(-(((np.abs(x)-.215)/.055)**2+((y-1.262-max(0,sb)*.6)/.045)**2))*(z>.1)*(1 if sb>.015 else .3)   # bochecha que sobe com o sorriso
        d=smin(d,ell(q,(0,1.318,C[2]+R[2]*.985),(.021,.016,.020)),.018)                                     # nariz pequeno
        return smax(d,-smax(b,.255-z,.004),.005)
    cl=A(pele)*.80*A(1.03,.80,.78) if lab is None else A(lab)
    def corc(v): b=cav(v); d=cab(v); c=np.tile(A(pele),(len(v),1)); c=np.where((np.abs(b)<.0095)[:,None]&(d>-.012)[:,None]&(v[:,2]>.1)[:,None],cl if (lab is not None or ab>.02) else A(pele)*.80,c); return np.where((d<-.011)[:,None]&(v[:,2]>.1)[:,None],A(.23,.035,.05),c)
    lo,hi=A(C)-A(R)-.04,A(C)+A(R)+.05; L.append(('Rosto','sdf',cabeca,lo,hi,.0044,corc,'pele'))
    # pormenor da boca em malha mais fina por cima não é preciso: a 5,8 mm já lê bem
    m0,m1=(-w-.02,y0-ab-.05,.22),(w+.02,y0+max(sb,0)+.09,.40); 
    if ab>.02 and p_['dentes']:
        h=.022+.10*ab; dt=lambda q:smax(smax(np.abs(cab(q)+.021)-.010,cav(q)-.002,.004),(yu(q[...,0])-h)-q[...,1],.006)+.0016*np.exp(-((np.mod(q[...,0]+.5,.030)-.015)/.0018)**2); L.append(('Dentes','sdf',dt,m0,m1,.0032,lambda v:np.tile(A(.97,.95,.90),(len(v),1)),'dentes'))
        if p_['dentes']==2: db=lambda q:smax(smax(np.abs(cab(q)+.024)-.009,cav(q)-.002,.004),q[...,1]-(yl(q[...,0])+.014),.005); L.append(('DentesBaixo','sdf',db,m0,m1,.0032,lambda v:np.tile(A(.95,.93,.88),(len(v),1)),'dentes'))
    if ab>.05 and p_['lingua']: yb=y0-ab*(.5 if p_['redonda'] else 1); lg=lambda q:smax(ell(q,(0,yb+.012,C[2]+R[2]*.90),(w*.62,ab*.34,.055)),np.maximum(cav(q)-.001,cab(q)+.007),.005)+.004*np.exp(-(q[...,0]/.006)**2); L.append(('Lingua','sdf',lg,m0,m1,.0036,lambda v:np.tile(A(.86,.32,.34),(len(v),1)),'lingua'))
    M=Malha(); B=Malha(); O=Malha(); S_=Malha()
    for k,(ox,oy,oz) in enumerate(olhos):
        s=1 if ox>0 else -1; es=p_['olho']; r=A(eR)*A(es,es,1.); c=A(ox,oy,oz); O.bola(c,r,(.014,.012,.016),28,18); c1_=1.02 if (p_['pisca1'] and s<0) else p_['cima']; c1_<.27 and S_.bola(c+A(-.017*es,.036*es,r[2]*.83),(.0165*es,.0175*es,.008),(1,1,1),14,8); c1_<.6 and p_['baixo']<.3 and S_.bola(c+A(.016*es,-.030*es,r[2]*.86),(.0075*es,.008*es,.004),(1,1,1),10,6)
        cu=1.02 if (p_['pisca1'] and s<0) else p_['cima']; ba=p_['baixo']; inc=p_['inc']
        for cima,q_ in((True,cu),(False,ba)):
            if q_<=.03: continue
            q_=q_ if q_<1 else (.86 if cima else .14); lim=(lambda x,q_=q_,ox=ox,oy=oy,r=r,s=s:oy+r[1]*(1.05-2.*q_)+(x-ox)*-s*inc*-1.) if cima else (lambda x,q_=q_,ox=ox,oy=oy,r=r:oy-r[1]*(1.05-2.*q_))
            e_=r+A(.0085,.0085,.0095); cur=.10
            def pal(q,lim=lim,e_=e_,c=c,cima=cima,ox=ox,r=r,q_=q_): d=ell(q,c,e_); t=q[...,1]-(lim(q[...,0])-(.25*((q[...,0]-ox)/r[0])**2*r[1]*.35 if cima else -.25*((q[...,0]-ox)/r[0])**2*r[1]*.35)*(-1 if q_>.8 else 1)); return smax(d,-t if cima else t,.005)
            L.append(('Palpebra','sdf',pal,c-e_-.012,c+e_+.012,.0040,lambda v,cima=cima:np.tile(A(pele)*(.90 if cima else .96),(len(v),1)),'pele'))
            if cima:   # linha das pestanas no bordo
                x=np.linspace(-.93,.93,16)*r[0]; y=np.array([lim(ox+i)-(.25*(i/r[0])**2*r[1]*.35)*(-1 if q_>.8 else 1) for i in x]); u=1-((x)/e_[0])**2-((y-oy)/e_[1])**2; z=c[2]+e_[2]*np.sqrt(np.clip(u,0,1)); ok=u>.004; X=np.stack([ox+x,y,z+.001],1)[ok]; 
                if len(X)>3: M.tubo(lisa(X,20),.0042 if not fem else .0055,(.03,.02,.02),k=7)
        # sobrancelha: tira de pelos curtos
        by=oy+.118+p_['dy']+(.018 if p_['pisca1'] and s>0 else 0); rg=np.random.default_rng(4+k); n=22
        for i in range(n):
            t=i/(n-1); x=ox+s*(-.062+.128*t); y=by+p_['arco']*math.sin(math.pi*min(1,t*1.15))-p_['binc']*(.062-.128*t)*1.+(-.004+.012*rg.random()); q=cola(cab,A([(x,y,.33)]),.004)[0]; nn=grad(cab,q[None])[0]; dx=nrm(A(s*1.,.38-.75*t-p_['binc']*-1.*.6,0)); X=[q-dx*.016-nn*.004,q+nn*.005,q+dx*.024+nn*.003]; B.madeixa(X,[nn]*3,.0115*(1-.45*t),.0065,A(ce)*1.25,n=7,raiz=.7,meio=.4,tom=rg.uniform(-.4,.4))
    if barba:   # bigode fino e pera, pelo a pelo, que acompanham a boca
        rg=np.random.default_rng(9); yq=y0-ab*(.5 if p_['redonda'] else 1.)
        def pelo(x,y,dx,dy,l,wd): q=cola(cab,A([(x,y,.33)]),.003)[0]; nn=grad(cab,q[None])[0]; t=nrm(A(dx,dy,0)); B.madeixa([q-nn*.004,q+nn*.004+t*l*.5,q+t*l+nn*.002],[nn]*3,wd,.0050,A(ce)*1.25,n=6,raiz=.7,meio=.4,tom=rg.uniform(-.4,.4))
        for s in(1,-1):
            for i in range(8): x=s*(.011+.0060*i); pelo(x,float(yu(np.array(min(abs(x),w)*s)))+.019+.004*math.sin(i*.3),s,-.45,.017,.0046)
        for i in range(46): a=rg.uniform(0,6.28); u=math.sqrt(rg.random()); pelo(.038*u*math.cos(a),yq-.040+.020*u*math.sin(a),-.3*math.cos(a),-1,.024,.0068)
    L+= [('Olhos','geo',O,'olho'),('Brilhos','geo',S_,'brilho'),('Pestanas','geo',M,'cabelo0'),('Sobrancelhas','geo',B,'cabelo')]; return L
def junta(P,L):
    for x in L:
        if x[1]=='sdf': P.sdf(x[0],*x[2:7],x[7])
        else: P.geo(x[0],x[2],x[3])
TIRA=r'|^Cabeca|^Olho|^Brilho|HD_Brilho|^Sobrancelha|^Sorriso|^Dentes|^Boca|^Labio|HD_Pestana'
