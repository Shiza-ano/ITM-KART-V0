# v0.9o CIRCUITOS COM ~1 KM: estica os circuitos curtos (Galactic War 754 m, Neve de Natal 771 m, Arena 848 m) até
# perto de 1 km. Tudo é esticado por igual em x e z à volta do centro — a pista, o terreno, as peças do cenário (posição
# e tamanho em x/z) — por isso as alturas continuam a bater certo e as peças grandes (bancadas, base espacial, casas)
# não se separam. Ficam IGUAIS: a largura da estrada, a altura das peças e tudo o que é de jogo (moedas, caixas,
# obstáculos, setas, arcos). Os circuitos compridos (Porto, Nuvens, Rio) NÃO se encolhem: os prédios iam para cima da
# estrada; esses precisam de um troço cortado à mão.
# Uso: python3 Ferramentas/circuitos_1km.py   (corre só uma vez: guarda o fator aplicado no JSON)
import json, os, numpy as np

PASTA = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../Assets/ITM_Jogo/Editor/Mapas')
ALVO = 1000.0
MAPAS = ['ITM_Galactico', 'ITM_Natal', 'ITM_Arena']
JOGO = {'moeda', 'caixa', 'chevron', 'bola_gigante', 'esmagador', 'bomba', 'comboio', 'poste', 'tnt', 'atalho', 'atalho_pt', 'arco', 'rampa',
        'dirigivel', 'candeeiro', 'palmeira', 'arvore', 'banco', 'carro', 'pneus', 'cristo'}

for nome in MAPAS:
    f = os.path.join(PASTA, nome + '.json')
    d = json.load(open(f))
    ex = json.loads(d['extra']) if d.get('extra') else {}
    if ex.get('esticado'):
        print(nome, 'já esticado (x%.3f)' % ex['esticado']); continue
    A = np.array(d['amostras'], float).reshape(-1, 4)
    L = float(np.sum(np.linalg.norm(np.diff(np.vstack([A[:, :3], A[:1, :3]]), axis=0), axis=1)))
    k = ALVO / L
    c = A[:, [0, 2]].mean(0)
    def esticar(x, z): return c[0] + (x - c[0]) * k, c[1] + (z - c[1]) * k
    for i in range(len(A)): A[i, 0], A[i, 2] = esticar(A[i, 0], A[i, 2])
    d['amostras'] = [round(float(v), 3) for v in A.ravel()]
    g = d['grelha']
    for i in range(0, len(g), 4): g[i], g[i + 2] = [round(float(v), 3) for v in esticar(g[i], g[i + 2])]
    for o in d['objs']:
        o['p'][0], o['p'][2] = [round(float(v), 3) for v in esticar(o['p'][0], o['p'][2])]
        t = o['t'].split(':')[0]
        if t not in JOGO and not t.startswith('malha') and len(o['s']) == 3:
            o['s'][0] = round(o['s'][0] * k, 3); o['s'][2] = round(o['s'][2] * k, 3)
    T = d['terreno']
    if T.get('res', 0) > 0:
        cx, cz = T['x0'] + T['tam'] / 2, T['z0'] + T['tam'] / 2
        ncx, ncz = esticar(cx, cz)
        T['tam'] = round(T['tam'] * k, 3); T['x0'] = round(ncx - T['tam'] / 2, 3); T['z0'] = round(ncz - T['tam'] / 2, 3)
    ex['esticado'] = round(k, 4)
    d['extra'] = json.dumps(ex, ensure_ascii=False)
    json.dump(d, open(f, 'w'), ensure_ascii=False)
    print('%s: %.0f m -> %.0f m (x%.3f)' % (nome, L, L * k, k))
