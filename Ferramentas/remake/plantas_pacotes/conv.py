# converte as malhas dos pacotes da Asset Store (só para o PC do Augusto; NÃO vão para o GitHub: licença) para ITM1
import re,struct,os,sys,numpy as np
from PIL import Image
Image.MAX_IMAGE_PIXELS=None
L=dict((l.split(' ',1)[0],l.strip().split(' ',1)[1]) for l in open('guids.txt')); G={p:g for g,p in L.items()}
OUT='out/'; os.makedirs(OUT,exist_ok=True)
def path(p): g=G[p]; return 'a/'+g+os.path.splitext(p)[1]
def grava(nome,V,N,U,subs):
    lo,hi=V.min(0),V.max(0); V=V-np.array([(lo[0]+hi[0])/2,lo[1],(lo[2]+hi[2])/2],np.float32)
    n=len(V); a=np.zeros(n,np.dtype([('p','<f4',3),('n','<f4',3),('u','<f4',2),('c','u1',4)])); a['p']=V;a['n']=N;a['u']=U;a['c']=255
    b=b'ITM1'+struct.pack('<ii',n,len(subs))+a.tobytes()
    for k,t in subs: k=k.encode(); t=np.asarray(t,'<i4'); b+=struct.pack('<i',len(k))+k+struct.pack('<i',len(t))+t.tobytes()
    open(OUT+'kr_'+nome+'.bytes','wb').write(b); print(nome,n,[(k,len(t)//3) for k,t in subs],(hi-lo).round(1))
def compacta(V,N,U,subs):
    us=np.unique(np.concatenate([np.asarray(t) for _,t in subs])); m=np.full(len(V),-1); m[us]=np.arange(len(us))
    return V[us],N[us],U[us],[(k,m[np.asarray(t)]) for k,t in subs]
def tex(nome,im,sz,alfa):
    im=im.convert('RGBA'); 
    if max(im.size)>sz: im=im.resize((im.width*sz//max(im.size),im.height*sz//max(im.size)),Image.LANCZOS)
    a=np.array(im)
    if alfa: # sangra a cor das folhas para as zonas transparentes (sem contorno branco/preto)
        import cv2; op=a[...,3]>100; k=np.ones((3,3),np.uint8); c=a[...,:3].copy(); c[~op]=0; o=op.copy()
        for _ in range(12):
            s=cv2.blur((c*o[...,None]).astype(np.float32),(3,3)); w=cv2.blur(o.astype(np.float32),(3,3)); novo=(~o)&(w>0)
            c[novo]=(s[novo]/w[novo][:,None]).clip(0,255); o|=novo
        media=a[op][:,:3].mean(0); c[~o]=media; a[...,:3]=c
    else: a[...,3]=255
    Image.fromarray(a).save(OUT+'kr_'+nome+'.png')
def yaml(p):
    s=open(path(p),encoding='latin1').read(); vc=int(re.search(r'm_VertexCount: (\d+)',s)[1]); d=np.frombuffer(bytes.fromhex(re.search(r'_typelessdata: ([0-9a-f]+)',s)[1]),np.uint8).reshape(vc,-1)
    f=lambda o,n:np.frombuffer(d[:,o:o+4*n].tobytes(),'<f4').reshape(vc,n).copy()
    I=np.frombuffer(bytes.fromhex(re.search(r'm_IndexBuffer: ([0-9a-f]+)',s)[1]),'<u2').astype(int)
    sb=list(zip(map(int,re.findall(r'firstByte: (\d+)',s)),map(int,re.findall(r'indexCount: (\d+)',s))))
    return f(0,3),f(12,3),f(56,2),[I[a//2:a//2+c] for a,c in sb]
def unity(p):
    import UnityPy
    from UnityPy.helpers.MeshHelper import MeshHandler
    r=[]
    for o in UnityPy.load(path(p)).objects:
        if o.type.name=='Mesh':
            m=o.read(); h=MeshHandler(m); h.process(); I=np.array(h.m_IndexBuffer)
            sb=[I[(x.firstByte//2):(x.firstByte//2)+x.indexCount] for x in m.m_SubMeshes]
            r.append((np.array(h.m_Vertices,np.float32)[:,:3],np.array(h.m_Normals,np.float32)[:,:3],np.array(h.m_UV0,np.float32)[:,:2],sb,m.m_Name))
    return r
