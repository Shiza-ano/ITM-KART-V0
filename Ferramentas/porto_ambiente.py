# v0.9u PORTO COM MAIS AMBIENTE (deixa de parecer a demo): por cima do JSON do Porto de 3 voltas (ITM_Porto) põe
#   · as encostas cheias de casario do Porto e de Gaia (casas estreitas em socalcos, viradas para o rio) e árvores
#   · festa de São João por cima da estrada: bandeirinhas de papel de todas as cores e balões (que brilham)
#   · roupa estendida de janela para janela por cima da estrada (no casario)
#   · esplanadas no cais com mesas, cadeiras e guarda-sóis, pipas de vinho do Porto empilhadas e candeeiros de ferro
#   · painéis de azulejo azul e branco
# Usa as ajudas do rio_brasil.py (marca br=1, pode correr-se outra vez). Uso: python3 Ferramentas/porto_ambiente.py
import math, os, random, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from rio_brasil import Mapa, rodar, COLIDE, BRILHA, METAL
from scipy.spatial import cKDTree

rng = random.Random(1123)
m = Mapa('ITM_Porto')
import json as _j
ex = m.d['extra'] if isinstance(m.d['extra'], dict) else _j.loads(m.d['extra'])
agua = float(ex.get('agua', 0.0))
existentes = [o for o in m.d['objs'] if o['t'] in ('casa_porto', 'cave', 'se', 'mosteiro', 'torre_clerigos', 'ponte', 'metro', 'predio')]
arv_ex = cKDTree([(o['p'][0], o['p'][2]) for o in existentes]) if existentes else None
t = m.t


def declive(x, z, e=4.0):
    gx = (m.chao(x + e, z) - m.chao(x - e, z)) / (2 * e); gz = (m.chao(x, z + e) - m.chao(x, z - e)) / (2 * e)
    return gx, gz


# ------------------------------------------------------------------ 1. casario nas encostas
casas = []; n = 0
for _ in range(9000):
    if n >= 620: break
    x = t['x0'] + rng.uniform(0.03, 0.97) * t['tam']; z = t['z0'] + rng.uniform(0.03, 0.97) * t['tam']
    y = m.chao(x, z)
    if y < agua + 2.5: continue
    dp, _ = m.dist_pista(x, z)
    if dp < 10: continue
    if arv_ex is not None and arv_ex.query([x, z])[0] < 9: continue
    if casas and min(math.hypot(cx - x, cz - z) for (cx, cz, _) in casas[-400:]) < 8.5: continue
    if len(m.ocup) and np.any(np.hypot(m.ocup[:, 0] - x, m.ocup[:, 1] - z) < m.ocup[:, 2] + 5): continue
    gx, gz = declive(x, z)
    if math.hypot(gx, gz) > 0.9: continue
    yaw = math.degrees(math.atan2(-gx, -gz)) if math.hypot(gx, gz) > 0.03 else rng.uniform(0, 360)   # a frente desce (vista para o rio)
    yaw = round(yaw / 15) * 15
    larg, fundo = rng.uniform(6, 9), rng.uniform(9, 12)
    hs = [m.chao(x + a, z + b) for a in (-larg / 2, larg / 2) for b in (-fundo / 2, fundo / 2)]
    base = min(hs) - 0.6
    alt = rng.choice([8, 10, 10, 13, 13, 16]) + (max(hs) - min(hs))
    m.novos.append(dict(t='casa_porto', p=[round(x, 2), round(base, 2), round(z, 2)], r=yaw, s=[round(larg, 2), round(alt, 2), round(fundo, 2)], c=rng.randrange(8), br=1))
    casas.append((x, z, yaw)); n += 1
print('  casario: %d casas' % n)
for _ in range(2500):   # árvores entre as casas (jardins e quintais)
    x = t['x0'] + rng.uniform(0.03, 0.97) * t['tam']; z = t['z0'] + rng.uniform(0.03, 0.97) * t['tam']
    y = m.chao(x, z)
    if y < agua + 2.5 or m.dist_pista(x, z)[0] < 8: continue
    if casas and min(math.hypot(cx - x, cz - z) for (cx, cz, _) in casas) < 7: continue
    if arv_ex is not None and arv_ex.query([x, z])[0] < 7: continue
    if rng.random() < 0.9: m.novos.append(dict(t='arvore', p=[round(x, 2), round(y - 0.2, 2), round(z, 2)], r=round(rng.uniform(0, 360)), s=[1, rng.uniform(0.8, 1.3), 1], c=0, br=1))

# ------------------------------------------------------------------ 2. São João por cima da estrada + roupa estendida
CORES_SJ = [0xe63946, 0xffd23f, 0x2fb34a, 0x2f6bea, 0xff6fb0, 0xffffff, 0xff8a1f]
todas = [(o['p'][0], o['p'][2]) for o in existentes] + [(c[0], c[1]) for c in casas]
arv_c = cKDTree(todas) if todas else None
passo = float(np.median(np.linalg.norm(np.diff(m.P[:, [0, 2]], axis=0), axis=1)))
cada = max(1, int(34 / passo)); nb = nr = 0
for i in range(cada // 2, m.N - 4, cada):
    w = m.W[i] + 2.4; y = m.P[i, 1]; yw = m.yaw(i)
    perto = arv_c is not None and len(arv_c.query_ball_point([m.P[i, 0], m.P[i, 2]], 26)) >= 3
    for sd in (-1, 1):
        x, z = m.lado(i, sd * w)
        m.g('cil', x, min(y, m.chao(x, z)) - 0.2, z, 0.16, 7.6 + max(0, y - m.chao(x, z)), 0.16, 0x3a3a3a, yw)
    alt = y + 7.0
    m.g('caixa', m.P[i, 0], alt, m.P[i, 2], 2 * w, 0.04, 0.04, 0x222222, yw)
    k_n = int(2 * w / 0.9)
    for k in range(k_n):
        lat = -w + (k + 0.5) * 2 * w / k_n
        x, z = m.lado(i, lat); queda = 0.6 * (1 - (lat / w) ** 2)
        m.g('caixa', x, alt - queda - 0.5, z, 0.55, 0.5, 0.02, CORES_SJ[(k * 3 + i) % len(CORES_SJ)], yw)   # papel recortado
        if k % 4 == 2:   # balão de São João (brilha ao fim da tarde)
            m.g('cil', x, alt - queda - 1.6, z, 0.55, 0.9, 0.55, CORES_SJ[(k + i) % len(CORES_SJ)], yw, BRILHA)
    nb += 1
    if perto and rng.random() < 0.6:   # roupa estendida (mais alta, entre as casas)
        alt2 = y + 9.2; yw2 = yw + rng.uniform(-12, 12)
        m.g('caixa', m.P[i, 0], alt2, m.P[i, 2], 2 * w + 2, 0.03, 0.03, 0xdddddd, yw2)
        for k in range(6):
            x, z = m.lado(i, -w + (k + 0.5) * 2 * w / 6)
            cor = rng.choice([0xffffff, 0x3a6ad8, 0xe63946, 0xffd23f, 0x9ad0f0, 0xf4a6c0])
            m.g('caixa', x, alt2 - rng.uniform(0.7, 1.1), z, rng.uniform(0.5, 0.9), rng.uniform(0.6, 1.0), 0.03, cor, yw2)
        nr += 1
print('  São João: %d cordões, %d estendais' % (nb, nr))

# ------------------------------------------------------------------ 3. cais: esplanadas, pipas, candeeiros, azulejo
cais = []
for i in range(0, m.N, 3):
    for sd in (-1, 1):
        lat = sd * (m.W[i] + rng.uniform(6, 10))
        x, z = m.lado(i, lat); y = m.chao(x, z)
        if agua + 0.3 < y < agua + 3.5 and m.livre(x, z, 3.5, 1.0): cais.append((i, sd, x, z))
rng.shuffle(cais)
ne = np_ = nc = 0
for (i, sd, x, z) in cais:
    if ne >= 8 and np_ >= 6 and nc >= 16: break
    f = m.frente(i); dr = np.array([f[1], -f[0]]) * sd; yw = math.degrees(math.atan2(-dr[0], -dr[1]))
    if not m.livre(x, z, 3.5, 1.0): continue
    y = m.chao(x, z)
    if ne < 8:
        for k in range(2):
            dx, dz = rodar(-1.6 + k * 3.2, 0, yw); mx, mz = x + dx, z + dz
            m.g('cil', mx, y, mz, 0.1, 0.74, 0.1, 0x30343a, yw, METAL)
            m.g('cil', mx, y + 0.74, mz, 0.8, 0.04, 0.8, 0xf2f2ec, yw)
            for sd2 in (-1, 1):
                cx, cz = rodar(sd2 * 0.7, 0, yw)
                m.g('caixa', mx + cx, y, mz + cz, 0.42, 0.45, 0.42, 0x8a5a32, yw)
                m.g('caixa', mx + cx * 1.3, y + 0.45, mz + cz * 1.3, 0.06, 0.5, 0.42, 0x8a5a32, yw)
            m.g('cil', mx, y + 0.78, mz, 0.06, 1.6, 0.06, 0xdddddd, yw)
            m.g('cone', mx, y + 2.3, mz, 2.6, 0.55, 2.6, 0xc8102e if k == 0 else 0xf2f2ec, yw)
        m.ocupar(x, z, 4); ne += 1
    elif np_ < 6:   # pipas de vinho do Porto deitadas, em pirâmide
        for k, (dx, dy) in enumerate(((-0.75, 0), (0.75, 0), (0, 1.1))):
            ox, oz = rodar(dx, 0, yw)
            m.g('cilh', x + ox, y + dy, z + oz, 1.2, 1.2, 1.7, 0x7a4a26, yw + 90, COLIDE if k < 2 else 0)
            m.g('cilh', x + ox, y + dy, z + oz, 1.24, 1.24, 0.12, 0x3a3a3a, yw + 90, METAL)
        m.ocupar(x, z, 2.5); np_ += 1
    else:
        m.novos.append(dict(t='candeeiro', p=[round(x, 2), round(y, 2), round(z, 2)], r=round(yw, 1), s=[1, 1, 1], c=0, br=1))
        m.ocupar(x, z, 1); nc += 1
print('  cais: %d esplanadas, %d pilhas de pipas, %d candeeiros' % (ne, np_, nc))
# painéis de azulejo em muros junto à estrada
na = 0
for i in rng.sample(range(10, m.N - 10), min(200, m.N - 20)):
    if na >= 8: break
    sd = rng.choice((-1, 1)); x, z = m.lado(i, sd * (m.W[i] + 6.0))
    if not m.livre(x, z, 3.2, 1.0): continue
    f = m.frente(i); dr = np.array([f[1], -f[0]]) * sd; yw = math.degrees(math.atan2(-dr[0], -dr[1])); y = m.chao(x, z)
    m.g('caixa', x, y, z, 6.6, 3.8, 0.6, 0xf2efe6, yw, COLIDE)
    fx, fz = rodar(0, 0.34, yw)
    m.painel('azulejo', x + fx, y + 0.4, z + fz, 6.0, 3.0, yw, 0xffffff)
    m.ocupar(x, z, 3.6); na += 1
print('  azulejos: %d' % na)
m.gravar()
