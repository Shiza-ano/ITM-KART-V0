# SUBMERSO (v0.7, refeito de raiz e mais leve): fundo do mar com sítios a sério:
#   CEMITÉRIO DE NAVIOS (partida) -> por DENTRO do GALEÃO PIRATA afundado (porão com tesouro) -> RECIFE DE CORAL
#   (MEDUSAS que descem para esmagar, com aviso) -> TÚNEL DE VIDRO da estação submarina -> FLORESTA DE ALGAS ->
#   ruínas de ATLÂNTIDA (colunas, templo, estátua) -> ESQUELETO DE BALEIA (arco) -> fontes vulcânicas -> partida.
# Uso: python3 Ferramentas/mapa_submerso.py
import math, random, sys, os
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mapas_base import Pista, Mapa, Terreno, ruido2, BRILHA, COLIDE, METAL
from mapa_kit import Kit
from texturas_arena import placa

INTERIOR, INTERIOR2 = 64, 128
placa('placa_estacao_sub', 'ESTAÇÃO ABISSAL ITM', 'profundidade: 3000 m', (12, 60, 90), (190, 240, 255))
rng = random.Random(1715)
PTS = [
    # v0.7.1: a volta era quase um círculo ("sem graça"): agora tem chicane e um mergulho na fossa do recife,
    # um S apertado na floresta de algas e uma volta por trás do templo de Atlântida
    # CEMITÉRIO DE NAVIOS (para este) — partida
    (-60, 0, -110, 7.5), (-20, 0, -112, 7.5), (20, 0, -108, 7.5),
    # GALEÃO (por dentro, para nordeste)
    (50, 0.5, -96, 6.5), (74, 1, -76, 6.5),
    # RECIFE DE CORAL: chicane a descer para a fossa e a subir outra vez
    (88, 0, -56, 7.5), (108, -2.5, -36, 7.5), (100, -4, -14, 7.5), (112, -2, 6, 7.5), (100, 1.5, 28, 7.5),
    # TÚNEL DE VIDRO (para noroeste)
    (80, 3, 54, 6.5), (52, 3, 76, 6.5), (20, 3, 88, 6.5),
    # FLORESTA DE ALGAS (S apertado)
    (-8, 2.5, 102, 7.5), (-30, 2, 88, 7.5), (-50, 1.5, 100, 7.5), (-70, 1, 80, 7.5), (-74, 1, 56, 7.5),
    # ATLÂNTIDA: avenida das colunas e volta por trás do templo
    (-98, 1, 34, 7.5), (-130, 0.5, 26, 7.5), (-168, 0, 8, 7.5), (-172, 0, -26, 7.5), (-146, 0, -44, 7.5), (-118, 0, -48, 7.5),
    # ESQUELETO DE BALEIA e fontes vulcânicas
    (-104, 0, -70, 7.5), (-86, 0, -96, 7.5),
]
S = 1.3                                      # escala do traçado
PTS = [(x * S, y, z * S, w) for (x, y, z, w) in PTS]
P = Pista(PTS, passo=2.0, suave_y=12)
N = P.N
m = Mapa('ITM_Submerso', 'submerso', P, 1715)
m.extra = dict(ceu='mar', camadas=['areia_fundo', 'areia', 'areia_fundo', 'rocha_vulcanica'], muro='barreira', muroCor='7fd0e0',
               estradaCor='9ab8c8', sol='9fe0ff', solInt=1.6, solAlt=70, ambiente='2a5a7a', nevoeiroCor='12507a', nevIni=50, nevFim=300,
               ceuTopo='1a7ab8', ceuChao='0a3050', estradaInterior='tabuas', estradaInterior2='piso_estadio')
K = Kit(m, rng)
_idx, _faixa = K.idx, K.faixa_idx
K.idx = lambda x, z: _idx(x * S, z * S)
K.faixa_idx = lambda a, b, c, d: _faixa(a * S, b * S, c * S, d * S)
G, painel, luz = K.G, K.painel, K.luz
GALEAO = K.faixa_idx(46, -98, 76, -74)
TUBO = K.faixa_idx(84, 50, 20, 88)
for k in GALEAO: P.flags[k] |= INTERIOR
for k in TUBO: P.flags[k] |= INTERIOR2

def base(X, Z): return -0.5 + 2.2 * ruido2(X, Z, 60, 11) + np.clip(np.hypot(X, Z) - 240, 0, 60) * 0.6
Terreno(m, base, margem=90, res=257, faixa=3.0, rampa=10.0)

CORAL = ['ff6b6b', 'ff9f43', 'f368e0', 'ffd23f', '48dbfb', '1dd1a1', 'c8a2ff']
def coral(x, z, k=1.0):
    y = m.chao(x, z)
    if K.invade(x, z, 0, 3 * k, 3 * k, y, y + 3 * k): return
    c = rng.choice(CORAL)
    tipo = rng.randrange(3)
    if tipo == 0:
        for a in range(5):
            G('cil', x + math.cos(a * 1.3) * 0.6 * k, y, z + math.sin(a * 1.3) * 0.6 * k, 0.3 * k, rng.uniform(1.2, 2.6) * k, 0.3 * k, c)
    elif tipo == 1: G('esf', x, y - 0.3, z, 2.2 * k, 1.6 * k, 2.2 * k, c)                  # coral-cérebro
    else:
        G('cone', x, y, z, 1.6 * k, 2.4 * k, 1.6 * k, c, flags=BRILHA if rng.random() < 0.25 else 0)
def alga(x, z, k=1.0):
    y = m.chao(x, z)
    if K.invade(x, z, 0, 1.5, 1.5, y, y + 9 * k): return
    for j in range(4):
        G('cil', x + math.sin(j) * 0.4, y + j * 2.1 * k, z, 0.35, 2.2 * k, 0.35, '2f8a4a' if j % 2 else '3fa25a', rng.uniform(-8, 8))

# ================================================================== CEMITÉRIO DE NAVIOS
def casco(x, z, yaw, k=1.0, inclina=0):
    y = m.chao(x, z)
    G('esf', x, y - 2, z, 7 * k, 5 * k, 26 * k, '4a3a2a', yaw, 0, 'tabuas')
    G('cil', x, y + 2, z, 0.5, 14 * k, 0.5, '4a3a2a', inclina)
for (x, z, yaw) in ((-40 * S, -150 * S, 80), (10 * S, -152 * S, 100), (-80 * S, -140 * S, 40), (40 * S, -146 * S, 70), (-30 * S, -78 * S, 260), (20 * S, -76 * S, 290)):
    if not K.invade(x, z, yaw, 8, 26, -3, 6): casco(x, z, yaw, rng.uniform(0.8, 1.2), rng.uniform(-20, 20))
# ================================================================== GALEÃO PIRATA (por dentro)
for n_, i in enumerate(K.ao_longo(GALEAO, 3.0)):
    p = P.P[i]; w = P.W[i]; yaw = P.yaw[i]
    for sd in (-1, 1):
        q = K.lado(i, sd * (w + 1.8))
        m.g('caixa', q[0], p[1] - 0.5, q[2], 0.8, 6.0, 3.2, '5a4030', yaw, COLIDE, 'tabuas')
        q2 = K.lado(i, sd * (w + 1.2), 4.6)
        m.g('caixa', q2[0], q2[1], q2[2], 1.2, 0.5, 0.6, '3a2a20', yaw)                    # vigas curvas do casco
    m.g('caixa', p[0], p[1] + 6.2, p[2], 2 * w + 5, 0.5, 3.2, '4a3426', yaw, 0, 'tabuas')
    if n_ % 3 == 0:
        q3 = K.lado(i, (1 if n_ % 2 else -1) * (w + 0.4))
        G('cil', q3[0], q3[1], q3[2], 1.2, 1.4, 1.2, '6e4a2a')                            # barris
        m.g('esf', p[0], p[1] + 5.0, p[2], 0.5, 0.6, 0.5, 'ffc060', 0, BRILHA)
i_g = GALEAO[len(GALEAO) // 2]
q = K.lado(i_g, -(P.W[i_g] + 0.8))
G('caixa', q[0], q[1], q[2], 1.4, 1.0, 2.0, '6e4a2a'); G('esf', q[0], q[1] + 1.0, q[2], 1.2, 0.6, 1.8, 'ffd23f', flags=BRILHA)   # tesouro
G('cil', P.P[i_g, 0] + 14, m.chao(P.P[i_g, 0] + 14, P.P[i_g, 2]), P.P[i_g, 2], 0.8, 22, 0.8, '4a3a2a', 12)          # mastro partido
luz(P.P[i_g, 0], 4.5, P.P[i_g, 2], 18, 2.0, 'ffc070')
# ================================================================== RECIFE (corais) + MEDUSAS
for _ in range(150):
    x, z = rng.uniform(40, 160) * S, rng.uniform(-80, 60) * S
    d, i = P.arvore.query([x, z])
    if P.W[i] + 2.5 < d < 40: coral(x, z, rng.uniform(0.8, 1.6))
for f in (0.3, 0.7):
    i = K.faixa_idx(96, -46, 98, 26)[int(f * len(K.faixa_idx(96, -46, 98, 26)))]
    m.add('esmagador', [round(float(v), 3) for v in P.P[i]], round(float(P.yaw[i]), 2), (round(float(P.W[i]), 2), 4.4 + f, f), 1)
# ================================================================== TÚNEL DE VIDRO da estação submarina
for n_, i in enumerate(K.ao_longo(TUBO, 3.0)):
    p = P.P[i]; w = P.W[i]; yaw = P.yaw[i]
    for a in range(-4, 5):                                                                    # arcos (anéis)
        ang = math.radians(a * 20)
        q = K.lado(i, math.sin(ang) * (w + 1.8), math.cos(ang) * (w + 1.0) - 0.5)
        if n_ % 2 == 0:
            m.g('caixa', q[0], q[1], q[2], 0.5, 0.5, 0.5, 'c9d6e0', yaw, METAL)
    for sd in (-1, 1):
        q = K.lado(i, sd * (w + 1.9))
        m.g('caixa', q[0], p[1] - 0.5, q[2], 0.2, 5.6, 3.2, 'a9e0ff', yaw, COLIDE)           # vidro (paredes)
    m.g('caixa', p[0], p[1] + 6.4, p[2], 2 * w + 3.6, 0.2, 3.2, 'a9e0ff', yaw)
    if n_ % 2 == 0: m.g('caixa', p[0], p[1] + 6.2, p[2], 1.6, 0.1, 0.6, 'bff4ff', yaw, BRILHA)
# a cúpula da estação ao lado do túnel
i_e = TUBO[len(TUBO) // 2]
q = K.lado(i_e, -(P.W[i_e] + 20))
G('esf', q[0], m.chao(q[0], q[2]) - 4, q[2], 26, 18, 26, 'a9e0ff', flags=COLIDE)
G('cil', q[0], m.chao(q[0], q[2]), q[2], 20, 3, 20, 'c9d6e0', flags=METAL)
painel('placa_estacao_sub', q[0], m.chao(q[0], q[2]) + 3.4, q[2] + 13.2, 8, 2, 0, 0.08, '0c3c5a', brilha=True)
luz(q[0], 8, q[2], 30, 2.2, '9ff0ff')
# ================================================================== FLORESTA DE ALGAS
for _ in range(130):
    x, z = rng.uniform(-80, 40) * S, rng.uniform(50, 140) * S
    d, i = P.arvore.query([x, z])
    if P.W[i] + 2.5 < d < 34: alga(x, z, rng.uniform(0.8, 1.5))
# ================================================================== ATLÂNTIDA (ruínas)
for k in range(10):
    i = K.idx(-100 - (k % 2) * 30 + 15, 40 - k * 9)
    for sd in (-1, 1):
        q = K.lado(i, sd * (P.W[i] + 4))
        y = m.chao(q[0], q[2])
        alto = rng.choice([9, 9, 6, 3.5])                                                     # algumas colunas partidas
        G('cil', q[0], y, q[2], 1.6, alto, 1.6, 'e8e0cc')
        G('caixa', q[0], y + alto, q[2], 2.4, 0.6, 2.4, 'd8d0bc')
TX, TZ = -150 * S, -10 * S
G('caixa', TX, m.chao(TX, TZ) - 1, TZ, 24, 2, 34, 'd8d0bc', 0, COLIDE)
for k in range(6):
    for sd in (-1, 1): G('cil', TX + sd * 9, m.chao(TX, TZ) + 1, TZ - 14 + k * 5.6, 1.8, 12, 1.8, 'e8e0cc')
G('pir', TX, m.chao(TX, TZ) + 13, TZ, 26, 6, 36, 'd8d0bc')
G('esf', TX + 22, m.chao(TX + 22, TZ), TZ, 3, 3.6, 3, 'c8b890'); G('cil', TX + 22, m.chao(TX + 22, TZ) + 3.4, TZ, 1.6, 4, 1.6, 'c8b890')   # estátua
# ================================================================== ESQUELETO DE BALEIA (arco por cima da pista) e fontes vulcânicas
i_w = K.idx(-104, -68)
for k in range(9):
    ii = (i_w - 8 + k * 2) % N
    for sd in (-1, 1):
        for h in range(5):
            ang = math.radians(h * 20)
            q = K.lado(ii, sd * (P.W[ii] + 1.5) * math.cos(ang) * 1.2, (P.W[ii] + 2) * math.sin(ang) * 1.1)
            G('esf', q[0], q[1], q[2], 0.7, 0.7, 0.7, 'f2ece0', forcar=h > 2)
for (x, z) in ((-60 * S, -60 * S), (-130 * S, -90 * S), (-30 * S, -40 * S), (60 * S, 10 * S)):
    y = m.chao(x, z)
    if K.invade(x, z, 0, 6, 6, y, y + 6): continue
    G('cone', x, y, z, 6, 4, 6, '2a2a30', flags=0, tex='rocha_vulcanica'); G('esf', x, y + 3.8, z, 1.6, 0.8, 1.6, 'ff6020', flags=BRILHA)
    for b in range(5): G('esf', x + rng.uniform(-1, 1), y + 5 + b * 2.2, z + rng.uniform(-1, 1), 0.5, 0.5, 0.5, 'dff6ff')
# bola de pedregulho a rolar no cemitério dos navios
i_b = K.idx(0, -111)
m.add('bola_gigante', [round(float(v), 3) for v in P.P[i_b]], round(float(P.yaw[i_b]), 2), (3.8, round(float(P.W[i_b]) - 2.3, 2), 4.6), 7)
m.corrida(moedas=(0.05, 0.2, 0.36, 0.53, 0.7, 0.86), caixas=(0.13, 0.46, 0.79), candeeiros=0, dirigivel=False)
m.add('g_luz', (0, 40, 0), 0, (120, 1.2, 1), 0x9fe0ff)
m.gravar()
print('cruzamentos:', len(P.auto_cruzamentos()), '· peças tiradas:', len(K.tirados))
