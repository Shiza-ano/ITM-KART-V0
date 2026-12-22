"""Céu do reino do Espectro para o menu (1920x1080): tempestade violeta, lua partida, vórtice e ilhas a flutuar. python3 ceu_menu.py"""
import numpy as np,cv2,os,math
W,H=1920,1080; r=np.random.default_rng(9); hx=lambda h:np.array([int(h[i:i+2],16) for i in(4,2,0)],np.float32)
def fbm(w,h,e,o=5,s=0):
    q=np.random.default_rng(s); a=np.zeros((h,w),np.float32); t=0
    for k in range(o): n=q.random((max(2,h//e+2),max(2,w//e+2))).astype(np.float32); a+=cv2.resize(n,(w,h),interpolation=cv2.INTER_CUBIC)*.55**k; t+=.55**k; e=max(4,e//2)
    return a/t
y,x=np.mgrid[0:H,0:W].astype(np.float32); v=y/H
P=[(0,'07041a'),(.35,'1c0a42'),(.62,'4a1a86'),(.8,'8a3ac0'),(1,'2a0e58')]; im=np.zeros((H,W,3),np.float32)
for i in range(3): im[...,i]=np.interp(v,[p[0] for p in P],[hx(p[1])[i] for p in P])
# vórtice atrás da rocha
cx,cy=960,560; dx,dy=(x-cx)/1.7,(y-cy); ra=np.hypot(dx,dy); an=np.arctan2(dy,dx); n=fbm(W,H,240,6,3); br=np.clip(np.sin(an*3+ra*.013+n*7),0,1)**2*np.exp(-(ra/520)**2)
im+=br[...,None]*hx('b060ff')*.55+np.exp(-(ra/170)**2)[...,None]*hx('ff9ae8')*.4
# nuvens em camadas com bordo iluminado
for k,(al,e,c,l) in enumerate(((.5,420,'2a1060','a86aff'),(.42,300,'180a3e','ff7ad8'),(.36,220,'0c0628','7a5aff'))):
    n=fbm(W,H,e,6,20+k); m=np.clip((n-.44+.16*np.cos((v-.15-.3*k)*5))*7,0,1); g=np.clip((cv2.GaussianBlur(m,(0,0),9)-np.roll(cv2.GaussianBlur(m,(0,0),9),-10,0))*3.2,0,1); g[-14:]=0; im=im*(1-m[...,None]*al*1.5)+hx(c)*m[...,None]*al*1.5+hx(l)*g[...,None]*.6
im=np.clip(im,0,255)
# lua partida
L=np.zeros((H,W,3),np.uint8); c=(395,250); R=150; cv2.circle(L,c,R,(255,236,246),-1,cv2.LINE_AA)
for _ in range(16): a=r.uniform(0,6.28); q=r.uniform(0,R*.8); cv2.circle(L,(int(c[0]+q*math.cos(a)),int(c[1]+q*math.sin(a))),int(r.uniform(8,28)),(236,196,226),-1,cv2.LINE_AA)
pts=np.array([(c[0]+60,c[1]-170),(c[0]+38,c[1]-70),(c[0]+72,c[1]-20),(c[0]+30,c[1]+50),(c[0]+66,c[1]+170),(c[0]+220,c[1]+170),(c[0]+220,c[1]-170)]); M=np.zeros((H,W),np.uint8); cv2.fillPoly(M,[pts],255,cv2.LINE_AA); A=np.roll(np.where(M[...,None]>0,L,0),(-14,46),(0,1)); L=np.where(M[...,None]>0,0,L); L=np.maximum(L,A)
im+=cv2.resize(cv2.GaussianBlur(cv2.resize(L,(W//4,H//4)),(0,0),16),(W,H)).astype(np.float32)*.55; k=(L.max(2,keepdims=True)>0).astype(np.float32); k=cv2.GaussianBlur(k,(0,0),1)[...,None]; im=im*(1-k*.94)+L*k*.94
for _ in range(14): p=(int(c[0]+r.uniform(170,300)),int(c[1]+r.uniform(-120,120))); s=r.uniform(4,16); cv2.fillPoly(im,[np.array([(p[0]+s*r.uniform(.6,1)*math.cos(a),p[1]+s*r.uniform(.6,1)*math.sin(a)) for a in np.arange(0,6.28,1.05)],np.int32)],(250,226,240),cv2.LINE_AA)
# ilhas a flutuar com torres e cristais
def ilha(cx,cy,w,cor,luz):
    t=np.linspace(0,1,24); top=[(cx-w/2+w*u,cy-w*.05*math.sin(u*9+cx)) for u in t]; bot=[(cx+w/2-w*u,cy+w*(.42*math.sin(u*3.14)**.8+.10*r.random()*math.sin(u*3.14))) for u in t]; cv2.fillPoly(im,[np.array(top+bot,np.int32)],cor,cv2.LINE_AA); cv2.polylines(im,[np.array(top,np.int32)],False,luz,3,cv2.LINE_AA)
    for k in range(5): u=r.uniform(.15,.85); h=w*r.uniform(.12,.38); b=w*.035; X=cx-w/2+w*u; cv2.fillPoly(im,[np.array([(X-b,cy+4),(X-b*.7,cy-h),(X,cy-h-b*3),(X+b*.7,cy-h),(X+b,cy+4)],np.int32)],cor,cv2.LINE_AA); cv2.rectangle(im,(int(X-b*.25),int(cy-h*.8)),(int(X+b*.25),int(cy-h*.62)),(255,170,255),-1)
for a in((230,560,240),(1660,300,170),(660,150,110),(1330,190,120),(60,330,130),(1840,620,260)): ilha(*a,(70,22,44),(240,120,200))
# relâmpagos e brasas
def raio(p,q,g,n=0):
    P=[np.array(p,float)]; 
    for t in np.linspace(.08,1,13): P.append(np.array(p)*(1-t)+np.array(q)*t+np.array([r.uniform(-26,26),r.uniform(-9,9)]))
    B=np.zeros((H,W,3),np.uint8); cv2.polylines(B,[np.array(P,np.int32)],False,(255,190,245),g,cv2.LINE_AA); return cv2.resize(cv2.GaussianBlur(cv2.resize(B,(W//4,H//4)),(0,0),5),(W,H)).astype(np.float32)*1.6+B
im+=raio((1500,0),(1430,420),4)+raio((1470,210),(1590,400),2)+raio((760,60),(700,330),2)
S=np.zeros((H,W,3),np.uint8)
for _ in range(46): p=(int(r.uniform(0,W)),int(r.uniform(0,H))); cv2.circle(S,p,int(r.choice([1,1,1,2,3])),tuple(int(q) for q in r.choice([[255,200,255],[255,150,220],[255,255,255]])),-1,cv2.LINE_AA)
im+=S*.8+cv2.GaussianBlur(S,(0,0),4)*1.2
im*=(1-.35*np.clip(np.hypot((x-W/2)/W,(y-H/2)/H)*1.5-.35,0,1))[...,None]
cv2.imwrite(os.path.dirname(os.path.abspath(__file__))+'/../../Assets/ITM_Jogo/Resources/ITM_UI/Fundos/menu_ceu.png',np.clip(im,0,255).astype(np.uint8))
