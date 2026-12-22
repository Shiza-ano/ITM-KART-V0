"""22/12 (noite): nada a voar. Mede o terreno à volta da base de cada peça (12 pontos) e enterra-a até ao ponto mais baixo; o que ficar numa encosta
a pique (casas e tendas com mais de 1,6 m de desnível, rochas que tivessem de descer mais de 70 %) sai do mapa.   python3 assenta56.py [mapas]"""
from mapa56 import *; import re,collections
NAT=re.compile(r'(rocha|serac|nv_bola|ev_pico|pedra|cristal|tronco|destroco|escombro|cacto|arbusto|flor|hortensia|arv|palm|pinh|cogumelo|osso|lapide|ruina)')
CASA=re.compile(r'(tenda|cabana|casa|predio|loja|armazem|igreja|miradouro|contentor|torre|abrigo|barraca)')
def faz(nome):
    d=json.load(open(MAPAS+nome+'.json')); t=d.get('terreno') or {}
    if not t.get('tam'): return
    c=C.abrir(nome); T=c.m.ter; P=c.P; tira=set(); mex=collections.Counter(); sai=collections.Counter()
    def alt(x,z): return float(T.altura(x,z))
    for k,o in enumerate(d['objs']):
        tp=o['t'].split(':'); n=o['t'][5:] if tp[0]=='g_kr' else tp[0]; x,y,z=o['p']; e=o['s'][0]
        if not(T.x0+4<x<T.x0+T.tam-4 and T.z0+4<z<T.z0+T.tam-4):
            continue
        if tp[0] in('g_monte','g_montneve'):
            r=max(o['s'][0],o['s'][2])*.46; H=o['s'][1]; ent=max(o['s'][0],o['s'][2])*.38; base=y-ent
        elif tp[0]=='g_kr' and (NAT.search(n) or CASA.search(n)) and os.path.exists(KR+'kr_'+n+'.bytes'):
            lo,hi=tam(n); r=max(hi[0]-lo[0],hi[2]-lo[2])*e*.42; H=(hi[1]-lo[1])*e; base=y+lo[1]*e
        else: continue
        q=[alt(x+r*math.cos(a*math.pi/6),z+r*math.sin(a*math.pi/6)) for a in range(12)]+[alt(x,z)]; mi,ma=min(q),max(q); falta=base-mi
        if falta<=.05: continue
        if base-ma>25: continue     # peça que voa de propósito (balões, ilhas)
        if CASA.search(n) and ma-mi>1.6*max(1,r/5): tira.add(k); sai[n]+=1; continue
        if tp[0]=='g_kr' and falta>H*.7: tira.add(k); sai[n]+=1; continue
        o["p"][1]=round(float(y-falta-.1),3); mex[n]+=1
        if tp[0]!='g_kr': o["s"][1]=round(float(H+falta),3)
    d['objs']=[o for k,o in enumerate(d['objs']) if k not in tira]; json.dump(d,open(MAPAS+nome+'.json','w'),ensure_ascii=False); print(nome,'enterradas',sum(mex.values()),dict(mex.most_common(6)),'| saíram',dict(sai.most_common(6)))
if __name__=='__main__':
    for n in sys.argv[1:] or ["ITM_"+q for q in "Evereste Descida CanyonAB Canyon RioLava Autodestruicao Reentrada EspectroAB Espectro Natal Batalha".split()]: faz(n)   # só mapas de natureza: as casas das cidades têm cave
