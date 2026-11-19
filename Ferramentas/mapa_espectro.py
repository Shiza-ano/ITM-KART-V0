# REINO DO ESPECTRO (v0.9r, refeito: "os efeitos estão perfeitos, mas a pista devia ser menos redonda e parece um mapa do
# Magma; precisa de identidade do Espectro, não só lava e cores do Magma"). Modelo: o Dino vs Magma (zonas que contam
# uma história, marcos que se veem de longe). Aqui não há lava nenhuma: é o mundo das SOMBRAS — roxo, preto, branco
# fantasma e ciano espectral.
#   CEMITÉRIO DOS PILOTOS (partida: campas com volantes, árvores mortas, lanternas-fantasma, grades de ferro)
#   -> curva a 90° para dentro da CATEDRAL DE OBSIDIANA (nave comprida com vitrais roxos, colunas, lustres; sai por
#   outra curva a 90°) -> PONTE DE CORRENTES sobre o ABISMO (um poço sem fundo que brilha lá em baixo, correntes a
#   flutuar) -> gancho -> SALÃO DOS ESPELHOS (chicane entre monólitos de obsidiana espelhada) -> DESFILADEIRO DE CRISTAIS
#   (cristais em arco por cima da estrada) -> ALTAR DO ESPECTRO (anel de obeliscos, o olho, o portal) -> ZIGUEZAGUE das
#   almas a descer para o cemitério. No meio, o ESPINHO DE CRISTAL do Espectro a sair de um poço de sombra.
#   Ao longe, dois ESPECTROS gigantes (a sombra e o reflexo) a ver a corrida (ITMMundoEspectro).
# Uso: python3 Ferramentas/mapa_espectro.py
import math, random, sys, os
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mapas_base import Pista, Mapa, Terreno, ruido2, BRILHA, COLIDE, METAL, PONTE as F_PONTE
from mapa_kit import Kit

rng = random.Random(2110)
PTS = [
    # CEMITÉRIO DOS PILOTOS (partida, para este)
    (-80, 0, -112, 7.5), (-30, 0, -114, 7.5), (16, 0, -112, 7.5),
    # curva a 90° para norte: a nave da CATEDRAL; sai a 90° para este
    (46, 0, -108, 7.5), (56, 0, -84, 7.0), (58, 0, -50, 7.0), (60, 0, -20, 7.0), (74, 0, -6, 7.0), (100, 1, -4, 7.5),
    # PONTE DE CORRENTES sobre o ABISMO (para norte, a subir)
    (128, 3, 12, 7.0), (138, 6, 44, 7.0), (136, 7, 76, 7.0),
    # gancho
    (120, 6, 102, 7.5), (88, 5, 104, 7.5),
    # SALÃO DOS ESPELHOS (chicane para oeste)
    (62, 3, 112, 7.5), (38, 2, 92, 7.5), (12, 1, 112, 7.5), (-14, 0, 92, 7.5),
    # DESFILADEIRO DE CRISTAIS
    (-46, 0, 104, 7.5), (-82, 1, 100, 7.5),
    # ALTAR DO ESPECTRO (gancho apertado à volta do altar)
    (-108, 2, 80, 7.5), (-114, 2, 52, 7.5), (-130, 1, 28, 8),
    # ZIGUEZAGUE das almas a descer
    (-108, 0, 2, 7.5), (-134, 0, -24, 7.5), (-112, 0, -50, 7.5), (-122, 0, -84, 7.5), (-104, 0, -104, 7.5),
]
S = 1.3
PTS = [(x * S, y, z * S, w) for (x, y, z, w) in PTS]
P = Pista(PTS, passo=2.0, suave_y=12)
N = P.N
m = Mapa('ITM_Espectro', 'espectro', P, 2110)
m.extra = dict(ceu='noite', camadas=['rocha_vulcanica', 'terra', 'betao', 'lama'], muro='pedra_castelo', muroCor='2a2236',
               estradaCor='3e3a4a', sol='b8a0ff', solInt=0.8, solAlt=18, solRumo=160, ambiente='34284a', nevoeiroCor='1a1030',
               nevIni=60, nevFim=420, ceuTopo='0a0418', ceuChao='3a1a5a', ceuExposicao=0.5)
K = Kit(m, rng)
_idx, _faixa = K.idx, K.faixa_idx
K.idx = lambda x, z: _idx(x * S, z * S)
K.faixa_idx = lambda a, b, c, d: _faixa(a * S, b * S, c * S, d * S)
G, luz, painel = K.G, K.luz, K.painel

ROXO, ROXO2, ROXO_E, CIANO, FANT, OBS = 'b040ff', 'd070ff', '5a1a9a', '6af0ff', 'e8e4ff', '15101c'
ABISMO = (112 * S, 0 * S, 162 * S, 92 * S)            # poço sem fundo debaixo da ponte
CX, CZ = 0 * S, 0 * S                                  # poço de sombra com o espinho de cristal
PT = K.faixa_idx(100, -4, 136, 76)                     # índices da ponte


def dentro(X, Z, r):
    return (X > r[0]) & (X < r[2]) & (Z > r[1]) & (Z < r[3])


def base(X, Z):
    h = -0.5 + 2.2 * ruido2(X, Z, 45, 22) + np.clip(np.hypot(X, Z) - 220, 0, 80) * 0.7
    h = np.where(dentro(X, Z, ABISMO), -60.0, h)                                   # o abismo
    h = h - np.clip(46 - np.hypot(X - CX, Z - CZ), 0, 46) * 0.5                    # poço de sombra no meio
    return h


f0, f1 = PT[0] / N, PT[-1] / N
Terreno(m, base, margem=100, res=257, faixa=3.0, rampa=9.0, sem_aterro=((f0, f1),))
for i in PT: P.flags[i] |= F_PONTE


def chao(x, z): return m.chao(x, z)


def lanterna(x, z, y=None, cor=CIANO):
    """lanterna-fantasma: poste preto torto e uma chama fria a brilhar"""
    y = chao(x, z) if y is None else y
    if K.invade(x, z, 0, 1.2, 1.2, y, y + 5): return
    G('cil', x, y, z, 0.25, 4.2, 0.25, '1a1420', forcar=True)
    G('caixa', x + 0.6, y + 4.0, z, 1.4, 0.15, 0.15, '1a1420', forcar=True)
    G('esf', x + 1.2, y + 3.4, z, 0.55, 0.75, 0.55, cor, 0, BRILHA, forcar=True)


def arvore_morta(x, z, k=1.0):
    y = chao(x, z)
    if K.invade(x, z, 0, 4 * k, 4 * k, y, y + 10 * k): return
    G('cone', x, y, z, 1.2 * k, 7 * k, 1.2 * k, '1c1622', forcar=True)
    for a in range(rng.randrange(3, 6)):
        ang = rng.uniform(0, 360); alt = rng.uniform(3, 6.5) * k
        G('caixa', x + math.sin(math.radians(ang)) * 1.6 * k, y + alt, z + math.cos(math.radians(ang)) * 1.6 * k, 0.3 * k, 0.3 * k, 3.6 * k, '1c1622', ang + rng.uniform(-30, 30), forcar=True)


def fogo_fatuo(x, y, z, k=1.0):
    """chama espectral (roxa e ciano, não laranja)"""
    G('cone', x, y, z, 1.4 * k, 2.6 * k, 1.4 * k, ROXO, flags=BRILHA, forcar=True)
    G('cone', x, y, z, 0.7 * k, 3.4 * k, 0.7 * k, CIANO, flags=BRILHA, forcar=True)


# ================================================================== CEMITÉRIO DOS PILOTOS (sul)
for _ in range(320):
    x, z = rng.uniform(-170, 40) * S, rng.uniform(-175, -70) * S
    d, i = P.arvore.query([x, z])
    if not (P.W[i] + 3 < d < 55): continue
    y = chao(x, z); yaw = rng.uniform(-12, 12) + 90
    r_ = rng.random()
    if r_ < 0.55:   # campa com um volante gravado
        if K.invade(x, z, yaw, 2, 1, y, y + 3): continue
        G('caixa', x, y - 0.3, z, 1.8, 2.2, 0.5, rng.choice(['4a4656', '5a5668', '3a3646']), yaw, COLIDE)
        G('cilh', x, y + 1.3, z, 0.9, 0.9, 0.56, '2a2636', yaw, forcar=True)
        G('caixa', x, y - 0.2, z, 1.8, 0.3, 3.0, '2a2a2e', yaw)
    elif r_ < 0.7: arvore_morta(x, z, rng.uniform(0.8, 1.5))
    elif r_ < 0.8: lanterna(x, z)
    else: G('esf', x, y + 1.6, z, 1.6, 2.2, 1.6, FANT, 0, BRILHA)   # alma a pairar
for k_, i in enumerate(K.ao_longo(K.faixa_idx(-80, -112, 16, -112), 3.0)):    # grades de ferro com pontas
    for sd in (-1, 1):
        q = K.lado(i, sd * (P.W[i] + 4.5))
        m.g('caixa', q[0], q[1], q[2], 0.15, 2.2, 3.0, '18141e', P.yaw[i])
        if k_ % 2 == 0: m.g('cone', q[0], q[1] + 2.2, q[2], 0.3, 0.6, 0.3, '18141e')
# mausoléu com cúpula e porta a brilhar
MX, MZ = -40 * S, -150 * S
my = chao(MX, MZ)
G('caixa', MX, my - 0.5, MZ, 18, 10, 14, '2a2636', 0, COLIDE, 'betao', forcar=True)
G('esf', MX, my + 9.5, MZ, 8, 6, 6, '1e1a28', forcar=True)
G('caixa', MX, my, MZ + 7.1, 4, 6, 0.3, ROXO, 0, BRILHA, forcar=True)
for dx in (-7, 7): G('cil', MX + dx, my, MZ + 7.4, 0.9, 9.5, 0.9, '4a4656', forcar=True)
luz(MX, my + 4, MZ + 10, 30, 1.6, 'b070ff')
luz(-30 * S, 6, -112 * S, 45, 1.6, '8af0ff')

# ================================================================== CATEDRAL DE OBSIDIANA (a nave por onde a estrada passa)
CT = K.faixa_idx(54, -96, 66, -8)
K.corredor(CT, 22.0, '1c1626', cor_teto='120c1a', folga_lado=6.0, passo=4.0, cada_luz=4)
for k_, i in enumerate(K.ao_longo(CT, 8.0)):
    for sd in (-1, 1):
        q = K.lado(i, sd * (P.W[i] + 5.6))
        m.g('cil', q[0], q[1], q[2], 1.6, 20, 1.6, '2a2236', 0, COLIDE)                      # colunas
        q2 = K.lado(i, sd * (P.W[i] + 6.3))
        m.g('caixa', q2[0], q2[1] + 6, q2[2], 0.2, 11, 4.2, ROXO if k_ % 2 else CIANO, P.yaw[i], BRILHA)   # vitrais
        m.g('caixa', q2[0], q2[1] + 11.5, q2[2], 0.25, 0.6, 4.4, '0a0610', P.yaw[i])
    if k_ % 2 == 0:   # lustres de velas roxas
        q = K.lado(i, 0, 15)
        m.g('cil', q[0], q[1], q[2], 4, 0.4, 4, '18141e')
        for a in range(6):
            ang = a * math.pi / 3
            m.g('cone', q[0] + math.cos(ang) * 1.8, q[1] + 0.4, q[2] + math.sin(ang) * 1.8, 0.3, 0.9, 0.3, ROXO2, 0, BRILHA)
        m.g('cil', q[0], q[1] + 0.4, q[2], 0.08, 6, 0.08, '18141e')
# fachada e torres da catedral (veem-se de longe) e a rosácea
CX0, CZ0 = 60 * S, -110 * S
cy0 = chao(CX0, CZ0)
for dx in (-16, 16):
    G('caixa', CX0 + dx, cy0 - 1, CZ0 - 6, 8, 40, 8, '1c1626', 0, COLIDE, forcar=True)
    G('pir', CX0 + dx, cy0 + 39, CZ0 - 6, 8.4, 18, 8.4, '120c1a', forcar=True)
    G('esf', CX0 + dx, cy0 + 58, CZ0 - 6, 1, 1, 1, ROXO, 0, BRILHA, forcar=True)
G('cil', CX0, cy0 + 28, CZ0 - 10.1, 9, 0.4, 9, ROXO, 90, BRILHA, forcar=True)
for a in range(8):
    ang = a * math.pi / 4
    G('caixa', CX0 + math.cos(ang) * 2.4, cy0 + 28 + math.sin(ang) * 2.4, CZ0 - 10.4, 0.4, 4.6, 0.3, OBS, math.degrees(ang), 0, forcar=True)
luz(CX0, cy0 + 12, -60 * S, 60, 2.2, 'b050ff')

# ================================================================== PONTE DE CORRENTES sobre o ABISMO
ax0, az0, ax1, az1 = ABISMO
m.g('caixa', (ax0 + ax1) / 2, -40, (az0 + az1) / 2, ax1 - ax0 - 6, 0.6, az1 - az0 - 6, ROXO_E, 0, BRILHA)     # o brilho lá no fundo
for _ in range(30):   # névoa a subir do abismo
    x, z = rng.uniform(ax0 + 6, ax1 - 6), rng.uniform(az0 + 6, az1 - 6)
    m.g('esf', x, rng.uniform(-30, -6), z, rng.uniform(4, 9), rng.uniform(2, 4), rng.uniform(4, 9), '3a2a5a')
luz((ax0 + ax1) / 2, -10, (az0 + az1) / 2, 80, 2.6, '9a40ff')
for n_, i in enumerate(K.ao_longo(PT, 4.0)):
    p = P.P[i]; w = P.W[i]; yaw = P.yaw[i]
    for sd in (-1, 1):
        q = K.lado(i, sd * (w + 0.8))
        m.g('caixa', q[0], p[1] - 0.2, q[2], 0.4, 1.2, 4.2, '24202c', yaw, COLIDE | METAL)
        if n_ % 3 == 0:   # torres das correntes
            m.g('caixa', q[0], p[1] - 0.3, q[2], 1.2, 9, 1.2, '24202c', yaw)
            m.g('esf', q[0], p[1] + 9, q[2], 0.6, 0.6, 0.6, CIANO, 0, BRILHA)
    if n_ % 3 == 0:
        for k in range(6):   # elos de corrente por baixo do tabuleiro, a descer para o abismo
            q = K.lado(i, (k - 2.5) * 2.2, -1.2 - k * 3.0)
            m.g('cilh', q[0], q[1], q[2], 1.2, 1.2, 0.3, '3a3446', yaw + (90 if k % 2 else 0))
for _ in range(16):   # correntes partidas a flutuar no ar
    x, z = rng.uniform(ax0 - 20, ax1 + 20), rng.uniform(az0, az1)
    y = rng.uniform(10, 30); yaw = rng.uniform(0, 180)
    for k in range(5): m.g('cilh', x + k * 1.6, y + math.sin(k) * 0.6, z, 1.4, 1.4, 0.35, '3a3446', yaw + (90 if k % 2 else 0))

# ================================================================== SALÃO DOS ESPELHOS (monólitos de obsidiana espelhada)
for _ in range(70):
    x, z = rng.uniform(-30, 90) * S, rng.uniform(70, 140) * S
    d, i = P.arvore.query([x, z])
    if not (P.W[i] + 3 < d < 40): continue
    y = chao(x, z); yaw = rng.uniform(0, 180); alto = rng.uniform(6, 16)
    if K.invade(x, z, yaw, 4, 1.4, y, y + alto): continue
    G('caixa', x, y - 0.5, z, rng.uniform(2.5, 4.5), alto, 0.9, '0e0a14', yaw, COLIDE | METAL)
    G('caixa', x, y + 0.5, z, 0.3, alto - 2, 0.95, CIANO if rng.random() < 0.4 else ROXO2, yaw, BRILHA)
luz(25 * S, 8, 102 * S, 50, 1.8, '8af0ff')

# ================================================================== DESFILADEIRO DE CRISTAIS (arcos por cima da estrada)
CRIS = [ROXO, '8a2be2', ROXO2, ROXO_E, CIANO]
def cristal(x, z, k=1.0):
    y = chao(x, z)
    if K.invade(x, z, 0, 4 * k, 4 * k, y, y + 14 * k): return
    for a in range(rng.randrange(2, 5)):
        dx, dz = rng.uniform(-1.6, 1.6) * k, rng.uniform(-1.6, 1.6) * k
        c = rng.choice(CRIS)
        m.g('cone', x + dx, y - 0.5, z + dz, 1.4 * k, rng.uniform(4, 14) * k, 1.4 * k, c, rng.uniform(0, 90), BRILHA if c != ROXO_E else 0)
for _ in range(140):
    x, z = rng.uniform(-110, -20) * S, rng.uniform(70, 150) * S
    d, i = P.arvore.query([x, z])
    if P.W[i] + 3 < d < 45: cristal(x, z, rng.uniform(0.6, 1.6))
DC = K.faixa_idx(-46, 104, -82, 100)
for i in K.ao_longo(DC, 14.0):   # cristais em arco a cruzar por cima da estrada
    a_ = K.lado(i, -(P.W[i] + 4)); b_ = K.lado(i, P.W[i] + 4)
    for t in range(9):
        u = t / 8.0
        x = a_[0] + (b_[0] - a_[0]) * u; z = a_[2] + (b_[2] - a_[2]) * u
        y = P.P[i, 1] + 9.5 * math.sin(u * math.pi) + 0.5
        if 0.15 < u < 0.85: m.g('esf', x, y + 1.0, z, 1.5, 1.5, 1.5, ROXO2 if t % 2 else ROXO, 0, BRILHA)
        else: m.g('cone', x, P.P[i, 1] - 0.5, z, 1.6, 10, 1.6, ROXO, 0, BRILHA)
luz(-64 * S, 8, 102 * S, 50, 2.2, 'c060ff')

# ================================================================== ALTAR DO ESPECTRO
AX, AZ = -150 * S, 55 * S
ay = chao(AX, AZ)
G('cil', AX, ay - 1, AZ, 30, 2, 30, '1a1420', flags=COLIDE, tex='rocha_vulcanica', forcar=True)
for k in range(10):
    a = k * math.pi * 2 / 10
    x, z = AX + math.cos(a) * 13, AZ + math.sin(a) * 13
    G('pir', x, ay + 1, z, 2.2, 16, 2.2, OBS, math.degrees(a), forcar=True)
    G('caixa', x, ay + 6 + (k % 3), z, 0.5, 1.6, 2.3, ROXO if k % 2 else CIANO, math.degrees(-a), BRILHA, forcar=True)
G('esf', AX, ay + 14, AZ, 5, 5, 5, ROXO, flags=BRILHA, forcar=True)
G('esf', AX, ay + 14, AZ + 2.3, 2, 2, 1.2, '1a0a24', forcar=True)
for k in range(3):   # anéis à volta do olho
    G('cilh', AX, ay + 14, AZ, 12 + k * 3, 12 + k * 3, 0.4, CIANO if k == 1 else ROXO2, k * 60, BRILHA, forcar=True)
luz(AX, ay + 12, AZ, 60, 3.0, 'b050ff')
i_p = K.idx(-112, 50)
for sd in (-1, 1):
    q = K.lado(i_p, sd * (P.W[i_p] + 2.2))
    G('caixa', q[0], q[1] - 1, q[2], 2.4, 13, 2.4, OBS, P.yaw[i_p], COLIDE, forcar=True)
q = K.lado(i_p, 0, 11)
G('caixa', q[0], q[1], q[2], 2 * P.W[i_p] + 7, 2.4, 2.6, OBS, P.yaw[i_p], forcar=True)
G('caixa', q[0], q[1] - 0.6, q[2], 2 * P.W[i_p] + 3, 0.5, 2.8, ROXO, P.yaw[i_p], BRILHA, forcar=True)
for i in K.ao_longo(K.faixa_idx(-108, 80, -130, 28), 8.0):   # orbes a flutuar por cima da pista
    q = K.lado(i, 0, 9 + rng.uniform(0, 3))
    G('esf', q[0], q[1], q[2], 1.1, 1.1, 1.1, ROXO2, flags=BRILHA, forcar=True)

# ================================================================== ZIGUEZAGUE das almas: almas, árvores mortas e fogos-fátuos
ZZ = K.faixa_idx(-108, 2, -104, -104)
for k_, i in enumerate(K.ao_longo(ZZ, 9.0)):
    sd = 1 if k_ % 2 else -1
    q = K.lado(i, sd * (P.W[i] + 4))
    y = chao(q[0], q[2])
    if k_ % 3 == 0: arvore_morta(q[0], q[2], 1.2)
    elif k_ % 3 == 1: lanterna(q[0], q[2], cor=ROXO2)
    else:
        if not K.invade(q[0], q[2], 0, 2, 2, y, y + 4): fogo_fatuo(q[0], y, q[2], 0.9)
for _ in range(80):
    x, z = rng.uniform(-200, -70) * S, rng.uniform(-110, 40) * S
    d, i = P.arvore.query([x, z])
    if P.W[i] + 4 < d < 50:
        if rng.random() < 0.5: arvore_morta(x, z, rng.uniform(0.9, 1.6))
        else: cristal(x, z, rng.uniform(0.5, 1.0))

# ================================================================== POÇO DE SOMBRA no meio com o ESPINHO DE CRISTAL (vê-se de todo o lado)
m.g('cil', CX, -22, CZ, 80, 0.6, 80, '2a0a4a', 0, BRILHA)
for k in range(9):
    a = k * math.pi * 2 / 9
    m.g('cone', CX + math.cos(a) * 9, -23, CZ + math.sin(a) * 9, 5, rng.uniform(18, 30), 5, rng.choice(CRIS), math.degrees(a), BRILHA)
m.g('cone', CX, -23, CZ, 10, 70, 10, ROXO2, 0, BRILHA)
m.g('esf', CX, 48, CZ, 4.5, 4.5, 4.5, FANT, 0, BRILHA)
for k in range(4): m.g('cilh', CX, 30 + k * 6, CZ, 16 - k * 2.5, 16 - k * 2.5, 0.5, CIANO if k % 2 else ROXO, k * 40, BRILHA)
luz(CX, 20, CZ, 100, 3.0, 'b050ff')

# ================================================================== céu: ilhas de obsidiana a flutuar e espíritos
for _ in range(14):
    a, r = rng.uniform(0, 6.28), rng.uniform(130, 260)
    x, z, y = math.cos(a) * r, math.sin(a) * r, rng.uniform(45, 95)
    k = rng.uniform(0.7, 1.8)
    m.g('esf', x, y, z, 16 * k, 6 * k, 14 * k, '221a2e', 0, 0, 'rocha_vulcanica')
    m.g('cone', x, y - 12 * k, z, 10 * k, 10 * k, 9 * k, '18121e', 180)
    for c in range(3): m.g('cone', x + rng.uniform(-5, 5) * k, y + 2 * k, z + rng.uniform(-5, 5) * k, 1.5 * k, rng.uniform(3, 8) * k, 1.5 * k, rng.choice(CRIS), 0, BRILHA)
for _ in range(12):   # espíritos a voar (rasto branco-roxo)
    x, z, y = rng.uniform(-240, 240), rng.uniform(-240, 240), rng.uniform(60, 140)
    dx = rng.uniform(-1, 1)
    m.g('esf', x, y, z, 2.4, 2.4, 2.4, FANT, 0, BRILHA)
    for t in range(1, 6): m.g('esf', x + dx * t * 3.2, y - t * 1.2, z + t * 2.4, 2.2 - t * 0.35, 2.2 - t * 0.35, 2.2 - t * 0.35, ROXO2 if t < 3 else '4a2a6a', 0, BRILHA if t < 3 else 0)

# obstáculos: esmagadores na saída da catedral e no salão dos espelhos, pedregulho no desfiladeiro
for f in (0.2, 0.55):
    i = int(N * f)
    m.add('esmagador', [round(float(v), 3) for v in P.P[i]], round(float(P.yaw[i]), 2), (round(float(P.W[i]), 2), 4.8, f), 7)
i_b = DC[len(DC) // 2]
m.add('bola_gigante', [round(float(v), 3) for v in P.P[i_b]], round(float(P.yaw[i_b]), 2), (3.8, round(float(P.W[i_b]) - 2.3, 2), 4.6), 7)
m.corrida(moedas=(0.05, 0.2, 0.36, 0.53, 0.7, 0.86), caixas=(0.13, 0.46, 0.79), candeeiros=0, dirigivel=False)
m.add('g_luz', (0, 40, 0), 0, (120, 1.0, 1), 0xb060ff)
m.gravar()
print(P.info())
print('cruzamentos:', len(P.auto_cruzamentos()), '· peças tiradas:', len(K.tirados))
