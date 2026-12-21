"""21/12/2026 — EVERESTE (feedback: "de dia é muito feio — os detalhes são formas com cores brancas, tira a vida toda").
· os 78 picos brancos lisos (cones de 18–48 m) passam a montanhas de rocha facetada (g_rocha com textura de rocha)
  com uma capa de neve texturada só no terço de cima e uma lasca de rocha ao lado
· as neves dos pinheiros e os blocos branco-azulados ganham textura (neve / gelo) em vez de cor lisa
Corre por cima do JSON (marca 'ev'). Uso: python3 Ferramentas/remake/evereste_dia.py
"""
import json, os, random, math
F = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'Assets', 'ITM_Jogo', 'Editor', 'Mapas', 'ITM_Evereste.json')


def main():
    d = json.load(open(F)); objs = []
    for o in d['objs']:   # repõe o que este script mudou antes
        if o.get('ev'): continue
        if o.get('ev_era'): o['t'], o['s'], o['c'] = o.pop('ev_era'), o.pop('ev_s', o['s']), o.pop('ev_c', o['c'])
        objs.append(o)
    d['objs'] = objs; rnd = random.Random(8848); novos = []; picos = 0
    for o in d['objs']:
        c = o['c'] & 0xffffff
        if o['t'] == 'g_cone' and o['s'][1] > 12 and sum((c >> k) & 255 for k in (0, 8, 16)) > 600:
            x, y, z = o['p']; w, h, w2 = o['s']
            o['ev_era'] = o['t']; o['ev_s'] = list(o['s']); o['ev_c'] = o['c']
            o['t'] = 'g_rocha:granito'; o['c'] = (o['c'] & ~0xffffff) | 0x9aa0aa; o['s'] = [round(w * 0.95, 3), round(h * 0.9, 3), round(w2 * 0.95, 3)]
            novos.append(dict(t='g_cone:neve', p=[x, round(y + h * 0.5, 3), z], r=round(rnd.uniform(0, 360), 1), s=[round(w * 0.5, 3), round(h * 0.4, 3), round(w2 * 0.5, 3)], c=0xffffff, ev=1))
            a = rnd.uniform(0, 2 * math.pi)
            novos.append(dict(t='g_rocha:granito', p=[round(x + math.cos(a) * w * 0.45, 3), y, round(z + math.sin(a) * w * 0.45, 3)], r=round(rnd.uniform(0, 360), 1),
                              s=[round(w * 0.45, 3), round(h * 0.35, 3), round(w * 0.4, 3)], c=0x8a8e96, ev=1))
            picos += 1
        elif o['t'] == 'g_cone' and c == 0xf4f8fc:
            o['ev_era'] = o['t']; o['t'] = 'g_cone:neve'
        elif o['t'] == 'g_caixa' and c in (0xe8f6ff, 0xcfe8ff) and o['s'][1] > 1:
            o['ev_era'] = o['t']; o['t'] = 'g_caixa:gelo'
    d['objs'] += novos
    json.dump(d, open(F, 'w'), ensure_ascii=False)
    print('Evereste: %d picos de rocha com neve, +%d peças' % (picos, len(novos)))


main()
