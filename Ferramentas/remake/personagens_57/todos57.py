"""5.9 (30/12): TODAS as outras personagens. Construtor geral: cada peça leva o tecido/material que lhe pertence, roupa em camadas com dobras e costuras, cara cartoon aprovada, cabelo esculpido."""
import re,math,numpy as np
from trajes57 import *; from trajes57 import T,um,P57,CARA
import trajes57 as TJ, refaz; from penteado59 import *
FEM={15,57,58,25,69,70,29,77,78,30,32,79,38,89,90}
EXPR={}   # expressão da fotografia
for ids,e in(((7,17,18,20,24,29,30,31,32,33,37,48,49,61,62,63,64,65,70,77,78,79,80,87,88,91,92,93,57,58,96,35,83,84),'contente'),((10,38,89,90,25,43),'neutro'),((36,85,86,22,23,41,42,68,52,50),'malandro2'),((69,),'assustado'),((19,51),'contente')):
    for i in ids: EXPR[i]=e
LAB=dict(zip((57,58),(A(.86,.36,.38),)*2)); LAB.update({25:A(.62,.30,.26),69:A(.35,.22,.16),70:A(.92,.12,.16)})
IRIS={30,31,32,33,79,80,38,89,90}      # olhos com íris: ficam os deles
SEMROSTO={8,9,34,81,82,94,95,97,21,66,67}
def tom(m,p=None):
    lo,hi=m['lo'],m['hi']; q=np.array([(lo+hi)/2,(lo+hi)/2+A(0,(hi-lo)[1]*.3,0)],'f4'); return np.asarray(m['corf'](q))[1]
MAT_P=[(r'pele$|_pele|Mao$|Antebraco|Braco|Dorsal|Cintura|Abdominal','pele')]
def pano_de(id,nome,m):
    """tecido por peça: nome da peça + material + cor"""
    c=tom(m); mt=m['mat']; az=c[2]>c[0]*1.18 and c.max()>.12
    if mt=='pele': return 'pele'
    if mt=='metal': return 'metal'
    if mt=='luz': return 'luz'
    if mt=='borracha' or nome=='Sola': return 'borracha'
    if re.search('Cinto|Fivela|Pochete|Remendo|Skate|Guitarra|Mala',nome): return 'couroc' if mt=='tecido' else 'couro'
    if re.search('Placa|Cartao|Patch|Patrocinio|Numero|N3c|Escudo|Banda',nome): return 'plast'
    if re.search('Cetim|Gravata|LencoBolso|Laco',nome): return 'cetim'
    if re.search('Pelo|Arminho|Pompom',nome): return 'pelo'
    if mt=='liso': return {12:'couro',64:'latex2',43:'nylon',53:'gelo'}.get(id,'couro')
    if re.search('Gomo',nome): return 'nylon'
    if re.search('Blazer|Lapela|Smoking|Bata|Sobretudo|Colete|Saia|Prega|Anca',nome): return 'calca'
    return 'malha'
GANGA={0,10,29,77,78,37,87,88,48,15,57,58,39 if 0 else 0}
def corpo_humano(P,seq,d,id):
    kx=d.get('kx',1.); feito=set(); TRC={7:'cetim',18:'malha',31:'macacao',33:'macacao',80:'macacao',49:'felpa',88:'trico',87:'felpa',83:'felpa',58:'felpa',57:'calca',20:'nylon',65:'nylon',43:'nylon',64:'latex2',36:'calca',85:'calca',50:'calca',39:'calca',52:'calca',84:'calca',38:'calca',89:'felpa',90:'felpa',63:'calca',48:'calca',81:'calca',51:'couro',17:'couro',61:'veludo',25:'veludo',69:'veludo',70:'malha',42:'nylon',23:'nylon',96:'calca',94:'trapo',97:'trapo',95:'latex2',11:'felpa',24:'malha',32:'malha',30:'malha',79:'malha',21:'couro',66:'veludo',67:'metal'}
    m=um(seq,'Tronco'); RI=[q for q in d['orig'] if re.match('Risca(Ombro|Braco|Perna|Canela|Ante)',q['n'])]; L=P57().livres(m['f']) if m else {}; tt=TRC.get(id,'malha'); c1=0; mt=m['mat']; tt='pele' if mt=='pele' else 'metal' if mt=='metal' else tt; c1=A(.075,.075,.085) if id==10 else A(.97,.97,.96) if id in(7,39) else tom(m); LF=c1*.62 if c1.mean()>.25 else c1*1.9+.06
    CM=A(.80,.70,.55) if id==10 else None; curta=um(seq,'Antebraco') is not None; amp={'calca':.008,'couro':.012,'nylon':.013,'macacao':.012,'latex2':.004,'metal':0,'pele':0}.get(tt,.011)
    if 'corp' in L and tt not in('pele','metal'):
        outra=any(re.match('RK_(Blusao|Blazer|Smoking|Sobretudo|Bata|Capuz)|Casaco|Colete|HD_Gomo|RK_Gomo|Blusa',s['nome']) for s in seq)
        corp,yb,ft=tshirt(P,seq,c1,amp=amp*(.35 if outra else 1),tipo=tt); feito|={'Tronco','HD_Bainha'}
        M=Malha(); a=np.linspace(0,2*np.pi,160,endpoint=False)
        if not outra and tt!='latex2':
            for o in(.026,.036): M.pesponto(ft,np.stack([.33*kx*np.sin(a),np.full(160,yb+o),.24*np.cos(a)],1),LF,.013,.0085,.0015,fecha=True)
        for s in(1,-1): M.pesponto(corp,[(s*(.232+.02*math.sin(t*3.1))*kx,.985-.17*t,.10+.05*math.sin(t*3)) for t in np.linspace(0,1,20)],LF,.013,.0085,.0014)
        if tt!='latex2': P.geo('PespontoT',M,'linha',False)
        if tt in('malha','felpa','trico') and not outra and not any(re.search('Gola|Capuz|Lenco|Cachecol',p['n']) for p in d['orig'] if p['g']!='Cabeca' and p['n'] not in('Gola','HD_Gola')) : gola(P,corp,c1*.80 if c1.mean()>.12 else c1*1.6+.03,(.128,.118),.030,.012); P.tiragola=True
    if um(seq,'Manga') and tom(um(seq,'Manga')) is not None and um(seq,'Manga')['mat'] not in('pele','metal'):
        mg=um(seq,'Manga'); cm=tom(mg)
        try: mangas(P,seq,cm*1.06,tt if tt not in('metal','pele') else pano_de(id,'Manga',mg),amp*.95,linha=LF if curta and tt!='latex2' else None); feito.add('Manga')
        except Exception as e: print('mangas',id,e)
    ca=um(seq,'Calca'); curto=any(s['nome'].startswith('Perna_') for s in seq)
    if ca is not None and ca['mat'] in('tecido','liso') and not curto and id not in(94,95,97,21,66,67):
        c=tom(ca); jeans=id in GANGA or (c[2]>c[0]*1.2 and c.max()>.45 and id not in(20,)); tp='ganga' if jeans else tt if tt in('nylon','macacao','latex2') else 'calca'; lf=(.86,.55,.22) if jeans and c.mean()>.35 else tuple(np.clip(c*.62 if c.mean()>.3 else c*1.8+.08,0,1))
        cc=A(.40,.55,.82)*.95 if jeans and c.mean()>.6 else c; calca(P,seq,cc,tp,lf,dobrada=jeans and id in(10,29,77,78,48),amp=.011 if tp!='latex2' else .003,bolsos=tp in('ganga','calca')); feito.add('Calca')
    sp=um(seq,'Sapato'); cs=um(seq,'Sola')
    if sp is not None and id not in(94,95,97,21,66,67,7): 
        c=tom(sp); at=um(seq,'Atacador'); ca_=tom(at) if at is not None else c
        try: sapatos(P,seq,'camurca' if sp['mat']=='couro' and c.mean()>.5 else 'couro' if sp['mat']=='liso' else 'couroc',tuple(ca_ if at is not None else np.clip(c*1.6+.04,0,1)),tuple(np.clip(c*.7 if c.mean()>.4 else c*2+.1,0,1))); feito|={'Sola','Sapato','Atacador'}
        except Exception as e: print('sapatos',id,e)
    if id==10: casaco_aberto(P,seq,(.80,.70,.55),'camurca',.52,.085); feito|={'Casaco','Gola','Bolso','Casaco_17','Gola_18','Bolso_19'}
    if id==39:
        casaco_aberto(P,seq,(.075,.075,.085),'calca',.50,.060,.085,'cetim',(.05,.05,.06),am=.006,bainha=False,alt=.016); feito|={'RK_Smoking','RK_LapelaCetim'}
    if RI: riscas(P,seq,refaz.cor(RI[0]['m']))
    if id==82: seq=[dict(s,corf=um(seq,'Perna_rk_copa_azul')['corf']) if s['nome']=='Anca' else s for s in seq]
    DT=P57().dobra_torso
    for s in seq:
        n=s['nome']
        if n in feito or n.startswith('Cabelo'): continue
        t=pano_de(id,n,s); g=s['f']; am=0
        if n in('Tronco','Manga','Calca','Anca') and s['mat'] in('tecido','liso'): t=tt if tt not in('metal','pele') else t
        if re.match('RK_(Blazer|Sobretudo|Bata|Smoking|Blusao|BlazerDir|BlazerIate|ColeteS)|Casaco|Colete|TroncoRoupa',n) and s['mat']!='metal': am=.009; t='couro' if s['mat']=='liso' else {11:'felpa',10:'camurca',18:'nylon',81:'calca'}.get(id,'calca')
        if n.startswith('Perna_') and s['mat']=='tecido': t='canelado0' if id in(38,89,90,30,32,79) else tt if id in(94,97) else 'malha'; am=.0
        if n in('Saia','RK_Saia') or n.startswith('Prega'): t='calca' if id in(38,89,90) else 'veludo' if id in(25,69) else 'malha'
        f=(lambda q,g=g,am=am:g(q)-DT(q,am,.52,1.3)) if am else g
        P.sdf(n if n!='Tronco' else 'Camisola',f,s['lo']-.015*bool(am),s['hi']+.015*bool(am),min(.0055,s['vox']*.9),s['corf'],t)
def riscas(P,seq,c):
    """riscas desportivas coladas à manga e à perna (três finas de cada lado)"""
    M=Malha()
    for k in range(2):
        mg=um(seq,'Manga',k)
        if mg is None: continue
        g=P57().livres(mg['f'])['manga']; inv=P57().livres(g)['inv']; mf=mg['f']; s=1 if (mg['lo']+mg['hi'])[0]>0 else -1
        for o in(-.022,0,.022): Q=desinv(inv,A([(s*.10,y,o) for y in np.linspace(-.04,-.30,24)])); Q=cola(mf,Q,.010); M.tubo(Q,.0070,c,k=8,fora=grad(mf,Q),acha=.45)
    ca=um(seq,'Calca')
    if ca is not None:
        for s in(1,-1):
            for o in(-.022,0,.022): Q=cola(ca['f'],A([(s*.27,y,o+.01) for y in np.linspace(.50,.13,30)]),.011); M.tubo(Q,.0070,c,k=8,fora=grad(ca['f'],Q),acha=.45)
    P.geo('Riscas',M,'malha')
def corpele(d):
    p=next((p for p in d['todas'] if p['g']=='Cabeca' and re.match('Cabeca',p['n'])),None); return refaz.cor(p['m']),p
def cara(P,d,id):
    """rosto cartoon. devolve o que se tira das peças antigas"""
    if id in SEMROSTO: return ''
    pele,p=corpele(d); ol=[tuple(q['T']) for q in d['orig'] if re.match('Olho',q['n']) and q['g']=='Cabeca' and not re.search('Dino|Oculos',q['n'])]
    if len(ol)<2 and id not in IRIS: ol=OL
    ol=sorted(ol,key=lambda q:q[0]); so=next((q for q in d['orig'] if re.match('Sobrancelha',q['n'])),None); ce=refaz.cor(so['m']) if so else A(.12,.08,.06); iris=id in IRIS; e=EXPR.get(id,'contente')
    L=rosto57.rosto(e,pele,(p['T'],np.abs(p['s'])/2),ce,[] if iris else ol[:2] if len(ol)==2 else [ol[0],ol[-1]],lab=LAB.get(id,A(.93,.50,.52) if id in FEM and id not in LAB else None),fem=id in FEM,barba=id in(7,39),y0=1.262 if id not in(27,) else 1.2)
    if iris: L=[l for l in L if l[0] not in('Olhos','Brilhos')]
    if id==7: L=[l for l in L if l[0]!='Pera']
    rosto57.junta(P,L); t=rosto57.TIRA+('|RK_Bigode|RK_Cavanhaque|RK_Mosca' if id==39 else '')
    if iris: t=r'|^Cabeca|^Sorriso|^Dentes|^Boca|^Labio'
    return t
CAST=lambda *c:A(c)
def cabelo_de(P,seq,d,id):
    """que penteado leva cada uma; devolve o que se tira"""
    pele,pc=corpele(d); cc=(pc['T'],np.abs(pc['s'])/2)
    if id==96: comprido(P,A(.43,.27,.155),fundo=1.02,franja='meio',onda=.14,nb=24,amp=.020,atras=.99,frente=True); return ''
    c=next((s for s in seq if s['nome'].startswith('Cabelo') and 'barba' not in s['nome'] and 'luz' not in s['nome'] and 'brilho' not in s['nome']),None)
    if c is None: return ''
    m=re.sub('^Cabelo_','',c['nome']); ck=np.clip(refaz.cor(m)*1.0,0,1); ck=np.maximum(ck,A(.085,.068,.062))
    if id in(11,50,51): barba(P,ck*.92,cc); comprido(P,ck*1.05,fundo=.80,franja='meio',onda=.20,nb=24,amp=.022,atras=.78); return '|^Barba|^Pera|^Bigode|^Patilha'
    elif id in(57,): comprido(P,A(.86,.27,.12),fundo=.84,franja='lado',onda=.20,nb=26,amp=.020)
    elif id==69: comprido(P,A(.13,.10,.085),fundo=.76,franja='meio',onda=.10,nb=28,polo=(0,-.02),amp=.015,atras=.70); return '|^Veu|^Risca'
    elif id in(25,70): comprido(P,ck*1.15,fundo=.76,franja='meio',onda=.10,nb=28,polo=(0,-.02),amp=.015,atras=.70); return '|^Veu|^Risca'
    elif id==38: comprido(P,A(.93,.66,.27),fundo=.74,franja='franja',onda=.05,nb=30,amp=.016,linha=1.49,atras=.62)
    elif id in(89,90): comprido(P,A(.93,.66,.27) if id==89 else ck,fundo=.80,franja='franja',onda=.06,nb=30,amp=.016,linha=1.49,atras=.72)
    elif id==39: T_PAULO(P)
    elif id in(10,): curto(P,ck*1.05,'topete',18,polo=(.0,-.10),vol=.02,amp=.022,lados='rapado',torc=.5,pele=pele)
    elif id==18: curto(P,A(.80,.63,.30),'topete',22,polo=(.05,-.12),vol=.015,amp=.018,lados='rapado',torc=-.4,pele=pele)
    elif id==17: pontas(P,curto(P,ck*1.05,'franja',17,amp=.030,linha=1.515,vol=.02,bagunca=.20),ck*1.05,34,17,.22,.044,.060,1.)
    elif id==24: curto(P,ck*1.05,'lado',22,polo=(-.12,-.06),amp=.014); return '|^Risca|Brilhinho'
    elif id==7: curto(P,ck*1.05,'lado',24,polo=(-.12,-.06),amp=.013); return '|^Risca|^Franja|^Bigode'
    elif id in(36,85,86): curto(P,ck*1.05,'lado',20,polo=(-.12,-.08),amp=.020,vol=.025,bagunca=.10); return '|Palpebra|Sorrisinho'
    elif id in(37,87): pontas(P,curto(P,ck*1.1,'franja',19,polo=(.05,-.08),amp=.026,linha=1.52,vol=.015,bagunca=.14,torc=.35),ck*1.1,30,37,.24,.046,.038,.6)
    elif id==91: cachos(P,ck,230,True,.029,91,.020,1.535,pele=pele)
    elif id==93: cachos(P,ck,190,True,.034,93,.030,1.525,pele=pele)
    elif id==92: cachos(P,ck*1.08,210,False,.043,92,.040,1.50)
    elif id==19: cachos(P,A(.125,.084,.066),230,False,.036,19,.030,1.555)
    elif id==52: cachos(P,A(.125,.084,.066),250,False,.038,52,.032,1.53)
    else: existente(P,seq,.011,28)
    return ''
def T_PAULO(P): curto(P,A(.125,.098,.086),'franja',20,amp=.022,linha=1.485)
REG_H=[(r'Pelo|Pompom','pelo'),(r'Oculos|Aro|Haste|Ponte|Armacao','plast'),(r'Lente|Ecra|Mostrador','lente'),(r'Bone|Pala|Viseira|Touca|Gorro|Capuz|Hachimaki','bone'),(r'Pompom|Pelo|Arminho|GolaNeve|Barba|BigodeN','pelo'),(r'Capacete','esmalte'),(r'Elo|Corrente|Pendente|Anel|Brinco|Cruz|Fecho|Fivela|Medalha|Moeda|Poste|Botao|Fio(Curto|Longo|Ouro)?$|Perola|Estrela','metal'),(r'Capa|Veu|Asa|Pena','veludo'),(r'Mochila|Bolsa|Mala|Pochete|Tiracolo|Alca|Correia|Luva','couroc'),(r'Moldura|Bordado|Taco|Vassoura|Guitarra','madeira'),(r'Dente|Garra|Osso|Espinha','osso'),(r'Chifre|Espinho|Espigao','chifre'),(r'Mascara|Focinho','plast'),(r'Bigode|Sobrancelha|Patilha|Barba|Pestana','cabelo0'),(r'Gravata|Laco|Lenco','cetim'),(r'Cachecol','trico'),(r'Estampa|Emblema|Numero|Patch','plast')]
def hastes(P,d):
    """hastes dos óculos a contornar a cabeça até à orelha"""
    H=[p for p in d['orig'] if p['g']=='Cabeca' and re.match('(RK_)?Haste',p['n'])]
    if len(H)<2 or any('Bone' in p['n'] for p in H): return ''
    pc=corpele(d)[1]; h=lambda q:np.minimum(refaz.sdf(pc,q),ell(q,(0,1.35,0),(.37,.34,.34))); M=Malha(); c=refaz.cor(H[0]['m']); y=float(H[0]['T'][1])
    if y>1.50: return ''
    for s in(1,-1): X=[(s*.33*math.sin(a),y,.36*math.cos(a)) for a in np.linspace(.74,1.62,24)]; M.tubo(cola(h,A(X),.014),.0095,c,k=8,acha=1.)
    P.geo('Hastes',M,'plast'); return '|^(RK_)?Haste'
def saia(P,d):
    c=refaz.cor(next(p['m'] for p in d['todas'] if p['n']=='RK_Saia')); y0,y1=.27,.60
    def f(q): x,y,z=q[...,0],q[...,1],q[...,2]; th=np.arctan2(x,z); t=np.clip((y1-y)/(y1-y0),0,1); r=.225+.075*t**.8+.022*t*(np.abs(((th*20/(2*np.pi))%1)-.5)*2-.5)*2; d_=(np.hypot(x,z*1.22)-r)*.8; return np.maximum(np.maximum(d_,-(d_+.028)),np.maximum(y0-y,y-y1))
    P.sdf('Saia',f,(-.42,y0-.03,-.34),(.42,y1+.02,.34),.0055,lambda v:c*(.62+.5*np.abs(((np.arctan2(v[:,0],v[:,2])*20/(2*np.pi))%1)-.5)*2)[:,None],'calca')
def humano(id):
    def f(P,seq,d):
        P.tiragola=False; corpo_humano(P,seq,d,id); t=cara(P,d,id); t2=cabelo_de(P,seq,d,id)
        t2+=hastes(P,d)+('|RK_(Lente|Haste|PonteOculos)' if id==18 else '')
        if id in(89,90): saia(P,d); t2+='|^RK_Saia'
        tira='Costura|RK_Barriga$|^Risca(Ombro|Braco|Perna|Canela|Ante)|HD_Bainha|RK_Canelado|HD_Risca|HD_Atacador'+('|^Gola$|^HD_Gola$' if P.tiragola else '')+t+t2; 
        for p in d['orig']:
            if p['g']=='Cabeca' and re.match('Aro|Ponte|Haste|RK_(Aro|Lente|Haste|Ponte)',p['n']): p['T']=p['T']+A(0,0,.022)
            if p['g']=='Cabeca' and re.match('(RK_)?Haste',p['n']): p['T']=p['T']+A(.016*np.sign(p['T'][0]),0,0)
        return dict(tira=tira,sup=('Camisola',),reg=REG_H)
    return f
def original(id):
    def f(P,seq,d):
        t=cara(P,d,id) if id==2 else ''; R=REG_C[2] if id in(2,6) else [(r'Runa|Sigilo|Nucleo|Olho|Boca|Fogo|Brilho',None),(r'Capa|Farrapo|Tronco$|Abdomen','veludo'),(r'Chifre|Espinho|Espig|Garra|Dente|Pico','chifre'),(r'Sola','borracha'),(r'.','metal')]
        R=[(a,b) for a,b in R]+([(r'Tronco|Anca|Perna|Bota|Joelheira|Cinto|Bainha|Gola|Biqueira|Placa|Ombreira|Antebraco|Nucleo.','esmalte'),(r'Sola|Atacador','borracha')] if id in(2,6) else [])
        P.geo('Camisola',nada(),'malha'); return dict(tira='xxxx'+t,sup=('Camisola',),reg=R,pecas=d['todas'])
    return f
def nada(): M=Malha(); M.bola((0,.7,0),(.05,.05,.05),(0,0,0)); return M
def ginasio(P,seq,d):
    """Santos Gym: tronco e braços musculados fundidos numa pele só"""
    S=refaz.sdf; pl=cor('santos_pele'); tr=[p for p in d['todas'] if p['f']!='Quad' and (p['g'].startswith(('Tronco','Braco','Antebraco'))) and (p['m']=='santos_pele' or p['n'].startswith('Abdominal'))]
    def f(q):
        D=np.full(q.shape[:-1],9.,'f4')
        for p in tr: D=smin(D,S(p,q),.012 if re.match('Abdom|Dedo|HD_|Polegar',p['n']) else .030)
        return D
    P.sdf('Camisola',f,(-.62,.36,-.30),(.62,1.12,.32),.0058,fatia(0,pl),'pele'); calca(P,seq,tom(um(seq,'Calca')),'felpa',(.55,.56,.62),False,yb=.075,bolsos=True); sapatos(P,seq,'camurca',(.95,.95,.95),(.75,.55,.2)); t=cara(P,d,19); cachos(P,A(.125,.084,.066),230,False,.038,19,.030,1.555)
    dentro={p['i'] for p in tr}; pecas=[p for p in d['orig'] if p['g']=='Cabeca']+[p for p in d['todas'] if p['g'].startswith(('Tronco','Braco','Antebraco')) and p['i'] not in dentro]+[p for p in d['todas'] if p['g']=='raiz' and p['n']!='Anca']
    return dict(tira='Costura|HD_Bainha'+t,sup=('Camisola',),reg=[(r'Alca|Regata','malha'),(r'Cinto','couroc'),(r'Fita','felpa'),(r'Garrafa','plast'),(r'Punho','felpa'),(r'LinhaAlba','pele')]+REG_H,pecas=pecas)
# ---------------------------------------------------------------- criaturas, robôs e comida
def tipo_bicho(id,n,m):
    if id in(4,46): return 'ferro:.6' if 'metal' in n else 'latex' if 'pele' in n else 'sujo'
    if id in(2,6): return 'metal' if 'metal' in n or m['mat']=='metal' else 'esmalte'
    if id in(47,72): return 'osso' if 'osso' in n else 'couro'
    if id in(16,59,60): return 'pao' if re.search('pao|perna',n) else 'carne' if re.search('bife|cogumelo',n) else 'malha' if 'luva' in n else 'camurca'
    if id in(28,75,76): return 'choco' if 'choco' in n else 'crosta' if re.search('massa|bacalhau|perna',n) else 'guard' if 'guard' in n else 'malha' if 'branco' in n else 'camurca'
    if id in(26,71): return 'barriga' if 'barriga' in n else 'escama:g'
    if id in(27,73,74): return 'pena' if re.search('castanho|branco$|pelo',n) and 'blusao' not in n else 'couro' if 'garra' in n else 'couroc' if re.search('luva|blusao',n) else 'calca'
    if id==53: return 'gelo'
    if id==54: return 'cristal'
    if id==40: return 'metal' if 'metal' in n else 'couroc' if re.search('bota|luva',n) else 'veludo'
    if id==68: return 'pele' if 'pele' in n else 'lantejoula' if 'lantej' in n else 'veludo'
    return 'malha'
REG_C={2:[(r'Visor|Viseira|Luz|Nucleo|Lente',None),(r'Capacete|Placa|Ombreira|Auricular|Antena|Capa|Focinho|Cranio|Maxilar|Braco|Mao|Dedo|Polegar|Crista|Espinho|Garra','esmalte'),(r'Rebite|Parafuso|Propulsor|Escape$|Garra','metal'),(r'Dente','lente')],
 4:[(r'Dente|Costela|Osso|Endo|Orbita|Parafuso|Dobradica|Garra|Joelho|Cotovelo|Ombro|Punho|Espigao','ferro:.5'),(r'Pupila',None),(r'Laco','veludo'),(r'Fio|Cabo','borracha'),(r'Cabeca|Orelha|Maxilar|Dedo|Polegar|Braco','latex'),(r'Bainha|Gola','sujo'),(r'Cabelo|Caracol','cabelom')],
 16:[(r'Pao','pao'),(r'Bife|Fiambre|Linguica|Gordura','carne'),(r'Molho|Clara|Gema','molho'),(r'Queijo','queijo'),(r'Batata','crosta'),(r'Prato','lente'),(r'Antebraco|Braco|Perna|Canela','pao'),(r'Punho|Atacador','malha'),(r'Sola','borracha'),(r'Azeitona|Palito','plast')],
 28:[(r'Gota|Grao|Bico|Crosta|Pastel|Migalha','crosta'),(r'Catupiry|Escorre|Pingo','molho'),(r'Antebraco|Braco|Canela|Perna','crosta'),(r'Dobra|Folho|Guard','guard'),(r'Sola','borracha'),(r'Atacador|Risca','malha'),(r'Dentes|Lingua','lingua')],
 26:[(r'Membrana','couro'),(r'Asa','escama:p'),(r'Chifre|Garra|Presa|Unha|Bigode','chifre'),(r'Dente','osso'),(r'Barriga|Queixo','barriga'),(r'Iris|Olho|Pupila','olho'),(r'Boca|Narina','lente'),(r'Crista|Cauda|Espinho','escama:p'),(r'Cabeca|Focinho|Sobrolho|Mao|Dedo|Braco|Pata','escama:g')],
 27:[(r'Bico|Cera|Garra|Canela|Dedo|Escama','chifre'),(r'Olho|Pupila|Iris','olho'),(r'Pena|Cauda|Coroa|Nuca|Cabeca|Faixa|Sobrolho|Tufo|Antebraco|Braco|Pescoco','pena'),(r'OculosLente|Vidro','lente'),(r'Oculos|Aro','metal'),(r'Cachecol','trico'),(r'Bolso|Bainha|Fita|Bandolete','couroc'),(r'Bone|Chapeu|Quepe|Pala','bone'),(r'Emblema|Distintivo|Estrela','metal'),(r'Narina','lente')],
 53:[(r'Olho','olho'),(r'Nucleo$|Escorre|Fenda',None),(r'NucleoAnel','obsid'),(r'Espinho|Coroa','cristal'),(r'Boca|Narina','cabelo0'),(r'Ponto','osso'),(r'.','gelo')],
 40:[(r'Capuz|Capa','veludo'),(r'Chifre|Espigao','chifre'),(r'Mascara|Bracal|Fivela|Corrente|Debrum','metal'),(r'Fogo|Runa|Luz',None),(r'Dedo|Polegar|Punho|Cinto|Biqueira','couroc')],
 68:[(r'Pena','pena'),(r'Tiara|Medalha|Elo|Colar|Relogio','metal'),(r'Chinelo|Sola|Tira','borracha'),(r'Antebraco|Braco|Pe[DE]|Dedo|Polegar|Tornozelo','pele'),(r'Gola|Bainha|Punho|Manga','lantejoula')]}
REG_C.update({6:REG_C[2],46:REG_C[4],59:REG_C[16],60:REG_C[16],75:REG_C[28],76:[(r'Gota|Bico','choco'),(r'Grao|Migalha','plast')]+REG_C[28],71:REG_C[26],72:[(r'Membrana','couro'),(r'Iris|Olho|Pupila','olho'),(r'Boca|Narina','lente'),(r'.','osso')],73:REG_C[27],74:REG_C[27],54:[(a,'cristal' if b=='gelo' else b) for a,b in REG_C[53]],47:[(r'Oculos|Haste','plast'),(r'Lente|Narina|Boca','lente'),(r'FioOuro','metal'),(r'Bone|Pala|Botao','bone'),(r'.','osso')]})
def bicho(id):
    def f(P,seq,d):
        r=np.random.default_rng(id); DT=P57().dobra_torso; S=refaz.sdf; nomes=[]
        if id in(71,72):
            nv='rk_dr_verm' if id==71 else 'rk_osso'; cn=refaz.cor(nv); seq=[dict(m,nome='Corpo_'+nv+'2',corf=lambda v:np.tile(cn,(len(v),1))) if 'dr_azul' in m['nome'] else m for m in seq]
            for p in d['orig']:
                if 'azul' in p['m']: p['m']=nv
        for m in seq:
            n=m['nome']; g=m['f']; t='cabelom' if n.startswith('Cabelo') else tipo_bicho(id,n,m); f_=g; corf=m['corf']
            if id in(27,73,74) and n.startswith('Cabelo'): t='pena'
            if t in('sujo','couroc','calca') and not re.search('luva|bota',n): f_=lambda q,g=g:g(q)-DT(q,.011,.52,2.)
            if t=='crosta': f_=lambda q,g=g:g(q)-.0045*(np.sin(q[...,0]*61+3*np.sin(q[...,1]*37))*np.sin(q[...,1]*57+3*np.sin(q[...,2]*41))*np.sin(q[...,2]*59+2*np.sin(q[...,0]*33)))
            if t in('gelo','cristal'):   # facetas: planos partidos à volta da forma
                D=nrm(r.normal(size=(46,3))); ce=A((m['lo']+m['hi'])/2)
                f_=lambda q,g=g:g(q)-.012*(np.abs(np.mod((q@A(.62,.55,.56).astype('f4'))*9+1.3*np.floor((q@A(-.7,.3,.64).astype('f4'))*8),1)-.5)-.25)
            nomes.append(n); P.sdf(n,f_,m['lo']-.015,m['hi']+.015,max(.0060,float((m['hi']-m['lo']).max())/200),corf,t)
        tira='xxxx'
        if id in(2,): tira=cara(P,d,id)[1:]
        if id==68: tira=cara(P,d,id)[1:]+'|HD_Bainha'
        if id in(16,59,60,28,75,76): pass
        if id in(27,73,74):   # penas a sério na cabeça, no pescoço e na cauda
            cab=[p for p in d['orig'] if p['g']=='Cabeca' and re.match(r'Cabeca|Coroa$|Nuca|Faixa',p['n'])]; 
            fc=lambda q:np.minimum.reduce([S(p,q) for p in cab]); cf=lambda v:np.stack([refaz.cor(p['m']) for p in cab])[np.stack([S(p,np.asarray(v,'f4')) for p in cab]).argmin(0)]; ob=[p for p in d['orig'] if re.match('Olho|Bico|Cera|Oculos|RK_(Bone|Quepe|Chapeu|Band|Fita)|Sobrolho',p['n'])]; lv=lambda v:np.all([S(p,v.astype('f4'))>.020 for p in ob],0)
            lo=np.min([p['T']-np.abs(p['s']) for p in cab],0)-.02; hi=np.max([p['T']+np.abs(p['s']) for p in cab],0)+.02; q=espalha(fc,lo,hi,900,r,lv); M=Malha(); tufos(M,fc,cf,q,lambda p:A(0,-.8,-.7)+np.stack([p[:,0]*1.4,p[:,1]*0,p[:,2]*0],1),r,.075,.021,.0055,.13); P.geo('Penas',M,'tufo')
        return dict(tira=tira,sup=tuple(n for n in nomes if n.startswith('Corpo')),reg=REG_C.get(id,[]))
    return f
import pickle
for i in range(98):
    if i in T or i in(14,55,56): continue
    h=pickle.load(open(f'/home/claude/chars/{i}.pkl','rb'))['humano']; T[i]=ginasio if i==19 else original(i) if i in(2,6,21,66,67) else (humano if h else bicho)(i)
# ---------------------------------------------------------------- Kuma Sumo e Kuma Panda: o mesmo pelo do Kuma aprovado para teste
