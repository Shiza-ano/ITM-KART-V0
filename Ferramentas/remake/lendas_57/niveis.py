"""dá textura aos karts SEM mexer na forma: refaz cada kart com o exporta_k (só para saber o material de cada ponto) e passa o tipo para os .bytes que já estão no jogo.
python3 niveis.py <pasta de saída> kart...   (níveis 1-4 de todos; o 5 e as rodas dos que não estão no 57)"""
import sys,os,glob; SAI=sys.argv[1]; KS=sys.argv[2:]; sys.argv=['x']; H=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[H,H+'/../lendas_56']
import exporta_k as E; from exporta_k import *; from tipos import tipo; from scipy.spatial import cKDTree
JOGO=E.PASTA; TMP='/tmp/exp/%d/'%os.getpid(); os.makedirs(TMP,exist_ok=True); os.makedirs(SAI,exist_ok=True); E.PASTA=TMP; E.ANT14=set(); NOVE57='colegio trono treno motaneve vulcao fusca diligencia jdm nave coroa'.split(); KK=['']
tira0=E.tira; TP=[]; REG={}
def tira2(o,tinta,muda=None,alvo=None):
    r=tira0(o,tinta,muda,alvo)
    if r is None: return None
    me=o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); me.calc_loop_triangles(); mi=np.empty(len(me.loop_triangles),'i4'); me.loop_triangles.foreach_get('material_index',mi); t=np.array([tipo(KK[0],q.material.name,muda.__name__ if muda else '') for q in o.material_slots] or [0])[mi].repeat(3); r=tuple(r); TIP[id(r)]=t; VIVOS.append(r); return r
TIP={}; VIVOS=[]
def grava2(nome,Q,desl=(0,0,0)):
    Q=[q for q in Q if q]; REG[nome]=(np.concatenate([q[0] for q in Q])-np.array(desl),np.concatenate([q[2] for q in Q]),np.concatenate([q[3] for q in Q]),np.concatenate([TIP[id(q)] for q in Q])); return 0
E.tira=tira2; E.grava=grava2
def le(n):
    b=open(JOGO+'/'+n+'.bytes','rb').read(); nv,ns=struct.unpack('<ii',b[4:12]); a=np.frombuffer(b,dtype=[('f','<f4',8),('c','u1',4)],count=nv,offset=12).copy(); o=12+36*nv; S=[]
    for _ in range(ns): l,=struct.unpack('<i',b[o:o+4]); m=b[o+4:o+4+l].decode(); o+=4+l; k,=struct.unpack('<i',b[o:o+4]); S.append((m,np.frombuffer(b,'<i4',k,o+4).copy())); o+=4+4*k
    return a,S
def escreve(n,a,S):
    b=b'ITM1'+struct.pack('<ii',len(a),len(S))+a.tobytes()
    for m,I in S: mb=m.encode(); b+=struct.pack('<i',len(mb))+mb+struct.pack('<i',len(I))+I.astype('<i4').tobytes()
    open(SAI+'/'+n+'.bytes','wb').write(b)
def marca_tipos(n,V_,C_,U,T_,raio=0):
    a,S=le(n); ch=lambda p,c,u:np.concatenate([p,c*6,u*8],1); d,i=cKDTree(ch(V_,C_,U)).query(ch(a['f'][:,:3],a['c'][:,:3]/255.,a['f'][:,6:]),workers=2); t=T_[i].copy(); lz=a['f'][:,7]>1.5; t[lz]=0
    novos=[a]; tt=[t]; nv=len(a); R=[]
    for m,I in S:
        if m!='vivo': R.append((m,I)); continue
        Q=I.reshape(-1,3).copy(); q=t[Q]; mau=(q[:,0]!=q[:,1])|(q[:,1]!=q[:,2]); W=Q[mau]
        if len(W): x=q[mau]; mj=np.where(x[:,1]==x[:,2],x[:,1],x[:,0]); novos.append(a[W.ravel()]); tt.append(mj.repeat(3)); Q[mau]=np.arange(len(W)*3).reshape(-1,3)+nv; nv+=len(W)*3
        R.append((m,Q.ravel()))
    a=np.concatenate(novos); t=np.concatenate(tt)
    if raio: a['f'][t==10,6]=raio/64
    else: t=np.where(t==10,11,t)
    a['c'][:,3]=255-8*t; escreve(n,a,R); print('  ',n,len(a),'v  longe',round(float(np.percentile(d,50)),2),round(float(np.percentile(d,95)),1),'tipos',np.unique(t).tolist(),flush=True)
for k in KS:
    KK[0]=k; REG.clear(); TIP.clear(); VIVOS.clear(); print(k,flush=True)
    try: E.faz(k)
    except Exception: import traceback; traceback.print_exc(); print('FALHOU',k); continue
    for n,v in list(REG.items()):
        if k in NOVE57 and('_5' in n[-3:] or n.startswith('roda')): continue
        if not os.path.exists(JOGO+'/'+n+'.bytes') or le(n)[1][0][0]!='vivo': continue
        marca_tipos(n,*v,raio=(RF[2] if n.endswith('_f') else RT[2]) if n.startswith('roda') else 0)
