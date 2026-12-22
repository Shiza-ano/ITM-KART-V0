"""Texturas neutras (claras, para pintar com @cor) do kit 5.6: Favela/Texturas/k5_*.png (512 px, sem costuras)."""
import numpy as np,cv2,os
D=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../../Assets/ITM_Jogo/Favela/Texturas/'); N=512; r=np.random.default_rng(5)
def rui(f,oit=5,ax=1.,ay=1.):
    v=np.zeros((N,N)); a=1.; 
    for o in range(oit):
        n=int(f*2**o); g=r.normal(size=(max(1,int(n*ay)),max(1,int(n*ax)))); g=np.pad(g,((2,2),(2,2)),mode='wrap'); h,w=g.shape; k=cv2.resize(g,(int(N*w/(w-4)),int(N*h/(h-4))),interpolation=cv2.INTER_CUBIC); oy,ox=(k.shape[0]-N)//2,(k.shape[1]-N)//2; v+=a*k[oy:oy+N,ox:ox+N]; a*=.55
    return (v-v.mean())/v.std()
def grava(n,v,cor=(1,1,1)): im=np.clip(v[...,None]*np.array(cor)[::-1]*255,0,255).astype('u1'); cv2.imwrite(D+n+'.png',im); print(n,im.mean().round())
Y,X=np.mgrid[0:N,0:N]/N
# tábuas horizontais (8 por 2,4 m)
t=(Y*8)%1; idx=(Y*8).astype(int); des=r.uniform(-.07,.07,8)[idx]; gr=rui(3,5,1,14); jv=((X+r.uniform(0,1,8)[idx])%1); v=.86+des+.045*gr; v*=np.where(t<.05,.45,1)*np.where(t>.95,.8,1)*np.where(np.abs(jv-.5)<.0035,.55,1); grava('k5_tabuas',v,(1,.96,.9))
v=.92+.012*rui(3)+.01*rui(60,2); grava('k5_reboco',v,(1,.99,.97))
a=rui(4,6); b=rui(7,5); v=.74+.085*a-.13*np.exp(-(b/.12)**2)+.03*rui(30,2); grava('k5_rocha',v,(1,.985,.96))
def blocos(l,c,j=.012,var=.07):
    li=(Y*l).astype(int); xx=(X*c+.5*(li%2))%c; ci=xx.astype(int); fy=(Y*l)%1/l; fx=xx%1/c; m=np.minimum(np.minimum(fy,1/l-fy),np.minimum(fx,1/c-fx)); tom=r.uniform(-var,var,(l,c+1))[li,ci]; return .82+tom+.045*rui(9,4),np.clip(m/j,0,1)
v,m=blocos(8,4); grava('k5_pedra',v*(.5+.5*m**.6),(1,.985,.95))
v,m=blocos(16,6,.006,.09); grava('k5_tijolo',v*(.62+.38*m)+(1-m)*.22,(1,.97,.94))
# painel sci-fi: placas com juntas, rebites e grelhas
v=np.full((N,N),.8); 
def placa(x,y,w,h,q):
    if q>0 and max(w,h)>64: 
        if w>=h: k=int(w*r.uniform(.35,.65)); placa(x,y,k,h,q-1); placa(x+k,y,w-k,h,q-1)
        else: k=int(h*r.uniform(.35,.65)); placa(x,y,w,k,q-1); placa(x,y+k,w,h-k,q-1)
        return
    s=v[y:y+h,x:x+w]; s[:]=.8+r.uniform(-.09,.09); s[:3]=.35; s[:,:3]=.35; s[3:5,3:]=.95; s[3:,3:5]=.95
    if r.random()<.35 and w>50 and h>40: 
        for k in range(12,h-14,9): s[k:k+4,14:w-14]=.42
    else:
        for yy in(11,h-9):
            for xx in(11,w-9):
                if h>30 and w>30: cv2.circle(s,(xx,yy),3,.5,-1); cv2.circle(s,(xx-1,yy-1),1,.97,-1)
placa(0,0,N,N,5); grava('k5_painel',v+.02*rui(20,3),(.97,.99,1))
v=.93+.02*rui(3,4)-.13*np.exp(-(rui(3,6)/.05)**2); grava('k5_marmore',v)
g=.62+.1*rui(6,5)+.12*rui(50,2); grava('k5_terra',g,(1,.93,.85))
t=((X*4).astype(int)+(Y*4).astype(int))%2; f=np.minimum(np.minimum(X*4%1,1-X*4%1),np.minimum(Y*4%1,1-Y*4%1)); grava('k5_vinil',(.88+.05*t+.012*rui(30,2))*np.where(f<.012,.7,1))
