# CANYON (v0.7, refeito de raiz): Velho Oeste. Uma volta pela vila e pelo desfiladeiro:
#   RUA PRINCIPAL da vila (saloon, xerife, banco, armazém, depósito de água) -> deserto com catos -> MINA abandonada
#   (túnel de madeira escorado, carris, lanternas, DERROCADAS: pedras a cair com aviso) -> CORNIJA na parede do canhão, com o
#   rio lá em baixo -> PONTE DE MADEIRA (cavalete) por cima do desfiladeiro -> vale das MESAS (rochas vermelhas gigantes)
#   -> PASSAGEM DE NÍVEL do comboio a vapor -> de volta à vila.
# Uso: python3 Ferramentas/mapa_canyon.py
import math, random, sys, os
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mapas_base import Pista, Mapa, Terreno, ruido2, BRILHA, COLIDE, METAL, SEM_PILAR
from mapa_kit import Kit
from texturas_arena import placa

INTERIOR, INTERIOR2 = 64, 128
for nome, txt, sub, fundo, letra in (('placa_saloon', 'SALOON', 'whisky · piano · cartas', (110, 62, 30), (255, 226, 160)),
                                     ('placa_xerife', 'XERIFE', 'procura-se: o kart mais rápido', (74, 46, 24), (255, 226, 160)),
                                     ('placa_banco_oeste', 'BANCO', 'ouro e prata · desde 1872', (60, 60, 64), (255, 226, 160)),
                                     ('placa_armazem', 'ARMAZÉM GERAL', 'ferramentas · farinha · dinamite', (96, 70, 40), (255, 240, 210)),
                                     ('placa_mina', 'MINA DO CORVO', 'perigo: derrocadas', (40, 30, 24), (255, 200, 60))):
    placa(nome, txt, sub, fundo, letra)

rng = random.Random(1872)
PTS = [
    # RUA PRINCIPAL (para este) — partida
    (-130, 0, 0, 7.5), (-90, 0, 0, 7.5), (-50, 0, 0, 7.5),
    # deserto: volta pelo sul à volta da mesa grande e sobe para nordeste
    (-20, 0, -14, 7.5), (8, 0, -48, 7.5), (44, 0, -66, 7.5), (80, 0.5, -54, 7.5), (96, 1, -20, 7.5), (86, 2, 24, 7.5), (56, 3, 62, 7.5),
    # MINA (por dentro da mesa)
    (36, 4, 104, 6.0), (30, 4, 136, 6.0), (12, 4.5, 160, 6.0), (-12, 5, 170, 6.0),
    # CORNIJA (para oeste, rio a norte)
    (-44, 6, 178, 6.5), (-80, 7, 184, 6.5), (-116, 8, 180, 6.5), (-140, 8, 172, 6.5),
    # PONTE DE MADEIRA sobre o desfiladeiro
    (-164, 8, 168, 6.5), (-196, 8, 164, 6.5),
    # vale das MESAS (a descer para sul)
    (-222, 6.5, 146, 7.5), (-236, 4.5, 110, 7.5), (-234, 3, 70, 7.5), (-218, 1.5, 36, 7.5),
    # PASSAGEM DE NÍVEL e entrada na vila
    (-194, 0.5, 14, 7.5), (-166, 0, 4, 7.5),
]

P = Pista(PTS, passo=2.0, suave_y=10)
N = P.N
m = Mapa('ITM_Canyon', 'canyon', P, 1872)
m.extra = dict(ceu='tarde', camadas=['areia_deserto', 'terra', 'rocha_vermelha', 'pedra_areia'], muro='tabuas',
               sol='ffd8a8', solInt=2.6, solAlt=34, solRumo=-70, ceuTopo='5a8fd0', ceuChao='f0d8b0',
               nevoeiroCor='e8c8a0', nevIni=260, nevFim=950, estradaInterior='tabuas', estradaInterior2='madeira', estradaCor='9a8060')
K = Kit(m, rng)
G, painel, luz = K.G, K.painel, K.luz
MINA = K.faixa_idx(36, 100, -12, 170)
PONTE_IDS = K.faixa_idx(-158, 169, -200, 164)
RUA = K.faixa_idx(-130, 0, -50, 0)
for k in MINA: P.flags[k] |= INTERIOR
for k in PONTE_IDS: P.flags[k] |= INTERIOR2 | SEM_PILAR

# ------------------------------------------------------------------ terreno: deserto, a MESA da mina e o DESFILADEIRO do rio
def base(X, Z):
    h = 1.2 * ruido2(X, Z, 90, 2)
    mesa = np.clip(1 - np.maximum(np.abs(X - 20) - 40, np.abs(Z - 135) - 46) / 14, 0, 1)
    h = h + mesa * 32
    rio = np.exp(-((X + 178) / 14) ** 2) * np.clip((Z - 120) / 30, 0, 1)            # garganta norte-sul
    canhao = np.clip((Z - 196) / 10, 0, 1)                                          # o canhão a norte da cornija
    h = h - 30 * np.maximum(rio, canhao)
    # paredes do canhão (do outro lado) e mesas ao longe
    h = h + np.clip((Z - 260) / 8, 0, 1) * 70
    return h
def cam(ter):
    C = np.zeros(ter.X.shape + (4,))
    k = ter.d - ter.w
    H = ter.H
    C[..., 0] = 1
    C[H > 10] = (0, 0, 1, 0)
    C[H < -6] = (0, 0, 0.6, 0.4)
    C[k < 2.5] = (0.2, 0.8, 0, 0)
    return C
Terreno(m, base, margem=110, res=257, faixa=3.0, rampa=10.0, camadas_fn=cam,
        sem_aterro=((PONTE_IDS[0] / N, PONTE_IDS[-1] / N),))
m.add('mar', (-178, -24, 260), 0, (24, 1, 320))                                    # o rio lá em baixo

# ================================================================== VILA
def fachada(x, z, larg, alt, cor, yaw, letreiro=None, alpendre=True):
    y = m.chao(x, z)
    if not K.bloco(x, y - 1, z, larg, alt + 1, 10, cor, yaw, COLIDE, 'tabuas'): return
    c, s_ = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
    fx, fz = -s_ * 5.05, -c * 5.05            # frente (lado -z local)
    G('caixa', x + fx, y + alt, z + fz, larg + 0.4, 2.2, 0.3, cor, yaw)               # frontão alto do Oeste
    if letreiro: painel(letreiro, x + fx * 1.04, y + alt - 0.4, z + fz * 1.04, larg * 0.7, 1.6, yaw + 180, 0.06, '6e4a2a')
    for k in range(int(larg / 3)):
        xx = -larg / 2 + 1.5 + k * 3
        G('caixa', x + fx * 1.01 + c * xx, y + 3.6, z + fz * 1.01 - s_ * xx, 1.2, 1.4, 0.08, 'ffd890', yaw, BRILHA)
    if alpendre:
        ax, az = -s_ * 6.6, -c * 6.6
        G('caixa', x + ax, y, z + az, larg, 0.35, 3.0, '8a6a44', yaw, 0, 'tabuas')     # passeio de tábuas
        G('caixa', x + ax, y + 3.0, z + az, larg, 0.2, 3.2, '6e4a2a', yaw)
        for k in (-1, 1):
            G('cil', x + ax + c * k * (larg / 2 - 0.3), y, z + az - s_ * k * (larg / 2 - 0.3), 0.25, 3.0, 0.25, '6e4a2a')
CASAS = [('placa_saloon', 'b0713c', 14, 9), (None, '9a7a5a', 10, 6), ('placa_banco_oeste', 'c8b8a0', 12, 8), (None, 'a06a40', 9, 6),
         ('placa_xerife', '8a6a44', 10, 6), ('placa_armazem', 'b89870', 14, 7), (None, '9a7a5a', 10, 6)]
x = -150
for k, (letr, cor, larg, alt) in enumerate(CASAS):
    for sd in (-1, 1):
        if (k + (sd > 0)) % 2 == 0 or letr:
            zc = sd * 17
            fachada(x + larg / 2, zc, larg, alt, cor, 0 if sd > 0 else 180, letr if (sd > 0) == (k % 2 == 0) else None)
    x += larg + 2
# depósito de água, bebedouros, barris, carroça
G('cil', -70, 0, 26, 0.5, 9, 0.5, '6e4a2a'); G('cil', -64, 0, 26, 0.5, 9, 0.5, '6e4a2a')
G('cil', -67, 9, 26, 6, 5, 6, '8a6a44', tex='tabuas'); G('cone', -67, 14, 26, 6.6, 2, 6.6, '6e4a2a')
for k in range(8):
    G('cil', -140 + k * 12, 0, 10.6 if k % 2 else -10.6, 0.9, 1.2, 0.9, '7a5230')
G('caixa', -30, 0, 14, 2.2, 1.0, 4.0, '8a6a44', 20); G('cil', -31.2, 0.6, 12.6, 1.4, 0.15, 1.4, '4a3220', 20)
# moinho de vento
G('cil', -20, 0, -22, 0.4, 12, 0.4, '9aa0a8', flags=METAL)
G('cil', -20, 12, -22, 4.5, 0.3, 4.5, 'e8e0d0', 90)
# ================================================================== DESERTO: catos e crânios
def cato(x, z, k=1.0):
    y = m.chao(x, z)
    if K.invade(x, z, 0, 2, 2, y, y + 5): return
    G('cil', x, y, z, 0.7 * k, 4.2 * k, 0.7 * k, '3f7a3a')
    for sd in (-1, 1):
        G('cil', x + sd * 0.8 * k, y + 1.6 * k, z, 0.45 * k, 0.5 * k, 0.45 * k, '3f7a3a', 90)
        G('cil', x + sd * 1.1 * k, y + 1.6 * k, z, 0.45 * k, 1.6 * k, 0.45 * k, '3f7a3a')
for _ in range(120):
    x, z = rng.uniform(-260, 120), rng.uniform(-80, 160)
    d, i = P.arvore.query([x, z])
    if d > P.W[i] + 5 and m.chao(x, z) < 6: cato(x, z, rng.uniform(0.8, 1.4))
# ================================================================== MINA (corredor escorado)
for n_, i in enumerate(K.ao_longo(MINA, 4.0)):
    p = P.P[i]; w = P.W[i]; yaw = P.yaw[i]
    for sd in (-1, 1):
        q = K.lado(i, sd * (w + 2.0))
        m.g('caixa', q[0], p[1] - 0.6, q[2], 1.6, 6.4, 4.4, '5a4434', yaw, COLIDE, 'rocha_vermelha')
        q2 = K.lado(i, sd * (w + 1.0))
        m.g('caixa', q2[0], p[1], q2[2], 0.5, 5.2, 0.5, '6e4a2a', yaw)                  # escoras
    m.g('caixa', p[0], p[1] + 5.2, p[2], 2 * w + 3, 0.5, 0.6, '6e4a2a', yaw)
    m.g('caixa', p[0], p[1] + 5.7, p[2], 2 * w + 5, 2.0, 4.4, '4a382c', yaw, 0, 'rocha_vermelha')
    if n_ % 2 == 0:
        q3 = K.lado(i, 0, 4.6)
        m.g('esf', q3[0], q3[1], q3[2], 0.4, 0.55, 0.4, 'ffb040', 0, BRILHA)
    if n_ % 4 == 1: luz(p[0], p[1] + 4.0, p[2], 16, 1.8, 'ffb060')
i_m = MINA[2]
q = K.lado(i_m, 0, 6.2)
painel('placa_mina', q[0], q[1], q[2], 7, 1.8, P.yaw[i_m] + 180, 0.1, '28201a')
# derrocadas: pedras a cair dentro da mina (bomba com aviso)
for f in (0.35, 0.75):
    i = MINA[int(len(MINA) * f)]
    m.add('bomba', [round(float(v), 3) for v in P.P[i]], round(float(P.yaw[i]), 2), (round(float(P.W[i]), 2), 7.5 + f, 0.2 + f), 2)
# ================================================================== CORNIJA e PONTE DE MADEIRA
for i in K.ao_longo(PONTE_IDS, 4.0):
    p = P.P[i]; yaw = P.yaw[i]; w = P.W[i]
    yc = m.chao(p[0], p[2])
    for sd in (-1, 1):
        q = K.lado(i, sd * (w + 0.6))
        m.g('caixa', q[0], yc, q[2], 0.6, p[1] - yc, 0.6, '6e4a2a', yaw)
        m.g('caixa', q[0], p[1] + 0.2, q[2], 0.3, 1.1, 4.2, '8a6a44', yaw)              # corrimão
    for hh in np.arange(yc + 3, p[1] - 1, 5):
        m.g('caixa', p[0], hh, p[2], 2 * w + 1.4, 0.4, 0.4, '6e4a2a', yaw)               # travessas do cavalete
# ================================================================== MESAS (Monument Valley)
for (x, z, r, h) in ((-290, 120, 18, 60), (-280, 30, 14, 46), (-170, 80, 16, 52), (-110, 110, 12, 40), (56, -104, 22, 54), (-60, -110, 18, 44),
                     (140, 60, 20, 58), (-320, -40, 26, 70)):
    y = m.chao(x, z)
    if K.invade(x, z, 0, r * 2, r * 2, y, y + h): continue
    G('cil', x, y - 2, z, r * 2, h, r * 1.6, 'b4583a', rng.uniform(0, 90), COLIDE, 'rocha_vermelha')
    G('cil', x, y + h - 2, z, r * 1.8, 2, r * 1.4, 'c86a48', rng.uniform(0, 90))
# ================================================================== CAMINHO DE FERRO + comboio
i_c = K.idx(-182, 8)
yawc = float(P.yaw[i_c])
m.add('comboio', [round(float(v), 3) for v in P.P[i_c]], round(yawc, 2), (round(float(P.W[i_c]), 2), 15.0, 0.4), 1)
# carris a continuar para longe dos dois lados
for sd in (-1, 1):
    for k in range(1, 14):
        q = K.lado(i_c, sd * (P.W[i_c] + 4 + k * 4))
        G('caixa', q[0], m.chao(q[0], q[2]) + 0.02, q[2], 4.1, 0.08, 2.4, '6e4a2a', yawc + 90)
# pedregulho a rolar no deserto
i_b = K.idx(96, -20)
m.add('bola_gigante', [round(float(v), 3) for v in P.P[i_b]], round(float(P.yaw[i_b]), 2), (4.2, round(float(P.W[i_b]) - 2.5, 2), 5.0), 7)

m.corrida(moedas=(0.05, 0.2, 0.37, 0.53, 0.7, 0.86), caixas=(0.12, 0.47, 0.8), candeeiros=0, dirigivel=True, alt_dirigivel=50)
m.gravar()
print('cruzamentos:', len(P.auto_cruzamentos()), '· peças tiradas:', len(K.tirados))
