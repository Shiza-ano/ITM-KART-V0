"""Boneco 5.6 em Python: lê os .bytes + as peças antigas que ficam, dobra os ossos e desenha (para ver poses e danças sem Unity)."""
import sys,os,struct,ctypes,numpy as np
AQ=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[AQ,os.path.join(AQ,'../personagens_56')]
import refaz; from refaz import eul
if not os.path.exists('/tmp/ras.so'): os.system(f'gcc -O3 -march=native -ffast-math -shared -fPIC {AQ}/ras.c -o /tmp/ras.so -lm')
lib=ctypes.CDLL('/tmp/ras.so')
PAI=dict(Tronco='raiz',PernaE='raiz',PernaD='raiz',CanelaE='PernaE',CanelaD='PernaD',BracoE='Tronco',BracoD='Tronco',AntebracoE='BracoE',AntebracoD='BracoD',Cabeca='Tronco')
def forma(n,e):
    import cena_formas; V,F,h,sm=cena_formas.forma2(n,e); T=[(f[0],f[i],f[i+1]) for f in F for i in range(1,len(f)-1)]; return np.asarray(V,float),np.array(T),sm
class Boneco:
    def __init__(s,id):
        s.id=id; n,P,G=refaz.le(id); s.G=G; s.oss=[k for k in G]; V=[];N=[];C=[];T=[];I=[];W=[];b=0
        for k in G: PAI.setdefault(k,'Cabeca' if k.startswith('Ole') else 'raiz' if k=='Cauda' else 'Tronco')
        ix={k:i for i,k in enumerate(s.oss)}
        f=refaz.R+f'Assets/ITM_Personagens/Resources/ITM_Pers56/{id}.bytes'; ficam=None; muda={}
        if os.path.exists(f):
            B=open(f,'rb').read(); tot,nf,nm,no,nv=struct.unpack_from('<5i',B,4); o=32; ficam=set(struct.unpack_from(f'<{nf}i',B,o)); o+=4*nf
            for _ in range(nm): a=struct.unpack_from('<i6f',B,o); muda[a[0]]=a[1:]; o+=28
            on=[]
            for _ in range(no): l=struct.unpack_from('<i',B,o)[0]; on.append(B[o+4:o+4+l].decode()); o+=4+l
            a=np.frombuffer(B,np.dtype([('p','<f4',3),('n','i1',4),('c','u1',4),('m','u1',4),('i','u1',4),('w','u1',4)]),nv,o); o+=32*nv; nt=struct.unpack_from('<i',B,o)[0]; t=np.frombuffer(B,'<i4',nt,o+4).reshape(-1,3)
            mp=np.array([ix.get(k,0) for k in on]); V.append(a['p'].astype(float));N.append(a['n'][:,:3]/127.);C.append(a['c'][:,:3]/255.);T.append(t);I.append(mp[a['i']]);W.append(a['w']/np.maximum(1,a['w'].sum(1,keepdims=True)));b=nv
        for k,p in enumerate(P):
            if ficam is not None and k not in ficam or p['f']=='Quad': continue
            Tp=p['T'];S=p['s']
            if k in muda: Rg,Tg=G[p['g']]; Tp=Tg+Rg@np.array(muda[k][:3]); S=np.array(muda[k][3:])
            v,t,sm=forma(p['f'],p['e']); w=(v*S)@p['R'].T+Tp; n_=np.cross(w[t[:,1]]-w[t[:,0]],w[t[:,2]]-w[t[:,0]]); c=w.mean(0); m=((w[t].mean(1)-c)*n_).sum(1)<0; n_[m]*=-1; nn=np.zeros_like(w); [np.add.at(nn,t[:,j],n_) for j in range(3)]; nn/=np.linalg.norm(nn,axis=1,keepdims=True)+1e-9
            V.append(w);N.append(nn);C.append(np.tile(refaz.cor(p['m']),(len(w),1)));T.append(t+b);I.append(np.full((len(w),4),ix[p['g']]));W.append(np.tile([1.,0,0,0],(len(w),1)));b+=len(w)
        s.V,s.N,s.C,s.I,s.W=(np.concatenate(q) for q in(V,N,C,I,W)); s.T=np.concatenate(T).astype('i4'); s.L={}
        for k in s.oss:
            if k!='raiz': Rp,Tp=G[PAI[k]]; s.L[k]=(Rp.T@G[k][0],Rp.T@(G[k][1]-Tp))
    def ossos(s,pose,raiz=(np.eye(3),np.zeros(3))):
        M={'raiz':raiz}
        def f(k):
            if k not in M: Rp,Tp=f(PAI[k]); Rl,Tl=s.L[k]; M[k]=(Rp@Rl@pose.get(k,np.eye(3)),Tp+Rp@Tl)
            return M[k]
        for k in s.oss: f(k)
        return M
    def pele(s,M):
        A=[];
        for k in s.oss: R,T=M[k]; R0,T0=s.G[k]; Q=R@R0.T; A.append((Q,T-Q@T0))
        Q=np.stack([a[0] for a in A]); T=np.stack([a[1] for a in A]); B=(Q[s.I]*s.W[...,None,None]).sum(1); D=(T[s.I]*s.W[...,None]).sum(1); return np.einsum('nij,nj->ni',B,s.V)+D,np.einsum('nij,nj->ni',B,s.N)
def desenha(bon,M,W=300,H=380,yaw=25,dist=4.6,alvo=.86,fov=30,fundo=(52,66,110),chao=(78,92,140)):
    v,n=bon.pele(M); a=np.radians(yaw); R=np.array([[np.cos(a),0,-np.sin(a)],[0,1,0],[np.sin(a),0,np.cos(a)]]); el=np.radians(9); E=np.array([[1,0,0],[0,np.cos(el),-np.sin(el)],[0,np.sin(el),np.cos(el)]]); f=H/2/np.tan(np.radians(fov/2))
    def proj(p): q=(p-np.array([0,alvo,0]))@(E@R).T; z=dist-q[:,2]; return np.stack([W/2-f*q[:,0]/z*-1,H/2-f*q[:,1]/z,z],1).astype('f4')
    im=np.empty((H,W,3),'u1'); im[:]=fundo; hz=int(H*.62); im[hz:]=chao; zb=np.full((H,W),1e9,'f4'); p=lambda x:x.ctypes.data_as(ctypes.c_void_p)
    L=np.array([.45,.75,.5]); L/=np.linalg.norm(L); sh=v-np.outer(np.maximum(0,v[:,1])/L[1],L); sh[:,1]=0; zs=np.full((H,W),1e9,'f4'); ms=np.full((H,W,3),255,'u1'); T=np.ascontiguousarray(bon.T); C=np.ascontiguousarray(bon.C.astype('f4'))
    ps=np.ascontiguousarray(proj(sh)); n0=np.zeros_like(ps); lib.ras(W,H,p(zs),p(ms),len(T),p(T),p(ps),p(n0),p(np.ascontiguousarray(C)),p(L.astype('f4')),0); im[zs<1e8]=(im[zs<1e8]*.66).astype('u1')
    P_=np.ascontiguousarray(proj(v)); n=np.ascontiguousarray((n@(R).T).astype('f4')); L2=np.array([.35,.6,.72]); L2/=np.linalg.norm(L2); lib.ras(W,H,p(zb),p(im),len(T),p(T),p(P_),p(n),p(C),p(L2.astype('f4')),0); return im
