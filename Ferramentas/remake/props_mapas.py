"""21/12/2026 (noite) — MODELOS REAIS DOS ZIPS NOS MAPAS. Corre POR CIMA do JSON (marca 'pr'; tira o que pôs antes).

  Canyon / Canyon A-B : torres de vigia de madeira (faroeste) à beira da pista, de 70 em 70 m, alternando os lados.
  Minhocão            : prédios residenciais reais (4 alturas: 18, 29, 40 e 69 m) na 2.ª fila, atrás dos prédios de código.
Os modelos vêm de Ferramentas/remake/props_reais.py (objeto "g_kr:<nome>", frente = +Z). Uso: python3 props_mapas.py
"""
import json, math, os, random
import numpy as np
from scipy.spatial import cKDTree

PASTA = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'Assets', 'ITM_Jogo', 'Editor', 'Mapas')


class M:
    def __init__(s, nome):
        s.f = os.path.join(PASTA, nome + '.json'); s.d = json.load(open(s.f)); s.nome = nome
        s.d['objs'] = [o for o in s.d['objs'] if not o.get('pr')]
        A = np.array(s.d['amostras'], float).reshape(-1, 4); s.P = A[:, :3]; s.W = A[:, 3]; s.N = len(A)
        s.arv = cKDTree(s.P[:, [0, 2]])
        t = s.d['terreno']; s.t = t; n = t['res']
        s.H = np.frombuffer(open(os.path.join(PASTA, nome + '_altura.bytes'), 'rb').read(), '<u2').reshape(n, n).astype(float) / 65535 * (t['hmax'] - t['hmin']) + t['hmin']
        oc = [(o['p'][0], o['p'][2], 0.5 * math.hypot(o['s'][0], o['s'][2])) for o in s.d['objs'] if o['t'].split(':')[0] in ('g_caixa', 'g_cil', 'g_rocha', 'g_kr', 'casa') and o['s'][1] > 2]
        s.oc = np.array(oc) if oc else np.zeros((0, 3)); s.novos = []

    def chao(s, x, z):
        t = s.t; n = t['res']
        fx = np.clip((x - t['x0']) / t['tam'] * (n - 1), 0, n - 1.001); fz = np.clip((z - t['z0']) / t['tam'] * (n - 1), 0, n - 1.001)
        ix, iz = int(fx), int(fz); tx, tz = fx - ix, fz - iz; H = s.H
        return float((H[iz, ix] * (1 - tx) + H[iz, ix + 1] * tx) * (1 - tz) + (H[iz + 1, ix] * (1 - tx) + H[iz + 1, ix + 1] * tx) * tz)

    def dist(s, x, z):
        d, i = s.arv.query([x, z]); return d - s.W[i], i

    def livre(s, x, z, r):
        dp, _ = s.dist(x, z)
        if dp < r + 2.0: return False
        if len(s.oc) and np.any(np.hypot(s.oc[:, 0] - x, s.oc[:, 1] - z) < s.oc[:, 2] * 0.7 + r): return False
        return True

    def lado(s, i, lat):
        a, b = s.P[(i - 2) % s.N], s.P[(i + 2) % s.N]; f = np.array([b[0] - a[0], b[2] - a[2]]); f /= np.linalg.norm(f) + 1e-6
        dr = np.array([f[1], -f[0]]); w = s.W[i]
        return s.P[i, 0] + dr[0] * (w + lat), s.P[i, 2] + dr[1] * (w + lat)

    def por(s, nome, x, z, e, r, olhar_i):
        y = s.chao(x, z) - 0.2
        yaw = math.degrees(math.atan2(s.P[olhar_i, 0] - x, s.P[olhar_i, 2] - z))
        s.novos.append(dict(t='g_kr:' + nome, p=[round(x, 2), round(y, 2), round(z, 2)], r=round(yaw, 1), s=[e, e, e], c=0x888888, pr=1))
        s.oc = np.vstack([s.oc, [x, z, r]]) if len(s.oc) else np.array([[x, z, r]])

    def gravar(s):
        s.d['objs'] += s.novos; json.dump(s.d, open(s.f, 'w'), ensure_ascii=False)
        from collections import Counter
        print(s.nome, '+%d' % len(s.novos), dict(Counter(o['t'][5:] for o in s.novos)))


def torres(nome, passo_m=70):
    m = M(nome); passo = max(1, int(passo_m / 2)); lado = 1
    for i in range(passo // 2, m.N - 10, passo):
        for lat in (9, 12, 15):
            x, z = m.lado(i, lado * lat)
            if m.livre(x, z, 3.5):
                m.por('cy_torre_vigia', x, z, 1.0, 3.5, i)
                # caixotes e um barril (bobine) ao pé da torre
                rnd = random.Random(i)
                for k, pc in enumerate(['wb_caixa', 'wb_caixa_longa', 'wb_caixote', 'wb_caixa']):
                    a = rnd.uniform(0, 6.28); r = rnd.uniform(3.8, 5.5)
                    cx, cz = x + math.cos(a) * r, z + math.sin(a) * r
                    if m.livre(cx, cz, 0.9): m.por(pc, cx, cz, rnd.uniform(0.9, 1.2), 0.9, i)
                break
        lado = -lado
    m.gravar()


def predios(nome, seed=3):
    m = M(nome); rnd = random.Random(seed); tipos = ['cd_predio_a', 'cd_predio_a', 'cd_predio_b', 'cd_predio_b', 'cd_predio_c', 'cd_predio_d']
    for i in range(0, m.N, 14):
        for lado in (-1, 1):
            if rnd.random() < 0.6: continue
            for lat in (34, 42, 52, 64):
                x, z = m.lado(i, lado * lat)
                if m.livre(x, z, 13): m.por(rnd.choice(tipos), x, z, 1.0, 13, i); break
    m.gravar()


if __name__ == '__main__':
    torres('ITM_Canyon'); torres('ITM_CanyonAB', 90)
    predios('ITM_Minhocao')
