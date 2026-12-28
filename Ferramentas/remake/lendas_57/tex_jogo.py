"""junta as texturas dos LENDA num só ficheiro: Resources/ITM_Shaders/ITM_TexKart.bytes  ('ITMT', n, lado, e cada camada em PNG)
R = desenho (0,5 = não mexe) · G,B = inclinação do relevo · A = rugosidade. Fotos CC0 do Poly Haven, já processadas em /home/claude/tx/t"""
import numpy as np, cv2, struct, os
T='/home/claude/tx/t/'; L=512; S=os.path.dirname(os.path.abspath(__file__))+'/../../../Assets/ITM_Jogo/Resources/ITM_Shaders/ITM_TexKart.bytes'
def rel(h,f):
    h=h.astype('f4'); h=cv2.GaussianBlur(np.pad(h,8,'wrap'),(0,0),.7)[8:-8,8:-8]; gx=(np.roll(h,-1,1)-np.roll(h,1,1))*f; gy=(np.roll(h,-1,0)-np.roll(h,1,0))*f; return np.clip(.5-gx,0,1),np.clip(.5-gy,0,1)
def foto(n,f):
    r=lambda s:cv2.resize(cv2.imread(T+n+s,-1),(L,L),interpolation=cv2.INTER_AREA).astype('f4'); d=r('_d.png'); d=(d if d.ndim==2 else d.mean(2))/255; h=r('_h.png')/65535; g,b=rel(h,f); return np.stack([d,g,b,r('_r.png')/255],-1)
def ruido(esc,ax=(1,1),sem=0,o=5):
    """ruído que encaixa nas pontas (soma de ondas ao acaso no espaço de Fourier)"""
    r=np.random.default_rng(sem); fy=np.fft.fftfreq(L)[:,None]*L/ax[1]; fx=np.fft.fftfreq(L)[None]*L/ax[0]; k=np.hypot(fx,fy); a=np.where(k<esc*.4,0,1/(np.maximum(k,1e-3)/esc)**1.7)*(k<L/3); z=np.fft.ifft2(np.fft.fft2(r.normal(size=(L,L)))*a).real; z=(z-z.mean())/z.std(); return np.clip(.5+z*.17,0,1)
def carbono():
    y,x=np.mgrid[0:L,0:L]; q=L/8; u=(x/q).astype(int); v=(y/q).astype(int); h=((u+v)%4<2); fx=np.abs((x/q)%1-.5)*2; fy=np.abs((y/q)%1-.5)*2; alt=np.where(h,1-fx**2,1-fy**2); val=np.where(h,.62,.30)*(.55+.45*alt)*(1+.06*np.where(h,np.sin(y*.6),np.sin(x*.6))); g,b=rel(alt,1.6); return np.stack([val,g,b,.4+0*val],-1)
C=[foto('blue_metal_plate',3.),foto('brown_planks_03',5.),foto('fabric_leather_02',4.),foto('scuba_suede',4.),foto('velour_velvet',3.),carbono(),foto('curly_teddy_natural',4.),foto('rusty_metal_02',4.)]
C.append(np.stack([ruido(4,sem=1),ruido(16,sem=2),ruido(5,(1,24),sem=3),ruido(40,sem=4)],-1))   # 8: ruídos — largo, médio, riscado ao comprido, fino
def escamas(n=8):
    """escamas em telha: cada fila tapa a de cima; altura cresce para a ponta"""
    y,x=np.mgrid[0:L,0:L]/L; H_=np.full((L,L),-1.); T_=np.zeros((L,L)); m=n*2
    for j in range(-2,m+2):
        off=.5*(j%2); cx=np.round(x*n-off)+off; dx=(x*n-cx); v=y*m-j; d=np.hypot(dx/.58,v/1.9); ok=(v>0)&(d<1); h=.25+.55*np.clip(v/1.9,0,1)*np.sqrt(np.clip(1-(dx/.58)**2,0,1)); h=np.where(ok,h*(1-np.clip((d-.86)/.14,0,1)**2*.75),-1); r=np.sin((np.mod(cx,n)*7.3+(j%m)*3.7)*12.9)*.5+.5; troca=ok&(-j>-99)&((H_<0)|(v<1.)) if 0 else ok&(H_<0); T_=np.where(troca,r,T_); H_=np.where(troca,h,H_)
    H_=np.clip(H_,0,1); g,b=rel(H_,3.2); return np.stack([np.clip(.22+.42*H_/.8+.12*(T_-.5),0,1),g,b,.35+.3*T_],-1)
C.append(escamas())   # 9: escamas do Dragão
b=b'ITMT'+struct.pack('<ii',len(C),L)
for c in C: ok,p=cv2.imencode('.png',(np.clip(c,0,1)[...,[2,1,0,3]]*255+.5).astype('u1')); b+=struct.pack('<i',len(p))+p.tobytes()
open(S,'wb').write(b); print(len(C),'camadas',len(b)//1024,'KB',[c.mean((0,1)).round(2).tolist() for c in C])
