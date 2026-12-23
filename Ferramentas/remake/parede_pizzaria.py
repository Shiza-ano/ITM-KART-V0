"""23/12: parede da Pizzaria em 5.6 — uma textura = 14 m x altura toda (12 m), com RELEVO (_n). De baixo para cima: rodapé, painéis de madeira com almofada,
faixa de azulejo vermelho e creme, reboco verde-petróleo a descascar com o tijolo à vista, escorridos e friso de gesso junto ao teto."""
import numpy as np, cv2, os
P=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../Assets/ITM_Jogo/Favela/Texturas/'); N=2048; g=np.random.default_rng(11); f=np.fft.fftfreq(N)*N; KX,KY=np.meshgrid(f,f)
def r(b,lo,hi,ex=1,ey=1): k=np.hypot(KX*ex,KY*ey); q=np.real(np.fft.ifft2(np.fft.fft2(g.standard_normal((N,N)))*(k>lo)*(k<hi)/np.maximum(k,1)**b)); return ((q-q.mean())/q.std()).astype('f4')
y,x=np.mgrid[0:N,0:N].astype('f4'); X=x/N*14; Y=(N-1-y)/N*12; S=lambda a,b,v:np.clip((v-a)/(b-a),0,1)**2*(3-2*np.clip((v-a)/(b-a),0,1)); C=lambda h:np.array([int(h[i:i+2],16) for i in(4,2,0)],'f4')
def mix(a,b,m): return a*(1-m[...,None])+b*m[...,None]
m1,m2,fino,grd=r(1.6,1,40),r(1.2,3,60),r(.5,90,600),r(2,1,8)
# reboco pintado
cor=C('3f6f6c')*(1+.10*m1+.035*fino)[...,None]; cor=mix(cor,C('2f5453')*(1+.05*fino)[...,None],S(.4,1.6,grd)*.6); H=.55+.012*fino+.02*m2
# camada antiga por baixo da tinta (creme) nas bordas do descascado e tijolo no meio
desc=m2*.75+grd*.55+.35*r(1.0,20,200)*.4+.35*S(8,12,Y)-.25*S(6.5,4.5,Y); borda=S(1.12,1.18,desc); buraco=S(1.52,1.57,desc)
cor=mix(cor,C('cdbd9c')*(1+.07*m1+.05*fino)[...,None],borda); H=H-.05*borda
bh,bw=.24,.70; lin=np.floor(Y/bh); bx=(X+(lin%2)*bw/2)%bw; by=Y%bh; j=np.minimum(np.minimum(bx,bw-bx),np.minimum(by,bh-by)); tij=S(.012,.035,j); idx=(lin*37+np.floor((X+(lin%2)*bw/2)/bw)*17)%97; tom=.86+.28*((idx*.618)%1)
br=C('9c4a34')*(tom*(1+.10*fino+.06*m1))[...,None]; br=mix(C('8f8478')*(1+.05*fino)[...,None]*1.,br,tij); som=1-.45*S(1.57,1.50,desc)*buraco; cor=mix(cor,br*som[...,None],buraco); H=np.where(buraco>.5,.36+.09*tij+.012*fino,H)
# escorridos e humidade a partir do teto, sujo por cima da faixa
es=np.clip(r(1.1,2,400,1,18)-.2,0,2)*S(5.5,11.5,Y); cor*=(1-.30*np.clip(es,0,1)-.30*S(10.2,12,Y)-.16*S(5.0,4.25,Y))[...,None]
# friso de gesso no topo e meia-cana aos 8,6 m
def friso(y0,h,c,perf): 
    global cor,H
    t=(Y-y0)/h; m=((t>=0)&(t<=1)).astype('f4'); p=perf(np.clip(t,0,1)); cor=mix(cor,C(c)*(1+.06*m1+.04*fino-.10*np.clip(es,0,1))[...,None]*(.72+.40*p)[...,None],m); H=np.where(m>.5,.58+.22*p,H)
friso(11.45,.55,'b7a98c',lambda t:np.clip(.2+.8*np.abs(np.sin(t*np.pi*1.5)),0,1)); friso(8.5,.22,'7d2430',lambda t:np.sin(t*np.pi)); 
# faixa de azulejo 0,45 m, 2 filas
ta=.45; m=((Y>=3.42)&(Y<4.32)).astype('f4'); ax,ay=(X%(14/31)),( (Y-3.42)%ta); d=np.minimum(np.minimum(ax,14/31-ax),np.minimum(ay,ta-ay)); az=S(.008,.03,d); q=((np.floor(X/(14/31))+np.floor((Y-3.42)/ta))%2); ti=(np.floor(X/(14/31))*7+np.floor((Y-3.42)/ta)*13)%31; vr=(.93+.12*((ti*.618)%1))
azc=np.where(q[...,None]>.5,C('b3202c'),C('e9dcc0'))*(vr*(1+.03*m1+.18*S(.06,.0,d-.02)*.4))[...,None]; falta=((ti==5)|(ti==19)).astype('f4')*S(-.2,.1,m2+.6); azc=mix(azc,C('8d8172')*(1+.10*fino)[...,None],falta); azc=mix(C('6f665c')*np.ones_like(azc),azc,az); azc*=(1-.14*np.clip(es*0+S(.6,1.8,m1),0,1))[...,None]
cor=mix(cor,azc,m); H=np.where(m>.5,.52+.10*az*(1-falta),H)
for y0 in(3.34,4.32): friso(y0,.09,'5a2f1a',lambda t:np.sin(t*np.pi))
# madeira: tábuas, painel com almofada, rodapé
w=14/10.; px=X%w; pd=np.minimum(px,w-px); ve=r(.7,20,900,1,9)*.5+r(1.1,4,200,1,7)*.8; pai=((np.floor(X/w)*7)%5)/5.; mad=C('6b3a20')*(.90+.16*pai+.10*ve+.03*fino)[...,None]; mm=(Y<3.34).astype('f4'); yy=Y-.42; hh=2.72; e=np.minimum(pd-.13,np.minimum(yy-.13,hh-yy-.13)); alm=S(0,.09,e)*(1-S(.13,.21,e)*.0); rebx=S(0,.03,e)-S(.03,.10,e); hw=.50+.07*S(-.005,0,-e)-.05*S(0,.03,e)+.13*S(.06,.17,e); mad*=(1-.42*np.clip(rebx,0,1)+.10*S(.06,.17,e)-.45*S(.012,0,pd))[...,None]; mad=mix(mad,C('8a5a38')*(1+.08*ve)[...,None],S(.9,1.7,m1+.4*fino)*.55)
cor=mix(cor,mad,mm); H=np.where(mm>.5,hw+.010*ve-.05*S(.012,0,pd),H); friso(0,.42,'38200f',lambda t:np.where(t<.8,.55,.55+.45*np.sin((t-.8)*5*np.pi))); cor*=(1-.38*S(.75,0,Y))[...,None]
cor=np.clip(cor*1.04,0,255); H=cv2.GaussianBlur(H,(0,0),.8); gx=cv2.Sobel(H,cv2.CV_32F,1,0,ksize=3,borderType=cv2.BORDER_REPLICATE)*2.6; gy=cv2.Sobel(H,cv2.CV_32F,0,1,ksize=3,borderType=cv2.BORDER_REPLICATE)*2.6; n=np.dstack([-gx,gy,np.ones_like(gx)]); n/=np.linalg.norm(n,axis=2,keepdims=True)
cv2.imwrite(P+'parede_pizzaria.png',cor.astype('u1')); cv2.imwrite(P+'parede_pizzaria_n.png',((n[...,::-1]*.5+.5)*255).astype('u1')); L=np.array([-.4,.45,.8]); L/=np.linalg.norm(L); cv2.imwrite('/tmp/pp.jpg',cv2.resize(np.clip(cor*(.35+.85*np.clip(n@L,0,1))[...,None],0,255).astype('u1'),(1100,940),interpolation=cv2.INTER_AREA))
