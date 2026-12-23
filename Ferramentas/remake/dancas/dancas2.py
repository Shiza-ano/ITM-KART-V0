"""Danças novas (23/12, noite). Cada dança é uma lista de POSES de corpo inteiro com tempo certo na música, mais camadas contínuas (balanço, ombros,
cabeça). Coreografias originais, com passos sociais conhecidos (running man, top rock, vira, krump...). Usa a ik() do danca.py.
python3 dancas2.py ver nome... | tudo [--id N]     |   python3 danca.py gravar  (junta estas com a CAPOEIRA e grava)"""
import math,numpy as np,coreo as M,danca as M2
from coreo import A,BASE
def esp(d): x={k:d[k] for k in d if k in('m','e')}; return {**M.esp({k:v for k,v in d.items() if k not in('m','e')}),**x}
S=lambda x:math.sin(2*math.pi*x); C=lambda x:math.cos(2*math.pi*x); clamp=lambda x:max(0.,min(1.,x))
def suave(u): u=clamp(u); return u*u*(3-2*u)
def bate(u): u=clamp(u); v=u*u*(3-2*u); return v+.13*math.sin(math.pi*v)*v     # chega depressa, passa um bocadinho e assenta
class D2:
    volta=False
    def __init__(s,nome,ind,bpm,n,poses,camada=None,mov=.45,e=bate,**base):
        s.nome,s.ind,s.bpm,s.n,s.mov,s.e,s.camada=nome,ind,bpm,n,mov,e,camada; b={**BASE,**{k:np.atleast_1d(np.array(v,float)) for k,v in base.items()}}; s.P=[]
        for p in sorted(poses,key=lambda p:p[0]):
            d=p[1]; q={**b,**{k:np.atleast_1d(np.array(v,float)) for k,v in d.items() if k not in('m','e')}}; s.P.append((p[0],q,d.get('m',mov),d.get('e',e)))
    def cru(s,t):
        t%=s.n; P=s.P; n=len(P); i=max([j for j in range(n) if P[j][0]<=t+1e-9],default=n-1); k=(i+1)%n
        t1=P[k][0]+(s.n if k<=i else 0); tt=t+(s.n if t<P[i][0] else 0); m=min(max(P[k][2],.2+.0022*s.bpm)*1.12,t1-P[i][0]); r={}
        for q in BASE:
            atr=.05 if q=='cab' else .035 if q in('mE','mD') else 0     # cabeça e mãos chegam um nada depois do corpo
            u=(tt-atr-(t1-m))/m; a,b=P[i][1][q],P[k][1][q]
            if q=='pr': a=a+360*np.round((b-a)/360) if not s.volta else a
            r[q]=a+(b-a)*(P[k][3](u) if u>0 else 0)
        # com volta: a pose seguinte pode ter 360 a mais; no fim do ciclo é a mesma
        return r
    def pose(s,t):
        c={k:v.copy() for k,v in s.cru(t).items()}
        if s.camada: s.camada(t%s.n,c)
        return M.ik(c)
def par(t,meio,d): return [(t,d),(t+meio,esp(d))]
X=[]
# atalhos de mãos (referencial do peito): cima, lado, frente, anca, peito, cara, baixo
UP=lambda s,x=.44,y=.72,z=.06:(s*x,y,z)
def maos(e,d,pe=None,pd=None):
    r=dict(mE=e,mD=d)
    if pe: r['pE']=pe
    if pd: r['pD']=pd
    return r
ANCA=dict(mE=(-.30,-.02,.12),mD=(.30,-.02,.12),pE=(-1,.1,-.5),pD=(1,.1,-.5)); CRUZ=dict(mE=(.12,.17,.30),mD=(-.12,.22,.34),pE=(-1,-.4,.2),pD=(1,-.4,.2))
# ---- 0 CHEGUEI: entra a gingar, abre os braços, salto com volta, aterra de braços cruzados e acena com a cabeça
def cheg(t,c):
    c['pel'][1]-=.02*(.5+.5*C(t))
    if t<4: c['tr'][2]+=5*S(t/2)
    if t>=6.2: k=max(0,math.sin(math.pi*((t-6.2)/.9%1))); c['cab'][0]+=15*k; c['tr'][0]+=4*k
X.append(D2('cheguei',0,104,8,[
 (0,dict(pel=(-.07,-.05,0),fD=(.17,.0,.20),fE=(-.15,0,-.08),tr=(-6,-16,8),cab=(-6,14,-6),mE=(-.40,.02,.22),mD=(.44,-.02,-.16),pD=(.4,-.2,-1))),
 (1,esp(dict(pel=(-.07,-.05,0),fD=(.17,.0,.20),fE=(-.15,0,-.08),tr=(-6,-16,8),cab=(-6,14,-6),mE=(-.40,.02,.22),mD=(.44,-.02,-.16),pD=(.4,-.2,-1)))),
 (2,dict(pel=(0,-.13,0),fE=(-.22,0,0),fD=(.22,0,0),yE=-24,yD=24,tr=(16,0,0),cab=(4,0,0),mE=(-.10,.20,.30),mD=(.10,.20,.30),pE=(-1,-.2,0),pD=(1,-.2,0))),
 (3,dict(pel=(0,-.02,0),fE=(-.24,0,0),fD=(.24,0,0),yE=-20,yD=20,tr=(-12,0,0),cab=(-14,0,0),mE=(-.60,.52,.10),mD=(.60,.52,.10))),
 (4,dict(m=.6,pel=(0,-.20,0),fE=(-.18,0,0),fD=(.18,0,0),tr=(20,24,0),cab=(-4,-10,0),mE=(-.30,-.02,.26),mD=(.46,.0,-.20),pD=(.4,-.2,-1))),
 (4.7,dict(m=.7,e=clamp,pel=(0,.30,0),pr=(0,-180,0),solto=1,fE=(-.13,.14,-.10),fD=(.13,.12,-.06),tr=(0,-10,0),mE=(-.20,.12,.28),mD=(.20,.12,.28))),
 (5.4,dict(m=.7,e=clamp,pel=(0,-.20,0),pr=(0,-360,0),fE=(-.26,0,0),fD=(.26,0,0),yE=-26,yD=26,tr=(16,0,0),cab=(6,0,0),mE=(-.54,.14,.14),mD=(.54,.14,.14))),
 (6.2,dict(m=.5,pel=(0,-.03,-.02),pr=(0,-360,0),fE=(-.24,0,0),fD=(.24,0,0),yE=-26,yD=26,tr=(-7,0,0),cab=(-4,0,0),**CRUZ)),
 (7.4,dict(pel=(0,-.03,-.02),pr=(0,-360,0),fE=(-.24,0,0),fD=(.24,0,0),yE=-26,yD=26,tr=(-7,0,0),cab=(-4,0,0),**CRUZ))],cheg)); X[-1].volta=True
# ---- 3 TOP ROCK: passo cruzado com os braços a abrir, desce ao chão e dá pernadas apoiado nas mãos
r1=dict(pel=(-.04,-.03,0),fE=(-.10,0,-.02),fD=(-.12,.10,.34),yD=-10,tr=(8,16,-6),cab=(0,-10,4),mE=(-.62,.42,-.02),mD=(.62,.42,-.02),pE=(0,-1,-.2),pD=(0,-1,-.2))
r2=dict(pel=(0,-.09,0),fE=(-.17,0,0),fD=(.17,0,0),tr=(12,0,0),mE=(.08,.20,.32),mD=(-.08,.12,.30),pE=(-1,-.3,0),pD=(1,-.3,0))
cx=dict(m=.6,pel=(0,-.36,-.06),fE=(-.19,0,.10),fD=(.19,0,.10),tr=(46,0,0),cab=(-34,0,0),mun=1,mE=(-.24,.09,.40),mD=(.24,.09,.40),pE=(-1,0,-.4),pD=(1,0,-.4))
pk=lambda y:dict(m=.38,pel=(-.06,-.30,-.14),fE=(-.16,0,.02),fD=(.36,.12,.42),yD=20,tr=(20,-14,14),cab=(-16,14,-10),mun=1,mE=(-.40,.07,-.24),mD=(.46,.86,.16),pE=(-.6,0,-1),pD=(1,-.3,0))
X.append(D2('toprock',3,118,8,[(0,r1),(.75,r2),(1.25,esp(r1)),(2,esp(r2)),(2.5,r1),(3.25,r2),(4,cx),(4.75,pk(0)),(5.5,cx),(6.25,esp(pk(0))),(7,cx),(7.5,dict(pel=(0,.04,0),fE=(-.16,.05,0),fD=(.16,.05,0),tr=(-6,0,0),mE=(-.52,.30,.1),mD=(.52,.30,.1)))],lambda t,c:c['pel'].__setitem__(1,c['pel'][1]-(.02*(.5+.5*C(t)) if t<3.4 else 0))))
# ---- 5 VIRA DO MINHO: braços no ar em arco, saltinhos com o joelho a subir, meia volta para cada lado e volta inteira no fim
def vira(t,c):
    p=t%1; k=int(t)%2; h=math.sin(math.pi*p); s=-1 if k else 1; q,o=('D','E') if s>0 else ('E','D')
    c['pel'][:]=A(s*-.05,.10*h-.045,0); c['f'+o]=A(-s*.09,.075*h,0); c['f'+q]=A(s*.12,.12+.16*h,.20*h+.06)
    giro=np.interp(t,[0,3,4,7,8],[0,0,0,360,360]); lado=25*S(t/4) if t<4 else 0; c['pr'][:]=A(0,giro+lado,0); y=np.interp(t,[0,3,4,7,8],[0,0,0,360,360])+lado; c['yE']=A(-8+y); c['yD']=A(8+y)
    a=math.radians(y); R=np.array([[math.cos(a),0,math.sin(a)],[0,1,0],[-math.sin(a),0,math.cos(a)]])
    for f in('fE','fD'): c[f]=R@c[f]
    c['pel'][:]=R@c['pel']; w=.09*S(t/2); est=.03*abs(S(t))   # os braços balançam para o lado do pé que sobe, os dedos estalam
    c['mE'][:]=A(-.44+w,.70-w*.9+est,.10); c['mD'][:]=A(.44+w,.70+w*.9+est,.10); c['pE'][:]=A(-1,.1,-.2); c['pD'][:]=A(1,.1,-.2); c['tr'][:]=A(-3,8*s*h,s*6*h); c['cab'][:]=A(-4,-10*s*h,-s*8*h)
X.append(D2('vira',5,132,8,[(0,{})],vira)); X[-1].volta=True
# ---- 6 SHUFFLE: 4 tempos de running man, 4 tempos a deslizar de lado em T
def shu(t,c):
    if t<4:
        u=t%2.; f=lambda w:(.20-.40*w/1.45) if w<1.45 else (-.20+.40*(w-1.45)/.55); h=lambda w:0 if w<1.35 else .27*math.sin(math.pi*(w-1.35)/.65)
        for q,o,s in(('E',0.,-1),('D',1.,1)): w=(u+o)%2.; c['f'+q]=A(s*.11,h(w),f(w)); c['y'+q]=A(s*5)
        c['pel'][:]=A(0,.055*abs(math.sin(math.pi*t))-.05,.02); k=S(t/2+.12); c['mE'][:]=A(-.33,.10+.18*k,.20+.10*k); c['mD'][:]=A(.33,.10-.18*k,.20-.10*k); c['tr'][:]=A(13,15*k,0); c['cab'][:]=A(-7+5*C(t),-12*k,0)
    else:
        w=(t-4); d=1 if w<2 else -1; z=w%2; x=d*(-.26+.26*z) if w<2 else d*(-.26+.26*z); k=C(z); j=.5-.5*k   # pé de apoio roda calcanhar/bico, o outro bate fora e dentro
        x=d*(-.24+.24*z); a='E' if d>0 else 'D'; b='D' if d>0 else 'E'
        c['pel'][:]=A(x,-.07+.03*j,0); c['f'+a]=A(x-d*.08,0,0); c['y'+a]=A(d*30*k); c['f'+b]=A(x+d*(.12+.26*(1-j)),.17*j,.05); c['y'+b]=A(d*(35-45*j))
        c['tr'][:]=A(6,d*10*k,-d*(10-14*j)); c['cab'][:]=A(-2,-d*12,d*8); c['m'+b]=A(d*(.40+.24*(1-j)),.10+.38*(1-j),.12); c['m'+a]=A(-d*(.36),.06+.10*j,.22)
X.append(D2('shuffle',6,128,8,[(0,{})],shu))
# ---- 7 KRUMP: pisa com força, peito a bater, braços a varrer por cima da cabeça
st=dict(m=.42,pel=(-.05,.02,0),fE=(-.18,0,0),fD=(.20,.34,.16),tr=(-12,-14,8),cab=(-8,6,-4),mE=(-.50,.02,.16),mD=(.42,.74,-.04),pD=(1,.2,-.4))
sl=dict(m=.2,pel=(.05,-.19,.02),fE=(-.23,0,-.02),fD=(.25,0,.08),yE=-24,yD=24,tr=(30,16,-4),cab=(-14,-6,0),mE=(-.52,.18,-.12),mD=(.10,-.02,.40),pE=(-.6,.4,-1),pD=(1,.2,0))
cp=lambda k:dict(m=.18,pel=(0,-.13,.05 if k else -.04),fE=(-.24,0,0),fD=(.24,0,0),yE=-22,yD=22,tr=(-20 if k else 20,0,0),cab=(8 if k else -10,0,0),mE=(-.48 if k else -.26,.16 if k else .10,-.06 if k else .30),mD=(.48 if k else .26,.16 if k else .10,-.06 if k else .30),pE=(-1,.2,-.6),pD=(1,.2,-.6))
X.append(D2('krump',7,100,8,[(.5,st),(1,sl),(1.5,cp(1)),(1.75,cp(0)),(2,cp(1)),(2.5,esp(st)),(3,esp(sl)),(3.5,cp(1)),(3.75,cp(0)),(4,cp(1)),
 (4.5,dict(m=.4,pel=(0,-.06,0),fE=(-.24,0,0),fD=(.24,0,0),tr=(-14,-30,0),cab=(-6,20,0),mE=(-.36,.74,.04),mD=(.36,.74,.04))),(5,dict(m=.22,pel=(0,-.24,.02),fE=(-.27,0,0),fD=(.27,0,0),yE=-28,yD=28,tr=(40,24,0),cab=(-18,-10,0),mE=(-.10,-.06,.40),mD=(.30,-.06,.36))),
 (5.5,dict(m=.4,pel=(0,-.06,0),fE=(-.24,0,0),fD=(.24,0,0),tr=(-14,30,0),cab=(-6,-20,0),mE=(-.36,.74,.04),mD=(.36,.74,.04))),(6,dict(m=.22,pel=(0,-.24,.02),fE=(-.27,0,0),fD=(.27,0,0),yE=-28,yD=28,tr=(40,-24,0),cab=(-18,10,0),mE=(-.30,-.06,.36),mD=(.10,-.06,.40))),
 (6.5,dict(m=.35,pel=(0,.22,0),fE=(-.24,.26,-.05),fD=(.24,.26,-.05),tr=(-14,0,0),cab=(-10,0,0),mE=(-.56,.52,-.05),mD=(.56,.52,-.05))),(7,dict(m=.28,pel=(0,-.24,0),fE=(-.28,0,0),fD=(.28,0,0),yE=-28,yD=28,tr=(30,0,0),cab=(-16,0,0),mE=(-.48,.04,.22),mD=(.48,.04,.22),pE=(-1,.3,-.3),pD=(1,.3,-.3)))]))
# ---- 8 VOGUE: uma pose por tempo, seca, com as mãos a emoldurar a cara; passagem em afundo e queda ao chão com a perna no ar
V=lambda **k:dict(m=.22,**k)
X.append(D2('vogue',8,116,16,[
 (0,V(pel=(.05,-.02,0),fE=(-.20,0,.06),fD=(.11,0,0),tr=(-4,-12,-8),cab=(-4,10,6),mE=(-.42,.56,.16),mD=(.30,-.02,.12),pE=(-1,.2,0),pD=(1,.1,-.5))),
 (1,V(pel=(.05,-.02,0),fE=(-.20,0,.06),fD=(.11,0,0),tr=(-4,-12,-8),cab=(-8,-24,6),mE=(-.30,.78,.05),mD=(.30,-.02,.12),pE=(-1,.2,0),pD=(1,.1,-.5))),
 (2,V(pel=(-.05,-.02,0),fE=(-.11,0,0),fD=(.20,0,.06),tr=(-4,12,8),cab=(-4,-10,-6),mD=(.42,.56,.16),mE=(-.30,-.02,.12),pD=(1,.2,0),pE=(-1,.1,-.5))),
 (3,V(pel=(-.05,-.02,0),fE=(-.11,0,0),fD=(.20,0,.06),tr=(-4,12,8),cab=(-8,24,-6),mD=(.30,.78,.05),mE=(-.30,-.02,.12),pD=(1,.2,0),pE=(-1,.1,-.5))),
 (4,V(pel=(-.16,-.17,0),fE=(-.30,0,0),fD=(.30,0,0),yE=-40,yD=10,tr=(0,0,16),cab=(0,-30,-8),mE=(-.62,.36,0),mD=(.62,.36,0))),
 (5,V(pel=(-.16,-.17,0),fE=(-.30,0,0),fD=(.30,0,0),yE=-40,yD=10,tr=(0,0,16),cab=(0,30,-8),mE=(-.36,.48,.24),mD=(.36,.48,.24),pE=(-1,0,0),pD=(1,0,0))),
 (6,V(pel=(.16,-.17,0),fE=(-.30,0,0),fD=(.30,0,0),yE=-10,yD=40,tr=(0,0,-16),cab=(0,30,8),mE=(-.62,.36,0),mD=(.62,.36,0))),
 (7,V(pel=(.16,-.17,0),fE=(-.30,0,0),fD=(.30,0,0),yE=-10,yD=40,tr=(0,0,-16),cab=(0,-30,8),mE=(-.40,.70,.08),mD=(.40,.06,.24),pE=(-1,.3,0),pD=(1,0,0))),
 (8,V(pel=(0,.0,0),pr=(0,90,0),yE=81,yD=99,fE=(0,0,.12),fD=(0,0,-.12),tr=(-12,0,0),cab=(-6,-50,0),mE=(-.36,.70,.10),mD=(.32,.0,.10),pE=(-1,.2,0),pD=(1,0,-.5))),
 (9,V(pel=(0,-.10,0),pr=(0,90,0),yE=81,yD=99,fE=(.10,0,.12),fD=(-.12,0,-.12),tr=(12,0,0),cab=(-6,-50,0),mE=(-.36,.50,.26),mD=(.36,.50,.26),pE=(-1,0,0),pD=(1,0,0))),
 (10,V(pel=(0,-.02,0),pr=(0,-90,0),yE=-99,yD=-81,fE=(0,0,-.12),fD=(0,0,.12),tr=(-12,0,0),cab=(-6,50,0),mD=(.36,.70,.10),mE=(-.32,.0,.10),pD=(1,.2,0),pE=(-1,0,-.5))),
 (11,dict(m=.6,pel=(0,.02,0),pr=(0,0,0),fE=(-.10,0,0),fD=(.12,.30,.26),tr=(-10,0,0),cab=(-10,0,0),mE=(-.42,.72,.04),mD=(.42,.72,.04))),
 (12,dict(m=.5,e=lambda u:clamp(u)**1.7,pel=(-.02,-.44,-.16),fE=(-.16,.0,.12),fD=(.16,.62,.34),tr=(-34,0,6),cab=(26,0,0),mun=1,mE=(-.42,.08,-.36),mD=(.48,1.00,.0),pE=(-.8,0,-1),pD=(1,0,-.2))),
 (13.4,dict(pel=(-.02,-.44,-.16),fE=(-.16,.0,.12),fD=(.16,.62,.34),tr=(-34,0,6),cab=(20,24,0),mun=1,mE=(-.42,.08,-.36),mD=(.48,1.00,.0),pE=(-.8,0,-1),pD=(1,0,-.2))),
 (14.4,dict(m=.8,e=suave,pel=(0,-.30,0),fE=(-.18,0,.06),fD=(.18,0,.06),tr=(30,0,0),cab=(-10,0,0),mE=(-.30,.04,.30),mD=(.30,.04,.30))),
 (15,V(pel=(0,.0,0),fE=(-.12,0,0),fD=(.12,0,0),tr=(-6,0,0),cab=(-6,0,0),**ANCA))]))
# ---- 9 BOLA DE ESPELHOS: dedo ao céu e ao chão com a anca a marcar, mãos a enrolar, volta
def dis(t,c):
    if t<4:
        k=t%1; b=int(t)%2; q=bate(k/.4); cima=(q if b==0 else 1-q); c['pel'][:]=A(.08*(1-2*cima),-.05-.03*abs(C(t/1)),0); c['fE'][:]=A(-.22,0,0); c['fD'][:]=A(.22,.0,.02); c['yD']=A(24); c['yE']=A(-14)
        c['mD'][:]=A(.70*cima-.20*(1-cima),.74*cima-.0*(1-cima),-.02+.34*(1-cima)); c['pD'][:]=A(1,-.2,0); c['mE'][:]=A(-.30,-.02,.12); c['pE'][:]=A(-1,.1,-.5)
        c['tr'][:]=A(2+8*(1-cima),-14*cima+24*(1-cima),-12*cima+9*(1-cima)); c['cab'][:]=A(-12*cima+8*(1-cima),20*cima-12*(1-cima),0)
    elif t<6.:
        a=2*math.pi*t*1.5; r=.085; c['pel'][:]=A(.07*S(t/2),-.09-.03*abs(S(t/2)),0); c['fE'][:]=A(-.2,0,0); c['fD'][:]=A(.2,0,0); u=.12+.30*(t-4)/2
        c['mE'][:]=A(-.07,u+r*math.sin(a),.32+r*.8*math.cos(a)); c['mD'][:]=A(.07,u-r*math.sin(a),.32-r*.8*math.cos(a)); c['pE'][:]=A(-1,-.1,0); c['pD'][:]=A(1,-.1,0); c['tr'][:]=A(8-10*(t-4)/2,10*S(t/2),6*S(t/2)); c['cab'][:]=A(-2,-8*S(t/2),-5*S(t/2))
    else:
        u=suave((t-6)/1.5); y=360*u; h=math.sin(math.pi*clamp((t-6)/1.5)); c['pr'][:]=A(0,y,0); c['yE']=A(y-6); c['yD']=A(y+6); a=math.radians(y); f=lambda x,z:A(x*math.cos(a)+z*math.sin(a),0,-x*math.sin(a)+z*math.cos(a)); c['fE']=f(-.09,0); c['fD']=f(.09,0)+A(0,.10*h,0); c['pel'][:]=A(0,-.03+.04*h,0)
        w=clamp((t-7.4)/.35); c['mE'][:]=A(-.40-.12*w,.70*(1-w)+.10*w,.06); c['mD'][:]=A(.40+.16*w,.70,.06); c['cab'][:]=A(-10,0,0)
X.append(D2('disco',9,118,8,[(0,{})],dis)); X[-1].volta=True
# ---- 10 AMAPIANO: muito baixo e solto, joelhos a abanar, uma perna a chutar devagar, ombros a trabalhar
def ama(t,c):
    m=t%4; e=t>=4; k=S(t); d={}
    c['pel'][:]=A(.06*S(t/2),-.17-.03*C(t),0); c['fE'][:]=A(-.21,0,0); c['fD'][:]=A(.21,0,.02); ab=16*S(t*1.); c['yE']=A(-22+ab); c['yD']=A(22-ab)       # joelhos abrem e fecham
    c['tr'][:]=A(20+5*S(t),12*S(t/2),7*S(t/2)); c['cab'][:]=A(-10+7*C(t),-10*S(t/2),-5*S(t/2)); g=S(t/2); c['mE'][:]=A(-.28,.14+.12*g,.32); c['mD'][:]=A(.28,.14-.12*g,.32); c['pE'][:]=A(-1,-.1,0); c['pD'][:]=A(1,-.1,0)
    if m>=2:
        u=(m-2)/2; h=math.sin(math.pi*u); q='E' if e else 'D'; s=-1 if e else 1; c['f'+q]=A(s*(.20+.22*h),.22*h,.10+.16*h); c['y'+q]=A(s*(20+22*S(m*2)*h)); c['pel'][0]=-s*.13*h; c['tr'][2]=s*17*h; c['cab'][2]=-s*12*h   # pontapé lento para o lado com o pé a tremer
        c['m'+q]=A(s*(.30+.30*h),.16+.22*h,.26-.16*h); o='D' if e else 'E'; c['m'+o]=A(-s*.30,.04+.05*S(m*2),.24)
X.append(D2('amapiano',10,112,8,[(0,{})],ama))
# ---- 11 ONDA ELÉTRICA: a onda corre de uma mão à outra, desce pelo corpo, e acaba em robô aos soluços
def ond(t,c):
    c['fE'][:]=A(-.18,0,0); c['fD'][:]=A(.18,0,0)
    if t<4:
        d=1 if t<2 else -1; u=(t%2)/2*1.7-.35; on=lambda x:math.exp(-((x-u)/.13)**2); p=lambda x:on(x) if d>0 else on(1-x)
        c['mE'][:]=A(-.62+.05*p(.12),.30+.26*p(.0)-.12*p(.2),.06); c['mD'][:]=A(.62-.05*p(.88),.30+.26*p(1.)-.12*p(.8),.06); c['pE'][:]=A(-.1,-1+2.4*p(.2),-.3); c['pD'][:]=A(.1,-1+2.4*p(.8),-.3)
        c['tr'][:]=A(4*p(.5),0,(9*p(.3)-9*p(.7))); c['cab'][:]=A(-6*p(.5),24*(u-.5)*d*1.2,10*p(.45)-10*p(.55)); c['pel'][:]=A(.07*(u-.5)*d,-.05-.05*p(.5),0)
    elif t<5.5:
        u=(t-4)/1.5; h=lambda a,w=.22:math.exp(-((u-a)/w)**2)     # onda pelo corpo: cabeça, peito, anca, joelhos
        c['cab'][:]=A(-18*h(.12)+14*h(.32),0,0); c['tr'][:]=A(-24*h(.32)+22*h(.6),0,0); c['pel'][:]=A(0,-.03-.20*h(.85,.2),.10*h(.55)-.07*h(.85)); c['mE'][:]=A(-.40,.0+.1*h(.4),.08-.2*h(.35)); c['mD'][:]=A(.40,.0+.1*h(.4),.08-.2*h(.35))
    else:
        k=int((t-5.5)*2+1e-6); u=bate(((t-5.5)*2%1)/.35); R=[(0,0,-.02,0),(30,1,.30,-20),(-30,0,.30,20),(0,1,.6,0),(0,0,.0,0)]; a=R[min(k,4)]; b=R[max(0,min(k,4)-1)]; w=lambda i:b[i]+(a[i]-b[i])*u; tick=3*math.exp(-((t-5.5)*2%1)*9)*math.sin(t*70)
        c['pel'][:]=A(0,-.04-.03*(k%2),0); c['tr'][:]=A(3,w(0),tick); c['cab'][:]=A(0,-w(0)*1.1,w(3)*.4+tick); v=w(1); c['mE'][:]=A(-.30-.06*v,.10+.42*v,.32-.2*v); c['mD'][:]=A(.30+.06*v,.52-.42*v,.12+.2*v); c['pE'][:]=A(-1,0,-.2); c['pD'][:]=A(1,0,-.2)
X.append(D2('onda',11,96,8,[(0,{})],ond))
# ---- 13 JERSEY: pontapés aos saltos, calcanhares a bater no ar, agachamento a abrir e fechar os joelhos
kk=dict(m=.3,pel=(-.05,.0,0),fE=(-.10,.05,-.02),fD=(.16,.26,.40),tr=(-4,-14,6),cab=(-2,8,-4),mE=(-.26,.26,.30),mD=(.52,.04,-.14),pE=(-1,0,0),pD=(.6,-.3,-1)); nn_=dict(m=.25,pel=(0,-.10,0),fE=(-.17,0,0),fD=(.17,0,0),tr=(12,0,0),mE=(-.42,.08,.10),mD=(.42,.08,.10))
ab=dict(m=.25,pel=(0,-.24,-.03),fE=(-.24,0,.02),fD=(.24,0,.02),yE=-46,yD=46,tr=(24,0,0),cab=(-14,0,0),mE=(-.30,-.08,.26),mD=(.30,-.08,.26),pE=(-1,.2,0),pD=(1,.2,0)); fe=dict(ab,yE=18,yD=-18,pel=(0,-.19,-.03),mE=(.12,-.06,.30),mD=(-.12,-.06,.30))
X.append(D2('jersey',13,140,8,[(0,kk),(.5,nn_),(1,esp(kk)),(1.5,nn_),(2,kk),(2.5,dict(kk,fD=(.22,.14,.16),pel=(-.05,.06,0))),(3,dict(kk,fD=(.30,.32,.30))),(3.5,nn_),(4,ab),(4.5,fe),(5,ab),(5.5,fe),
 (6,dict(m=.4,pel=(.03,.26,0),fE=(-.30,.42,0),fD=(.02,.24,0),tr=(0,0,-12),cab=(-6,0,8),mE=(-.60,.46,0),mD=(.60,.46,0))),(6.5,nn_),(7,esp(dict(m=.4,pel=(.03,.26,0),fE=(-.30,.42,0),fD=(.02,.24,0),tr=(0,0,-12),cab=(-6,0,8),mE=(-.60,.46,0),mD=(.60,.46,0)))),(7.5,nn_)]))
if __name__=='__main__':
    import sys
    from boneco import Boneco,desenha; from PIL import Image,ImageDraw
    a=sys.argv[2:]; id=int(a.pop()) if a[-1].isdigit() else 0; b=Boneco(id)
    for d in X+[z for z in M2.L if z.ind in(4,12)]:
        if a!=['tudo'] and d.nome not in a: continue
        W=Image.new('RGB',(8*190,2*220)); dr=ImageDraw.Draw(W)
        for k in range(16):
            t=k/16*d.n+.01; o,r=M2.pose(d,t); W.paste(Image.fromarray(desenha(b,b.ossos(o,r),190,220,yaw=20,dist=4.9,alvo=.80)),(k%8*190,k//8*220)); dr.text((k%8*190+4,k//8*220+2),f'{d.nome} {t:.1f}',fill=(255,255,255))
        W.save(f'/tmp/d2_{d.nome}.png')
