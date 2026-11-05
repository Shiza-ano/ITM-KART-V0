# GALÁCTICO (v0.7, refeito de raiz): base lunar e estação espacial.
#   PISTA DE ATERRAGEM da base lunar (partida, foguetões nas plataformas) -> HANGAR por dentro (naves estacionadas,
#   braços robóticos, luzes de néon) -> PONTE DE VIDRO por cima da CRATERA (a Terra no céu) -> CAMPO DE ASTEROIDES
#   (METEOROS a cair com aviso) -> ANÉIS da estação (arcos de néon por cima da pista) -> CÚPULAS habitacionais e
#   estufa -> antenas e painéis solares -> partida.
# Uso: python3 Ferramentas/mapa_galactico.py
import math, random, sys, os
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mapas_base import Pista, Mapa, Terreno, ruido2, BRILHA, COLIDE, METAL, SEM_PILAR, RODA_Y
from mapa_kit import Kit
from texturas_arena import placa

INTERIOR, INTERIOR2 = 64, 128
placa('placa_hangar', 'HANGAR 7', 'naves de corrida ITM', (20, 16, 50), (140, 220, 255))
placa('placa_base_lunar', 'BASE LUNAR ITM', 'gravidade: 1/6 · cintos apertados', (20, 16, 50), (255, 210, 63))
rng = random.Random(1969)
PTS = [
    # PISTA DE ATERRAGEM (para este) — partida
    (-80, 4, -120, 8.0), (-30, 4, -122, 8.0), (20, 4, -120, 8.0), (60, 4.5, -112, 8.0),
    # HANGAR (por dentro, para norte)
    (96, 5, -90, 7.0), (112, 5, -56, 7.0), (114, 5, -20, 7.0),
    # PONTE DE VIDRO sobre a cratera (para noroeste)
    (100, 8, 14, 7.0), (70, 12, 42, 7.0), (36, 13, 58, 7.0), (0, 12, 64, 7.0),
    # CAMPO DE ASTEROIDES
    (-36, 10, 80, 7.5), (-74, 8, 92, 7.5), (-110, 7, 76, 7.5), (-128, 6, 44, 7.5),
    # ANÉIS DA ESTAÇÃO (para sul)
    (-138, 5, 6, 7.5), (-136, 4.5, -34, 7.5), (-124, 4, -70, 7.5),
    # CÚPULAS e de volta à pista
    (-108, 4, -100, 7.5),
]
P = Pista(PTS, passo=2.0, suave_y=10)
N = P.N
m = Mapa('ITM_Galactico', 'galactico', P, 1969)
m.extra = dict(ceu='espaco', camadas=['rocha_vulcanica', 'betao', 'betao', 'gelo'], muro='muro_neon', estradaCor='b8c0d8',
               sol='c8b8ff', solInt=1.5, solAlt=35, solRumo=60, ambiente='3a3060', nevoeiroCor='120a28', nevIni=220, nevFim=820,
               ceuTopo='05040f', ceuChao='1a0f30', ceuExposicao=0.35, estradaInterior='piso_estadio', estradaInterior2='piso_estadio')
K = Kit(m, rng)
G, painel, luz = K.G, K.painel, K.luz
HANGAR = K.faixa_idx(96, -90, 114, -20)
PONTE_IDS = K.faixa_idx(100, 14, 0, 64)
for k in HANGAR: P.flags[k] |= INTERIOR
for k in PONTE_IDS: P.flags[k] |= INTERIOR2 | SEM_PILAR

def base(X, Z):
    h = 2 + 3 * ruido2(X, Z, 120, 21)
    cratera = np.exp(-((X - 50) ** 2 + (Z - 60) ** 2) / 2200)
    borda = np.exp(-((np.hypot(X - 50, Z - 60) - 62) ** 2) / 200)
    h = h - 34 * cratera + 6 * borda
    for (cx, cz, r) in ((-60, -30, 18), (40, -40, 14), (-170, 120, 26), (160, 110, 22)):         # crateras pequenas
        d = np.hypot(X - cx, Z - cz)
        h = h - 5 * np.exp(-(d / r) ** 2) + 2 * np.exp(-((d - r) / 4) ** 2)
    return h
def cam(ter):
    C = np.zeros(ter.X.shape + (4,)); C[..., 0] = 1
    C[(ter.d - ter.w) < 3] = (0, 1, 0, 0)
    return C
Terreno(m, base, margem=110, res=257, faixa=3.0, rampa=10.0, camadas_fn=cam,
        sem_aterro=((PONTE_IDS[0] / N, PONTE_IDS[-1] / N),))

# ================================================================== CÉU: Terra, lua e planetas
m.g('esf', -500, 240, 650, 220, 220, 220, '3c8cff', flags=BRILHA)
m.g('esf', -500, 260, 640, 180, 70, 200, 'e8f4ff', flags=BRILHA)                  # nuvens da Terra
for x, y, z, r, c in ((700, 180, -500, 140, 'ff8a3c'), (200, 420, 900, 80, 'c8a0ff'), (-300, 330, -800, 60, 'e0e0f0')):
    m.g('esf', x, y, z, r, r, r, c, flags=BRILHA)
for _ in range(60):                                                                 # estrelas
    a, b = rng.uniform(0, 2 * math.pi), rng.uniform(0.2, 1.2)
    m.g('esf', 900 * math.cos(a) * math.cos(b), 900 * math.sin(b), 900 * math.sin(a) * math.cos(b), 3, 3, 3, 'ffffff', flags=BRILHA)
# ================================================================== PISTA DE ATERRAGEM: luzes, foguetões, torre
for i in K.ao_longo(K.faixa_idx(-80, -120, 60, -112), 6.0):
    for sd in (-1, 1):
        q = K.lado(i, sd * (P.W[i] + 1.6))
        G('cil', q[0], q[1], q[2], 0.4, 0.3, 0.4, '40e0ff' if sd < 0 else 'ff40c8', flags=BRILHA)
def foguetao(x, z, k=1.0):
    y = m.chao(x, z)
    if K.invade(x, z, 0, 10 * k, 10 * k, y, y + 30 * k): return
    G('cil', x, y, z, 10 * k, 1.5 * k, 10 * k, '5a5f6e', flags=METAL)                   # plataforma
    G('cil', x, y + 1.5 * k, z, 3.6 * k, 18 * k, 3.6 * k, 'f2f2f6')
    G('cone', x, y + 19.5 * k, z, 3.6 * k, 6 * k, 3.6 * k, 'e63946')
    for a in range(4):
        G('caixa', x + math.cos(a * math.pi / 2) * 2.4 * k, y + 1.5 * k, z + math.sin(a * math.pi / 2) * 2.4 * k, 0.4 * k, 5 * k, 2.4 * k, 'e63946', a * 90)
    G('cil', x, y + 1.0, z, 2.6 * k, 0.6, 2.6 * k, 'ff8a20', flags=BRILHA)
for (x, z) in ((-60, -150), (0, -154), (50, -150), (-40, -92), (30, -88)): foguetao(x, z, rng.uniform(0.8, 1.2))
K.bloco(-110, m.chao(-110, -140) - 1, -140, 10, 26, 10, 'c8ccd8', 0, COLIDE)
G('cil', -110, m.chao(-110, -140) + 25, -140, 16, 4, 16, '40e0ff', flags=BRILHA)        # torre de controlo
painel('placa_base_lunar', -110, m.chao(-110, -140) + 18, -134.8, 8, 2, 0, 0.08, '14103a', brilha=True)
# ================================================================== HANGAR (por dentro)
K.corredor(HANGAR, 9.0, '3a3f50', None, cor_teto='2a2e3a', folga_lado=6.0, cada_luz=3)
for n_, i in enumerate(K.ao_longo(HANGAR, 8.0)):
    for sd in (-1, 1):
        q = K.lado(i, sd * (P.W[i] + 3.8))
        y = q[1]
        # nave de corrida estacionada (fuselagem, asas, cockpit)
        G('esf', q[0], y + 0.8, q[2], 2.2, 1.2, 5.5, ['e8ecf4', 'ffd23f', 'e63946', '3b6bff'][n_ % 4], P.yaw[i])
        G('caixa', q[0], y + 0.9, q[2], 6.5, 0.2, 2.0, '5a5f6e', P.yaw[i])
        G('esf', q[0], y + 1.5, q[2] + 0.2, 1.0, 0.8, 1.6, '40e0ff', P.yaw[i], BRILHA)
    q2 = K.lado(i, 0, 8.6)
    m.g('caixa', q2[0], q2[1], q2[2], 2 * P.W[i] + 8, 0.2, 0.6, 'ff40c8' if n_ % 2 else '40e0ff', P.yaw[i], BRILHA)
i_h = HANGAR[2]
q = K.lado(i_h, 0, 7.0)
painel('placa_hangar', q[0], q[1], q[2], 10, 2.4, P.yaw[i_h] + 180, 0.1, '14103a', brilha=True)
# ================================================================== PONTE DE VIDRO por cima da cratera
for i in K.ao_longo(PONTE_IDS, 4.0):
    p = P.P[i]; w = P.W[i]; yaw = P.yaw[i]
    m.g('caixa', p[0], p[1] - 0.6, p[2], 2 * w + 1, 0.4, 4.1, 'a9e0ff', yaw)
    for sd in (-1, 1):
        q = K.lado(i, sd * (w + 0.8))
        m.g('caixa', q[0], p[1], q[2], 0.2, 1.4, 4.1, 'a9e0ff', yaw)
        m.g('caixa', q[0], p[1] + 1.4, q[2], 0.3, 0.2, 4.1, '40e0ff', yaw, BRILHA)
    yc = m.chao(p[0], p[2])
    if (i // 2) % 6 == 0:
        m.g('cil', p[0], yc, p[2], 1.4, p[1] - yc - 0.6, 1.4, '5a5f6e', 0, METAL)
# ================================================================== CAMPO DE ASTEROIDES: rochas a flutuar e meteoros
for _ in range(70):
    x, z = rng.uniform(-170, 40), rng.uniform(40, 150)
    d, i = P.arvore.query([x, z])
    if d < P.W[i] + 3: continue
    r = rng.uniform(1.5, 7)
    y = m.chao(x, z) + rng.uniform(3, 26)
    G('esf', x, y, z, r, r * 0.8, r * 1.1, rng.choice(['6a6470', '7a7480', '5a5460']), rng.uniform(0, 180), 0, 'rocha_vulcanica')
AST = K.faixa_idx(-36, 80, -128, 44)
for f in (0.3, 0.75):
    i = AST[int(len(AST) * f)]
    m.add('bomba', [round(float(v), 3) for v in P.P[i]], round(float(P.yaw[i]), 2), (round(float(P.W[i]), 2), 7.0 + f * 2, f), 2)
# ================================================================== ANÉIS DA ESTAÇÃO (arcos de néon por cima da pista)
ANEIS = K.faixa_idx(-138, 6, -124, -70)
for n_, i in enumerate(K.ao_longo(ANEIS, 10.0)):
    for a in range(13):
        ang = math.pi * a / 12
        q = K.lado(i, math.cos(ang) * (P.W[i] + 2.5), math.sin(ang) * (P.W[i] + 3))
        G('esf', q[0], q[1], q[2], 1.0, 1.0, 1.0, 'ff40c8' if n_ % 2 else '40e0ff', flags=BRILHA, forcar=True)
# ================================================================== CÚPULAS, ESTUFA, ANTENAS, PAINÉIS SOLARES
for (x, z, r, c) in ((-150, -110, 16, 'a9e0ff'), (-80, -70, 12, 'e8ecf4'), (-170, -60, 10, '9fffb0'), (150, -60, 14, 'e8ecf4')):
    y = m.chao(x, z)
    if K.invade(x, z, 0, r * 2, r * 2, y, y + r): continue
    G('esf', x, y - r * 0.2, z, r * 2, r * 1.2, r * 2, c, flags=COLIDE)
    G('cil', x, y, z, r * 2.1, 1.2, r * 2.1, '5a5f6e', flags=METAL)
    if c == '9fffb0':
        for k in range(8): G('esf', x + rng.uniform(-r * 0.6, r * 0.6), y + 1, z + rng.uniform(-r * 0.6, r * 0.6), 2, 2.6, 2, '3fa25a')
for k in range(10):
    x, z = 140 + (k % 5) * 8, -120 + (k // 5) * 10
    y = m.chao(x, z)
    if K.invade(x, z, 0, 7, 4, y, y + 3): continue
    G('cil', x, y, z, 0.3, 2, 0.3, '9aa0a8', flags=METAL); G('caixa', x, y + 2, z, 7, 0.15, 3.6, '1e3a6e', 20, METAL)
for (x, z) in ((170, 20), (-200, 0)):
    y = m.chao(x, z)
    G('cil', x, y, z, 1.0, 18, 1.0, '9aa0a8', flags=METAL)
    G('esf', x, y + 18, z, 12, 4, 12, 'e8ecf4', 30); G('esf', x, y + 18.5, z, 0.8, 0.8, 0.8, 'ff4040', flags=BRILHA)
m.corrida(moedas=(0.05, 0.2, 0.36, 0.53, 0.7, 0.86), caixas=(0.12, 0.46, 0.8), candeeiros=0, dirigivel=False)
m.add('g_luz', (0, 60, 0), 0, (140, 1.2, 1), 0xc8b8ff)
m.gravar()
print('cruzamentos:', len(P.auto_cruzamentos()), '· peças tiradas:', len(K.tirados))
