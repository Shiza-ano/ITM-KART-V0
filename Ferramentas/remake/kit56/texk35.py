"""25/12: estradas do Lago Gelado, do Degelo, da pista do aeroporto e da avenida do samba."""
import os
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'texk5b.py')).read().split("lua=.55")[0])
def estrada(a,b,r1=5,var=.13): return base(a,b,np.clip(.5+var*rui(r1,6)+.05*rui(90,2),0,1))
q=np.random.default_rng(35)
im=estrada('8ac4e2','c8ecfa',4,.2); g=np.exp(-(np.abs(rui(3,6))/.03)**2); im=pinta(im,cv2.GaussianBlur(g,(0,0),3),'f4fcff',.7)
for k in range(46):   # riscos dos patins
    o=np.zeros((N,N),np.float32); x0,y0=q.random(2)*N; a=q.normal(np.pi/2,.35); R_=q.uniform(300,1500); t=np.linspace(0,q.uniform(.15,.5),24); p=np.stack([x0+R_*(np.cos(t)-1)*q.choice((-1,1))+np.cos(a)*t*R_,y0+np.sin(t)*R_],1).astype(int)
    for dy in(-N,0,N): cv2.polylines(o,[p+[0,dy]],False,1,2,cv2.LINE_AA)
    im=pinta(im,o,'ffffff',.45)
for a_,b_,c in((.0,.04,'f8fcff'),(.96,1.,'f8fcff'),(.05,.064,'2a7ac8'),(.936,.95,'2a7ac8')): im=pinta(im,faixa(X,a_,b_),c)
im=pinta(im,faixa(X,.49,.51)*(Y%.5<.26),'2a7ac8',.75); G('k5_estrada_gelo',im)
im=estrada('5a5450','8a847e',4,.2); n1=np.clip((rui(4,6)-.32)*5,0,1); im=pinta(im,n1,'dfe8ee',.7); im=pinta(im,np.clip((rui(5,5)-.5)*6,0,1),'3a5668',.8)
for a_,b_ in((.02,.04),(.96,.98)): im=pinta(im,faixa(X,a_,b_),'f2c040')
im=pinta(im,faixa(X,.492,.508)*(Y%.5<.26),'f4f4f4',.8); G('k5_estrada_degelo',im)
im=estrada('3a3e44','565a60',5,.12); 
for x in(.36,.64): im=pinta(im,np.exp(-((X-x)/.05)**2)*np.clip(.5+rui(3,4),0,1),'1c1e22',.7)
for a_,b_ in((.02,.05),(.95,.98)): im=pinta(im,faixa(X,a_,b_),'f4f6f8')
im=pinta(im,faixa(X,.485,.515)*(Y<.62),'f4f6f8',.95); G('k5_estrada_pista',im)
im=estrada('c8c4bc','e2deD6',5,.12)
for a_,b_,c in((.0,.03,'f2c21f'),(.03,.045,'2ab87a'),(.955,.97,'2ab87a'),(.97,1.,'f2c21f')): im=pinta(im,faixa(X,a_,b_),c)
for k in range(150): cx,cy=q.random(2)*N; a=q.uniform(0,np.pi); s=q.uniform(5,11); p=np.array([[np.cos(a)*s,np.sin(a)*s],[-np.sin(a)*s*.5,np.cos(a)*s*.5],[-np.cos(a)*s,-np.sin(a)*s],[np.sin(a)*s*.5,-np.cos(a)*s*.5]])+[cx,cy]; cv2.fillPoly(im,[p.astype(int)],tuple(H(q.choice(['e83a8a','f2c21f','2ab87a','2a7ae0','ff7a1a','8a3ad0']))),cv2.LINE_AA)
G('k5_estrada_samba',im)
