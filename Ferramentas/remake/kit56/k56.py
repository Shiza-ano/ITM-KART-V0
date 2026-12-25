"""22/12: KIT 5.6 — construtor de malhas em numpy (sem Blender) para o cenário novo. Eixos do Unity: x direita, y cima, z frente. Metros.
Materiais (nome da submalha): c_RRGGBB cor · e_RRGGBB luz · m_RRGGBB metal · v_RRGGBB vidro · f_<tex>[@RRGGBB] textura de Favela/Texturas (UV em metros)
· t_<tex> textura kr_t_<tex>.png · ta_<tex> com transparência. Exporta Resources/ITM_Teste/kr_<nome>.bytes; no mapa: "g_kr:<nome>"."""
import numpy as np, math, os, struct, random
AQ=os.path.dirname(os.path.abspath(__file__)); PASTA=os.path.join(AQ,'../../../Assets/ITM_Jogo/Resources/ITM_Teste')
TAM=dict(k5_tabuas=2.4,k5_reboco=4,k5_rocha=7,k5_pedra=5,k5_tijolo=2.6,k5_painel=6,k5_marmore=4,k5_terra=5,k5_vinil=4,telha=2.4,madeira=2.2,tabuas=2.4,betao=4,granito=2.4,azulejo=1.6,tijolo=2.4,rk_rocha=6,rk_betao=4,rk_calcada=3,rk_ladrilho=3.7,metal_chao=3,pedra_castelo=4,rocha_vulcanica=6,neve=6,gelo=5,rocha_vermelha=6,favela_bloco=2.4,areia=6,azulejo_balneario=2,muro_doce=3,relva=2.6,relva_campo=4,lava=6,terra=5,pedra_areia=4,mosaico_orgulho=2,rk_asfalto=5,xadrez=2,parede_pizzaria=6,alcatifa=12)
A=np.array
def R(rx=0,ry=0,rz=0):
    a,b,c=map(math.radians,(rx,ry,rz)); X=A([[1,0,0],[0,math.cos(a),-math.sin(a)],[0,math.sin(a),math.cos(a)]]); Y=A([[math.cos(b),0,math.sin(b)],[0,1,0],[-math.sin(b),0,math.cos(b)]]); Z=A([[math.cos(c),-math.sin(c),0],[math.sin(c),math.cos(c),0],[0,0,1]]); return Y@X@Z
def earclip(P):
    P=[tuple(p) for p in P]; n=len(P); I=list(range(n)); ar=sum(P[i][0]*P[(i+1)%n][1]-P[(i+1)%n][0]*P[i][1] for i in range(n)); 
    if ar<0: I.reverse()
    T=[]; cr=lambda a,b,c:(b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0]); g=0
    while len(I)>3 and g<9999:
        g+=1; ok=False
        for k in range(len(I)):
            a,b,c=I[k-1],I[k],I[(k+1)%len(I)]
            if cr(P[a],P[b],P[c])<=1e-9: continue
            if any(cr(P[a],P[b],P[q])>=-1e-9 and cr(P[b],P[c],P[q])>=-1e-9 and cr(P[c],P[a],P[q])>=-1e-9 for q in I if q not in(a,b,c)): continue
            T.append((a,b,c)); I.pop(k); ok=True; break
        if not ok: I.pop(0)
    if len(I)==3: T.append(tuple(I))
    return T
class Mod:
    def __init__(s,seed=1): s.S={}; s.M=[(np.eye(3),np.zeros(3))]; s.r=random.Random(seed)
    # transformação local (pilha)
    def em(s,p=(0,0,0),ry=0,rx=0,rz=0,e=1): Rm,T=s.M[-1]; ee=np.diag([e]*3 if np.isscalar(e) else e); s.M.append((Rm@R(rx,ry,rz)@ee,T+Rm@A(p,float))); return s
    def __enter__(s): return s
    def __exit__(s,*a): s.M.pop()
    def tri(s,mat,V,N=None,UV=None):
        """V: (n*3,3) triângulos com a normal para fora = cross(b-a,c-a)"""
        V=np.asarray(V,float).reshape(-1,3,3); Rm,T=s.M[-1]; W=V@Rm.T+T; det=np.linalg.det(Rm)
        n=np.cross(W[:,1]-W[:,0],W[:,2]-W[:,0]); l=np.linalg.norm(n,axis=1); ok=l>1e-10; W=W[ok]; V=V[ok]; n=n[ok]/l[ok][:,None]
        if not len(W): return
        if N is None: NN=np.repeat(n[:,None],3,1)
        else:
            NN=np.asarray(N,float).reshape(-1,3,3)[ok]@np.linalg.inv(Rm); NN/=np.linalg.norm(NN,axis=2,keepdims=True)+1e-9
        if det<0: W=W[:,::-1]; NN=NN[:,::-1]; n=-n; NN=NN if N is not None else -NN
        if UV is None:
            tx=mat[2:].split('@')[0] if mat[:2] in('f_',) else ''; k=TAM.get(tx,3.0) ; nl=np.cross(V[:,1]-V[:,0],V[:,2]-V[:,0]); nl/=np.linalg.norm(nl,axis=1)[:,None]+1e-12; ax=np.argmax(np.abs(nl)*A([1.0,1.02,1.0]),1); e=np.linalg.norm(Rm,axis=0); Q=V*e
            U=np.where((ax==0)[:,None,None],np.stack([Q[...,2]*np.sign(nl[:,0]+1e-9)[:,None],Q[...,1]],-1),np.where((ax==1)[:,None,None],np.stack([Q[...,0],Q[...,2]],-1),np.stack([-Q[...,0]*np.sign(nl[:,2]+1e-9)[:,None],Q[...,1]],-1)))/k
        else:
            U=np.asarray(UV,float).reshape(-1,3,2)[ok]
            if det<0: U=U[:,::-1]
        d=s.S.setdefault(mat,[[],[],[]]); d[0].append(W.reshape(-1,3)); d[1].append(NN.reshape(-1,3)); d[2].append(U.reshape(-1,2))
    def quad(s,mat,a,b,c,d,uv=None):
        s.tri(mat,[a,b,c,a,c,d],UV=None if uv is None else [uv[0],uv[1],uv[2],uv[0],uv[2],uv[3]])
    def cx(s,mat,c,t,ry=0,b=0.0,rx=0,rz=0,topo=None,fundo=True):
        """caixa: c = centro da BASE, t = (larg, alt, prof), b = chanfro"""
        w,h,d=A(t,float)/2; b=min(b,w*.98,h*.98,d*.98)
        with s.em((c[0],c[1]+0,c[2]),ry,rx,rz):
            with s.em((0,h,0)):
                if b<=0:
                    for ax,sg in((0,1),(0,-1),(1,1),(1,-1),(2,1),(2,-1)):
                        if ax==1 and sg<0 and not fundo: continue
                        u,v=[(1,2),(2,0),(0,1)][ax]; H=A([w,h,d]); q=[]
                        for a_,b_ in((-1,-1),(1,-1),(1,1),(-1,1)): p=np.zeros(3); p[ax]=sg*H[ax]; p[u]=a_*H[u]; p[v]=b_*H[v]; q.append(p)
                        if sg<0: q=q[::-1]
                        s.quad(topo if topo and ax==1 and sg>0 else mat,*q)
                else:
                    H=A([w,h,d]); f=lambda sx,sy,sz,ax:A([sx*(H[0]-(0 if ax==0 else b)),sy*(H[1]-(0 if ax==1 else b)),sz*(H[2]-(0 if ax==2 else b))])
                    def face(P,mt=mat):
                        P=[A(p,float) for p in P]; n=np.cross(P[1]-P[0],P[2]-P[0]); 
                        if n@sum(P)<0: P=P[::-1]
                        T=[]; 
                        for i in range(1,len(P)-1): T+=[P[0],P[i],P[i+1]]
                        s.tri(mt,T)
                    for ax in range(3):
                        u,v=[(1,2),(2,0),(0,1)][ax]
                        for sg in(1,-1):
                            q=[]
                            for a_,b_ in((-1,-1),(1,-1),(1,1),(-1,1)): z=[0,0,0]; z[ax]=sg; z[u]=a_; z[v]=b_; q.append(f(*z,ax))
                            face(q,topo if topo and ax==1 and sg>0 else mat)
                        for a_ in(1,-1):
                            for b_ in(1,-1):
                                q=[]
                                for k,e in((-1,u),(1,u),(1,v),(-1,v)): z=[0,0,0]; z[ax]=k; z[u]=a_; z[v]=b_; q.append(f(*z,e))
                                face(q)
                    for x in(1,-1):
                        for y in(1,-1):
                            for z in(1,-1): face([f(x,y,z,0),f(x,y,z,1),f(x,y,z,2)])
    def prisma(s,mat,P,prof,c=(0,0,0),ry=0,rx=0,rz=0,lado=None,liso=False):
        """polígono (x,y) extrudido em z (centrado)"""
        P=[tuple(p) for p in P]; n=len(P)
        if sum(P[i][0]*P[(i+1)%n][1]-P[(i+1)%n][0]*P[i][1] for i in range(n))<0: P=P[::-1]
        T=earclip(P); z=prof/2
        with s.em(c,ry,rx,rz):
            s.tri(mat,[(P[i][0],P[i][1],z) for t in T for i in t]); s.tri(mat,[(P[i][0],P[i][1],-z) for t in T for i in t[::-1]])
            for i in range(n):
                a,b=P[i],P[(i+1)%n]; s.quad(lado or mat,(a[0],a[1],z),(a[0],a[1],-z),(b[0],b[1],-z),(b[0],b[1],z))
    def torno(s,mat,perfil,c=(0,0,0),n=20,ry=0,rx=0,rz=0,ang=360,liso=True,uvk=None,fecha=False):
        """perfil [(raio, y)] de baixo para cima"""
        P=[A(p,float) for p in perfil]; a=np.radians(np.linspace(0,ang,n+1)); co,si=np.cos(a),np.sin(a); V=[];N=[];U=[]
        tm=TAM.get(mat[2:].split('@')[0],3.0); s_=0
        for i in range(len(P)-1):
            (r0,y0),(r1,y1)=P[i],P[i+1]; dl=math.hypot(r1-r0,y1-y0); nr,ny=(y1-y0),-(r1-r0); l=math.hypot(nr,ny)+1e-9; nr/=l;ny/=l
            for k in range(n):
                q=[(r0*co[k],y0,r0*si[k]),(r1*co[k],y1,r1*si[k]),(r1*co[k+1],y1,r1*si[k+1]),(r0*co[k+1],y0,r0*si[k+1])]
                if liso: m=[(nr*co[k],ny,nr*si[k]),(nr*co[k],ny,nr*si[k]),(nr*co[k+1],ny,nr*si[k+1]),(nr*co[k+1],ny,nr*si[k+1])]
                else: am=(a[k]+a[k+1])/2; m=[(nr*math.cos(am),ny,nr*math.sin(am))]*4
                rr=max(r0,r1); u=[(a[k]*rr/tm,s_/tm),(a[k]*rr/tm,(s_+dl)/tm),(a[k+1]*rr/tm,(s_+dl)/tm),(a[k+1]*rr/tm,s_/tm)]
                for t in((0,1,2),(0,2,3)): V+=[q[j] for j in t];N+=[m[j] for j in t];U+=[u[j] for j in t]
            s_+=dl
        with s.em(c,ry,rx,rz): s.tri(mat,V,N,U)
    def cil(s,mat,c,r,h,n=16,ry=0,rx=0,rz=0,r2=None,liso=True): r2=r if r2 is None else r2; s.torno(mat,[(0,0),(r,0),(r2,h),(0,h)],c,n,ry,rx,rz,liso=liso)
    def esf(s,mat,c,r,n=16,m=10,ry=0,rx=0,rz=0,de=-90,ate=90):
        r=A([r]*3 if np.isscalar(r) else r,float); 
        with s.em(c,ry,rx,rz,e=r): s.torno(mat,[(math.cos(t),math.sin(t)) for t in np.radians(np.linspace(de,ate,m+1))],n=n)
    def tubo(s,mat,pts,r,n=8,fecho=True,raios=None):
        P=[A(p,float) for p in pts]; K=len(P); T=[]
        for i in range(K): d=P[min(i+1,K-1)]-P[max(i-1,0)]; T.append(d/(np.linalg.norm(d)+1e-9))
        up=A([0,1.,0]) if abs(T[0][1])<.9 else A([1.,0,0]); u=np.cross(up,T[0]); u/=np.linalg.norm(u); C=[]
        for i in range(K):
            u=u-T[i]*(u@T[i]); u/=np.linalg.norm(u)+1e-9; w=np.cross(T[i],u); C.append((u,w))
        V=[];N=[]; an=np.linspace(0,2*math.pi,n+1); rs=raios or [r]*K
        for i in range(K-1):
            for k in range(n):
                f=lambda j,q:C[j][0]*math.cos(an[q])+C[j][1]*math.sin(an[q]); a,b,c_,d=f(i,k),f(i,k+1),f(i+1,k+1),f(i+1,k)
                q=[P[i]+a*rs[i],P[i]+b*rs[i],P[i+1]+c_*rs[i+1],P[i+1]+d*rs[i+1]]; m=[a,b,c_,d]
                for t in((0,1,2),(0,2,3)): V+=[q[j] for j in t];N+=[m[j] for j in t]
        s.tri(mat,V,N)
        if fecho:
            for i,sg in((0,1),(K-1,-1)):
                ring=[P[i]+(C[i][0]*math.cos(x)+C[i][1]*math.sin(x))*rs[i] for x in an[:-1]]; T_=[]
                for k in range(n): a,b=ring[k],ring[(k+1)%n]; T_+=[P[i],b,a] if sg>0 else [P[i],a,b]
                s.tri(mat,T_)
    def toro(s,mat,c,Rg,r,n=28,m=8,ry=0,rx=0,rz=0,ang=360):
        with s.em(c,ry,rx,rz): s.tubo(mat,[(Rg*math.cos(t),0,Rg*math.sin(t)) for t in np.radians(np.linspace(0,ang,n+1))],r,m,fecho=ang<360)
    def grelha(s,mat,f,nu,nv,liso=True,uvk=None):
        """superfície f(u,v)->(x,y,z), u,v em 0..1; normal = cross(dv,du) para fora"""
        G=A([[f(i/nu,j/nv) for i in range(nu+1)] for j in range(nv+1)],float); du=np.gradient(G,axis=1); dv=np.gradient(G,axis=0); NN=np.cross(dv,du); NN/=np.linalg.norm(NN,axis=2,keepdims=True)+1e-9; V=[];N=[];U=[]
        for j in range(nv):
            for i in range(nu):
                q=[(j,i),(j+1,i),(j+1,i+1),(j,i+1)]
                for t in((0,1,2),(0,2,3)):
                    for k in t: V.append(G[q[k]]);N.append(NN[q[k]]);U.append((q[k][1]/nu*(uvk or (1,1))[0],q[k][0]/nv*(uvk or (1,1))[1]))
        s.tri(mat,V,N if liso else None,U if uvk else None)
    def pedra(s,mat,c,t,sem=0,sub=2,ru=.28,achata=True,corte=.62):
        """rocha facetada: icosfera deformada (c = centro da base)"""
        ph=(1+5**.5)/2; v=[(-1,ph,0),(1,ph,0),(-1,-ph,0),(1,-ph,0),(0,-1,ph),(0,1,ph),(0,-1,-ph),(0,1,-ph),(ph,0,-1),(ph,0,1),(-ph,0,-1),(-ph,0,1)]; F=[(0,11,5),(0,5,1),(0,1,7),(0,7,10),(0,10,11),(1,5,9),(5,11,4),(11,10,2),(10,7,6),(7,1,8),(3,9,4),(3,4,2),(3,2,6),(3,6,8),(3,8,9),(4,9,5),(2,4,11),(6,2,10),(8,6,7),(9,8,1)]
        v=[A(x,float)/np.linalg.norm(x) for x in v]
        for _ in range(sub):
            mm={}; G=[]
            def me(a,b):
                k=(min(a,b),max(a,b))
                if k not in mm: x=v[a]+v[b]; v.append(x/np.linalg.norm(x)); mm[k]=len(v)-1
                return mm[k]
            for a,b,c_ in F: x,y,z=me(a,b),me(b,c_),me(c_,a); G+=[(a,x,z),(b,y,x),(c_,z,y),(x,y,z)]
            F=G
        rg=np.random.default_rng(sem); W=A(v); q=np.ones(len(W))
        for _ in range(9): d=rg.normal(size=3); d/=np.linalg.norm(d); k=W@d; q=np.where(k>corte,q*(corte/np.maximum(k,corte)),q)   # cortes planos
        q*=1+ru*.35*np.sin(W@rg.normal(size=3)*4+rg.uniform(0,6))+rg.normal(0,ru*.09,len(W)); W=W*q[:,None]; 
        if achata: W[:,1]=np.maximum(W[:,1],-.45)
        W=(W-[0,W[:,1].min(),0])/A([2,max(1e-3,np.ptp(W[:,1])),2])*A(t,float)
        with s.em(c): s.tri(mat,[W[i] for f in F for i in f[::-1]] if np.cross(W[F[0][1]]-W[F[0][0]],W[F[0][2]]-W[F[0][0]])@(W[F[0][0]]-W.mean(0))<0 else [W[i] for f in F for i in f])
    # ---- paredes com vãos: aberturas (x,y,w,h) a contar do canto inferior esquerdo; olha para +z
    # peças poupadas (22/12): só as faces que se veem da rua
    def ripa(s,mat,c,t): x,y,z=c; w,h,d=t; z+=d/2; s.quad(mat,(x+w/2,y,z),(x+w/2,y+h,z),(x-w/2,y+h,z),(x-w/2,y,z))
    def cxf(s,mat,c,t):   # caixa sem a face de trás
        x,y,z=c; w,h,d=A(t,float)/2; h*=2; a,b=x-w,x+w; f,g=z+d,z-d; s.quad(mat,(b,y,f),(b,y+h,f),(a,y+h,f),(a,y,f)); s.quad(mat,(b,y,g),(b,y+h,g),(b,y+h,f),(b,y,f)); s.quad(mat,(a,y,f),(a,y+h,f),(a,y+h,g),(a,y,g)); s.quad(mat,(b,y+h,f),(b,y+h,g),(a,y+h,g),(a,y+h,f)); s.quad(mat,(b,y,g),(b,y,f),(a,y,f),(a,y,g))
    def parede(s,mat,w,h,vaos=(),esp=.25,aro=None,vidro='v_9fc4dc',cx=0,moldura=None,barras=(1,2),fundo=None,folhas=None):
        xs=sorted({0,w}|{v[0] for v in vaos}|{v[0]+v[2] for v in vaos}); ys=sorted({0,h}|{v[1] for v in vaos}|{v[1]+v[3] for v in vaos}); x0=-w/2
        for i in range(len(xs)-1):
            j=0
            while j<len(ys)-1:
                a,b=xs[i],xs[i+1]; dentro=lambda y:any(v[0]-1e-6<=a and b<=v[0]+v[2]+1e-6 and v[1]-1e-6<=y<v[1]+v[3]-1e-6 for v in vaos)
                if dentro(ys[j]): j+=1; continue
                k=j+1
                while k<len(ys)-1 and not dentro(ys[k]): k+=1
                s.quad(mat,(x0+b,ys[j],0),(x0+b,ys[k],0),(x0+a,ys[k],0),(x0+a,ys[j],0)); j=k
        aro=aro or 'c_f4f2ec'
        for v in vaos:
            a,b,c,d=x0+v[0],x0+v[0]+v[2],v[1],v[1]+v[3]; e=esp; tipo=v[4] if len(v)>4 else 'j'; mm=moldura or mat
            s.quad(mm,(a,c,0),(a,d,0),(a,d,-e),(a,c,-e)); s.quad(mm,(b,c,-e),(b,d,-e),(b,d,0),(b,c,0)); s.quad(mm,(a,d,0),(b,d,0),(b,d,-e),(a,d,-e)); s.quad(mm,(a,c,-e),(b,c,-e),(b,c,0),(a,c,0))
            q='v_1c2a38' if tipo=='n' else vidro if tipo!='p' else None
            if tipo in('j','n','v','a'):
                s.quad(q if tipo!='a' else 'e_ffd89a',(b,c,-e*.8),(b,d,-e*.8),(a,d,-e*.8),(a,c,-e*.8)); t=.07; z=-e*.62
                for X in(a+t/2,b-t/2): s.ripa(aro,(X,c,z),(t,d-c,.06))
                for Y in(c,d-t): s.ripa(aro,((a+b)/2,Y,z),(b-a,t,.06))
                nv,nh=barras
                for i in range(1,nv+1): s.ripa(aro,(a+(b-a)*i/(nv+1),c,z),(.045,d-c,.05))
                for i in range(1,nh+1): s.ripa(aro,((a+b)/2,c+(d-c)*i/(nh+1)-.02,z),(b-a,.04,.05))
            elif tipo=='p':   # porta
                pm=v[5] if len(v)>5 else 'c_2e5a3a'; s.cx(pm,((a+b)/2,c,-e*.8),(b-a,d-c,.08))
                for sx in(-1,1):
                    for sy,hh in((.12,.32),(.5,.4)): s.cxf(pm,((a+b)/2+sx*(b-a)*.23,c+(d-c)*sy,-e*.8+.05),((b-a)*.34,(d-c)*hh,.05))
                s.esf('m_d8b45a',((a+b)/2+.06,c+1.0,-e*.8+.1),.05,5,3)
            if moldura:
                t=.17; o=.05
                for X in(a-t/2,b+t/2): s.cxf(moldura,(X,c-(0 if tipo=='p' else t),o*.4),(t,d-c+t+(0 if tipo=='p' else t),o*2))
                s.cxf(moldura,((a+b)/2,d,o*.6),(b-a+t*2.5,t*1.15,o*2.6))
                if tipo!='p': s.cxf(moldura,((a+b)/2,c-t,o*.8),(b-a+t*2.4,t*.8,o*3.4))
            if folhas and tipo in('j','n'):   # portadas de madeira abertas
                for sx,X in((-1,a),(1,b)):
                    s.cxf(folhas,(X+sx*(b-a)*.25+sx*(.17 if moldura else .02),c,.06),((b-a)*.46,d-c,.05))
                    for k in range(int((d-c)/.24)): x_=X+sx*(b-a)*.25+sx*(.17 if moldura else .02); y_=c+.08+k*.24; h_=(b-a)*.18; s.quad(folhas,(x_+h_,y_,.12),(x_+h_,y_+.15,.09),(x_-h_,y_+.15,.09),(x_-h_,y_,.12))
    def predio(s,w,h,d,fn,cx=(0,0,0)):
        """4 paredes: fn(lado, largura) -> kwargs de parede(); lado 0 frente (+z), 1 direita (+x), 2 trás, 3 esquerda"""
        for l,(ry,off,L) in enumerate(((0,d/2,w),(90,w/2,d),(180,d/2,w),(270,w/2,d))):
            k=fn(l,L)
            if k is None: continue
            a=math.radians(ry)
            with s.em((cx[0]+math.sin(a)*off,cx[1],cx[2]+math.cos(a)*off),ry): s.parede(w=L,h=h,**k)
    def telhado2(s,mat,w,d,alt,c=(0,0,0),beiral=.35,parede='c_f0ebe0',ry=0,esp=.14):
        """duas águas, cumeeira ao longo de x"""
        with s.em(c,ry):
            a=d/2+beiral; W=w/2+beiral*.7; g=math.hypot(a,alt*a/(d/2)); y0=-beiral*alt/(d/2)
            for sg in(1,-1):
                q=[(W,y0,a),(W,alt,0),(-W,alt,0),(-W,y0,a)]; k=TAM.get(mat[2:].split('@')[0],2.4); uv=[(2*W/k,0),(2*W/k,g/k),(0,g/k),(0,0)]
                with s.em(ry=0 if sg>0 else 180):
                    s.quad(mat,*[(x,y+esp,z) for x,y,z in q],uv=uv); s.quad('c_8a7a68',*[q[3],q[2],q[1],q[0]]); s.quad('c_b89a80',(W,y0,a),(W,y0+esp,a),(-W,y0+esp,a),(-W,y0,a)); s.quad('c_b89a80',(W,y0,a),(W,alt,0),(W,alt+esp,0),(W,y0+esp,a)); s.quad('c_b89a80',(-W,y0+esp,a),(-W,alt+esp,0),(-W,alt,0),(-W,y0,a))
            for sg in(1,-1): t=[(sg*w/2,0,d/2),(sg*w/2,alt,0),(sg*w/2,0,-d/2)]; s.tri(parede,t if np.cross(A(t[1])-A(t[0]),A(t[2])-A(t[0]))[0]*sg>0 else t[::-1])
            s.tubo(mat,[(-W,alt+esp,0),(W,alt+esp,0)],.13,6)
    def telhado4(s,mat,w,d,alt,c=(0,0,0),beiral=.35,ry=0,cum=None):
        with s.em(c,ry):
            W,D=w/2+beiral,d/2+beiral; r=max(0,W-D) if cum is None else cum; k=TAM.get(mat[2:].split('@')[0],2.4)
            for sg in(0,180):
                with s.em(ry=sg):
                    g=math.hypot(D,alt)/k; s.quad(mat,(W,0,D),(r,alt,0),(-r,alt,0),(-W,0,D),uv=[(W*2/k,0),((W+r)/k,g),((W-r)/k,g),(0,0)]); g=math.hypot(W-r,alt)/k; s.tri(mat,[(W,0,-D),(r,alt,0),(W,0,D)],UV=[(2*D/k,0),(D/k,g),(0,0)])
            s.cx('c_b89a80',(0,-.16,0),(2*W,.16,2*D))
            for sx in(1,-1):
                for sz in(1,-1): s.tubo(mat,[(sx*W,0,sz*D),(sx*r,alt,0)],.11,5)
            if r>0: s.tubo(mat,[(-r,alt,0),(r,alt,0)],.12,6)
    def gradeamento(s,mat,w,h=1.0,c=(0,0,0),ry=0,passo=.14):
        with s.em(c,ry):
            s.cx(mat,(0,h-.05,0),(w,.05,.06)); s.cx(mat,(0,.08,0),(w,.04,.04)); n=max(2,int(w/max(passo,.19)))
            for i in range(n+1):   # varões: 2 faces (frente e trás)
                x=-w/2+w*i/n; a,b=x-.016,x+.016; s.quad(mat,(b,.08,.012),(b,h-.04,.012),(a,h-.04,.012),(a,.08,.012)); s.quad(mat,(a,.08,-.012),(a,h-.04,-.012),(b,h-.04,-.012),(b,.08,-.012))
    def varanda(s,c,w,p=.8,ferro='c_23262b',laje='c_d8d2c6',ry=0,h=1.0):
        with s.em(c,ry):
            s.cx(laje,(0,-.14,p/2),(w,.14,p)); s.gradeamento(ferro,w-.06,h,(0,0,p-.05)); s.gradeamento(ferro,p,h,(w/2-.05,0,p/2),90); s.gradeamento(ferro,p,h,(-w/2+.05,0,p/2),90)
            for x in(-w*.35,w*.35): s.prisma(laje,[(0,0),(p*.7,0),(0,-.45)],.14,(x,-.14,0),ry=-90)
    # ----
    def caixa_env(s): V=np.concatenate([np.concatenate(d[0]) for d in s.S.values()]); return V.min(0),V.max(0)
    def ntri(s): return sum(len(x) for d in s.S.values() for x in d[0])//3
    def gravar(s,nome,pre='kr_'):
        vs=[];su=[];b=0
        for m,(V,N,U) in s.S.items():
            V,N,U=np.concatenate(V).astype('f4'),np.concatenate(N).astype('f4'),np.concatenate(U).astype('f4')
            K=np.concatenate([V.round(3),N.round(2),U.round(3)],1).astype('f4')+0.0; _,ix,inv=np.unique(K.view(np.dtype((np.void,K.dtype.itemsize*8))).ravel(),return_index=True,return_inverse=True)
            a=np.zeros(len(ix),dtype=[('f','<f4',8),('c','u1',4)]); a['f'][:,:3]=V[ix];a['f'][:,3:6]=N[ix];a['f'][:,6:]=U[ix];a['c']=255; vs.append(a.tobytes()); q=inv.ravel().reshape(-1,3); q=q[(q[:,0]!=q[:,1])&(q[:,1]!=q[:,2])&(q[:,0]!=q[:,2])]; su.append((m,(q.ravel()+b).astype('<i4'))); b+=len(ix)   # sem triângulos degenerados
        with open(os.path.join(PASTA,pre+nome+'.bytes'),'wb') as f:
            f.write(b'ITM1'+struct.pack('<ii',b,len(su))); [f.write(x) for x in vs]
            for m,i in su: q=m.encode(); f.write(struct.pack('<i',len(q))+q+struct.pack('<i',len(i))+i.tobytes())
        lo,hi=s.caixa_env(); return s.ntri(),[round(float(x),1) for x in hi-lo]
MODELOS={}
def mod(f): MODELOS[f.__name__]=f; return f
def fazer(nomes=None,verb=True):
    for n,f in MODELOS.items():
        if nomes and not any(n.startswith(q) for q in nomes): continue
        m=Mod(sum(map(ord,n))); r=f(m); t,d=m.gravar(n)
        if verb: print(n,t,'tri',d,len(m.S),'mat')
