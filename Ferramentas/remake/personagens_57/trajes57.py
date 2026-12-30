"""roupa em camadas e penteados de cada personagem (proposta 5.7)"""
import re,math,numpy as np
from geo57 import *; import refaz
from refaz import smin,smax,cap,ell,rbox,hx,cor,cor2
import rosto58 as rosto57
from cabelo58 import *
T={}
PH=((0,1.35,0),(.37,.34,.34)); OL=[(-.12,1.38,.30),(.12,1.38,.30)]
CARA={0:dict(barba=True,pele=cor('paulo_pele'),cc=PH,ce=A(.10,.07,.06),olhos=OL),12:dict(pele=cor('santos_pele'),cc=PH,ce=A(.11,.075,.06),olhos=OL),15:dict(pele=cor('dt_pele'),cc=((0,1.35,0),(.36,.34,.33)),ce=A(.62,.17,.09),olhos=[(-.12,1.37,.285),(.12,1.37,.285)],eR=(.0475,.065,.0275),lab=A(.86,.36,.38),fem=True)}
def traje(id): return lambda f:(T.__setitem__(id,f),f)[1]
def um(seq,nome,k=0): L=[m for m in seq if m['nome']==nome]; return L[k] if len(L)>k else None
import sys
def P57(): return sys.modules['__main__']
def anel(f,cy,rx,rz,n=90,cz=0.,ondas=None):
    a=np.linspace(0,2*np.pi,n,endpoint=False); return np.stack([rx*np.sin(a),np.full(n,cy)+(0 if ondas is None else ondas(a)),cz+rz*np.cos(a)],1)
def gola(P,corp,c,r=(.135,.125),alt=.030,esp=.011,y0=.985,sobe=.0,nome='Gola',tipo='canelado',nerv=96,abre=.0):
    """gola canelada: tira com espessura à volta do pescoço, assente no ombro"""
    n=nerv*2; a=np.linspace(0,2*np.pi,n,endpoint=False); B=np.stack([r[0]*np.sin(a),np.full(n,1.10),r[1]*np.cos(a)],1); B=cola(corp,B,.002,12,d=(0,1,0)); B[:,1]=np.convolve(np.r_[B[-6:,1],B[:,1],B[:6,1]],np.ones(13)/13,'valid'); ra=nrm(np.stack([np.sin(a),np.zeros(n),np.cos(a)],1)); M=Malha(); pr=[(.0,-.010),(.6,.15),(.9,.5),(.75,.85),(.35,1.0),(-.25,.95),(-.5,.6),(-.55,.1)]; k=len(pr); V=[]
    for u,v in pr: V.append(B+ra*(u*esp+abre*v)+A(0,1,0)*(v*alt))
    V=np.stack(V,1).reshape(-1,3); F=[(i*k+j,i*k+(j+1)%k,(i+1)%n*k+(j+1)%k,(i+1)%n*k+j) for i in range(n) for j in range(k)]; U=np.stack([np.repeat(np.arange(n)/2,k),np.tile(np.arange(k)/k,n)],1); U[-k:,0]=nerv-.5; M.junta(V,F,c,U); P.geo(nome,M,tipo)
def reto(corp,y0=.60):
    def f(p): q=np.array(p); q[...,1]=np.maximum(q[...,1],y0); return corp(q)
    return f
def tshirt(P,seq,c1,yb=None,amp=.011,mais=0.,tipo='malha',nome='Camisola',sem=0.,longa=False):
    """camisola oca em baixo (vê-se a espessura), bainha dupla e dobras"""
    m=um(seq,'Tronco'); L=P57().livres(m['f']); corp=L['corp']; ybot=yb if yb is not None else L['ybot']; cr=reto(corp); DT=P57().dobra_torso
    def f(p):
        y=p[...,1]; d=cr(p)-mais-.012*ss(ybot+.16,ybot,y)-DT(p,amp,ybot,sem); d=smax(d,(ybot+.010*np.sin(p[...,0]*13+sem)+.006*np.sin(p[...,2]*17)-y),.010); d=np.where(y<ybot+.075,smax(d,-(d+.014+.004*ss(ybot,ybot+.07,y)),.004),d); return d-.0016*np.exp(-((y-ybot-.036)/.003)**2)
    kx=1.; lo,hi=m['lo'].copy(),m['hi'].copy(); lo[1]=ybot-.05; lo[[0,2]]-=.05; hi[[0,2]]+=.05; hi[1]+=.02
    P.sdf(nome,f,lo,hi,.0050,lambda v:np.tile(c1,(len(v),1)),tipo); return corp,ybot,f
def mangas(P,seq,c1,tipo='malha',amp=.010,mais=0.,linha=None):
    for k in range(2):
        m=um(seq,'Manga',k)
        if m is None: continue
        L=P57().livres(m['f']); mg=L['manga']; fim=[c for c in(m['f'].__code__.co_consts) if isinstance(c,float) and c<0]; fim=(fim[0] if fim else -.205); fim=-abs(fim); inv=P57().livres(mg)['inv']; DM=P57().dobra_manga
        def f(p,mg=mg,inv=inv,fim=fim):
            q=inv(p); y=q[...,1]; d=mg(p,fim)-mais-DM(p,q,amp,fim<-.25)-(.006*ss(fim+.08,fim,y) if fim>-.25 else 0); return np.where(y<fim+.06,smax(d,-(d+.012),.004),d) if fim>-.25 else d
        P.sdf('Manga',f,m['lo']-.02,m['hi']+.02,.0047,lambda v:np.tile(c1,(len(v),1)),tipo)
        if linha is not None:
            a=np.linspace(0,2*np.pi,120,endpoint=False); O=None; M=Malha()
            for off in(.022,.031):
                q=np.stack([.11*np.cos(a),np.full(120,fim+off),.11*np.sin(a)],1); W=desinv(inv,q); M.pesponto(f,W,linha,.013,.008,.0014,fecha=True)
            P.geo('Pesponto',M,'linha',False)
def desinv(inv,q):
    """ponto do braço -> mundo (inv é uma rotação + translação)"""
    o=inv(np.zeros((1,3)))[0]; R=np.stack([inv(e[None])[0]-o for e in np.eye(3)],0); return (q-o)@np.linalg.inv(R)
def calca(P,seq,c1,tipo='ganga',linha=(.86,.55,.22),dobrada=True,amp=.011,c2=None,cinto=None,bolsos=True,yb=None,rasgao=False):
    m=um(seq,'Calca') or um(seq,'Anca'); L=P57().livres(m['f']); perna,anc=(L['perna'],L['anc']); DC=P57().dobra_calca; kl=P57().livres(perna).get('kl',1.); yb=yb or(.115 if dobrada else .075)
    def corpo(p):
        d=smin(smin(perna(p,1,None)-DC(p,1,amp),perna(p,-1,None)-DC(p,-1,amp),.012),anc(p),.05); return d
    def f(p):
        y=p[...,1]; d=smax(corpo(p),yb-.03-y,.008)
        if rasgao: q=np.stack([np.abs(p[...,0])-.118*kl,(y-.352)+.010*np.sin(p[...,0]*60),p[...,2]-.12],-1); d=smax(d,-ell(q,(0,0,0),(.058,.030,.08)),.004)
        return d
    P.sdf('Calca',f,m['lo']-.02,m['hi']+.02,.0052,lambda v:np.tile(c1,(len(v),1)),tipo)
    if dobrada:   # bainha virada para fora: o avesso mais claro
        for s in(1,-1):
            def g(p,s=s): y=p[...,1]; b=perna(p,s,None)-.011-.004*np.sin(y*40); e=smax(b,np.maximum(.078-y,y-.150),.008); return smax(e,-(b+.018),.005)
            P.sdf('Dobra',g,(-.3*kl if s<0 else 0,.04,-.24),(0 if s<0 else .3*kl,.19,.24),.0045,lambda v:np.tile(c2 if c2 is not None else c1*.55+.42,(len(v),1)),tipo)
    M=Malha(); lin=A(linha)
    def fio(X,passo=.015): M.pesponto(f,cola(f,A(X),0.),lin,passo,.0095,.0017)
    for s in(1,-1):
        for o in(.0,.010): fio([(s*(.262+0*o)*kl,y,.012-o*2) for y in np.linspace(.17 if dobrada else yb+.03,.52,40)])
        if dobrada: a=np.linspace(0,2*np.pi,90,endpoint=False); B=np.stack([s*.124*kl+.16*np.cos(a),np.full(90,.138),.17*np.sin(a)],1); g=lambda p,s=s:perna(p,s,None)-.011-.004*np.sin(p[...,1]*40); M.pesponto(g,B,lin,.014,.009,.0016,fecha=True)
        if bolsos:
            for o in(0,.011): fio([(s*x*kl,y-o,.14) for x,y in((.095,.555),(.110,.515),(.150,.482),(.205,.470))])   # bolso da frente
            b=[(.060,.500),(.060,.415),(.115,.392),(.170,.415),(.170,.500),(.060,.500)]   # bolso de trás (peça com espessura)
            def bt(p,s=s): x,y=p[...,0]*s/kl,p[...,1]; e=np.maximum(np.maximum(np.abs(x-.115)-.056,y-.505),(.392+np.abs(x-.115)*.42)-y); return np.where(p[...,2]<-.02,smax(np.abs(f(p)-.002)-.006,e,.006),.05)
            P.sdf('Bolso',bt,(min(s*.03,s*.2)*kl-.01,.37,-.26),(max(s*.03,s*.2)*kl+.01,.53,-.05),.0042,lambda v:np.tile(c1*1.05,(len(v),1)),tipo)
            gb=lambda p:f(p)-.008; Q=[]; [Q.extend(np.linspace((s*a_[0]*kl*.985,a_[1],-.15),(s*b_[0]*kl*.985,b_[1],-.15),14,endpoint=False)) for a_,b_ in zip(b[:-1],b[1:])]; Q=cola(gb,A(Q)*A(1,1,1),0.); M.pesponto(gb,Q,lin,.013,.0085,.0016)
    if bolsos:   # braguilha
        for o in(0,.009): fio([(.030+o,y,.15) for y in np.linspace(.55,.47,10)]+[(.022+o,.455,.15),(.004,.440,.15)])
    P.geo('Costuras',M,'linha',False); return f,kl
def sapatos(P,seq,tipo='camurca',cl=(.95,.95,.95),linha=(.93,.93,.9),forro=(.25,.25,.28)):
    for k in range(2):
        so,sp=um(seq,'Sola',k),um(seq,'Sapato',k)
        if sp is None: continue
        P.sdf('Sola',so['f'],so['lo'],so['hi'],.0044,so['corf'],'borracha'); up=sp['f']; L=P57().livres(up); inv=L['inv']; bota=L.get('bota')
        def f(p):
            q=inv(p); x,y,z=q[...,0],q[...,1],q[...,2]; d=up(p); li=np.abs(x)-(.034+.10*np.clip(z-.05,0,.2)); d=d+.0045*np.exp(-((np.abs(x)-.036)/.004)**2)*ss(.02,.035,z)*ss(.135,.120,z)*(y>.1)   # abertura da lingueta
            return d-.0022*crist(z*120)*(np.abs(x)<.034)*(z>.03)*(z<.12)*(y>.10)*0
        P.sdf('Sapato',f,sp['lo'],sp['hi'],.0044,sp['corf'],tipo); M=Malha(); at=Malha(); W=lambda Q:desinv(inv,A(Q))
        for s in(1,-1):
            for z0 in(0,):   # costura do cabedal, junto à sola e na biqueira
                Q=W([(s*.10,.066,z) for z in np.linspace(-.12,.17,50)]); M.pesponto(up,Q,linha,.013,.0085,.0015)
            Q=W([(s*(.046+.0*t),.150-.010*t,.045+.085*t) for t in np.linspace(0,1,14)]); M.pesponto(up,Q,linha,.011,.007,.0014)
        for z,y in((.048,.150),(.072,.147),(.096,.143),(.120,.138)):
            for s in(1,-1):
                h=cola(up,W([(s*.040,y,z)]),.0012); n=grad(up,h); at2=nrm(np.cross(n,A(.3,.1,.9))); an=np.linspace(0,2*np.pi,12,endpoint=False); R=h+at2*np.cos(an)[:,None]*.0065+np.cross(n,at2)*np.sin(an)[:,None]*.0065; M.tubo(R,.0022,(.72,.74,.78),k=6,fecha=True)
        Z=[(.048,.150),(.072,.147),(.096,.143),(.120,.138)]
        for i,(z,y) in enumerate(Z):   # atacadores cruzados, chatos
            for s in(1,-1):
                z2,y2=Z[i-1] if i else(z,y); X=[(s*.040,y,z),(s*.02,y+.006,z*.6+z2*.4),(-s*.02,y2+.006,z*.3+z2*.7),(-s*.040,y2,z2)]; Q=cola(up,lisa(W(X),12),.004+.003*(s>0)); at.tubo(Q,.0075,cl,k=8,fora=grad(up,Q),acha=.45)
        if not bota:
            c0=cola(up,W([(0,.152,.030)]),.004)[0]
            for s in(1,-1): a=np.linspace(0,1,12); X=[(s*(.004+.042*math.sin(math.pi*t)),.156+.018*math.sin(math.pi*t)-.01*t,.030-.004+.030*math.sin(2*math.pi*t)*.6) for t in a]; at.tubo(W(X),.0066,cl,k=8,acha=.5); X=[(s*.004,.156,.03),(s*.03,.150,.045),(s*.052,.120,.05),(s*.062,.095,.055)]; Q=cola(up,lisa(W(X),10),.005); at.tubo(Q,.0062,cl,k=8,acha=.5)
            Q=lisa(W([(-.006,.158,.03),(0,.166,.032),(.006,.158,.03)]),6); at.tubo(Q,.009,cl,k=8,acha=.7)
        P.geo('CosturaSapato',M,'linha',False); P.geo('Atacadores',at,'malha')
def crist(x): return np.sin(x)
def resto(P,seq,tipos):
    """peças que ficam com a forma que tinham, mas com textura"""
    for m in seq:
        for rx,t in tipos.items():
            if re.match(rx+'$',m['nome']): P.sdf(m['nome'],m['f'],m['lo'],m['hi'],m['vox']*.85,m['corf'],t); break
def fatia(f,c): return lambda v:np.tile(A(c),(len(v),1))
# ================================================================ PAULO
@traje(0)
def paulo(P,seq,d):
    c1=cor('rk_paulo_tshirt'); r=np.random.default_rng(7); corp,yb,ft=tshirt(P,seq,c1)
    tee=dict(m=um(seq,'Tronco')); 
    def baixo(p): y=p[...,1]; b=reto(corp)(p)+.002; e=smax(b,np.maximum(yb-.044+.008*np.sin(p[...,0]*11+1)-y,y-yb-.08),.006); return smax(e,-(b+.010),.003)
    m=um(seq,'Tronco'); P.sdf('CamisolaDentro',baixo,(m['lo'][0]-.03,yb-.08,m['lo'][2]-.03),(m['hi'][0]+.03,yb+.12,m['hi'][2]+.03),.0045,fatia(0,(.93,.93,.91)),'malha')   # t-shirt branca por baixo, a aparecer
    M=Malha(); a=np.linspace(0,2*np.pi,160,endpoint=False)
    for o in(.026,.036): M.pesponto(ft,np.stack([.33*np.sin(a),np.full(160,yb+o),.24*np.cos(a)],1),c1*.62,.013,.0085,.0015,fecha=True)
    for s in(1,-1): M.pesponto(corp,[(s*.232+s*.02*math.sin(t*3.1),.985-.17*t,.10+.05*math.sin(t*3)) for t in np.linspace(0,1,20)],c1*.62,.013,.0085,.0014)
    P.geo('PespontoT',M,'linha',False); gola(P,corp,c1*.80,(.128,.118),.030,.012); mangas(P,seq,c1,linha=c1*.62)
    calca(P,seq,A(.36,.50,.78)*.92); sapatos(P,seq); resto(P,seq,{'Mao':'pele','Antebraco':'pele'})
    # cabelo: massa cheia até à nuca + madeixas grossas coladas
    rosto57.junta(P,rosto57.rosto('contente',**CARA[0])); ck=A(.115,.088,.076); CC,RR=(0,1.405,-.035),(.392,.372,.375); cab=lambda p:ell(p,(0,1.35,0),(.37,.34,.34)); M=Malha()
    def massa(p): z=p[...,2]; lin=1.245+.115*ss(-.16,.06,z)+.185*ss(.06,.30,z); d=smax(ell(p,CC,RR),lin-p[...,1],.022); return d
    P.sdf('Massa',massa,(-.46,1.16,-.46),(.46,1.84,.40),.007,fatia(0,ck*.80),'cabelom'); F=lambda p:smin(massa(p),cab(p)-.004,.018)
    for cam,(n,a0,L0,W,hh) in enumerate(((23,52,.44,.056,(.002,.012,.004)),(19,24,.58,.058,(.008,.022,.008)))):
        for k in range(n): fi=66+k*228/(n-1); lado=abs(math.cos(math.radians(fi)))*(fi>90)*(fi<270); cai(M,F,topo(CC,RR,a0,fi),rad(fi),L0*(.66+.36*lado)+r.uniform(-.015,.015),W,ck,E=.018,tom=r.uniform(-.35,.4),h=hh,onda=.12,fase=k*1.9,nond=1.8,q=.30)
    for k,f1 in enumerate((-64,-46,-30,-14,2,18,34,50,66)): cai(M,F,topo(CC,RR,14,f1*.8),rad(f1),.415+.022*math.sin(k*2.6)+.06*abs(f1)/60,.058,ck*1.08,E=.020,tom=r.uniform(-.2,.5),h=(.012,.024,.006),onda=.12,fase=k*1.4,nond=1.5,q=.20)
    for k in range(13): fi=k*360/13+r.uniform(-8,8); cai(M,F,topo(CC,RR,4,fi),rad(fi),.33+r.uniform(-.03,.04),.056,ck*1.12,E=.022,tom=r.uniform(-.2,.55),h=(.018,.044,.020),onda=.18,fase=k,nond=1.8,q=.12)
    P.geo('Madeixas',M,'cabelo')
    return dict(tira='HD_Gola|Costura|RK_Bainha|RK_Bigode|RK_Cavanhaque|RK_Mosca'+rosto57.TIRA,sup=('Camisola',))

def fio_dente(P,f,X,cor=(.80,.82,.86),passo=.0085,tipo='metal',nome='Fecho',fita=(.05,.05,.06)):
    """fecho-éclair: fita + dentes de metal colados à superfície"""
    Q=lisa(cola(f,A(X),.001),max(6,int(np.linalg.norm(np.diff(A(X),axis=0),axis=1).sum()/passo))); T_=nrm(np.gradient(Q,axis=0)); N=grad(f,Q); M=Malha(); M.caixinhas(Q+N*.002,np.cross(T_,N),N,(.013,.0045,.0055),cor); P.geo(nome,M,tipo,False); F=Malha(); F.tubo(Q,.010,fita,k=8,fora=N,acha=.25); P.geo(nome+'Fita',F,'linha')
def base_cabelo(P,c,C,R,linha,vox=.007,tipo='cabelo0'):
    """touca por baixo das madeixas (não se vê pele entre elas); linha(p) > 0 = fora do cabelo"""
    P.sdf('Base',lambda p:smax(ell(p,C,R),linha(p),.012),A(C)-A(R)-.03,A(C)+A(R)+.03,vox,fatia(0,A(c)*.45),tipo)
def casaco_aberto(P,seq,cj,tipo='couro',y0=.53,abre=.075,larg=.075,lap=True,cl=None,fecho=False,am=.010,bainha=True,alt=.020):
    """casaco aberto à frente, com lapela, forro à vista e bainha"""
    m=um(seq,'Tronco'); lo,hi=m['lo'],m['hi']; corp=P57().livres(m['f'])['corp']; DT=P57().dobra_torso; cj=A(cj); cl=cj*1.12 if cl is None else A(cl); ab=lambda y:abre*.62+abre*.95*ss(.62,.99,y)+.020*ss(.62,.52,y)
    def fora(p): y=p[...,1]; return corp(p)-alt-.006*ss(.75,.56,y)-DT(p,am,y0,2.)
    def f(p): y=p[...,1]; b=fora(p); e=smax(b,-(b+.022),.006); return smax(smax(e,np.maximum(y0-y,y-1.03),.010),np.where(p[...,2]>0,ab(y)-np.abs(p[...,0]),-.1),.010)
    P.sdf('Casaco',f,(lo[0]-.07,y0-.03,lo[2]-.08),(hi[0]+.07,1.07,hi[2]+.08),.0050,fatia(0,cj),tipo)
    if lap:
        def lapela(p):
            x,y=np.abs(p[...,0]),p[...,1]; g=ab(y); w=larg*ss(.68,.915,y)*ss(1.06,.93,y)+.004; e=np.maximum(np.maximum(g-.010-x,x-g-w),np.maximum(.68-y,y-1.0)); bic=np.abs(y-.925+(x-g)*.35)-.0065; e=np.maximum(e,-np.where(x>g+.045,bic,.02)); return np.where(p[...,2]>.02,smax(np.abs(fora(p)-.010)-.0075,e,.008),.05)
        P.sdf('Lapela',lapela,(-.27,.65,.0),(.27,1.03,.30),.0044,fatia(0,cl),'cetim' if lap=='cetim' else tipo)
    if bainha:
        M=Malha(); a=np.linspace(math.radians(26),math.radians(334),130); [M.pesponto(fora,np.stack([.34*np.sin(a),np.full(130,y0+o),.25*np.cos(a)],1),cj*.6 if cj.mean()>.25 else cj*1.8+.05,.013,.0085,.0016) for o in(.022,.031)]; P.geo('PespontoCas',M,'linha',False)
    if fecho: [fio_dente(P,fora,[(s*(ab(y)+.010),y,.17) for y in np.linspace(y0+.03,.96 if not lap else .70,18)]) for s in(1,-1)]
    return fora
# ================================================================ MJC: camisola com capuz em camadas + cabelo comprido ondulado
@traje(15)
def mjc(P,seq,d):
    r=np.random.default_rng(15); m=um(seq,'Tronco'); c1=m['corf'](np.array([[0,.86,.1]]))[0]*1.05; corp,yb,ft=tshirt(P,seq,c1,yb=.535,amp=.014,tipo='felpa',mais=.006); mangas(P,seq,c1,'felpa',.014,.004); lo,hi=m['lo'],m['hi']; ce=c1*.72; H=Cabeca((0,1.35,0),(.362,.342,.332),corp)
    def cinta(p): y=p[...,1]; th=np.arctan2(p[...,0],p[...,2]); b=reto(corp)(p)-.012-.0035*np.sin(th*92); e=smax(b,np.maximum(yb-.032-y,y-yb-.020),.009); return smax(e,-(b+.018),.004)
    P.sdf('Cinta',cinta,(lo[0]-.04,yb-.06,lo[2]-.04),(hi[0]+.04,yb+.05,hi[2]+.04),.0042,fatia(0,ce),'felpa')
    for k in range(2):
        mg=um(seq,'Manga',k); L=P57().livres(mg['f']); g=L['manga']; inv=P57().livres(g)['inv']
        def pu(p,g=g,inv=inv): q=inv(p); y=q[...,1]; th=np.arctan2(q[...,2],q[...,0]); return smax(np.hypot(q[...,0],q[...,2])-.066-.0028*np.sin(th*34),np.abs(y+.335)-.024,.008)
        P.sdf('Punho',pu,mg['lo']-.02,mg['hi']+.02,.0042,fatia(0,ce),'felpa')
    # capuz caído nas costas + orla que cruza à frente
    def capuz(p):
        a=ell(p,(0,.985,-.135),(.215,.105,.150)); b=ell(p,(0,1.035,-.105),(.165,.115,.115)); d_=smax(a,-b,.018); return d_-.010*crst(np.arctan2(p[...,0],-p[...,2]-.02)*5+p[...,1]*14)*ss(-.05,-.15,p[...,2])
    P.sdf('Capuz',capuz,(-.25,.85,-.32),(.25,1.12,.03),.005,fatia(0,c1),'felpa'); M=Malha(); a=np.linspace(0,2*np.pi,120,endpoint=False); R=np.stack([.172*np.sin(a),1.0+.032*-np.cos(a)-.028*ss(.6,1,np.cos(a)),-.005+.150*np.cos(a)],1); R=np.where((np.cos(a)>.2)[:,None],cola(corp,R,.016,3),R); M.tubo(R,.027,c1,k=14,fecha=True,fora=np.tile(A(0,1,0),(120,1)),acha=1.15); P.geo('OrlaCapuz',M,'felpa')
    M=Malha(); M2=Malha()
    for s in(1,-1):
        X=lisa([(s*.042,.965,.17),(s*.050,.93,.19),(s*.046,.885,.19),(s*.054+.006,.835,.19)],22); Q=cola(ft,X,.0055); M.tubo(Q,.0062,(.93,.93,.95),k=8); M2.tubo([Q[-1]+A(0,.004,0),Q[-1]+A(0,-.022,0)],.0072,(.8,.82,.86),k=8); an=np.linspace(0,2*np.pi,16,endpoint=False); h=cola(ft,A([(s*.042,.965,.17)]),.004)[0]; M2.tubo(np.stack([h[0]+.011*np.cos(an),h[1]+.011*np.sin(an),np.full(16,h[2])],1),.0032,(.8,.82,.86),k=6,fecha=True)
    P.geo('Cordoes',M,'malha'); P.geo('Ilhos',M2,'metal')
    # bolso canguru com espessura
    def bol(p): x,y=np.abs(p[...,0]),p[...,1]; e=np.maximum(np.maximum(y-.675,.560-y),x-(.165-.9*np.clip(y-.605,0,1))); return np.where(p[...,2]>.03,smax(np.abs(ft(p)-.003)-.009,e,.010),.05)
    P.sdf('Bolso',bol,(-.2,.53,.02),(.2,.70,.27),.0045,fatia(0,c1*1.03),'felpa'); M=Malha(); g=lambda p:ft(p)-.012
    B=[(-.155,.572),(-.155,.606),(-.094,.664),(.094,.664),(.155,.606),(.155,.572)]; Q=[]; [Q.extend(np.linspace((*a_,.2),(*b_,.2),24,endpoint=False)) for a_,b_ in zip(B[:-1],B[1:])]; M.pesponto(g,cola(g,A(Q)),c1*1.9+.05,.013,.0085,.0016)
    for s in(1,-1): M.pesponto(ft,[(s*(.236+.02*math.sin(t*3.1)),.985-.17*t,.10+.05*math.sin(t*3)) for t in np.linspace(0,1,20)],c1*1.7+.04,.013,.0085,.0015)
    P.geo('PespontoH',M,'linha',False); calca(P,seq,um(seq,'Calca')['corf'](np.array([[0,.45,.1]]))[0],'ganga',(.62,.62,.68),False); sapatos(P,seq,'couroc',(.35,.2,.12),(.85,.7,.5)); resto(P,seq,{'Mao':'pele','RK_Cartao':'plast','RK_CartaoBanda':'plast'})
    M=Malha(); ff=[p for p in d['todas'] if re.match('RK_Fita',p['n'])]
    for s in(1,-1):
        X=A([p['T'] for p in ff if p['T'][0]*s>=-.004]); X=X[np.argsort(-X[:,1])]*A(2.5,1,1)
        if len(X)>2: Q=cola(ft,lisa(X,24),.004); M.tubo(Q,.0085,cor('rk_mjc_fita'),k=8,fora=grad(ft,Q),acha=.3)
    P.geo('Fita',M,'malha'); M=Malha(); hc=lambda q:ell(q,(0,1.35,0),(.36,.34,.33))
    for s in(1,-1): Q=lisa([(s*.212,1.432,.300),(s*.240,1.432,.282),(s*.262,1.430,.250)],20); M.tubo(Q,.0125,(.05,.05,.06),k=8,acha=1.)
    P.geo('Haste',M,'plast')
    # cabelo: massa cheia + madeixas que escorrem por cima
    rosto57.junta(P,rosto57.rosto('contente',**CARA[15])); import penteado59 as P9; P9.comprido(P,A(.84,.26,.12),fundo=.80,franja='lado',onda=.20,nb=26,amp=.020,atras=.74); return dict(tira='^Capuz|^Gola|Cordao|HD_Costura|RK_Fita|Haste'+rosto57.TIRA,sup=('Camisola',))
def crst(x): return (1-np.abs(np.sin(x)))**1.6
def larga(seq,f0=1.0,f1=1.34):
    """calças de perna larga (abrem do joelho para baixo)"""
    m=dict(um(seq,'Calca')); L=P57().livres(m['f']); pe=L['perna']; anc=L['anc']; kl=P57().livres(pe).get('kl',1.)
    def perna(p,s,r0,topo=.55): y=p[...,1]; k=1+.16*ss(.40,.10,y); c=s*.122*kl; q=np.stack([c+(p[...,0]-c)/k,y,(p[...,2]-.012)/k+.012],-1); return smax(pe(q,s,.98,topo),(.014-p[...,0]*s),.02)
    def f(p): return smin(smin(perna(p,1,None),perna(p,-1,None),.012),anc(p),.05)
    return [dict(m,f=f,lo=m['lo']-A(.05,0,.05),hi=m['hi']+A(.05,0,.05)) if x['nome']=='Calca' else x for x in seq]
# ================================================================ SANTOS: t-shirt + casaco de cabedal aberto + calças rasgadas + botas + caracóis
@traje(12)
def santos(P,seq,d):
    r=np.random.default_rng(12); m=um(seq,'Tronco'); cb=um(seq,'Blusa'); cb=cb['corf'](np.zeros((1,3)))[0]; cj=A(.135,.130,.140); corp,yb,ft=tshirt(P,seq,cb*.9+.03,amp=.010,nome='Camisola'); lo,hi=m['lo'],m['hi']; gola(P,corp,cb*.8+.03,(.125,.115),.026,.011)
    y0=.555; DT=P57().dobra_torso; ab=lambda y:.050+.075*ss(.66,.99,y)+.030*ss(.62,.55,y)
    def fora(p): y=p[...,1]; return corp(p)-.020-.004*ss(.75,.56,y)-DT(p,.011,y0,2.)
    def casaco(p): y=p[...,1]; b=fora(p); e=smax(b,-(b+.020),.006); return smax(smax(e,np.maximum(y0-y,y-1.03),.010),np.where(p[...,2]>0,ab(y)-np.abs(p[...,0]),-.1),.010)
    P.sdf('Casaco',casaco,(lo[0]-.07,y0-.03,lo[2]-.08),(hi[0]+.07,1.07,hi[2]+.08),.0048,fatia(0,cj),'couro')
    def forro(p): y=p[...,1]; b=fora(p)+.017; e=smax(b,-(b+.007),.003); return smax(smax(e,np.maximum(y0+.03-y,y-1.02),.006),np.where(p[...,2]>0,ab(y)-.016-np.abs(p[...,0]),-.1),.004)
    P.sdf('Forro',forro,(lo[0]-.05,y0-.03,lo[2]-.06),(hi[0]+.05,1.06,hi[2]+.06),.0046,fatia(0,(.72,.06,.10)),'plast')
    def lapela(p):
        x,y=np.abs(p[...,0]),p[...,1]; g=ab(y); w=.105*ss(.735,.915,y)*ss(1.06,.93,y)+.004; e=np.maximum(np.maximum(g-.010-x,x-g-w),np.maximum(.735-y,y-1.0)); bic=np.abs(y-.925+ (x-g)*.35)-.0075; e=np.maximum(e,-np.where(x>g+.045,bic,.02)); return np.where(p[...,2]>.02,smax(np.abs(fora(p)-.012)-.0085,e,.008),.05)
    P.sdf('Lapela',lapela,(-.27,.70,.0),(.27,1.03,.30),.0042,fatia(0,cj*1.15),'couro')
    n=70; a=np.linspace(math.radians(48),math.radians(312),n); B=np.stack([.165*np.sin(a),np.full(n,1.1),-.01+.155*np.cos(a)],1); B=cola(fora,B,.0,12,d=(0,1,0)); ra=nrm(np.stack([np.sin(a),0*a,np.cos(a)],1)); h=.070*np.minimum(1,np.minimum(np.arange(n),np.arange(n)[::-1])/9+.35); M=Malha(); pr=((0,-.12),(.010,.5),(.004,1.),(.016,1.10),(.034,.85),(.044,.35),(.030,.1),(.012,-.12)); k=len(pr); V=np.stack([B+ra*u+A(0,1,0)*(v*h)[:,None] for u,v in pr],1).reshape(-1,3); M.junta(V,[(i*k+j,i*k+(j+1)%k,(i+1)*k+(j+1)%k,(i+1)*k+j) for i in range(n-1) for j in range(k)]+[tuple(range(k)),tuple(range((n-1)*k,n*k))],cj*1.1); P.geo('GolaCasaco',M,'couro')
    def cinto(p): y=p[...,1]; b=fora(p)-.010; e=smax(b,np.abs(y-y0-.020)-.020,.007); return smax(smax(e,-(b+.016),.004),np.where(p[...,2]>0,ab(y)+.004-np.abs(p[...,0]),-.1),.006)
    P.sdf('Cinto',cinto,(lo[0]-.08,y0-.03,lo[2]-.09),(hi[0]+.08,y0+.07,hi[2]+.09),.0046,fatia(0,cj*1.1),'couro')
    for s in(1,-1):
        fio_dente(P,fora,[(s*(ab(y)+.010),y,.17) for y in np.linspace(y0+.05,.74,14)]); fio_dente(P,fora,[(s*(.135+.075*t),.625+.085*t,.16) for t in np.linspace(0,1,8)],nome='FechoBolso')
    M=Malha(); g2=lambda p:fora(p)-.0205; cs=A(.36,.36,.40)
    for s in(1,-1):
        M.pesponto(fora,[(s*(.250+.02*math.sin(t*3.1)),1.0-.18*t,.10+.05*math.sin(t*3)) for t in np.linspace(0,1,20)],cs,.013,.0085,.0016); M.pesponto(fora,[(s*x,.905-.018*math.cos(x*9),-.2) for x in np.linspace(0,.21,20)],cs,.013,.0085,.0016); M.pesponto(fora,[(s*(.10+.02*math.sin(t*3)),.60+.29*t,-.2) for t in np.linspace(0,1,24)],cs,.013,.0085,.0016)
    P.geo('PespontoC',M,'linha',False); mangas(P,seq,cj,'couro',.015,.012)
    for k in range(2):
        mg=um(seq,'Manga',k); L=P57().livres(mg['f']); g=L['manga']; inv=P57().livres(g)['inv']
        def pu(p,inv=inv): q=inv(p); y=q[...,1]; return smax(np.hypot(q[...,0],q[...,2])-.082,np.abs(y+.318)-.017,.007)
        P.sdf('Punho',pu,mg['lo']-.03,mg['hi']+.03,.0044,fatia(0,cj*1.1),'couro')
    cc=A(.085,.09,.11); f,kl=calca(P,larga(seq),cc,'ganga',(.36,.37,.42),False,yb=.075,rasgao=True); L=P57().livres(um(larga(seq),'Calca')['f']); perna=L['perna']; pl=cor('santos_pele')
    P.sdf('Joelho',lambda p:smax(np.minimum(perna(p,1,None),perna(p,-1,None))+.016,np.abs(p[...,1]-.355)-.06,.01),(-.32,.28,-.2),(.32,.43,.2),.006,fatia(0,pl),'pele'); M=Malha()
    for s in(1,-1):
        for k in range(6): y=.334+k*.0072; X=np.stack([s*.118*kl+np.linspace(-.05,.05,9),y+.004*np.sin(np.linspace(0,3.1,9)+k),np.full(9,.14)],1); M.tubo(cola(lambda p:np.minimum(perna(p,1,None),perna(p,-1,None)),X,.001),.0024,(.72,.73,.78),k=5)
    P.geo('Fios',M,'linha'); resto(P,seq,{'Mao':'pele','Fivela':'metal','RK_CruzV':'metal'}); sapatos(P,seq,'couro',(.10,.10,.11),(.36,.36,.4))
    rosto57.junta(P,rosto57.rosto('malandro2',**CARA[12])); import penteado59 as P9; P9.cachos(P,A(.125,.084,.066),260,False,.040,12,.036,1.53); return dict(tira='^Gola|RK_Forro|HD_Costura|HD_Bainha|Fecho|HD_Risca|HD_Atacador|RK_Bolso|TachaCinto'+rosto57.TIRA,sup=('Camisola',),reg=[(r'Tacha','metal')])
# ================================================================ pelo a sério (Kuma)
def tufos(M,f,cf,pts,dirf,r,L=.055,W=.013,E=.006,lev=.22):
    """tufos: pontas de pelo espetadas para fora que caem na direção dirf"""
    N=grad(f,pts); D=dirf(pts); D=nrm(D-N*(D*N).sum(1,keepdims=True)); C=cf(pts)
    for p,n,d,c in zip(pts,N,D,C):
        q=nrm(d+r.normal(0,.28,3)); l=L*r.uniform(.7,1.3); k=r.uniform(.6,1.4)*lev; X=[p-n*.004,p+q*l*.35+n*l*k*.55,p+q*l*.72+n*l*k*.75,p+q*l+n*l*k*.45]; M.madeixa(X,[n]*4,W*r.uniform(.8,1.25),E,c*1.12+.02,n=5,raiz=.8,meio=.35,tom=r.uniform(-.35,.4),vinco=.0)
def espalha(f,lo,hi,n,r,ok=lambda p:np.ones(len(p),bool)):
    """pontos bem espaçados na superfície f=0"""
    lo,hi=A(lo),A(hi); R=[]; q=0
    while q<n*9 and len(R)<14: p=r.uniform(lo,hi,(n*3,3)); p=p[np.abs(f(p.astype('f4')))<.09]; p=cola(f,p); p=p[(np.abs(f(p.astype('f4')))<.004)&ok(p)]; R.append(p); q+=len(p)
    p=np.concatenate(R); from scipy.spatial import cKDTree
    area=1.; esc=[0]; T_=cKDTree(p[:1]); d=np.linalg.norm(p-p[0],axis=1)
    for _ in range(min(n,len(p))-1): i=int(d.argmax()); esc.append(i); d=np.minimum(d,np.linalg.norm(p-p[i],axis=1))
    return p[esc]
@traje(45)
@traje(44)
@traje(1)
def kuma(P,seq,d):
    sumo=um(seq,'Corpo_rk_sumo_mawashi') is not None; pata='rk_panda_preto' if um(seq,'Corpo_rk_panda_preto') else 'rk_auto_kuma_castanho'; FG=lambda q:np.full(q.shape[:-1],9.,'f4'); r=np.random.default_rng(1); S=refaz.sdf; pc={p['n']:p for p in d['todas']}; cab=[p for p in d['orig'] if re.match(r'Cabeca_K|Mancha|Orelha$|Orelha_D|Focinho|Testa|OrelhaDentro',p['n'])]
    def f(q):
        D=np.full(q.shape[:-1],9.,'f4')
        for p in cab: D=smin(D,S(p,q),.012 if 'Mancha' not in p['n'] else .004)
        return D
    def cf(v):
        v=np.asarray(v,'f4'); D=np.stack([S(p,v)-(.012 if 'Mancha' in p['n'] or 'Focinho' in p['n'] or 'Dentro' in p['n'] or 'Testa' in p['n'] else 0) for p in cab]); return np.stack([cor(p['m'])*(A(.93,.80,.58) if 'creme' in p['m'] else 1) for p in cab])[D.argmin(0)]
    P.sdf('Cabeca',f,(-.52,.94,-.45),(.52,1.90,.48),.0075,cf,'pelo'); M=Malha(); ho=[p for p in d['orig'] if re.match('Olho|Nariz|RK_Hachimaki$',p['n'])]
    livre=lambda v:np.all([S(p,v.astype('f4'))>(.050 if 'Olho' in p['n'] else .03 if 'Nariz' in p['n'] else .012) for p in ho],0)
    desc=lambda p:A(0,-1,-.0)+np.stack([p[:,0]*1.2,(p[:,1]>1.6)*1.0,np.where(p[:,2]>.2,-.5,.0)-0*p[:,0]],1)
    fac=lambda p:(p[:,2]>.24)&(p[:,1]<1.56)
    p=espalha(f,(-.52,.96,-.45),(.52,1.90,.48),4600,r,livre); z=fac(p); tufos(M,f,cf,p[~z],desc,r,.060,.0085,.0034); tufos(M,f,cf,p[z],desc,r,.024,.0060,.0026,.14); P.geo('TufosCabeca',M,'tufo')
    for m in seq:
        t={'Corpo_rk_sumo_mawashi':'cinto','Corpo_rk_auto_kuma_gi':'malha','Corpo_rk_auto_preto':'canelado0','Corpo_rk_auto_kuma_castanho':'pelo'}.get(m['nome'])
        if t: 
            if 'gi' in m['nome'][-3:]:
                g=m['f']; DT=P57().dobra_torso; fg=lambda q,g=g:g(q)-DT(q,.012,.5,1.)-.003*np.sin(q[...,1]*70+3*np.sin(q[...,0]*9))*ss(.34,.22,q[...,1]); P.sdf('Gi',fg,m['lo']-.02,m['hi']+.02,.0055,fatia(0,(.99,.98,.95)),'kimono'); FG=fg
            elif t=='cinto': g=m['f']; fg=lambda q,g=g:g(q)-.006*crst(q[...,1]*46+1.5*np.sin(np.arctan2(q[...,0],q[...,2])*3)); P.sdf('Gi',fg,m['lo']-.02,m['hi']+.02,.0055,m['corf'],'kimono'); FG=fg
            elif t!='pelo': P.sdf(m['nome'],m['f'],m['lo'],m['hi'],.006,m['corf'],'calca')
    bra=[p for p in d['orig'] if re.match(r'Perna|PePata|Braco_B',p['n'])]; mb=um(seq,'Corpo_'+pata)['f']
    def fb(q):
        D=mb(q)
        for p in bra: D=smin(D,S(p,q),.02)
        return D
    M=Malha(); cb=cor(pata); p=espalha(fb,(-.55,.02,-.3),(.55,.95,.35),2600,r,lambda v:(FG(v.astype('f4'))>.008)&(v[:,1]>.04)); P.sdf('Pernas',fb,(-.55,-.02,-.32),(.55,.98,.36),.007,fatia(0,cb),'pelo'); tufos(M,fb,lambda v:np.tile(cb,(len(v),1)),p,lambda p:np.tile(A(0,-1.,.15),(len(p),1)),r,.046,.0080,.0034,.24); P.geo('TufosCorpo',M,'tufo')
    if sumo:   # peito e barriga com pelo
        fp=um(seq,'Corpo_rk_auto_kuma_pelo')['f']; cp=cor('rk_auto_kuma_pelo'); q=espalha(fp,(-.45,.35,-.4),(.45,1.02,.4),2400,r,lambda v:FG(v.astype('f4'))>.008); P.sdf('Peito',fp,(-.5,.3,-.42),(.5,1.06,.42),.007,fatia(0,cp),'pelo'); M=Malha(); tufos(M,fp,lambda v:np.tile(cp,(len(v),1)),q,lambda p:np.tile(A(0,-1.,.1),(len(p),1)),r,.046,.0085,.0034,.22); P.geo('TufosPeito',M,'tufo'); return dict(tira=r'^Cabeca_K|^Mancha|^Orelha|^Focinho|^Testa|^Perna|^PePata|^Braco_B|CosturaGi|Lapela|^Peito|^No$|^Ponta',sup=('Gi',),reg=[(r'Sagari','cetim'),(r'Nariz|Almofada','couro'),(r'Garra','osso'),(r'Chonmage|Boca|Filtro','cabelo0')])
    M=Malha(); g=FG
    for o in(0,.010): [M.pesponto(g,[(s*(.02+.105*t)+0,.70+.28*t+o,.2) for t in np.linspace(0,1,20)],(.70,.68,.62),.013,.0085,.0016) for s in(1,-1)]
    P.geo('PespontoG',M,'linha',False)
    return dict(tira=r'^Cabeca_K|^Mancha|^Orelha|^Focinho|^Testa|^Perna|^PePata|^Braco_B|CosturaGi',sup=('Gi',),reg=[(r'Lapela','kimono'),(r'^No$|^Ponta','calca'),(r'Hachimaki','malha'),(r'Nariz|Almofada','couro'),(r'Garra','osso'),(r'Boca|Filtro','cabelo0'),(r'Dan','metal'),(r'Bambu|Folha','plast'),(r'Peito|Pescoco','pelo')])
# ================================================================ ANIMATRONIC: pele de borracha rachada, metal ferrugento, roupa suja e cosida
@traje(3)
def animatronic(P,seq,d):
    r=np.random.default_rng(3); S=refaz.sdf; DT=P57().dobra_torso; F={}
    for m in seq:
        n=m['nome']; 
        if n.startswith('Cabelo'): continue
        t='ferro:.9' if 'metal' in n else 'latex' if 'pele' in n else 'sujo'; g=m['f']; f=(lambda q,g=g:g(q)-DT(q,.012,.55,3.)) if 'tshirt' in n else (lambda q,g=g:g(q)-.0045*crst(q[...,1]*42+2*np.sin(q[...,0]*11))) if 'calca' in n else g; F[n]=f; P.sdf('Camisola' if 'tshirt' in n else n,f,m['lo']-.02,m['hi']+.02,.0055,m['corf'],t)
    ft=F['Corpo_rk_auto_anim_tshirt']; M=Malha(); ci=(.75,.70,.58)
    for x0,y0,a0,n in((.10,.86,-50,7),(-.13,.66,30,6),(.02,.62,-15,5)):   # remendos cosidos à mão em X
        ca,sa=math.cos(math.radians(a0)),math.sin(math.radians(a0))
        for k in range(n):
            c=A(x0+ca*(k-n/2)*.024,y0+sa*(k-n/2)*.024,.22)
            for s in(1,-1): X=cola(ft,[c+A(-sa*u*.016+ca*s*u*.008,ca*u*.016+sa*s*u*.008,0) for u in(-1,-.3,.3,1)],.002); M.tubo(X,.0026,ci,k=5)
    P.geo('Remendos',M,'linha')
    M=Malha()
    for k in range(26):   # fiapos soltos na bainha
        a=k*2*np.pi/26+r.uniform(-.1,.1); p=cola(ft,A([(.4*math.sin(a),.555,.3*math.cos(a))]),.0)[0]; L=r.uniform(.02,.06); M.tubo(lisa([p,p+A(r.uniform(-.01,.01),-L*.5,.004),p+A(r.uniform(-.02,.02),-L,r.uniform(-.01,.01))],6),.0018,(.16,.33,.30),k=4)
    P.geo('Fiapos',M,'linha'); hb=next(p for p in d['todas'] if p['n']=='Cabelo'); H=Cabeca((-.065,1.385,.015),(.378,.352,.352)); ck=A(.20,.115,.080); M=Malha()
    P.sdf('Base',lambda p:smax(ell(p,(-.065,1.385,.015),(.376,.350,.350)),1.44+.10*ss(.05,.34,p[...,2])-.10*ss(.0,-.3,p[...,2])-p[...,1]-.18*(p[...,0]+.06),.012),(-.5,1.2,-.4),(.36,1.8,.42),.007,fatia(0,ck*.5),'cabelo0')
    for k in range(34): fi=60+(k%17)*240/16+(7 if k>16 else 0); M.madeixa(*H.fio(34 if k<17 else 14,fi,(88 if k<17 else 64)+7*math.sin(k*2),fi+r.uniform(-10,10),(.022,.044,.028),onda=.020,fase=k,bico=(r.uniform(-.03,.03),-.01,-.01)),.046,.018,ck*.9,tom=r.uniform(-.6,.4),torce=r.uniform(-.6,.6))
    q=0
    for k in range(74):
        u=(k+.5)/74; a=math.degrees(math.acos(1-u*.58)); f=math.degrees(k*2.399963)%360; f=f-360 if f>180 else f; p,_=H.pt(a,f)
        if np.linalg.norm(p-A(.09,1.69,.10))<.125 or r.random()<.10: continue   # falha: vê-se o endoesqueleto
        caracol(M,H,a,f,ck*(1+.35*r.random()),r,r=.030+.014*r.random(),voltas=1.3+.8*r.random(),alto=.05+.035*r.random(),W=.022,E=.013)
    P.geo('Madeixas',M,'cabelo'); return dict(tira='^Cabelo|Caracol|HD_Costura|HD_Bainha$|HD_Gola|HD_Punho',sup=('Camisola',),reg=[(r'Pupila','lente'),(r'Orbita|Buraco|Costura|Rasgao|^Boca','cabelo0'),(r'^Dente','osso'),(r'Fio','plast'),(r'Laco','veludo'),(r'Cabeca|Orelha|Maxilar|Dedo|Polegar','latex'),(r'Osso|Garra|Joelho|Cotovelo|Ombro|Parafuso|Endo|Partido|Pescoco|Dobradica','ferro:.9'),(r'Braco_B|BainhaCalca','sujo')])
# ================================================================ DINO: escamas grandes, barriga com pregas, boné de tecido
@traje(5)
def dino(P,seq,d):
    for m in seq:
        n=m['nome']; g=m['f']
        if 'barriga' in n: P.sdf(n,lambda q,g=g:g(q)-.007*crst(q[...,1]*34),m['lo']-.01,m['hi']+.01,.006,m['corf'],'barriga')
        else: P.sdf(n,g,m['lo'],m['hi'],.0065,m['corf'],'escama:g' if 'azul' in n else 'escama:p')
    S=refaz.sdf; pc=[p for p in d['todas'] if p['n'] in('Bone',)]; bo=pc[0]; M=Malha(); fb=lambda q:S(bo,q); T0=bo['T']
    for k in range(6):   # gomos do boné, com costura dupla
        a=k*math.pi/3
        for o in(-.05,.05): X=[T0+A(math.sin(a+o*(1.2-t))*.31*math.sin(t*1.45),.16*math.cos(t*1.45),math.cos(a+o*(1.2-t))*.31*math.sin(t*1.45)) for t in np.linspace(.15,1,26)]; M.pesponto(fb,cola(fb,A(X)),(.80,.55,.05),.016,.010,.0020)
    pa=next(p for p in d['todas'] if p['n']=='Pala'); fp=lambda q:S(pa,q)
    for e in(.88,.76): X=[pa['T']+A(.22*e*math.sin(t),.03,.15*e*math.cos(t)) for t in np.linspace(-1.9,1.9,50)]; M.pesponto(fp,cola(fp,A(X),0,8,d=(0,1,0)),(.80,.55,.05),.016,.010,.0020)
    P.geo('CosturaBone',M,'linha',False)
    return dict(sup=('Corpo_rk_auto_dino_azul',),reg=[(r'Bone|Pala|Botao','bone'),(r'^Dente','osso'),(r'Espinho|Garra','chifre'),(r'RiscaBarriga','barriga'),(r'Oculos|Haste','plast'),(r'Lente|Narina','lente'),(r'Boca','lente'),(r'FioOuro','metal'),(r'Cranio|Focinho|Maxilar|Braco|Mao|Dedo|Polegar','escama:g'),(r'Mancha','escama:p')])
# ================================================================ MAGMA (2.ª volta): o mesmo boneco, cor dele, placas grandes e limpas com lava viva nas juntas; cara lisa
@traje(13)
def magma(P,seq,d):
    S=refaz.sdf; pc=lambda n:[p for p in d['todas'] if p['n']==n]; ct,fo=pc('Cabeca')[0],pc('Focinho')[0]; tom={'Corpo_rk_auto_mg_rocha':A(.36,.135,.10),'Corpo_rk_auto_mg_rocha_esc':A(.22,.085,.075),'Corpo_mg_rocha_luz':A(.47,.20,.145)}
    def placas(n,g,lo,hi,c,cel,w,esp,sem,mas=None):
        lo,hi=A(lo)-.03,A(hi)+.03; P.sdf(n+'_nucleo',lambda q:g(q)+.006,lo,hi,.009,fatia(0,(1.,.40,.06)),'lava2')
        def f(q): v=refaz.veia(q,cel,w,sem); v=v if mas is None else v+mas(q); return smax(g(q)-esp,-v,.020)
        P.sdf(n,f,lo,hi,.0058,fatia(0,c),'pedra3')
    nu=A(next(p for p in d['todas'] if p['n']=='RK_Nucleo')['T'])   # o anel do peito fica à vista: as placas param à volta dele
    livre=lambda f:(lambda q:smax(f(q),.105-np.linalg.norm(q-nu,axis=-1),.015) if 0 else f(q)+.020*ss(.135,.095,np.linalg.norm(q-nu,axis=-1)))
    for m in seq: placas(m['nome'],livre(m['f']),m['lo'],m['hi'],tom[m['nome']],.235,.0085,.016,3)
    g=lambda q:smin(S(ct,q),S(fo,q),.02)
    placas('Cabeca',lambda q:S(ct,q),(-.42,.92,-.36),(.42,1.62,.36),tom['Corpo_rk_auto_mg_rocha'],.26,.0080,.006,9,lambda q:.09*ss(-.02,.10,q[...,2])*ss(1.62,1.50,q[...,1]+.0*q[...,0]))
    P.sdf('Focinho',lambda q:S(fo,q)-.004,(-.42,.95,-.05),(.42,1.32,.46),.0058,fatia(0,tom['Corpo_mg_rocha_luz']),'pedra3')
    return dict(tira='^Cabeca$|^Focinho$|^Fenda|RK_Fenda',sup=('Corpo_rk_auto_mg_rocha',),reg=[(r'Espinho|Coroa','chifre'),(r'NucleoAnel','obsid'),(r'RK_Nucleo$|Escorre','lava2'),(r'Dedo|Nodulo|Sobrancelha','pedra3'),(r'Boca|Narina','cabelo0'),(r'Ponto','osso')])
