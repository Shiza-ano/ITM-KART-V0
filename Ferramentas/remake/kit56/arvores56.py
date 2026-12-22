"""22/12 (noite): árvores do Augusto -> kit. Cherry Blossom Trees (Jagobo, CC-BY 4.0) e Low poly big old tree (iGauravRajput, CC-BY 4.0).
O tronco é o do modelo (reduzido); a copa usa os sítios dos raminhos do modelo com cartões maiores e uma textura mais cheia (3 a 4 raminhos por cartão),
para passar de 40 000 triângulos para ~1200 (leve _l ~450). python3 arvores56.py"""
import json,struct,colorsys,numpy as np,random,math,os,fast_simplification as fs
from PIL import Image,ImageEnhance
from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
from k56 import Mod,PASTA
U='/mnt/user-data/uploads/'
def glb(f):
    b=open(U+f,'rb').read(); n=struct.unpack('<I',b[12:16])[0]; j=json.loads(b[20:20+n]); bi=b[28+n:]
    def acc(i):
        a=j['accessors'][i]; v=j['bufferViews'][a['bufferView']]; T={5126:'<f4',5125:'<u4',5123:'<u2'}[a['componentType']]; k=dict(SCALAR=1,VEC2=2,VEC3=3,VEC4=4)[a['type']]; o=v.get('byteOffset',0)+a.get('byteOffset',0); st=v.get('byteStride',0)
        if st and st!=k*np.dtype(T).itemsize: return np.array([np.frombuffer(bi,T,k,o+st*q) for q in range(a['count'])])
        return np.frombuffer(bi,T,a['count']*k,o).reshape(-1,k)
    M={}
    def an(i,P):
        nd=j['nodes'][i]; L=np.eye(4)
        if 'matrix' in nd: L=np.array(nd['matrix']).reshape(4,4).T
        else:
            x,y,z,w=nd.get('rotation',(0,0,0,1)); R=np.array([[1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)],[2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)],[2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)]]); L[:3,:3]=R*np.array(nd.get('scale',(1,1,1))); L[:3,3]=nd.get('translation',(0,0,0))
        W=P@L
        if 'mesh' in nd: M.setdefault(nd['mesh'],[]).append(W)
        for c in nd.get('children',[]): an(c,W)
    for r in j['scenes'][0]['nodes']: an(r,np.eye(4))
    O=[]
    for m,Ws in M.items():
        for p in j['meshes'][m]['primitives']:
            for W in Ws: v=acc(p['attributes']['POSITION'])@W[:3,:3].T+W[:3,3]; O.append((m,p['material'],v,acc(p['attributes']['TEXCOORD_0']) if 'TEXCOORD_0' in p['attributes'] else None,acc(p['indices']).reshape(-1,3).astype('i4')))
    im=[]
    for i in j['images']: v=j['bufferViews'][i['bufferView']]; open('/tmp/_i','wb').write(bi[v.get('byteOffset',0):v.get('byteOffset',0)+v['byteLength']]); im.append(Image.open('/tmp/_i').convert('RGBA').copy())
    return O,im
def cheia(im,sem,n,esc,px=512):   # cartão mais cheio: o mesmo raminho várias vezes, rodado
    r=random.Random(sem); C=Image.new('RGBA',(px,px)); a=np.array(im); a[a[...,3]<90]=0; im=Image.fromarray(a); 
    for k in range(n): s=int(px*r.uniform(*esc)); q=im.resize((s,s),Image.LANCZOS).rotate(r.uniform(0,360),Image.BICUBIC,expand=False); an=k*2.4; d=px*.17*math.sqrt(k/n); C.alpha_composite(q,(max(0,int(px/2-s/2+d*math.cos(an))),max(0,int(px/2-s/2+d*math.sin(an)))))
    a=np.array(C).astype(float); y,x=np.mgrid[:px,:px]; a[np.hypot(x-px/2,y-px/2)>px*.49]=0; al=a[...,3:]/255
    med=(a[...,:3]*al).sum((0,1))/al.sum(); a[...,:3]=a[...,:3]*al+med*(1-al); a[...,3]=np.where(a[...,3]>110,255,a[...,3]*.6); return Image.fromarray(a.clip(0,255).astype('u1'))
def pinta(im,h,s,v):   # muda a cor das flores (o castanho dos ramos fica)
    a=np.array(im).astype(float)/255; mx=a[...,:3].max(-1); mn=a[...,:3].min(-1); L=mx; S=(mx-mn)/(mx+1e-6); flor=np.clip((L-.45)/.2,0,1)[...,None]; alvo=np.array(colorsys.hsv_to_rgb(h,s,1)); c=alvo*(L*v)[...,None]*(1-.45*S[...,None]*0)+.0; c=c*(.72+.28*(1-S[...,None])); a[...,:3]=a[...,:3]*(1-flor)+c*flor; return Image.fromarray((a.clip(0,1)*255).astype('u1'))
def arvore(nome,tronco,folhas,alt,casca,tex,ncart,tam,tri=520,sem=1,leve=True):
    """tronco: (v,uv,t); folhas: centros (n,3)"""
    v,uv,t=tronco; lo,hi=v.min(0),np.maximum(v.max(0),folhas.max(0)); s=alt/(hi[1]-lo[1]); b=v[v[:,1]<lo[1]+.03*(hi[1]-lo[1])].mean(0); o=np.array([b[0],lo[1],b[2]]); v=(v-o)*s*[1,1,-1]; F=(folhas-o)*s*[1,1,-1]; t=t[:,::-1]
    for suf,nt,nc,e in(('',tri,ncart,1),)+((('_l',int(tri*.4),int(ncart*.36),1.55),) if leve else ()):
        r=np.random.default_rng(sem); m=Mod(sem); u,iv=np.unique(np.round(v,4),axis=0,return_inverse=True); f=iv.ravel()[t]; f=f[(f[:,0]!=f[:,1])&(f[:,1]!=f[:,2])&(f[:,0]!=f[:,2])]
        F=F[F[:,1]>.24*alt] if nome.startswith('av_velha') else F
        if nome.startswith('av_velha'):
            v2,f2=fs.simplify(u.astype('f4'),f.astype('i4'),max(0,1-nt/len(f)),agg=5); n=np.cross(v2[f2[:,1]]-v2[f2[:,0]],v2[f2[:,2]]-v2[f2[:,0]]); N=np.zeros_like(v2); [np.add.at(N,f2[:,k],n) for k in range(3)]; N/=np.linalg.norm(N,axis=1,keepdims=True)+1e-9
            T=v2[f2]; ang=np.arctan2(T[...,2],T[...,0]); ang=np.where(np.abs(ang-ang[:,:1])>np.pi,ang-np.sign(ang-ang[:,:1])*2*np.pi,ang); m.tri(casca,T,N[f2],np.stack([ang/np.pi*1.5,T[...,1]*.45],-1))
        else:   # tronco limpo: um pé torto que se abre em 6 pernadas até às copas (o do modelo são milhares de tubinhos)
            F=F*[1,.86,1]+[0,.14*alt,0]; Q=F[r.permutation(len(F))[:900]]; K=Q[:6].copy()
            for _ in range(8): l=np.argmin(((Q[:,None]-K[None])**2).sum(-1),1); K=np.array([Q[l==q].mean(0) if (l==q).any() else K[q] for q in range(6)])
            g=np.array([.25,.36*alt,.12]); lado=6 if not suf else 4; m.tubo(casca,[(0,-.4,0),(.08,.12*alt,-.05),(.0,.24*alt,.06),tuple(g)],.3,lado,raios=[.42,.30,.25,.22])
            for q in range(6): c=K[q]; m.tubo(casca,[tuple(g-[0,.3,0]),tuple(g*.55+c*.45+[0,-.25,0]),tuple(c)],.12,lado-1 if lado>4 else 3,raios=[.17,.11,.04])
        # escolhe sítios bem repartidos (o mais longe dos já escolhidos)
        P=F[r.permutation(len(F))[:3000]]; d=np.full(len(P),1e9); i=int(np.argmax(P[:,1])); S=[]
        for _ in range(min(nc,len(P))): S.append(i); d=np.minimum(d,np.linalg.norm(P-P[i],axis=1)); i=int(np.argmax(d))
        P=P[S]; ce=P.mean(0); ce[1]-=.12*np.ptp(P[:,1])
        for p in P:
            w=p-ce; w/=np.linalg.norm(w)+1e-9; nn=w+r.normal(0,.45,3); nn/=np.linalg.norm(nn); a=np.cross(nn,[0,1,.01]); a/=np.linalg.norm(a)+1e-9; b=np.cross(nn,a); g=r.uniform(0,6.28); a,b=a*math.cos(g)+b*math.sin(g),b*math.cos(g)-a*math.sin(g); h=tam*e*r.uniform(.8,1.2)/2
            q=[p-a*h-b*h,p+a*h-b*h,p+a*h+b*h,p-a*h+b*h]; Nn=np.array([(w*.8+[0,.45,0])]*3); uvq=[(0,0),(1,0),(1,1),(0,1)]
            m.tri(tex,np.array([[q[0],q[1],q[2]],[q[0],q[2],q[3]]]),np.array([Nn,Nn]),np.array([[uvq[0],uvq[1],uvq[2]],[uvq[0],uvq[2],uvq[3]]]))
        print(nome+suf,m.gravar(nome+suf))
def centros(v,t):
    u,iv=np.unique(np.round(v,3),axis=0,return_inverse=True); q=iv.ravel()[t]; g=coo_matrix((np.ones(len(q)*2),(np.r_[q[:,0],q[:,1]],np.r_[q[:,1],q[:,2]])),shape=(len(u),)*2); k,c=connected_components(g,False); n=np.bincount(c,minlength=k); return np.stack([np.bincount(c,u[:,i],k)/n for i in range(3)],1)
if __name__=='__main__':
    O,im=glb('76cd58ce-cherry_blossom_trees.glb'); sv=lambda i,n,px=512:(i.thumbnail((px,px)),i.save(PASTA+'/kr_'+n+'.png'))
    b=im[0].convert('RGB').resize((256,256),Image.LANCZOS); b=ImageEnhance.Brightness(b).enhance(1.15); b.save(PASTA+'/kr_t_av_casca.png'); f=cheia(im[3],4,7,(.62,.8)); sv(f.copy(),'ta_av_cerejeira'); sv(pinta(f,.135,.86,1.08),'ta_av_ipe_am'); sv(pinta(f,.86,.34,1.04),'ta_av_ipe_rx'); sv(pinta(f,.0,.03,1.12),'ta_av_ipe_br')
    arv=[(0,(1,)),(2,(3,4)),(5,(6,))]; A=[]
    for tr,fo in arv: v,uv,t=[(x[2],x[3],x[4]) for x in O if x[0]==tr][0]; A.append(((v,uv,t),np.concatenate([centros(x[2],x[4]) for x in O if x[0] in fo])))
    for k,(tr,F) in enumerate(A):
        arvore(f'av_cerejeira{k}',tr,F,7.5+k%2,'t_av_casca','ta_av_cerejeira',210,2.0,560,k+1)
        arvore(f'av_ipe_am{k}',tr,F,9+k%2,'t_av_casca','ta_av_ipe_am',210,2.3,520,k+11); arvore(f'av_ipe_rx{k}',tr,F,9.5-k%2,'t_av_casca','ta_av_ipe_rx',210,2.3,520,k+21)
    arvore('av_ipe_br0',A[1][0],A[1][1],9,'t_av_casca','ta_av_ipe_br',210,2.3,520,31)
    O,im=glb('9b0bb82b-low_poly_big_old_tree_3d_model_free.glb'); q=im[0]; g=cheia(q,9,6,(.55,.72)); sv(g.copy(),'ta_av_outono'); a=np.array(g).astype(float); L=a[...,:3].max(-1,keepdims=True)/255; verde=lambda c:Image.fromarray(np.concatenate([np.where(L>.35,np.array(c)*(.35+.75*L),a[...,:3]),a[...,3:]],-1).clip(0,255).astype('u1')); sv(verde((104,152,54)),'ta_av_verde'); sv(verde((188,160,52)),'ta_av_dourado')
    b=im[1].convert('RGB').resize((256,256),Image.LANCZOS); b.save(PASTA+'/kr_t_av_casca2.png'); tr=[(x[2],x[3],x[4]) for x in O if x[1]==1][0]; F=np.array([x[2].mean(0) for x in O if x[1]==0]); d=np.linalg.norm(F-np.median(F,0),axis=1); F=F[d<np.percentile(d,99)*1.3]
    for n,tx,h in(('av_velha_outono','ta_av_outono',10),('av_velha_verde','ta_av_verde',10.5),('av_velha_dourada','ta_av_dourado',9)): arvore(n,tr,F,h,'t_av_casca2',tx,230,2.4,760,5)
