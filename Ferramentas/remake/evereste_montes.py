"""22/12: Evereste mais montanha e menos 'gerador': pedra + chapéu de neve -> pico com cristas (rocha e neve da mesma malha); cones cinzentos -> picos;
caixas de gelo -> seracs facetados. Corre por cima do JSON (pode repetir-se: só mexe no que ainda é antigo)."""
import json, os
f = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../Assets/ITM_Jogo/Editor/Mapas/ITM_Evereste.json')
d = json.load(open(f)); O = d['objs']; caps = {}
for o in O:
    if o['t'] == 'g_cone:neve': caps[(round(o['p'][0], 1), round(o['p'][2], 1))] = o
fora = set(); novos = []; n = [0, 0, 0]
def monte(o, p, s, cor):
    novos.append(dict(o, t='g_monte:rk_rocha', p=p, s=s, c=cor)); novos.append(dict(o, t='g_montneve:neve', p=p, s=s, c=0xFFFFFF))
for i, o in enumerate(O):
    t = o['t']
    if t == 'g_rocha:granito':
        c = caps.get((round(o['p'][0], 1), round(o['p'][2], 1)))
        if c:
            alt = c['p'][1] + c['s'][1] - o['p'][1]; monte(o, o['p'], [round(o['s'][0] * 1.75, 2), round(alt * 1.05, 2), round(o['s'][2] * 1.75, 2)], 0x9AA0AC); fora |= {id(o), id(c)}; n[0] += 1
    elif t == 'g_cone' and o['s'][1] > 12 and o['c'] == 9079442:
        monte(o, o['p'], [round(o['s'][0] * 1.7, 2), o['s'][1], round(o['s'][2] * 1.7, 2)], 0x8E94A2); fora.add(id(o)); n[1] += 1
    elif t == 'g_caixa:gelo' and o['c'] in (48822015, 47180031):
        o['t'] = 'g_gelo:gelo'; n[2] += 1
d['objs'] = [o for o in O if id(o) not in fora] + novos
json.dump(d, open(f, 'w'), ensure_ascii=False, separators=(',', ':')); print('picos de rocha', n[0], '· picos de cones', n[1], '· seracs', n[2])
