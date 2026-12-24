"""Corre depois do faz.py: tira os pormenores das traseiras dos prédios (ninguém os vê), poupa a oliveira e refaz as versões leves (_l)."""
import struct,glob,os,sys,numpy as np; from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components; import fast_simplification as fs
from mapa56 import KR,tris
def le(n):
    b=open(KR+'kr_'+n+'.bytes','rb').read(); nv,ns=struct.unpack('<ii',b[4:12]); a=np.frombuffer(b,dtype=[('f','<f4',8),('c','u1',4)],count=nv,offset=12); o=12+36*nv; S=[]
    for _ in range(ns): l=struct.unpack('<i',b[o:o+4])[0]; m=b[o+4:o+4+l]; o+=4+l; k=struct.unpack('<i',b[o:o+4])[0]; S.append((m,np.frombuffer(b,'<i4',k,o+4).reshape(-1,3))); o+=4+4*k
    return a,S
def grava(n,a,S):
    S=[(m,t) for m,t in S if len(t)]; u=np.unique(np.concatenate([t.ravel() for _,t in S])); mp=np.zeros(len(a),'i4'); mp[u]=np.arange(len(u))
    with open(KR+'kr_'+n+'.bytes','wb') as f:
        f.write(b'ITM1'+struct.pack('<ii',len(u),len(S))+a[u].tobytes()); [f.write(struct.pack('<i',len(m))+m+struct.pack('<i',t.size)+mp[t].astype('<i4').tobytes()) for m,t in S]
def comp(P,t):
    _,w=np.unique(np.round(P,3),axis=0,return_inverse=True); q=w.ravel()[t]; g=coo_matrix((np.ones(len(q)*2),(np.r_[q[:,0],q[:,1]],np.r_[q[:,1],q[:,2]])),shape=(q.max()+1,)*2); c=connected_components(g,False)[1][q[:,0]]; k=c.max()+1
    lo=np.full((k,3),1e9); hi=-lo; [np.minimum.at(lo,c,P[t[:,j]]) for j in range(3)]; [np.maximum.at(hi,c,P[t[:,j]]) for j in range(3)]; return c,lo,hi
def predio(n):
    a,S=le(n); P=a['f'][:,:3]; ti=P[S[int(np.argmax([len(t) for _,t in S]))][1].ravel()]; z0=np.percentile(P[:,2],1); T0=sum(len(t) for _,t in S); O=[]
    for m,t in S:
        c,lo,hi=comp(P,t); e=np.sort(hi-lo,1); mau=(hi[:,2]<z0+.75)&(e[:,1]<.6)&(m[:1]!=b'v'); O.append((m,t[~mau[c]]))
    grava(n,a,O); T1=sum(len(t) for _,t in O); L=[]
    for m,t in O:
        if not len(t): continue
        c,lo,hi=comp(P,t); e=np.sort(hi-lo,1); ok=(e[:,1]>.3)&(e[:,2]>.5); L.append((m,t[ok[c]]))
    if os.path.exists(KR+'kr_'+n+'_l.bytes'): grava(n+'_l',a,L)
    print(n,T0,'->',T1,'leve',sum(len(t) for _,t in L))
def oliveira():
    a,S=le('g_oliveira'); O=[]; a=a.copy(); r=np.random.RandomState(1); novos=[]
    for m,t in S:
        if len(t)<1000: O.append((m,t)); continue
        P=a['f'][:,:3]; c,lo,hi=comp(P,t)
        if m.startswith(b'ta_'):
            fica=r.rand(c.max()+1)<.38; t=t[fica[c]]; cc=c[fica[c]]; ce=(lo+hi)/2; vis=np.unique(t); dono=np.zeros(len(a),'i4'); dono[t.ravel()]=np.repeat(cc,3); a['f'][vis,:3]=ce[dono[vis]]+(P[vis]-ce[dono[vis]])*1.5; O.append((m,t))
        else:
            u,iv=np.unique(t,return_inverse=True); v2,f2,col=fs.simplify(a['f'][u,:3],iv.reshape(-1,3).astype('i4'),.72,return_collapses=True); from scipy.spatial import cKDTree; q=cKDTree(a['f'][u,:3]).query(v2)[1]; b=a[u][q].copy(); b['f'][:,:3]=v2; novos.append((m,b,f2))
    for m,b,f2 in novos: O.append((m,f2+len(a))); a=np.concatenate([a,b])
    grava('g_oliveira',a,O); print('oliveira',tris('g_oliveira'))
if __name__=='__main__':
    q=tuple(sys.argv[1:])
    for f in sorted(glob.glob(KR+'kr_*.bytes')):
        n=os.path.basename(f)[3:-6]
        if q and not n.startswith(q): continue
        if n.startswith(('sp_predio','mc_belle','mc_torre','pt_casa','lb_loja','lp_cabana')) and not n.endswith('_l'): predio(n)
    if tris('g_oliveira')>12000: oliveira()
