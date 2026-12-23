"""23/12: verde de cidade — árvores de rua com copa de folhas a sério (plátano, tília, jacarandá), arbusto, sebe, tufos de relva e flores.
python3 rua56.py  -> kr_av_rua0..3(_l), kr_av_arbusto, kr_av_sebe, kr_av_tufo, kr_av_flores e as texturas kr_ta_rua_*"""
import numpy as np,cv2,math
from k56 import Mod,PASTA
def folhas(nome,n,cores,comp,larg,sem,px=512,flor=None):
    r=np.random.default_rng(sem); S=4; P=px*S//2; im=np.zeros((P,P,4),'u1'); hx=lambda h:[int(h[i:i+2],16) for i in(4,2,0)]
    c=P/2; ramos=[]
    for k in range(9):
        a=k*2.4+r.uniform(-.3,.3); L=P*r.uniform(.30,.44); q=np.array([[c,c],[c+math.cos(a)*L*.55+r.uniform(-20,20),c+math.sin(a)*L*.55+r.uniform(-20,20)],[c+math.cos(a)*L,c+math.sin(a)*L]]); ramos.append(q); cv2.polylines(im,[q.astype('i4')],False,(38,54,70,255),max(2,P//170),cv2.LINE_AA)
    pts=[]
    for i in range(n): q=ramos[i%9]; t=r.uniform(.05,1.05); p=q[0]*(1-t)**2+2*q[1]*t*(1-t)+q[2]*t*t; pts.append((p+r.normal(0,P*.035,2),i/n))
    for i,(p,o) in enumerate(pts):
        d=np.hypot(*(p-c))/(P/2); a=math.atan2(p[1]-c,p[0]-c)+r.normal(0,.8); l=P*comp*r.uniform(.75,1.2); w=l*larg; base=np.array(hx(cores[r.integers(len(cores))]),float); br=(.52+.62*o)*(.82+.30*d)*r.uniform(.9,1.1); cor=np.clip(base*br,0,255)
        t=np.linspace(0,1,9); half=np.sin(np.pi*t**.8)*w/2; ax=np.array([math.cos(a),math.sin(a)]); ay=np.array([-ax[1],ax[0]]); A=[p+ax*l*u+ay*h for u,h in zip(t,half)]; B=[p+ax*l*u-ay*h for u,h in zip(t,half)]
        cv2.fillPoly(im,[np.array(A+B[::-1]).astype('i4')],(*[int(v) for v in cor*.92],255),cv2.LINE_AA); cv2.fillPoly(im,[np.array(A+[p+ax*l,p]).astype('i4')],(*[int(v) for v in np.clip(cor*1.12,0,255)],255),cv2.LINE_AA); cv2.line(im,tuple(p.astype(int)),tuple((p+ax*l*.92).astype(int)),(*[int(v) for v in np.clip(cor*1.3+12,0,255)],255),max(1,P//500),cv2.LINE_AA)
    if flor:
        for i in range(flor[1]):
            p=c+r.normal(0,P*.17,2); R=P*r.uniform(.016,.026); base=np.array(hx(flor[0][r.integers(len(flor[0]))]),float)*r.uniform(.85,1.1)
            for k in range(5): a=k*1.256+i; cv2.circle(im,tuple((p+R*np.array([math.cos(a),math.sin(a)])).astype(int)),int(R*.8),(*[int(min(255,v)) for v in base],255),-1,cv2.LINE_AA)
            cv2.circle(im,tuple(p.astype(int)),int(R*.45),(70,190,240,255),-1,cv2.LINE_AA)
    im=cv2.resize(im,(px,px),interpolation=cv2.INTER_AREA).astype(float); al=im[...,3:]/255; med=(im[...,:3]*al).sum((0,1))/al.sum(); im[...,:3]=im[...,:3]+med*(1-al)*(al<.99); im[...,:3]=np.where(al>.02,im[...,:3],med); im[...,3]=np.where(im[...,3]>105,255,im[...,3]*.6); cv2.imwrite(f'{PASTA}/kr_{nome}.png',im.clip(0,255).astype('u1'))
def cartao(m,tex,p,w,h,r,cima=.5,ce=None):
    n=w+r.normal(0,.42,3); n/=np.linalg.norm(n); a=np.cross(n,[0,1,.01]); a/=np.linalg.norm(a)+1e-9; b=np.cross(n,a); g=r.uniform(0,6.28); a,b=a*math.cos(g)+b*math.sin(g),b*math.cos(g)-a*math.sin(g); q=[p-a*h-b*h,p+a*h-b*h,p+a*h+b*h,p-a*h+b*h]; N=[]
    for v in q: z=(v-(ce if ce is not None else p-w)); z/=np.linalg.norm(z)+1e-9; z=z*.9+[0,cima,0]; N.append(z/np.linalg.norm(z))
    U=[(0,0),(1,0),(1,1),(0,1)]; o=(0,1,2),(0,2,3); m.tri(tex,np.array([[q[k] for k in t] for t in o]),np.array([[N[k] for k in t] for t in o]),np.array([[U[k] for k in t] for t in o]))
def arvore(nome,tex,alt,lob,n,tam,sem,casca='t_av_casca2',fuste=.36,cone=0.):
    """lob = [(x,y,z,raio)] em fração da altura"""
    for suf,nc,e in(('',n,1),('_l',int(n*.34),1.62)):
        r=np.random.default_rng(sem); m=Mod(sem); g=np.array([.06*alt*r.uniform(-1,1)*.4,fuste*alt,.02*alt]); ld=8 if not suf else 5; R=.034*alt
        m.tubo(casca,[(0,-.4,0),(0,.02*alt,0),(g[0]*.3,.16*alt,.01),tuple(g)],R,ld,raios=[R*1.7,R*1.25,R*.95,R*.8])
        for (x,y,z,q) in lob: c=np.array([x,y,z])*alt; m.tubo(casca,[tuple(g-[0,.2,0]),tuple(g*.45+c*.55+[0,-.03*alt,0]),tuple(c)],R*.5,ld-3 if ld>5 else 3,raios=[R*.62,R*.38,R*.12])
        V=np.array([q for *_,q in lob]); V=V**2/np.sum(V**2); ce=np.array([np.average([l[i] for l in lob],weights=V) for i in range(3)])*alt-[0,.08*alt,0]
        for k in range(nc):
            i=r.choice(len(lob),p=V); x,y,z,q=lob[i]; phi=k*2.39996; u=1-2*((k*.618034)%1); w=np.array([math.sqrt(max(0,1-u*u))*math.cos(phi),u*.92,math.sqrt(max(0,1-u*u))*math.sin(phi)]); p=(np.array([x,y,z])+w*q*r.uniform(.72,1.))*alt
            if p[1]<fuste*alt*.92: p[1]=fuste*alt*.92+r.uniform(0,.05)*alt
            cartao(m,tex,p,w,tam*e*r.uniform(.8,1.18)/2,r,ce=ce)
        print(nome+suf,m.gravar(nome+suf))
def rasteiro(nome,tex,pos,h,n,sem,tronco=False):
    r=np.random.default_rng(sem); m=Mod(sem)
    for (x,y,z,q) in pos:
        for k in range(n): phi=k*2.39996; u=1-1.15*((k+.5)/n); w=np.array([math.sqrt(max(0,1-u*u))*math.cos(phi),u,math.sqrt(max(0,1-u*u))*math.sin(phi)]); cartao(m,tex,np.array([x,y,z])+w*q*r.uniform(.6,.95)*[1,.9,1],w,h*r.uniform(.8,1.2)/2,r,ce=np.array([x,y-.2,z]))
    print(nome,m.gravar(nome))
if __name__=='__main__':
    folhas('ta_rua_verde',330,['4f8f35','5da03c','417a2c','6fae48'],.082,.62,1); folhas('ta_rua_escuro',360,['2f6a30','3a7a38','285a2a','4a8a42'],.07,.55,2); folhas('ta_rua_lima',330,['86b03c','9abf4a','739c33','a8c85a'],.078,.66,3); folhas('ta_rua_jac',170,['5a9040','4a8038'],.06,.5,4,flor=(['8a6ad8','9d7fe6','7a58c8'],150)); folhas('ta_rua_flor',230,['4a8a38','3a7430'],.07,.4,5,flor=(['f25c8a','ffffff','ffd23a','e8384a'],46))
    # erva: lâminas a sair de baixo
    r=np.random.default_rng(6); P=1024; im=np.zeros((P,P,4),'u1')
    for i in range(170): x=r.normal(P/2,P*.17); h=P*r.uniform(.45,.95); dx=(x-P/2)*r.uniform(.5,1.4)+r.normal(0,60); w=r.uniform(9,17); t=np.linspace(0,1,10); X=x+dx*t**1.7; Y=P-1-h*t; W=w*(1-t)**.7; b=np.array([48,128,86])*r.uniform(.65,1.2)*(np.array([.8,1,1]) if i%4 else np.array([.9,1.1,1.5])); cv2.fillPoly(im,[np.array([*zip(X-W,Y),*zip((X+W)[::-1],Y[::-1])]).astype('i4')],(*[int(min(255,v)) for v in b],255),cv2.LINE_AA)
    im=cv2.resize(im,(256,256),interpolation=cv2.INTER_AREA).astype(float); al=im[...,3:]/255; med=np.array([50,125,88.]); im[...,:3]=np.where(al>.05,im[...,:3]/np.maximum(al,.05)*1.,med).clip(0,255); im[...,3]=np.where(im[...,3]>100,255,im[...,3]*.6); cv2.imwrite(PASTA+'/kr_ta_rua_erva.png',im.astype('u1'))
    arvore('av_rua0','ta_rua_verde',7.6,[(0,.72,0,.24),(.20,.62,.05,.19),(-.19,.63,-.06,.19),(.03,.60,.20,.18),(-.04,.62,-.20,.18),(.05,.86,.02,.15)],190,1.75,21)
    arvore('av_rua1','ta_rua_escuro',8.8,[(0,.60,0,.21),(0,.78,0,.17),(.13,.52,.08,.17),(-.13,.53,-.07,.17),(.02,.92,0,.10)],180,1.7,22,fuste=.28)
    arvore('av_rua2','ta_rua_lima',6.6,[(0,.70,0,.26),(.22,.62,.10,.18),(-.20,.66,.10,.19),(.02,.64,-.22,.19)],170,1.6,23,casca='t_av_casca')
    arvore('av_rua3','ta_rua_jac',7.2,[(0,.74,0,.20),(.24,.66,.06,.18),(-.23,.68,-.08,.18),(.05,.66,.23,.17),(-.06,.68,-.24,.17)],180,1.7,24,casca='t_av_casca',fuste=.33)
    rasteiro('av_arbusto','ta_rua_escuro',[(0,.45,0,.62),(.55,.35,.2,.45),(-.5,.36,-.15,.48)],.72,26,31); rasteiro('av_sebe','ta_rua_verde',[(x*.62,.5,0,.52) for x in range(-3,4)],.66,20,32); rasteiro('av_flores','ta_rua_flor',[(0,.18,0,.5),(.7,.15,.3,.42),(-.65,.15,-.25,.45),(.1,.14,-.65,.4)],.62,13,33)
    m=Mod(1); r=np.random.default_rng(3)
    for k in range(9):
        a=k*2.4; q=.12+.75*math.sqrt(k/9); x,z=math.cos(a)*q,math.sin(a)*q; h=r.uniform(.42,.72); w=h*.55
        for b in(a,a+1.57): dx,dz=math.cos(b)*w,math.sin(b)*w; Q=[(x-dx,-.02,z-dz),(x+dx,-.02,z+dz),(x+dx,h,z+dz),(x-dx,h,z-dz)]; U=[(0,0),(1,0),(1,1),(0,1)]; o=(0,1,2),(0,2,3); m.tri('ta_rua_erva',np.array([[Q[i] for i in t] for t in o]),np.array([[(0,1,0)]*3]*2),np.array([[U[i] for i in t] for t in o]))
    print('av_tufo',m.gravar('av_tufo'))
