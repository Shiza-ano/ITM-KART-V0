# TAREFA A (21/12/2026): remodelar TODAS as personagens guardando do original a cabeça, os olhos e a boca.
# Lê as peças do ITMElencoHD.cs, percebe o que é tronco/manga/calça/mão/sapato/cabelo e volta a esculpir por SDF + marching cubes.
#   python3 refaz.py <id> -> <id>.pkl    (cena.py faz as imagens)
import re,sys,math,pickle,os,numpy as np
from skimage.measure import marching_cubes
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
R='/home/claude/itm-kart-v0/'
hx=lambda h:np.array([int(h.lstrip('#')[i:i+2],16)/255 for i in(0,2,4)])
def ss(a,b,x): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
def smin(a,b,k): h=np.clip(.5+.5*(b-a)/k,0,1); return b+(a-b)*h-k*h*(1-h)
def smax(a,b,k): return -smin(-a,-b,k)
def ell(p,c,r): q=p-np.array(c,'f4'); r=np.array(r,'f4'); k0=np.sqrt(((q/r)**2).sum(-1))+1e-9; k1=np.sqrt(((q/r**2)**2).sum(-1))+1e-9; return k0*(k0-1)/k1
def cap(p,a,b,ra,rb=None):
    a=np.array(a,'f4');b=np.array(b,'f4');rb=ra if rb is None else rb;ba=b-a;t=np.clip(((p-a)@ba)/(ba@ba),0,1); return np.linalg.norm(p-a-t[...,None]*ba,axis=-1)-(ra+(rb-ra)*t)
def rbox(p,c,h,r): q=np.abs(p-np.array(c,'f4'))-(np.array(h,'f4')-r); return np.linalg.norm(np.maximum(q,0),axis=-1)+np.minimum(q.max(-1),0)-r
def eul(rx,ry,rz):
    rx,ry,rz=map(math.radians,(rx,ry,rz)); X=np.array([[1,0,0],[0,math.cos(rx),-math.sin(rx)],[0,math.sin(rx),math.cos(rx)]]); Y=np.array([[math.cos(ry),0,math.sin(ry)],[0,1,0],[-math.sin(ry),0,math.cos(ry)]]); Z=np.array([[math.cos(rz),-math.sin(rz),0],[math.sin(rz),math.cos(rz),0],[0,0,1]]); return Y@X@Z
def le_defs():
    D={}
    for f in('ITMMateriais.cs','ITMMateriaisExtra.cs','ITMMateriaisHD.cs'):
        for m in re.finditer(r'\{ "(\w+)", new DefMaterial\("(#\w+)", ([\d.]+)f, ([\d.]+)f, (null|"[^"]*"), ([\d.]+)f, (null|"[^"]*")',open(R+'Assets/ITM_Personagens/Scripts/'+f).read()): D.setdefault(m[1],dict(cor=m[2],liso=float(m[3]),metal=float(m[4]),emi=float(m[6]),tex=m[7].strip('"')))
    return D
def le(id):
    s=open(R+'Assets/ITM_Personagens/Scripts/ITMElencoHD.cs').read(); b=re.split(r'\n        static [\w<>\[\]\.]+ H(\d+)\(\)',s); t=b[b.index(str(id))+1]
    G={'raiz':(np.eye(3),np.zeros(3))}; NG={'raiz':'raiz'}; P=[]
    for l in t.split('\n'):
        m=re.search(r'var (\w+) = ITMKit.Grupo\((\w+), "(\w+)", (.*)\);',l)
        if m: a=[float(x.strip().rstrip('f')) for x in m[4].split(',')]; Rp,Tp=G[m[2]]; G[m[1]]=(Rp@eul(*a[3:]),Tp+Rp@np.array(a[:3])); NG[m[1]]=re.sub(r'_\d+$','',m[3]); continue
        m=re.search(r'Parte\((\w+), "(\w+)", Forma.(\w+), (.*), "(\w+)", ([\d.]+)f?\)',l)
        if not m: continue
        a=[float(x.strip().rstrip('f')) for x in m[4].split(',')]; Rp,Tp=G[m[1]]
        P.append(dict(g=NG[m[1]],n=m[2],f=m[3],l=np.array(a[:3]),r=a[3:6],s=np.array(a[6:9]),R=Rp@eul(*a[3:6]),T=Tp+Rp@np.array(a[:3]),m=m[5],e=float(m[6])))
    return re.search(r'Raiz\("([^"]+)"',t)[1],P,{NG[k]:G[k] for k in NG}
DEF=le_defs()
def cor(m):
    d=DEF.get(m,dict(cor='#c0c0c0',tex='')); return hx(d['cor'])
def cor2(m):   # (base, escura de baixo)
    d=DEF.get(m,dict(cor='#c0c0c0',tex='')); c=hx(d['cor']); return c,(hx(d['tex'].split(':')[1]) if d.get('tex','').startswith('grad:') else c*.62)
def sdf(P,p):   # peça original em SDF (mundo)
    q=(p-P['T'].astype('f4'))@P['R'].astype('f4'); s=np.maximum(np.abs(P['s']),1e-3); f=P['f']
    if f=='Esfera': return ell(q,(0,0,0),s/2)
    if f=='Capsula': r=s[0]/2; k=s[2]/s[0]; h=max(1e-3,s[1]/2); w=q.copy(); w[...,2]=w[...,2]/k; e=s[1]/2/r; y=np.abs(w[...,1])-h; w[...,1]=np.where(y>0,y/max(e,.3),0); return (np.linalg.norm(w,axis=-1)-r)*min(1,k,e if e<1 else 1)
    if f in('Cilindro',): k=s[2]/s[0]; return np.maximum((np.hypot(q[...,0],q[...,2]/k)-s[0]/2)*min(1,k),np.abs(q[...,1])-s[1])
    if f=='Cone': h=s[1]; rr=s[0]/2*np.clip(1-q[...,1]/h,0,1); return np.maximum((np.hypot(q[...,0],q[...,2]*s[0]/s[2])-rr)*.8,np.maximum(-q[...,1],q[...,1]-h))
    r=min(s)/2*(.98 if f=='CaixaRedonda' else .08); r=min(r,.5*sorted(s)[1]*max(.25,P['e'])) if f=='CaixaRedonda' else r; return rbox(q,(0,0,0),s/2,r)
SAI=[]
def malha(nome,f,lo,hi,vox,corf,mat,tris=None):
    lo=np.array(lo,float);hi=np.array(hi,float); n=np.ceil((hi-lo)/vox).astype(int)+1
    g=np.stack(np.meshgrid(*[lo[i]+vox*np.arange(n[i]) for i in range(3)],indexing='ij'),-1).astype('f4'); d=np.concatenate([f(g[i:i+24]) for i in range(0,len(g),24)])
    if d.min()>=0 or d.max()<=0: return None
    d[0]=np.maximum(d[0],vox);d[-1]=np.maximum(d[-1],vox);d[:,0]=np.maximum(d[:,0],vox);d[:,-1]=np.maximum(d[:,-1],vox);d[:,:,0]=np.maximum(d[:,:,0],vox);d[:,:,-1]=np.maximum(d[:,:,-1],vox)
    v,t,_,_=marching_cubes(d,0.0); v=(v*vox+lo).astype('f4'); SAI.append(dict(nome=nome,v=v,t=t.astype('i4'),c=np.clip(corf(v),0,1).astype('f4'),mat=mat,tris=tris)); return v
MATP=lambda m:('metal' if DEF.get(m,{}).get('metal',0)>.45 else 'luz' if DEF.get(m,{}).get('emi',0)>.5 else 'liso' if DEF.get(m,{}).get('liso',0)>.55 else 'pele' if 'pele' in m else 'tecido')
CAB=re.compile(r'(Cabelo|Franja|Mecha|Madeixa|Cacho|Onda|Caracol|Topete|Lateral|Nuca|Coque|Tranca|Tufo|Fiapo|Volume|Patilha|Rabo|Melena|Trufa|Fade|Degrade)',re.I)
PEsap=re.compile(r'^(Sapato|Bota|Sola|Pe$|Pe_|PeE|PeD|HD_Biqueira|HD_Risca|HD_Atacador|RK_Calcanhar|RK_Faixa(Sola|Sapato)|RK_Lingua|RK_Salto|RK_RiscaTenis|Sapatilha|Mojari|Bico|Tenis|Biqueira|Atacador|RK_Sola|RK_FechoBota)')
MAO=re.compile(r'^(Mao|HD_Dedo|HD_Polegar|Dedo|Polegar|RK_Dedo|RK_Polegar)')
def nova(P,g,n,f,T,s,m,r=(0,0,0),e=.35): P.append(dict(g=g,n=n,f=f,l=np.array(T,float),r=list(r),s=np.array(s,float),R=eul(*r),T=np.array(T,float),m=m,e=e,novo=1))
def tinta(m,cor,liso=.3,metal=0,emi=0): DEF[m]=dict(cor=cor,liso=liso,metal=metal,emi=emi,tex=''); return m
def prep(id,P,G):
    """22/12: correções pedidas pelo Augusto, personagem a personagem (mexe nas peças antes de esculpir)"""
    um=lambda rx:[p for p in P if re.match(rx,p['n'])]; tira=lambda rx:[P.remove(p) for p in um(rx)]
    if id==35:   # Prepúcio: mullet a sério e degradê dos lados
        tira('RK_Lado|RK_Nuca|RK_TopoPlano'); c=um('RK_Cabelo')[0]; c['s']=np.array([.715,.60,.70]); c['T']=np.array([0,1.50,-.04]); m=c['m']
        for x in(-.17,0,.17): nova(P,'Cabeca','RK_Franja_t','CaixaRedonda',(x,1.715,.05),(.21,.17,.42),m,(0,0,-x*50))
        for k in range(7): x=(k-3)*.085; nova(P,'Cabeca','RK_Nuca_m','CaixaRedonda',(x,1.10-.03*(k%2),-.31),(.12,.50+.05*(k%2),.13),m,(12,0,x*40))
        nova(P,'Cabeca','RK_Nuca_b','CaixaRedonda',(0,1.33,-.25),(.60,.34,.20),m,(10,0,0)); f1=tinta('fade35a','#7a5a26'); f2=tinta('fade35b','#a88426')
        nova(P,'Cabeca','Rapado_b','Esfera',(0,1.385,-.055),(.754,.58,.62),f2); nova(P,'Cabeca','Rapado_a','Esfera',(0,1.455,-.055),(.760,.48,.60),f1)
    if id==38:   # Yumi: cabelo comprido em madeixas que afinam (era um bloco) e saia de pregas
        tira('RK_Costas'); m=um('RK_Cabelo')[0]['m']; nova(P,'Cabeca','RK_Cabelo_b','CaixaRedonda',(0,1.30,-.22),(.66,.42,.24),m,(6,0,0))
        for k in range(9): x=(k-4)*.076; L=.62-.05*abs(k-4)+.05*(k%2); nova(P,'Cabeca','RK_Costas_m','CaixaRedonda',(x*1.02,1.10-L*.28,-.245-.02*(k%2)),(.115,L,.11),m,(5,0,x*26)); nova(P,'Cabeca','RK_Costas_p','Cone',(x*1.10,1.10-L*.72,-.265-.02*(k%2)),(.105,.24,.09),m,(172,0,-x*20))
    if id==25: m=um('CabeloTras')[0]['m']; nova(P,'Cabeca','Cabelo_g','CaixaRedonda',(0,1.33,-.19),(.66,.52,.30),m); nova(P,'Cabeca','Cabelo_h','CaixaRedonda',(0,1.02,-.215),(.50,.46,.15),m)
    if id==48: tira('Topete'); c=um('Cabelo$')[0]; c['s']=np.array([.755,.50,.70]); c['T']=np.array([0,1.45,-.05])
    if id==74:
        for p in um('RK_FaixaNinja'): p['s']=np.array([.805,.10,.79])
        for p in um('RK_FaixaPonta'): p['T']=p['T']+np.array([0,0,-.05])
    if id==19: um('Peito$')[0]['s']=np.array([.60,.301,.34])
    if id==52:   # SANTINI ELEGANTINI: fato preto de trespasse, colete de alfaiataria, camisa branca, gravata preta, mala verde, óculos escuros redondos
        tira('Fecho|RK_Forro|HD_Costura|RK_Vinco|HD_BainhaCalca|Cano|HD_Atacador|HD_Risca|HD_Biqueira|RK_BotaoColete|RK_ColeteV|Gola|Blusa|RK_Colete|RK_Gravata|RK_Colarinho|HD_Relogio|HD_Ecra|HD_Bainha|RK_Lenco|Fivela')
        fato=tinta('sn_fato','#1b1c21',.28); cal=tinta('sn_calca','#191a1f',.22); br=tinta('sn_camisa','#f6f5f0',.3); col=tinta('sn_colete','#101116',.4); gr=tinta('sn_gravata','#08080b',.6); sap=tinta('sn_sapato','#0c0c10',.85); ou=tinta('sn_ouro','#d8b050',.8,1); pr=tinta('sn_prata','#c8ccd4',.8,1); ve=tinta('sn_verde','#1f5a3c',.62); ve2=tinta('sn_verde2','#2c7450',.55); len_=tinta('sn_lente','#0a0b10',.95); lap=tinta('sn_lapela','#26272e',.55)
        for p in P:
            if p['m']=='rk_st_couro': p['m']=fato
            if p['m'] in('rk_st_calca',): p['m']=cal
            if p['m']=='rk_st_bota': p['m']=sap; p['n']=p['n'].replace('Bota','Sapato')
            if p['n'] in('Cinto','RK_Cinto'): p['m']=sap
        nova(P,'Tronco','Blusa','CaixaRedonda',(0,.86,.17),(.17,.28,.012),br); nova(P,'Tronco','RK_ColeteS','CaixaRedonda',(0,.70,.172),(.20,.20,.020),col)
        for x in(-1,1): nova(P,'Tronco','Lapela','CaixaRedonda',(x*.105,.865,.182),(.095,.24,.040),lap,(0,0,x*-20)); nova(P,'Tronco','LapelaBico','CaixaRedonda',(x*.165,.93,.180),(.12,.05,.044),lap,(0,0,x*24)); nova(P,'Tronco','Colarinho','CaixaRedonda',(x*.045,1.0,.165),(.075,.04,.046),br,(10,0,-x*30))
        nova(P,'Tronco','GravataNo','CaixaRedonda',(0,.965,.186),(.055,.05,.053),gr); nova(P,'Tronco','GravataC','CaixaRedonda',(0,.87,.188),(.05,.17,.050),gr); nova(P,'Tronco','Lenco','CaixaRedonda',(-.19,.87,.176),(.07,.035,.046),br,(0,0,8))
        for y in(.72,.645,.57):
            for x in(-1,1): nova(P,'Tronco','BotaoF','Esfera',(x*.085,y,.182),(.030,.030,.016),ou)
        for s,g in((-1,'CanelaE'),(1,'CanelaD')): nova(P,g,'Bridao','CaixaRedonda',(s*.13,.128,.135),(.085,.014,.02),ou,(-20,9*s,0))
    if id in(92,93):   # futebol: meias altas, punhos das mangas e bola debaixo do braço
        me,ri=('#12a35a','#ffffff') if id==92 else('#ffe326','#1c1c20'); m1=tinta('meia%d'%id,me); m2=tinta('risca%d'%id,ri); pu=tinta('punho%d'%id,'#12a35a' if id==92 else '#1c1c20'); bb=tinta('bola_b','#f4f4f0',.6); bc=tinta('bola_r','#e8386a',.6); ba=tinta('bola_a','#ffb41e',.6)
        for s,l in((-1,'E'),(1,'D')):
            nova(P,'Canela'+l,'MeiaAlta','Cilindro',(s*.122,.185,.006),(.232,.056,.232),m1); nova(P,'Canela'+l,'MeiaCano','Cilindro',(s*.122,.238,.006),(.240,.012,.240),m2)
            nova(P,'Antebraco'+l,'PunhoM','Cilindro',(s*.307,.752,0),(.232,.010,.226),pu,(0,0,12*s))
        c=np.array([.435,.545,.075]); nova(P,'AntebracoD','BolaF','Esfera',c,(.25,.25,.25),bb); r_=np.random.default_rng(4)
        for k in range(9):
            v=r_.normal(0,1,3); v/=np.linalg.norm(v); a_=math.degrees(math.atan2(v[0],v[2])); e_=-math.degrees(math.asin(v[1])); nova(P,'AntebracoD','BolaR','CaixaRedonda',c+v*.121,(.12 if k%2 else .05,.03 if k%2 else .09,.014),bc if k%3 else ba,(e_,a_,0),.5)
    if id==94:
        ol=tinta('dy_olho','#ff7a1e',.8,0,1)
        for p in um('Olho[ED]$'): nova(P,'Cabeca','IrisDy','Esfera',p['T']+np.array([0,-.004,.014]),p['s']*np.array([.60,.62,.8]),ol)
    return P
def veia(q,cel=.105,w=.0085,sem=5):
    """rede de fendas (arestas de Voronoi): negativo dentro da fenda"""
    g=np.random.default_rng(sem).random((16,16,16,3)).astype('f4'); u=q/cel; b=np.floor(u).astype(int); f1=np.full(q.shape[:-1],9.,'f4'); f2=f1.copy()
    for i in(-1,0,1):
        for j in(-1,0,1):
            for k in(-1,0,1):
                c=b+np.array([i,j,k]); d=np.linalg.norm(c+g[c[...,0]&15,c[...,1]&15,c[...,2]&15]-u,axis=-1); f2=np.where(d<f1,f1,np.minimum(f2,d)); f1=np.minimum(f1,d)
    n=np.sin(q[...,0]*17+q[...,1]*9)+np.sin(q[...,1]*14-q[...,2]*19); return (f2-f1)*cel*.5-w*(.55+.35*n)
KUMA=(1,44,45)
def faz(id):
    global SAI; SAI=[]; nome,P,G=le(id); 
    for i,p in enumerate(P): p['i0']=i
    P=prep(id,P,G); rng=np.random.default_rng(id+3); usado=set(); orig=[]
    for i,p in enumerate(P): p['i']=i
    cabg=[p for p in P if p['g']=='Cabeca']; corpo=[p for p in P if p['g']!='Cabeca']
    # ------- cabelo
    cm={}
    for p in cabg:
        if CAB.search(p['n']) and p['f']!='Quad' and not re.search('RK_Anel|Elastic|Fita|Laco|Gancho',p['n']): cm[p['m']]=cm.get(p['m'],0)+float(np.prod(p['s']))
    mcab=max(cm,key=cm.get) if cm else None; humano=id not in(40,) and (id in(22,41) or any(re.match('Sapato|Bota|Tenis|Sapatilha|Mojari',p['n']) for p in corpo)) and any(re.match('Mao',p['n']) for p in corpo) and any(p['g'].startswith('Tronco') and p['f']=='CaixaRedonda' and p['s'][0]>.4 for p in corpo)
    cabeca=next((p for p in cabg if re.match('Cabeca',p['n'])),None)
    sob=lambda n:re.match(r'(Sobr|Pestana|HD_Pestana|Bigode|RK_Bigode|Barba|RK_Barba|Cavanhaque|RK_Cav|RK_Mosca|Iris|Olho|Pupila|Brilho|HD_Brilho|Orelha|Nariz|Focinho|Boca|Sorriso|Dente|Lingua)',n)
    for mm in cm:
        hs=[p for p in cabg if p['m']==mm and p['f']!='Quad' and not sob(p['n'])]
        if not hs or cabeca is None: continue
        hs=[p for p in hs if p is not cabeca]; 
        if not hs: continue
        base=[p for p in hs if max(p['s'])>.55]; mechas=[p for p in hs if max(p['s'])<=.55]
        ctr=cabeca['T'].astype('f4'); lo=np.min([p['T']-max(p['s'])*.62 for p in hs],0)-.02; hi=np.max([p['T']+max(p['s'])*.62 for p in hs],0)+.02
        # cada mecha: ponta afiada + eixo comprido; sulcos ao longo do fio
        info=[]
        for p in mechas:
            s=np.abs(p['s']).copy(); s[1]=s[1]*(2 if p['f'] in('Capsula','Cilindro') else 1); k=int(np.argmax(s)); eixo=p['R'][:,k]; 
            if s[k]<1.25*sorted(s)[1]:   # bola: fio a cair para baixo/para fora
                rad=(p['T']-ctr); rad/=np.linalg.norm(rad)+1e-6; dn=np.array([0,-1.,0])+rng.normal(0,.35,3); eixo=dn-rad*(dn@rad); eixo/=np.linalg.norm(eixo)+1e-6
            info.append((p,eixo.astype('f4'),max(s)))
        def f(q):
            d=np.full(q.shape[:-1],9.,'f4'); g=np.zeros(q.shape[:-1],'f4')
            for p in base: d=np.minimum(d,sdf(p,q)+.004)
            if base:
                a=np.arctan2(q[...,0]-ctr[0],q[...,2]-ctr[2]); g=np.sin(a*34+6*np.sin(q[...,1]*9))*.5+.5*np.sin(a*57+q[...,1]*31)
            for j,(p,e,L) in enumerate(info):
                w=q-p['T'].astype('f4'); al=np.clip((w@e)/(L*.5),-1.3,1.3); lat=np.cross(e,np.array([.31,.52,.79])); lat/=np.linalg.norm(lat); lat2=np.cross(e,lat)
                dd=sdf(p,q)+.10*L*np.clip(al,0,1.2)**2*.35; b=dd<d; d=smin(d,dd,.010); th=np.arctan2(w@lat.astype('f4'),w@lat2.astype('f4')); g=np.where(b,np.sin(th*7+al*2.2+j),g)
            return d+.0052*g*ss(-.03,.0,d)
        cb,ce=cor2(mm)
        def cf(v):
            e=.0; h=(v[:,1]-lo[1])/(hi[1]-lo[1]); r=np.linalg.norm(v-ctr,axis=1); r=(r-r.min())/(np.ptp(r)+1e-6); dd=f(v+0.0); cla=cb.mean()>.55 and np.ptp(ce)>.12; cd_=np.minimum(ce,cb)*.94 if cla else cb*.66; ch_=cb*.45+ce*.55 if cla else np.minimum(cb*1.22,cb+(1-cb)*.12); return cd_+(ch_-cd_)*np.clip(.25+.75*r+.12*np.sin(v@np.array([90,60,70])),0,1)[:,None]
        # abre a cara: o cabelo nunca tapa mais do que já tapava (usa as peças originais)
        malha('Cabelo_'+mm,f,lo,hi,.0072,cf,'cabelo',16000); usado|={p['i'] for p in hs}
    # ------- corpo
    if humano:
        TR=[p for p in corpo if p['g'].startswith('Tronco') and p['f']=='CaixaRedonda' and p['s'][0]>.4 and p['s'][1]>.3]; tr=max(TR,key=lambda p:np.prod(p['s'])); mt=tr['m']
        anc0=[p['m'] for p in corpo if p['g']=='raiz' and p['s'][0]>.36 and p['s'][1]>.1]; br0=[p['m'] for p in corpo if p['g'].startswith('Braco') and p['f']=='Capsula']
        cas=next((m for m in br0 if m in anc0 and m!=mt and 'pele' not in m),None); camisa=mt if cas else None   # casaco aberto por cima da camisola
        if tr['n'].startswith('Colete'): cas=None; camisa=None
        if cas: mt=cas
        kx=np.clip(tr['s'][0]/.535,.84,1.6); kz=np.clip(tr['s'][2]/.335,.88,1.7); cy=.765
        amp=1.0; rs=rng.uniform(-.02,.02,40)
        def corp(p):
            x,y,z=p[...,0]/kx,p[...,1],p[...,2]/kz; fl=1+.085*ss(.86,.5,y); q=np.stack([x/fl,y,z/(fl*(1+.05*np.sin((y-.5)*6)))],-1)
            d=rbox(q,(0,cy,0),(.243,.262,.152),.105); d=smax(d,(y+.30*np.abs(x)-1.045)*.95,.06); d=smin(d,cap(np.stack([np.abs(x),y,z],-1),(0,.93,0),(.262,.893,0),.092,.084),.05)
            for a,b,w,am,fr in(((-.23,.92),(-.10,.80),.018,.010,1),((.23,.92),(.09,.83),.018,.010,1),((-.21,.53),(-.13,.66),.017,.009,1),((.20,.53),(.15,.63),.016,.008,1),((-.22,.92),(.02,.80),.022,.011,-1),((.22,.90),(-.02,.72),.022,.011,-1),((.2,.60),(-.04,.56),.018,.008,-1)):
                a=np.array(a)+rs[:2];b=np.array(b)+rs[2:4]; dx,dy=b-a; t=np.clip(((x-a[0])*dx+(y-a[1])*dy)/(dx*dx+dy*dy),0,1); d=d-am*np.exp(-(np.hypot(x-a[0]-t*dx,y-a[1]-t*dy)/w)**2)*np.sin(np.pi*np.clip(t*.9+.08,0,1))*ss(-.02,.05,z*fr)
            return d*min(1,kx,kz)
        lon=any(re.search('Casaco|Saia|Vestido|Bata|Batina|Tunica|Manto|Saiote',p['n']) for p in corpo); ybot=max(.40,min(.52,tr['T'][1]-tr['s'][1]/2+.0))
        c1,c2=cor2(mt)
        def tee(p): y=p[...,1]; d=corp(p); return smax(d,(ybot+.008*np.cos(p[...,0]*9))-y,.012)+.0026*np.exp(-((y-ybot-.036)/.0028)**2)
        def ct(v): y=v[:,1]; c=c2+(c1-c2)*ss(.5,.86,y)[:,None]; return np.where((np.abs(y-ybot-.036)<.003)[:,None],c*.72,c)
        malha('Tronco',tee,(-.4*kx,ybot-.03,-.26*kz),(.4*kx,1.08,.26*kz),.0062,ct,MATP(mt),13000); usado.add(tr['i'])
        for p in corpo:
            if p['g'].startswith('Tronco') and p['m']==mt and p is not tr and p['s'][0]>.4 and p['s'][1]>.2: usado.add(p['i'])
        if camisa: malha('Camisa',lambda q:np.where(q[...,2]>0,smax(np.abs(corp(q))-.007,np.maximum(np.abs(q[...,0])-.07-.05*ss(.8,1.0,q[...,1]),np.maximum(ybot+.02-q[...,1],q[...,1]-1.0)),.006),.05),(-.16,ybot-.02,0),(.16,1.05,.3*kz),.0055,lambda v:np.tile(cor(camisa),(len(v),1)),MATP(camisa),3000)
        # ------- pernas
        pes=[]; lp=[p for p in corpo if re.match('Perna|Canela',p['g']) and p['f'] in('Capsula','CaixaRedonda','Cilindro') and p['s'][0]>.12 and p['s'][1]>.05 and not PEsap.match(p['n']) and not MAO.match(p['n'])]
        coxa=[p for p in lp if p['g'].startswith('Perna')]; can=[p for p in lp if p['g'].startswith('Canela')]
        anca=[p for p in corpo if p['g']=='raiz' and p['s'][0]>.36 and .1<p['s'][1]<.36 and p['f']=='CaixaRedonda']
        mcal=(max(anca,key=lambda p:np.prod(p['s'])) if anca else max(coxa,key=lambda p:np.prod(p['s'])))['m'] if (anca or coxa) else mt
        saia=any(re.search('Saia|Vestido|Prega|Folho',p['n']) for p in corpo)
        mcox=max(coxa,key=lambda p:np.prod(p['s']))['m'] if coxa else mcal; mcan=max(can,key=lambda p:np.prod(p['s']))['m'] if can else mcox
        CURTO=False; larg=np.mean([p['s'][0] for p in can]) if can else .2; fol=np.clip(larg/.27,.62 if id in(23,42,43) else .90,1.18); kl=1+(kx-1)*.7
        def perna(p,s,r0,topo=.55):
            x,y,z=p[...,0]/kl,p[...,1],p[...,2]/kl; X=x-s*(.114+.010*ss(.5,.1,y)); Z=z-.012*np.sin((y-.05)*8); th=np.arctan2(Z,X*s); fo=(fol if not CURTO else fol*1.12) if r0 is None else r0
            r=(.112+.014*ss(.35,.12,y)-.006*np.exp(-((y-.30)/.05)**2))*(fo+(1.02-fo)*ss(.3,.52,y)); pil=ss(.27,.13,y)*(1 if r0 is None else 0); r=r+pil*.0098*np.sin(y*118+1.3*np.sin(th+.6)+.7*np.sin(2*th))+.0035*np.sin(3*th+y*20)*(1-pil)*(r0 is None)
            r=r+(.006*np.exp(-((y-.315-.03*np.cos(th))/.013)**2)*ss(0,-1,np.cos(th-1.57)) if r0 is None else 0); d_=np.maximum((np.hypot(X,Z)-r)*.85*kl,np.maximum(.080+.030*np.clip(np.sin(th),0,1)-y,y-topo)); return smax(d_,((.021+.007*ss(.40,.12,y))*ss(.475,.43,y)-x*s)*kl,.022)   # 22/12: folga entre as pernas (3 a 4 cm): estavam coladas
        def anc(p): return rbox(p/np.array([kl,1,kl],'f4'),(0,.535,0),(.222,.095,.146),.085)
        c1b,c2b=cor2(mcal)
        def cg(v): y=v[:,1]; x=v[:,0]; c=c2b+(c1b-c2b)*np.clip(.35+.65*ss(.06,.4,y)+.2*ss(-.05,.1,v[:,2]),0,1)[:,None]; return np.where(((np.abs(np.abs(v[:,2])-.0075)<.0018)&(np.abs(x)>.17*kl)&(y<.5))[:,None],np.clip(c*1.3+.06,0,1),c)
        if saia and mcox!=mcal or not coxa and saia:
            for mm_,y0,y1 in((mcox if coxa else mcan,.27,.6),(mcan,.06,.31)):
                a_=cor(mm_); malha('Perna_'+mm_,lambda p,y0=y0,y1=y1:np.maximum(np.minimum(perna(p,1,.78),perna(p,-1,.78)),np.maximum(y0-p[...,1],p[...,1]-y1)),(-.33*kl,.05,-.2),(.33*kl,.62,.2),.0064,lambda v,a_=a_:np.tile(a_,(len(v),1)),MATP(mm_),4000)
            usado|={p['i'] for p in lp if p['s'][0]<.24}
        else:
            curto=mcox!=mcan or not can; CURTO=curto
            def calca(p):
                y=p[...,1]; d=smin(smin(perna(p,1,None),perna(p,-1,None),.012),anc(p),.05)
                return smax(d,(.30-y),.012) if curto else d
            if mcox==mcal: malha('Calca',calca,(-.33*kl,.04,-.22*kl),(.33*kl,.66,.22*kl),.0064,cg,MATP(mcal),12000)
            else: malha('Anca',lambda p:smax(smin(smin(perna(p,1,None),perna(p,-1,None),.012),anc(p),.05),.42-p[...,1],.012),(-.33*kl,.36,-.22*kl),(.33*kl,.66,.22*kl),.0064,cg,MATP(mcal),7000); curto=True
            usado|={p['i'] for p in anca if p['m']==mcal}
            if curto:
                for mm,y0,y1 in((mcox,.27,.5),(mcan,.06,.31)):
                    a,b=cor2(mm); malha('Perna_'+mm,lambda p,y0=y0,y1=y1:np.maximum(np.minimum(perna(p,1,.78),perna(p,-1,.78)),np.maximum(y0-p[...,1],p[...,1]-y1)),(-.33*kl,.05,-.2),(.33*kl,.56,.2),.0064,lambda v,a=a:np.tile(a,(len(v),1)),MATP(mm),4000)
            usado|={p['i'] for p in lp}
        if saia: usado|={p['i'] for p in lp if p['f']=='Capsula'} if False else set()
        if id in(38,25):
            sa=[p for p in corpo if re.search('Saia|Prega|Folho',p['n']) and p['f']!='Quad']
            if sa:
                a1,a2=cor2(max(sa,key=lambda p:np.prod(p['s']))['m']); y0=min(p['T'][1]-(p['s'][1] if p['f']=='Cilindro' else p['s'][1]/2 if p['f']!='Cone' else 0) for p in sa); y0=max(.10 if id==25 else .27,y0); y1=.62; R1=.30 if id==38 else .33
                def saiaf(q): x,y,z=q[...,0],q[...,1],q[...,2]; th=np.arctan2(x,z); t=np.clip((y1-y)/(y1-y0),0,1); r=.232+(R1-.232)*t**.8; pr=np.abs(((th*(20 if id==38 else 12)/(2*np.pi))%1)-.5)*2; r=r+(.020 if id==38 else .014)*t*(pr-.5)*2; d=(np.hypot(x/kx,z*1.28/kz)-r)*.8; return np.maximum(np.maximum(d,-(d+.03+.02*t)) if True else d,np.maximum(y0+.006*np.cos(th*9)-y,y-y1))
                malha('Saia',saiaf,(-.42*kx,y0-.03,-.34*kz),(.42*kx,y1+.02,.34*kz),.0062,lambda v:a2+(a1-a2)*np.clip(.3+.7*np.abs(((np.arctan2(v[:,0],v[:,2])*(20 if id==38 else 12)/(2*np.pi))%1)-.5)*2,0,1)[:,None],'tecido',9000); usado|={p['i'] for p in sa}
        # ------- sapatos
        for s,gn in((-1,'CanelaE'),(1,'CanelaD')):
            sp=[p for p in corpo if p['g']==gn and PEsap.match(p['n'])]
            if not any(re.match('Sapato|Bota|Tenis|Sapatilha|Mojari',p['n']) for p in sp): continue
            pega=lambda rx,df:next((cor(p['m']) for p in sp if re.match(rx,p['n'])),df); cu=pega('Sapato|Bota|Tenis|Sapatilha|Mojari',hx('#dddddd')); cs=pega('Sola',cu*.4); cb_=pega('HD_Biqueira',cu*.85); cr=pega('HD_Risca|RK_RiscaTenis',cu*.7); ch=pega('RK_Calcanhar',cu*.8); cat=pega('HD_Atacador',np.array([.95,.95,.95])); cfx=pega('RK_Faixa',cr); temat=any('Atacador' in p['n'] for p in sp); bota=any(re.match('Bota',p['n']) for p in sp)
            an=math.radians(9*s); ca,sa=math.cos(an),math.sin(an); O=np.array([s*.12*kl,0,.055],'f4'); inv=lambda p:np.stack([(p[...,0]-O[0])*ca-(p[...,2]-O[2])*sa,p[...,1],(p[...,0]-O[0])*sa+(p[...,2]-O[2])*ca],-1)
            def pl(q,g=0): x,y,z=q[...,0],q[...,1],q[...,2]; w=.088+.014*ss(-.02,.12,z); return np.hypot(x,z-np.clip(z,-.085,.125))-w-g
            def sola(p): q=inv(p); y,z=q[...,1],q[...,2]; top=.056+.016*ss(.14,.24,z)+.012*ss(-.08,-.17,z); return smax(pl(q,.010-.004*np.exp(-((y-.034)/.005)**2)),np.maximum(-y,y-top),.012)+.004*np.exp(-((np.mod(z+.2,.026)-.013)/.004)**2)*ss(.014,.006,y)
            def up(p):
                q=inv(p); x,y,z=q[...,0],q[...,1],q[...,2]; d=smin(ell(q,(0,.074,.112),(.094,.074,.106)),ell(q,(0,.082,-.03),(.086,.095,.142)),.05); d=smin(d,ell(q,(0,.135,-.045),(.07,.05,.085)),.03)
                if bota: d=smin(d,cap(q,(0,.12,-.045),(0,.235,-.05),.084,.094)+.004*np.sin(y*150),.03)
                d=smax(d,pl(q,-.002),.01); d=smax(d,.045-y,.004); bi=np.hypot(x,z-.045)-.112; d=d-.009*ss(-.003,.003,bi)*(z>.06)*ss(.115,.105,y); ris=np.abs((y-.075)-.42*(z+.01))-.014; d=d-.007*ss(.002,-.002,ris)*(np.abs(x)>.045)*ss(-.1,-.09,z)*ss(.075,.065,z); return d-.009*ss(.003,-.003,np.maximum(z+.115,.045-y))
            def cup(v):
                q=inv(v); x,y,z=q.T; c=np.tile(cu,(len(v),1)); bi=np.hypot(x,z-.045)-.112; c=np.where(((bi>0)&(z>.06)&(y<.11))[:,None],cb_,c); ris=np.abs((y-.075)-.42*(z+.01))-.014; c=np.where(((ris<0)&(np.abs(x)>.045)&(z>-.095)&(z<.07))[:,None],cr,c); return np.where(((z<-.115)&(y<.125))[:,None],ch,c)
            bb=((O[0]-.15,-.008,-.19),(O[0]+.15,.34 if bota else .22,.35)); ms=MATP(next(p['m'] for p in sp if re.match('Sapato|Bota|Tenis|Sapatilha|Mojari',p['n'])))
            malha('Sola',sola,(bb[0][0],-.008,bb[0][2]),(bb[1][0],.1,bb[1][2]),.0056,lambda v:np.where(((v[:,1]>.029)&(v[:,1]<.039))[:,None],cfx,np.where((v[:,1]<.0155)[:,None],cs*.35,cs)),'borracha',3600); malha('Sapato',up,*bb,.0056,cup,'couro' if ms=='tecido' else ms,6000)
            if temat:
                def lac(p):
                    q=inv(p); ax=np.abs(q[...,0]); d=np.full(ax.shape,9.,'f4')
                    for z,yy in((.050,.152),(.076,.149),(.102,.145),(.128,.139)): d=np.minimum(d,cap(np.stack([ax,q[...,1],q[...,2]],-1),(0,yy,z),(.046,yy-.014,z-.003),.0085))
                    return d
                malha('Atacador',lac,(O[0]-.08,.10,.05),(O[0]+.08,.2,.24),.0045,lambda v:np.tile(cat,(len(v),1)),'tecido',1500)
            usado|={p['i'] for p in sp}
        # ------- braços
        for s,ge,ga in((-1,'BracoE','AntebracoE'),(1,'BracoD','AntebracoD')):
            bp=[p for p in corpo if p['g'] in(ge,ga) and not p.get('novo')]; mao=[p for p in bp if MAO.match(p['n'])]; mm=next((p['m'] for p in bp if re.match('Luva',p['n']) and min(p['s'])>.09),None) or next((p['m'] for p in mao if p['n'].startswith('Mao')),mao[0]['m'] if mao else mt); mao=mao+[p for p in bp if re.match('Luva',p['n']) and min(p['s'])>.09]
            gr=[p for p in bp if p['f'] in('Capsula','CaixaRedonda','Cilindro','Esfera') and min(p['s'][0],p['s'][2])>.115 and all(p is not q for q in mao)]; cima=[p for p in gr if p['g']==ge]; baixo=[p for p in gr if p['g']==ga and p['l'][1]>-.12]
            vol=lambda p:np.prod(p['s'])*(2 if p['f']=='Capsula' else 1)*(3 if p['m']!=mm else 1); ext=max(cima,key=vol)['m'] if cima else mt; ant=max(baixo,key=vol)['m'] if baixo else ext; comp=ext==ant and ext!=mm
            a=math.radians(12*s); ca,sa=math.cos(a),math.sin(a); O=np.array([s*.262*kx,.95,0.],'f4'); inv=lambda p:np.stack([(p[...,0]-O[0])*ca+(p[...,1]-O[1])*sa,-(p[...,0]-O[0])*sa+(p[...,1]-O[1])*ca,p[...,2]],-1); w=np.clip((np.mean([p['s'][0] for p in cima])/.19 if cima else 1),.78,1.45); wa=np.clip((np.mean([p['s'][0] for p in baixo])/.15 if baixo else 1),.85,1.7); i=-s; ph=rng.uniform(0,6)
            def manga(p,fim):
                q=inv(p); x,y,z=q[...,0],q[...,1],q[...,2]; th=np.arctan2(z,x); lg=fim<-.24
                r=(.094*(.9+.1*w)+(.020*ss(-.02,-.2,y) if not lg else -.022*ss(-.05,-.33,y)*1)+.005*np.sin(3*th+y*26+ph)*ss(0,-.12,y)+(.0065*np.sin(y*62+1.6*np.sin(th+ph))*(np.exp(-((y+.2)/.05)**2)+ss(-.27,-.33,y)) if lg else .004*np.sin(y*75+2*np.sin(th*2))*ss(.02,-.06,y)))*1
                cyl=np.maximum((np.hypot(x,z*.98)-r)*.92,fim+.006*np.sin(2*th)-y); d=smin(smax(cyl,y+.03,.10),ell(q,(-s*.02,-.062,0),(.088*w**.5,.078,.098)),.05)
                if not lg: d=np.where(y<fim+.08,smax(d,-np.maximum(np.hypot(x,z*.98)-.084,y-fim-.075),.006),d)
                return d+.0028*np.exp(-((y-fim-.028)/.003)**2)
            def braco(p):
                q=inv(p); d=cap(q,(0,-.06 if ext==mm else -.1,0),(0,-.25,.004),.066*wa,.054*wa); d=smin(d,cap(q,(0,-.25,.004),(0,-.335,.008),.054*wa,.047*(1+(wa-1)*.4)),.02); return d
            def maos(p):
                q=inv(p); d=cap(q,(0,-.31,.007),(0,-.345,.008),.046,.045); d=smin(d,ell(q,(i*.006,-.385,.012),(.043,.062,.062)),.03)
                for z,c in((.056,.0),(.026,.008),(-.004,.006),(-.032,-.004)): m_=(i*.018,-.452-c,z+.004); d=smin(d,np.minimum(cap(q,(-i*.004,-.41,z),m_,.0205,.0195),cap(q,m_,(i*.044,-.468-c*.6,z+.002),.0195,.0165)),.007)
                return smin(d,np.minimum(cap(q,(i*.012,-.365,.05),(i*.02,-.405,.09),.023,.021),cap(q,(i*.02,-.405,.09),(i*.03,-.437,.092),.021,.017)),.014)
            bb=((O[0]-.24,.38,-.18),(O[0]+.24,1.06,.18)); fl=lambda m:(lambda v:np.tile(cor(m),(len(v),1))); 
            def cma(m,fim): a1,a2=cor2(m); return lambda v:(lambda y:np.where((np.abs(y-fim-.028)<.003)[:,None],a1*.7,a2+(a1-a2)*np.clip(.62+.38*ss(fim,.05,y),0,1)[:,None]))(inv(v)[:,1])
            tudo=ext==ant==mm
            if tudo: malha('Braco',lambda p:smin(smin(braco(p),maos(p),.02),ell(inv(p),(-s*.02,-.05,0),(.08*w**.5,.085,.085)),.05),*bb,.0058,fl(mm),MATP(mm),7000)
            else:
                malha('Mao',maos,(O[0]-.24,.38,-.12),(O[0]+.24,.7,.16),.0052,fl(mm),MATP(mm),4000)
                if comp: malha('Manga',lambda p:manga(p,-.335),*bb,.0058,cma(ext,-.335),MATP(ext),6000)
                else:
                    if ext!=mm or ext==mt: malha('Manga',lambda p:manga(p,-.205),*bb,.0058,cma(ext,-.205),MATP(ext),4500)
                    malha('Antebraco',braco,(O[0]-.24,.55,-.14),(O[0]+.24,1.0,.14),.0058,fl(ant),MATP(ant),3500)
            usado|={p['i'] for p in mao}|{p['i'] for p in gr}
        surf=lambda p:np.minimum(corp(p),np.minimum(anc(p),np.minimum(perna(p,1,None),perna(p,-1,None))))
        orS=lambda p:np.minimum(sdf(tr,p),np.min([sdf(q,p) for q in anca],0) if anca else 9)
        if id==94:   # veias de lava: barriga, costas e pernas (o peito fica com o fato queimado)
            br=lambda v:(lambda t:np.array([1,.22,.03])+(np.array([1,.74,.20])-np.array([1,.22,.03]))*t[:,None])(np.clip(-veia(v)/.006,0,1))
            for nm,y0,y1 in(('BrasaT',.505,.93),('Perna_brasa',.13,.50)): malha(nm,lambda q,y0=y0,y1=y1:smax(np.abs((corp if y0>.5 else surf)(q)-.001)-.004,np.maximum(np.maximum(veia(q)+.010*ss(.70,.93,q[...,1]),y0-q[...,1]),q[...,1]-y1),.002),(-.42*kx,y0-.02,-.30*kz),(.42*kx,y1+.02,.30*kz),.0050,br,'luz',7000)
        zs=np.linspace(.0,.5,400)
        for p in corpo:
            if p['i'] in usado: continue
            if p.get('novo') and p['g'].startswith(('Antebraco','Canela')): orig.append(p); usado.add(p['i']); continue
            s=p['s']; T=p['T']; dz=0
            tron=p['g'].startswith('Tronco') or p['g']=='raiz'
            if p['g']=='raiz' and p['f']!='Quad' and s[0]>.36 and s[2]>.2 and s[0]<tr['s'][0]-.015 and T[1]+s[1]/2>tr['T'][1]-tr['s'][1]/2+.02 and T[1]-s[1]/2>ybot-.02: usado.add(p['i']); continue   # cós escondido pela camisola
            if re.match('Antebraco',p['g']) and p['f']!='Quad':   # anéis, relógios, pulseiras: seguem a mão nova
                i_=0 if p['g'].endswith('E') else 1; sg=-1 if i_==0 else 1; a=math.radians(12*sg); l=p['l']; punho=l[1]>-.1
                q_=np.array([l[0]*(.8 if punho else .45),(-.29+(l[1]+.04)*.9) if punho else (-.385+(l[1]+.15)*.9),l[2]*(.85 if punho else .75)]); Rz=np.array([[math.cos(a),-math.sin(a),0],[math.sin(a),math.cos(a),0],[0,0,1]])
                q=dict(p); q['T']=Rz@q_+np.array([sg*.262*kx,.95,0]); q['s']=s*(np.array([.95,1,.95]) if punho and s[0]>.1 else np.array([.8,.8,.8])); orig.append(q); usado.add(p['i']); continue
            if tron and p['f']!='Quad' and s[0]>.38 and s[2]>.22 and s[1]<.16:   # cinta, bainha, faixa: acompanha o corpo
                a1=cor(p['m']); y0,y1=T[1]-s[1]/2,T[1]+s[1]/2; base=corp if T[1]>ybot+.0 else surf; malha(p['n'],lambda q,y0=y0,y1=y1,base=base:smax(base(q)-.011,np.maximum(y0-q[...,1],q[...,1]-y1),.008),(-.42*kx,y0-.03,-.28*kz),(.42*kx,y1+.03,.28*kz),.0062,lambda v,a1=a1:np.tile(a1,(len(v),1)),MATP(p['m']),3500); usado.add(p['i']); continue
            if p['g'].startswith('Tronco') and (re.match('Colete|Casaco|Sobretudo|Blazer|Jaqueta|Gibao',p['n']) or 'casaco' in p['m']) and p['f']=='CaixaRedonda' and s[0]>.36 and s[1]>.25 and s[2]>.22 and abs(T[2])<.06:   # colete/casaco por cima, aberto à frente
                a1,a2=cor2(p['m']); y0,y1=T[1]-s[1]/2,T[1]+s[1]/2+.04; malha(p['n'],lambda q,y0=y0,y1=y1:np.where((q[...,2]>0)&(np.abs(q[...,0])<.075+.05*ss(.8,1.0,q[...,1])),np.maximum(.02,np.abs(corp(q))),smax(surf(q)-.016 if y0<.5 else corp(q)-.016,np.maximum(y0-q[...,1],q[...,1]-y1),.012)),(-.45*kx,y0-.03,-.3*kz),(.45*kx,min(1.09,y1+.03),.3*kz),.0066,lambda v,a1=a1,a2=a2:a2+(a1-a2)*ss(.5,.86,v[:,1])[:,None],MATP(p['m']),9000); usado.add(p['i']); continue
            if tron and p['f'] in('CaixaRedonda','Cubo','Esfera','Capsula') and abs(T[2])<=.09 and s[2]>.2 and s[0]<tr['s'][0]-.01 and s[1]>.16 and T[1]>.6:   # camisa por dentro do casaco: só se vê à frente
                p=dict(p); s=s.copy(); s[2]=.05; s[0]=min(s[0],.17); s[1]=min(s[1],.44); p['s']=s; T=np.array([T[0],T[1],.16]); p['T']=T; p['f']='CaixaRedonda'
            rot=p['R']; fino=int(np.argmin(s)); nz=abs(rot[2,fino]) if p['f']!='Quad' else 1
            fr=np.sign(T[2]) if abs(T[2])>.09 else 0
            if tron and fr and p['f'] in('CaixaRedonda','Cubo') and nz>.8 and s[fino]<.055 and s[0]*s[1]>.0016 and s[0]<.4:   # painel: colado à roupa
                a1,a2=cor2(p['m']); Tq=T.astype('f4'); Rq=rot.astype('f4'); esp=.006+min(.02,s[fino]*.25); base=corp if T[1]>.53 else surf
                def pan(q,Tq=Tq,Rq=Rq,s=s,esp=esp,fr=fr,base=base): w=(q-Tq)@Rq; e=np.maximum(np.abs(w[...,0])-s[0]/2,np.abs(w[...,1])-s[1]/2); return np.where(q[...,2]*fr>.0,smax(np.abs(base(q))-esp,e,.006),.05)
                m_=max(s[0],s[1])*.75+.02; z0,z1=(0,.3*kz) if fr>0 else(-.3*kz,0)
                if malha(p['n'],pan,(T[0]-m_,T[1]-m_,z0),(T[0]+m_,T[1]+m_,z1),.0055 if m_>.06 else .0035,lambda v,a1=a1:np.tile(a1,(len(v),1)),MATP(p['m']),2500) is not None: usado.add(p['i']); p0=P[p['i']]; p0['pan']=(float(T[0]),float(T[1]),float(s[0]),float(s[1]),float(fr),float(esp)); continue
            if tron and fr:   # peça pequena: anda para a frente/trás com a superfície
                ln=np.stack([np.full(400,T[0]),np.full(400,T[1]),fr*zs],-1).astype('f4'); n_=surf(ln) if T[1]<.53 else corp(ln); o_=orS(ln); 
                if T[1]<.52 and abs(T[0])>.1: T=T*np.array([.8 if T[1]>.4 else fol,1,1]); ln[:,0]=T[0]; n_=surf(ln)
                if (n_<0).any() and (o_<0).any(): dz=fr*(zs[np.nonzero(n_<0)[0].max()]-zs[np.nonzero(o_<0)[0].max()]); dz=float(np.clip(dz,-.09,.09))
            q=dict(p); q['T']=T+np.array([0,0,dz]); orig.append(q); usado.add(p['i'])
    else:
        # criaturas e robôs: funde as peças grandes da mesma cor numa superfície só, com dobras/pelo
        g={}
        for p in corpo:
            if id in KUMA and re.match('Perna|Canela',p['g']): continue
            if p['f']!='Quad' and np.prod(np.abs(p['s']))>.0016 and min(p['s'])>.07: g.setdefault(p['m'],[]).append(p)
        for mm,ps in g.items():
            lo=np.min([p['T']-np.linalg.norm(p['s'])*.62*(1.4 if p['f'] in('Capsula','Cilindro') else 1) for p in ps],0)-.03; hi=np.max([p['T']+np.linalg.norm(p['s'])*.62*(1.4 if p['f'] in('Capsula','Cilindro') else 1) for p in ps],0)+.03
            mec=DEF.get(mm,{}).get('metal',0)>.3 or 'mecha' in mm; k=.014 if mec else .03 if id in(26,71,72) else .055; am=0 if mec else .0016; a1,a2=cor2(mm)
            roupa=re.search('gi|calc|tshirt|casaco|tecido|branco|preto|camis',mm) is not None; tipo='' if mec or roupa else 'pelo' if id in(1,44,45,27,73,74) else 'escama' if id in(5,26,71) else 'rocha' if id in(13,53,54) else ''
            def det(q):
                x,y,z=q[...,0],q[...,1],q[...,2]; th=np.arctan2(x,z)
                if tipo=='pelo': return .0045*np.sin(th*26+5*np.sin(y*13)+3*np.sin(z*31))*(.5+.5*np.sin(y*38+2.5*np.sin(th*7)))
                if tipo=='escama': a_=y*62; b_=(x*np.sign(z+.001)+z)*48; return -.0024*np.abs(np.sin(b_*.5+np.where(np.floor(a_/np.pi)%2==0,0,np.pi/2)))*np.abs(np.sin(a_))
                if tipo=='rocha': n_=np.sin(x*19+2.2*np.sin(y*13+z*7))+np.sin(y*21+2*np.sin(z*17+x*9))+np.sin(z*18+2.4*np.sin(x*15+y*8)); return .010*np.exp(-(n_/.22)**2)-.004*np.tanh(n_*2)
                return 0
            def f(q,ps=ps,k=k,am=am):
                d=np.full(q.shape[:-1],9.,'f4')
                for p in ps: d=smin(d,sdf(p,q),k)
                return d+det(q)+am*np.sin(q[...,0]*23+2*np.sin(q[...,1]*11))*np.sin(q[...,1]*29+2*np.sin(q[...,2]*13))
            malha('Corpo_'+mm,f,lo,hi,.0068 if tipo else .0075,lambda v,a1=a1,a2=a2,lo=lo,hi=hi:a2+(a1-a2)*np.clip(.35+.65*(v[:,1]-lo[1])/(hi[1]-lo[1]),0,1)[:,None],MATP(mm),22000 if tipo else 14000); usado|={p['i'] for p in ps}
    for p in P:
        if p['i'] not in usado: orig.append(p)
    pickle.dump(dict(nome=nome,malhas=SAI,orig=orig,todas=P,humano=humano,grupos=G,kx=float(kx) if humano else 1.,kz=float(kz) if humano else 1.),open(f'/home/claude/chars/{id}.pkl','wb')); print(id,nome,'humano' if humano else 'criatura',len(SAI),'malhas,',len(orig),'peças originais')
if __name__=='__main__':
    for i in sys.argv[1:]: faz(int(i))
