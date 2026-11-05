# COLÉGIO DE GAIA (v0.6) — mapa novo, muito mais detalhado, a passar POR DENTRO da escola.
# Baseado no colégio real (Rua de Pádua Correia, Mafamude, Vila Nova de Gaia; fundado em 1933):
#   Setor D (1961: salas, laboratórios, biblioteca, oficinas), praça interior (2016), capela nova (2017),
#   Setor A (pré-escolar, galeria do 1.º andar), refeitório, recreio, Pavilhão A (1981/82), Gimnodesportivo B,
#   campo de futebol sintético, mini-complexo de atletismo, polidesportivo, piscina coberta e aquecida (1981),
#   torre do Setor C (1987/88) e o internato.
# A volta (x = este, z = norte), a começar na rua:
#   RUA DE PÁDUA CORREIA (partida, para oeste) -> PORTÃO -> CORREDOR do Setor D (cacifos, salas, biblioteca, laboratórios)
#   -> PRAÇA INTERIOR -> RAMPA -> GALERIA do 1.º andar do Setor A -> descida -> PAVILHÃO A (bolas de basquete gigantes)
#   -> à volta do CAMPO SINTÉTICO (bolas de futebol gigantes, bancada) -> reta do ATLETISMO -> POLIDESPORTIVO
#   -> por dentro da PISCINA -> de volta à rua.
# Gera Assets/ITM_Jogo/Editor/Mapas/ITM_Colgaia.json (+ altura/camadas). Uso: python3 Ferramentas/mapa_colgaia.py
import math, random, sys, os
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mapas_base import Pista, Mapa, Terreno, LANCIL, PONTE, SEM_MURO_E, SEM_MURO_D, SEM_PILAR, BRILHA, COLIDE, METAL, RODA_Y

INTERIOR, INTERIOR2 = 64, 128
rng = random.Random(1933)

# ------------------------------------------------------------------ traçado
PTS = [
    # rua de Pádua Correia (para oeste) — a partida é o 1.º ponto
    (30, 0, -110, 6.5), (-10, 0, -110.5, 6.5), (-50, 0, -110, 6.5), (-76, 0, -107, 6.3),
    # portão e entrada (para norte), curva para o corredor
    (-90, 0, -96, 6.0), (-92, 0, -80, 5.8), (-86, 0, -66, 5.6), (-72, 0, -61, 5.5),
    # CORREDOR do Setor D (para este), com um ligeiro cotovelo no átrio
    (-45, 0, -61, 5.5), (-20, 0, -61, 5.5), (0, 0, -59.5, 5.5), (16, 0, -57, 5.5),
    # PRAÇA interior (S à volta do canteiro)
    (30, 0, -52, 6.2), (42, 0, -45, 6.2), (50, 0, -33, 6.0),
    # RAMPA para o 1.º andar (para norte)
    (52, 0.6, -20, 6.0), (52, 3.6, -4, 6.0), (49, 6.6, 10, 5.8),
    # GALERIA do Setor A (para oeste, a 6,8 m)
    (36, 6.8, 17, 5.5), (10, 6.8, 18, 5.5), (-16, 6.8, 18, 5.5), (-36, 6.8, 17, 5.5),
    # descida
    (-54, 5.2, 15, 6.0), (-70, 1.6, 14, 6.2), (-83, 0.1, 19, 6.3),
    # PAVILHÃO A (para norte)
    (-90, 0, 32, 6.3), (-90, 0, 50, 6.3), (-90, 0, 68, 6.3), (-90, 0, 86, 6.3), (-88, 0, 100, 6.5),
    # à volta do CAMPO (norte, para este)
    (-76, 0, 117, 6.5), (-56, 0, 127, 6.5), (-24, 0, 130, 6.5), (10, 0, 131, 6.5), (44, 0, 129, 6.5), (68, 0, 122, 6.5),
    # ATLETISMO (para sul)
    (84, 0, 106, 6.5), (91, 0, 84, 6.5), (93, 0, 60, 6.5), (94, 0, 40, 6.5),
    # POLIDESPORTIVO (S)
    (102, 0, 24, 6.3), (116, 0, 12, 6.3), (118, 0, -2, 6.0),
    # PISCINA (por dentro, para sul)
    (112, 0, -16, 5.6), (110, 0, -34, 5.5), (110, 0, -52, 5.5), (109, 0, -68, 5.6),
    # saída para a rua
    (102, 0, -86, 6.2), (86, 0, -104, 6.4), (62, 0, -110, 6.5),
]

P = Pista(PTS, passo=2.0, suave_y=6)
N = P.N
m = Mapa('ITM_Colgaia', 'colgaia', P, 1933)
m.extra = dict(ceu='dia', camadas=['relva', 'asfalto', 'calcada_cinza', 'betao'], muro='granito',
               sol='fff2dc', solInt=2.4, solAlt=52, solRumo=-35, ceuTopo='5d95db', ceuChao='e6eef6',
               nevoeiroCor='d2e0ee', nevIni=240, nevFim=900, estradaInterior='piso_escola', estradaInterior2='madeira')

def idx(x, z):
    """amostra da pista mais perto de (x, z)"""
    d, i = P.arvore.query([x, z])
    return int(i)

def frac(x, z): return idx(x, z) / N

def faixa_idx(x0, z0, x1, z1):
    """índices de i0 (perto de x0,z0) a i1 (perto de x1,z1), no sentido da corrida"""
    a, b = idx(x0, z0), idx(x1, z1)
    if b < a: b += N
    return [k % N for k in range(a, b + 1)]

# zonas da pista
CORREDOR = faixa_idx(-72, -61, 16, -57)
GALERIA = faixa_idx(36, 17, -36, 17)
PAVILHAO = faixa_idx(-90, 36, -90, 88)
PISCINA = faixa_idx(112, -20, 109, -72)
for k in CORREDOR + PISCINA: P.flags[k] |= INTERIOR
for k in PAVILHAO: P.flags[k] |= INTERIOR2

# ------------------------------------------------------------------ ajudas
def invade(x, z, yaw, sx, sz, y0, y1, folga=0.9):
    """cópia do ITMConstrutorMapa.InvadePista (para não pôr peças que o Unity ia tirar)"""
    r = math.radians(yaw); ex = (math.cos(r), -math.sin(r)); ez = (math.sin(r), math.cos(r))
    nu = max(1, min(60, math.ceil(sx / 2))); nv = max(1, min(60, math.ceil(sz / 2)))
    raio = math.hypot(sx, sz) * 0.5
    perto = P.arvore.query_ball_point([x, z], raio + float(P.W.max()) + 2)
    for i in perto:
        if y1 < P.P[i, 1] - 0.25 or y0 > P.P[i, 1] + 4.5: continue
        F = P.F[i]; Dd = P.D[i]
        for a in range(nu + 1):
            for b in range(nv + 1):
                qx = x + ex[0] * ((a / nu - 0.5) * sx) + ez[0] * ((b / nv - 0.5) * sz)
                qz = z + ex[1] * ((a / nu - 0.5) * sx) + ez[1] * ((b / nv - 0.5) * sz)
                dx, dz = qx - P.P[i, 0], qz - P.P[i, 2]
                lat = abs(dx * Dd[0] + dz * Dd[2]); lon = abs(dx * F[0] + dz * F[2])
                if lon < 1.6 and lat < P.W[i] + folga: return True
    return False

tirados = []
def G(forma, x, y, z, sx, sy, sz, cor, r=0.0, flags=0, tex=None, forcar=False):
    """g_ com verificação: o que invadir a pista não se põe (e fica registado)"""
    if not forma == 'luz' and not forcar:
        yy0, yy1 = min(y, y + sy), max(y, y + sy)
        if invade(x, z, r, sx, sz, yy0, yy1):
            tirados.append((forma, round(x), round(z), round(sx,1), round(sz,1), round(r), round(y,1))); return False
    m.g(forma, x, y, z, sx, sy, sz, cor, r, flags, tex)
    return True

def luz(x, y, z, alcance, intens, cor='fff4e0'):
    m.g('luz', x, y, z, alcance, intens, 1, cor)

def painel(tex, x, y, z, larg, alt, yaw, esp=0.06, cor='3a3a3e', brilha=False):
    m.add('painel:' + tex, (x, y, z), yaw, (larg, alt, esp), int(cor, 16) | (BRILHA if brilha else 0))

def parede(x0, z0, x1, z1, y, h, esp, cor, tex=None, colide=True, passo=6.0, folga=1.0):
    """parede de (x0,z0) a (x1,z1), em bocados; onde a pista passa abre-se um vão (porta)"""
    L = math.hypot(x1 - x0, z1 - z0)
    n = max(1, int(math.ceil(L / passo)))
    yaw = math.degrees(math.atan2(x1 - x0, z1 - z0))   # comprimento ao longo do z local
    for k in range(n):
        t0, t1 = k / n, (k + 1) / n
        cx = x0 + (x1 - x0) * (t0 + t1) / 2; cz = z0 + (z1 - z0) * (t0 + t1) / 2
        if invade(cx, cz, yaw, esp, L / n + 0.05, y, y + h, folga): continue
        m.g('caixa' if tex is None else 'caixa', cx, y, cz, esp, h, L / n + 0.05, cor, yaw, COLIDE if colide else 0, tex)

def predio(x, z, sx, sy, sz, estilo=0, yaw=0.0, y=0.0):
    """prédio da escola (tipo 'predio': fachada + telhado + colisor). Avisa se tocar na pista."""
    if invade(x, z, yaw, sx, sz, y - 0.6, y + sy, 1.5):
        tirados.append(('predio', round(x), round(z))); return
    m.add('predio', (x, y, z), yaw, (sx, sy, sz), estilo)

def arvore(x, z, s=1.0):
    if invade(x, z, 0, 5 * s, 5 * s, 0, 8 * s, 1.0): return
    m.add('arvore', (x, m.chao(x, z), z), rng.uniform(0, 360), (1, s, 1))

def banco(x, z, yaw):
    if invade(x, z, yaw, 2.4, 0.8, 0, 1, 1.0): return
    m.add('banco', (x, m.chao(x, z), z), yaw)

def ao_longo(ids, passo_m):
    """amostras de ids espaçadas ~passo_m metros"""
    k = max(1, int(round(passo_m / 2.0)))
    return ids[::k]

def lado(i, lat, alto=0.0):
    return P.ponto(i, lat, alto)

# ================================================================== TERRENO
def base(X, Z):
    # campus plano; fora dele o terreno sobe devagar (Gaia é em encosta) e há uns montes ao longe
    fora = np.clip((np.maximum(np.abs(X - 10) - 190, np.abs(Z - 10) - 170)) / 60, 0, 1)
    return fora * (3 + 6 * np.clip((Z + 200) / 400, 0, 1))

ZONAS_CALCADA = [  # (x0, z0, x1, z1) com calçada / pavimento
    (-200, -126, 200, -96),     # passeios da rua
    (-84, -100, 34, -80),       # adro da entrada principal (escadaria), em calçada
    (-98, -100, -80, -66),      # entrada
    (14, -64, 64, -26),         # praça interior
    (-26, -48, 36, 6),          # recreio
    (-74, -44, -26, -6),        # à frente do refeitório
    (56, -66, 86, -40),         # adro da capela
    (-112, 18, -68, 104),       # pavilhão
    (98, -82, 144, -12),        # piscina
]
ZONAS_ASFALTO = [
    (-200, -117, 200, -103),    # a rua
    (118, -6, 156, 36),         # polidesportivo
]
ZONAS_BETAO = [
    (-48, 8, 44, 30),           # por baixo da galeria
    (96, 36, 134, 116),         # atletismo (à volta da pista vermelha)
]

def cam(ter):
    X, Z = ter.X, ter.Z
    k = ter.d - ter.w
    C = np.zeros(X.shape + (4,))
    C[..., 0] = 1.0
    def em(z): return (X >= z[0]) & (X <= z[2]) & (Z >= z[1]) & (Z <= z[3])
    for z in ZONAS_CALCADA:
        e = em(z); C[e] = (0, 0, 1, 0)
    for z in ZONAS_BETAO:
        e = em(z); C[e] = (0, 0, 0, 1)
    for z in ZONAS_ASFALTO:
        e = em(z); C[e] = (0, 1, 0, 0)
    perto = k < 2.5
    C[perto] = C[perto] * 0.3 + np.array([0, 0, 0, 0.7])
    return C

i0g, i1g = GALERIA[0], GALERIA[-1]
Terreno(m, base, margem=110, res=257, faixa=3.0, rampa=10.0, camadas_fn=cam,
        sem_aterro=((min(i0g, i1g) / N, max(i0g, i1g) / N),))

# ================================================================== 1. RUA DE PÁDUA CORREIA
# casas de Gaia do lado sul da rua (fachadas coloridas e azulejo), com o passeio
xs = -190
while xs < 190:
    larg = rng.uniform(7, 11)
    alt = rng.choice([7, 7, 10, 10, 13])
    x = xs + larg / 2
    if not (-14 < x < 14):  # deixa um vão para a paragem do autocarro
        m.add('casa_porto', (x, 0, -129), 0, (larg - 0.3, alt, 12), rng.randrange(8))
    xs += larg
# paragem de autocarro (STCP) e passadeira junto ao portão
G('caixa', 0, 0, -120.5, 6, 0.1, 2.2, 'c9c9c9')
for x in (-2.8, 2.8): G('cil', x, 0, -121.3, 0.12, 2.8, 0.12, '5a5f66', flags=METAL)
G('caixa', 0, 2.8, -120.7, 6.4, 0.12, 2.0, 'e5e9ef')
G('caixa', 0, 0.2, -121.6, 5.6, 2.3, 0.06, '9fc4e0')
painel('cartaz_escola', 0, 0.6, -121.5, 1.6, 2.0, 0, 0.04, 'eeeeee', brilha=True)
G('caixa', -3.6, 0, -120, 0.3, 3.3, 0.3, 'ffd23f')
G('caixa', -3.6, 3.3, -120, 0.9, 0.9, 0.1, 'ffd23f', flags=BRILHA)
# carros estacionados dos dois lados (fora da faixa)
for x in range(-180, 181, 13):
    if abs(x) < 10 or -100 < x < -80: continue
    if rng.random() < 0.6:
        z = -119.6
        if not invade(x, z, 90, 2, 4.4, 0, 1.6, 0.5): m.add('carro', (x, 0, z), 90, (1, 1, 1), rng.randrange(6))
# árvores no passeio e candeeiros
for x in range(-180, 181, 22):
    arvore(x + 5, -123.5, 0.8)

# muro do colégio (granito) ao longo da rua, com o PORTÃO em x = -90
parede(-200, -100, 40, -100, 0, 2.2, 0.8, 'b7b2a8', 'granito', passo=8)
parede(40, -100, 200, -100, 0, 2.2, 0.8, 'b7b2a8', 'granito', passo=8)
ig = min(faixa_idx(-76, -107, -92, -80), key=lambda k: abs(P.P[k, 2] + 100))
GX = float(P.P[ig, 0])      # x da pista no sítio do portão
for x in (GX - 12.0, GX + 19.0):   # pilares do portão
    G('caixa', x, 0, -100, 2, 4.6, 2, 'c9c3b6', tex='granito', flags=COLIDE)
    G('esf', x, 4.6, -100, 1.2, 1.2, 1.2, 'e8e2d4')
m.add('letreiro', (GX + 3.5, 9.9, -100.6), 180, (14, 2.8, 1))                    # COLÉGIO DE GAIA por cima do portão
G('caixa', GX + 3.5, 8.2, -100, 33, 0.5, 1.2, '24543f')
m.add('placa_itm', (-62, 3.4, -101.2), 180, (6, 3, 1))
# torre do Setor C (1987/88) e o internato (1969)
predio(-150, -42, 30, 10, 40, 0, 90)
# guarita do porteiro
G('caixa', -103, 0, -92, 4, 3, 4, 'e8e2d4', tex='fachada_escola', flags=COLIDE)
G('caixa', -103, 3, -92, 4.6, 0.3, 4.6, '24543f')

# ================================================================== 2. CORREDOR DO SETOR D (por dentro)
# paredes, teto com painéis de luz, cacifos, portas das salas, quadros de avisos, biblioteca, laboratórios
ALT = 5.0        # altura do teto acima do chão do corredor
cor_parede = 'cfe2d6'      # verde-água claro, como lá dentro
salas = ['D0.1', 'D0.2', 'D0.3', 'D0.4', 'D0.5', 'D0.6', 'D0.7', 'D0.8']
k_porta = 0
seg = ao_longo(CORREDOR, 4.0)
for n_, i in enumerate(seg):
    p = P.P[i]; yaw = float(P.yaw[i]); w = float(P.W[i])
    for s in (-1, 1):
        # parede (por trás dos cacifos) e teto
        q = lado(i, s * (w + 2.6))
        G('caixa', q[0], p[1] - 0.3, q[2], 0.4, ALT + 0.4, 4.5, cor_parede, yaw, COLIDE)
    # teto (laje) e painel de luz
    G('caixa', p[0], p[1] + ALT, p[2], 2 * (w + 2.9), 0.35, 4.5, 'f2efe6', yaw + 90 - 90)
    if n_ % 2 == 0: G('caixa', p[0], p[1] + ALT - 0.12, p[2], 3.2, 0.1, 1.1, 'fffbe8', yaw, BRILHA)
    if n_ % 4 == 2: luz(p[0], p[1] + 4.0, p[2], 18, 2.2)

# o que fica de cada lado, por trechos (x do corredor)
def lado_corredor(i):
    x = P.P[i, 0]
    return x

for n_, i in enumerate(ao_longo(CORREDOR, 4.0)):
    x = lado_corredor(i); w = float(P.W[i]); yaw = float(P.yaw[i]); y0 = P.P[i, 1]
    if n_ < 1 or n_ > len(seg) - 2: continue
    for s in (-1, 1):
        rumo = yaw - 90 * s          # virado para a pista
        if -40 < x < -22 and s < 0:
            # BIBLIOTECA (lado norte): estantes baixas e mesas (a parede tem montra de vidro)
            q = lado(i, s * (w + 2.1))
            G('caixa', q[0], y0, q[2], 0.5, 1.6, 4.0, '7a4a2a', yaw)
            for b in range(5):
                qb = lado(i, s * (w + 2.0))
                u = rng.uniform(-1.6, 1.6)
                G('caixa', qb[0] + u * math.sin(math.radians(yaw)), y0 + 1.6, qb[2] + u * math.cos(math.radians(yaw)),
                  0.4, rng.uniform(0.3, 0.5), 0.6, rng.choice(['c0392b', '2e86c1', 'f1c40f', '27ae60', '8e44ad']), yaw)
            if n_ % 2 == 0:
                q2 = lado(i, s * (w + 2.32), 2.6)
                painel('placa_biblioteca', q2[0], q2[1], q2[2], 3.2, 0.8, rumo, 0.05, '102454', brilha=True)
            continue
        if -14 < x < 14 and s > 0:
            # LABORATÓRIOS / OFICINA CNC (lado sul): bancadas com ecrãs a brilhar
            q = lado(i, s * (w + 2.05))
            G('caixa', q[0], y0, q[2], 0.8, 1.0, 3.6, 'b8c2cc', yaw, METAL)
            G('caixa', q[0], y0 + 1.0, q[2], 0.1, 0.6, 1.0, '3fd0ff', yaw, BRILHA)
            if n_ % 3 == 0:
                q2 = lado(i, s * (w + 2.32), 2.7)
                painel('placa_cnc', q2[0], q2[1], q2[2], 3.0, 0.75, rumo, 0.05, '28282c', brilha=True)
            continue
        # resto: cacifos com portas de sala de 3 em 3 e quadros de avisos
        q = lado(i, s * (w + 2.12))
        if n_ % 3 == 1:
            painel('porta_sala' if x < 0 else 'porta_lab', q[0], y0, q[2], 1.4, 2.7, rumo, 0.08, '24543f')
            q2 = lado(i, s * (w + 2.32), 2.95)
            k_porta += 1
        elif n_ % 3 == 2 and rng.random() < 0.6:
            painel('quadro_avisos', q[0], y0 + 1.3, q[2], 2.4, 1.5, rumo, 0.06, '5a3a20')
        else:
            G('caixa', q[0], y0, q[2], 0.5, 2.0, 3.8, '2f5ca8', yaw, 0, 'cacifos')

# átrio (cotovelo do corredor): vitrine de troféus e escadas para o 1.º andar
ia = idx(-8, -60)
q = lado(ia, -(P.W[ia] + 2.0))
G('caixa', q[0], 0, q[2], 0.8, 2.4, 3.0, 'cfe6f2', float(P.yaw[ia]))
for k in range(4):
    qq = lado(ia, -(P.W[ia] + 2.0))
    G('cil', qq[0] + (k - 1.5) * 0.6 * math.sin(math.radians(P.yaw[ia])), 1.2 + (k % 2) * 0.6, qq[2] + (k - 1.5) * 0.6 * math.cos(math.radians(P.yaw[ia])),
      0.3, 0.45, 0.3, 'ffd23f', flags=METAL | BRILHA)

# v0.7.1 EDIFÍCIO PRINCIPAL (como nas fotos): o corredor do Setor D passa por dentro do rés-do-chão de um bloco de
# 4 pisos verde-menta com faixas brancas em cada laje, base de granito e telhado de telha vermelha. A fachada sul é
# reta (z = FZ) e dá para o ADRO em calçada; a meio tem o CORPO CENTRAL saliente, de cantos redondos, com a escadaria.
# A nascente fecha o adro em "L" uma ala igual (Setor C). Antes eram prédios genéricos soltos, sem sentido.
FACZ, HP = -80.0, 15.0                 # fachada sul e altura (4 pisos de 3,75 m)
MENTA, BRANCO, GRANITO, TELHA = 'a8c4b4', 'f2f2ec', 'b7b2a8', 'b5482e'
for x0, x1 in ((-76, -58), (-58, -40), (-40, -22), (-22, -8), (-8, 4), (4, 18)):
    xm = (x0 + x1) / 2; L = x1 - x0
    i = idx(xm, -60); zc = float(P.P[i, 2]); w = float(P.W[i])
    zs_ = zc - (w + 2.8); zn_ = zc + (w + 2.8)
    G('caixa', xm, 0, (FACZ + zs_) / 2, L + 0.05, HP, zs_ - FACZ, MENTA, 0, COLIDE, 'fachada_escola')          # ala sul (salas)
    G('caixa', xm, ALT + 0.35, zc, L + 0.05, HP - ALT - 0.35, zn_ - zs_, MENTA, 0, 0, 'fachada_escola')   # pisos por cima do corredor
    G('caixa', xm, 0, zn_ + 5.5, L + 0.05, HP, 11, MENTA, 0, COLIDE, 'fachada_escola')                   # ala norte
    G('pir', xm, HP + 0.6, (FACZ + zn_ + 11) / 2, L + 1.2, 4.2, zn_ + 11 - FACZ + 1.6, TELHA)                 # telhado
for k in range(1, 5):                                  # faixas brancas das lajes e cornija (fachada sul)
    G('caixa', -29, k * HP / 4 - 0.35, FACZ - 0.12, 94.4, 0.35 if k < 4 else 0.7, 0.3, BRANCO)
G('caixa', -29, 0, FACZ - 0.2, 94.4, 1.0, 0.45, GRANITO, tex='granito')                                   # base de granito
# corpo central saliente (cantos redondos, faixas brancas a contornar)
CX0, CX1, CP = -36.0, -20.0, 3.6
G('caixa', (CX0 + CX1) / 2, 0, FACZ - CP / 2, CX1 - CX0 - CP, HP + 1.6, CP, MENTA, 0, COLIDE, 'fachada_escola')
for x in (CX0 + CP / 2, CX1 - CP / 2):
    G('cil', x, 0, FACZ - CP / 2, CP, HP + 1.6, CP, MENTA, flags=COLIDE)
    for k in range(1, 5): G('cil', x, k * HP / 4 - 0.35, FACZ - CP / 2, CP + 0.3, 0.35, CP + 0.3, BRANCO)
for k in range(1, 5): G('caixa', (CX0 + CX1) / 2, k * HP / 4 - 0.35, FACZ - CP - 0.1, CX1 - CX0 - CP, 0.35, 0.3, BRANCO)
G('caixa', (CX0 + CX1) / 2, HP + 1.6, FACZ - CP / 2, CX1 - CX0 + 0.4, 0.5, CP + 0.4, BRANCO)              # remate do corpo central
# janelas largas em banda do corpo central (como na foto: 3 janelas por piso, com caixilho branco)
for k in range(1, 4):
    for j in (-1, 0, 1):
        G('caixa', (CX0 + CX1) / 2 + j * 3.4, k * HP / 4 + 0.9, FACZ - CP - 0.08, 2.8, 1.7, 0.1, 'ecece6')
        G('caixa', (CX0 + CX1) / 2 + j * 3.4, k * HP / 4 + 1.0, FACZ - CP - 0.14, 2.5, 1.5, 0.1, '34424a')
# ALA NASCENTE (Setor C): fecha o adro em L, igual ao bloco principal
G('caixa', 26, 0, -89.5, 16, HP, 17, MENTA, 0, COLIDE, 'fachada_escola')
G('pir', 26, HP + 0.6, -89.5, 17.2, 4.2, 18.6, TELHA)
for k in range(1, 5): G('caixa', 17.85, k * HP / 4 - 0.35, -89.5, 0.3, 0.35 if k < 4 else 0.7, 17.4, BRANCO)
G('caixa', 17.8, 0, -89.5, 0.45, 1.0, 17.4, GRANITO, tex='granito')
painel('placa_setor_c', 17.7, 11.2, -89.5, 6, 1.5, 270, 0.08, '24543f')
# ADRO em calçada: árvores (plátanos), bancos, candeeiros, frades de granito e a escultura de arcos azuis
for (x, z) in ((-70, -92), (-56, -94), (-4, -94), (8, -88), (-62, -86)):
    arvore(x, z, 1.15)
for x in (-64, -52, -6, 6):
    banco(x, -84.5, 180)
for x in range(-78, 14, 10):
    if invade(x, -97.5, 0, 0.6, 0.6, 0, 1): continue
    G('esf', x, 0, -97.5, 0.7, 0.7, 0.7, 'cfc8b8')
for x in (-46, -10):
    G('cil', x, 0, -90, 0.16, 4.2, 0.16, '30343a', flags=METAL)
    G('esf', x, 4.2, -90, 0.55, 0.55, 0.55, 'fff2c8', flags=BRILHA)
ex_, ez_ = -44.0, -89.0
for k, (rx, ry) in enumerate(((0, 0), (0, 55), (0, 115))):    # arcos azuis entrelaçados (anéis de tubo)
    for j in range(14):
        t = j / 14 * 2 * math.pi
        cx_ = ex_ + math.cos(t) * 1.8 * math.cos(math.radians(ry)); cz_ = ez_ + math.cos(t) * 1.8 * math.sin(math.radians(ry))
        G('esf', cx_, 2.0 + math.sin(t) * 1.8, cz_, 0.32, 0.32, 0.32, '2f6bea', flags=METAL)
G('caixa', ex_, 0, ez_, 2.4, 0.15, 2.4, 'cfc8b8', tex='granito')
# portas do corredor (moldura verde por fora) — topo oeste e este
for (x, z, yaw) in ((-74.5, -61, 90), (17.5, -57, 90)):
    i = idx(x, z); w = P.W[i]
    for s in (-1, 1):
        q = lado(i, s * (w + 2.2))
        G('caixa', q[0], 0, q[2], 0.8, ALT + 0.6, 1.0, '24543f', float(P.yaw[i]), COLIDE)
    G('caixa', P.P[i, 0], ALT, P.P[i, 2], 2 * w + 5.4, 0.8, 1.0, '24543f', float(P.yaw[i]))

# ================================================================== 3. PRAÇA INTERIOR, CAPELA, REFEITÓRIO, RECREIO
# canteiro central com árvore e bancos à volta (a pista faz um S à volta)
cx, cz = 25, -35
G('cil', cx, 0, cz, 9, 0.6, 9, 'a8a39a', tex='granito', flags=COLIDE)
G('cil', cx, 0.6, cz, 8.2, 0.05, 8.2, '5c8a3a')
arvore(cx, cz, 1.3)
for a in range(0, 360, 60):
    banco(cx + math.cos(math.radians(a)) * 6.3, cz + math.sin(math.radians(a)) * 6.3, -a + 90)
# floreiras e candeeiros da praça
for (x, z) in ((20, -30), (24, -64), (58, -60), (62, -30)):
    G('caixa', x, 0, z, 3, 0.8, 3, '9a958c', tex='granito')
    G('esf', x, 0.8, z, 2.6, 1.4, 2.6, '4f8a34')
# CAPELA nova (2017): branca, telhado de duas águas, cruz e sino
G('caixa', 72, 0, -54, 12, 8, 18, 'f4f1e8', flags=COLIDE)
G('pir', 72, 8, -54, 13, 5, 19.5, '8f8a80')
G('caixa', 72, 8, -44.6, 3, 7, 3, 'f4f1e8', flags=COLIDE)           # torre sineira
G('pir', 72, 15, -44.6, 3.6, 3, 3.6, '8f8a80')
G('caixa', 72, 18.3, -44.6, 0.25, 2.4, 0.25, 'ffd23f', flags=METAL)   # cruz
G('caixa', 72, 19.5, -44.6, 1.3, 0.25, 0.25, 'ffd23f', flags=METAL)
G('cil', 72, 11.2, -43, 1.2, 1.2, 1.2, 'b8860b', flags=METAL)        # sino
G('caixa', 66, 0, -48, 0.1, 4, 2.4, '7a4a2a')                       # porta
painel('placa_capela', 65.9, 4.4, -48, 3, 0.75, -90, 0.05, 'e8e0c8')
for k in range(3):
    G('caixa', 65.95, 2, -60 + k * 4, 0.08, 3.2, 1.2, 'f2c14e', flags=BRILHA)   # vitrais
# REFEITÓRIO (self-service 1989, aumentado em 2015) e BAR
predio(-50, -27, 36, 6.5, 22, 1)
painel('placa_refeitorio', -50, 6.6, -15.6, 6, 1.5, 0, 0.08, '802020', brilha=True)
for k in range(5):
    G('caixa', -66 + k * 8, 0, -14.2, 4, 0.75, 1.4, 'e8e8e8')        # mesas da esplanada
    G('cil', -66 + k * 8, 0.75, -14.2, 0.1, 2.0, 0.1, 'cccccc')
    G('cone', -66 + k * 8, 2.4, -14.2, 3.4, 1.0, 3.4, ['e63946', '2f6bea', 'ffd23f'][k % 3])
# RECREIO: jogo da macaca, cestos de basquete, bancos e árvores
m.add('pintura_chao', (5, 0.02, -24), 0, (1, 1, 1))
m.add('cesto', (-18, 0, -24), 90, (1, 1, 1))
m.add('cesto', (30, 0, -10), 180, (1, 1, 1))
for k in range(6): arvore(-22 + k * 9, -2, 0.9)
for k in range(4): banco(-15 + k * 9, -44, 0)
# bebedouro e caixote do lixo da Eco-Escola
G('cil', 12, 0, -42, 0.6, 1.0, 0.6, 'bfbfbf', flags=METAL)
for k, c in enumerate(('2f6bea', 'ffd23f', '27ae60')): G('caixa', 18 + k * 0.9, 0, -44, 0.8, 1.1, 0.8, c)

# ================================================================== 4. RAMPA + GALERIA DO 1.º ANDAR (Setor A)
# rés-do-chão por baixo da galeria (salas do pré-escolar), paredes de trás com portas, colunas e cobertura
for x0, x1 in ((-38, -14), (-14, 12), (12, 38)):
    xm = (x0 + x1) / 2; L = x1 - x0
    i = idx(xm, 17); y = P.P[i, 1]; zc = P.P[i, 2]; w = P.W[i]
    G('caixa', xm, 0, zc, L, y - 0.45, 2 * w + 1.4, 'f1ead8', 0, COLIDE, 'fachada_patio')   # rés-do-chão (debaixo da pista)
    predio(xm, zc + w + 2.8 + 5, L, y + 6.6, 10, 0)                                      # salas do lado norte (2 andares)
    G('caixa', xm, y + 4.9, zc, L + 0.4, 0.4, 2 * w + 6, 'e9e4d8')                       # cobertura da galeria
    G('caixa', xm, y + 5.3, zc - w - 2.6, L + 0.4, 0.9, 0.4, '24543f')                  # platibanda verde
# portas das salas na galeria (do lado norte) e colunas do lado sul
for n_, i in enumerate(ao_longo(GALERIA, 6.0)):
    w = float(P.W[i]); yaw = float(P.yaw[i]); y = P.P[i, 1]
    q = lado(i, -(w + 2.75))      # lado norte = esquerda (vai para oeste)
    rumo = yaw + 90
    if n_ % 2 == 0: painel('porta_sala', q[0], y, q[2], 1.4, 2.7, rumo, 0.08, '24543f')
    else: painel('quadro_avisos', q[0], y + 1.3, q[2], 2.4, 1.5, rumo, 0.06, '5a3a20')
    c = lado(i, w + 2.2)
    G('cil', c[0], y - 0.2, c[2], 0.5, 5.1, 0.5, 'f4f1e8')
    if n_ % 3 == 1: luz(P.P[i, 0], y + 4.2, P.P[i, 2], 16, 1.2)
    G('caixa', P.P[i, 0], y + 4.75, P.P[i, 2], 3, 0.1, 1, 'fffbe8', yaw, BRILHA)
# rampa: muretes de granito e floreiras dos lados
for i in ao_longo(faixa_idx(50, -30, 49, 8), 6.0):
    for s in (-1, 1):
        q = lado(i, s * (P.W[i] + 3.2))
        G('caixa', q[0], m.chao(q[0], q[2]), q[2], 2.2, 0.9, 2.2, '9a958c', 0, 0, 'granito')
        G('esf', q[0], m.chao(q[0], q[2]) + 0.9, q[2], 1.8, 1.2, 1.8, rng.choice(['4f8a34', 'e85d75', 'f4d35e']))

# ================================================================== 5. PAVILHÃO A (por dentro) + GIMNODESPORTIVO B
ip0, ip1 = PAVILHAO[0], PAVILHAO[-1]
pz0, pz1 = P.P[ip0, 2], P.P[ip1, 2]
m.add('pavilhao', (-90, 0, (pz0 + pz1) / 2), 0, (36, 10, abs(pz1 - pz0) + 4))
painel('placa_ginasio', -90, 10.4, min(pz0, pz1) - 2.4, 8, 2, 180, 0.1, 'c06010', brilha=True)
# bolas de BASQUETE gigantes a atravessar o campo (fase diferente cada uma)
for k, z in enumerate((50, 66, 80)):
    i = idx(-90, z)
    m.add('bola_gigante', P.ponto(i, 0, 0), float(P.yaw[i]) + 0, (3.4, float(P.W[i]) - 2.0, 3.0 + k * 0.5), 1 | ((k * 33) << 8))
predio(-124, 58, 22, 9, 40, 1)                          # Gimnodesportivo B
painel('cartaz_escola', -112.9, 1.0, 58, 3, 4, 90, 0.05, '102454')

# ================================================================== 6. CAMPO SINTÉTICO, BANCADA e BOLAS DE FUTEBOL
FX, FZ, FL, FA = 12, 85, 96, 52          # centro e tamanho do campo (x ao comprido)
m.add('campo', (FX, 0.04, FZ), 90, (FA, 1, FL))
m.add('rede', (FX, 0, FZ), 0, (FL + 6, 4, FA + 6))
for (x, z) in ((FX - FL / 2 + 2, FZ - FA / 2 - 4), (FX + FL / 2 - 2, FZ - FA / 2 - 4), (FX - FL / 2 + 2, FZ + FA / 2 + 4), (FX + FL / 2 - 2, FZ + FA / 2 + 4)):
    G('cil', x, 0, z, 0.9, 22, 0.9, '9a9da4', flags=METAL)
    G('caixa', x, 22, z, 5, 2.5, 0.8, 'ffffff', r=math.degrees(math.atan2(FX - x, FZ - z)), flags=BRILHA)
# bancos dos suplentes
for s in (-1, 1): G('caixa', FX + s * 12, 0, FZ - FA / 2 - 2, 8, 2.2, 1.6, '9fc4e0')
# bancada a norte da pista, virada para o campo (a pista passa entre a bancada e o campo)
for k in range(6):
    G('caixa', 10, 0, 145 + k * 1.6, 70, 0.6 + k * 0.75, 1.7, ['ff9f1c', '2f6bea'][k % 2], flags=COLIDE)
G('caixa', 10, 7.2, 149.5, 74, 0.4, 10, 'dfe4ea')
for x in (-26, -2, 22, 46): G('cil', x, 0, 153.5, 0.5, 7.2, 0.5, 'b0b4ba', flags=METAL)
painel('cartaz_escola', 10, 4.7, 153.6, 4, 2.4, 180, 0.08, '102454')
# bolas de FUTEBOL gigantes a atravessar a pista
for k, x in enumerate((-30, 6, 36)):
    i = idx(x, 130)
    m.add('bola_gigante', P.ponto(i, 0, 0), float(P.yaw[i]), (4.2, float(P.W[i]) - 2.4, 4.4 + k * 0.6), 0 | ((k * 41) << 8))

# ================================================================== 7. ATLETISMO (mini-complexo) e POLIDESPORTIVO
# pista vermelha ao lado da estrada (este), caixa de areia do salto, barreiras, círculo do lançamento
m.add('pista_vermelha', (112, 0.05, 76), 0, (10, 1, 74))
G('caixa', 124, 0, 62, 4, 0.12, 9, 'e2cf9a', tex='areia')
G('caixa', 124, 0, 70, 1.2, 0.1, 6, 'f2f2f2')
for k in range(6):
    z = 50 + k * 9
    for lx in (108.5, 111.5, 114.5):
        G('caixa', lx, 0.8, z, 2.2, 0.15, 0.12, 'ffffff')
        for d in (-1, 1): G('caixa', lx + d * 1.05, 0, z, 0.08, 0.8, 0.08, '222222')
G('cil', 126, 0.03, 96, 3, 0.05, 3, 'dddddd')
G('caixa', 104, 0, 112, 12, 2.6, 0.2, '2f6bea')            # placar
G('caixa', 104, 2.6, 112, 12, 1.6, 0.2, '101114')
G('caixa', 104, 2.9, 111.85, 10, 1.0, 0.05, 'ff4040', flags=BRILHA)
# polidesportivo: linhas do campo, balizas de andebol, cestos e vedação
PX, PZ = 141, 15
for (x0, z0, x1, z1) in ((PX - 13, PZ - 10, PX + 13, PZ - 10), (PX - 13, PZ + 10, PX + 13, PZ + 10)):
    G('caixa', (x0 + x1) / 2, 0, z0, x1 - x0, 0.03, 0.15, 'ffffff')
for s in (-1, 1):
    G('caixa', PX + s * 13, 0, PZ, 0.15, 0.03, 20, 'ffffff')
    G('caixa', PX + s * 14.2, 0, PZ, 1.0, 2.0, 3.0, 'e63946')
G('cil', PX, 0, PZ, 6, 0.03, 6, 'ffffff')
m.add('cesto', (PX + 6, 0, PZ + 12), 180, (1, 1, 1))
m.add('cesto', (PX - 6, 0, PZ - 12), 0, (1, 1, 1))

# ================================================================== 8. PISCINA COBERTA (por dentro)
# pavilhão de vidro; a pista passa pelo cais do lado oeste; a piscina (6 pistas) fica a este
ii0, ii1 = PISCINA[0], PISCINA[-1]
z_n, z_s = P.P[ii0, 2] + 3, P.P[ii1, 2] - 3
XW, XE = 99.5, 142
parede(XW, z_s, XW, z_n, 0, 6.2, 0.5, 'dfe9f0', 'fachada_patio', passo=6)        # oeste (vidro)
parede(XE, z_s, XE, z_n, 0, 6.2, 0.5, 'dfe9f0', 'fachada_patio', passo=6)        # este
parede(XW, z_n, XE, z_n, 0, 6.2, 0.5, 'dfe9f0', 'fachada_patio', passo=5)        # norte (com o vão da pista)
parede(XW, z_s, XE, z_s, 0, 6.2, 0.5, 'dfe9f0', 'fachada_patio', passo=5)        # sul (idem)
zc = (z_n + z_s) / 2; L = z_n - z_s
G('caixa', (XW + XE) / 2, 6.2, zc, XE - XW + 1, 0.5, L + 1, 'cfd6dc')            # cobertura
G('pir', (XW + XE) / 2, 6.7, zc, XE - XW + 1, 2.5, L + 1, '9fb4c4', flags=METAL)
for k in range(5):
    G('caixa', (XW + XE) / 2, 6.05, z_s + 4 + k * (L - 8) / 4, XE - XW - 4, 0.12, 1.2, 'f4fbff', flags=BRILHA)
    luz((XW + XE) / 2 + 6, 5.2, z_s + 4 + k * (L - 8) / 4, 22, 1.8, 'e8f6ff')
# tanque: bordo de azulejo, água, pistas (cordas) e blocos de partida
PXc, PL, PW = 129, L - 12, 16
G('caixa', PXc, -0.1, zc, PW + 2, 0.12, PL + 2, 'eaf3f8', tex='azulejo')
m.add('mar', (PXc, -0.25, zc), 0, (PW, 1, PL))
for k in range(1, 6):
    G('cilh', PXc - PW / 2 + k * PW / 6, -0.05, zc, 0.12, 0.12, PL, ['e63946', 'ffd23f'][k % 2])
for k in range(6):
    G('caixa', PXc - PW / 2 + (k + 0.5) * PW / 6, 0, zc + PL / 2 + 0.6, 0.6, 0.7, 0.8, 'f2f2f2')
painel('placa_piscina', XW - 0.3, 3.6, zc, 6, 1.5, -90, 0.08, '146eaa', brilha=True)
# bancada da piscina (encostada à parede este)
for k in range(3): G('caixa', XE - 2 - k * 1.2, 0, zc, 1.2, 0.5 + k * 0.5, L * 0.6, '2f6bea')

# ================================================================== 9. VERDE, ÁRVORES E OUTROS PRÉDIOS À VOLTA
for (x, z) in ((-60, 0), (-120, -10), (-130, 20), (60, 40), (70, 60), (-140, 110), (120, 140), (150, -40), (150, 60), (-60, 150), (80, 160)):
    for k in range(4): arvore(x + rng.uniform(-12, 12), z + rng.uniform(-12, 12), rng.uniform(0.8, 1.2))
m.espalhar(70, 3, (-200, -95, 200, 200), lambda x, z, y: arvore(x, z, rng.uniform(0.8, 1.25)), folga=4)
predio(160, 100, 26, 14, 40, 0, 90)      # prédios da vizinhança (Mafamude)
predio(-170, 100, 30, 18, 24, 1)
predio(160, -10, 20, 12, 30, 0)

# ================================================================== corrida: moedas, caixas, turbos, chevrons
m.corrida(rampas=((frac(92, 72), 6), (frac(-20, 130), 6)),
          moedas=(frac(-30, -110), frac(-40, -61), frac(40, -46), frac(10, 18), frac(-90, 60), frac(30, 130), frac(93, 50), frac(110, -40)),
          caixas=(frac(-60, -110), frac(-5, -60), frac(-20, 18), frac(-50, 127), frac(112, 10)),
          candeeiros=0, dirigivel=False)
# candeeiros na rua e à volta do campo (não dentro de prédios)
for i in range(0, N, 14):
    if (P.flags[i] & (INTERIOR | INTERIOR2)) or i in GALERIA: continue
    s = 1 if (i // 14) % 2 == 0 else -1
    q = lado(i, s * (P.W[i] + 2.4))
    if invade(q[0], q[2], 0, 0.6, 0.6, 0, 6, 1.0): continue
    m.add('candeeiro', (q[0], m.chao(q[0], q[2]), q[2]), float(P.yaw[i]) + (90 if s < 0 else -90))

# ================================================================== 10. PORMENORES (muitos!)
def ponto_lado(i, lat, alto=0.0): return lado(i, lat, alto)
# --- corredor: extintores, sinais de saída, relógios, máquina de venda, bebedouro, caixotes, janelas altas
for n_, i in enumerate(ao_longo(CORREDOR, 4.0)):
    if n_ < 1: continue
    w = float(P.W[i]); yaw = float(P.yaw[i]); y0 = P.P[i, 1]
    for s_ in (-1, 1):
        rumo = yaw - 90 * s_
        if n_ % 5 == 0:
            q = lado(i, s_ * (w + 2.3)); G('cil', q[0], y0 + 0.9, q[2], 0.25, 0.6, 0.25, 'd62828')        # extintor
            q = lado(i, s_ * (w + 2.36), 3.4); painel('placa_saida', q[0], q[1], q[2], 1.4, 0.35, rumo, 0.05, '14a046', brilha=True)
        if n_ % 7 == 3 and s_ > 0:
            q = lado(i, s_ * (w + 2.36), 3.6); G('cil', q[0], q[1], q[2], 0.7, 0.7, 0.08, 'f2f2f2', rumo)  # relógio
        # janelas altas (faixa de vidro por cima dos cacifos)
        q = lado(i, s_ * (w + 2.38), 3.0)
        G('caixa', q[0], q[1], q[2], 0.06, 1.1, 3.4, '9fc4e0', yaw, BRILHA)
ia2 = idx(-55, -61)
q = lado(ia2, P.W[ia2] + 2.0); G('caixa', q[0], 0, q[2], 0.9, 2.1, 1.3, 'c0392b', float(P.yaw[ia2]))           # máquina de venda
q = lado(ia2, P.W[ia2] + 1.55, 1.0); G('caixa', q[0], q[1], q[2], 0.06, 0.9, 1.0, '7fd6ff', float(P.yaw[ia2]), BRILHA)
q = lado(idx(-50, -61), -(P.W[ia2] + 2.0)); G('caixa', q[0], 0, q[2], 0.7, 1.0, 0.7, 'bfbfbf', 0, METAL)   # bebedouro
for k, x in enumerate((-62, -18, 6)):
    q = lado(idx(x, -60), (-1) ** k * (P.W[ia2] + 2.0)); G('cil', q[0], 0, q[2], 0.6, 0.9, 0.6, '27ae60')   # caixotes
# escadaria do átrio (a subir ao lado do corredor)
q0 = lado(ia, -(P.W[ia] + 2.0))
for k in range(8):
    G('caixa', q0[0] - 3 - k * 0.9, k * 0.35, q0[2] + 2.5, 0.9, 0.35, 2.4, 'cfc8b8')
ie = idx(-74.5, -61)
painel('placa_setor_d', P.P[ie, 0] - 0.7, ALT + 0.9, P.P[ie, 2], 5, 1.25, 270, 0.08, '24543f')
# --- rua: semáforos, sinal de escola, ecoponto, bicicletas, autocarro do colégio
for x in (GX - 16, GX + 23):
    G('cil', x, 0, -101.6, 0.18, 3.6, 0.18, '30343a', flags=METAL)
    G('caixa', x, 3.6, -101.6, 0.5, 1.3, 0.4, '1d1f22')
    for k, c in enumerate(('ff3030', 'ffbf20', '30ff60')): G('esf', x, 4.55 - k * 0.42, -101.85, 0.28, 0.28, 0.1, c, flags=BRILHA if k == 0 else 0)
G('cil', 52, 0, -100.9, 0.12, 2.6, 0.12, '8a8f96'); G('pir', 52, 2.6, -100.9, 1.2, 1.0, 0.1, 'ffd23f')       # sinal "crianças"
for k, c in enumerate(('2f6bea', 'ffd23f', '27ae60', 'e63946')): G('caixa', -130 + k * 1.6, 0, -121.5, 1.4, 1.6, 1.4, c)  # ecoponto
for k in range(6): G('cilh', -112 + k * 0.9, 0.5, -95, 0.05, 1.0, 1.7, '2f6bea')                              # bicicletas
G('caixa', -125, 0, -86, 2.6, 3.2, 12, 'ffd23f', 0, COLIDE)                                                  # autocarro do colégio
G('caixa', -125, 1.8, -86, 2.65, 0.9, 10, '1d2b3a')
G('caixa', -125, 0.6, -86, 2.66, 0.2, 12, '102454')
for dz in (-4, 4):
    for dx in (-1.3, 1.3): G('cilh', -125 + dx, 0, -86 + dz, 1.0, 1.0, 0.4, '111111', 90)
# --- praça: bandeiras (Portugal, UE, Colégio, Eco-Escolas), estátua do fundador
for k, cores in enumerate((('006600', 'ff0000'), ('003399', 'ffcc00'), ('102454', 'ff9f1c'), ('2e9e4a', 'ffffff'))):
    x = 34 + k * 4.5; z = -62
    if invade(x, z, 0, 1, 1, 0, 12): continue
    G('cil', x, 0, z, 0.16, 11, 0.16, 'e0e0e0', flags=METAL)
    G('caixa', x + 1.1, 9.2, z, 2.0, 1.4, 0.05, cores[0]); G('caixa', x + 0.55, 9.2, z, 0.8, 1.4, 0.06, cores[1])
G('caixa', 25, 0.6, -35, 1.6, 1.6, 1.6, 'cfc8b8', tex='granito')
G('cil', 25, 2.2, -35, 0.7, 1.6, 0.6, '6b7f73', flags=METAL); G('esf', 25, 3.8, -35, 0.55, 0.6, 0.55, '6b7f73', flags=METAL)
# --- recreio: mesas de ping-pong, parque infantil do pré-escolar, mesas de piquenique
for k in range(3):
    x, z = -10 + k * 7, -38
    G('caixa', x, 0.7, z, 1.5, 0.08, 2.7, '1f6b3a'); G('caixa', x, 0.78, z, 1.6, 0.15, 0.02, 'ffffff')
    for dz in (-1, 1): G('caixa', x, 0, z + dz, 0.1, 0.7, 0.1, '333333')
px_, pz_ = -12, 2
G('caixa', px_, 0, pz_, 1.2, 2.2, 1.2, 'ff9f1c'); G('caixa', px_ + 2.2, 0.2, pz_, 3.4, 0.15, 1.0, 'e63946', 0)    # escorrega
for dx in (-1.5, 1.5): G('cil', px_ + 7 + dx, 0, pz_, 0.15, 2.6, 0.15, '2f6bea')                                 # baloiços
G('cilh', px_ + 7, 2.6, pz_, 0.15, 0.15, 3.2, '2f6bea', 90)
for dx in (-0.7, 0.7): G('caixa', px_ + 7 + dx, 0.5, pz_, 0.5, 0.06, 0.3, 'ffd23f')
G('esf', px_ + 12, 0, pz_ + 1, 3, 1.6, 3, 'f4d35e')                                                                # cúpula de trepar
painel('placa_pre', -2, 10.0, 25.4, 4.5, 1.1, 180, 0.08, '24543f')
for k in range(4):
    x = -60 + k * 6; z = 2
    G('caixa', x, 0.7, z, 1.6, 0.08, 3, 'a0703a'); G('caixa', x - 1.1, 0.4, z, 0.4, 0.06, 3, 'a0703a'); G('caixa', x + 1.1, 0.4, z, 0.4, 0.06, 3, 'a0703a')
# --- pavilhão: placar e cartazes por dentro
G('caixa', -90, 6.5, (pz0 + pz1) / 2, 0.2, 2.2, 5, '101114', forcar=False)
# --- campo: bandeirolas de canto e placas do ITM à volta
for sx_ in (-1, 1):
    for sz_ in (-1, 1):
        x, z = FX + sx_ * FL / 2, FZ + sz_ * FA / 2
        G('cil', x, 0, z, 0.06, 1.6, 0.06, 'ffffff'); G('caixa', x + 0.25, 1.2, z, 0.5, 0.35, 0.03, 'ffd23f')
for k in range(5):
    x = FX - 40 + k * 20
    m.add('placa_itm', (x, 1.0, FZ - FA / 2 - 3.6), 180, (5, 1.6, 1))
# --- atletismo: colchão do salto em altura e postes
G('caixa', 124, 0, 86, 5, 0.7, 3, '2f6bea')
for dz in (-1.6, 1.6): G('cil', 121.5, 0, 86 + dz, 0.08, 2.4, 0.08, 'ffffff')
G('cilh', 121.5, 1.8, 86, 0.04, 0.04, 3.2, 'ffd23f')
# --- piscina: cadeira do nadador-salvador, escadas, boias, relógio
G('caixa', 139, 0, (z_n + z_s) / 2 + 10, 0.8, 2.8, 0.8, 'e63946')
G('caixa', 139, 2.8, (z_n + z_s) / 2 + 10, 1.2, 0.1, 1.2, 'ffffff')
for k in range(3):
    G('cil', 120.4, 0, z_s + 8 + k * 14, 0.9, 0.2, 0.9, 'ff7a1a')
G('cil', 141.6, 4, (z_n + z_s) / 2, 1.2, 1.2, 0.1, 'f2f2f2', 90)
for k in range(6): G('esf', 101.8, 0, z_s + 4 + k * 9, 1.6, 1.8, 1.6, '3f8a3a')        # plantas junto ao vidro
# --- estacionamento dos professores (junto ao internato)
for k in range(14):
    x = -172 + (k % 7) * 3.4; z = -84 + (k // 7) * 8
    if rng.random() < 0.8: m.add('carro', (x, 0, z), 0 if k < 7 else 180, (1, 1, 1), rng.randrange(6))
painel('placa_internato', -150, 6, -62.3, 6, 1.5, 180, 0.08, 'e8e0c8')
# --- painéis solares no telhado do Gimnodesportivo B e ar condicionado nos prédios
for k in range(6):
    G('caixa', -124, 9.6, 42 + k * 6, 16, 0.12, 4.2, '1e3a6e', 0, METAL)
for (x, z) in ((-60, -27), (-40, -27)):
    G('caixa', x, 7.2 if z == -27 else 16.6, z, 2, 1.1, 1.4, 'd5d8dc')

# ---------------- ENTRADA PRINCIPAL (como nas fotos): escadaria larga de granito com balaustradas e globos,
# portas de madeira em cima e colunas, encostada à ala sul do Setor D, virada para a rua
EX_, EZ = (CX0 + CX1) / 2, FACZ - CP     # v0.7.1: à frente do corpo central do edifício principal
LARG, DEG, ALT_D, FUNDO_D = 11.0, 8, 0.3, 0.65
for k in range(DEG):     # degraus (descem para sul)
    G('caixa', EX_, 0, EZ - 2.4 - k * FUNDO_D - FUNDO_D / 2, LARG, (DEG - k) * ALT_D, FUNDO_D + 0.02, 'c9c4b8', tex='granito', flags=COLIDE)
G('caixa', EX_, 0, EZ - 1.2, LARG + 1.6, DEG * ALT_D, 2.4, 'c9c4b8', tex='granito', flags=COLIDE)          # patamar
for sx_ in (-1, 1):      # balaustradas de granito com globos
    x = EX_ + sx_ * (LARG / 2 + 0.5)
    G('caixa', x, 0, EZ - 1.2 - DEG * FUNDO_D / 2 - 1.2, 1.0, DEG * ALT_D + 1.0, DEG * FUNDO_D + 2.4, 'b9b4a8', tex='granito', flags=COLIDE)
    G('caixa', x, 0, EZ - 2.4 - DEG * FUNDO_D - 0.6, 1.4, 1.6, 1.4, 'b9b4a8', tex='granito')
    G('esf', x, 1.6, EZ - 2.4 - DEG * FUNDO_D - 0.6, 1.1, 1.1, 1.1, 'd8d3c6')
    G('caixa', x, DEG * ALT_D + 1.0, EZ - 0.6, 1.2, 0.5, 1.2, 'b9b4a8', tex='granito')
    G('esf', x, DEG * ALT_D + 1.5, EZ - 0.6, 0.9, 0.9, 0.9, 'd8d3c6')
for k in range(2):        # portas de madeira e colunas brancas
    G('caixa', EX_ - 2.2 + k * 4.4, DEG * ALT_D, EZ - 0.05, 3.0, 3.4, 0.2, '5a3a22')
    G('caixa', EX_ - 2.2 + k * 4.4, DEG * ALT_D + 3.4, EZ - 0.05, 3.2, 0.9, 0.22, '2e3a36')
for x in (-4.4, 0.0, 4.4): G('cil', EX_ + x, DEG * ALT_D, EZ - 0.5, 0.7, 4.4, 0.7, 'f4f2ea')
G('caixa', EX_, DEG * ALT_D + 4.4, EZ - 1.0, 12, 0.5, 2.2, 'f4f2ea')                                   # pala branca
painel('placa_setor_d', EX_, DEG * ALT_D + 5.0, EZ - 0.08, 5, 1.25, 180, 0.08, '24543f')
G('caixa', EX_ + 16, 0, EZ - 6, 6, 0.8, 0.8, 'f2f2f2'); G('caixa', EX_ + 16, 0.8, EZ - 6, 6, 0.08, 0.9, '8a5a2e')   # mesa de pátio

caminho = m.gravar()
print('cruzamentos:', len(P.auto_cruzamentos()), '· peças tiradas (invadiam a pista):', len(tirados))
if tirados: print('  ', tirados[:40])
for nome, ids in (('corredor', CORREDOR), ('galeria', GALERIA), ('pavilhão', PAVILHAO), ('piscina', PISCINA)):
    print('  %-9s amostras %4d..%4d (%d m)' % (nome, ids[0], ids[-1], len(ids) * 2))
