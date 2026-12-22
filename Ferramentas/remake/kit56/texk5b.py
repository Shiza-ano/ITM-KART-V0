"""Chãos, estradas e muros novos do kit 5.6 (22/12): Favela/Texturas/k5_*.png. Estrada: u = largura toda, v = 10 m."""
import numpy as np,cv2,os
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'texk5.py')).read().split('# tábuas')[0]); N=1024; Y,X=np.mgrid[0:N,0:N]/N; r=np.random.default_rng(9)
H=lambda h:np.array([int(h[i:i+2],16)/255 for i in(0,2,4)])
def G(n,im,q=N): im=np.clip(im,0,1); im=(im[...,::-1]*255).astype('u1'); cv2.imwrite(D+n+'.png',cv2.resize(im,(q,q*im.shape[0]//im.shape[1]),interpolation=cv2.INTER_AREA)); print(n)
def base(a,b,t): return H(a)[None,None]*(1-t[...,None])+H(b)[None,None]*t[...,None]
def pinta(im,m,cor,k=1.): m=np.clip(m,0,1)[...,None]*k; return im*(1-m)+H(cor)*m
faixa=lambda x,a,b,s=.0015:np.clip((x-a)/s,0,1)*np.clip((b-x)/s,0,1)
def crateras(im,n,rmax,seed):
    q=np.random.default_rng(seed); h=np.zeros((N,N))
    for _ in range(n):
        R_=rmax*q.random()**2.2+.006; cx,cy=q.random(2); dx=np.abs(X-cx);dx=np.minimum(dx,1-dx);dy=np.abs(Y-cy);dy=np.minimum(dy,1-dy); d=np.hypot(dx,dy)/R_; h+=R_*(np.exp(-((d-1)/.18)**2)*.5-np.clip(1-d*d,0,1)*.8)
    gx=np.roll(h,-2,1)-np.roll(h,2,1); gy=np.roll(h,-2,0)-np.roll(h,2,0); return im*(1+np.clip((gx+gy)*26,-.4,.4))[...,None]
lua=.55+.05*rui(4,6)+.03*rui(60,3); G('k5_lua',crateras(base('5a5870','9a98b4',np.clip(lua,0,1)),90,.07,1)); G('k5_lua2',crateras(base('3e3a5c','8078a8',np.clip(lua+.04*rui(6,4),0,1)),60,.05,2))
def placas(n,a,b,esc,junta=.006,luz=None,seed=3):
    q=np.random.default_rng(seed); fx=(X*n)%1;fy=(Y*n)%1; ix=(X*n).astype(int);iy=(Y*n).astype(int); t=q.uniform(0,1,(n,n))[iy,ix]; m=np.minimum(np.minimum(fx,1-fx),np.minimum(fy,1-fy))/n; im=base(a,b,t*.6+.2+.05*rui(30,3)); im=pinta(im,m<junta,esc); im=pinta(im,(m>junta)&(m<junta*1.7),'ffffff',.12)
    if luz:
        d=np.minimum(np.abs(X-.5),0+np.abs(Y-.5)); im=pinta(im,np.exp(-(np.minimum(X,1-X)/.004)**2)+np.exp(-(np.minimum(Y,1-Y)/.004)**2),luz)
    for k in range(n):
        for j in range(n):
            for u,v in((.12,.12),(.88,.12),(.12,.88),(.88,.88)): cv2.circle(im,(int((k+u)/n*N),int((j+v)/n*N)),5,tuple(H(esc)*1.6),-1)
    return im
G('k5_painelchao',placas(4,'3a4256','566076','161a24',luz='4aa8e8'))
G('k5_cinza',base('2c2422','6a5650',np.clip(.5+.16*rui(4,6)+.06*rui(70,2),0,1)))
def estrada(a,b,r1=5,borda=None,tr=None,cent=None,var=.13):
    im=base(a,b,np.clip(.5+var*rui(r1,6)+.05*rui(90,2),0,1)); im*= (1-.10*(np.exp(-((X-.3)/.07)**2)+np.exp(-((X-.7)/.07)**2)))[...,None]
    if borda:
        for a_,b_ in((.022,.045),(.955,.978)): im=pinta(im,faixa(X,a_,b_),borda)
    if cent: im=pinta(im,faixa(X,.492,.508)*(Y%.5<.26),cent)
    return im
im=estrada('30344a','4a5070',borda='58d8ff'); 
for a_ in(.0,.5): im=pinta(im,faixa(Y,a_,a_+.006),'141826')
for x in(.25,.75): im=pinta(im,faixa(X,x-.003,x+.003),'141826')
im=pinta(im,(np.abs(np.abs(X-.5)*1.4-(Y%.5)+.25)<.012)*(np.abs(X-.5)<.09),'58d8ff',.8); G('k5_estrada_espaco',im)
im=placas(4,'4a5260','687282','20242c'); 
for a_,b_ in((.0,.06),(.94,1.)): m=faixa(X,a_,b_); z=((X+Y)*16%1)<.5; im=pinta(im,m*z,'f2b41e'); im=pinta(im,m*~z,'1a1c20')
im=pinta(im,faixa(X,.49,.51)*(Y%.25<.14),'ffffff',.85); G('k5_estrada_mecha',im)
def lajes(l,c,a,b,esc,seed=4,junta=.01,j2=None):
    q=np.random.default_rng(seed); wx=X+.012*rui(4,3); wy=Y+.012*rui(4,3); li=np.floor(wy*l).astype(int)%l; xx=(wx*c+.5*(li%2)); ci=np.floor(xx).astype(int)%c; fx=xx%1/c;fy=(wy*l)%1/l; m=np.minimum(np.minimum(fx,1/c-fx),np.minimum(fy,1/l-fy)); t=q.uniform(0,1,(l,c))[li,ci]; im=base(a,b,np.clip(t*.7+.15+.09*rui(8,5),0,1)); im=pinta(im,1-np.clip(m/junta,0,1)**.7,esc); return im,m
im,m=lajes(6,4,'4a4266','6e6494','1a1428'); G('k5_pedra_esp',im)
im,m=lajes(6,5,'3e3658','62588a','140e22',7); g=np.exp(-(np.abs(rui(3,6))/.045)**2)*(rui(2,3)>.1); im=pinta(im,cv2.GaussianBlur(g,(0,0),7)*1.1,'8a2ae8',.6); im=pinta(im,g,'e08aff',.9)
for a_,b_ in((.0,.035),(.965,1.)): im=pinta(im,faixa(X,a_,b_),'b45aff',.85)
G('k5_estrada_espectro',im)
G('k5_sombra',base('2a2340','574a80',np.clip(.45+.17*rui(4,6)+.05*rui(80,2),0,1))); im=base('30284c','6a5a9a',np.clip(.45+.17*rui(5,6),0,1)); g=np.exp(-(np.abs(rui(3,6))/.04)**2); G('k5_sombra2',pinta(pinta(im,cv2.GaussianBlur(g,(0,0),8),'7a2ad8',.5),g,'c878ff',.8))
def soalho(a,b,esc):
    n=12; i=(X*n).astype(int); q=np.random.default_rng(6); o=q.random(n)[i]; yy=(Y*2+o)%1; j=((Y*2+o).astype(int)%2); t=q.uniform(0,1,(n,2))[i,j]; im=base(a,b,t); fx=(X*n)%1; im=pinta(im,(np.sin((X*n%1)*9+3*np.sin(Y*12+i))>.93),esc,.18); im=pinta(im,(fx<.02)|(yy<.004),esc,.8); return im
G('k5_soalho_anime',soalho('e8b888','f2cc9e','a86a44')); G('k5_soalho_anime2',soalho('d8a478','e8b888','94583a'))
# pista do clube: folha de caderno com linhas azuis e margem cor-de-rosa
im=base('fffaf0','fffdf6',X*0+.5); im=pinta(im,(Y*10%1)<.05,'9ac8f0',.8); im=pinta(im,faixa(X,.085,.095)+faixa(X,.905,.915),'ff7aa0'); im=pinta(im,faixa(X,0,.03)+faixa(X,.97,1),'ff9ab8'); 
for k in range(10):
    for x in(.055,.945): cv2.circle(im,(int(x*N),int((k+.5)/10*N)),14,tuple(H('e0b0a0')),-1)
im=pinta(im,faixa(X,.492,.508)*(Y%.5<.26),'ffb0c8'); G('k5_estrada_caderno',im)
fx=(X*4)%1;fy=(Y*4)%1; t=((X*4).astype(int)+(Y*4).astype(int))%2; G('k5_vinil_h',pinta(base('dff0ee','bfe0dc',t*1.),(np.minimum(fx,fy)<.012),'8ab8b4',.6))
im=base('f4fafa','e6f2f2',np.clip(.5+.1*rui(5,4),0,1)); im=pinta(im,(np.minimum(X*4%1,Y*4%1)<.012),'c4d8d8',.7)
for a_,b_,c in((.03,.05,'e84a5a'),(.06,.08,'2a9ad8'),(.92,.94,'2a9ad8'),(.95,.97,'e84a5a')): im=pinta(im,faixa(X,a_,b_),c)
cr=lambda cx,cy,s:np.maximum(faixa(X,cx-s/3,cx+s/3)*faixa(Y,cy-s,cy+s),faixa(X,cx-s,cx+s)*faixa(Y,cy-s/3,cy+s/3)); im=pinta(im,cr(.5,.25,.045),'2aa88a',.85); im=pinta(im,faixa(X,.493,.507)*faixa(Y,.5,.8),'2a9ad8'); G('k5_estrada_hospital',im)
im=base('141c34','1e2a4a',np.clip(.5+.1*rui(6,4),0,1)); im=pinta(im,(np.minimum(X*8%1,Y*8%1)<.03),'2a4a7a',.7)
for a_,b_,c in((.02,.045,'2af08a'),(.955,.98,'ff4a5a')): im=pinta(im,faixa(X,a_,b_),c)
q=np.random.default_rng(12); y0=.5
for k in range(16):   # velas do gráfico
    h=q.uniform(-.07,.07); c='2af08a' if h>0 else 'ff4a5a'; x=.5+(k%2-.5)*0; yy=(k+.5)/16; a_,b_=sorted((.5,.5+h*1.6)); im=pinta(im,faixa(Y,yy-.02,yy+.02)*faixa(X,a_-.02,b_+.02),c,.75); im=pinta(im,faixa(Y,yy-.003,yy+.003)*faixa(X,a_-.06,b_+.06),c,.75)
G('k5_estrada_cripto',im)
# calçada paulista (mapa de São Paulo estilizado em blocos pretos e brancos: padrão próprio em degraus)
i=(X*8).astype(int);j=(Y*8).astype(int); k=((i+j)//2+(j//2)%2)%2; m=np.minimum(np.minimum(X*64%1,1-X*64%1),np.minimum(Y*64%1,1-Y*64%1)); im=base('3a3a40','dcd8d0',k*1.); im*=(1+.05*rui(60,2))[...,None]; G('k5_mosaico_sp',pinta(im,m<.08,'8a8680',.5))
# muros 256x128
def muro(n,f): 
    im=np.zeros((256,512,3)); yy,xx=np.mgrid[0:256,0:512]; im[:]=f(xx/512,yy/256); G(n,im,512)
def mc(x,y): im=np.ones((256,512,3))*H('fff4e4'); 
def mclube(x,y):
    im=np.ones((256,512,3))*H('ffd0dc'); im[y<.14]=H('ffffff'); im[y>.86]=H('ff8aae')
    for c in(.125,.375,.625,.875):
        u=(x-c)*2*2.2; v=-(y-.52)*2.2; im[(u*u+v*v-.16)**3-u*u*v**3*1.5<0]=H('ff6a94')
    return im
def mhosp(x,y):
    im=np.ones((256,512,3))*H('f6fbfb'); im[y<.12]=H('2a9ad8'); im[y>.88]=H('9ab8c0')
    for c in(.25,.75): m=((abs(x-c)<.018)&(abs(y-.5)<.25))|((abs(x-c)<.062)&(abs(y-.5)<.07)); im[m]=H('2aa88a')
    return im
muro('k5_muro_clube',mclube); muro('k5_muro_hosp',mhosp)
