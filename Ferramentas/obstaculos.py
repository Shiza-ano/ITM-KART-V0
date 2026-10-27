# Obstáculos (bolas gigantes que rolam de um lado ao outro da pista) em todos os mapas, sem exagerar: 2 por mapa,
# em troços a direito, longe da partida, das caixas, dos turbos e uma da outra. Cada mapa tem a sua bola.
# Corre DEPOIS dos geradores (o mapa_rio.py refaz o JSON do Rio). Uso: python3 Ferramentas/obstaculos.py
import json, math, os
import numpy as np

PASTA = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../Assets/ITM_Jogo/Editor/Mapas')
# mapa -> (tipo de bola, diâmetro, quantas)   tipos: 0 futebol 1 basquete 2 praia 3 neve 4 lua 5 papel 6 almôndega 7 pedregulho
MAPAS = {
    'ITM_Porto': (0, 3.8, 2), 'ITM_Favela': (2, 3.8, 2), 'ITM_Pizzaria': (6, 3.4, 2), 'ITM_Arena': (0, 4.0, 2),
    'ITM_Monaco': (2, 3.6, 2), 'ITM_Galactico': (4, 4.2, 2), 'ITM_Submerso': (7, 3.8, 2), 'ITM_Natal': (3, 4.0, 2),
    'ITM_Canyon': (7, 4.2, 2), 'ITM_Escritorio': (5, 3.6, 2), 'ITM_Nuvens': (3, 3.4, 2),
}

for nome, (tipo, diam, quantas) in MAPAS.items():
    f = os.path.join(PASTA, nome + '.json')
    d = json.load(open(f))
    d['objs'] = [o for o in d['objs'] if o['t'] != 'bola_gigante']
    A = np.array(d['amostras'], float).reshape(-1, 4); N = len(A)
    P, W = A[:, :3], A[:, 3]
    F = np.roll(P, -2, 0) - np.roll(P, 2, 0); F[:, 1] = 0; F /= np.linalg.norm(F, axis=1)[:, None]
    yaw = np.degrees(np.arctan2(F[:, 0], F[:, 2]))
    curva = np.abs((np.roll(yaw, -6) - np.roll(yaw, 6) + 180) % 360 - 180)
    rampa = np.abs(np.roll(P[:, 1], -6) - np.roll(P[:, 1], 6))
    evitar = [np.array(o['p']) for o in d['objs'] if o['t'] in ('caixa', 'rampa', 'arco')]
    bom = []
    for i in range(N):
        if not (0.15 * N < i < 0.9 * N): continue
        if curva[i] > 6 or rampa[i] > 1.2 or W[i] < 5.2: continue
        if any(np.linalg.norm((e - P[i])[[0, 2]]) < 22 for e in evitar): continue
        bom.append(i)
    escolhidos = []
    for k in range(quantas):
        alvo = int(N * (0.3 + 0.4 * k / max(1, quantas - 1)))
        cand = [i for i in bom if all(min(abs(i - j), N - abs(i - j)) > N * 0.2 for j in escolhidos)]
        if not cand: break
        i = min(cand, key=lambda c: abs(c - alvo))
        escolhidos.append(i)
        amp = max(1.0, float(W[i]) - diam * 0.5 - 0.4)
        if nome == 'ITM_Nuvens': amp *= 0.7     # sem muros: não atira ninguém lá para baixo à primeira
        d['objs'].append(dict(t='bola_gigante', p=[round(float(v), 3) for v in P[i]], r=round(float(yaw[i]), 2),
                              s=[diam, round(amp, 2), round(4.2 + k * 0.7, 2)], c=tipo | ((k * 37) << 8)))
    json.dump(d, open(f, 'w'), ensure_ascii=False)
    print('%-15s bolas em %s' % (nome, [round(i / N, 2) for i in escolhidos]))
