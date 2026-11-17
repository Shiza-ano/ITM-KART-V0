# BASE MECHA (v0.9q, mapa novo de 3 voltas): o quartel-general do MECHA PAULO e do MECHA DINO, onde planeiam a queda
# do MAGMA e do ESPECTRO.
#   PARTIDA na pista de testes (placas de turbo, néon azul) -> HANGAR coberto com os fatos-robô gigantes em construção,
#   braços robóticos e faíscas -> passadiço por cima do FOSSO dos reatores -> volta à SALA DE GUERRA ao ar livre: a mesa
#   holográfica gigante (o Mecha Paulo e o Mecha Dino gigantes à volta, a olhar para os HOLOGRAMAS do Magma e do Espectro)
#   -> rampa de lançamento de foguetões, antenas de radar e o ecrã "OPERAÇÃO QUEDA" -> partida.
# Os gigantes e os hologramas são postos em jogo pelo ITMMundoEspectro (cena ITM_Mecha).
# Uso: python3 Ferramentas/mapa_mecha.py
import math, random, sys, os
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mapas_base import Pista, Mapa, Terreno, ruido2, BRILHA, COLIDE, METAL
from mapa_kit import Kit
from texturas_arena import placa

placa('placa_mecha_plano', 'OPERAÇÃO QUEDA', 'alvos: MAGMA · ESPECTRO', (10, 24, 48), (90, 230, 255))
placa('placa_mecha_hangar', 'HANGAR MECHA 01', 'Mecha Paulo · Mecha Dino', (30, 34, 44), (255, 210, 63))
rng = random.Random(6262)
PTS = [
    # PISTA DE TESTES (partida, para este)
    (-100, 0, -110, 8), (-50, 0, -116, 8), (0, 0, -112, 8),
    # entra no HANGAR (para norte)
    (40, 0, -96, 7), (64, 0, -66, 7), (70, 0, -30, 7), (64, 0, 4, 7),
    # PASSADIÇO sobre o fosso dos reatores (sobe)
    (44, 3, 34, 6.5), (14, 6, 50, 6.5), (-20, 6, 52, 6.5), (-52, 3, 44, 6.5),
    # a oeste, pela rampa dos foguetões e o radar (a SALA DE GUERRA fica no meio da volta)
    (-90, 1, 50, 7.5), (-130, 1, 36, 7.5), (-152, 0, 0, 7.5), (-150, 0, -50, 7.5), (-130, 0, -96, 8),
]
S = 1.55
PTS = [(x * S, y, z * S, w) for (x, y, z, w) in PTS]
P = Pista(PTS, passo=2.0, suave_y=12)
N = P.N
m = Mapa('ITM_Mecha', 'mecha', P, 6262)
m.extra = dict(ceu='noite', camadas=['betao', 'calcada_cinza', 'betao', 'asfalto'], muro='muro_neon', muroCor='3ad8ff',
               estradaCor='4a5060', sol='9ab8ff', solInt=0.7, solAlt=40, solRumo=-60, ambiente='4a5a7a', nevoeiroCor='101830',
               nevIni=140, nevFim=700, ceuTopo='081028', ceuChao='243a6a', ceuExposicao=0.35)
K = Kit(m, rng)
_idx, _faixa = K.idx, K.faixa_idx
K.idx = lambda x, z: _idx(x * S, z * S)
K.faixa_idx = lambda a, b, c, d: _faixa(a * S, b * S, c * S, d * S)
G, luz, painel = K.G, K.luz, K.painel
HX, HZ = -40 * S, -30 * S          # mesa holográfica (o ITMMundoEspectro usa o mesmo sítio)
FOSSO = (-30 * S, 30 * S, 50 * S, 70 * S)


def base(X, Z):
    h = -0.3 + 0.6 * ruido2(X, Z, 70, 41) + np.clip(np.hypot(X, Z) - 260, 0, 80) * 0.5
    dentro = (X > FOSSO[0]) & (X < FOSSO[2]) & (Z > FOSSO[1]) & (Z < FOSSO[3])
    return np.where(dentro, -9.0, h)


Terreno(m, base, margem=110, res=257, faixa=3.0, rampa=8.0)
NEON, NEON2, METALC, METALE = '3ad8ff', 'ffd23f', '8a94a6', '3a404c'

# ================================================================== chão com linhas de néon e placas de turbo na pista de testes
for _ in range(140):
    x, z = rng.uniform(-260, 260), rng.uniform(-220, 220)
    d, i = P.arvore.query([x, z])
    if d < P.W[i] + 4 or d > 120: continue
    y = m.chao(x, z)
    G('caixa', x, y + 0.02, z, rng.choice([0.4, 0.6]), 0.05, rng.uniform(10, 30), rng.choice([NEON, NEON, NEON2]), rng.choice([0, 90]), BRILHA)

# ================================================================== HANGAR coberto com os mechas em construção
HG = K.faixa_idx(40, -96, 64, 4)
K.corredor(HG, 11.0, METALE, cor_teto='2a2e38', folga_lado=7.0, passo=4.0, cada_luz=3)
painel('placa_mecha_hangar', P.P[HG[0], 0] - 6, 10.5, P.P[HG[0], 2] - 4, 12, 3, 90, 0.1, '1a1e26', brilha=True)
def mecha(x, z, yaw, cor, k=1.0):
    """fato-robô gigante em construção (andaimes à volta)"""
    y = m.chao(x, z)
    a = math.radians(yaw); fx, fz = math.sin(a), math.cos(a)
    for l in (-1, 1):
        lx, lz = math.cos(a) * l * 2.2 * k, -math.sin(a) * l * 2.2 * k
        G('caixa', x + lx, y, z + lz, 2.2 * k, 7 * k, 2.6 * k, cor, yaw, COLIDE, forcar=True)                 # pernas
        G('caixa', x + lx * 1.9, y + 9 * k, z + lz * 1.9, 1.8 * k, 6 * k, 1.8 * k, cor, yaw, forcar=True)     # braços
        G('esf', x + lx * 1.9, y + 15.5 * k, z + lz * 1.9, 3.2 * k, 3 * k, 3.2 * k, METALE, forcar=True)       # ombros
    G('caixa', x, y + 7 * k, z, 6.4 * k, 8 * k, 4 * k, cor, yaw, forcar=True)                                 # tronco
    G('cil', x + fx * 2.05 * k, y + 11 * k, z + fz * 2.05 * k, 2.2 * k, 0.3 * k, 2.2 * k, NEON, yaw, BRILHA, forcar=True)   # núcleo
    G('caixa', x, y + 15 * k, z, 4.2 * k, 3.6 * k, 3.8 * k, cor, yaw, forcar=True)                            # cabeça
    G('caixa', x + fx * 1.95 * k, y + 16 * k, z + fz * 1.95 * k, 3.4 * k, 0.8 * k, 0.2 * k, 'ff3a4a', yaw, BRILHA, forcar=True)   # visor
    for h in range(4):   # andaime
        G('caixa', x - fx * 4 * k, y + h * 5 * k, z - fz * 4 * k, 10 * k, 0.4, 1.5, NEON2, yaw, forcar=True)
for k_, i in enumerate(K.ao_longo(HG, 14.0)):
    sd = 1 if k_ % 2 else -1
    q = K.lado(i, sd * (P.W[i] + 3.6))
    if k_ % 2 == 0: mecha(q[0], q[2], float(P.yaw[i]) - 90 * sd, 'c8ccd4' if k_ % 4 == 0 else '2f6bea', 0.55)
    else:
        G('caixa', q[0], P.P[i, 1], q[2], 1.6, 6, 1.6, '4a505c', 0, COLIDE, forcar=True)                     # braço robótico
        G('caixa', q[0] - sd * 1.5, P.P[i, 1] + 6, q[2], 4, 0.8, 0.8, NEON2, float(P.yaw[i]), forcar=True)
        G('esf', q[0] - sd * 3.5, P.P[i, 1] + 6, q[2], 0.6, 0.6, 0.6, 'fff2a0', flags=BRILHA, forcar=True)     # faísca
luz(P.P[HG[len(HG) // 2], 0], 8, P.P[HG[len(HG) // 2], 2], 40, 2.0, '9ad8ff')

# ================================================================== FOSSO dos reatores (por baixo do passadiço)
cx, cz = (FOSSO[0] + FOSSO[2]) / 2, (FOSSO[1] + FOSSO[3]) / 2
for k in range(5):
    x = FOSSO[0] + 10 + k * (FOSSO[2] - FOSSO[0] - 20) / 4
    m.g('cil', x, -9, cz, 7, 6, 7, METALE, 0, METAL)
    m.g('cil', x, -3, cz, 5, 1.2, 5, NEON, 0, BRILHA)
    m.g('esf', x, -1.2, cz, 3, 3, 3, 'bff8ff', 0, BRILHA)
luz(cx, -2, cz, 50, 3.0, '6ae8ff')
PS = K.faixa_idx(44, 34, -52, 40)
for n_, i in enumerate(K.ao_longo(PS, 4.0)):
    for sd in (-1, 1):
        q = K.lado(i, sd * (P.W[i] + 0.7))
        m.g('caixa', q[0], P.P[i, 1] - 0.2, q[2], 0.3, 1.2, 4.2, NEON, P.yaw[i], COLIDE | BRILHA)
        if n_ % 3 == 0: m.g('cil', q[0], -9, q[2], 0.7, P.P[i, 1] + 9, 0.7, METALC, 0, METAL)

# ================================================================== SALA DE GUERRA: mesa holográfica gigante
hy = m.chao(HX, HZ)
m.g('cil', HX, hy - 0.5, HZ, 34, 3.5, 34, METALE, 0, COLIDE | METAL)
m.g('cil', HX, hy + 3.0, HZ, 30, 0.2, 30, NEON, 0, BRILHA)
m.g('cil', HX, hy + 3.1, HZ, 26, 0.25, 26, '0a1830')
for k in range(16):   # grelha do mapa holográfico
    t = (k - 7.5) * 1.6
    m.g('caixa', HX + t, hy + 3.4, HZ, 0.12, 0.05, 24, NEON, 0, BRILHA)
    m.g('caixa', HX, hy + 3.4, HZ + t, 24, 0.05, 0.12, NEON, 0, BRILHA)
for (dx, dz, c) in ((-5, -4, 'ff6a1a'), (5, 4, 'b040ff')):   # os "alvos" marcados no mapa (Magma laranja, Espectro roxo)
    m.g('cil', HX + dx, hy + 3.4, HZ + dz, 3, 0.1, 3, c, 0, BRILHA)
    m.g('cil', HX + dx, hy + 3.4, HZ + dz, 0.3, 12, 0.3, c, 0, BRILHA)
luz(HX, hy + 10, HZ, 50, 2.6, '5ae0ff')
# ecrã gigante "OPERAÇÃO QUEDA"
painel('placa_mecha_plano', HX - 26, hy + 12, HZ, 22, 5.5, 90, 0.2, '0a1424', brilha=True)
G('caixa', HX - 26.3, hy, HZ, 0.8, 12, 1.2, METALE, 90, COLIDE, forcar=True)

# ================================================================== rampa de foguetões e antenas de radar (oeste)
for (x, z) in ((-200 * S, 40 * S), (-210 * S, -20 * S), (-190 * S, -80 * S)):
    y = m.chao(x, z)
    if K.invade(x, z, 0, 8, 8, y, y + 30): continue
    G('caixa', x, y, z, 7, 2, 7, METALE, 0, COLIDE, forcar=True)
    G('cil', x, y + 2, z, 2.6, 20, 2.6, 'f2f2f2', forcar=True)
    G('cone', x, y + 22, z, 2.6, 5, 2.6, 'e63946', forcar=True)
    for l in (-1, 1): G('cone', x + l * 1.6, y + 2, z, 1.4, 4, 0.4, 'e63946', forcar=True)
    G('caixa', x + 4.5, y, z, 1.2, 26, 1.2, NEON2, 0, forcar=True)                     # torre de lançamento
    luz(x, y + 6, z, 30, 1.6, 'ffb060')
for (x, z) in ((-120 * S, 140 * S), (60 * S, 120 * S), (140 * S, -40 * S)):
    y = m.chao(x, z)
    if K.invade(x, z, 0, 10, 10, y, y + 20): continue
    G('cil', x, y, z, 1.6, 12, 1.6, METALC, forcar=True)
    G('esf', x, y + 13, z, 14, 4, 14, 'e8ecf4', 30, forcar=True)
    G('cil', x, y + 15, z, 0.4, 4, 0.4, METALE, forcar=True); G('esf', x, y + 19, z, 1, 1, 1, 'ff3a4a', flags=BRILHA, forcar=True)
# contentores e tanques de combustível espalhados
for _ in range(120):
    x, z = rng.uniform(-260, 260), rng.uniform(-220, 220)
    d, i = P.arvore.query([x, z])
    if not (P.W[i] + 4 < d < 60): continue
    y = m.chao(x, z)
    if rng.random() < 0.6: G('caixa', x, y, z, 2.6, 2.6, 6, rng.choice(['2f6bea', 'c8ccd4', 'ffd23f', '3a404c']), rng.choice([0, 90]) + rng.uniform(-5, 5), COLIDE)
    else: G('cil', x, y, z, 4, 5, 4, 'd8dce4', 0, COLIDE | METAL)

m.corrida(rampas=((0.06, 10), (0.66, 10)), moedas=(0.05, 0.2, 0.36, 0.53, 0.7, 0.86), caixas=(0.13, 0.46, 0.79), candeeiros=8, dirigivel=False)
m.add('g_luz', (0, 40, 0), 0, (120, 0.8, 1), 0x7ab8ff)
m.gravar()
print('cruzamentos:', len(P.auto_cruzamentos()), '· peças tiradas:', len(K.tirados))
