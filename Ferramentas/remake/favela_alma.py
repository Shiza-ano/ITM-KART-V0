"""21/12/2026 — ALMA DA FAVELA (Rio e Rio A-B). Corre POR CIMA do JSON (marca 'fa' e tira o que pôs antes).

Põe os "gatos" de luz que faltavam: postes de betão com transformador e novelos de fio ao longo da estrada,
fios a cair do poste para as lajes das casas, fios de casa para casa e fios a atravessar a rua lá no alto
(sempre a mais de 5,5 m do asfalto). O resto da alma (mureta, plantas, cadeiras, escadas, grades, ar condicionado,
varandas, fibrocimento, biroscas) está no construtor (ITMDecor.CasaAlma) e entra sozinho em todas as casas.
Uso: python3 Ferramentas/remake/favela_alma.py
"""
import json, math, os, random
import numpy as np
from scipy.spatial import cKDTree

PASTA = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'Assets', 'ITM_Jogo', 'Editor', 'Mapas')


def fazer(nome, seed):
    f = os.path.join(PASTA, nome + '.json'); d = json.load(open(f))
    d['objs'] = [o for o in d['objs'] if not o.get('fa')]
    A = np.array(d['amostras'], float).reshape(-1, 4); P = A[:, :3]; Wd = A[:, 3]
    arv = cKDTree(P[:, [0, 2]])
    casas = [o for o in d['objs'] if o['t'] == 'casa']
    C = np.array([[o['p'][0], o['p'][2]] for o in casas]); arvC = cKDTree(C)
    rnd = random.Random(seed); novos = []

    def dist_pista(x, z):
        dd, i = arv.query([x, z]); return dd - Wd[i], i

    def topo(o): return o['p'][1] + o['s'][1] + 0.55

    def canto(o, alvo):   # canto da laje mais perto de um ponto
        a = math.radians(o['r']); ca, sa = math.cos(a), math.sin(a); best = None
        for sx in (-1, 1):
            for sz in (-1, 1):
                lx, lz = sx * o['s'][0] * 0.5, sz * o['s'][2] * 0.5
                x = o['p'][0] + lx * ca + lz * sa; z = o['p'][2] - lx * sa + lz * ca
                dd = math.hypot(x - alvo[0], z - alvo[2])
                if best is None or dd < best[0]: best = (dd, [round(x, 3), round(topo(o), 3), round(z, 3)])
        return best[1]

    def fio(a, b):
        # nunca baixo por cima da estrada: verifica 9 pontos do fio
        for k in range(1, 9):
            t = k / 9.0
            x, z = a[0] + (b[0] - a[0]) * t, a[2] + (b[2] - a[2]) * t
            y = a[1] + (b[1] - a[1]) * t - min(max(math.dist(a, b) * 0.08, 0.2), 1.6) * 4 * t * (1 - t)
            dp, i = dist_pista(x, z)
            if dp < 1.5 and y - P[i][1] < 5.5: return False
        novos.append(dict(t='fio', p=a, r=0.0, s=b, c=0, fa=1)); return True

    # 1) postes ao longo da estrada (de ~28 em ~28 m), só onde há casas ao lado
    postes = []
    passo = max(1, int(round(28 / max(0.5, float(np.median(np.linalg.norm(np.diff(P, axis=0), axis=1)))))))
    for i in range(0, len(P), passo):
        nxt = P[(i + 1) % len(P)]; fr = nxt - P[i]; fr[1] = 0; fr /= (np.linalg.norm(fr) + 1e-6)
        nrm = np.array([fr[2], 0, -fr[0]])
        lado = 1 if (i // passo) % 2 == 0 else -1
        q = P[i] + nrm * lado * (Wd[i] + 2.6)
        dc, j = arvC.query([q[0], q[2]])
        if dc > 13 or dc < 2.5: continue
        if dist_pista(q[0], q[2])[0] < 1.8: continue
        yaw = math.degrees(math.atan2(fr[0], fr[2]))
        y = float(P[i][1])
        o = dict(t='poste_gato', p=[round(float(q[0]), 3), round(y, 3), round(float(q[2]), 3)], r=round(yaw, 1), s=[1, 1, 1], c=0, fa=1)
        novos.append(o); postes.append((o, lado))
    # 2) do poste para 2–3 lajes e de poste para poste
    for k, (o, lado) in enumerate(postes):
        top = [o['p'][0], o['p'][1] + 8.2, o['p'][2]]
        for j in arvC.query_ball_point([o['p'][0], o['p'][2]], 16)[:6]:
            if rnd.random() < 0.55: fio(top, canto(casas[j], top))
        if k + 1 < len(postes):
            o2 = postes[k + 1][0]; t2 = [o2['p'][0], o2['p'][1] + 8.2, o2['p'][2]]
            if math.dist(top, t2) < 70: fio(top, t2)
    # 3) de casa para casa (perto da estrada)
    for i, o in enumerate(casas):
        if dist_pista(o['p'][0], o['p'][2])[0] > 45 or rnd.random() > 0.45: continue
        viz = [j for j in arvC.query_ball_point(C[i], 13) if j != i and math.dist(C[i], C[j]) > 5]
        if viz:
            j = rnd.choice(viz); a = canto(o, casas[j]['p']); fio(a, canto(casas[j], a))
    d['objs'] += novos
    json.dump(d, open(f, 'w'), ensure_ascii=False)
    print(nome, ':', len(postes), 'postes,', sum(1 for n in novos if n['t'] == 'fio'), 'fios')


if __name__ == '__main__':
    fazer('ITM_Favela', 21)
    fazer('ITM_RioAB', 22)
