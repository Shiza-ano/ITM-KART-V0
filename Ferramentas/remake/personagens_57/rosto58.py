"""caras CARTOON (28/12, 2.ª volta): tudo são peças por FORA da cabeça, como o Paulo já tinha — boca em chapa saliente, dentes e língua por cima,
olhos que trocam de forma, sobrancelhas em barra. A cabeça fica lisa. No jogo: uma peça por expressão, liga/desliga (sem blendshapes)."""
import numpy as np, math
from geo57 import *; from refaz import smin,smax,ell
PRETO=(.014,.012,.016); BOCA=(.25,.035,.075); LING=(.90,.30,.36); DENTE=(.97,.96,.93)
def poli(q,P):
    """distância 2D (com sinal) a um polígono fechado"""
    x,y=q[...,0],q[...,1]; P=np.asarray(P,'f4'); d=np.full(x.shape,9.,'f4'); s=np.ones(x.shape,'f4'); n=len(P)
    for i in range(n):
        a,b=P[i],P[i-1]; ex,ey=b-a; wx,wy=x-a[0],y-a[1]; t=np.clip((wx*ex+wy*ey)/(ex*ex+ey*ey+1e-12),0,1); d=np.minimum(d,(wx-ex*t)**2+(wy-ey*t)**2)
        c1,c2,c3=y>=a[1],y<b[1],ex*wy>ey*wx; s=np.where((c1&c2&c3)|(~c1&~c2&~c3),-s,s)
    return s*np.sqrt(d)
def linha(q,P):
    x,y=q[...,0],q[...,1]; d=np.full(x.shape,9.,'f4')
    for a,b in zip(P[:-1],P[1:]): ex,ey=b[0]-a[0],b[1]-a[1]; wx,wy=x-a[0],y-a[1]; t=np.clip((wx*ex+wy*ey)/(ex*ex+ey*ey+1e-12),0,1); d=np.minimum(d,np.hypot(wx-ex*t,wy-ey*t))
    return d
def chapa(cab,s2,alt,esp,k=.007):
    """peça que abraça a cabeça: contorno 2D s2, centro a 'alt' da pele, meia espessura 'esp', cantos redondos"""
    return lambda q:smax(s2(q),np.where(q[...,2]>.05,np.abs(cab(q)-alt)-esp,.05),k)
def D(w,h,y,sobe=.018,n=20):
    """boca em D: em cima curva suave com os cantos levantados, em baixo redonda"""
    t=np.linspace(-1,1,n); c=[(w*a,y+sobe*a*a) for a in t]; b=[(w*math.cos(a),y+sobe*math.cos(a)**2-h*math.sin(a)**.85) for a in np.linspace(.05,math.pi-.05,n)]; return c+b
def arco(x0,y0,w,h,n=14): return [(x0+w*a,y0+h*(1-a*a)) for a in np.linspace(-1,1,n)]
OV=lambda x,y,w,h,n=28:[(x+w*math.cos(a),y+h*math.sin(a)) for a in np.linspace(0,2*math.pi,n,endpoint=False)]
EX=dict(
 neutro=dict(boca=('arco',.045,-.012)), piscar=dict(boca=('arco',.045,-.012),olho='fechado'),
 falar=dict(boca=('oval',.040,.030),dy=.006), contente=dict(boca=('D',.082,.066,.020),dy=.008),
 gargalhada=dict(boca=('D',.112,.112,.028),olho='riso',dy=.030), zangado=dict(boca=('grelha',.074,.030),olho='cortado',inc=.42,dy=-.022),
 assustado=dict(boca=('oval',.044,.062),olho='grande',inc=-.24,dy=.046,gota='suor'), triste=dict(boca=('arco',.050,.022),inc=-.42,dy=.006,gota='lagrima',olho='triste'),
 malandro=dict(boca=('torta',.062),olho='pisca1',inc=.14,dy=.004), malandro2=dict(boca=('torta',.056),inc=.12,dy=.0), tonto=dict(boca=('onda',.062),olho='xis',inc=-.12,dy=.020))
def rosto(expr,pele,cc,ce,olhos,eR=(.0525,.075,.030),lab=None,fem=False,mult=1.,barba=False,y0=1.262,ory=None):
    e={**dict(olho='normal',inc=0.,dy=0.,gota=''),**EX[expr]}; C,R=cc; cab=lambda q:ell(q,C,R); L=[]; fa=lambda c:(lambda v:np.tile(A(c),(len(v),1)))
    def pe(n,s2,alt,esp,c,cx,t,vox=.0034,k=.007): (x0,y0_,x1,y1)=cx; L.append((n,'sdf',chapa(cab,s2,alt,esp,k),(x0-.02,y0_-.02,.10),(x1+.02,y1+.02,.42),vox,fa(c),t))
    L.append(('Rosto','sdf',cab,A(C)-A(R)-.03,A(C)+A(R)+.03,.008,fa(pele),'pele'))
    # ---- boca
    b=e['boca']; m=mult; topo,fundo=y0+.012,y0-.012
    if b[0] in('D','oval','grelha'):
        if b[0]=='D': w,h=b[1]*m,b[2]*m; P=D(w,h,y0+.010,b[3]*m); topo=y0+.010; fundo=y0+.010-h
        elif b[0]=='oval': w,h=b[1]*m,b[2]*m; yc=y0-.020; P=OV(0,yc,w,h); topo,fundo=yc+h,yc-h
        else: w,h=b[1]*m,b[2]*m; yc=y0-.014; P=[(w*x,yc+h*y-(.012*x*x)) for x,y in((-1,-.8),(-.7,-1),(0,-1),(.7,-1),(1,-.8),(.92,.5),(.6,.9),(0,1),(-.6,.9),(-.92,.5))]; topo,fundo=yc+h,yc-h-.012
        cx=(-w-.03,fundo-.03,w+.03,topo+.05); s=lambda q:poli(q,P)-.004
        if lab is not None: pe('Labios',lambda q:poli(q,P)-.0135,.006,.011,lab,cx,'liso')
        pe('Boca',s,.010,.013,BOCA,cx,'liso')
        if b[0]=='D':
            hd=.30*h if h<.09 else .24*h; pe('Dentes',lambda q:smax(smax(poli(q,P)+.004,(topo+b[3]*m*(q[...,0]/w)**2-hd)-q[...,1],.006),-9+0*q[...,0],.001),.022,.0075,DENTE,cx,'dentes')
            pe('Lingua',lambda q:smax(np.hypot(q[...,0]/1.25,q[...,1]-(fundo+.004))-.50*h*1.05,poli(q,P)+.007,.006),.020,.0065,LING,cx,'lingua')
        elif b[0]=='oval' and h>.05: pe('Lingua',lambda q:smax(np.hypot(q[...,0]/1.2,q[...,1]-(fundo+.002))-.032,poli(q,P)+.007,.006),.020,.0065,LING,cx,'lingua')
        elif b[0]=='oval': pe('Dentes',lambda q:smax(poli(q,P)+.004,(topo-.016)-q[...,1],.005),.022,.007,DENTE,cx,'dentes')
        else: pe('Dentes',lambda q:smax(poli(q,P)+.005,.0032-np.minimum(np.abs(q[...,1]-yc+.012*(q[...,0]/w)**2),np.abs(np.mod(q[...,0]+w*3+w*.18,w*.36)-w*.18)),.003),.022,.008,DENTE,cx,'dentes',.0028,.004)
    else:
        w=b[1]*m; P=arco(0,y0+(.010 if b[0]=='arco' and b[2]<0 else -.012),w,b[2]) if b[0]=='arco' else [(w*t,y0-.006+.030*max(0,t)**1.6+.006*t) for t in np.linspace(-1,1.05,14)] if b[0]=='torta' else [(w*t,y0-.008+.011*math.sin(t*9)) for t in np.linspace(-1,1,26)]
        rb=.0085; cx=(-w-.03,y0-.05,w+.03,y0+.06); pe('Boca',lambda q:linha(q,P)-rb-(.0035 if lab is not None else 0),.006,.010,BOCA if lab is None else lab,cx,'liso',.0030,.006); topo=max(p[1] for p in P)+.008; fundo=min(p[1] for p in P)-.008
    if barba:   # bigode e pera em peças lisas, como as de agora; acompanham a boca
        for s in(1,-1): Q=[(s*.012,topo+.024),(s*.040,topo+.026),(s*.066,topo+.014)]; pe('Bigode',lambda q,Q=Q:linha(q,Q)-.0085+.05*np.abs(q[...,0]*.05),.006,.008,PRETO,(-.09,topo-.01,.09,topo+.05),'cabelo0',.0030,.006)
        yb=min(fundo-.034,1.178); pe('Pera',lambda q:np.maximum(np.abs(q[...,0])-.026,np.abs(q[...,1]-yb)-.013)-.007,.007,.011,PRETO,(-.05,yb-.04,.05,yb+.04),'cabelo0')
    # ---- olhos
    O=Malha(); S_=Malha(); o=e['olho']
    for k,(ox,oy,oz) in enumerate(olhos):
        s=1 if ox>0 else -1; f=o if o!='pisca1' else('normal' if s>0 else 'riso'); es=1.20 if f=='grande' else 1.; r=A(eR)*A(es,es,1.); c=A(ox,oy,oz); cx=(ox-.10,oy-.12,ox+.10,oy+.12)
        if f in('normal','grande','triste'):
            O.bola(c,r,PRETO,30,20); g=.62 if f=='grande' else 1.15 if f=='triste' else 1.; S_.bola(c+A(-.017*es,.036*es,r[2]*.80),(.0170*g,.0185*g,.010),(1,1,1),16,10); S_.bola(c+A(.017*es,-.032*es,r[2]*.84),(.0085*g,.0095*g,.006),(1,1,1),12,8)
        elif f=='cortado':   # zangado: o olho é cortado a direito por cima
            L.append(('Olho','sdf',lambda q,c=c,r=r,s=s:smax(ell(q,c,r),q[...,1]-(c[1]+.024+s*(q[...,0]-c[0])*.62),.005),c-r-.01,c+r+.01,.0036,fa(PRETO),'olho')); S_.bola(c+A(-s*.004-.010,-.010,r[2]*.86),(.013,.013,.008),(1,1,1),14,8)
        else:
            if f=='fechado': Q=[arco(ox,oy-.010,.046,-.020)]
            elif f=='riso': Q=[arco(ox,oy-.022,.046,.044)]
            else: Q=[[(ox-.040,oy+.044),(ox+.040,oy-.044)],[(ox-.040,oy-.044),(ox+.040,oy+.044)]]
            pe('Olho',lambda q,Q=Q:np.minimum.reduce([linha(q,a) for a in Q])-.0105,.007,.012,PRETO,cx,'liso',.0032,.007)
        if fem and f in('normal','triste','grande'):   # pestana
            for j,(a,l) in enumerate(((62,.030),(40,.026))): a=math.radians(a); p0=(ox+s*r[0]*math.cos(a)*.95,oy+r[1]*math.sin(a)*.95); Q=[p0,(p0[0]+s*l*.9,p0[1]+l*.55)]; pe('Pestana',lambda q,Q=Q:linha(q,Q)-.0055,.010,.008,PRETO,cx,'liso',.0032,.005)
        # ---- sobrancelha: barra redonda
        by=oy+eR[1]+.034+e['dy']+(.020 if o=='pisca1' and s>0 else 0)-(.016 if f=='cortado' else 0); i=e['inc']; Q=[(ox+s*t,by+i*t*1.-.10*abs(t)*(0 if i>.2 else 1)+.0) for t in np.linspace(-.046,.046,7)]; pe('Sobrancelha',lambda q,Q=Q:linha(q,Q)-(.0135 if not fem else .0095),.010,.013,A(ce)*.75,(ox-.09,by-.06,ox+.09,by+.06),'cabelo0',.0034,.008)
    if e['gota']:
        gx,gy,g=(.205,1.268,.021) if e['gota']=='lagrima' else(.255,1.470,.026); x0,_=gx,0
        def gota(q): x,y=q[...,0]-gx,q[...,1]-gy; w=np.clip((y+g)/(3.4*g),0,1); return np.where(y<0,np.hypot(x,y)-g,np.maximum(np.abs(x)-g*np.sqrt(np.clip(1-(y/(2.2*g)),0,1))**1.5,y-2.2*g))
        pe('Gota',gota,.012,.014,(.35,.72,1.),(gx-.05,gy-.05,gx+.05,gy+.09),'gota')
    L+=[('Olhos','geo',O,'olho'),('Brilhos','geo',S_,'brilho')]; return L
from rosto57 import junta,TIRA
NOMES=('Rosto','Labios','Boca','Dentes','Lingua','Bigode','Pera','Olho','Olhos','Brilhos','Pestana','Sobrancelha','Gota')
