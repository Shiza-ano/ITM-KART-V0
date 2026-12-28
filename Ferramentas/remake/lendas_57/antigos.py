"""karts que ainda estavam no estilo toon (Dragão e Ninja, e os níveis 1-4 do Trono e do Vulcão) -> formato "vivo" com textura. python3 antigos.py <pasta de saída>"""
import sys,os,struct,numpy as np
from scipy.spatial import cKDTree
H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,H); from tipos import G
P=H+'/../../../Assets/ITM_Jogo/Resources/ITM_Teste/'
PAL=dict(trono='c8102e ffc93c 5a0a14 f0b93a ffc93c',vulcao='3a3a40 ff5a1a 1a1a1e 2b2e36 ff7a1a',dragao='d01a1a ffc93c 6a0a0a f0b93a ff8a1f',ninja='8a3cff c9a0ff 1a1030 1b1c22 b040ff')
COR=dict(preto='1b1c22',metal='c9ced6',banco='2a2c33',luz='fff4d6*',farolin='ff3030*',pneu='26262b',madeira='b8763c',madeira_esc='7a4a26',corda='c9a46a',chapa='9aa1aa',ferrugem='9a5a32',cartao='c8a06a',fita='d9d2bf',ouro='f0b93a',veludo='a0142a',branco='f4f4f2',cobre='d0703a',carbono='26272d',vermelho='c8102e',laranja='ff8a1f',gema='d0182c',chama='ff7a1f*',chama2='ffe14a*',vidro='22324a',lava='ff5a1a*',lava2='ffc040*',rocha='34302e',rocha2='4a423c',osso='efe2c2',inox='b9c2cc',escama='a01414',membrana='ff9a3a',olho_amarelo='ffd21f*')
LISO={1:.78,4:.72,5:.72,6:.75,3:.4,9:.1,10:.1,11:.45,14:.2,16:.45,17:.08,8:.15,23:.6,7:.35}; MET={4:.95,5:.9,16:.6,14:.3}
def conv(k,n,niv,sai):
    b=open(P+n+'.bytes','rb').read(); nv,ns=struct.unpack('<ii',b[4:12]); a=np.frombuffer(b,dtype=[('f','<f4',8),('c','u1',4)],count=nv,offset=12); o=12+36*nv; A=[];I=[];t0=0; nm='corpo det escuro jante neon'.split(); pal=dict(zip(nm,PAL[k].split())); pal['neon']+='*'; pal['laca']=pal['corpo']; falta=set()
    for _ in range(ns):
        l,=struct.unpack('<i',b[o:o+4]); m=b[o+4:o+4+l].decode(); o+=4+l; q,=struct.unpack('<i',b[o:o+4]); J=np.frombuffer(b,'<i4',q,o+4); o+=4+4*q
        if m=='emblema' or not q: continue
        c=pal.get(m,COR.get(m)); 
        if c is None: falta.add(m); c='808080'
        lz=c.endswith('*'); c=c.strip('*'); t=G.get(m,0); t=18 if niv==3 and m in('corpo','det','escuro','vermelho','laranja') else t; t={'trono':{'det':4}}.get(k,{}).get(m,t) if niv!=3 else t; t=11 if t==10 else t
        if m=='gema': t=0
        if k=='dragao' and niv==4 and m=='corpo': t=23
        if m=='membrana': t=7
        u,inv=np.unique(J,return_inverse=True); v=a[u].copy(); rgb=[int(c[i:i+2],16) for i in(0,2,4)]; v['c'][:,:3]=rgb; v['c'][:,3]=255 if lz else 255-8*t; v['f'][:,6]=.8 if lz else .9 if m=='gema' else LISO.get(t,.5); v['f'][:,7]=2 if lz else MET.get(t,0); A.append(v); I.append(inv.ravel()+t0); t0+=len(v)
    A=np.concatenate(A); I=np.concatenate(I).astype('<i4')
    # sombra de contacto barata: escurece os pontos virados para dentro de cantos (o toon não tinha nenhuma)
    Q=A['f'][:,:3]; N=A['f'][:,3:6]; T=cKDTree(Q); d,i=T.query(Q,16,distance_upper_bound=9.); ok=np.isfinite(d)&(d>.3); i=np.where(ok,i,0); D=(Q[i]-Q[:,None])/np.maximum(d,1e-3)[...,None]; D[~ok]=0; oc=np.clip((D*N[:,None]).sum(-1),0,1).sum(1)/np.maximum(ok.sum(1),1); f=1-np.minimum(.32,oc*.9); f[A['f'][:,7]>1.5]=1; A['c'][:,:3]=np.round(A['c'][:,:3]*f[:,None])
    open(sai+'/'+n+'.bytes','wb').write(b'ITM1'+struct.pack('<ii',len(A),1)+A.tobytes()+struct.pack('<i',4)+b'vivo'+struct.pack('<i',len(I))+I.tobytes()); print(n,len(A),'falta cor:',sorted(falta),np.unique((255-A['c'][:,3].astype(int))//8).tolist())
def dragao5(sai):
    """o LENDA do Dragão vem da IA com uma foto pintada: a foto passa para a cor dos pontos (71 mil triângulos chegam) e ganha escamas"""
    import cv2,glob; tx=cv2.cvtColor(cv2.imread(glob.glob(P+'tex_dragao.*g')[0]),cv2.COLOR_BGR2RGB); tx=cv2.GaussianBlur(tx,(0,0),2); h,w=tx.shape[:2]
    b=open(P+'kg_ia_dragao_5.bytes','rb').read(); nv,ns=struct.unpack('<ii',b[4:12]); a=np.frombuffer(b,dtype=[('f','<f4',8),('c','u1',4)],count=nv,offset=12); o=12+36*nv; A=[];I=[];t0=0
    for _ in range(ns):
        l,=struct.unpack('<i',b[o:o+4]); m=b[o+4:o+4+l].decode(); o+=4+l; q,=struct.unpack('<i',b[o:o+4]); J=np.frombuffer(b,'<i4',q,o+4); o+=4+4*q
        if m=='emblema': continue
        if m=='dragao':
            uv=a['f'][J][:,6:]%1; c=tx[np.clip(((1-uv[:,1])*h).astype(int),0,h-1),np.clip((uv[:,0]*w).astype(int),0,w-1)].astype('f4'); f=c.reshape(-1,3,3).mean(1); mx,mi=f.max(1),f.min(1); ouro=(f[:,0]>120)&(f[:,1]>f[:,0]*.55)&(f[:,2]<f[:,1]*.75); esc=(mx<75); br=(mi>150); t=np.where(ouro,4,np.where(br,12,np.where(esc,11,23))).repeat(3); v=a[J].copy(); v['c'][:,:3]=np.clip(c,0,255)
        else: cc={'banco':'2a2c33','det':'ffc93c','preto':'1b1c22','escuro':'6a0a0a'}[m]; v=a[J].copy(); v['c'][:,:3]=[int(cc[i:i+2],16) for i in(0,2,4)]; t=np.full(len(J),G.get(m,0))
        v['c'][:,3]=255-8*t; v['f'][:,6]=[LISO.get(x,.5) for x in t]; v['f'][:,7]=[MET.get(x,0) for x in t]; A.append(v); I.append(np.arange(len(J))+t0); t0+=len(J)
    A=np.concatenate(A); K=np.concatenate([A['f'].round(2),A['c'].astype('f4')],1); _,i1,inv=np.unique(K,axis=0,return_index=True,return_inverse=True); I=inv.ravel()[np.concatenate(I)].astype('<i4'); A=A[i1]
    open(sai+'/kg_ia_dragao_5.bytes','wb').write(b'ITM1'+struct.pack('<ii',len(A),1)+A.tobytes()+struct.pack('<i',4)+b'vivo'+struct.pack('<i',len(I))+I.tobytes()); t=(255-A['c'][:,3].astype(int))//8; print('dragao LENDA',len(A),{int(x):int((t==x).sum()) for x in np.unique(t)})
if __name__=='__main__':
    dragao5(sys.argv[1])
    for k,ns in dict(trono='1234',vulcao='1234',dragao='1234',ninja='12345').items(): [conv(k,f'kg_{k}_{n}',int(n),sys.argv[1]) for n in ns]
