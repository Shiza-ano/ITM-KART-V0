"""Personagens 5.6 -> jogo: python3 exporta.py [ids]   (lê /home/claude/chars/<id>.pkl, feito pelo refaz.py)
Grava Assets/ITM_Personagens/Resources/ITM_Pers56/<id>.bytes: UMA malha com pele (até 4 ossos), cor por vértice + lista das peças antigas que ficam."""
import sys,os,re,math,pickle,struct,numpy as np, fast_simplification as fs
from scipy.spatial import cKDTree
AQ=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[AQ,os.path.join(AQ,'../kit56')]
import refaz,deuses56; from refaz import ss,sdf,PEsap,MAO; from k56 import Mod,R as Rot
OUT=os.path.join(AQ,'../../../Assets/ITM_Personagens/Resources/ITM_Pers56/'); os.makedirs(OUT,exist_ok=True)
#        liso metal emi
MATS=dict(pele=(.42,0,0),luz=(.8,0,1),liso=(.68,0,0),cabelo=(.45,0,0),tecido=(.16,0,0),borracha=(.35,0,0),couro=(.48,0,0),metal=(.74,.9,0),ganga=(.14,0,0),pelo=(.3,0,0),ecra=(.9,0,.7))
CAB={3,4,46}; ANTIGO={11,50,51,12,19}; PNOVA={12,19};   # PNOVA: tronco e braços antigos, pernas novas
PERNAS=('Calca','Anca','Perna_','Sola','Sapato','Atacador'); CABVELHO={30,32,79}; NADA={21,66,67,14,55,56}; ARM={2,6}
TOTAL=15000
def suave(v,t):
    n=np.cross(v[t[:,1]]-v[t[:,0]],v[t[:,2]]-v[t[:,0]]); N=np.zeros_like(v); [np.add.at(N,t[:,k],n) for k in range(3)]; return N/(np.linalg.norm(N,axis=1,keepdims=True)+1e-9)
def dentro(p,m): return None
def pesos(nm,v,d,G,crit):
    """lista de (osso, peso[n])"""
    n=len(v); y=v[:,1]; x=v[:,0]; H=d['humano']; um=np.ones(n)
    if nm.startswith('Cabelo'): return {'Cabeca':um}
    if not H:   # criaturas: o osso das peças originais mais próximas
        W={}
        for g in {p['g'] for p in crit}: W[g]=np.exp(-np.maximum(0,np.min([sdf(p,v.astype('f4')) for p in crit if p['g']==g],0)+.02)/.022)
        S=sum(W.values())+1e-9; return {g:w/S for g,w in W.items()}
    s='E' if x.mean()<0 else 'D'
    if nm in('Sola','Sapato','Atacador'): return {'Canela'+s:um}
    if nm=='Calca' or nm=='Anca' or nm.startswith('Perna_') or nm=='Saia':
        hy=G['PernaE'][1][1]; ky=G['CanelaE'][1][1]; dr=np.where(y<.44,(x>0)*1.,ss(-.035,.035,x)); l=ss(hy+.07,hy-.09,y); k=ss(ky+.055,ky-.055,y)
        if nm=='Saia': l=l*.55; k=k*0
        return {'raiz':1-l,'PernaE':l*(1-dr)*(1-k),'PernaD':l*dr*(1-k),'CanelaE':l*(1-dr)*k,'CanelaD':l*dr*k}
    if nm in('Mao','Manga','Antebraco','Braco'):
        a=G['Braco'+s][1]; b=G['Antebraco'+s][1]; e=b-a; t=((v-a)@e)/(e@e); f=ss(.80,1.20,t); u=ss(-.28,.12,t); return {'Tronco':1-u,'Braco'+s:u*(1-f),'Antebraco'+s:u*f}
    ty=G['Tronco'][1][1] if 'Tronco' in G else .6; w=ss(ty-.09,ty+.05,y); return {'Tronco':w,'raiz':1-w}
def armadura(id):
    """placas de armadura a sério (cada uma presa ao seu osso): ombreiras em camadas, peitoral em V, manoplas, coxotes, joelheiras e grevas"""
    L=[]; az,am,cz,lu=('c_223058','c_f2b41e','c_8a92a4','e_4ae0ff') if id==2 else ('c_f0f3f8','c_f2b41e','c_2a3a6a','e_ff5ac8')
    def pl(g,f): m=Mod(7); f(m); L.append((g,m))
    placa=lambda m,c,p,t,b=.02,**k: m.cx(c,p,t,b=b,**k)
    if id==2:
        for s,n in((-1,'E'),(1,'D')):
            def omb(m,s=s):
                for k,(e,c) in enumerate(((1,am),(.86,az),(.72,am))): m.prisma(c,[(-.15*e,-.03),(-.13*e,.055),(-.04*e,.10),(.10*e,.075),(.15*e,-.01),(.12*e,-.055)],.30-.03*k,(s*(.335+k*.012),.965-k*.062,0),ry=0 if s>0 else 180)
                m.cx(lu,(s*.36,1.045,0),(.05,.012,.16),rz=-20*s)
            def man(m,s=s): 
                with m.em((s*.358,.665,0),rz=12*s): m.torno(am,[(.085,-.075),(.108,-.05),(.118,.045),(.098,.062)],n=8,liso=False); m.torno(az,[(.12,-.02),(.12,.012)],n=8,liso=False); m.cx(cz,(s*.112,-.05,0),(.03,.10,.09),b=.012); m.cx(lu,(s*.13,-.02,0),(.012,.05,.03))
            def cox(m,s=s): m.torno(az,[(.105,.345),(.122,.37),(.128,.47),(.110,.50)],(s*.125,0,0),8,liso=False); m.cx(am,(s*.13,.39,.105),(.10,.10,.03),b=.012)
            def gre(m,s=s): m.torno(az,[(.115,.10),(.132,.14),(.124,.25),(.105,.275)],(s*.12,0,.0),8,liso=False); m.prisma(am,[(-.075,.02),(0,-.02),(.075,.02),(.06,.13),(0,.16),(-.06,.13)],.035,(s*.12,.145,.12)); m.prisma(am,[(-.06,-.03),(0,-.06),(.06,-.03),(.07,.03),(0,.075),(-.07,.03)],.05,(s*.12,.32,.115),lado=cz); m.cx(lu,(s*.12,.20,.140),(.018,.06,.01))
            pl('Braco'+n,omb); pl('Antebraco'+n,man); pl('Perna'+n,cox); pl('Canela'+n,gre)
        def pei(m):
            for s in(-1,1): m.prisma(az,[(0,-.02),(s*.20,.05),(s*.225,.16),(s*.12,.215),(0,.17)],.05,(0,.80,.180),rx=-6); m.prisma(am,[(s*.02,.0),(s*.20,.062),(s*.20,.085),(s*.02,.025)],.062,(0,.80,.182),rx=-6); [m.cx(cz,(s*(.05+k*.005),.665+k*.042,.168),(.085,.034,.03),b=.01) for k in range(3)]
            m.cil(cz,(0,.875,.200),.062,.02,20,rx=90); m.cil(lu,(0,.875,.216),.044,.012,20,rx=90); m.toro(am,(0,.875,.222),.055,.009,20,6,rx=90); m.torno(cz,[(.15,1.0),(.17,1.03),(.15,1.055)],n=12)
            m.cx(az,(0,.70,-.235),(.34,.30,.13),b=.04); [m.torno(cz,[(.05,.0),(.07,.05),(.06,.12)],(s*.10,.56,-.245),12) for s in(-1,1)]; [m.cil(lu,(s*.10,.555,-.245),.045,.015,12) for s in(-1,1)]; m.cx(lu,(0,.84,-.302),(.14,.025,.012))
        def cin(m): m.prisma(am,[(-.09,.05),(.09,.05),(.05,-.09),(-.05,-.09)],.05,(0,.545,.165)); [m.prisma(az,[(-.06,.04),(.06,.04),(.045,-.10),(-.045,-.10)],.03,(s*.225,.56,0),ry=90) for s in(-1,1)]
        pl('Tronco',pei); pl('raiz',cin)
    else:
        for s,n in((-1,'E'),(1,'D')):
            def omb(m,s=s): [m.torno(c,[(.155*e,-.02),(.16*e,.03),(.12*e,.10),(.0,.13)],(s*(.335+k*.02),.845-k*.045,.10),10,rz=-24*s,liso=False) for k,(e,c) in enumerate(((1.05,az),(.92,am),(.8,cz)))]; m.cil(am,(s*.40,.955,.10),.03,.10,8,rz=-34*s,r2=.004)
            def man(m,s=s): m.cx(az,(s*.335,.665,.25),(.13,.12,.15),b=.03,rx=30); m.cx(am,(s*.335,.70,.31),(.11,.035,.05),b=.01,rx=30)
            def cox(m,s=s): m.torno(cz,[(.15,.25),(.168,.29),(.168,.39),(.13,.43)],(s*.17,0,-.02),10,liso=False); m.prisma(am,[(-.06,-.05),(0,-.08),(.06,-.05),(.075,.04),(0,.08),(-.075,.04)],.05,(s*.175,.31,.150))
            def gre(m,s=s): m.torno(az,[(.15,.12),(.165,.15),(.155,.215),(.14,.235)],(s*.17,0,-.02),10,liso=False); m.cx(cz,(s*.17,.10,.13),(.22,.07,.20),b=.03); m.cx(lu,(s*.17,.185,.142),(.09,.02,.012))
            pl('Braco'+n,omb); pl('Antebraco'+n,man); pl('Perna'+n,cox); pl('Canela'+n,gre)
        def pei(m):
            for s in(-1,1):
                m.prisma(az,[(s*.03,.0),(s*.24,.06),(s*.27,.18),(s*.16,.25),(s*.03,.22)],.06,(0,.76,.315),rx=-16); m.prisma(am,[(s*.03,-.015),(s*.24,.045),(s*.24,.07),(s*.03,.012)],.075,(0,.76,.318),rx=-16)
                [m.cx(cz,(s*.335,.42+k*.12,.0),(.04,.09,.40-.04*k),b=.015) for k in range(3)]
            m.cx(cz,(0,.60,-.335),(.40,.34,.10),b=.03); [m.cx(am,(0,.62+k*.10,-.392),(.24-.04*k,.03,.02),b=.006) for k in range(3)]; [m.torno(cz,[(.06,0),(.085,.07),(.07,.15)],(s*.13,.42,-.37),12) for s in(-1,1)]; [m.cil(lu,(s*.13,.415,-.37),.05,.015,12) for s in(-1,1)]; m.torno(az,[(.23,.96),(.26,1.0),(.23,1.03)],(0,0,.05),14)
        pl('Tronco',pei)
        def cau(m): [m.cx(am if k%2 else cz,(0,.555-.075*k,-.36-k*.20),(.22-.05*k,.05,.17-.02*k),b=.014,rx=-12) for k in range(3)]
        pl('Cauda',cau)
    return L
def oculos():   # 22/12: os óculos da fotografia do Augusto: armação fina de metal escuro, retangular de cantos redondos, sem lente escura
    m=Mod(5); f='m_2a2624'; L=[]
    for s in(-1,1):
        c=np.array([s*.133,1.385]); pt=[]
        for k in range(28):
            a=2*math.pi*k/28; ca,sa=math.cos(a),math.sin(a); e=.52; x=math.copysign(abs(ca)**e,ca)*.104; y=math.copysign(abs(sa)**e,sa)*(.078 if sa>0 else .083); x*=1.05 if y>0 else .95; X=c[0]+x; pt.append((X,c[1]+y,.375-.62*X*X-.006*abs(y)/.08))
        m.tubo(f,pt+[pt[0]],.0062,6,fecho=False); m.tubo(f,[(s*.243,1.425,.338),(s*.300,1.425,.285),(s*.352,1.420,.15),(s*.372,1.405,.02),(s*.366,1.36,-.06)],.0062,6)
        m.esf('m_c8ccd4',(s*.030,1.372,.372),.011,8,6)
    m.tubo(f,[(-.034,1.408,.374),(-.012,1.420,.380),(.012,1.420,.380),(.034,1.408,.374)],.0062,6); return [('Cabeca',m)]
def formas(p):   # peça nova (feita no prep) -> malha rígida
    from cena_formas import forma2
    V,F,h,sm=forma2(p['f'],p['e']); T=[]; [T.extend([(f[0],f[i],f[i+1]) for i in range(1,len(f)-1)]) for f in F]; T=np.array(T); V=np.asarray(V,float); W=(V*p['s'])@p['R'].T+p['T']; n=np.cross(W[T[:,1]]-W[T[:,0]],W[T[:,2]]-W[T[:,0]]); c=W.mean(0); mau=((W[T].mean(1)-c)*n).sum(1)<0; T[mau]=T[mau][:,::-1]
    if len(T)>130: v2,t2=fs.simplify(W.astype('f4'),T.astype('i4'),1-110/len(T)); return v2.astype(float),t2
    if not sm: W=W[T].reshape(-1,3); T=np.arange(len(W)).reshape(-1,3)
    return W,T
def exporta(id):
    if id in NADA: return
    d=pickle.load(open(f'/home/claude/chars/{id}.pkl','rb')); n_,P_,G_=refaz.le(id); n_el=len(P_); refaz.prep(id,P_,G_);   # 22/12: volta a declarar as cores novas do prep() (sem isto saíam cinzentas)
    G=d['grupos']; todas=d['todas']; O={p['i']:p for p in d['orig']}; tira=[]; muda=[]; mal=list(d['malhas'])
    n0=max(p.get('i0',p['i']) if not p.get('novo') else -1 for p in todas)+1; n0=max(n0,n_el)   # as peças juntas depois ao elenco contam (e ficam escondidas)
    if id in ARM: mal=[]; O={p['i']:p for p in todas}
    if id in CAB: mal=[m for m in mal if m['nome'].startswith('Cabelo')]
    if id in ANTIGO: mal=[m for m in mal if m['nome'].startswith('Cabelo') or m['nome'] in('Sola','Sapato','Atacador','Mao') or (id in PNOVA and m['nome'].startswith(PERNAS))]
    if id==19: mal=[m for m in mal if m['nome']!='Mao']
    if id in CABVELHO: mal=[m for m in mal if not m['nome'].startswith('Cabelo')]
    pode=lambda p:(p['g']=='Cabeca' if id in CAB else (p['g']=='Cabeca' or PEsap.match(p['n']) or (MAO.match(p['n']) and id!=19) or (id in PNOVA and (re.match('Perna|Canela',p['g']) or p['n']=='Anca'))) if id in ANTIGO else p['g']!='Cabeca' if id in CABVELHO else True)
    fica=set(); novos=[]; sup=next((m['v'] for m in d['malhas'] if m['nome']=='Tronco'),None)
    ref=refaz.le(id)[1]
    for p in todas:
        if p.get('novo'):
            if p['i'] in O: novos.append(O[p['i']])
            continue
        i0=p['i0']; o=O.get(p['i'])
        if o is None and pode(p): continue
        if p['n']=='RK_Barriga': continue   # a barriga já vem na malha
        fica.add(i0); r=ref[i0]
        if o is None or not pode(p): continue
        T=np.array(o['T'],float).copy(); s=np.array(o['s'],float)
        if o['f']=='Quad' and p['g'].startswith('Tronco') and sup is not None and id not in ANTIGO|CAB and abs(T[2])>.02:
            fr=1 if T[2]>0 else -1; f=sup[(np.abs(sup[:,0]-T[0])<abs(s[0])/2)&(np.abs(sup[:,1]-T[1])<abs(s[1])/2)&(sup[:,2]*fr>0)]
            z=(f[:,2]*fr).max() if len(f) else abs(T[2]); 
            for m in d['malhas']:
                if m['nome'] not in('Tronco',) and not m['nome'].startswith(('Cabelo','Calca','Perna','Mao','Manga','So','Sa','At')): q=m['v']; q=q[(np.abs(q[:,0]-T[0])<abs(s[0])/2)&(np.abs(q[:,1]-T[1])<abs(s[1])/2)&(q[:,2]*fr>0)]; z=max(z,(q[:,2]*fr).max()) if len(q) else z
            T[2]=fr*(z+.004)
        if np.abs(T-r['T']).max()>1e-4 or np.abs(s-r['s']).max()>1e-4: Rg,Tg=G[p['g']]; l=Rg.T@(T-Tg); muda.append((i0,*l,*s))
    ossos=sorted({k for k in G}); ix={g:i for i,g in enumerate(ossos)}; V=[];N=[];C=[];M=[];BI=[];BW=[];F=[]; b=0
    def junta(v,t,n,c,mat,w):
        nonlocal b
        K=sorted(w.items(),key=lambda q:-q[1].sum())[:8]; A=np.stack([q[1] for q in K],1); o=np.argsort(-A,1)[:,:4]; a=np.take_along_axis(A,o,1); 
        if a.shape[1]<4: a=np.pad(a,((0,0),(0,4-a.shape[1]))); o=np.pad(o,((0,0),(0,4-o.shape[1])))
        a=a/(a.sum(1,keepdims=True)+1e-9); idn=np.array([ix[q[0]] for q in K]); V.append(v);N.append(n);C.append(np.clip(c,0,1));M.append(np.tile((*MATS[mat],1. if mat=='cabelo' else 0.),(len(v),1)));BI.append(idn[o]);BW.append(a);F.append(t+b); b+=len(v)
    soma=sum(m['tris'] or len(m['t']) for m in mal) or 1
    for m in mal:
        v,t=m['v'].astype('f4'),m['t'].astype('i4'); alvo=max(120,int(TOTAL*(m['tris'] or len(t))/soma)) if soma>TOTAL else len(t)
        if len(t)>alvo:
            vv,tt=fs.simplify(v,t,1-alvo/len(t),agg=4); q=cKDTree(v).query(vv)[1]; v,t,c=vv.astype(float),tt,m['c'][q]
        else: c=m['c']; v=v.astype(float)
        a,b_,c_=v[t[:,0]],v[t[:,1]],v[t[:,2]]
        if (np.cross(a,b_)*c_).sum()<0: t=t[:,::-1]
        crit=[p for p in todas if p['g']!='Cabeca' and p['f']!='Quad' and np.prod(np.abs(p['s']))>.0016 and min(p['s'])>.07 and m['nome']=='Corpo_'+p['m']]
        w=pesos(m['nome'],v,d,G,crit); w={k:x for k,x in w.items() if k in ix}; junta(v,t,suave(v,t),c,m['mat'],w)
    for p in novos: W,T=formas(p); junta(W,T,suave(W,T),np.tile(refaz.cor(p['m']),(len(W),1)),refaz.MATP(p['m']),{p['g']:np.ones(len(W))})
    for g,md in deuses56.pecas(id,d['malhas']):   # 24/12: cabelo por madeixas, auréolas, correntes, lava (deuses56.py)
        for mat,(vv,nn,uv) in md.S.items(): vv,nn,uv=(np.concatenate(q) for q in(vv,nn,uv)); junta(vv,np.arange(len(vv)).reshape(-1,3),nn,deuses56.cores(mat,uv),deuses56.LETRA[mat[0]],{g:np.ones(len(vv))})
    if id in ARM or id==52:
        for g,md in (oculos() if id==52 else armadura(id)):
            for mat,(vv,nn,_) in md.S.items(): vv,nn=np.concatenate(vv),np.concatenate(nn); junta(vv,np.arange(len(vv)).reshape(-1,3),nn,np.tile(refaz.hx(mat[2:]),(len(vv),1)),'luz' if mat[0]=='e' else 'metal' if mat[0]=='m' else 'liso',{g:np.ones(len(vv))})
    if not V: return
    V,N,C,M,BI,BW,F=(np.concatenate(q) for q in(V,N,C,M,BI,BW,F)); K=np.concatenate([V.round(4),N.round(2),C.round(2),M,BI,BW.round(2)],1).astype('f4')+0.; _,i1,inv=np.unique(K.view(np.dtype((np.void,K.dtype.itemsize*K.shape[1]))).ravel(),return_index=True,return_inverse=True); F=inv.ravel()[F].astype('<i4'); V,N,C,M,BI,BW=(q[i1] for q in(V,N,C,M,BI,BW))
    tr=[m['v'] for m in d['malhas'] if m['nome'] in('Tronco',) or m['nome'].startswith('Corpo')]; q=np.concatenate(tr) if tr else V; q=q[(q[:,1]>.55)&(q[:,1]<.95)] if len(q) else V; meia=float(np.abs(q[:,0]).max()) if len(q) else 0; fundo=float(q[:,2].max()) if len(q) else 0
    with open(OUT+f'{id}.bytes','wb') as f:
        f.write(b'IP56'+struct.pack('<iiiiiff',n0,len(fica),len(muda),len(ossos),len(V),meia,fundo)); f.write(np.array(sorted(fica),'<i4').tobytes())
        for x in muda: f.write(struct.pack('<i6f',*x))
        for g in ossos: e=g.encode(); f.write(struct.pack('<i',len(e))+e)
        a=np.zeros(len(V),dtype=[('p','<f4',3),('n','i1',4),('c','u1',4),('m','u1',4),('i','u1',4),('w','u1',4)]); a['p']=V; a['n'][:,:3]=np.round(N*127); a['c'][:,:3]=np.round(C*255); a['c'][:,3]=255; a['m']=np.round(M*255); a['i']=BI; a['w']=np.round(BW*255); f.write(a.tobytes()+struct.pack('<i',F.size)+F.tobytes())
    print(id,d['nome'],'verts',len(V),'tris',len(F),'peças',len(todas),'->',len(fica),'mudadas',len(muda))
if __name__=='__main__':
    for i in (map(int,sys.argv[1:]) if len(sys.argv)>1 else range(91)): exporta(i)
