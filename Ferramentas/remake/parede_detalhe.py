"""23/12: detalhe das superfícies lisas (shader ITM/Parede): R manchas largas, G grão fino, B escorridos verticais, A relevo do reboco. Repete sem costura."""
import numpy as np,cv2,os
N=1024; R=os.path.dirname(os.path.abspath(__file__))+'/../../Assets/ITM_Jogo/Resources/ITM_Shaders/parede_detalhe.png'; g=np.random.default_rng(5); f=np.fft.fftfreq(N)*N; KX,KY=np.meshgrid(f,f); K=np.hypot(KX,KY)
def r(b,lo,hi,ex=1,ey=1): k=np.hypot(KX*ex,KY*ey); q=np.real(np.fft.ifft2(np.fft.fft2(g.standard_normal((N,N)))*(k>lo)*(k<hi)/np.maximum(k,1)**b)); return (q-q.mean())/q.std()
u=lambda q,a=.18:np.clip(.5+q*a,0,1)
man=u(.8*r(1.7,1,60)+.5*r(1.1,8,200),.17); grao=u(r(.3,90,480),.17); es=np.clip((r(1.2,2,300,1,14)-.35)*.55,0,1)*np.clip(.55+.4*r(1.5,1,12),0,1)
rel=r(.9,14,330); poros=np.clip((r(.5,120,420)-1.7)*1.3,0,1); al=np.clip(u(rel,.17)-poros*.5,0,1); trinca=np.abs(r(1.6,3,60)); al*=np.clip(trinca*26,.35,1)
cv2.imwrite(R,(np.dstack([es,grao,man,al])*255+.5).astype('u1'))   # BGRA
