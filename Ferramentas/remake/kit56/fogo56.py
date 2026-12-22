"""Corre depois do mapas56b.py: troca as labaredas facetadas (es_fogo) pelas labaredas com degradé (g_fogo)."""
import json,random
D='../../../Assets/ITM_Jogo/Editor/Mapas/ITM_%s.json'; r=random.Random(5)
for m in('Autodestruicao','Reentrada','RioLava'):
    d=json.load(open(D%m)); n=0
    for o in d['objs']:
        if o['t']=='g_kr:es_fogo': k=o['s'][0]; o.update(t='g_fogo',s=[round(1.9*k,2),round(3.4*k*r.uniform(.8,1.25),2),round(1.9*k,2)],c=33524266); n+=1
    json.dump(d,open(D%m,'w'),ensure_ascii=False); print(m,n)
