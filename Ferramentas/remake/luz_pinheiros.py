# 21/12 (noite): corre POR CIMA dos JSON (pode repetir-se): luz, nevoeiro da cor do céu pintado, estradas menos pretas,
# pinheiros de cones -> "pinheiro" (modelo a sério) e a aurora de tábuas do Natal sai (está no céu pintado).
import json,glob,os,collections
from ceus import T
P=os.path.join(os.path.dirname(__file__),'../../Assets/ITM_Jogo/Editor/Mapas/')
LUZ={ # solInt, ambiente, nevIni, nevFim (None = fica)
 'RioAB':(1.1,'6a78b8',None,None),'Monaco':(1.15,'6a76b4',None,None),'Espectro':(1.25,'7a5ca8',None,None),'EspectroAB':(1.3,'80508a',None,None),'BolsaCripto':(1.1,'56709c',None,None),
 'NeoPorto':(1.0,'6a52a0',None,None),'Paulista':(1.05,'626c96',None,None),'Minhocao':(1.05,'666c98',None,None),'Mecha':(1.0,'7688ac',None,None),'Autodestruicao':(1.5,'80504a',None,None),
 'Batalha':(2.4,'a08a88',None,None),'Arena':(2.0,'9a8ab4',None,None),'Canyon':(2.6,'b08c80',None,None),'RioLava':(2.1,'8a5a4a',None,None),'Liberdade':(1.9,'9a7470',None,None),'Galactico':(1.7,'6a609a',None,None),'Reentrada':(2.1,'7a5a8a',None,None),'Natal':(1.9,'8c9ccc',None,None)}
ESTRADA={'Canyon':'e8c8a4','CanyonAB':'f0d8b8','Batalha':'e0c0a0','Espectro':'c8b8e0','EspectroAB':'c8b0c8'}
for f in sorted(glob.glob(P+'*.json')):
    m=os.path.basename(f)[4:-5]; d=json.load(open(f)); e=d.get('extra'); txt=isinstance(e,str); e=json.loads(e) if txt and e else (e or {}); nota=[]
    if m in LUZ: e['solInt'],e['ambiente']=LUZ[m][:2]; nota.append('luz')
    if m in T:
        e['nevoeiroCor']=T[m]['hor']; e.pop('ceuHdri',None); nota.append('céu')
        if m=='Canyon' and 'sol' in T[m]: pass
    if m in ESTRADA: e['estradaCor']=ESTRADA[m]; nota.append('estrada')
    O=d['objs']; C=collections.defaultdict(list); fora=set(); novos=[]
    if m in('Natal','Evereste','Descida','TemploAura'):
        for i,o in enumerate(O):
            if o['t'].startswith('g_cone'): C[(round(o['p'][0],1),round(o['p'][2],1))].append(i)
        cil=collections.defaultdict(list)
        for i,o in enumerate(O):
            if o['t'].startswith('g_cil'): cil[(round(o['p'][0],1),round(o['p'][2],1))].append(i)
        for k,v in C.items():
            if len(v)<3 or max(O[i]['s'][0] for i in v)>14.5: continue   # a árvore de Natal grande fica
            base=min(O[i]['p'][1]-O[i]['s'][1]/2 for i in v); topo=max(O[i]['p'][1]+O[i]['s'][1]/2 for i in v)
            for i in cil.get(k,[]): base=min(base,O[i]['p'][1]-O[i]['s'][1]/2)
            fora.update(v); fora.update(cil.get(k,[])); novos.append(dict(t='pinheiro',p=[O[v[0]]['p'][0],round(base,3),O[v[0]]['p'][2]],r=0.0,s=[max(O[i]['s'][0] for i in v),round((topo-base)*1.08,3),1.0],c=1 if m in('Natal','Evereste') else 0))
    if m=='Natal':
        a=[i for i,o in enumerate(O) if o['t'].startswith('g_caixa') and o['p'][1]>70 and o.get('c',0)>>24&1]; fora.update(a); nota.append(f'{len(a)} tábuas da aurora fora')
    if fora: d['objs']=[o for i,o in enumerate(O) if i not in fora]+novos; nota.append(f'{len(novos)} pinheiros ({len(fora)} peças a menos)')
    if nota: d['extra']=json.dumps(e,ensure_ascii=False) if txt else e; json.dump(d,open(f,'w'),ensure_ascii=False,separators=(',',':')); print(m,', '.join(nota))
