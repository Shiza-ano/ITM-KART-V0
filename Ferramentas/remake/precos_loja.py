"""python3 Ferramentas/remake/precos_loja.py → REMAKE/LOJA_PRECOS.md. Lê os preços do código C# (não se escreve nada à mão)."""
import re,os
R=os.path.abspath(os.path.join(os.path.dirname(__file__),'../..')); S=R+'/Assets/ITM_Jogo/Scripts/'; T=lambda f:open(S+f,encoding='utf8').read()
gal,obr,gem,cla,loj,emo,gar,his=map(T,('ITMGalpao.cs','ITMObras.cs','ITMGemas.cs','ITMClasses.cs','ITMLoja.cs','ITMEmote.cs','ITMGaragemTeste.cs','ITMHistoria.cs'))
CORR=200   # vitória no NORMAL: 180 de prémio + ~20 apanhadas na pista
n=lambda v:f'{v:,}'.replace(',',' ')
cor=lambda p:f'{p/CORR:.1f}'.replace('.',',').replace(',0','')
O=[]; P=O.append
decos=[(a,b,int(c),d,int(e),'true' in (f or '')) for a,b,c,d,e,f in re.findall(r'new Deco\("(\w+)", "([^"]+)", (\d+), "([^"]*)", (\d), [\d.]+f(, true)?\)',gal)]
GR=['Oficina','Sala','Jogos','Parede e luz','Estrelas']
bl=obr[obr.index('Lista ='):obr.index('public static int Atual(')]; cats=re.split(r'\n            new\[\]\n',bl)[1:]; NC=['Estrutura','Paredes','Chão','Teto','Portão','Néon','Luz']
obras=[[(a,int(p),d) for a,p,d in re.findall(r'new Obra\("([^"]+)", "[^"]+", (\d+), "\w+", "\w+", "([^"]*)"\)',c)] for c in cats]
nomes=re.search(r'Nomes\s*=\s*\{(.*?)\};',emo,re.S).group(1); emotes=re.findall(r'"([^"]+)"',nomes); pe=int(re.search(r'PrecoEmote = (\d+)',loj).group(1))
NR=['Comum','Raro','Super raro','Épico','Mítico','Lendário','Celestial']
el=open(R+'/Assets/ITM_Personagens/Scripts/ITMElencoHD.cs',encoding='utf8').read()+''.join(open(R+'/Assets/ITM_Personagens/Scripts/'+f,encoding='utf8').read() for f in os.listdir(R+'/Assets/ITM_Personagens/Scripts') if f=='ITMElenco.cs')
m=re.search(r'string\[\] Nomes\s*=[^{]*\{(.*?)\};',el,re.S); NP=re.findall(r'"([^"]+)"',m.group(1)) if m else []
grupos=[[int(x) for x in g.split(',')] for g in re.findall(r'new\[\] \{ ([\d, ]+) \},\s*//',cla[cla.index('int[][] Grupos'):])]

rp=[NR0.index(x) for NR0 in [['Comum','Raro','SuperRaro','Epico','Mitico','Lendario','Celestial']] for x in re.findall(r'Raridade\.(\w+)',re.sub(r'//.*','',cla[cla.index('Raridade[] raridade'):cla.index('};',cla.index('Raridade[] raridade'))]))]
esp={int(x) for x in re.findall(r'personagem = (\d+)',his)}
skins=[(NP[k],NP[g[0]],rp[g[0]] if g[0]<len(rp) else 0,k in esp) for g in grupos for k in g[1:]]
rk=[int(x) for x in re.search(r'raridade =\s*\{([\d, ]+)\}',gar).group(1).split(',')]; kn=re.findall(r'new KartG\("([^"]+)", "(\w+)"',gar)
bio=[re.findall(r'"(\w+)"',x) for x in re.findall(r'karts = new\[\] \{([^}]*)\}',his)]; bn=re.findall(r'new Bioma[^"]*?nome = "([^"]+)"',his,re.S) or ['']*6
pk=[int(x) for x in re.search(r'PrecoKart = \{ ([^}]*)\}',gem).group(1).split(',')]
def pj(k):
    if kn[k][1]=='coroa': return 60
    if pk[rk[k]]<0: return -1
    for b,l in enumerate(bio):
        if kn[k][1] in l: i=l.index(kn[k][1]); i=i if len(l)>3 else (0 if i==0 else 3 if i==len(l)-1 else 2); return [6,10,16,26][i]+[4,6,8,12][i]*min(b,5)
    return pk[rk[k]]
P('# LOJA — o que se vende e quanto custa\n')
P('*Ficheiro feito por `python3 Ferramentas/remake/precos_loja.py`, que lê os preços do próprio jogo. Para mudar um preço: muda-se no C# e corre-se outra vez.*\n')
P('Conta usada: **uma vitória no NORMAL dá cerca de 200 moedas** (180 de prémio e umas 20 da pista). No Difícil são cerca de 310 e no Insano cerca de 450. As **joias** só se ganham a jogar: a história com todas as estrelas dá 310, as missões das personagens dão até 750 (25 por cada uma das 30), mais 1 por dia (desafios) e 3 por semana (evento). **Não há compras com dinheiro a sério.**\n')
sd=sum(d[2] for d in decos); so=sum(p for c in obras for _,p,_ in c); se=(len(emotes)-1)*pe; ss=[6+2*r for *_,r,e in skins if not e]; ks=[pj(k) for k in range(len(kn)) if kn[k][1]!='colegio' and pj(k)>0]
P('## Resumo\n\n| Separador | Artigos à venda | Paga-se com | Do mais barato ao mais caro | Tudo junto |\n|---|---|---|---|---|')
P(f'| Destaques | 8 por dia | os dois | 25% de desconto | muda à meia-noite |')
P(f'| Skins | {len(ss)} | joias | {min(ss)} a {max(ss)} | {n(sum(ss))} joias |')
P(f'| Karts | {len(ks)} | joias (ou de graça, a jogar) | {min(ks)} a {max(ks)} | {n(sum(ks))} joias |')
P(f'| Emotes | {len(emotes)-1} | moedas | todos a {pe} | {n(se)} moedas |')
P(f'| Móveis | {len(decos)} | moedas | {min(d[2] for d in decos)} a {n(max(d[2] for d in decos))} | {n(sd)} moedas |')
op=[p for c in obras for _,p,_ in c if p]; P(f'| Obras | {len(op)} | moedas | {min(op)} a {n(max(op))} | {n(so)} moedas |')
t=sd+so+se; P(f'\n**Comprar tudo o que é a moedas: {n(t)} moedas, ou seja, cerca de {t//CORR} vitórias no Normal** ou {t//450} no Insano.\n')
P('## O que NÃO se vende (de propósito)\n\n- **Personagens base:** ganham-se na história, uma por mapa.\n- **Karts:** ganham-se todos a jogar; as joias só servem para os ter antes do tempo. A Coroa compra-se por 60 joias e é precisa, no LENDA (cerca de 7 000 moedas), na última corrida.\n- **Troca de joias por moedas:** saiu na V2.1 a teu pedido e continua fora.\n')
P('## Móveis do galpão\n')
for g,nome in enumerate(GR):
    l=sorted([d for d in decos if d[4]==g],key=lambda d:d[2]); P(f'### {nome} ({len(l)} peças, {n(sum(d[2] for d in l))} moedas)\n\n| Peça | Moedas | Vitórias (Normal) | Nota |\n|---|---:|---:|---|'); [P(f'| {d[1].capitalize()}{" **(nova)**" if d[5] else ""} | {n(d[2])} | {cor(d[2])} | {d[3]} |') for d in l]; P('')
P('## Obras (compra-se uma vez, troca-se quando se quiser)\n')
for c,l in zip(NC,obras): P(f'### {c}\n\n| Opção | Moedas | Vitórias (Normal) | Nota |\n|---|---:|---:|---|'); [P(f'| {a.capitalize()} | {"grátis" if not p else n(p)} | {"—" if not p else cor(p)} | {d} |') for a,p,d in l]; P('')
P(f'## Emotes\n\nTodos a {pe} moedas (1,5 vitórias). O primeiro, {emotes[0].capitalize()}, é grátis.\n\n'+', '.join(e.capitalize() for e in emotes[1:])+'.\n')
P('## Skins (joias)\n\nPreço = 6 + 2 por cada degrau de raridade da personagem.\n\n| Raridade | Joias cada | Skins |\n|---|---:|---|')
for r in range(7):
    l=[a for a,b,q,e in skins if q==r and not e]
    if l: P(f'| {NR[r]} | {6+2*r} | {", ".join(l)} |')
e=[a for a,_,_,x in skins if x]; P(f'\nGanham-se na história, não se compram: {", ".join(e)}.\n' if e else '')
P('## Karts (joias, para quem não quer esperar)\n\n| Kart | Raridade | Joias | Onde se ganha de graça |\n|---|---|---:|---|')
for k in sorted(range(len(kn)),key=lambda k:pj(k) if pj(k)>0 else 999):
    if kn[k][1]=='colegio': continue
    b=[i for i,l in enumerate(bio) if kn[k][1] in l]; P(f'| {kn[k][0].capitalize()} | {NR[rk[k]]} | {"só a jogar" if pj(k)<0 else pj(k)} | capítulo {b[0]+1}{(" · "+bn[b[0]].capitalize()) if b and bn[b[0]] else ""} |' if b else f'| {kn[k][0].capitalize()} | {NR[rk[k]]} | {pj(k)} | eventos |')
fal=sum(ss)+sum(ks)
P(f'''
## Faz sentido? As contas

- **Moedas que a história dá:** 10 800 pelas 180 estrelas, 4 600 pelos 23 duelos, 4 200 pelos 7 bosses e uns 18 000 em prémios de corrida: cerca de 38 000, ganhando tudo à primeira (contas pelo código, não medidas a jogar).
- **Para onde vão:** a loja a moedas custa {n(t)} e as melhorias de UM kart Comum até LENDA cerca de 10 000. Por isso há sempre escolha: melhorar o kart ou arranjar o galpão.
- **Joias:** as skins todas custam {n(sum(ss))}. A história (310) e as missões (até 750) chegam para todas, com tempo.
- **O que eu punha em dúvida:** os emotes custam todos o mesmo. Uma hipótese é 200, 300 e 500.
''')
X='\n'.join(O)
for a in ('itm','jdm','v6','dj','tv','n.º','t-rex','mjc','leds'): X=re.sub(r'(?i)\b'+re.escape(a)+r'(?=\W)',{'t-rex':'T-Rex','n.º':'n.º','leds':'LEDs'}.get(a,a.upper()),X)
open(R+'/REMAKE/LOJA_PRECOS.md','w',encoding='utf8').write(X); print(len(decos),[len(o) for o in obras],len(emotes),len(skins),len(ss),len(kn),bn)
