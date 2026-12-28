"""LENDAS 5.8: as 5.7 com o TIPO DE MATERIAL no alfa da cor de cada vértice (255 - 8 x tipo; ver ITM_Vivo.shader). python3 exporta58.py kart...
Aprovados com textura pelo Augusto (28/12): colegio trono jdm diligencia"""
import sys; AR=sys.argv[1:]; sys.argv=['x']
import exporta57 as X; from exporta57 import *
tira0=X.tira; K=['']
GER=dict(corpo=1,det=1,escuro=1,branco=1,vermelho=1,azul=1,rosa=1,turquesa=1,laranja=1,alface=1,preto_brilho=1,ouro=4,cromo=5,jante=5,aco=5,metal=5,travao=5,cobre=5,carbono=6,couro=7,cabedal=7,banco=8,veludo=9,pneu=10,preto=11,fenda=11,palha=13,corda=13,madeira=3,madeira_esc=3,tortilha=3,pelo=15,louca=12)
ESP=dict(jdm=dict(corpo=2,preto_brilho=6),colegio=dict(preto_brilho=6),trono=dict(det=4,branco=15,carbono=11),diligencia=dict(corpo=3,escuro=3,det=4,branco=12,carbono=14))
def tipo(n): n=n.split('.')[0]; return ESP.get(K[0],{}).get(n,GER.get(n,3 if n.startswith('madeira') else 0))
def tira58(o,tinta,muda=None,alvo=None):
    r=tira0(o,tinta,muda,alvo)
    if r is None: return None
    V_,N,C_,U=r; me=o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); me.calc_loop_triangles(); mi=np.empty(len(me.loop_triangles),'i4'); me.loop_triangles.foreach_get('material_index',mi); assert len(mi)*3==len(V_); tp=np.array([tipo(q.material.name) for q in o.material_slots] or [0])[mi].repeat(3)
    if RAIO[0]: tp=np.where(tp==15,0,tp); U=U.copy(); U[tp==10,0]=RAIO[0]/64
    else: tp=np.where(tp==10,11,tp)
    return V_,N,np.concatenate([C_,1-tp[:,None]*8/255],1),U
RAIO=[0]; X.tira=tira58
def junta(Q,nt=0,desl=(0,0,0)):
    V_,N,C_,U=(np.concatenate([q[i] for q in Q]) for i in range(4)); V_=V_-np.array(desl); K_=np.concatenate([V_.round(2),N.round(2),C_[:,:3].round(2),C_[:,3:].round(3),U.round(3)],1).astype('f4')+0.; _,i1,inv=np.unique(K_.view(np.dtype((np.void,K_.dtype.itemsize*K_.shape[1]))).ravel(),return_index=True,return_inverse=True)
    a=np.zeros(len(i1),dtype=[('f','<f4',8),('c','u1',4)]); a['f'][:,:3]=V_[i1]; a['f'][:,3:6]=N[i1]; a['f'][:,6:]=U[i1]; a['c'][:]=np.round(C_[i1]*255); I=inv.ravel().reshape(-1,3); I=I[(I[:,0]!=I[:,1])&(I[:,1]!=I[:,2])&(I[:,0]!=I[:,2])]; return a,(I.ravel()+nt).astype('<i4')
def grava2(nome,G,desl=(0,0,0)):
    A=b'';nt=0;subs=b'';k=0
    for m,Q in G:
        Q=[q for q in Q if q]
        if not Q: continue
        a,I=junta(Q,nt,desl); A+=a.tobytes(); nt+=len(a); mb=m.encode(); subs+=struct.pack('<i',len(mb))+mb+struct.pack('<i',len(I))+I.tobytes(); k+=1; print('  ',nome,m,len(I)//3,'t',nt,'v tipos',np.unique((255-a['c'][:,3].astype(int))//8).tolist())
    open(os.path.join(PASTA,nome+'.bytes'),'wb').write(b'ITM1'+struct.pack('<ii',nt,k)+A+subs)
X.grava2=grava2; E.grava=lambda nome,Q,desl=(0,0,0):grava2(nome,[('vivo',Q)],desl)
if __name__=='__main__':
    for k in AR:
        K[0]=k; print(k,flush=True); f0=X.corta
        def corta(O,lim,livre=90):   # as rodas são a única chamada com 3000: é aí que se sabe o raio
            return f0(O,lim,livre)
        X.corta=corta; src=E.grava
        # o raio de cada roda tem de estar certo quando a tira() corre
        zz=X.RF[2],X.RT[2]
        def t2(o,tinta,muda=None,alvo=None):
            RAIO[0]=0
            if o.get('tag','')=='rodas': q=pts(o); RAIO[0]=zz[0] if (q.min(0)+q.max(0))[1]>0 else zz[1]
            return tira58(o,tinta,muda,alvo)
        X.tira=t2; X.faz57(k)
