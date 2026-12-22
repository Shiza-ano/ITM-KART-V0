"""Versões leves (kr_<n>_l) para as peças longe da pista: tira as componentes finas (grades, caixilhos, puxadores)."""
import sys,struct,numpy as np,os; from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
from mapa56 import KR,tris
def leve(n,lim=.17):
    b=open(KR+'kr_'+n+'.bytes','rb').read(); nv,ns=struct.unpack('<ii',b[4:12]); a=np.frombuffer(b,dtype=[('f','<f4',8),('c','u1',4)],count=nv,offset=12); o=12+36*nv; S=[]
    for _ in range(ns): l=struct.unpack('<i',b[o:o+4])[0]; m=b[o+4:o+4+l]; o+=4+l; k=struct.unpack('<i',b[o:o+4])[0]; S.append((m,np.frombuffer(b,'<i4',k,o+4).reshape(-1,3))); o+=4+4*k
    P=a['f'][:,:3]; out=[]; tot=0
    for m,t in S:
        _,w=np.unique(np.round(P,3),axis=0,return_inverse=True); w=w.ravel(); q=w[t]; g=coo_matrix((np.ones(len(q)*2),(np.r_[q[:,0],q[:,1]],np.r_[q[:,1],q[:,2]])),shape=(w.max()+1,)*2); _,c=connected_components(g,False); ct=c[q[:,0]]
        lo=np.full((c.max()+1,3),1e9); hi=-lo; [np.minimum.at(lo,ct,P[t[:,k]]) for k in range(3)]; [np.maximum.at(hi,ct,P[t[:,k]]) for k in range(3)]; e=np.sort(hi-lo,1); ok=(e[:,1]>lim)&(e[:,2]>.35); t=t[ok[ct]]
        if len(t): out.append((m,t)); tot+=len(t)
    u=np.unique(np.concatenate([t.ravel() for _,t in out])); mp=np.zeros(nv,'i4'); mp[u]=np.arange(len(u))
    with open(KR+'kr_'+n+'_l.bytes','wb') as f:
        f.write(b'ITM1'+struct.pack('<ii',len(u),len(out))+a[u].tobytes()); [f.write(struct.pack('<i',len(m))+m+struct.pack('<i',t.size)+mp[t].astype('<i4').tobytes()) for m,t in out]
    print(n,tris(n),'->',tot)
if __name__=='__main__': [leve(n) for n in sys.argv[1:]]
