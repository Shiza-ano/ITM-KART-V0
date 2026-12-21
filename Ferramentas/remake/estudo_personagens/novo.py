# Paulo novo (estudo, fora do jogo): malhas por SDF + marching cubes. Eixos do Unity: x, y cima, z frente.
import numpy as np, pickle, math
from skimage.measure import marching_cubes
rng=np.random.default_rng(7); PARTS=[]
def hx(h): h=h.lstrip('#'); return np.array([int(h[i:i+2],16)/255 for i in (0,2,4)])
def ss(a,b,x): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
def mix(a,b,t): return a+(b-a)*np.asarray(t)[...,None]
def smin(a,b,k): h=np.clip(.5+.5*(b-a)/k,0,1); return b+(a-b)*h-k*h*(1-h)
def smax(a,b,k): return -smin(-a,-b,k)
def ell(p,c,r):
    q=(p-np.array(c,'f4')); r=np.array(r,'f4'); k0=np.sqrt(((q/r)**2).sum(-1))+1e-9; k1=np.sqrt(((q/r**2)**2).sum(-1))+1e-9
    return k0*(k0-1)/k1
def cap(p,a,b,ra,rb=None):
    a=np.array(a,'f4'); b=np.array(b,'f4'); rb=ra if rb is None else rb; ba=b-a; t=np.clip(((p-a)@ba)/(ba@ba),0,1)
    return np.linalg.norm(p-a-t[...,None]*ba,axis=-1)-(ra+(rb-ra)*t)
def rbox(p,c,h,r):
    q=np.abs(p-np.array(c,'f4'))-(np.array(h,'f4')-r); return np.linalg.norm(np.maximum(q,0),axis=-1)+np.minimum(q.max(-1),0)-r
def torus_e(p,c,rx,rz,r,flat=1.0):   # anel elíptico deitado
    x,y,z=(p-np.array(c,'f4')).T if p.ndim==2 else np.moveaxis(p-np.array(c,'f4'),-1,0)
    k=np.sqrt((x/rx)**2+(z/rz)**2)+1e-6; d=(k-1)*min(rx,rz); return np.sqrt(d*d+(y/flat)**2)-r
def seg2(u,v,pts,w):   # distância 2D a uma linha com largura variável
    best=np.full(u.shape,9.,'f4')
    for (a,b,wa,wb) in zip(pts[:-1],pts[1:],w[:-1],w[1:]):
        a=np.array(a);b=np.array(b);d=b-a;t=np.clip(((u-a[0])*d[0]+(v-a[1])*d[1])/(d@d),0,1)
        best=np.minimum(best,np.hypot(u-a[0]-t*d[0],v-a[1]-t*d[1])-(wa+(wb-wa)*t))
    return best
def malha(nome,f,lo,hi,vox,cor,mat,tris=None,xf=None):
    lo=np.array(lo);hi=np.array(hi);n=np.ceil((hi-lo)/vox).astype(int)+1
    g=np.stack(np.meshgrid(*[lo[i]+vox*np.arange(n[i]) for i in range(3)],indexing='ij'),-1).astype('f4')
    d=np.stack([f(s) for s in g])   # fatia a fatia
    v,t,_,_=marching_cubes(d,0.0); v=v*vox+lo
    c=cor(v.astype('f4'))
    if xf: v=xf(v)
    PARTS.append(dict(nome=nome,v=v.astype('f4'),t=t.astype('i4'),c=np.clip(c,0,1).astype('f4'),mat=mat,tris=int(tris*.62) if tris and tris>1000 else tris)); print(nome,len(v),len(t),flush=True)
def liso(h): c=hx(h); return lambda v: np.tile(c,(len(v),1))
xyz=lambda p:(p[...,0],p[...,1],p[...,2])

# ---------------------------------------------------------------- CABEÇA
def cab0(p):
    ax=p.copy(); ax[...,0]=np.abs(ax[...,0])
    d=ell(p,(0,1.365,-.005),(.352,.325,.325))
    d=smin(d,ell(p,(0,1.245,.045),(.262,.195,.25)),.12)          # maxilar e queixo
    d=smin(d,ell(ax,(.15,1.275,.19),(.11,.085,.1)),.09)      # bochechas
    d=smin(d,ell(ax,(.12,1.485,.215),(.12,.035,.08)),.07)        # arcada
    d=smax(d,-ell(ax,(.128,1.385,.385),(.075,.085,.06)),.05)     # órbitas
    return d
def nariz(p):
    ax=p.copy(); ax[...,0]=np.abs(ax[...,0])
    d=smin(ell(p,(0,1.335,.335),(.036,.03,.037)),ell(p,(0,1.365,.312),(.017,.04,.018)),.03)
    return smin(d,ell(ax,(.03,1.327,.322),(.021,.019,.022)),.018)
def boca2(p):
    x,y,z=xyz(p); return np.maximum(y-(1.258+1.1*x*x),(1.176+7.2*x*x-y)*.75)
def cabS(p):
    ax=p.copy(); ax[...,0]=np.abs(ax[...,0])
    d=smin(cab0(p),nariz(p),.03)
    o=ell(ax,(.36,1.345,-.015),(.036,.078,.056)); o=smax(o,-ell(ax,(.392,1.352,-.002),(.026,.05,.032)),.012)
    o=smin(o,ell(ax,(.375,1.345,.012),(.014,.022,.013)),.012)
    d=smin(d,o,.025)
    m=boca2(p); fr=p[...,2]>.1
    d=d-np.where(fr,.0075*np.exp(-(m/.013)**2),0)                 # lábios
    return np.where(fr,smax(d,-np.maximum(m,-(d+.06)),.006),d)
PELE,PELE2,PELE3=hx('#ab6f47'),hx('#8b5433'),hx('#c5805a'); PRETO=hx('#0d0b0b')
def corCab(v):
    x,y,z=xyz(v); ax=np.abs(x)
    c=mix(np.tile(PELE,(len(v),1)),PELE2,.55*ss(1.2,1.03,y))
    c=mix(c,hx('#c0704f'),.32*np.exp(-(((ax-.19)/.075)**2+((y-1.285)/.05)**2))*(z>.1))
    c=mix(c,hx('#b5674b'),.35*np.exp(-((x/.035)**2+((y-1.33)/.025)**2))*(z>.28))
    c=mix(c,PELE2,.45*(ax>.35)*ss(.03,-.02,np.abs(z+.0)-.02))
    # lábios e interior da boca
    m=boca2(v); d0=cab0(v); lab=np.exp(-((m-.004)/.009)**2)*(z>.15); c=mix(c,hx('#8d4a3b'),.75*lab)
    c=mix(c,hx('#3a0d10'),((m<.0)&(d0<-.008)&(z>.1)).astype(float))
    # fade: rente, com o contorno acertado à máquina
    zl=.155-.10*ss(1.42,1.25,y)+.03*ss(1.42,1.5,y)
    lado=ss(1.27,1.47,y)*ss(.008,-.008,z-zl)
    tras=ss(1.16,1.36,y)*ss(-.10,-.2,z)
    testa=ss(1.548,1.562,y+.5*x*x)
    orelha=ss(.018,.0,ell(np.abs(v)*[1,1,0]+v*[0,0,1],(.36,1.345,-.015),(.04,.08,.06)))
    h=np.maximum(np.maximum(lado,tras)*(1-orelha),testa); h=h*(.9+.1*np.sin(v@np.array([900,300,700]))*0+.1)
    return mix(c,PRETO,np.clip(h,0,.97))
malha('Cabeca',cabS,(-.44,.99,-.36),(.44,1.72,.42),.0058,corCab,'pele',26000)
def casca(p,mask,e,k=.007): d=np.abs(cab0(p))-e; return smax(d,mask,k)
def dentes(p):
    x,y,z=xyz(p); d=cab0(p); m=boca2(p)
    return np.where(z>.1,smax(smax(d+.014,-(d+.04),.006),np.maximum(m-.004,(1.258+1.1*x*x-.031)-y),.007),9)
malha('Dentes',dentes,(-.14,1.18,.2),(.14,1.3,.4),.003,liso('#f6f2ea'),'dente',1400)
malha('Lingua',lambda p:np.maximum(ell(p,(0,1.178,.262),(.062,.03,.05)),cab0(p)+.012),(-.09,1.12,.18),(.09,1.24,.36),.004,liso('#c2565a'),'pele',500)
def zface(x,y):
    z=np.linspace(.1,.45,1500); p=np.stack([np.full(1500,x),np.full(1500,y),z],-1).astype('f4'); return z[np.argmax(cab0(p)>0)]
ze=zface(.128,1.388); print('ze',ze)
for s in (-1,1):
    ol=lambda p,g=0:ell(p,(s*.128,1.388,ze-.004),(.054+g,.074+g,.03+g))
    def cO(v):
        r=np.hypot((v[:,0]-s*.128)/.054,(v[:,1]-1.388)/.074); c=np.tile(hx('#0b0908'),(len(v),1))
        return mix(c,hx('#5a3018'),.85*ss(.25,-.75,(v[:,1]-1.388)/.074)*ss(.86,.7,r)*ss(.36,.46,r))
    malha('Olho',ol,(s*.128-.075,1.29,ze-.06),(s*.128+.075,1.48,ze+.06),.0035,cO,'olho',1500)
    for (dx,dy,r) in ((-.017,.03,.0165),(.017,-.028,.008)):
        q=(s*.128+dx,1.388+dy); zz=ze-.004+.03*math.sqrt(max(0,1-(dx/.054)**2-(dy/.074)**2))
        malha('Brilho',lambda p:ell(p,(*q,zz),(r,r*1.15,.005)),(q[0]-.025,q[1]-.025,zz-.012),(q[0]+.025,q[1]+.025,zz+.012),.002,liso('#ffffff'),'luz',250)
    lid=lambda p:smax(smax(ol(p,.009),-ol(p,.001),.003),(1.388+.056-.10*(p[...,0]-s*.128)*s)-p[...,1],.005)
    malha('Palpebra',lid,(s*.128-.085,1.40,ze-.06),(s*.128+.085,1.49,ze+.06),.003,liso('#8f5a39'),'pele',900)
    # sobrancelha afiada com risquinhos
    pts=[(s*.055,1.502),(s*.105,1.517),(s*.158,1.515),(s*.214,1.486)]
    br=lambda p:casca(p,seg2(p[...,0],p[...,1],pts,[.0125,.0165,.014,.003]),.011+.0018*np.sin((p[...,0]*s*1.0-p[...,1]*.9)*420),.008)+np.where(p[...,2]>.05,0,9)
    malha('Sobrancelha',br,(min(s*.03,s*.23),1.45,.1),(max(s*.03,s*.23),1.55,.42),.0032,liso('#130e0c'),'pelo',1500)
def barba(p):
    x,y,z=xyz(p); ax=np.abs(x)
    b=seg2(ax,y,[(.008,1.300),(.05,1.291),(.094,1.268)],[.0065,.0085,.002])
    cav=np.hypot(x/1.35,(y-1.118)*1.15)-.034; mosca=np.hypot(x,(y-1.166))-.010
    m=np.minimum(np.minimum(b,cav),mosca); return casca(p,m,.0075+.0016*np.sin(x*430+y*60),.008)+np.where(z>.05,0,9)
malha('Barba',barba,(-.13,1.05,.12),(.13,1.32,.42),.0032,liso('#130e0c'),'pelo',3500)
# cabelo de cima: volume base
def topo(p):
    x,y,z=xyz(p); m=(1.553+.008*np.sin(x*38)*np.cos(z*31)-.05*ss(-.05,-.25,z))-y
    return smax(ell(p,(0,1.375,-.02),(.372,.362,.352)),m,.05)
malha('CabeloBase',topo,(-.4,1.46,-.4),(.4,1.76,.36),.008,liso('#100d0c'),'cabelo',2500)
# mechas
def mecha(raiz,dirv,comp,larg,esp,alt,queda,onda,cor,ctr=np.array([0,1.375,-.02]),R=np.array([.372,.362,.352]),tw=0,N=11,M=10):
    p=np.array(raiz,float); d=np.array(dirv,float); pts=[];ns=[]
    for i in range(N):
        n=(p-ctr)/R**2; n/=np.linalg.norm(n); pts.append(p.copy()); ns.append(n)
        d=d-n*(d@n); d/=np.linalg.norm(d); l=np.cross(n,d); d2=d+l*onda*math.cos(i*.75+onda*40); d2/=np.linalg.norm(d2)
        p=p+d2*comp/(N-1); q=(p-ctr)/R; p=ctr+(p-ctr)/np.linalg.norm(q)
    pts=np.array(pts);ns=np.array(ns);s=np.linspace(0,1,N)
    h=alt*np.sin(np.pi*np.minimum(1,s*1.02))**.8-queda*s**3
    pts=pts+ns*h[:,None]; T=np.gradient(pts,axis=0); T/=np.linalg.norm(T,axis=1)[:,None]
    V=[];C=[]
    pf=np.interp(s,[0,.12,.4,.75,1],[.5,.85,1,.68,.04])
    for i in range(N):
        n=ns[i]-T[i]*(ns[i]@T[i]); n/=np.linalg.norm(n); l=np.cross(n,T[i]); a=tw*s[i]; n,l=n*math.cos(a)+l*math.sin(a),l*math.cos(a)-n*math.sin(a)
        for j in range(M):
            t=2*math.pi*j/M; co,si=math.cos(t),math.sin(t); r=1+.10*math.cos(3*t)
            V.append(pts[i]+l*co*larg*.5*pf[i]*r+n*si*esp*.5*pf[i]**.6*r); C.append(cor*(0.65+.85*s[i]*(si>.1)+.25*(si>.6)))
    F=[]
    for i in range(N-1):
        for j in range(M): a=i*M+j;b=i*M+(j+1)%M;c=a+M;e=b+M; F+=[(a,b,c),(b,e,c)]
    V+= [pts[0],pts[-1]+T[-1]*.004]; C+=[cor*.6,cor*1.4]; k=N*M
    for j in range(M): F+=[(k,(j+1)%M,j),(k+1,(N-1)*M+j,(N-1)*M+(j+1)%M)]
    return np.array(V),np.array(F),np.array(C)
def junta(nome,ls,mat):
    V=[];F=[];C=[];o=0
    for v,f,c in ls: V.append(v);F.append(f+o);C.append(c);o+=len(v)
    PARTS.append(dict(nome=nome,v=np.concatenate(V).astype('f4'),t=np.concatenate(F).astype('i4'),c=np.clip(np.concatenate(C),0,1).astype('f4'),mat=mat,tris=None if mat=='metal' else 14000)); print(nome,o)
CO=hx('#241c18'); ctr=np.array([0,1.375,-.02]);R=np.array([.372,.362,.352]); M_=[]
sup=lambda x,z:np.array([x,ctr[1]+R[1]*math.sqrt(max(.02,1-(x/R[0])**2-((z-ctr[2])/R[2])**2)),z])
linhas=[(-.27,5,.20),(-.215,7,.23),(-.155,8,.25),(-.095,9,.25),(-.035,9,.25),(.025,9,.25),(.085,9,.24),(.14,8,.23)]
for zi,(z0,n,comp) in enumerate(linhas):
    w=.30*math.sqrt(max(.1,1-((z0+.02)/.36)**2))
    for i in range(n):
        x=-w+2*w*(i+.5*(zi%2)*.9)/(n-1+.45)+rng.uniform(-.012,.012); z=z0+rng.uniform(-.015,.015)
        d=np.array([x*1.5+rng.uniform(-.28,.28),0,1.0])
        M_.append(mecha(sup(x,z),d,comp*rng.uniform(.85,1.12),rng.uniform(.072,.098),rng.uniform(.036,.05),rng.uniform(.026,.05),rng.uniform(-.018,.012),rng.uniform(-.35,.35),CO*rng.uniform(.8,1.25),tw=rng.uniform(-.5,.5)))
for i,x in enumerate(np.linspace(-.25,.25,10)):    # franja desfiada
    M_.append(mecha(sup(x,.2-.35*x*x*2),np.array([x*.5+rng.uniform(-.25,.25),-.3,1]),rng.uniform(.13,.175)-.12*abs(x),rng.uniform(.066,.085),.036,rng.uniform(.02,.032),rng.uniform(-.012,.0),rng.uniform(-.3,.3),CO*rng.uniform(.9,1.3),tw=rng.uniform(-.3,.3)))
c2=np.array([0,1.365,-.005]);R2=np.array([.355,.328,.328])
for fila,(y0,n,lar,comp) in enumerate([(1.615,8,.215,.27),(1.54,9,.235,.27),(1.46,8,.225,.25),(1.38,8,.215,.25),(1.30,7,.18,.21)]):   # nuca comprida (warrior)
    for i in range(n):
        x=-lar+2*lar*i/(n-1)+rng.uniform(-.01,.01); q=1-(x/R2[0])**2-((y0-c2[1])/R2[1])**2; r=np.array([x,y0,c2[2]-R2[2]*math.sqrt(q)])
        M_.append(mecha(r,np.array([x*.35+rng.uniform(-.2,.2),-1,0]),comp*rng.uniform(.85,1.1)*(1-.8*abs(x)),rng.uniform(.058,.076),.032,.016,rng.uniform(-.04,-.012),rng.uniform(-.3,.3),CO*rng.uniform(.8,1.2),ctr=c2,R=R2,tw=rng.uniform(-.3,.3)))
junta('Mechas',M_,'cabelo')

# ---------------------------------------------------------------- T-SHIRT
VERDE,VESC=hx('#1fc4ac'),hx('#0a6a5e')
def dobra(p,a,b,w,amp,frente):
    a=np.array(a,'f4');b=np.array(b,'f4');x,y,z=xyz(p);d=b-a;t=np.clip(((x-a[0])*d[0]+(y-a[1])*d[1])/(d@d),0,1)
    r=np.hypot(x-a[0]-t*d[0],y-a[1]-t*d[1]); return amp*np.exp(-(r/w)**2)*np.sin(np.pi*np.clip(t*.9+.08,0,1))*ss(-.02,.05,z*frente)
DOB=[((-.23,.92),(-.10,.80),.018,.010,1),((.23,.92),(.09,.83),.018,.010,1),((-.24,.86),(-.15,.72),.016,.008,1),((.24,.85),(.17,.68),.016,.009,1),
     ((-.21,.53),(-.13,.66),.017,.009,1),((.20,.53),(.15,.63),.016,.008,1),((-.05,.52),(-.02,.60),.015,.006,1),((.07,.52),(.05,.59),.014,.006,1),
     ((-.22,.92),(.02,.80),.022,.011,-1),((.22,.90),(-.02,.72),.022,.011,-1),((-.2,.55),(.05,.62),.02,.010,-1),((.2,.60),(-.04,.56),.018,.008,-1)]
def corpo(p):
    x,y,z=xyz(p); q=p.copy(); f=1+.09*ss(.86,.5,y); q[...,0]=x/f; q[...,2]=z/(f*(1+.05*np.sin((y-.5)*6)))
    d=rbox(q,(0,.765,0),(.243,.262,.152),.105)
    d=smax(d,(y+.30*np.abs(x)-1.045)*.95,.06); ax=np.stack([np.abs(x),y,z],-1); d=smin(d,cap(ax,(0,.93,0),(.262,.893,0),.092,.084),.05)   # ombros descaídos
    for a in DOB: d=d-dobra(p,*a)+dobra(p-np.array([0,a[2]*1.7,0],'f4'),a[0],a[1],a[2],a[3]*.6,a[4])
    return d-.0035*np.sin(x*36+z*20)*ss(.62,.5,y)
def tee(p):
    d=corpo(p); y=p[...,1]; d=smax(d,(.505+.012*np.cos(p[...,0]*9))-y,.012); d=np.where(y<.6,smax(d,-(corpo(p)+.016),.004),d)
    return d-.0035*np.exp(-((y-.545)/.0022)**2)*0+.0028*np.exp(-((y-.543)/.0028)**2)
def corTee(v):
    x,y,z=xyz(v); c=mix(np.tile(VERDE,(len(v),1)),VESC,.75*ss(.86,.5,y)); c=mix(c,hx('#05443c'),.6*(np.abs(y-.543)<.003)); 
    return mix(c,hx('#063f38'),((corpo(v)<-.009)&(y<.6)).astype(float))
malha('Tshirt',tee,(-.38,.47,-.23),(.38,1.06,.23),.0052,corTee,'tecido',15000)
malha('Gola',lambda p:torus_e(p,(0,1.004,.012),.146,.122,.0125,1.7)+.0012*np.sin(np.arctan2(p[...,2],p[...,0])*90),(-.18,.96,-.14),(.18,1.06,.16),.0042,liso('#0b6458'),'tecido',2600)
# braços (locais ao ombro) ----------------------------------------
def braco(s):
    a=math.radians(12*s); ca,sa=math.cos(a),math.sin(a); O=np.array([s*.262,.95,0.])
    def xf(v): return np.stack([v[:,0]*ca-v[:,1]*sa,v[:,0]*sa+v[:,1]*ca,v[:,2]],-1)+O
    def mg(p):
        x,y,z=xyz(p); th=np.arctan2(z,x); r=.094+.020*ss(-.02,-.2,y)+.005*np.sin(3*th+y*26)*ss(0,-.12,y)+.004*np.sin(y*75+2*np.sin(th*2))*ss(.02,-.06,y)
        cy=np.maximum((np.hypot(x,z*.98)-r)*.95,-.205+.006*np.sin(2*th)-y); return smin(smax(cy,y+.03,.10),ell(p,(-s*.02,-.062,0),(.088,.078,.098)),.05)
    def mang(p): d=mg(p); y=p[...,1]; q=np.hypot(p[...,0],p[...,2]*.98); d=np.where(y<-.1,smax(d,-np.maximum(q-.094,y+.12),.006),d); return d+.0028*np.exp(-((y+.176)/.003)**2)
    cm=lambda v:mix(mix(mix(np.tile(VERDE,(len(v),1)),VESC,.6*ss(.05,-.22,v[:,1])),hx('#05443c'),.6*(np.abs(v[:,1]+.176)<.003)),hx('#063f38'),((np.hypot(v[:,0],v[:,2])<.0975)&(v[:,1]<-.115)).astype(float))
    malha('Manga',mang,(-.14,-.23,-.14),(.14,.09,.14),.0048,cm,'tecido',5000,xf)
    i=-s   # para dentro (lado do corpo)
    def mao(p):
        d=cap(p,(0,-.1,0),(0,-.25,.004),.066,.054); d=smin(d,cap(p,(0,-.25,.004),(0,-.335,.008),.054,.047),.02)
        d=smin(d,ell(p,(i*.006,-.385,.012),(.043,.062,.062)),.03)
        for k,(z,c) in enumerate(((.056,.0),(.026,.008),(-.004,.006),(-.032,-.004))):
            m=(i*.018,-.452-c,z+.004); d=smin(d,np.minimum(cap(p,(-i*.004,-.41,z),m,.0205,.0195),cap(p,m,(i*.044,-.468-c*.6,z+.002),.0195,.0165)),.007)
        return smin(d,np.minimum(cap(p,(i*.012,-.365,.05),(i*.02,-.405,.09),.023,.021),cap(p,(i*.02,-.405,.09),(i*.03,-.437,.092),.021,.017)),.014)
    cp=lambda v:mix(np.tile(PELE,(len(v),1)),hx('#c98d68'),.5*ss(.02,.045,v[:,0]*i)*ss(-.34,-.38,v[:,1]))
    malha('Braco',mao,(-.09,-.51,-.09),(.09,-.09,.13),.0044,cp,'pele',6500,xf)
    if s>0:  # relógio
        malha('Bracelete',lambda p:np.maximum(np.abs(np.hypot(p[...,0],p[...,2]-.005)-.057)-.0055,np.abs(p[...,1]+.29)-.019)-.002,(-.08,-.33,-.08),(.08,-.25,.09),.0035,liso('#1b1c22'),'borracha',1500,xf)
        malha('Relogio',lambda p:rbox(p,(.058,-.29,.014),(.014,.033,.031),.010),(.03,-.34,-.03),(.09,-.24,.06),.003,liso('#c9ced6'),'metal',900,xf)
        malha('Ecra',lambda p:rbox(p,(.0705,-.29,.014),(.0035,.026,.024),.003),(.06,-.33,-.02),(.08,-.25,.05),.002,lambda v:mix(np.tile(hx('#06222c'),(len(v),1)),hx('#35e0ff'),((np.abs(v[:,1]+.29)<.005)|(np.hypot(v[:,1]+.29,v[:,2]-.014)>.019)&(np.hypot(v[:,1]+.29,v[:,2]-.014)<.0225)).astype(float)),'ecra',900,xf)
for s in (-1,1): braco(s)
# fio de prata: elos alternados
EL=[]
for k in range(25):
    u=-1+2*k/24; ang=u*1.12; cx=math.sin(ang)*.15; cy=1.0-.085*(math.cos(ang)-math.cos(1.12))/(1-math.cos(1.12))*1.0
    zz=np.linspace(.05,.24,900); pp=np.stack([np.full(900,cx),np.full(900,cy),zz],-1).astype('f4'); cz=zz[np.argmax(np.minimum(corpo(pp),torus_e(pp,(0,1.004,.012),.146,.122,.0125,1.7))>0) if (np.minimum(corpo(pp),1)<0).any() else 0]+.005
    EL.append((cx,cy,cz))
EL=np.array(EL)
def elo(c,t,vert,M=14,m=6):
    t=t/np.linalg.norm(t); n=np.array([0,0,1.])-t*t[2]; n/=np.linalg.norm(n); l=np.cross(t,n); e=l if vert else n; V=[];F=[]
    for i in range(M):
        a=2*math.pi*i/M; d=t*math.cos(a)*.0115+e*math.sin(a)*.0072; o=np.cross(t,e)
        for j in range(m): b=2*math.pi*j/m; V.append(c+d*(1+.24*math.cos(b))+o*.0026*math.sin(b))
    for i in range(M):
        for j in range(m): a=i*m+j;b=i*m+(j+1)%m;c_=((i+1)%M)*m+j;e_=((i+1)%M)*m+(j+1)%m; F+=[(a,b,c_),(b,e_,c_)]
    return np.array(V),np.array(F),np.tile(hx('#dfe3ea'),(len(V),1))
junta('Fio',[elo(EL[k],EL[min(k+1,24)]-EL[max(k-1,0)],k%2==0) for k in range(25)],'metal')

# ---------------------------------------------------------------- GANGA
G1,G2,G3=hx('#84a6d6'),hx('#41609c'),hx('#c0d4ef')
def perna(p,s):
    x,y,z=xyz(p); cx=s*(.108+.012*ss(.5,.1,y)); X=x-cx; Z=z-.012*np.sin((y-.05)*8); th=np.arctan2(Z,X*s)
    r=.112+.014*ss(.35,.12,y)-.006*np.exp(-((y-.30)/.05)**2)
    pil=ss(.27,.13,y); r=r+pil*.0105*np.sin(y*118+1.3*np.sin(th*1.0+.6)+.7*np.sin(2*th))+.004*np.sin(3*th+y*20)*(1-pil)
    r=r+.007*np.exp(-((y-.315-.03*np.cos(th))/.013)**2)*ss(.0,-1,np.cos(th-1.57))+.004*np.exp(-((y-.29+.02*np.sin(th))/.011)**2)
    return np.maximum((np.hypot(X,Z*1.0)-r)*.85,np.maximum(.080+.030*np.clip(np.sin(th),0,1)-y,y-.55))
def ganga(p):
    x,y,z=xyz(p); q=rbox(p,(0,.535,0),(.222,.095,.146),.085)
    d=smin(smin(perna(p,1),perna(p,-1),.012),q,.05)
    d=np.where(y<.13,smax(d,-np.maximum(np.minimum(np.hypot(x-.12,z),np.hypot(x+.12,z))-.103,y-.12),.006),d)
    zf=ss(.05,.09,z); d=d+.004*zf*np.exp(-((np.abs(x)-.0)/.0025)**2)*ss(.42,.44,y)     # braguilha
    bol=np.abs(np.hypot(np.abs(x)-.235,y-.585)-.095); d=d+.003*zf*np.exp(-(bol/.0025)**2)  # bolsos
    cost=np.minimum(np.abs(np.abs(x)-.12),9); d=d-.0028*np.exp(-(z/.0035)**2)*(np.abs(x)>.15)
    bt=np.maximum(np.abs(np.abs(x)-.115)-.066,np.maximum(.455-y,y-.56)); d=d-.005*(z<-.03)*ss(.004,-.004,bt)
    return d-.003*np.exp(-((y-.092)/.0)**2 if False else -((y-.105)/.004)**2)*-1*.6
def corG(v):
    x,y,z=xyz(v); ax=np.abs(x); c=mix(np.tile(G1,(len(v),1)),G2,.75*ss(.0,-.14,z)*.7+.25*ss(.2,.08,y))
    c=mix(c,G3,.65*np.exp(-(((ax-.115)/.055)**2+((y-.36)/.10)**2))*(z>.02))
    c=mix(c,G2,.55*ss(.03,.0,ax)*ss(.42,.30,y)); c=mix(c,G2,.4*(np.sin(y*118+.6)<-.55)*ss(.27,.15,y))
    c=mix(c,hx('#d9a35c'),.8*((np.abs(np.abs(z)-.0075)<.0016)&(ax>.18))); c=mix(c,hx('#dbe7f8'),.7*(y<.090))
    return mix(c,hx('#2f4573'),((np.minimum(np.hypot(x-.12,z),np.hypot(x+.12,z))<.105)&(y<.122)).astype(float))
malha('Ganga',ganga,(-.29,.05,-.19),(.29,.65,.19),.0052,corG,'ganga',15000)

# ---------------------------------------------------------------- SAPATILHAS
def sapato(s):
    a=math.radians(9*s); ca,sa=math.cos(a),math.sin(a)
    def xf(v): return np.stack([v[:,0]*ca+v[:,2]*sa+s*.12,v[:,1],-v[:,0]*sa+v[:,2]*ca+.055],-1)
    def pl(p,g=0): x,y,z=xyz(p); w=.088+.014*ss(-.02,.12,z); t=np.clip(z,-.085,.125); return np.hypot(x,z-t)-w-g
    def sola(p):
        x,y,z=xyz(p); f=.010*ss(.05,.0,y); top=.058+.016*ss(.14,.24,z)+.012*ss(-.08,-.17,z); d=smax(pl(p,.010+.006*ss(.0,.02,y)-.004*np.exp(-((y-.034)/.005)**2)),np.maximum(-y,y-top),.012)
        return d+.004*np.exp(-((np.mod(z+.2,.026)-.013)/.004)**2)*ss(.014,.006,y)
    def cs(v): y=v[:,1]; c=np.tile(hx('#f5f6f8'),(len(v),1)); c=mix(c,hx('#25262d'),(y<.0155).astype(float)); return mix(c,hx('#14b8a0'),((y>.029)&(y<.039)).astype(float))
    malha('Sola',sola,(-.13,-.006,-.21),(.13,.095,.255),.0042,cs,'borracha',4200,xf)
    def up(p):
        x,y,z=xyz(p); d=smin(ell(p,(0,.074,.112),(.094,.074,.106)),ell(p,(0,.082,-.03),(.086,.095,.142)),.05); d=smin(d,ell(p,(0,.135,-.045),(.07,.05,.085)),.03)
        d=smax(d,pl(p,-.002),.01); d=smax(d,.045-y,.004)
        bi=np.hypot(x,(z-.045))-.112; d=d-.009*ss(-.003,.003,bi)*(z>.06)*ss(.115,.105,y)                 # biqueira sobreposta
        lat=np.abs(x)>.045; ris=np.abs((y-.075)-.42*(z+.01))-.014; d=d-.009*ss(.002,-.002,ris)*lat*ss(-.1,-.09,z)*ss(.075,.065,z)
        cal=np.maximum(z+.115,.045-y); d=d-.010*ss(.003,-.003,cal)
        return d+.002*np.exp(-((np.mod(np.abs(x)+.0,.02)-.01)/.002)**2)*(y>.1)*(z>.10)*0
    def cu(v):
        x,y,z=xyz(v); c=mix(np.tile(hx('#fbfbfc'),(len(v),1)),hx('#cfd5df'),.7*ss(.09,.05,y)); bi=np.hypot(x,(z-.045))-.112
        c=mix(c,hx('#c9d1de'),1.*((bi>0)&(z>.06)&(y<.11))); ris=np.abs((y-.075)-.42*(z+.01))-.014
        c=mix(c,hx('#14b8a0'),((ris<0)&(np.abs(x)>.045)&(z>-.095)&(z<.07)).astype(float)); c=mix(c,hx('#9aa6ba'),((np.abs(x)<.047)&(bi<0)&(z>.02)).astype(float)); return mix(c,hx('#14b8a0'),(z<-.115).astype(float))
    malha('Sapatilha',up,(-.12,.03,-.2),(.12,.2,.24),.0042,cu,'couro',6000,xf)
    malha('Lingua_s',lambda p:rbox(np.stack([p[...,0],p[...,1]*.8-p[...,2]*-.6,p[...,2]*.8-p[...,1]*.6],-1),(0,.148,-.044),(.036,.012,.05),.011),(-.06,.08,-.02),(.06,.24,.13),.004,liso('#e9edf3'),'couro',700,xf)
    def lac(p):
        ax=np.abs(p[...,0]); d=np.full(ax.shape,9.,'f4')
        for z in (.050,.076,.102,.128):
            yq=np.linspace(.05,.22,600); yy=yq[np.nonzero(up(np.stack([yq*0,yq,yq*0+z],-1).astype('f4'))<0)[0].max()]+.001; d=np.minimum(d,cap(np.stack([ax,p[...,1],p[...,2]],-1),(0,yy,z),(.046,yy-.014,z-.003),.0080))
        return d
    malha('Atacador',lac,(-.065,.07,.03),(.065,.21,.15),.003,liso('#ffffff'),'tecido',1600,xf)
for s in (-1,1): sapato(s)
pickle.dump(PARTS,open('/home/claude/paulo56/novo.pkl','wb'))
