# Obstáculos temáticos em todos os mapas (v0.6.4), sem exagerar: 2-3 por mapa, em troços a direito,
# longe da partida, das caixas, dos turbos e uns dos outros.
#   bola    -> bola gigante que rola de um lado ao outro (ITMBolaGigante)
#   esmag   -> esmagador: duas cabeças desencontradas, há sempre um lado livre (ITMObstaculo)
#   bomba   -> cai do céu num círculo com contagem 3-2-1
#   comboio -> passagem de nível (luzes 3 s, cancelas, comboio a cada ~15 s)
#   postes  -> chicane de 4 obstáculos fixos alternados esquerda/direita
# Corre DEPOIS dos geradores e do curvas.py. Uso: python3 Ferramentas/obstaculos.py
import json, math, os
import numpy as np

PASTA = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../Assets/ITM_Jogo/Editor/Mapas')
# bolas: 0 futebol 1 basquete 2 praia 3 neve 4 lua 5 papel 6 almôndega 7 pedregulho
# esmag: 0 prensa de pizza 1 medusa 2 agrafador · bomba: 0 presente 1 raio 2 meteoro
# comboio: 0 metro do Porto 1 faroeste 2 carrinho de praia · postes: 0 manequim 1 pneus 2 boneco de neve
MAPAS = {
    'ITM_Porto':      [('comboio', 0), ('bola', 0)],
    'ITM_Favela':     [('bola', 2), ('comboio', 2), ('bola', 2)],
    'ITM_Pizzaria':   [('esmag', 0), ('bola', 6)],
    'ITM_Arena':      [('bola', 0), ('postes', 0)],
    'ITM_Monaco':     [('postes', 1), ('bola', 2)],
    'ITM_Canyon':     [('comboio', 1), ('bola', 7)],
    'ITM_Submerso':   [('esmag', 1), ('esmag', 1)],
    'ITM_Natal':      [('bomba', 0), ('postes', 2), ('bomba', 0)],
    'ITM_Escritorio': [('esmag', 2), ('bola', 5)],
    'ITM_Nuvens':     [('bomba', 1), ('bomba', 1)],
    'ITM_Galactico':  [('bomba', 2), ('bomba', 2)],
}
DIAM = {0: 3.8, 1: 3.6, 2: 3.8, 3: 4.0, 4: 4.2, 5: 3.6, 6: 3.4, 7: 4.2}
TIPOS = ('bola_gigante', 'esmagador', 'bomba', 'comboio', 'poste')

for nome, lista in MAPAS.items():
    f = os.path.join(PASTA, nome + '.json')
    if not os.path.exists(f): print('falta', nome); continue
    d = json.load(open(f))
    d['objs'] = [o for o in d['objs'] if o['t'] not in TIPOS]
    A = np.array(d['amostras'], float).reshape(-1, 4); N = len(A)
    P, W = A[:, :3], A[:, 3]
    F = np.roll(P, -2, 0) - np.roll(P, 2, 0); F[:, 1] = 0; F /= np.linalg.norm(F, axis=1)[:, None]
    Dn = np.stack([F[:, 2], np.zeros(N), -F[:, 0]], 1)        # direita
    yaw = np.degrees(np.arctan2(F[:, 0], F[:, 2]))
    passo = float(np.mean(np.linalg.norm(np.roll(P, -1, 0) - P, axis=1)))
    curva = np.abs((np.roll(yaw, -6) - np.roll(yaw, 6) + 180) % 360 - 180)
    rampa = np.abs(np.roll(P[:, 1], -6) - np.roll(P[:, 1], 6))
    evitar = [np.array(o['p']) for o in d['objs'] if o['t'] in ('caixa', 'rampa', 'arco', 'placa_turbo')]

    def livre(i, folga):
        return all(np.linalg.norm((e - P[i])[[0, 2]]) >= folga for e in evitar)

    escolhidos, feitos = [], []
    n = len(lista)
    for k, (tipo, estilo) in enumerate(lista):
        # quantas amostras seguidas têm de ser a direito (a chicane de postes ocupa ~40 m);
        # nos mapas com muitas curvas aceita-se cada vez mais curva até haver sítio
        comp = int(math.ceil((40 if tipo == 'postes' else 14) / passo))
        lim_rampa = 0.6 if tipo in ('comboio', 'esmag') else 1.2
        for lim_curva in (6, 10, 15, 22):
            bom = []
            for i in range(N):
                if not (0.15 * N < i < 0.9 * N - comp): continue
                seg = [(i + j) % N for j in range(comp)] if tipo == 'postes' else [(i + j) % N for j in range(-(comp // 4), comp // 4 + 1)]
                if max(curva[seg]) > lim_curva or max(rampa[seg]) > lim_rampa or min(W[seg]) < 5.2: continue
                if not livre(i, 22) or (tipo == 'postes' and not livre((i + comp) % N, 22)): continue
                if any(min(abs(i - j), N - abs(i - j)) <= N * 0.16 for j in escolhidos): continue
                bom.append(i)
            if bom: break
        alvo = int(N * (0.25 + 0.55 * k / max(1, n - 1)))
        cand = bom
        if not cand: print('  sem sítio para', tipo, 'em', nome); continue
        i = min(cand, key=lambda c: abs(c - alvo))
        escolhidos.append(i)
        p = [round(float(v), 3) for v in P[i]]; r = round(float(yaw[i]), 2); w = float(W[i])
        if tipo == 'bola':
            diam = DIAM[estilo]
            amp = max(1.0, w - diam * 0.5 - 0.4)
            if nome == 'ITM_Nuvens': amp *= 0.7     # sem muros: não atira ninguém lá para baixo à primeira
            d['objs'].append(dict(t='bola_gigante', p=p, r=r, s=[diam, round(amp, 2), round(4.2 + k * 0.7, 2)], c=estilo | ((k * 37) << 8)))
        elif tipo == 'esmag':
            d['objs'].append(dict(t='esmagador', p=p, r=r, s=[round(w, 2), 4.0 + 0.3 * k, round(0.37 * k, 2)], c=estilo))
        elif tipo == 'bomba':
            d['objs'].append(dict(t='bomba', p=p, r=r, s=[round(w, 2), 7.0 + k, round(0.5 * k, 2)], c=estilo))
        elif tipo == 'comboio':
            d['objs'].append(dict(t='comboio', p=p, r=r, s=[round(w, 2), 11.0 if estilo == 2 else 15.0, 0.3], c=estilo))
        elif tipo == 'postes':
            ent = max(1, int(round(11 / passo)))     # um a cada ~11 m
            for j in range(4):
                q = (i + 1 + j * ent) % N
                lado = -1 if j % 2 == 0 else 1
                pos = P[q] + Dn[q] * (lado * W[q] * 0.42)
                d['objs'].append(dict(t='poste', p=[round(float(v), 3) for v in pos], r=round(float(yaw[q]), 2), s=[1, 0, 0], c=estilo))
        feitos.append('%s@%.2f' % (tipo, i / N))
    json.dump(d, open(f, 'w'), ensure_ascii=False)
    print('%-15s %s' % (nome, ' '.join(feitos)))
