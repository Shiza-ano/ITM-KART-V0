"""21/12/2026 — SÃO PAULO / MINHOCÃO (feedback: "os prédios do «Bora pra vitória» foram péssima ideia — prédio é prédio").
Os 113 prédios pretos com a pichação passam a prédios normais (textura de fachada, cores de SP) e os telhados de
todos os prédios ganham vida: caixas de água, casas das máquinas, antenas com luz vermelha e heliportos nos mais altos.
Corre por cima do JSON (marca 'mp'). Uso: python3 Ferramentas/remake/minhocao_predios.py
"""
import json, os, random
F = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'Assets', 'ITM_Jogo', 'Editor', 'Mapas', 'ITM_Minhocao.json')


def main():
    d = json.load(open(F)); d['objs'] = [o for o in d['objs'] if not o.get('mp')]
    rnd = random.Random(2112); novos = []; trocados = 0
    def g(t, x, y, z, sx, sy, sz, c, r=0.0): novos.append(dict(t=t, p=[round(x, 3), round(y, 3), round(z, 3)], r=round(r, 2), s=[round(sx, 3), round(sy, 3), round(sz, 3)], c=c, mp=1))
    for o in d['objs']:
        if o['t'] == 'g_caixa:grafite':
            o['t'] = 'g_caixa:fachada'; o['mp_era'] = 'grafite'; trocados += 1
        if o['t'] != 'g_caixa:fachada' or o['s'][1] < 15: continue
        x, y, z = o['p']; sx, sy, sz = o['s']; top = y + sy; r = o['r']
        if rnd.random() < 0.6:   # casa das máquinas + caixa de água
            g('g_caixa:betao', x + sx * 0.15, top, z, sx * 0.35, 3.2, sz * 0.3, 0x9a9a96, r)
            g('g_cil', x - sx * 0.2, top, z + sz * 0.15, 3.0, 3.6, 3.0, 0x7a8a96, r)
        if rnd.random() < 0.35:   # antena com luz de aviso
            g('g_cil', x, top, z - sz * 0.2, 0.3, 9 + rnd.random() * 8, 0.3, 0x4a4a50, r)
        if sy > 60 and rnd.random() < 0.5:   # heliporto
            g('g_cil', x, top + 0.1, z, min(sx, sz) * 0.7, 0.3, min(sx, sz) * 0.7, 0x3a3a40, r)
            g('g_cil', x, top + 0.42, z, min(sx, sz) * 0.45, 0.02, min(sx, sz) * 0.45, 0xf2c230, r)
    d['objs'] += novos
    json.dump(d, open(F, 'w'), ensure_ascii=False)
    print('Minhocão: %d prédios pretos -> fachada, +%d peças nos telhados' % (trocados, len(novos)))


main()
