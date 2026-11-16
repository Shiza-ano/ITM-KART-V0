# MUNDO DO ESPECTRO (v0.9p, substitui o Submerso e a Cidade das Nuvens): o fim do mundo.
#   CIDADE EM RUÍNAS (partida: prédios partidos, carros a arder) -> PONTE sobre o LAGO DE LAVA -> FLORESTA DE CRISTAIS
#   do Espectro (chicane, esmagadores) -> FENDA DE LAVA (cascatas de lava, pedregulho a rolar) -> ALTAR DO ESPECTRO
#   (anel de obeliscos, orbes a flutuar, portal) -> descida de volta à cidade.
#   No céu: ilhas de rocha a flutuar e meteoros. Ao longe, um MAGMA e um ESPECTRO gigantes a observar a corrida
#   (são postos em jogo pelo ITMMundoEspectro: os modelos das personagens a 45x, a respirar e a seguir-te com a cabeça).
# Uso: python3 Ferramentas/mapa_espectro.py
import math, random, sys, os
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mapas_base import Pista, Mapa, Terreno, ruido2, BRILHA, COLIDE, METAL
from mapa_kit import Kit

rng = random.Random(2109)
PTS = [
    # CIDADE EM RUÍNAS (para este) — partida
    (-70, 0, -110, 7.5), (-30, 0, -114, 7.5), (10, 0, -110, 7.5),
    # PONTE sobre o lago de lava (para nordeste, a subir)
    (44, 2, -96, 7.0), (70, 4, -74, 7.0), (88, 3, -48, 7.0),
    # FLORESTA DE CRISTAIS (chicane para norte)
    (104, 1, -20, 7.5), (94, 0, 4, 7.5), (110, 1, 28, 7.5), (96, 3, 54, 7.5),
    # FENDA DE LAVA (para oeste, a descer)
    (70, 2, 74, 7.0), (40, 0, 92, 7.0), (8, -2, 96, 7.0), (-22, -3, 84, 7.0),
    # ALTAR DO ESPECTRO (volta larga a oeste)
    (-50, 0, 96, 7.5), (-84, 2, 88, 7.5), (-110, 3, 62, 7.5), (-118, 2, 30, 7.5), (-100, 1, 8, 7.5), (-120, 0, -18, 7.5),
    # descida para a cidade
    (-122, 0, -50, 7.5), (-110, 0, -80, 7.5), (-92, 0, -102, 7.5),
]
S = 1.3
PTS = [(x * S, y, z * S, w) for (x, y, z, w) in PTS]
P = Pista(PTS, passo=2.0, suave_y=12)
N = P.N
m = Mapa('ITM_Espectro', 'espectro', P, 2109)
m.extra = dict(ceu='noite', camadas=['rocha_vulcanica', 'terra', 'rocha_vulcanica', 'lama'], muro='pedra_castelo', muroCor='3a3044',
               estradaCor='4a4652', sol='ff6a3a', solInt=0.9, solAlt=11, solRumo=160, ambiente='3a2046', nevoeiroCor='2a0d22',
               nevIni=70, nevFim=420, ceuTopo='12041e', ceuChao='8a2412', ceuExposicao=0.55)
K = Kit(m, rng)
_idx, _faixa = K.idx, K.faixa_idx
K.idx = lambda x, z: _idx(x * S, z * S)
K.faixa_idx = lambda a, b, c, d: _faixa(a * S, b * S, c * S, d * S)
G, luz = K.G, K.luz

LAVA = 'ff5a14'
LAGO = (30 * S, -130 * S, 110 * S, -30 * S)          # lago de lava debaixo da ponte (x0, z0, x1, z1)
CX, CZ = -5 * S, -5 * S                               # cratera central com o cristal gigante
FENDA = (-40 * S, 60 * S, 90 * S, 120 * S)


def dentro(X, Z, r):
    return (X > r[0]) & (X < r[2]) & (Z > r[1]) & (Z < r[3])


def base(X, Z):
    h = -0.5 + 2.6 * ruido2(X, Z, 55, 21) + np.clip(np.hypot(X, Z) - 230, 0, 80) * 0.7
    # o lago e a fenda afundam (a estrada fica num aterro por cima da lava)
    h = np.where(dentro(X, Z, LAGO), h - 9.0, h)
    h = np.where(dentro(X, Z, FENDA), h - 7.0, h)
    h = h - np.clip(40 - np.hypot(X - CX, Z - CZ), 0, 40) * 0.35   # cratera no meio da volta
    return h


Terreno(m, base, margem=100, res=257, faixa=3.0, rampa=9.0)

# ================================================================== LAVA (lago e rio da fenda) — brilham, sem colisão
for r, y in ((LAGO, -5.2), (FENDA, -4.6)):
    m.g('caixa', (r[0] + r[2]) / 2, y - 0.5, (r[1] + r[3]) / 2, r[2] - r[0] - 4, 0.6, r[3] - r[1] - 4, LAVA, 0, BRILHA)
    for _ in range(26):   # crosta escura a boiar e bolhas
        x, z = rng.uniform(r[0] + 6, r[2] - 6), rng.uniform(r[1] + 6, r[3] - 6)
        d, i = P.arvore.query([x, z])
        if d < P.W[i] + 4: continue
        if rng.random() < 0.6: m.g('caixa', x, y - 0.1, z, rng.uniform(2, 6), 0.3, rng.uniform(2, 6), '2a1a18', rng.uniform(0, 180))
        else: m.g('esf', x, y, z, 1.2, 0.8, 1.2, 'ffb030', 0, BRILHA)
    luz((r[0] + r[2]) / 2, y + 6, (r[1] + r[3]) / 2, 70, 2.2, 'ff6a20')

# ================================================================== CIDADE EM RUÍNAS
def predio_partido(x, z):
    y = m.chao(x, z)
    larg, prof = rng.uniform(8, 14), rng.uniform(8, 14)
    alto = rng.uniform(14, 40)
    yaw = rng.uniform(-10, 10)
    if K.invade(x, z, yaw, larg, prof, y, y + alto): return
    cor = rng.choice(['3a3640', '443e48', '2e2a34'])
    m.g('caixa', x, y, z, larg, alto, prof, cor, yaw, COLIDE, 'betao')
    # o topo partido: blocos desencontrados e vergalhões
    for k in range(rng.randrange(2, 5)):
        m.g('caixa', x + rng.uniform(-larg, larg) * 0.3, y + alto, z + rng.uniform(-prof, prof) * 0.3, larg * rng.uniform(0.2, 0.5), rng.uniform(1, 5), prof * rng.uniform(0.2, 0.5), cor, yaw + rng.uniform(-25, 25))
    for k in range(3): m.g('cil', x + rng.uniform(-larg, larg) * 0.4, y + alto, z + rng.uniform(-prof, prof) * 0.4, 0.15, rng.uniform(1.5, 3.5), 0.15, '6a5a50')
    # janelas acesas (fogo lá dentro) num lado
    for k in range(rng.randrange(3, 8)):
        jy = y + rng.uniform(3, alto - 2)
        m.g('caixa', x + rng.uniform(-larg, larg) * 0.35, jy, z - prof / 2 - 0.05, 1.4, 1.2, 0.1, rng.choice(['ff8a30', 'ffb040', 'ff5a20']), yaw, BRILHA)


def fogo(x, y, z, k=1.0):
    G('cone', x, y, z, 1.6 * k, 2.6 * k, 1.6 * k, 'ff6a1a', flags=BRILHA, forcar=True)
    G('cone', x, y, z, 0.9 * k, 3.4 * k, 0.9 * k, 'ffd040', flags=BRILHA, forcar=True)


for _ in range(60):
    x, z = rng.uniform(-150, 30) * S, rng.uniform(-170, -60) * S
    d, i = P.arvore.query([x, z])
    if P.W[i] + 6 < d < 60: predio_partido(x, z)
for f in range(10):   # carros esmagados a arder ao lado da estrada
    i = K.idx(-80 + f * 9, -110)
    q = K.lado(i, (1 if f % 2 else -1) * (P.W[i] + 3.5))
    q[1] = m.chao(q[0], q[2])
    if not K.invade(q[0], q[2], 0, 2, 4.4, q[1], q[1] + 1.6):
        m.add('carro', q, P.yaw[i] + rng.uniform(-40, 40), (1, 1, 1), f)
        if f % 3 == 0: fogo(q[0], q[1] + 1.4, q[2], 0.7)
for _ in range(40):   # entulho
    x, z = rng.uniform(-140, 30) * S, rng.uniform(-150, -70) * S
    G('caixa', x, m.chao(x, z), z, rng.uniform(1, 3), rng.uniform(0.5, 1.6), rng.uniform(1, 3), '524a48', rng.uniform(0, 180))
luz(-30 * S, 8, -112 * S, 40, 1.8, 'ff7a30')

# ================================================================== PONTE sobre o lago de lava
PONTE = K.faixa_idx(36, -100, 90, -44)
for n_, i in enumerate(K.ao_longo(PONTE, 6.0)):
    p = P.P[i]; w = P.W[i]; yaw = P.yaw[i]
    for sd in (-1, 1):
        q = K.lado(i, sd * (w + 0.9))
        m.g('caixa', q[0], p[1] - 0.2, q[2], 0.5, 1.4, 6.2, '2a2a32', yaw, COLIDE | METAL)       # guardas de ferro
        if n_ % 2 == 0:
            m.g('cil', q[0], p[1] - 12, q[2], 1.2, 12, 1.2, '3a3440', 0, METAL)                    # pilares até à lava
            m.g('esf', q[0], p[1] + 1.4, q[2], 0.35, 0.35, 0.35, 'ff7a30', 0, BRILHA)

# ================================================================== FLORESTA DE CRISTAIS (do Espectro)
CRIS = ['b040ff', '8a2be2', 'd070ff', '5a1a9a']
def cristal(x, z, k=1.0):
    y = m.chao(x, z)
    if K.invade(x, z, 0, 4 * k, 4 * k, y, y + 14 * k): return
    for a in range(rng.randrange(2, 5)):
        dx, dz = rng.uniform(-1.6, 1.6) * k, rng.uniform(-1.6, 1.6) * k
        alto = rng.uniform(4, 14) * k
        c = rng.choice(CRIS)
        m.g('cone', x + dx, y - 0.5, z + dz, 1.4 * k, alto, 1.4 * k, c, rng.uniform(0, 90), BRILHA if c != '5a1a9a' else 0)
for _ in range(120):
    x, z = rng.uniform(60, 170) * S, rng.uniform(-40, 70) * S
    d, i = P.arvore.query([x, z])
    if P.W[i] + 3 < d < 45: cristal(x, z, rng.uniform(0.6, 1.5))
FL = K.faixa_idx(102, -24, 100, 50)
for f in (0.35, 0.75):
    i = FL[int(f * len(FL))]
    m.add('esmagador', [round(float(v), 3) for v in P.P[i]], round(float(P.yaw[i]), 2), (round(float(P.W[i]), 2), 4.6 + f, f), 1)
luz(100 * S, 10, 15 * S, 50, 2.4, 'c060ff')

# ================================================================== FENDA DE LAVA: paredes de rocha e cascatas
FD = K.faixa_idx(70, 74, -22, 84)
for n_, i in enumerate(K.ao_longo(FD, 7.0)):
    for sd in (-1, 1):
        q = K.lado(i, sd * (P.W[i] + rng.uniform(9, 14)))
        y = m.chao(q[0], q[2])
        alto = rng.uniform(14, 26)
        if K.invade(q[0], q[2], P.yaw[i], 9, 9, y - 2, y + alto): continue
        m.g('caixa', q[0], y - 2, q[2], rng.uniform(7, 11), alto, rng.uniform(7, 11), '2a2228', P.yaw[i] + rng.uniform(-20, 20), COLIDE, 'rocha_vulcanica')
        if n_ % 3 == 1:   # cascata de lava a escorrer pela rocha
            q2 = K.lado(i, sd * (P.W[i] + rng.uniform(4.5, 6)))
            m.g('caixa', q2[0], -4.8, q2[2], 2.2, alto + y + 2, 0.6, 'ff7a20', P.yaw[i], BRILHA)
            m.g('esf', q2[0], -4.6, q2[2], 4, 1.2, 4, 'ffb040', 0, BRILHA)
i_b = FD[len(FD) // 2]
m.add('bola_gigante', [round(float(v), 3) for v in P.P[i_b]], round(float(P.yaw[i_b]), 2), (3.8, round(float(P.W[i_b]) - 2.3, 2), 4.6), 7)

# ================================================================== ALTAR DO ESPECTRO
AX, AZ = -150 * S, 50 * S
ay = m.chao(AX, AZ)
G('cil', AX, ay - 1, AZ, 30, 2, 30, '1a1420', flags=COLIDE, tex='rocha_vulcanica', forcar=True)
for k in range(10):   # anel de obeliscos com runas acesas
    a = k * math.pi * 2 / 10
    x, z = AX + math.cos(a) * 13, AZ + math.sin(a) * 13
    G('pir', x, ay + 1, z, 2.2, 16, 2.2, '15101c', math.degrees(a), forcar=True)
    G('caixa', x, ay + 6 + (k % 3), z, 0.5, 1.6, 2.3, 'c050ff', math.degrees(-a), BRILHA, forcar=True)
G('esf', AX, ay + 14, AZ, 5, 5, 5, 'b040ff', flags=BRILHA, forcar=True)                         # o "olho" do Espectro
G('esf', AX, ay + 14, AZ + 2.3, 2, 2, 1.2, '1a0a24', forcar=True)
luz(AX, ay + 12, AZ, 60, 3.0, 'b050ff')
# orbes a flutuar por cima da pista e o portal (arco) à saída
for i in K.ao_longo(K.faixa_idx(-84, 88, -118, 30), 10.0):
    q = K.lado(i, 0, 9 + rng.uniform(0, 3))
    G('esf', q[0], q[1], q[2], 1.1, 1.1, 1.1, 'd070ff', flags=BRILHA, forcar=True)
i_p = K.idx(-100, 8)
for sd in (-1, 1):
    q = K.lado(i_p, sd * (P.W[i_p] + 2.2))
    G('caixa', q[0], q[1] - 1, q[2], 2.4, 13, 2.4, '15101c', P.yaw[i_p], COLIDE, forcar=True)
q = K.lado(i_p, 0, 11)
G('caixa', q[0], q[1], q[2], 2 * P.W[i_p] + 7, 2.4, 2.6, '15101c', P.yaw[i_p], forcar=True)
G('caixa', q[0], q[1] - 0.6, q[2], 2 * P.W[i_p] + 3, 0.5, 2.8, 'c050ff', P.yaw[i_p], BRILHA, forcar=True)

# ================================================================== CRATERA CENTRAL: lava e o CRISTAL do Espectro (vê-se de todo o lado)
m.g('cil', CX, -9.5, CZ, 58, 0.6, 58, LAVA, 0, BRILHA)
for k in range(7):
    a = k * math.pi * 2 / 7
    m.g('cone', CX + math.cos(a) * 6, -10, CZ + math.sin(a) * 6, 5, rng.uniform(16, 26), 5, rng.choice(CRIS), math.degrees(a), BRILHA)
m.g('cone', CX, -10, CZ, 9, 46, 9, 'c060ff', 0, BRILHA)
m.g('esf', CX, 34, CZ, 4, 4, 4, 'f0c0ff', 0, BRILHA)
luz(CX, 10, CZ, 90, 3.0, 'b050ff')

# ================================================================== céu: ilhas de rocha a flutuar e meteoros
for _ in range(14):
    a, r = rng.uniform(0, 6.28), rng.uniform(120, 260)
    x, z, y = math.cos(a) * r, math.sin(a) * r, rng.uniform(45, 95)
    k = rng.uniform(0.7, 1.8)
    m.g('esf', x, y, z, 16 * k, 6 * k, 14 * k, '3a3038', 0, 0, 'rocha_vulcanica')
    m.g('cone', x, y - 12 * k, z, 10 * k, 10 * k, 9 * k, '2a2228', 180)
    for c in range(3): m.g('cone', x + rng.uniform(-5, 5) * k, y + 2 * k, z + rng.uniform(-5, 5) * k, 1.5 * k, rng.uniform(3, 8) * k, 1.5 * k, rng.choice(CRIS), 0, BRILHA)
for _ in range(9):
    x, z, y = rng.uniform(-250, 250), rng.uniform(-250, 250), rng.uniform(110, 170)
    dx, dy = rng.uniform(-1, 1), 1.0
    m.g('esf', x, y, z, 3, 3, 3, 'ffb050', 0, BRILHA)
    for t in range(1, 7): m.g('esf', x + dx * t * 3.5, y + dy * t * 3.5, z, 3 - t * 0.38, 3 - t * 0.38, 3 - t * 0.38, 'ff6a20' if t < 4 else '6a3040', 0, BRILHA if t < 4 else 0)

m.corrida(moedas=(0.05, 0.2, 0.36, 0.53, 0.7, 0.86), caixas=(0.13, 0.46, 0.79), candeeiros=0, dirigivel=False)
m.add('g_luz', (0, 40, 0), 0, (120, 1.0, 1), 0xb060ff)
m.gravar()
print('cruzamentos:', len(P.auto_cruzamentos()), '· peças tiradas:', len(K.tirados))
