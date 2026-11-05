# MÓNACO (v0.7, refeito de raiz): circuito de rua inspirado no Grande Prémio do Mónaco, à volta do porto e a subir à
# praça do Casino. Troços (pela ordem da corrida, sentido dos ponteiros do relógio visto de cima):
#   RETA DA META no cais norte do porto (boxes e bancadas) -> SAINTE DÉVOTE (esquerda, a subir) -> subida de BEAU RIVAGE
#   -> MASSENET (curva longa) -> PRAÇA DO CASINO (casino com cúpulas, Hôtel de Paris, jardins e fonte) -> MIRABEAU
#   -> GANCHO DO HOTEL (o gancho mais famoso, alargado: raio ~16 m) -> PORTIER -> TÚNEL por baixo do hotel, a descer para o mar
#   -> NOVA CHICANE (pneus) -> TABAC -> PISCINA (chicanes à volta da piscina do porto) -> LA RASCASSE (gancho) -> ANTHONY NOGHÈS.
# Uso: python3 Ferramentas/mapa_monaco.py ; depois obstaculos.py (põe os pneus da chicane e uma bola de praia)
import math, random, sys, os
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mapas_base import Pista, Mapa, Terreno, ruido2, BRILHA, COLIDE, METAL, LANCIL
from mapa_kit import Kit

rng = random.Random(1929)
PTS = [
    # RETA DA META (cais norte, para este)
    (-36, 2, -60, 7.5), (0, 2, -61, 7.5), (40, 2, -61, 7.5), (66, 2.2, -58, 7.5),
    # SAINTE DÉVOTE (esquerda) e BEAU RIVAGE (a subir para norte)
    (86, 3, -44, 7.0), (96, 6, -18, 7.0), (100, 10, 14, 7.0), (98, 14, 46, 7.0),
    # MASSENET (curva longa para oeste)
    (86, 17.5, 74, 7.0), (62, 19.5, 92, 7.0), (34, 20.5, 100, 7.0),
    # PRAÇA DO CASINO
    (8, 21, 104, 7.0), (-18, 20.5, 99, 7.0),
    # MIRABEAU (esquerda, a descer para sul)
    (-38, 18.5, 88, 7.0), (-46, 15.5, 70, 7.0),
    # GANCHO DO HOTEL (direita, 180 graus)
    (-50, 13.5, 52, 8.0), (-62, 12.6, 40, 8.0), (-78, 12.0, 44, 8.0), (-84, 11.5, 60, 7.5),
    # PORTIER (esquerda para oeste e outra vez esquerda para sul)
    (-92, 10.5, 76, 7.0), (-110, 9, 78, 7.0), (-122, 7.5, 62, 7.0),
    # TÚNEL (a descer para o mar, curva longa)
    (-126, 5.5, 34, 7.5), (-124, 3.8, 4, 7.5), (-118, 2.6, -24, 7.5),
    # NOVA CHICANE e TABAC
    (-112, 2, -48, 7.0), (-102, 2, -66, 7.0), (-98, 2, -90, 7.0), (-94, 2, -118, 7.0), (-80, 2, -140, 7.0),
    # PISCINA (cais sul, para este, com chicanes)
    (-56, 2, -150, 7.0), (-30, 2, -146, 7.0), (-6, 2, -152, 7.0), (18, 2, -148, 7.0), (44, 2, -152, 7.0), (66, 2, -150, 7.0),
    # LA RASCASSE (gancho para oeste) e a volta pelo cais do meio
    (84, 2, -142, 8.0), (88, 2, -126, 8.0), (76, 2, -116, 7.5), (50, 2, -114, 7.0), (14, 2, -116, 7.0), (-24, 2, -115, 7.0),
    # ANTHONY NOGHÈS (direita para norte) e de volta à reta
    (-46, 2, -106, 7.0), (-54, 2, -86, 7.0), (-50, 2, -68, 7.5),
]

P = Pista(PTS, passo=2.0, suave_y=10)
N = P.N
m = Mapa('ITM_Monaco', 'monaco', P, 1929)
m.extra = dict(ceu='dia', camadas=['relva', 'calcada_cinza', 'betao', 'areia'], muro='barreira', sol='fff2d8', solInt=2.6,
               solAlt=58, solRumo=-60, ceuTopo='3a8fe8', ceuChao='dff0fa', nevoeiroCor='cfe4f2', nevIni=320, nevFim=1100, agua=0)
K = Kit(m, rng)
G, painel, luz = K.G, K.painel, K.luz
TUNEL = K.faixa_idx(-124, 50, -118, -24)
PISCINA_IDS = K.faixa_idx(-56, -150, 66, -150)
CASINO_IDS = K.faixa_idx(34, 100, -18, 99)
META_IDS = K.faixa_idx(-36, -60, 66, -58)

# ------------------------------------------------------------------ terreno: a cidade sobe para norte; porto e mar a sul
BACIA = (-26, -108, 62, -72)          # bacia do porto entre a reta da meta e o cais do meio
def base(X, Z):
    h = 2 + np.clip((Z + 40) * 0.2, 0, 26) + 1.5 * ruido2(X, Z, 120, 3) * np.clip((Z + 20) / 60, 0, 1)
    bacia = (X > BACIA[0]) & (X < BACIA[2]) & (Z > BACIA[1]) & (Z < BACIA[3])
    h = np.where(bacia, -3, h)
    h = np.where(Z < -168, -3, h)
    return h
def cam(ter):
    C = np.zeros(ter.X.shape + (4,))
    k = ter.d - ter.w
    C[..., 1] = 1
    C[(k > 12) & (ter.Z > 0)] = (1, 0, 0, 0)          # jardins na encosta
    C[ter.Z < -160] = (0, 0, 0, 1)
    return C
Terreno(m, base, margem=110, res=257, faixa=3.5, rampa=12.0, camadas_fn=cam)
m.add('mar', (0, -0.4, -260), 0, (900, 1, 200))
m.add('mar', ((BACIA[0] + BACIA[2]) / 2, -0.4, (BACIA[1] + BACIA[3]) / 2), 0, (BACIA[2] - BACIA[0], 1, BACIA[3] - BACIA[1]))

# ------------------------------------------------------------------ peças
CORES = ['f2d9b0', 'f0c0a0', 'e8b8b8', 'f4e8c8', 'd8b890', 'f6dcc0', 'efe0c8', 'e8c8a8']
def edificio(x, z, larg, alt, fundo, yaw, cor=None):
    y = m.chao(x, z)
    # v0.7.1: prédios que tocavam na pista ficavam "pendurados" por cima dela (blocos e janelas a voar): agora não se põem
    if K.invade(x, z, yaw, larg + 1.6, fundo + 1.6, y - 6, y + alt + 2, folga=1.5, teto=40): return
    if not K.bloco(x, y - 6, z, larg, alt + 6, fundo, cor or rng.choice(CORES), yaw, COLIDE): return
    c, s_ = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
    for k in range(1, int(alt / 3.2)):
        yy = y + k * 3.2 - 1.3
        for sd in (-1, 1):
            dx, dz = s_ * sd * (fundo / 2 + 0.06), c * sd * (fundo / 2 + 0.06)
            m.g('caixa', x + dx, yy, z + dz, larg * 0.84, 1.3, 0.1, '4e6a8a', yaw)
    m.g('caixa', x, y + alt, z, larg + 0.8, 1.0, fundo + 0.8, 'c8643a', yaw)          # telhado de telha
def palmeira(x, z, k=1.0):
    y = m.chao(x, z)
    if K.invade(x, z, 0, 3, 3, y, y + 8): return
    m.add('palmeira', (x, y, z), rng.uniform(0, 360), (k, k, k))
def iate(x, z, yaw, k=1.0):
    m.g('esf', x, -1.2, z, 6 * k, 3 * k, 22 * k, 'f8f8f8', yaw)
    m.g('caixa', x, 0.8, z - 1, 4 * k, 2.2 * k, 9 * k, 'e8eef4', yaw)
    m.g('caixa', x, 3.0, z - 1.5, 3 * k, 1.6 * k, 5 * k, '20304a', yaw)
    m.g('cil', x, 4.6, z, 0.2, 7 * k, 0.2, 'd8dde5', 0, METAL)

# ================================================================== PORTO
for k in range(16):
    x = BACIA[0] + 6 + (k % 8) * 11; z = -100 + (k // 8) * 16
    iate(x, z, 90 + rng.uniform(-6, 6), rng.uniform(0.8, 1.15))
for k in range(14):
    iate(rng.uniform(-200, 200), rng.uniform(-235, -185), rng.choice([0, 180, 12, -12]), rng.uniform(1.0, 1.8))
# cais (bordas de pedra) e postes de amarração
for (x0, z0, x1, z1) in ((BACIA[0], BACIA[3], BACIA[2], BACIA[3]), (BACIA[0], BACIA[1], BACIA[2], BACIA[1])):
    K.parede(x0, z0, x1, z1, -2.0, 4.0, 1.2, 'cfc6b4', colide=False, passo=8)

# ================================================================== RETA DA META: boxes, bancadas, pódio real
for i in K.ao_longo(META_IDS, 7.0):
    q = K.lado(i, P.W[i] + 6.5)
    edificio(q[0], q[2], 6.6, 4.5, 9, P.yaw[i] + 90, rng.choice(['e63946', 'f2f2f2', '1d3557', 'ffd23f', '2a9d8f', 'ff7a1a']))
    q2 = K.lado(i, -(P.W[i] + 5.5))
    for r in range(4):                                     # bancada em degraus do lado do porto
        qq = K.lado(i, -(P.W[i] + 4.0 + r * 1.6))
        G('caixa', qq[0], qq[1] - 0.2, qq[2], 7.0, 0.8 + r * 1.1, 1.7, 'e8e8e8', P.yaw[i] + 90, COLIDE)
    G('cil', q2[0], q2[1], q2[2], 0.2, 7, 0.2, '808080')
    G('caixa', q2[0], q2[1] + 5.6, q2[2], 0.1, 1.4, 2.2, rng.choice(['e63946', 'ffffff']), P.yaw[i])
painel('placas_led', 0, 2.2, -50.6, 30, 1.0, 180, 0.1, '0a0a0e', brilha=True)

# ================================================================== CIDADE NA ENCOSTA (prédios pastel)
def em_volta(x, z):
    if K.invade(x, z, 0, 26, 26, -10, 60, 6): return
    d, i = P.arvore.query([x, z])
    if d < P.W[i] + 9: return
    yaw = rng.choice([0, 90]) if d > 40 else float(P.yaw[i])
    edificio(x, z, rng.uniform(12, 22), rng.uniform(12, 30) + max(0, z * 0.05), rng.uniform(10, 16), yaw)
for _ in range(220):
    x, z = rng.uniform(-230, 210), rng.uniform(-40, 220)
    em_volta(x, z)
for _ in range(90):
    x, z = rng.uniform(-220, 200), rng.uniform(-60, 200)
    d, i = P.arvore.query([x, z])
    if P.W[i] + 4 < d < P.W[i] + 14: palmeira(x, z, rng.uniform(0.9, 1.3))

# ================================================================== PRAÇA DO CASINO
CX, CZ = 6, 132
yC = m.chao(CX, CZ)
K.bloco(CX, yC - 2, CZ, 56, 18, 26, 'f4ead0', 0, COLIDE)                               # corpo do casino
for x in (-24, 24):                                                                   # torres laterais
    K.bloco(CX + x, yC - 2, CZ - 10, 7, 26, 7, 'f4ead0', 0, COLIDE)
    G('esf', CX + x, yC + 24, CZ - 10, 6, 6, 6, '5f8a7a')
G('esf', CX, yC + 14, CZ, 16, 14, 16, '5f8a7a')                                      # cúpula central
for k in range(7):                                                                    # colunas e arcadas da fachada
    G('cil', CX - 18 + k * 6, yC, CZ - 13.4, 1.2, 10, 1.2, 'fbf4e2')
G('caixa', CX, yC + 10, CZ - 13.6, 44, 1.6, 1.4, 'fbf4e2')
painel('placa_cassino', CX, yC + 12, CZ - 14.3, 18, 2.4, 180, 0.08, 'f4ead0')
# jardins com relva oval, fonte e palmeiras
G('esf', CX, yC - 0.9, CZ - 30, 26, 1.6, 12, '3f8a3a')
G('cil', CX, yC, CZ - 30, 5, 0.9, 5, 'd8d0c0'); G('cil', CX, yC + 0.7, CZ - 30, 4.2, 0.2, 4.2, '7fd0ff'); G('cil', CX, yC + 0.7, CZ - 30, 0.4, 3, 0.4, 'bfe8ff')
for x in (-16, -8, 8, 16): palmeira(CX + x, CZ - 24, 1.2)
# Hôtel de Paris (oeste) e Café (este)
edificio(-42, 128, 30, 22, 18, 0, 'f4e8d8')
edificio(54, 126, 22, 14, 16, 0, 'efe0c8')
# ================================================================== HOTEL e GANCHO
edificio(-64, 48, 22, 8, 18, 0, 'efe8dc')                                             # ilha do gancho (canteiro do hotel)
# ================================================================== TÚNEL por baixo do grande hotel
for n_, i in enumerate(K.ao_longo(TUNEL, 4.0)):
    p = P.P[i]; w = P.W[i]; yaw = P.yaw[i]
    for sd in (-1, 1):
        q = K.lado(i, sd * (w + 2.4))
        m.g('caixa', q[0], p[1] - 0.6, q[2], 1.0, 7.6, 4.6, 'd8d0c0', yaw, COLIDE)
    m.g('caixa', p[0], p[1] + 7, p[2], 2 * w + 6, 2.5, 4.6, 'd8d0c0', yaw)
    m.g('caixa', p[0], p[1] + 6.8, p[2], 2.2, 0.15, 1.0, 'fff4c0', yaw, BRILHA)
    if n_ % 3 == 0: luz(p[0], p[1] + 6.0, p[2], 18, 1.6, 'ffe0a0')
i_h = TUNEL[len(TUNEL) // 2]
edificio(P.P[i_h, 0] - 22, P.P[i_h, 2], 34, 26, 40, 0, 'f2ece0')                   # o hotel (por cima/ao lado do túnel)
# ================================================================== PISCINA do porto
PXc, PZc = 6, -133
G('caixa', PXc, 1.0, PZc, 64, 0.8, 18, 'e8e8e8')
G('caixa', PXc, 1.82, PZc, 60, 0.05, 14, '3fb7e8')
for k in range(7): G('caixa', PXc - 27 + k * 9, 1.86, PZc, 0.2, 0.02, 14, 'ffffff')
G('caixa', PXc + 26, 1.8, PZc + 8, 2, 3.2, 1, 'e63946'); G('caixa', PXc + 26, 5.0, PZc + 6.6, 1.2, 0.1, 3.4, 'ffffff')
# ================================================================== corrida
m.corrida(moedas=(0.06, 0.2, 0.36, 0.52, 0.7, 0.86), caixas=(0.12, 0.44, 0.78), candeeiros=18, dirigivel=True, alt_dirigivel=45)
caminho = m.gravar()
print('cruzamentos:', len(P.auto_cruzamentos()), '· peças tiradas:', len(K.tirados))
