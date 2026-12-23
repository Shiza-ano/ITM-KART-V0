"""Nuvens a sério para os céus: lê os VDB (Cumulonimbus_Field) e desenha o panorama do campo visto de dentro. Usado por ceus.py.
Os .vdb não estão no repositório (são ficheiros do Augusto): pasta em NUVENS_VDB (por omissão /tmp/v)."""
import sys,os,glob,ctypes,numpy as np
AQ=os.path.dirname(os.path.abspath(__file__)); PASTA=os.environ.get('NUVENS_VDB','/tmp/v'); _c={}
def campo(n,f):
    import bpy; sys.path.extend(glob.glob('/usr/local/lib/python3*/dist-packages/bpy/*/python/lib/python3*/site-packages')+glob.glob(os.path.dirname(bpy.__file__)+'/*/python/lib/python3*/site-packages'))
    import openvdb as v
    p=glob.glob(f'{PASTA}/Cumulonimbus_Field_{n}/f{f}/*.vdb')[0]; d=v.read(p,'density'); a,b=d.evalActiveVoxelBoundingBox(); A=np.zeros(np.array(b)-a+3,'f4'); d.copyToArray(A,ijk=tuple(np.array(a)-1)); return np.ascontiguousarray(A)
def lib():
    if not os.path.exists('/tmp/nuvens.so'): os.system(f'gcc -O3 -march=native -ffast-math -fopenmp -shared -fPIC {AQ}/nuvens_vdb.c -o /tmp/nuvens.so -lm')
    return ctypes.CDLL('/tmp/nuvens.so')
_luz=None
def prepara_escolha(n,f):
    global _luz
    if (n,f) not in _c: _c.clear(); _c[(n,f)]=campo(n,f); _luz=None
def panorama(n,f,sol,W=2048,H=1024,pos=(.5,.5),altura=-26,sig=1.6,maxd=900,leve=False,seed=1):
    """devolve (sol, ceu, alfa, distancia) HxWx4; leve=True só mede a cobertura (sem luz)."""
    global _luz
    prepara_escolha(n,f); G=_c[(n,f)]; L=lib(); P=lambda x:x.ctypes.data_as(ctypes.c_void_p); sr=np.array(sol,'f4'); F=ctypes.c_float; k=0. if leve else sig
    if _luz!=(k,tuple(sr)): L.prepara(P(G),*G.shape,P(sr),F(k)); _luz=(k,tuple(sr))
    o=np.zeros((H,W,4),'f4'); cam=np.array([G.shape[0]*pos[0],altura,G.shape[2]*pos[1]],'f4'); j=np.random.RandomState(seed).rand(4096).astype('f4')
    L.pano(P(o),W,H,P(cam),P(sr),F(5. if leve else sig),F(maxd),P(j)); return o
