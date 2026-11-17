# DINO vs MAGMA (v0.9q, substitui o Escritório): um CAMPO DE BATALHA a sério entre as duas equipas.
#   OESTE = território DINO: selva pré-histórica (fetos gigantes, palmeiras, ossadas), o FORTE AZUL com bandeiras
#           cor-de-rosa, catapultas e ovos gigantes.
#   ESTE  = território MAGMA: terra queimada, rios de lava, a FORTALEZA DE OBSIDIANA, o VULCÃO a deitar fumo e canhões.
#   MEIO  = TERRA DE NINGUÉM: trincheiras com sacos de areia, crateras, arame farpado, carcaças a arder, colunas de fumo,
#           torres de vigia e a ponte sobre a trincheira grande. Ao fundo, um DINO e um MAGMA gigantes frente a frente
#           (postos em jogo pelo ITMMundoEspectro).
# Uso: python3 Ferramentas/mapa_batalha.py
import math, random, sys, os
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mapas_base import Pista, Mapa, Terreno, ruido2, BRILHA, COLIDE, METAL
from mapa_kit import Kit

rng = random.Random(4545)
PTS = [
    # TERRA DE NINGUÉM (partida, para norte)
    (0, 0, -120, 7.5), (2, 0, -80, 7.5), (-4, 0, -40, 7.5),
    # para OESTE: entra na selva do Dino
    (-36, 1, -10, 7.5), (-80, 2, -8, 7.5), (-120, 3, -30, 7.5), (-150, 3, -6, 7.5), (-146, 4, 36, 7.5),
    (-118, 3, 64, 7.5), (-80, 2, 60, 7.5),
    # volta ao meio pela PONTE da trincheira grande
    (-40, 3, 84, 7.0), (0, 4, 96, 7.0), (40, 3, 84, 7.0),
    # ESTE: terras queimadas do Magma, à volta do vulcão
    (84, 2, 70, 7.5), (128, 3, 80, 7.5), (156, 2, 44, 7.5), (140, 1, 6, 7.5), (156, 0, -34, 7.5), (128, 0, -70, 7.5),
    (86, 0, -64, 7.5), (60, 0, -96, 7.5),
    # regresso pela terra de ninguém
    (36, 0, -132, 7.5), (14, 0, -142, 7.5),
]
S = 1.3
PTS = [(x * S, y, z * S, w) for (x, y, z, w) in PTS]
P = Pista(PTS, passo=2.0, suave_y=12)
N = P.N
m = Mapa('ITM_Batalha', 'batalha', P, 4545)
m.extra = dict(ceu='tarde', camadas=['relva_escura', 'terra', 'rocha_vulcanica', 'lama'], muro='tabuas', muroCor='6a5a48',
               estradaCor='8a7a66', sol='ffa060', solInt=1.6, solAlt=14, solRumo=120, ambiente='7a6a70', nevoeiroCor='a08070',
               nevIni=120, nevFim=650, ceuTopo='5a5a9a', ceuChao='ff9a5a', ceuExposicao=0.9)
K = Kit(m, rng)
_idx, _faixa = K.idx, K.faixa_idx
K.idx = lambda x, z: _idx(x * S, z * S)
K.faixa_idx = lambda a, b, c, d: _faixa(a * S, b * S, c * S, d * S)
G, luz = K.G, K.luz
TRINCHEIRA_Z = 90 * S
LAVAS = ((60, 110, 230, 150), (170, -150, 240, -20), (92, -52, 140, -40), (180, 30, 230, 50))


def base(X, Z):
    h = -0.5 + 2.4 * ruido2(X, Z, 50, 31) + np.clip(np.hypot(X, Z) - 240, 0, 90) * 0.6
    # trincheira grande atravessada pela ponte (de este a oeste, no meio)
    h = h - 7.0 * np.exp(-((Z - TRINCHEIRA_Z) / 9.0) ** 2) * (np.abs(X) < 70 * S)
    # o vulcão do Magma (a este) e a colina do forte do Dino (a oeste)
    h = h + 55 * np.exp(-((X - 105 * S) ** 2 + (Z - 2 * S) ** 2) / (40.0 * S) ** 2)
    h = h + 8 * np.exp(-((X + 100 * S) ** 2 + (Z - 28 * S) ** 2) / (30.0 * S) ** 2)
    for (x0, z0, x1, z1) in LAVAS:   # leitos dos rios de lava
        dentro = (X > x0 * S) & (X < x1 * S) & (Z > z0 * S) & (Z < z1 * S)
        h = np.where(dentro, np.minimum(h, -3.2), h)
    return h


Terreno(m, base, margem=110, res=257, faixa=3.0, rampa=10.0, camadas_fn=None)


def terreno_cor(ter):   # oeste verde (selva), meio lama, este queimado
    C = np.zeros(ter.X.shape + (4,))
    X = ter.X
    a = np.clip((X + 30) / 60, 0, 1)   # 0 oeste, 1 este
    C[..., 0] = (1 - a); C[..., 2] = a
    C[..., 3] = np.exp(-(X / 35.0) ** 2) * 0.9
    k = ter.d - ter.w
    C[(k < 3)] = (0, 1, 0, 0)
    return C
m.ter.camadas = terreno_cor(m.ter)

# ================================================================== TERRITÓRIO DINO (oeste)
def feto(x, z, k=1.0):
    y = m.chao(x, z)
    if K.invade(x, z, 0, 4 * k, 4 * k, y, y + 5 * k): return
    for a in range(6):
        ang = a * 60 + rng.uniform(-15, 15)
        m.g('caixa', x + math.sin(math.radians(ang)) * 1.6 * k, y + 1.4 * k, z + math.cos(math.radians(ang)) * 1.6 * k, 0.5 * k, 0.15, 3.4 * k, rng.choice(['2f8a3a', '3fa24a', '2a7a34']), ang)
def palmeira(x, z, k=1.0):
    y = m.chao(x, z)
    if K.invade(x, z, 0, 3, 3, y, y + 12 * k): return
    for j in range(4): m.g('cil', x + j * 0.25, y + j * 2.6 * k, z, 0.7 * k, 2.8 * k, 0.7 * k, '7a5a3a')
    for a in range(7):
        ang = a * 51
        m.g('caixa', x + 1.0 + math.sin(math.radians(ang)) * 2.4 * k, y + 10.5 * k, z + math.cos(math.radians(ang)) * 2.4 * k, 0.8 * k, 0.2, 5 * k, '3f9a3a', ang)
for _ in range(900):
    x, z = rng.uniform(-260, -45) * S, rng.uniform(-150, 140) * S
    d, i = P.arvore.query([x, z])
    if P.W[i] + 3 < d < 75:
        feto(x, z, rng.uniform(0.7, 1.5)) if rng.random() < 0.6 else palmeira(x, z, rng.uniform(0.8, 1.3))
# FORTE AZUL do Dino na colina, com bandeiras cor-de-rosa
FX, FZ = -100 * S, 28 * S
fy = m.chao(FX, FZ)
def bandeira(x, z, y, cor, cor2, alto=12):
    G('cil', x, y, z, 0.5, alto, 0.5, 'd8d8dc', forcar=True)
    G('caixa', x + 2.6, y + alto - 3, z, 5, 3.2, 0.2, cor, forcar=True)
    G('caixa', x + 2.6, y + alto - 3, z + 0.12, 2, 1.2, 0.05, cor2, 0, BRILHA, forcar=True)
if not K.invade(FX, FZ, 0, 40, 40, fy - 2, fy + 20):
    Wf = 30
    for (dx, dz) in ((-1, -1), (1, -1), (-1, 1), (1, 1)):
        G('cil', FX + dx * Wf / 2, fy - 1, FZ + dz * Wf / 2, 7, 17, 7, '2f6bea', 0, COLIDE, forcar=True)
        G('cone', FX + dx * Wf / 2, fy + 16, FZ + dz * Wf / 2, 8.5, 6, 8.5, 'ff5aa0', forcar=True)
        bandeira(FX + dx * Wf / 2, FZ + dz * Wf / 2, fy + 21, 'ff5aa0', 'ffffff', 9)
    for (dx, dz, sx, sz) in ((0, -1, Wf, 2), (0, 1, Wf, 2), (-1, 0, 2, Wf), (1, 0, 2, Wf)):
        G('caixa', FX + dx * Wf / 2, fy - 1, FZ + dz * Wf / 2, sx, 11, sz, '2456c8', 0, COLIDE, forcar=True)
        for k in range(7):
            t = (k + 0.5) / 7 - 0.5
            G('caixa', FX + dx * Wf / 2 + (t * Wf if sz == 2 else 0), fy + 10, FZ + dz * Wf / 2 + (t * Wf if sx == 2 else 0), 2.4, 2, 2.4, '2f6bea', forcar=True)
    G('cil', FX, fy - 1, FZ, 10, 24, 10, '2f6bea', forcar=True)
    G('esf', FX, fy + 24, FZ, 9, 11, 9, 'f4f0e0', forcar=True)                                  # ovo gigante no topo
    G('esf', FX + 1, fy + 26, FZ + 4.2, 2, 2, 1, '2f6bea', forcar=True)
    bandeira(FX, FZ, fy + 29, 'ff5aa0', 'ffffff', 10)
# catapultas do Dino viradas para este
for (x, z) in ((-60 * S, -40 * S), (-70 * S, 30 * S), (-50 * S, 110 * S)):
    y = m.chao(x, z)
    if K.invade(x, z, 90, 6, 8, y, y + 6): continue
    G('caixa', x, y, z, 5, 1.2, 7, '6a4a2a', 90, COLIDE, forcar=True)
    G('caixa', x, y + 1.2, z, 0.6, 4, 0.6, '6a4a2a', 90, forcar=True)
    G('caixa', x + 2, y + 4.4, z, 6, 0.5, 0.6, '7a5a3a', 90 - 30, forcar=True)
    G('esf', x + 4.5, y + 6, z, 2.2, 2.6, 2.2, 'f4f0e0', forcar=True)
# ossadas de dinossauro
for (x, z) in ((-180 * S, -60 * S), (-200 * S, 80 * S)):
    y = m.chao(x, z)
    for k in range(9): G('cil', x + k * 2.2, y + 2 + math.sin(k * 0.7) * 1.2, z, 0.5, 0.5, 4.5 - abs(k - 4) * 0.4, 'f2ece0', 90, forcar=True)
    G('esf', x - 3, y + 2.5, z, 3, 2.2, 2.4, 'f2ece0', forcar=True)
luz(-100 * S, 12, 20 * S, 70, 1.6, '7ab0ff')

# ================================================================== TERRITÓRIO MAGMA (este)
LAVA = 'ff5a14'
for (x0, z0, x1, z1) in LAVAS:   # rios de lava (no leito escavado)
    m.g('caixa', (x0 + x1) / 2 * S, -2.9, (z0 + z1) / 2 * S, (x1 - x0) * S - 6, 0.4, (z1 - z0) * S - 6, LAVA, 0, BRILHA)
VX, VZ = 105 * S, 2 * S
vy = m.chao(VX, VZ)
m.g('cil', VX, vy - 2, VZ, 18, 2.5, 18, LAVA, 0, BRILHA)                                           # cratera a brilhar
for k in range(6):
    a = k * 1.047
    m.g('caixa', VX + math.cos(a) * 16, vy - 24, VZ + math.sin(a) * 16, 3, 24, 1.5, 'ff7a20', math.degrees(-a) + 90, BRILHA)
for k in range(10):   # coluna de fumo do vulcão
    m.g('esf', VX + k * 1.5, vy + 6 + k * 7, VZ + k * 0.8, 10 + k * 2, 8 + k * 1.5, 10 + k * 2, '4a4048' if k % 2 else '5a5058')
luz(VX, vy + 8, VZ, 90, 3.0, 'ff6a20')
# FORTALEZA DE OBSIDIANA do Magma
OX, OZ = 150 * S, 110 * S
oy = m.chao(OX, OZ)
if not K.invade(OX, OZ, 0, 40, 40, oy - 2, oy + 20):
    for (dx, dz) in ((-1, -1), (1, -1), (-1, 1), (1, 1)):
        G('pir', OX + dx * 15, oy - 1, OZ + dz * 15, 9, 22, 9, '1e1418', 0, COLIDE, forcar=True)
        G('caixa', OX + dx * 15, oy + 12, OZ + dz * 15 - 4.6 * dz, 1.2, 3, 0.4, 'ff6a1a', 0, BRILHA, forcar=True)
        bandeira(OX + dx * 15, OZ + dz * 15, oy + 21, 'ff6a1a', '2a1410', 9)
    for (dx, dz, sx, sz) in ((0, -1, 30, 2.5), (0, 1, 30, 2.5), (-1, 0, 2.5, 30), (1, 0, 2.5, 30)):
        G('caixa', OX + dx * 15, oy - 1, OZ + dz * 15, sx, 10, sz, '2a1c20', 0, COLIDE, forcar=True)
        G('caixa', OX + dx * 15.2, oy + 6, OZ + dz * 15.2, sx * 0.8 if sz < 3 else 0.3, 0.4, sz * 0.8 if sx < 3 else 0.3, 'ff6a1a', 0, BRILHA, forcar=True)
    G('pir', OX, oy - 1, OZ, 14, 30, 14, '1e1418', forcar=True)
    G('esf', OX, oy + 26, OZ, 4, 4, 4, 'ffb040', 0, BRILHA, forcar=True)
    luz(OX, oy + 20, OZ, 60, 2.5, 'ff7a30')
# rochas queimadas, chaminés de fogo e canhões do Magma virados para oeste
for _ in range(700):
    x, z = rng.uniform(45, 260) * S, rng.uniform(-160, 150) * S
    d, i = P.arvore.query([x, z])
    if not (P.W[i] + 3 < d < 70): continue
    y = m.chao(x, z)
    r_ = rng.random()
    if r_ < 0.55: G('esf', x, y - 0.5, z, rng.uniform(2, 5), rng.uniform(1.5, 4), rng.uniform(2, 5), rng.choice(['2a2226', '3a2c2a', '1e1a1c']), rng.uniform(0, 180))
    elif r_ < 0.8:
        G('cone', x, y, z, 2.4, 4, 2.4, '2a2226'); G('cone', x, y + 3.6, z, 1.2, 2.5, 1.2, 'ff8a20', flags=BRILHA, forcar=True)
    else:
        if K.invade(x, z, -90, 3, 6, y, y + 3): continue
        G('caixa', x, y, z, 3, 1.6, 4, '2a2a30', -90, COLIDE); G('cilh', x - 2.5, y + 1.8, z, 1.1, 1.1, 5, '1a1a20', -90, forcar=True)

# ================================================================== TERRA DE NINGUÉM (meio)
for _ in range(26):   # crateras e fumo
    x, z = rng.uniform(-40, 40) * S, rng.uniform(-150, 60) * S
    d, i = P.arvore.query([x, z])
    if d < P.W[i] + 6: continue
    y = m.chao(x, z)
    G('cil', x, y - 0.4, z, rng.uniform(7, 13), 0.6, rng.uniform(7, 13), '2a2420')
    if rng.random() < 0.35:
        for k in range(5): m.g('esf', x + k * 0.8, y + 3 + k * 4.5, z, 4 + k * 1.2, 3.5 + k, 4 + k * 1.2, '5a5458')
for _ in range(60):   # sacos de areia, arame farpado e carcaças
    x, z = rng.uniform(-45, 45) * S, rng.uniform(-150, 70) * S
    d, i = P.arvore.query([x, z])
    if not (P.W[i] + 3 < d < 30): continue
    y = m.chao(x, z); r_ = rng.random(); yaw = rng.uniform(0, 180)
    if r_ < 0.45:
        for k in range(5):
            for c in range(2): G('esf', x + (k - 2) * 2.2 + c * 1.1, y + c * 1.1, z, 2.4, 1.3, 1.5, 'b8a070', yaw, forcar=True)
    elif r_ < 0.75:
        for k in range(4):
            G('cil', x + k * 3, y, z, 0.3, 2.4, 0.3, '6a6a70', forcar=True)
        G('cil', x + 4.5, y + 1.8, z, 0.12, 4.5, 0.12, '8a8a90', 90, forcar=True)
    else:
        if K.invade(x, z, yaw, 4, 6, y, y + 3): continue
        G('caixa', x, y, z, 4, 2.2, 6, rng.choice(['3a4a3a', '4a3a30']), yaw, COLIDE)
        G('cone', x, y + 2, z, 2.4, 3.6, 2.4, 'ff7a1a', flags=BRILHA, forcar=True)
# torres de vigia (azul do lado do Dino, laranja do lado do Magma)
for (x, z, c) in ((-45 * S, -100 * S, '2f6bea'), (-40 * S, 40 * S, '2f6bea'), (45 * S, -30 * S, 'ff6a1a'), (50 * S, 40 * S, 'ff6a1a')):
    y = m.chao(x, z)
    if K.invade(x, z, 0, 5, 5, y, y + 12): continue
    for (dx, dz) in ((-1.5, -1.5), (1.5, -1.5), (-1.5, 1.5), (1.5, 1.5)): G('cil', x + dx, y, z + dz, 0.4, 10, 0.4, '6a4a2a', forcar=True)
    G('caixa', x, y + 10, z, 5, 0.5, 5, '6a4a2a', forcar=True); G('pir', x, y + 13, z, 6, 2.5, 6, c, forcar=True)
    G('caixa', x, y + 10.5, z, 5, 2.4, 0.3, c, forcar=True)
    luz(x, y + 12, z, 25, 1.2, 'ffe0a0')
# a ponte sobre a trincheira grande (guardas de madeira)
PT = K.faixa_idx(-40, 84, 40, 84)
for n_, i in enumerate(K.ao_longo(PT, 5.0)):
    for sd in (-1, 1):
        q = K.lado(i, sd * (P.W[i] + 0.8))
        m.g('caixa', q[0], P.P[i, 1] - 0.2, q[2], 0.4, 1.3, 4.8, '6a4a2a', P.yaw[i], COLIDE)
        if n_ % 2 == 0: m.g('cil', q[0], P.P[i, 1] - 9, q[2], 0.8, 9, 0.8, '5a3e24')

# obstáculos: bombas a cair (meteoros de lava) no lado Magma e um esmagador no lado Dino
for f in (0.62, 0.78):
    i = int(N * f)
    m.add('bomba', [round(float(v), 3) for v in P.P[i]], round(float(P.yaw[i]), 2), (round(float(P.W[i]), 2), 8.0, f), 2)
i = int(N * 0.3)
m.add('bola_gigante', [round(float(v), 3) for v in P.P[i]], round(float(P.yaw[i]), 2), (3.8, round(float(P.W[i]) - 2.3, 2), 4.6), 7)
m.corrida(moedas=(0.05, 0.2, 0.36, 0.53, 0.7, 0.86), caixas=(0.13, 0.46, 0.79), candeeiros=0, dirigivel=False)
m.add('g_luz', (0, 40, 0), 0, (120, 0.8, 1), 0xffc090)
m.gravar()
print('cruzamentos:', len(P.auto_cruzamentos()), '· peças tiradas:', len(K.tirados))
