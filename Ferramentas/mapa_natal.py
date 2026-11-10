# v0.9o LAPÓNIA · ROVANIEMI (era NEVE DE NATAL): a Aldeia do Pai Natal no Círculo Polar Ártico (Finlândia) — a linha do
# Círculo Polar pintada na estrada, aurora boreal no céu, iglus de vidro, trenós de huskies, a quinta das renas e as
# cabanas de pesca no lago gelado. O traçado é o mesmo.
# NATAL (v0.7, refeito de raiz e mais leve: menos peças, mais "sítios"):
#   PRAÇA DA ALDEIA (árvore de Natal gigante, mercado com barraquinhas e luzinhas) -> FÁBRICA DOS BRINQUEDOS do Pai Natal
#   (por dentro: tapetes rolantes, prateleiras de presentes, PRESENTES A CAIR com aviso) -> ESTÁBULO DAS RENAS ->
#   descida da PISTA DE SKI (bonecos de neve a fazer chicane) -> FLORESTA DOS BASTÕES DE DOCE -> margem do LAGO GELADO
#   (com a casa do Pai Natal) -> de volta à praça.
# Uso: python3 Ferramentas/mapa_natal.py
import math, random, sys, os
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mapas_base import Pista, Mapa, Terreno, ruido2, BRILHA, COLIDE, METAL
from mapa_kit import Kit
from texturas_arena import placa

INTERIOR, INTERIOR2 = 64, 128
placa('placa_fabrica_natal', 'CORREIO DO PAI NATAL', 'Rovaniemi · Lapónia · 66°33′N', (170, 24, 32), (255, 236, 200))
placa('placa_mercado_natal', 'SANTA CLAUS VILLAGE', 'Aldeia do Pai Natal · Rovaniemi', (24, 92, 52), (255, 236, 200))
placa('placa_renas', 'QUINTA DAS RENAS', 'passeios de trenó · não dar cenouras ao Rodolfo', (110, 70, 40), (255, 236, 200))
placa('placa_circulo', 'CÍRCULO POLAR ÁRTICO', '66°33′07″N · Arctic Circle', (20, 40, 90), (255, 255, 255))

rng = random.Random(2512)
PTS = [
    # PRAÇA DA ALDEIA (para este) — partida
    (-40, 2, -100, 7.5), (0, 2, -100, 7.5), (40, 2, -98, 7.5),
    # para a FÁBRICA (norte)
    (80, 2.5, -84, 7.5), (100, 3, -50, 7.0),
    # FÁBRICA DOS BRINQUEDOS (por dentro)
    (104, 3, -20, 6.5), (100, 3, 12, 6.5), (84, 3.5, 34, 6.5),
    # ESTÁBULO e subida (suave) para o topo da pista de ski
    (60, 6, 52, 7.0), (30, 9, 70, 7.0), (0, 12, 86, 7.0), (-30, 15, 98, 7.0), (-62, 16, 104, 7.5),
    # PISTA DE SKI (descida em S)
    (-96, 13, 96, 7.5), (-122, 9, 70, 7.5), (-128, 6, 36, 7.5),
    # FLORESTA DOS BASTÕES DE DOCE
    (-140, 4, 0, 7.0), (-160, 3, -34, 7.0), (-150, 2.5, -70, 7.0),
    # LAGO GELADO e casa do Pai Natal
    (-122, 2, -96, 7.5), (-96, 2, -114, 7.5), (-70, 2, -114, 7.5), (-56, 2, -104, 7.5),
]
P = Pista(PTS, passo=2.0, suave_y=12)
N = P.N
m = Mapa('ITM_Natal', 'natal', P, 2512)
m.extra = dict(ceu='neve', camadas=['neve', 'gelo', 'neve', 'terra'], muro='muro_doce', estradaCor='c8ccd8', sol='ffc890', solInt=1.6,
               solAlt=12, solRumo=-70, ambiente='8090c0', nevoeiroCor='b8c4e4', nevIni=160, nevFim=620, ceuTopo='243a7a', ceuChao='f0c8d8',
               ceuExposicao=1.2, estradaInterior='madeira', estradaInterior2='gelo')
K = Kit(m, rng)
G, painel, luz = K.G, K.painel, K.luz
FABRICA = K.faixa_idx(102, -36, 88, 30)
for k in FABRICA: P.flags[k] |= INTERIOR
LAGO_IDS = K.faixa_idx(-122, -96, -60, -108)
for k in LAGO_IDS: P.flags[k] |= INTERIOR2

def base(X, Z):
    h = 2 + 1.5 * ruido2(X, Z, 70, 7)
    monte = np.clip(1 - np.hypot(X + 40, Z - 130) / 120, 0, 1) ** 1.5 * 30       # o monte da pista de ski
    lago = np.clip(1 - np.hypot((X + 70) / 40, (Z + 60) / 24), 0, 1)
    return h + monte - lago * 3.0
def cam(ter):
    C = np.zeros(ter.X.shape + (4,))
    C[..., 0] = 1
    lago = np.hypot((ter.X + 70) / 40, (ter.Z + 60) / 24) < 0.9
    C[lago] = (0, 1, 0, 0)
    C[(ter.d - ter.w) < 2] = (0.4, 0, 0.6, 0)
    return C
Terreno(m, base, margem=100, res=257, faixa=3.0, rampa=12.0, camadas_fn=cam)

LUZ = ['ff3b3b', 'ffd23f', '3bff6a', '3b9bff', 'ff6bf2']
def pinheiro(x, z, k=1.0, luzes=False):
    y = m.chao(x, z)
    if K.invade(x, z, 0, 4 * k, 4 * k, y, y + 9 * k): return
    G('cil', x, y, z, 0.6 * k, 1.6 * k, 0.6 * k, '5a3a22')
    for j, (r, hy) in enumerate(((4.2, 1.2), (3.3, 3.4), (2.3, 5.4))):
        G('cone', x, y + hy * k, z, r * k, 3.0 * k, r * k, '2e5a2a')
        G('cone', x, y + hy * k + 0.9 * k, z, r * 0.7 * k, 1.0 * k, r * 0.7 * k, 'f4f6fa')       # neve em cima
    if luzes:
        for a in range(6):
            G('esf', x + math.cos(a) * 1.8 * k, y + 3.0 * k, z + math.sin(a) * 1.8 * k, 0.35, 0.35, 0.35, LUZ[a % 5], flags=BRILHA)
def boneco(x, z, k=1.0):
    y = m.chao(x, z)
    if K.invade(x, z, 0, 2, 2, y, y + 3): return
    G('esf', x, y, z, 1.6 * k, 1.5 * k, 1.6 * k, 'f6f8fc'); G('esf', x, y + 1.3 * k, z, 1.1 * k, 1.0 * k, 1.1 * k, 'f6f8fc')
    G('esf', x, y + 2.2 * k, z, 0.7 * k, 0.7 * k, 0.7 * k, 'f6f8fc'); G('cil', x, y + 2.75 * k, z, 0.55 * k, 0.5 * k, 0.55 * k, '1a1a1e')
def bastao(x, z, k=1.0):
    y = m.chao(x, z)
    if K.invade(x, z, 0, 2, 2, y, y + 8 * k): return
    for j in range(6):
        G('cil', x, y + j * 1.1 * k, z, 0.7 * k, 1.1 * k, 0.7 * k, 'e63946' if j % 2 == 0 else 'f8f8f8')
    G('cilh', x + 0.9 * k, y + 6.8 * k, z, 0.7 * k, 0.7 * k, 1.9 * k, 'e63946', 90)
def casa(x, z, larg, alt, cor, yaw, luzes=True):
    y = m.chao(x, z)
    if not K.bloco(x, y - 1, z, larg, alt + 1, 8, cor, yaw, COLIDE, 'madeira'): return
    G('pir', x, y + alt, z, larg + 1.2, 4.0, 9.2, 'f4f6fa', yaw)                 # telhado com neve
    c, s_ = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
    for sd in (-1, 1):
        G('caixa', x - s_ * 4.05 * sd, y + 1.6, z - c * 4.05 * sd, 1.4, 1.4, 0.08, 'ffd890', yaw, BRILHA)
    if luzes:
        for a in range(int(larg)):
            t = -larg / 2 + a + 0.5
            G('esf', x + c * t - s_ * 4.3, y + alt, z - s_ * t - c * 4.3, 0.28, 0.28, 0.28, LUZ[a % 5], flags=BRILHA)

# ================================================================== PRAÇA DA ALDEIA
pinheiro(0, -128, 3.0, luzes=True)                                                # a árvore de Natal gigante
G('esf', 0, m.chao(0, -128) + 26.5, -128, 2.2, 2.2, 2.2, 'ffd23f', flags=BRILHA)    # estrela
for k in range(8):                                                                  # barraquinhas do mercado
    x = -36 + k * 10
    for sd in (-1, 1):
        z = -100 + sd * 13.5
        y = m.chao(x, z)
        if K.invade(x, z, 0, 5, 3, y, y + 3): continue
        G('caixa', x, y, z, 4.6, 2.2, 2.8, ['b02a2a', '2a7a4a', 'f2f2f2'][k % 3], 0, COLIDE, 'madeira')
        G('pir', x, y + 2.2, z, 5.2, 1.4, 3.4, 'e8364a' if k % 2 else 'f8f8f8')
        G('esf', x, y + 2.0, z - sd * 1.5, 0.3, 0.3, 0.3, LUZ[k % 5], flags=BRILHA)
painel('placa_mercado_natal', 0, 4.4, -84.6, 8, 2, 180, 0.08, '1a5c34', brilha=True)
for x in range(-60, 70, 22):
    for sd in (-1, 1): casa(x, -100 + sd * 26, 10, 5, rng.choice(['b0713c', 'c8a070', '9a5a3a', 'e8d8c0']), 0 if sd > 0 else 180)
# arco de luzes por cima da reta
for x in (-20, 20):
    for t in range(13):
        a = math.pi * t / 12
        G('esf', x, 2 + 7 * math.sin(a), -100 + 9 * math.cos(a), 0.4, 0.4, 0.4, LUZ[t % 5], flags=BRILHA, forcar=True)

# ================================================================== FÁBRICA DOS BRINQUEDOS (por dentro)
K.corredor(FABRICA, 6.0, 'b02a2a', 'tijolo', cor_teto='5a3a2a', folga_lado=4.0, cada_luz=3)
for n_, i in enumerate(K.ao_longo(FABRICA, 6.0)):
    for sd in (-1, 1):
        q = K.lado(i, sd * (P.W[i] + 2.2))
        G('caixa', q[0], q[1], q[2], 1.6, 0.9, 5.6, '3a3a40', P.yaw[i], 0, None)       # tapete rolante
        for b in range(3):
            q2 = K.lado(i, sd * (P.W[i] + 2.2), 0.9)
            G('caixa', q2[0] + rng.uniform(-0.3, 0.3), q2[1], q2[2] + rng.uniform(-2, 2), 0.8, 0.8, 0.8,
              rng.choice(['e63946', '3b9bff', 'ffd23f', '3bff6a', 'ff6bf2']), rng.uniform(0, 90))
        q3 = K.lado(i, sd * (P.W[i] + 3.6))
        G('caixa', q3[0], q3[1], q3[2], 0.6, 4.4, 5.6, '8a5a2e', P.yaw[i], 0, 'madeira')  # prateleiras
i_f = FABRICA[1]
q = K.lado(i_f, 0, 6.6)
painel('placa_fabrica_natal', q[0], q[1], q[2], 9, 2.0, P.yaw[i_f] + 180, 0.1, 'aa1820', brilha=True)
for f in (0.3, 0.72):
    i = FABRICA[int(len(FABRICA) * f)]
    m.add('bomba', [round(float(v), 3) for v in P.P[i]], round(float(P.yaw[i]), 2), (round(float(P.W[i]), 2), 7.0 + f * 2, f), 0)

# ================================================================== ESTÁBULO DAS RENAS
casa(62, 70, 16, 6, '8a5a2e', 30, luzes=False)
painel('placa_renas', 58, m.chao(58, 62) + 4.4, 62.6, 7, 1.6, 210, 0.06, '6e4628')
for k in range(5):                                                                   # renas (corpo, pescoço, hastes)
    x, z = 44 + k * 4, 86
    y = m.chao(x, z)
    G('caixa', x, y + 1.0, z, 0.8, 0.8, 1.8, '8a5a3a'); G('caixa', x, y + 1.6, z + 0.8, 0.4, 1.0, 0.4, '8a5a3a')
    G('esf', x, y + 2.2, z + 1.0, 0.5, 0.5, 0.7, '8a5a3a', flags=BRILHA if k == 0 else 0)
    for sd in (-1, 1): G('cil', x + sd * 0.25, y + 2.6, z + 0.9, 0.08, 0.7, 0.08, 'd8c8a8')
    for a in (-0.3, 0.3):
        for b in (-0.6, 0.6): G('cil', x + a, y, z + b, 0.14, 1.0, 0.14, '6a4a2a')
# ================================================================== PISTA DE SKI: bonecos de neve e bandeiras
SKI = K.faixa_idx(-62, 104, -128, 36)
for j, f in enumerate((0.25, 0.42, 0.59, 0.76)):
    i = SKI[int(len(SKI) * f)]
    q = K.lado(i, (-0.42 if j % 2 == 0 else 0.42) * P.W[i])
    m.add('poste', [round(float(v), 3) for v in q], round(float(P.yaw[i]), 2), (1, 0, 0), 2)
for i in K.ao_longo(SKI, 10.0):
    for sd in (-1, 1):
        q = K.lado(i, sd * (P.W[i] + 2.0))
        G('cil', q[0], m.chao(q[0], q[2]), q[2], 0.1, 1.8, 0.1, 'e63946' if sd < 0 else '3b6bff')
        G('caixa', q[0], m.chao(q[0], q[2]) + 1.3, q[2], 0.05, 0.5, 0.7, 'e63946' if sd < 0 else '3b6bff', P.yaw[i])
# teleski (torres e cabo) ao lado da pista
for k in range(6):
    x, z = -20 - k * 14, 120 - k * 10
    y = m.chao(x, z)
    G('cil', x, y, z, 0.5, 9, 0.5, '9aa0a8', flags=METAL); G('caixa', x, y + 9, z, 3, 0.4, 0.4, '9aa0a8', 35)
# ================================================================== FLORESTA (pinheiros e bastões de doce)
for _ in range(300):   # v0.9o: floresta boreal mais cerrada (Lapónia)
    x, z = rng.uniform(-200, 150), rng.uniform(-200, 200)
    d, i = P.arvore.query([x, z])
    if d < P.W[i] + 6 or d > 85: continue
    if -190 < x < -110 and -60 < z < 30 and rng.random() < 0.55: bastao(x, z, rng.uniform(0.9, 1.4))
    else: pinheiro(x, z, rng.uniform(0.8, 1.6), luzes=rng.random() < 0.15)
for _ in range(20):
    x, z = rng.uniform(-150, 120), rng.uniform(-140, 120)
    d, i = P.arvore.query([x, z])
    if P.W[i] + 4 < d < P.W[i] + 20: boneco(x, z, rng.uniform(0.9, 1.3))
# ================================================================== LAGO GELADO e casa do Pai Natal
casa(-60, -58, 14, 6, 'b02a2a', 90)
G('cil', -63, m.chao(-63, -58) + 9, -58, 1.2, 3, 1.2, '6a4a3a')                   # chaminé
for k in range(6): G('esf', -50 + k * 3, m.chao(-50, -70) + 0.3, -72 + (k % 2), 0.8, 0.3, 0.6, 'e8f4ff')
i_b = K.idx(-150, -70)
m.add('bola_gigante', [round(float(v), 3) for v in P.P[i_b]], round(float(P.yaw[i_b]), 2), (4.0, round(float(P.W[i_b]) - 2.4, 2), 4.6), 3)

# ================================================================== v0.9o LAPÓNIA
# AURORA BOREAL: fitas verdes e azul-turquesa a ondular lá no alto (brilham)
for fita in range(5):
    z0 = -170 + fita * 70; cor = ['3bff9a', '2be0c0', '6affb0', '3bd0ff', '8aff6a'][fita]
    for k in range(26):
        x = -240 + k * 19
        y = 95 + fita * 6 + 10 * math.sin(k * 0.45 + fita)
        G('caixa', x, y, z0 + 14 * math.sin(k * 0.3 + fita * 2), 27, 16 + 6 * math.sin(k * 0.7), 0.6, cor, 8 * math.sin(k * 0.5), BRILHA, forcar=True)
# LINHA DO CÍRCULO POLAR ÁRTICO pintada na estrada (branca, de berma a berma) + placa e postes
i_c = K.idx(30, 70)
for t in range(-8, 9):
    q = K.lado(i_c, t * P.W[i_c] / 8.0, 0.03)
    G('caixa', q[0], q[1], q[2], P.W[i_c] / 4.0, 0.03, 0.5, 'f8f8ff', P.yaw[i_c] + 90, BRILHA, forcar=True)
for sd in (-1, 1):
    q = K.lado(i_c, sd * (P.W[i_c] + 2.5))
    G('cil', q[0], m.chao(q[0], q[2]), q[2], 0.3, 4.5, 0.3, '2a3a6a')
q = K.lado(i_c, -(P.W[i_c] + 2.5), 3.4)
painel('placa_circulo', q[0], q[1], q[2], 6, 1.5, P.yaw[i_c] + 90, 0.08, '14285a', brilha=True)
# IGLUS DE VIDRO (como os do hotel do Ártico) junto ao lago gelado
for k in range(7):
    x, z = -110 + (k % 4) * 14, -140 - (k // 4) * 14
    y = m.chao(x, z)
    if K.invade(x, z, 0, 4, 4, y, y + 4): continue
    G('esf', x, y - 1.6, z, 5.2, 5.2, 5.2, 'cfeaff', 0, COLIDE)
    G('esf', x, y - 1.5, z, 4.6, 4.6, 4.6, 'ffe8b0', 0, BRILHA)                           # luz quente lá dentro
    G('caixa', x, y, z + 2.4, 1.4, 1.8, 1.2, 'f4f6fa')                                   # entrada
# TRENÓS DE HUSKIES (trenó de madeira com 4 cães) perto da quinta das renas
for k in range(3):
    x, z = 20 + k * 9, 100
    y = m.chao(x, z)
    if K.invade(x, z, 0, 3, 8, y, y + 2): continue
    G('caixa', x, y + 0.4, z, 1.4, 0.5, 2.6, '8a5a2e', 0, 0, 'madeira'); G('caixa', x, y + 0.9, z - 1.0, 1.4, 0.9, 0.3, '8a5a2e')
    for c in range(4):
        cx, cz = x + (0.5 if c % 2 else -0.5), z + 2.4 + (c // 2) * 1.4
        G('caixa', cx, y + 0.45, cz, 0.45, 0.45, 1.0, 'c8ccd4' if c % 2 else '4a4a52'); G('esf', cx, y + 0.8, cz + 0.6, 0.4, 0.4, 0.45, 'e8ecf4')
# CABANAS DE PESCA NO GELO no lago (vermelhas, com buraco no gelo ao lado)
for k in range(5):
    x, z = -86 + k * 7, -64 + (k % 2) * 5
    y = m.chao(x, z)
    if K.invade(x, z, 0, 2.5, 2.5, y, y + 3): continue
    G('caixa', x, y, z, 2.0, 2.0, 2.2, 'b02a2a', rng.uniform(0, 40), COLIDE, 'madeira'); G('pir', x, y + 2.0, z, 2.4, 1.0, 2.6, 'f4f6fa')
    G('cil', x + 2.0, y + 0.02, z, 0.8, 0.04, 0.8, '1a2a4a')
# mais renas na quinta (cercado de madeira à volta)
for k in range(8):
    a = k / 8 * math.tau
    G('caixa', 52 + math.cos(a) * 12, m.chao(52, 92) + 0.6, 92 + math.sin(a) * 8, 0.2, 1.2, 9.5, '8a5a2e', math.degrees(a), 0, 'madeira')

m.corrida(moedas=(0.05, 0.19, 0.35, 0.52, 0.68, 0.85), caixas=(0.12, 0.45, 0.79), candeeiros=0, dirigivel=False)
m.add('g_luz', (0, 30, -120), 0, (90, 1.6, 1), 0xffd8b0)
m.gravar()
print('cruzamentos:', len(P.auto_cruzamentos()), '· peças tiradas:', len(K.tirados))
