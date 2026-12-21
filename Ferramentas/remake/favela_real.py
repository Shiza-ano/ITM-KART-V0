"""21/12/2026 (noite) — CASAS REAIS NA FAVELA (Rio e Rio A-B). Corre POR CIMA do JSON (marca 'fr').

Troca parte das caixas 'casa' (feitas por código) pelas casas 3D dos zips do Augusto (props_reais.py):
casa de tijolo, casa com laje e estendal, casa com escada exterior e birosca "Mercado Silva".
As casas trocadas ficam guardadas em d['fr_tirados'] e voltam antes de cada corrida do script (dá para repetir).
A frente das casas novas fica virada para a pista. Uso: python3 Ferramentas/remake/favela_real.py
"""
import json, math, os, random
import numpy as np
from scipy.spatial import cKDTree

PASTA = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'Assets', 'ITM_Jogo', 'Editor', 'Mapas')
# nome: (largura x, fundo z, altura) em m (props_reais.py) e peso no sorteio
MOD = {'fv_casa_tijolo': ((4.63, 6.23, 6.0), 3), 'fv_casa_laje': ((3.88, 5.25, 7.0), 3),
       'fv_casa_escada': ((7.41, 6.2, 6.2), 2), 'fv_birosca': ((5.7, 5.02, 5.2), 1)}


def fazer(nome, seed, prob_perto=0.55, prob_longe=0.25):
    f = os.path.join(PASTA, nome + '.json'); d = json.load(open(f))
    d['objs'] = [o for o in d['objs'] if not o.get('fr')] + d.pop('fr_tirados', [])
    A = np.array(d['amostras'], float).reshape(-1, 4); P = A[:, :3]; Wd = A[:, 3]
    arv = cKDTree(P[:, [0, 2]])
    rnd = random.Random(seed)
    nomes = [k for k, (_, w) in MOD.items() for _ in range(w)]
    ficam, tirados, novos = [], [], []
    for o in d['objs']:
        if o['t'] != 'casa': ficam.append(o); continue
        x, y, z = o['p']; dd, i = arv.query([x, z]); dp = dd - Wd[i]
        if dp < 3 or rnd.random() > (prob_perto if dp < 40 else prob_longe): ficam.append(o); continue
        m = rnd.choice(nomes); (mx, mz, mh), _ = MOD[m]
        e = max(o['s'][0], o['s'][2]) / max(mx, mz)
        e = min(1.25, max(0.8, e))
        if dp < 0.5 * max(mx, mz) * e + 2.5: ficam.append(o); continue   # não pode tocar na pista
        # frente (+Z local) virada para o ponto da pista mais perto
        yaw = math.degrees(math.atan2(P[i, 0] - x, P[i, 2] - z))
        yaw = round(yaw / 90.0) * 90.0 if rnd.random() < 0.6 else yaw   # quase sempre alinhadas em quadrícula, como na favela
        novos.append(dict(t='g_kr:' + m, p=[round(x, 3), round(y - 0.15, 3), round(z, 3)], r=round(yaw, 2), s=[round(e, 3), round(e, 3), round(e, 3)], c=0x888888, fr=1))
        tirados.append(o)
    d['objs'] = ficam + novos; d['fr_tirados'] = tirados
    json.dump(d, open(f, 'w'), ensure_ascii=False)
    from collections import Counter
    print(nome, 'casas trocadas: %d de %d' % (len(novos), len(novos) + sum(1 for o in ficam if o['t'] == 'casa')), dict(Counter(o['t'][5:] for o in novos)))


if __name__ == '__main__':
    fazer('ITM_Favela', 7)
    fazer('ITM_RioAB', 8)
