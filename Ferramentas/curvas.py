# Curvas feitas para o drift antigo (v0.6.4): abre e alarga as curvas mais apertadas dos mapas sem gerador
# (raio < 16 m). Alisa o traçado só à volta da curva (as pontas ficam no sítio), alarga a estrada até +2,5 m
# no vértice, baixa o terreno onde a estrada nova passou e tira o cenário que ficou em cima dela.
# Corre DEPOIS do mapa_rio.py e ANTES do obstaculos.py. Não repete num mapa já tratado (marca no "extra").
# Uso: python3 Ferramentas/curvas.py
import json, math, os
import numpy as np
from scipy.spatial import cKDTree

PASTA = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../Assets/ITM_Jogo/Editor/Mapas')
MAPAS = ['ITM_Porto', 'ITM_Favela', 'ITM_Pizzaria', 'ITM_Monaco', 'ITM_Canyon', 'ITM_Galactico']
RAIO_MIN = 16.0
NAO_MEXER = {'moeda', 'caixa', 'rampa', 'arco', 'dirigivel', 'mar', 'bola_gigante', 'edificio', 'cristo', 'cascata', 'parede', 'portal', 'suporte', 'luz_teto', 'cartaz', 'balao', 'metro', 'ponte', 'mosteiro', 'torre_clerigos', 'se', 'rabelo', 'cave'}

def raios(P):
    N = len(P); R = np.full(N, 1e9)
    for i in range(N):
        p0, p1, p2 = P[i - 4], P[i], P[(i + 4) % N]
        A = np.linalg.norm(p1 - p0); B = np.linalg.norm(p2 - p1); C = np.linalg.norm(p2 - p0)
        cr = abs((p1 - p0)[0] * (p2 - p0)[1] - (p1 - p0)[1] * (p2 - p0)[0])
        if cr > 1e-6: R[i] = A * B * C / (2 * cr)
    return R

def tratar(nome):
    f = os.path.join(PASTA, nome + '.json')
    d = json.load(open(f))
    ex = json.loads(d.get('extra') or '{}')
    if ex.get('curvas'): print('%-14s já tratado' % nome); return
    A = np.array(d['amostras'], float).reshape(-1, 4); N = len(A)
    P0 = A[:, [0, 2]].copy(); W0 = A[:, 3].copy()
    R = raios(P0)
    aperto = R < RAIO_MIN
    # janela de cada curva (+-14 amostras = +-28 m)
    peso = np.zeros(N)
    for i in np.where(aperto)[0]:
        for k in range(-14, 15):
            j = (i + k) % N
            peso[j] = max(peso[j], 0.5 + 0.5 * math.cos(math.pi * k / 14))
    if peso.max() == 0: print('%-14s sem curvas apertadas' % nome); return
    # Em vez de mexer no traçado: alarga a estrada PARA FORA da curva (o lado de dentro fica igual, porque é
    # onde costumam estar as paredes) -> o kart pode abrir mais o drift. Até +3 m no vértice.
    F0 = np.roll(P0, -4, 0) - P0; F1 = P0 - np.roll(P0, 4, 0)
    cruz = F1[:, 0] * F0[:, 1] - F1[:, 1] * F0[:, 0]
    Fn = np.roll(P0, -2, 0) - np.roll(P0, 2, 0); Fn /= np.linalg.norm(Fn, axis=1)[:, None]
    Dn = np.stack([Fn[:, 1], -Fn[:, 0]], 1)
    lado = np.sign(cruz)                       # +1: curva à esquerda -> fora é a direita (+D)
    # suaviza o lado (não pode trocar a meio de uma curva)
    lado = np.sign(np.convolve(np.concatenate([lado[-6:], lado, lado[:6]]), np.ones(13), 'same')[6:-6])
    extra = 3.0 * peso
    # não alarga contra paredes da pizzaria (parede/portal/edificio)
    paredes = [o for o in d['objs'] if o['t'] in ('parede', 'portal')]
    for o in paredes:
        x, y, z = o['p']; sx, sy, sz = o['s']
        r = math.radians(o['r']); vx = np.array((math.cos(r), -math.sin(r))); vz = np.array((math.sin(r), math.cos(r)))
        for i in np.where(extra > 0)[0]:
            borda = P0[i] + Dn[i] * lado[i] * (W0[i] + extra[i] + 1.3)
            q = borda - np.array((x, z))
            if abs(q @ vx) < sx / 2 + 0.5 and abs(q @ vz) < sz / 2 + 0.5: extra[max(0, i - 6):i + 7] = 0
    P = P0 + Dn * (lado * extra / 2)[:, None]
    W = W0 + extra / 2
    A[:, 0] = P[:, 0]; A[:, 2] = P[:, 1]; A[:, 3] = W
    d['amostras'] = [round(float(v), 3) for v in A.ravel()]
    R2 = raios(P)
    # terreno: baixa o que ficou acima da estrada nova
    t = d['terreno']
    if t.get('res', 0) > 0:
        n = t['res']
        fa = os.path.join(PASTA, nome + '_altura.bytes')
        H = np.fromfile(fa, '<u2').reshape(n, n).astype(float) / 65535 * (t['hmax'] - t['hmin']) + t['hmin']
        xs = t['x0'] + np.arange(n) * t['tam'] / (n - 1); zs = t['z0'] + np.arange(n) * t['tam'] / (n - 1)
        X, Z = np.meshgrid(xs, zs)
        arv = cKDTree(P)
        dist, idx = arv.query(np.stack([X.ravel(), Z.ravel()], 1))
        dist = dist.reshape(X.shape); idx = idx.reshape(X.shape)
        mexe = peso[idx] > 0
        alvo = A[idx, 1] - 0.35
        dentro = mexe & (dist < W[idx] + 3.0) & (H > alvo)
        H[dentro] = alvo[dentro]
        h = np.clip((H - t['hmin']) / (t['hmax'] - t['hmin']), 0, 1)
        (h * 65535).round().astype('<u2').tofile(fa)

    # cenário que ficou em cima da estrada nova (só perto das curvas mexidas)
    F = np.roll(A[:, :3], -2, 0) - np.roll(A[:, :3], 2, 0); F[:, 1] = 0; F /= np.linalg.norm(F, axis=1)[:, None]
    Dd = np.stack([F[:, 2], np.zeros(N), -F[:, 0]], 1)
    arv = cKDTree(P)
    def invade(o):
        x, y, z = o['p']; sx, sy, sz = o['s']
        r = math.radians(o['r']); ex = (math.cos(r), -math.sin(r)); ez = (math.sin(r), math.cos(r))
        nu = max(1, min(30, math.ceil(sx / 2))); nv = max(1, min(30, math.ceil(sz / 2)))
        for i in arv.query_ball_point([x, z], math.hypot(sx, sz) * 0.5 + W.max() + 2):
            if peso[i] <= 0: continue
            if y + max(sy, 0.5) < A[i, 1] - 0.25 or y > A[i, 1] + 4.5: continue
            for a in range(nu + 1):
                for b in range(nv + 1):
                    qx = x + ex[0] * ((a / nu - 0.5) * sx) + ez[0] * ((b / nv - 0.5) * sz)
                    qz = z + ex[1] * ((a / nu - 0.5) * sx) + ez[1] * ((b / nv - 0.5) * sz)
                    dx, dz = qx - A[i, 0], qz - A[i, 2]
                    if abs(dx * F[i, 0] + dz * F[i, 2]) < 1.6 and abs(dx * Dd[i, 0] + dz * Dd[i, 2]) < W[i] + 1.2: return True
        return False
    antes = len(d['objs'])
    tirados = {}
    novos = []
    for o in d['objs']:
        base = o['t'].split(':')[0]
        if base not in NAO_MEXER and invade(o):
            if base in ('chevron', 'candeeiro'):
                # placas e candeeiros: empurra-os para fora, junto com a berma nova
                i = arv.query([o['p'][0], o['p'][2]])[1]
                desl = Dn[i] * lado[i] * (extra[i] + 0.5)
                o['p'][0] = round(o['p'][0] + float(desl[0]), 3); o['p'][2] = round(o['p'][2] + float(desl[1]), 3)
                if not invade(o):
                    novos.append(o); continue
            tirados[base] = tirados.get(base, 0) + 1
            continue
        novos.append(o)
    d['objs'] = novos
    ex['curvas'] = 1
    d['extra'] = json.dumps(ex, ensure_ascii=False)
    json.dump(d, open(f, 'w'), ensure_ascii=False)
    print('%-14s curvas apertadas: %d · estrada até +%.1f m para fora · cenário tirado: %s' % (nome, int((peso > 0.99).sum()), extra.max(), tirados or '-'))

for m in MAPAS: tratar(m)
