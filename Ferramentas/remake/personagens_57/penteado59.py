"""cabelo 5.9 (30/12): o cabelo é UMA massa esculpida, sem peças soltas: sulcos que saem do redemoinho e caem com a gravidade, pontas afiadas no corte.
Não há buracos nem madeixas no ar, porque tudo é a mesma superfície. Caracóis: só caracóis, por toda a cabeça."""
import numpy as np, math
from geo57 import *; from refaz import smin,smax,ell,cap
CR=((0,1.35,0),(.37,.34,.34))
def fase(p,polo,nb,onda=0.,fr=16.,ini=1.42,torc=0.):
    """em que madeixa está o ponto (azimute à volta do redemoinho, com ondas a meio do comprimento)"""
    x,y,z=p[...,0]-polo[0],p[...,1],p[...,2]-polo[1]; a=np.arctan2(x,z); return (a+torc*(1.8-y)+onda*np.sin(y*fr+2*np.cos(a*2))*ss(ini,ini-.30,y))*nb/(2*np.pi)
def gomo(u): return np.abs(np.sin(np.pi*u))**.55      # 0 no sulco, 1 no lombo da madeixa
def relevo(p,polo,nb,amp,onda=0.,fr=16.,torc=0.):
    u=fase(p,polo,nb,onda,fr,torc=torc); r=np.hypot(p[...,0]-polo[0],p[...,2]-polo[1]); k=ss(.02,.16,r); return amp*(gomo(u)-.6)*k+amp*.30*(gomo(u*3+.31)-.6)*ss(.08,.24,r)
def corcab(ck,polo,nb,onda=0.,fr=16.,torc=0.):
    ck=A(ck)
    def c(v):
        v=np.asarray(v); u=fase(v,polo,nb,onda,fr,torc=torc); i=np.floor(u); h=np.mod(np.sin(i*127.1+3.7)*43758.5,1.); g=gomo(u); g3=gomo(u*3+.31); return np.clip(ck[None]*((.62+.46*g+.12*g3)*(.84+.34*h))[:,None],0,1)
    return c
def maior(P):
    """deita fora qualquer pedaço de cabelo que não esteja ligado ao resto"""
    from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
    l=P.L[-1]; t=np.asarray(l['t']); n=len(l['v']); k,c=connected_components(coo_matrix((np.ones(len(t)*2),(np.r_[t[:,0],t[:,1]],np.r_[t[:,1],t[:,2]])),(n,n)),False)
    if k>1: l['t']=t[c[t[:,0]]==np.bincount(c).argmax()]
def comprido(P,ck,fundo=.80,franja='franja',onda=.16,nb=26,polo=(-.03,-.06),frente=True,lado=0.,linha=1.505,larg=1.,amp=.020,atras=None):
    """cabelo comprido: capacete + cortina nas costas + dois panos que caem por cima dos ombros"""
    atras=fundo if atras is None else atras; CC,RR=(0,1.385,-.022),(.402*larg,.372,.375)
    def massa(p):
        x,y,z=p[...,0],p[...,1],p[...,2]; ax=np.abs(x); q=np.stack([ax,y,z],-1); s=.012*np.sin(y*17+.8)*ss(1.35,1.1,y); d=ell(p,CC,RR)
        c=smax(np.hypot(x/.335,(z+.115)/.215)*.24-.24,np.maximum(y-1.42,atras-.06-y),.05); d=smin(d,c-s,.07)
        if frente: d=smin(d,np.minimum(cap(q,(.330,1.36,.03),(.318,1.06,.115),.088,.080),cap(q,(.318,1.06,.115),(.258,fundo+.01,.200),.080,.034))-s,.055)
        else: d=smin(d,cap(q,(.330,1.36,.0),(.330,max(atras,1.02),-.02),.080,.070)-s,.05)
        return d
    def f(p):
        x,y,z=p[...,0],p[...,1],p[...,2]; u=fase(p,polo,nb,onda); g=gomo(u); d=massa(p)-relevo(p,polo,nb,amp,onda)
        cx=np.where(p[...,2]>.02,fundo+.035,atras); d=smax(d,cx+.085*(1-g)**1.3-y,.012)                                   # pontas
        # abertura da cara: oval por baixo; em cima manda a franja
        ab=ell(p,(0,1.215,.40),(.275,.335,.40)); xf=x-lado
        if franja=='franja': li=linha-.035*np.cos(x*7)*0+.055*(1-g)+.05*(ax_(x)/.3)**2*-1
        elif franja=='meio': li=1.60-.62*np.clip(np.abs(xf)-.015,0,1)**.75*1.05
        elif franja=='lado': li=1.585-.50*np.clip(xf+.13,0,1)**.95-1.25*np.clip(-(xf+.13),0,1)+.028*(1-g)
        else: li=linha
        return smax(d,-smax(ab,(y-li),.02),.014)
    P.sdf('Cabelo',f,(-.52,min(fundo,atras)-.03,-.46),(.52,1.85,.46),.0062,corcab(ck,polo,nb,onda),'cabelom'); maior(P); return f
ax_=np.abs
def degrade(ck,pele):
    ck,pele=A(ck),A(pele)
    return lambda v:(lambda t:pele*.80*(1-t)+(ck*.75+pele*.10)*t)(ss(1.24,1.50,np.asarray(v)[:,1])[:,None])
def barba(P,ck,cc,grossa=.012,sobe=1.30,boca=1.262):
    """barba inteira: abraça o queixo, sobe pelas patilhas e deixa a boca livre"""
    C,R=cc
    def f(p):
        x,y,z=p[...,0],p[...,1],p[...,2]; ax=np.abs(x); u=(np.arctan2(x,z)*26/(2*np.pi)); g=gomo(u+.2*np.sin(y*22)); d=ell(p,C,R)-grossa*(.75+.45*g)*ss(sobe+.12,1.16,y)-.004; li=1.172-.25*np.clip(ax-.05,0,1); d=smax(d,np.maximum(y-li-.010*g,ax-.165-.02*g),.012); return smax(smax(d,-(ell(p,C,R)+.012),.004),.02-z,.01)
    P.sdf('Barba',f,(-.42,.90,-.02),(.42,1.50,.42),.0050,corcab(ck,(0,0),26,.1,22),'cabelom')
    def b(p): x,y,z=p[...,0],p[...,1],p[...,2]; ax=np.abs(x); e=np.abs(y-(boca+.040-.55*np.clip(ax-.03,0,1)))-.016*ss(.115,.02,ax); return smax(np.where(z>.1,np.abs(ell(p,C,R)-.010)-.012,.05),np.maximum(e,ax-.105),.008)-.002
    P.sdf('Bigodes',b,(-.14,1.20,.1),(.14,1.36,.42),.0036,lambda v:np.tile(A(ck)*.85,(len(v),1)),'cabelom')
def curto(P,ck,franja='franja',nb=20,polo=(.02,-.08),amp=.020,linha=1.50,nuca=1.20,vol=0.,bagunca=0.,lados='madeixa',torc=.0,pele=(.8,.6,.5)):
    """cabelo curto: massa com volume em cima, patilhas e nuca com pontas"""
    rp=lados=='rapado'; CC,RR=(0,1.395+vol*.35,-.020),((.378,.352+vol*.65,.358) if rp else (.392,.362+vol*.65,.372))
    def f(p):
        x,y,z=p[...,0],p[...,1],p[...,2]; u=fase(p,polo,nb,bagunca,14.,1.75,torc); g=gomo(u); d=ell(p,CC,RR)
        if franja=='topete': d=smin(d,ell(p,(.02,1.675+vol*.6,.150),(.205,.115+vol,.205)),.09); 
        if franja=='lado': d=smin(d,ell(p,(.06,1.655+vol*.4,.10),(.27,.085,.21)),.08)
        d=d-relevo(p,polo,nb,amp,bagunca,14.,torc); ax=np.abs(x)
        fr=dict(franja=linha+.055*(1-g)-.03*(ax/.3)**2,topete=1.585+.018*(1-g)+.0*ax,lado=1.590-.17*np.clip(x+.14,0,1)-.55*np.clip(-(x+.14),0,1)+.030*(1-g))[franja]
        lat=1.315+.045*(1-g); ore=lat+(fr-lat)*ss(.02,.26,z); li=np.where(z>-.02,ore,nuca+(lat-nuca)*ss(-.22,-.02,z)+.030*(1-g)); return smax(d,li-y,.016)
    if lados=='rapado':
        g0=f; cor_=A(ck)*.55
        P.sdf('Rapado',lambda p:smax(ell(p,(0,1.352,-.004),(.376,.347,.350)),np.where(p[...,2]>-.02,1.30+.27*ss(.02,.26,p[...,2]),1.21)-p[...,1],.010),(-.42,1.15,-.40),(.42,1.75,.40),.0065,degrade(ck,pele),'rapado'); f=lambda p:smax(g0(p),(1.515-.05*ss(-.1,-.3,p[...,2])+.03*gomo(fase(p,polo,nb)))-p[...,1],.020)
    P.sdf('Cabelo',f,(-.48,1.12,-.46),(.48,1.92,.46),.0062,corcab(ck,polo,nb,bagunca,14.,torc),'cabelom'); return f
def cachos(P,ck,n=250,rapado=False,r0=.036,sem=12,vol=.030,franja=1.52,nuca=1.20,pele=(.5,.35,.25)):
    """só caracóis: cada um é uma mola gorda deitada sobre a cabeça; os de baixo mais curtos"""
    r=np.random.default_rng(sem); ck=A(ck); CC,RR=(0,1.385,-.015),(.372,.348,.350); M=Malha(); H=Cabeca(CC,A(RR)+.004)
    lin=lambda z:np.where(z>-.02,1.315+(franja-1.315)*ss(.02,.27,z),nuca+(1.315-nuca)*ss(-.22,-.02,z)); alto=1.47
    P.sdf('Massa',lambda p:smax(ell(p,CC,A(RR)+(.004 if not rapado else -.004)),lin(p[...,2])+(.0 if rapado else .022)-p[...,1],.012),(-.44,1.12,-.44),(.44,1.80,.44),.0065,degrade(ck,pele) if rapado else (lambda v:np.tile(ck*.5,(len(v),1))),'rapado')
    for k in range(n*3):
        u=(k+.5)/(n*3); a=math.acos(1-u*1.62); f=(k*2.399963)%(2*math.pi); p=A(CC)+A(RR)*A(math.sin(a)*math.sin(f),math.cos(a),math.sin(a)*math.cos(f)); yl=float(lin(p[2]))+.030
        if p[1]<(max(yl,alto) if rapado else yl-.030) or r.random()>.80: continue
        t=float(np.clip((p[1]-1.30)/.36,0,1)); mola(M,H,math.degrees(a),math.degrees(f),ck*(1.+.30*r.random()),r,r0*(.72+.36*t)*(.88+.26*r.random()),vol*(.35+1.0*t)*(.8+.5*r.random()))
    P.geo('Cachos',M,'cabelo')
def mola(M,H,a,f,cor,g,r,alt):
    """caracol fechado: espiral que abre do centro para fora e desce até encostar à cabeça"""
    p,n=H.pt(a,f,.0); d=nrm(n+g.normal(0,.22,3)); u=nrm(np.cross(d,A(.3,.2,.9))); v=np.cross(d,u); f0=g.uniform(0,6.3); sg=g.choice((-1,1)); vt=1.45+.5*g.random(); m=20; t=np.linspace(0,1,m); an=f0+sg*t*vt*2*np.pi; rr=r*(.18+.82*t**.8); h=alt+r*.55*(1-t)-(.004+alt*.55)*t; P=p+d*h[:,None]+u*(np.cos(an)*rr)[:,None]+v*(np.sin(an)*rr)[:,None]; M.madeixa(P,np.tile(d,(m,1)),r*.46,r*.42,cor,n=28,raiz=.55,meio=.5,vinco=.12,tom=g.uniform(-.3,.45))
def existente(P,seq,amp=.012,nb=30,vox=.0058,polo=(0,-.05),onda=.05,soma=.0,rx='Cabelo'):
    """o penteado que a personagem já tinha, com sulcos e cor madeixa a madeixa"""
    import re
    for m in seq:
        if not re.match(rx,m['nome']): continue
        ck=m['corf'](np.stack([(m['lo']+m['hi'])/2,(m['lo']+m['hi'])/2+A(0,.1,.1)]).astype('f4')); import refaz; ck={30:A(.20,.78,.75),32:A(.97,.45,.68),79:A(.95,.45,.10),62:A(.80,.63,.30),63:A(.80,.63,.30)}.get(P.id,np.clip(refaz.cor(re.sub('^Cabelo_','',m['nome'])),.06,1)); g=m['f']; P.sdf('Cabelo',lambda p,g=g:g(p)-relevo(p,polo,nb,amp,onda)-soma,m['lo']-.02,m['hi']+.02,max(vox,float((m['hi']-m['lo']).max())/190),corcab(ck,polo,nb,onda),'cabelom')

def pontas(P,F,ck,n=26,sem=5,L=.20,W=.040,sobe=.040,lado=.5,ymin=1.50):
    """madeixas soltas por cima, presas pela raiz, a apontar para vários lados: despenteado"""
    import cabelo58 as C8; r=np.random.default_rng(sem); M=Malha(); CC,RR=(0,1.40,-.02),(.40,.38,.38)
    for k in range(n):
        a=8+62*math.sqrt((k+.5)/n); f=k*137.5%360; f=f-360 if f>180 else f; p0=C8.topo(CC,RR,a,f)
        if p0[1]<ymin: continue
        C8.cai(M,F,p0,C8.rad(f+r.uniform(-60,60)*lado),L*r.uniform(.8,1.3),W*r.uniform(.8,1.2),A(ck)*1.08,E=.017,tom=r.uniform(-.3,.5),h=(-.002,sobe*.55,sobe*r.uniform(.4,1.3)),onda=.25,fase=k*1.3,nond=1.4,q=.18)
    P.geo('Pontas',M,'cabelo')
