"""25/12: RUÍNAS a partir dos prédios que já existem (mesma planta, para trocar no mapa sem mexer em nada): paredes roídas em degraus de tijolo,
andares à mostra, janelas queimadas, fuligem e entulho no pé.   python3 ruinas56.py [prefixos]   ->  kr_ru_<nome>.bytes (e _l para longe)"""
import sys,glob,zlib
from k56 import *
from des56 import monte,ferros
import poupa56 as PO
LISTA=['pt_casa%d'%i for i in range(10)]+['sp_predio%d'%i for i in range(8)]+['sp_masp','sp_metro','cg_rua','cg_rua166','cg_ala','cg_corpo','cg_tras','cg_capela','cg_ginasio','cg_bancada','cg_mural','cg_portal','cg_gate','g_vila1','g_vila2','g_vila3','g_armazem','cg_piscina','pt_clerigos','pt_se','pt_serra']
def suja(m,f=.74,g=.18):
    """escurece o material: queimado"""
    p,_,r=m.partition('_')
    if p=='v': return 'c_14161a'
    if p=='e': return 'c_2a2622'
    def q(h):
        c=[int(h[i:i+2],16) for i in(0,2,4)]; l=sum(c)/3; return ''.join('%02x'%int(max(0,min(240,round((v*(1-g)+l*g)*f*k/20)*20))) for v,k in zip(c,(1.04,.98,.92)))
    if p in('c','m'): return p+'_'+q(r[:6].ljust(6,'0'))
    t,_,c=r.partition('@')
    if p=='f': return 'f_'+t+'@'+(q(c) if c and f>.5 else 'b8aca0' if f>.5 else '504a44')
    return m
def corte(P,h,sem,falta):
    """altura a que cada ponto (x,z) fica partido"""
    r=np.random.RandomState(sem); lo,hi=P.min(0),P.max(0); w,d=hi[0]-lo[0]+.01,hi[2]-lo[2]+.01; a=r.uniform(0,6.28); ph=r.uniform(0,6.28,4)
    def H(x,z):
        u=(x-lo[0])/w-.5; v=(z-lo[2])/d-.5; t=u*math.cos(a)+v*math.sin(a); y=.80-falta*.5+t*falta*1.3+.09*np.sin(u*9+ph[0])+.07*np.sin(v*8+ph[1])+.05*np.sin(u*23+v*19+ph[2]); return lo[1]+h*np.clip(y,.16,1.02)
    return H
def parte(T,H,maxl,h0):
    """T: (n,3,8) triângulos (pos, normal, uv): subdivide só na zona do corte e tira o que fica por cima"""
    for _ in range(9):
        P=T[...,:3]; e=np.linalg.norm(P-np.roll(P,-1,1),axis=2); hh=H(P[...,0],P[...,2]); per=(P[...,1].max(1)>hh.min(1)-.8)&(P[...,1].min(1)<hh.max(1)+.8); g=(e.max(1)>maxl)&per
        if not g.any(): break
        A_=T[g]; k=e[g].argmax(1); i=np.arange(len(A_)); a,b,c=A_[i,k],A_[i,(k+1)%3],A_[i,(k+2)%3]; m_=(a+b)/2; T=np.concatenate([T[~g],np.stack([a,m_,c],1),np.stack([m_,b,c],1)])
    C=T[...,:3].mean(1); q=np.floor(C[:,0]*2.2)*1.7+np.floor(C[:,2]*2.2)*2.3+np.floor(C[:,1]*2.9)*.9; return T[C[:,1]<H(C[:,0],C[:,2])+.22*np.sin(q*5.1)]
def faz(n,longe=False,falta=None):
    src=n+('_l' if longe and os.path.exists(PO.KR+'kr_'+n+'_l.bytes') else ''); a,S=PO.le(src); F=a['f'].astype(float); P=F[:,:3]; lo,hi=P.min(0),P.max(0); h=hi[1]-lo[1]; sem=zlib.crc32(n.encode())%9999; r=random.Random(sem); baixo=h<7
    falta=falta if falta is not None else (.55 if baixo else r.uniform(.42,.85)); H=corte(P,h,sem,falta); m=Mod(sem); ml=(.75 if h<30 else 1.5)*(2.2 if longe else 1); alt=0
    S2=[]
    for nm,t in S:
        if nm[:2]==b'v_' and len(t): c,_,_=PO.comp(P,t); q=np.random.RandomState(sem+len(t)).rand(c.max()+1)<.09; S2+=[(b'v_x',t[~q[c]]),(b'brasa',t[q[c]])]
        else: S2.append((nm,t))
    al=np.concatenate([P[t] for _,t in S if len(t)]); nn_=np.cross(al[:,1]-al[:,0],al[:,2]-al[:,0]); al=al[(np.abs(nn_[:,1])>.25*np.linalg.norm(nn_,axis=1))&(np.abs(nn_[:,1])>.4)]
    def coberto(X,Z,y):   # há telhado do prédio inteiro por cima deste ponto?
        o=np.zeros(X.shape,bool)
        for a_,b_,c_ in al[al[...,1].max(1)>y+1.5]:
            d=(b_[2]-c_[2])*(a_[0]-c_[0])+(c_[0]-b_[0])*(a_[2]-c_[2])
            if abs(d)<1e-6: continue
            u=((b_[2]-c_[2])*(X-c_[0])+(c_[0]-b_[0])*(Z-c_[2]))/d; v=((c_[2]-a_[2])*(X-c_[0])+(a_[0]-c_[0])*(Z-c_[2]))/d; o|=(u>=-.01)&(v>=-.01)&(u+v<=1.01)
        return o
    for nm,t in S2:
        if not len(t): continue
        nm=nm.decode(); T=parte(F[t],H,ml,lo[1])
        if not len(T): continue
        V,N,U=T[...,:3],T[...,3:6],T[...,6:]
        if nm in('v_x','brasa'): m.tri('c_121418' if nm=='v_x' else 'e_ff6a20',V.reshape(-1,3),N.reshape(-1,3),U.reshape(-1,2)); continue
        cm=V.mean(1); hh=H(cm[:,0],cm[:,2]); fu=(hh-cm[:,1]<h*.10+.6)&(not longe)   # fuligem preta junto à parte partida
        for ok,mt in((~fu,suja(nm)),(fu,suja(nm,.34,.5))):
            if ok.any(): m.tri(mt,V[ok].reshape(-1,3),N[ok].reshape(-1,3),U[ok].reshape(-1,2))
        if not longe:   # avesso das paredes
            nn=np.cross(V[:,1]-V[:,0],V[:,2]-V[:,0]); ar=np.linalg.norm(nn,axis=1)/2; nn/=ar[:,None]*2+1e-9; de=(np.abs(nn[:,1])<.4)&(ar>.12)&(cm[:,1]>lo[1]+2); bx=np.minimum(np.abs(cm[:,0]-lo[0]),np.abs(cm[:,0]-hi[0]))<1.2; bz=np.minimum(np.abs(cm[:,2]-lo[2]),np.abs(cm[:,2]-hi[2]))<1.6; de&=(bx|bz)
            if de.any(): W=(V[de]-nn[de][:,None]*.24)[:,::-1]; m.tri('c_57504a',W.reshape(-1,3))
    if h>5 and n not in('cg_mural','cg_gate','cg_portal','cg_bancada','sp_metro','jm_coreto'):    # andares à mostra: lajes roídas
        pe=3.1 if h<30 else 3.6; x0,x1,z0,z1=lo[0]+.45,hi[0]-.45,lo[2]+.45,hi[2]-.6; cel=(1.3 if h<30 else 2.6)*(2 if longe else 1); nx,nz=max(2,int((x1-x0)/cel)),max(2,int((z1-z0)/cel)); y=lo[1]+pe+(6 if n=='sp_masp' else 0)
        while y<hi[1]-.5:
            X,Z=np.meshgrid(np.linspace(x0,x1,nx+1),np.linspace(z0,z1,nz+1),indexing='ij'); cx,cz=(X[:-1,:-1]+X[1:,1:])/2,(Z[:-1,:-1]+Z[1:,1:])/2; hc=H(cx,cz); ok=(hc>y+.1)&(hc<y+pe*2.4)&coberto(cx,cz,y)   # só as que se veem
            for i in range(nx):
                j=0
                while j<nz:
                    if not ok[i,j]: j+=1; continue
                    k=j
                    while k<nz and ok[i,k]: k+=1
                    m.cx('c_6e6862' if i%3 else 'c_635c56',((X[i,0]+X[i+1,0])/2,y-.22,(Z[0,j]+Z[0,k])/2),(X[i+1,0]-X[i,0],.24,Z[0,k]-Z[0,j])); j=k
            if not longe:
                for _ in range(3):
                    i,j=r.randrange(nx),r.randrange(nz)
                    if ok[i,j] and not(i+1<nx and ok[i+1,j]): ferros(m,X[i+1,0],y-.05,cz[i,j],4,1.0)
            y+=pe
        if not longe:   # pilares e entulho dentro
            for x in(x0+.2,(x0+x1)/2,x1-.2):
                for z in(z0+.2,z1-.2): t=float(H(np.array(x),np.array(z)))-lo[1]; m.cx('c_7a736c',(x,lo[1],z),(.4,min(h,max(2,t+r.uniform(-.6,1.0))),.4)) if t<h*.98 and n not in('sp_masp','pt_se','pt_serra','pt_clerigos') and coberto(np.array([x]),np.array([z]),lo[1]+2)[0] else 0
    if not longe:
        w=hi[0]-lo[0]
        if n in('cg_gate','cg_portal'):   # a pista passa pelo meio: entulho só junto aos pilares
            for sx in(-1,1):
                with m.em((sx*(w/2+.4),0,0)): monte(m,1.1,.7,14,sem,.5)
        else:
         for i in range(max(2,int(w/7))):
            with m.em((lo[0]+w*(i+.5+r.uniform(-.25,.25))/max(2,int(w/7)),0,hi[2]-r.uniform(-.2,.5))): monte(m,r.uniform(1.1,1.8),r.uniform(.5,1.1),14 if w<14 else 20,sem+i*9,.5)
    return m,m.gravar('ru_'+n+('_l' if longe else ''))
if __name__=='__main__':
    q=tuple(sys.argv[1:])
    for n in LISTA:
        if q and not n.startswith(q): continue
        if not os.path.exists(PO.KR+'kr_'+n+'.bytes'): print('falta',n); continue
        _,x=faz(n); _,y=faz(n,True); print(n,PO.tris(n),'->',x,'longe',y[0])
