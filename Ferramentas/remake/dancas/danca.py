import sys,os,struct,math,numpy as np
AQ=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,AQ)
from coreo import Danca,A,esp,eul,H; S=lambda x:math.sin(2*math.pi*x); C=lambda x:math.cos(2*math.pi*x); P=lambda x:max(0.,x)
L=[]
def nova(*a,**k): d=Danca(*a,**k); L.append(d); return d
CIN_E,CIN_D=(-.27,.02,.10),(.27,.02,.10)          # mãos na cintura
# ---------------------------------------------------------------- 0 CHEGUEI: dois passos de dono da rua, bate no peito, abre, aponta
d=nova('cheguei',0,104,8,atk=.45,over=.12,bal=.012)
d.k(0,pel=(-.05,-.03,0),pr=(0,14,0),tr=(4,-14,5),cab=(0,10,-6),fE=(-.15,0,.12),fD=(.13,0,-.05),mE=(-.36,.0,-.14),mD=(.34,.10,.22))
d.k(1,pel=(.05,-.03,.03),pr=(0,-14,0),tr=(4,14,-5),cab=(0,-10,6),fD=(.15,0,.18),fE=(-.13,.0,.0),mD=(.36,.0,-.14),mE=(-.34,.10,.22))
d.k(2,.3,pel=(0,-.05,.02),pr=(0,0,0),tr=(12,-8,0),cab=(12,0,0),fE=(-.17,0,.06),fD=(.17,0,.06),mE=(-.02,.22,.25),pE=(-1,0,-.1),mD=(.42,.02,.02))
d.k(2.5,.22,tr=(2,4,0),mE=(-.10,.22,.36)).k(3,.22,tr=(14,-8,0),mE=(-.02,.22,.25),pel=(0,-.06,.02))
d.k(4,.35,over=.25,pel=(0,.01,.0),tr=(-14,0,0),cab=(-12,0,0),fE=(-.24,0,.04),fD=(.24,0,.04),mE=(-.66,.34,.08),mD=(.66,.34,.08),pE=(-.2,-1,-.2),pD=(.2,-1,-.2))
d.k(5,.4,tr=(-14,0,7),cab=(-12,10,6),pel=(.04,-.01,0))
d.k(6,.25,over=.3,pel=(-.05,-.06,.03),pr=(0,-24,0),tr=(6,-10,-4),cab=(2,24,4),fE=(-.16,0,.16),fD=(.22,0,-.04),mD=(.16,.30,.42),pD=(.8,-.4,0),mE=CIN_E,pE=(-1,.1,-.4))
d.k(6.6,.2,mD=(.20,.36,.40),cab=(-6,24,6)).k(7,.2,mD=(.16,.30,.42),cab=(2,24,4))
# ---------------------------------------------------------------- 3 TOP ROCK: cruza à frente a saltar, abre, braços a chicotear
d=nova('toprock',3,118,8,atk=.42,over=.1)
def pas(t,m=False):
    f=(lambda q:esp(q)) if m else (lambda q:q)
    d.k(t,.38,**f(dict(pel=(.02,-.05,.03),pr=(0,32,0),tr=(8,14,6),cab=(0,-30,-4),fD=(-.10,0,.20),yD=(30,),fE=(-.10,0,-.10),yE=(20,),mE=(-.12,.18,.30),mD=(.16,.12,.30),pE=(-1,.1,0),pD=(1,.1,0))))
    d.k(t+.5,.3,**f(dict(pel=(0,.04,0),fE=(-.14,.10,-.10),fD=(-.04,.07,.12))))
    d.k(t+1,.38,**f(dict(pel=(-.02,-.04,0),pr=(0,-10,0),tr=(-6,-10,-6),cab=(-6,6,4),fD=(.24,0,.02),yD=(28,),fE=(-.18,0,-.02),yE=(-22,),mE=(-.62,.32,.05),mD=(.62,.32,.05),pE=(-.2,-1,-.3),pD=(.2,-1,-.3))))
    d.k(t+1.5,.3,**f(dict(pel=(0,.04,0),fE=(-.10,.09,.04),fD=(.20,.05,.0))))
pas(0); pas(2,True); pas(4)
d.k(6,.4,pel=(0,-.13,.0),pr=(0,0,0),tr=(22,0,0),cab=(-14,0,0),fE=(-.20,0,.02),fD=(.20,0,.02),mE=(-.10,-.04,.30),mD=(.10,-.04,.30),pE=(-1,.2,0),pD=(1,.2,0))
d.k(6.6,.3,pel=(0,.14,0),tr=(-6,0,0),fE=(-.16,.16,-.06),fD=(.16,.16,-.06),mE=(-.60,.46,.0),mD=(.60,.46,.0))
d.k(7,.3,pel=(0,-.07,0),fE=(-.20,0,.02),fD=(.20,0,.02)).k(7.4,.3,over=.3,pel=(-.03,-.03,0),tr=(-4,16,8),cab=(-4,-20,-10),mE=(-.10,.14,.26),mD=(.13,.10,.26),pE=(-1,0,0),pD=(1,0,0))
# ---------------------------------------------------------------- 4 MOINHO: agacha, roda no chão com as pernas abertas em V, congela apoiado, salta para cima
def moi(t,c):
    if 1.<=t<5.5:
        g=(t-1)/4.5; r=g*3*360; e=min(1,(t-1)/.5)*min(1,(5.5-t)/.5); a=math.radians(r)
        c['solto']=A(1); c['pr']=A(-90*e+(1-e)*c['pr'][0],r*1.,0)   # deitado de costas e a rodar em torno da vertical
        c['pel']=A(.30*math.sin(a)*e,(-H+.30+.03*math.sin(2*a))*e+(1-e)*c['pel'][1],.30*math.cos(a)*e); c['pr'][2]=26*math.sin(a)*e
        ab=.30; k=.10*math.sin(2*a)
        for q,s in(('E',-1),('D',1)): c['f'+q]=A(s*(.12+ab*e),.12+.10*e+s*k,.40*e); c['y'+q]=A(s*30*e)
        c['tr']=A(-14*e,0,0); c['cab']=A(-24*e,0,0); c['mE']=A(-.42,.18+.1*math.sin(a),-.20*e); c['mD']=A(.42,.18-.1*math.sin(a),-.20*e)
d=nova('moinho',4,112,8,atk=.45,fn=moi)
d.k(0,pel=(0,-.03,0),pr=(0,0,0),tr=(0,0,0),cab=(0,0,0),fE=(-.16,0,0),fD=(.16,0,0),mE=(-.50,.20,.10),mD=(.50,.20,.10),solto=0)
d.k(.9,.6,pel=(0,-.30,-.04),tr=(34,0,0),cab=(-20,0,0),mE=(-.30,-.10,.28),mD=(.30,-.10,.28),fE=(-.20,0,.04),fD=(.20,0,.04))
d.k(5.6,.2,pel=(0,-.27,0),pr=(0,0,0),tr=(16,0,0),fE=(-.22,0,.04),fD=(.22,0,.04),mE=(-.34,-.06,.22),mD=(.34,-.06,.22))
d.k(6.3,.4,pel=(0,.20,0),tr=(-10,0,0),cab=(-12,0,0),fE=(-.24,.20,.05),fD=(.24,.20,.05),mE=(-.62,.44,0),mD=(.62,.44,0))
d.k(6.8,.3,pel=(0,-.09,0),tr=(8,0,0),fE=(-.22,0,.03),fD=(.22,0,.03)).k(7.3,.3,over=.3,pel=(.03,-.03,0),tr=(-8,-14,6),cab=(-8,14,-6),mE=(-.10,.16,.24),pE=(-1,.1,0),mD=(.10,.12,.27),pD=(1,.1,0))
# ---------------------------------------------------------------- 5 VIRA DO MINHO: braços no ar a estalar os dedos, saltinhos em volta, roda
def vira(t,c):
    b=t%1.; j=abs(math.sin(math.pi*t)); c['pel'][1]+=.085*j-.05*(1-j); s=1 if int(t)%2==0 else -1
    q,o=('E','D') if s>0 else ('D','E'); si=-1 if q=='E' else 1; sob=math.sin(math.pi*b)
    c['f'+q]=c['f'+q]+A(si*.05,.17*sob,.17*sob); c['f'+o]=c['f'+o]+A(0,.05*j,0)
    st=.03*math.sin(2*math.pi*t*3)*(1 if b<.5 else 0); c['mE'][1]+=st; c['mD'][1]+=st
d=nova('vira',5,132,8,atk=.9,over=-1,fn=vira); d.volta=True
AR=dict(mE=(-.52,.52,.10),mD=(.52,.52,.10),pE=(-.4,-1,0),pD=(.4,-1,0))
d.k(0,pr=(0,0,0),tr=(0,0,8),cab=(-4,-8,6),pel=(-.10,0,0),fE=(-.22,0,0),fD=(.02,0,0),**AR).k(1,pel=(.02,0,0),fE=(-.10,0,0),fD=(.14,0,0),tr=(0,0,-8),cab=(-4,8,-6)).k(2,pel=(.12,0,0),fE=(0,0,0),fD=(.24,0,0),tr=(0,0,-8)).k(3,pel=(0,0,0),fE=(-.13,0,0),fD=(.13,0,0),tr=(0,0,8),cab=(-4,-8,6))
d.k(4,.9,pr=(0,60,0),tr=(0,0,-6),mE=CIN_E,pE=(-1,.1,-.4)).k(5,1.,pr=(0,170,0)).k(6,1.,pr=(0,280,0)).k(7,1.,pr=(0,360,0),mE=(-.52,.52,.10),pE=(-.4,-1,0))
def vp(t,c,f0=vira):   # os pés rodam com o corpo
    f0(t,c); y=math.radians(c['pr'][1]); 
    for q in'ED': x,yy,z=c['f'+q]; c['f'+q]=A(x*math.cos(y)+z*math.sin(y),yy,-x*math.sin(y)+z*math.cos(y)); c['y'+q]=c['y'+q]+c['pr'][1]
d.fn=vp
# ---------------------------------------------------------------- 6 SHUFFLE: running man + T-step a deslizar
def shu(t,c):
    if t<4 or t>=8:
        u=t%2.; f=lambda w:(.18-.36*w/1.5) if w<1.5 else (-.18+.36*(w-1.5)/.5); h=lambda w:0 if w<1.4 else .20*math.sin(math.pi*(w-1.4)/.6)
        for q,o,s in(('E',0.,-1),('D',1.,1)): w=(u+o)%2.; c['f'+q]=A(s*.11,h(w),f(w))
        c['pel'][1]+=.045*abs(math.sin(math.pi*t))-.02; k=S(t/2+.12); c['mE']=A(-.33,.12+.10*k,.18+.20*k); c['mD']=A(.33,.12-.10*k,.18-.20*k); c['tr']=A(10,12*k,0); c['cab']=A(-4,-10*k,0)
    else:
        w=t-4; di=1 if w<2 else -1; w2=w%2.; x0=(-.16+.16*w) if di>0 else (.16-.16*(w-2)); g=S(w-.25); sob=.5-.5*C(w)
        q,o=('E','D') if di>0 else ('D','E'); c['pel'][0]=x0; c['y'+q]=A(38*g); c['f'+q]=A(x0+(-.10 if q=='E' else .10),0,0); c['f'+o]=A(x0+di*(.12+.20*sob),.17*sob,.02); c['y'+o]=A(di*(8+26*sob))
        c['pel'][1]+=.03*sob-.03; c['tr']=A(4,8*g,-di*9*sob); c['cab']=A(-4,-6*g,di*7*sob); c['mE']=A(-.40-.20*sob,.14+.16*sob,.16); c['mD']=A(.40+.20*sob,.14+.16*sob,.16)
d=nova('shuffle',6,128,8,fn=shu)
# ---------------------------------------------------------------- 7 KRUMP: pisa, peito a rebentar, murros, braços abertos
d=nova('krump',7,100,8,atk=.2,over=.28)
G=dict(pel=(0,-.12,0),fE=(-.24,0,.02),fD=(.24,0,.02),tr=(16,0,0),cab=(-6,0,0),mE=(-.30,.20,.26),mD=(.30,.20,.26),pE=(-1,.1,0),pD=(1,.1,0)); d.k(0,**G)
d.k(.7,.35,fD=(.24,.26,.10),pel=(-.06,-.02,0),tr=(-4,10,8)).k(1,.14,fD=(.26,0,.08),pel=(.05,-.16,.02),tr=(22,-10,-6),cab=(-10,8,4),mE=(-.52,.30,-.05),mD=(.10,.04,.34))
d.k(1.5,.16,tr=(-18,0,0),cab=(10,0,0),pel=(0,-.10,.05),mE=(-.50,.06,-.12),mD=(.50,.06,-.12)).k(2,.16,tr=(20,0,0),cab=(-8,0,0),pel=(0,-.13,-.02),mE=(-.14,.16,.26),mD=(.14,.16,.26)).k(2.5,.16,tr=(-18,0,0),cab=(10,0,0),pel=(0,-.10,.05),mE=(-.50,.06,-.12),mD=(.50,.06,-.12))
d.k(2.8,.3,fE=(-.24,.26,.10),pel=(.06,-.02,0),tr=(-4,-10,-8)).k(3.1,.14,fE=(-.26,0,.08),pel=(-.05,-.16,.02),tr=(22,12,6),mD=(.52,.30,-.05),mE=(-.10,.04,.34))
d.k(4,.18,pel=(0,-.10,.0),pr=(0,20,0),tr=(8,24,0),cab=(0,-30,0),mE=(-.10,.26,.44),mD=(.32,.16,.10)).k(4.5,.16,tr=(8,-30,0),cab=(0,20,0),mD=(.06,.26,.44),mE=(-.34,.16,.08)).k(5,.16,tr=(8,24,0),cab=(0,-30,0),mE=(-.10,.32,.44),mD=(.32,.16,.10))
d.k(5.6,.3,pel=(0,-.22,0),pr=(0,0,0),tr=(30,0,0),cab=(-10,0,0),mE=(-.24,-.06,.28),mD=(.24,-.06,.28),fE=(-.24,0,.02),fD=(.24,0,.02)).k(6.2,.25,pel=(0,.16,.0),fE=(-.24,.17,0),fD=(.24,.17,0),tr=(-20,0,0),cab=(-14,0,0),mE=(-.60,.44,-.05),mD=(.60,.44,-.05),pE=(-.4,-1,0),pD=(.4,-1,0)).k(6.7,.2,pel=(0,-.16,0),fE=(-.27,0,.03),fD=(.27,0,.03),tr=(14,0,0)).k(7.2,.2,pel=(0,-.12,0),tr=(4,0,0),cab=(0,12,8))
# ---------------------------------------------------------------- 8 VOGUE: molduras à volta da cara, passarela, volta, queda (dip)
d=nova('vogue',8,116,16,atk=.2,over=.06)
K1=dict(pel=(-.05,-.03,0),pr=(0,20,0),tr=(0,-10,8),cab=(-6,-16,10),fE=(-.12,0,0),fD=(.20,0,.10),yD=(24,),mE=(-.47,.52,.12),pE=(-1,-.2,0),mD=(.44,.22,.20),pD=(1,-.3,0)); d.k(0,**K1).k(1,**esp(K1))
d.k(2,mE=(-.45,.36,.26),mD=(.45,.36,.26),pr=(0,0,0),tr=(0,0,0),cab=(0,0,0),pel=(0,-.03,0),fE=(-.13,0,0),fD=(.13,0,0),pE=(-1,.4,0),pD=(1,.4,0)).k(3,mE=(-.60,.34,.0),mD=(.13,.05,.30),tr=(0,14,-6),cab=(-4,-26,0)).k(3.5,mD=(.60,.34,.0),mE=(-.13,.05,.30),tr=(0,-14,6),cab=(-4,26,0))
for i in range(4):   # passarela: uma perna cruza à frente da outra
    m=esp if i%2 else (lambda q:q); d.k(4+i,.6,**m(dict(pel=(-.045,-.02,.04),pr=(0,10,5),tr=(-6,-14,-7),cab=(-4,4,2),fD=(-.03,0,.17),fE=(-.06,0,-.13),mE=(-.36,.10,.30),mD=(.40,.02,-.20),pE=(-.8,-.6,-.2),pD=(.8,-.4,-.6))))
d.k(8.6,.6,pr=(0,180,0),pel=(0,.0,0),fE=(.09,0,0),fD=(-.09,0,0),yE=(171,),yD=(189,),mE=(-.30,.44,.18),mD=(.30,.44,.18),tr=(0,0,0),cab=(-6,0,0)).k(9.4,.6,pr=(0,360,0),fE=(-.15,0,0),fD=(.18,0,.06),yE=(351,),yD=(369,))
d.k(10,.2,mE=CIN_E,pE=(-1,.1,-.4),mD=(.58,.44,.0),pD=(.3,-1,0),pel=(.07,-.03,0),tr=(0,0,-10),cab=(-8,18,10)).k(11,.2,mD=CIN_D,pD=(1,.1,-.4),mE=(-.58,.44,.0),pE=(-.3,-1,0),pel=(-.07,-.03,0),tr=(0,0,10),cab=(-8,-18,-10))
d.k(12.2,.55,pel=(0,-.30,-.02),pr=(-16,360,0),tr=(-22,0,0),cab=(-16,0,0),fE=(-.16,0,.02),fD=(.20,0,.34),yD=(369,),mE=(-.52,.02,-.18),mD=(.40,.52,.05),pE=(-.4,-.4,-1),pD=(.6,-1,0)).k(13.2,.2,mD=(.56,.40,.14),cab=(-20,14,8))
d.k(14.4,.7,pel=(0,-.02,0),pr=(0,360,0),tr=(0,0,0),cab=(0,0,0),fE=(-.13,0,0),fD=(.13,0,0),mE=(-.30,.10,.26),mD=(.30,.10,.26)).k(15.2,.2,mE=(-.42,.46,.20),mD=(.42,.10,.20),cab=(0,-10,8)); d.volta=True
# ---------------------------------------------------------------- 9 BOLA DE ESPELHOS (disco): dedo ao céu e à anca, rolinhos, palmas, volta
def dis(t,c):
    b=t%16.
    if 4<=b<6: a=2*math.pi*(t*2); c['mE']=A(-.05,.16+.09*math.sin(a),.32+.07*math.cos(a)); c['mD']=A(.05,.16-.09*math.sin(a),.32-.07*math.cos(a))
    an=S(t/2); c['pel'][0]+=.045*an; c['pr'][2]+=5*an; c['tr'][2]-=8*an
d=nova('disco',9,118,8,atk=.3,over=.1,bal=.035,fn=dis); d.volta=True
for t in(0,2): d.k(t,pel=(.03,-.03,0),pr=(0,-12,0),tr=(-6,8,-10),cab=(-14,20,-8),mD=(.56,.54,.06),pD=(.4,-1,0),mE=CIN_E,pE=(-1,.1,-.4),fE=(-.20,0,.0),fD=(.16,0,.04)).k(t+1,pel=(-.03,-.06,0),pr=(0,14,0),tr=(12,20,8),cab=(6,-10,4),mD=(-.16,-.04,.30),pD=(1,.2,0))
d.k(4,pel=(0,-.06,0),pr=(0,0,0),tr=(8,0,0),cab=(0,0,0),pE=(-1,0,0),pD=(1,0,0),fE=(-.16,0,0),fD=(.16,0,0)).k(6,.4,mE=(-.50,.44,.10),mD=(.50,.44,.10),tr=(-8,0,0),cab=(-8,0,0),pel=(0,.0,0)).k(6.4,.16,mE=(-.06,.30,.38),mD=(.06,.30,.38)).k(6.7,.2,mE=(-.40,.34,.24),mD=(.40,.34,.24)).k(7,.16,mE=(-.06,.30,.38),mD=(.06,.30,.38))
# ---------------------------------------------------------------- 10 AMAPIANO: joelhos fundos, pé que risca o chão, ombros soltos, mão que limpa
def ama(t,c):
    c['pel'][1]-=.035*(.5+.5*C(t)); w=S(t*2)*.5+.5; c['tr'][2]+=7*S(t); c['cab'][2]-=6*S(t); c['cab'][0]+=5*C(t*2); c['pr'][2]+=4*S(t/2)
d=nova('amapiano',10,112,8,atk=.62,over=-1,fn=ama)
Q1=dict(pel=(-.07,-.10,0),pr=(0,16,0),tr=(12,-12,0),cab=(-4,0,0),fE=(-.17,0,0),fD=(.30,0,.12),yD=(28,),mE=(-.36,.14,.24),mD=(.50,.06,.10),pE=(-1,-.2,0),pD=(.6,-.8,0))
Q2=dict(pel=(-.05,-.08,.02),pr=(0,-4,0),tr=(16,10,0),cab=(-6,0,0),fD=(.05,.15,.18),yD=(0,),mE=(-.50,.10,.06),mD=(.06,.02,.30),pD=(1,0,0),pE=(-.6,-.8,0))
d.k(0,**Q1).k(.75,**Q2).k(1.5,.5,**{**Q1,'fD':(.26,0,.02)}).k(2,.4,pel=(0,-.12,0),fD=(.17,0,0),fE=(-.17,0,0),mE=(-.30,.02,.28),mD=(.30,.02,.28),tr=(20,0,0),pr=(0,0,0)).k(3,.6,pel=(.02,-.07,0),tr=(4,0,0),mE=(-.46,.26,.12),mD=(.46,.26,.12))
d.k(4,**esp(Q1)).k(4.75,**esp(Q2)).k(5.5,.5,**esp({**Q1,'fD':(.26,0,.02)})).k(6,.4,pel=(0,-.13,0),fD=(.18,0,0),fE=(-.18,0,0),pr=(0,-14,0),tr=(18,-14,0),mD=(.10,.20,.34),pD=(1,.2,0),mE=(-.40,.0,-.05)).k(6.7,.5,tr=(18,16,0),pr=(0,14,0),mD=(.50,.16,.16)).k(7.3,.45,tr=(10,0,0),pr=(0,0,0),pel=(0,-.08,0),mD=(.36,.06,.22),mE=(-.36,.06,.22))
# ---------------------------------------------------------------- 11 ONDA ELÉTRICA: a onda passa de uma mão à outra e desce pelo corpo
def ond(t,c):
    u=t%8.
    f=lambda x,w=.55:math.exp(-((u-x)/w)**2)+math.exp(-((u-8-x)/w)**2)+math.exp(-((u+8-x)/w)**2)
    if u<4 or u>7.4:
        c['mE']=A(-.655+.03*f(.2),.30+.22*f(.2)-.10*f(.9),.06); c['pE']=A(0,1.2*f(.7)-.9,-.4+0*u); c['mD']=A(.655-.03*f(3.),.30+.22*f(3.)-.10*f(2.3),.06); c['pD']=A(0,1.2*f(2.5)-.9,-.4)
        c['tr'][2]+=10*(f(1.2)-f(2.)); c['cab'][2]-=12*(f(1.4)-f(1.9)); c['pel'][0]+=.05*(f(1.3)-f(2.1))
    else:
        c['cab'][0]+=-18*f(4.3,.4)+20*f(4.8,.4); c['tr'][0]+=-16*f(4.8,.4)+20*f(5.3,.4); c['pel'][2]+=-.05*f(4.8,.45)+.08*f(5.4,.4); c['pel'][1]+=-.16*f(5.9,.45); c['tr'][0]+=8*f(5.9,.5)
        c['mE'][1]+=.12*f(4.6,.4)-.06*f(5.6,.5); c['mD'][1]+=.12*f(4.6,.4)-.06*f(5.6,.5)
    if 6.4<u<7.4: z=math.sin(u*70)*.012; c['pel'][0]+=z; c['mE'][1]+=z*2; c['mD'][1]-=z*2; c['cab'][2]+=z*200
d=nova('onda',11,96,8,atk=.6,over=-1,fn=ond,base=dict(fE=(-.17,0,0),fD=(.17,0,0),pel=(0,-.04,0)))
d.k(4.2,.6,mE=(-.46,.08,.12),mD=(.46,.08,.12)).k(6.5,.4,mE=(-.40,.34,.26),mD=(.40,.34,.26),pE=(-1,-.3,0),pD=(1,-.3,0)).k(7.6,.5,mE=(-.655,.30,.06),mD=(.655,.30,.06))
# ---------------------------------------------------------------- 12 CAPOEIRA: ginga e meia-lua
d=nova('capoeira',12,96,12,atk=.75,over=-1); d.volta=True
g=dict(pel=(-.08,-.13,-.04),pr=(0,-18,0),tr=(16,-14,0),cab=(-10,24,0),fE=(-.22,0,.08),fD=(.20,0,-.26),yD=(20,),mE=(-.46,.02,-.10),mD=(-.02,.26,.32),pD=(1,.1,0),pE=(-.6,-.6,-.6)); m=dict(pel=(0,-.10,.0),fE=(-.22,0,.04),fD=(.22,0,.04),pr=(0,0,0),tr=(14,0,0),cab=(-6,0,0),mE=(-.34,.12,.24),mD=(.34,.12,.24))
for i in range(3): d.k(2*i,**(g if i%2==0 else esp(g))).k(2*i+1,**m)
d.k(6,**esp(g)); d.k(6.8,.6,**m)
d.k(7.4,.5,pr=(10,60,0),pel=(-.06,-.10,0),tr=(30,30,0),cab=(-10,30,0),fE=(-.18,0,.02),yE=(60,),fD=(.10,.06,-.24),yD=(60,),mE=(-.44,.10,.10),mD=(.30,.0,.24))
d.k(8.1,.6,pr=(4,180,26),pel=(-.05,-.06,0),tr=(20,0,16),cab=(-8,0,-20),fE=(-.10,0,.0),yE=(180,),fD=(-.50,.46,-.12),yD=(200,),mE=(-.30,.10,.28),mD=(.52,.10,.0))
d.k(8.8,.6,pr=(4,290,20),fD=(-.06,.38,.44),yD=(300,),yE=(280,),fE=(-.08,0,0),tr=(16,-10,10)).k(9.5,.5,pr=(0,360,0),pel=(0,-.13,.0),fD=(.24,0,.0),yD=(368,),yE=(351,),fE=(-.22,0,.06),tr=(16,0,0),cab=(-8,0,0),mE=(-.34,.14,.26),mD=(.34,.14,.26))
d.k(10.6,.7,pel=(.06,-.12,.0),pr=(0,372,0),tr=(12,12,0)).k(11.3,.5,pel=(0,-.10,0),pr=(0,360,0),yD=(369,),yE=(351,))
# ---------------------------------------------------------------- 13 JERSEY: saltos com pontapé, joelhos a abrir, bate o ombro
d=nova('jersey',13,140,8,atk=.34,over=.12)
def J(t,m=False):
    f=esp if m else (lambda q:q)
    d.k(t,**f(dict(pel=(-.03,-.05,0),pr=(0,-10,0),tr=(6,10,4),cab=(-2,0,-4),fE=(-.12,0,-.02),fD=(.18,.20,.32),mE=(-.30,.24,.24),mD=(.48,.02,-.14),pE=(-1,0,0),pD=(.6,-.5,-.6))))
    d.k(t+.5,.3,**f(dict(pel=(0,.05,0),fE=(-.12,.08,0),fD=(.12,.10,.06)))); d.k(t+1,.3,**f(dict(pel=(.0,-.07,0),fE=(-.20,0,.0),fD=(.20,0,.0),tr=(10,-8,0),mE=(-.44,.06,.06),mD=(.44,.06,.06))))
    d.k(t+1.5,.3,pel=(0,.04,0),fE=(-.16,.08,0),fD=(.16,.08,0))
J(0); J(2,True)
Z=dict(pel=(0,-.13,0),fE=(-.21,0,0),fD=(.21,0,0),tr=(18,0,0),cab=(-8,0,0),mE=(-.20,.0,.27),mD=(.20,.0,.27),pE=(-1,.2,0),pD=(1,.2,0),pr=(0,0,0))
d.k(4,**Z,yE=(-40,),yD=(40,)).k(4.5,.3,yE=(20,),yD=(-20,),pel=(0,-.09,0),mE=(.10,.02,.30),mD=(-.10,.02,.30)).k(5,.3,yE=(-40,),yD=(40,),pel=(0,-.13,0),mE=(-.24,.0,.27),mD=(.24,.0,.27)).k(5.5,.3,yE=(-9,),yD=(9,),pel=(0,.10,0),fE=(-.18,.13,0),fD=(.18,.13,0),mE=(-.60,.36,0),mD=(.60,.36,0),tr=(-6,0,0))
d.k(6,.25,pel=(-.04,-.08,0),fE=(-.20,0,0),fD=(.20,0,0),tr=(4,-20,10),cab=(0,24,-6),mD=(-.12,.30,.24),pD=(1,.2,0),mE=(-.44,.02,.0)).k(6.4,.15,mD=(-.16,.38,.30)).k(6.7,.15,mD=(-.14,.30,.22)).k(7.2,.25,pel=(.04,-.05,0),tr=(0,14,-8),cab=(-4,-18,8),mD=(.50,.10,.04),mE=(-.40,.16,.20))
OS=('Tronco','Cabeca','BracoE','AntebracoE','BracoD','AntebracoD','PernaE','CanelaE','PernaD','CanelaD')
def quat(R):
    t=np.trace(R)
    if t>0: s=math.sqrt(t+1)*2; return ((R[2,1]-R[1,2])/s,(R[0,2]-R[2,0])/s,(R[1,0]-R[0,1])/s,.25*s)
    i=int(np.argmax(np.diag(R))); j,k=(i+1)%3,(i+2)%3; s=math.sqrt(max(1e-9,1+R[i,i]-R[j,j]-R[k,k]))*2; q=[0]*4; q[i]=.25*s; q[j]=(R[j,i]+R[i,j])/s; q[k]=(R[k,i]+R[i,k])/s; q[3]=(R[k,j]-R[j,k])/s; return tuple(q)
def mat(q): x,y,z,w=q; return np.array([[1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)],[2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)],[2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)]])
_b=None
def pose(d,t):   # nada entra no chão: sobe o corpo o que faltar (medido na malha do Paulo)
    global _b
    from boneco import Boneco
    if _b is None: _b=Boneco(0)
    o,(Rr,T)=d.pose(t); y=_b.pele(_b.ossos(o,(Rr,T)))[0][:,1].min()
    return o,(Rr,T+A(0,max(0,-y-.004),0))
def gravar():
    import dancas2; global L; L=sorted(dancas2.X+[d for d in dancas2.M2.L if d.ind in(4,12)],key=lambda d:d.ind)
    f=os.path.join(AQ,'../../../Assets/ITM_Jogo/Resources/ITM_Teste/dancas.bytes'); out=[b'DAN1',struct.pack('<i',len(L))]
    from boneco import Boneco
    bon=Boneco(0); SG=dict(raiz=.8,Tronco=1.1,Cabeca=1.3,BracoE=1.9,BracoD=1.9,AntebracoE=1.9,AntebracoD=1.9,PernaE=.9,PernaD=.9,CanelaE=.9,CanelaD=.9)
    def filtra(V,sg):   # gaussiana no tempo, a dar a volta (a dança repete): tira os esticões de um só fotograma
        K=np.arange(-6,7); w=np.exp(-K*K/(2*sg*sg)); w/=w.sum(); return sum(p*np.roll(V,k,0) for k,p in zip(K,w))
    for d in L:
        dur=d.n*60/d.bpm; nq=int(round(dur*30)); po=[d.pose(i/nq*d.n) for i in range(nq)]; T=np.array([p[1][1] for p in po]); QS={}
        for k in ('raiz',)+OS:
            q=np.array([quat(p[1][0] if k=='raiz' else p[0][k]) for p in po])
            for i in range(1,nq): q[i]*=-1 if q[i]@q[i-1]<0 else 1
            if q[0]@q[-1]<0:   # a volta fecha com o sinal trocado: filtra com o ciclo dobrado
                q2=filtra(np.concatenate([q,-q]),SG[k])[:nq]
            else: q2=filtra(q,SG[k])
            QS[k]=q2/np.linalg.norm(q2,axis=1,keepdims=True)
        T=filtra(T,.9); out.append(struct.pack('<iif',d.ind,nq,dur)); alt=[]
        for i in range(nq):
            o={k:mat(QS[k][i]) for k in OS}; R=mat(QS['raiz'][i]); y=bon.pele(bon.ossos(o,(R,T[i])))[0][:,1].min(); alt.append(max(0,-y-.004))
        T[:,1]+=np.maximum(alt,filtra(np.array(alt),1.))
        for i in range(nq):
            out.append(struct.pack('<3f',*T[i]))
            for k in ('raiz',)+OS: out.append(struct.pack('<4h',*[int(round(np.clip(x,-1,1)*32767)) for x in QS[k][i]]))
    b=b''.join(out); open(f,'wb').write(b); print(len(L),'danças',len(b)//1024,'KB')
def ver(nomes,id=0,n=16,yaw=20):
    from boneco import Boneco,desenha; from PIL import Image,ImageDraw
    b=Boneco(id)
    for d in L:
        if nomes!=['tudo'] and d.nome not in nomes: continue
        W=Image.new('RGB',(8*230,2*250)); dr=ImageDraw.Draw(W)
        for k in range(n):
            t=k/n*d.n; o,r=pose(d,t); W.paste(Image.fromarray(desenha(b,b.ossos(o,r),230,250,yaw=yaw,dist=4.9,alvo=.80)),(k%8*230,k//8*250)); dr.text((k%8*230+4,k//8*250+2),f'{d.nome} {t:.1f}',fill=(255,255,255))
        W.save(f'/tmp/d_{d.nome}.png')
if __name__=='__main__':
    if sys.argv[1]=='gravar': gravar()
    else: ver(sys.argv[2:])
