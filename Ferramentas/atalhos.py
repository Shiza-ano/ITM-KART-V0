# Atalhos "só com turbo" (v0.6.4). Cada atalho é um caminho fora da pista:
#   rampa na berma da estrada -> VOO (só se fores mais depressa do que a velocidade máxima normal, ou seja, com turbo)
#   -> aterra -> caminho de terra a conduzir -> (às vezes outra rampa, essa para qualquer velocidade) -> volta à pista.
# No jogo: ITMAtalho (o voo é guiado, aterra sempre no sítio certo; quem vai devagar bate no muro).
# Corre DEPOIS do obstaculos.py. Uso: python3 Ferramentas/atalhos.py
import json, math, os
import numpy as np

PASTA = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../Assets/ITM_Jogo/Editor/Mapas')
NAO_MEXER = {'parede', 'portal', 'piscina_bolas', 'campo', 'rede', 'pista_vermelha', 'pavilhao', 'predio', 'passagem',
             'edificio', 'suporte', 'mar', 'ponte', 'arco', 'esmagador', 'bomba', 'comboio', 'poste', 'bola_gigante', 'luz_teto'}

# i0: amostra da rampa; lado: -1 esquerda / +1 direita; meio: pontos (x, z, modo) — modo do troço que ACABA nesse ponto
#   (1 = voo só com turbo, 0 = conduzir, 2 = voo a qualquer velocidade); i1: amostra onde volta à pista
ATALHOS = {
    # Neo Química Arena (v0.7): INVASÃO DE CAMPO — da linha lateral este salta as placas para dentro do relvado,
    # atravessa a grande área sul e salta outra vez as placas para a linha lateral oeste (corta a curva da baliza)
    'ITM_Arena': dict(i0=32, lado=1, meio=[(24.0, -44.0, 1), (-24.0, -44.0, 0), (-30.0, -40.0, 0)], i1=90),
    # Pizzaria: logo a seguir às caixas da descida (ainda com muro), salta por cima da piscina de bolas
    # e cai em cima da pista, do outro lado do laço ('i' = ponto da própria pista)
    'ITM_Pizzaria': dict(i0=350, lado=-1, meio=[('i', 420, 1)], i1=423),
    # Colégio: à saída do pavilhão salta a rede para dentro do campo, atravessa o relvado
    # e salta a rede do outro lado para a estrada do lado nascente
    'ITM_Colgaia': dict(i0=284, lado=1, meio=[(-26.0, 97.0, 1), (36.0, 84.0, 0), (50.0, 79.0, 0), (88.0, 66.0, 2)], i1=401),
}

# v0.9o: ATALHOS DESLIGADOS (o jogador pediu para tirar as rampas só com turbo): este script agora só os APAGA dos mapas
for nome in ATALHOS:
    f = os.path.join(PASTA, nome + '.json'); d = json.load(open(f))
    d['objs'] = [o for o in d['objs'] if o['t'] not in ('atalho', 'atalho_pt') and not o.get('atalho')]
    json.dump(d, open(f, 'w'), ensure_ascii=False)
ATALHOS = {}

for nome, a in ATALHOS.items():
    f = os.path.join(PASTA, nome + '.json')
    d = json.load(open(f))
    d['objs'] = [o for o in d['objs'] if o['t'] not in ('atalho', 'atalho_pt') and not o.get('atalho')]
    A = np.array(d['amostras'], float).reshape(-1, 4); N = len(A)
    P, W = A[:, :3], A[:, 3]
    F = np.roll(P, -2, 0) - np.roll(P, 2, 0); F[:, 1] = 0; F /= np.linalg.norm(F, axis=1)[:, None]
    Dn = np.stack([F[:, 2], np.zeros(N), -F[:, 0]], 1)        # direita
    seg = np.linalg.norm(np.roll(P, -1, 0) - P, axis=1); cum = np.concatenate([[0], np.cumsum(seg)])
    i0, i1 = a['i0'], a['i1']
    k0 = P[i0] + Dn[i0] * a['lado'] * (W[i0] - 1.7)
    # volta à pista: um pouco do lado de onde vem, e depois segue a direção da pista
    chegada = P[i1]
    fim = P[(i1 + 4) % N]
    pts = [(k0, 0)]
    for m in a['meio']:
        if m[0] == 'i': pts.append((P[m[1]].copy(), m[2]))
        else: pts.append((np.array([m[0], 0.0, m[1]]), m[2]))
    pts.append((chegada, 0))
    pts.append((fim, 0))
    # alturas: no chão dos mapas (y = 0 dentro do campo / da sala), a rampa e a volta à altura da pista
    for j, m in enumerate(a['meio']):
        if m[0] != 'i': pts[j + 1][0][1] = 0.0

    # tira a decoração do caminho (árvores, candeeiros, mesas, balões...), menos as peças grandes
    def no_caminho(p, folga):
        q = np.array(p, float)
        for (u, _), (v, _) in zip(pts[:-1], pts[1:]):
            uv = v - u; uv[1] = 0; L = np.linalg.norm(uv)
            if L < 0.01: continue
            t = np.clip(np.dot((q - u)[[0, 2]], uv[[0, 2]]) / (L * L), 0, 1)
            if np.linalg.norm((u + uv * t - q)[[0, 2]]) < folga: return True
        return False
    antes = len(d['objs'])
    tirados = {}
    novos = []
    for o in d['objs']:
        if o['t'] not in NAO_MEXER and no_caminho(o['p'], 5.5):
            # o que está NA estrada (caixas de itens, moedas da pista) fica; só sai o que está fora dela
            dist_pista = np.min(np.linalg.norm((P - np.array(o['p']))[:, [0, 2]], axis=1) - W)
            if dist_pista > 0.3 or o['t'] not in ('caixa', 'moeda'):
                tirados[o['t']] = tirados.get(o['t'], 0) + 1
                continue
        novos.append(o)
    d['objs'] = novos

    yaw0 = math.degrees(math.atan2(F[i0][0], F[i0][2]))     # v0.7.1: rampa no sentido da pista
    d['objs'].append(dict(t='atalho', p=[round(float(v), 3) for v in k0], r=round(yaw0, 2), s=[1.08, 0, 0], c=0))
    for j, (p, modo) in enumerate(pts[1:]):
        d['objs'].append(dict(t='atalho_pt', p=[round(float(v), 3) for v in p], r=0, s=[1, 1, 1], c=modo))
    # moedas pelo caminho de terra (prémio para quem arrisca)
    for (u, mu), (v, mv) in zip(pts[1:-2], pts[2:-1]):
        if mv != 0: continue
        L = np.linalg.norm((v - u)[[0, 2]])
        for t in np.arange(6, L - 3, 6):
            q = u + (v - u) * (t / L)
            d['objs'].append(dict(t='moeda', p=[round(float(q[0]), 3), 1.1, round(float(q[2]), 3)], r=0, s=[1, 1, 1], c=0, atalho=1))
    # tempo poupado (a ~38 m/s, com turbo)
    caminho = sum(np.linalg.norm((v - u)[[0, 2]]) for (u, _), (v, _) in zip(pts[:-2], pts[1:-1]))
    pista = (cum[i1] - cum[i0]) if i1 > i0 else cum[N] - cum[i0] + cum[i1]
    json.dump(d, open(f, 'w'), ensure_ascii=False)
    print('%-13s atalho %d -> %d: pista %.0f m, atalho %.0f m, poupa ~%.1f s · tirado %s' % (nome, i0, i1, pista, caminho, (pista - caminho) / 36.0, tirados))
