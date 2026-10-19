# Os 16 mapas novos da folha de ideias do grupo. Correr: python3 mapas_novos.py [nome...]
import math, sys, random
import numpy as np
from mapas_base import Pista, Mapa, Terreno, laco, ruido2, BRILHA, COLIDE, METAL, RODA_Y, RODA_Z, LANCIL, SEM_MURO_E, SEM_MURO_D

# ------------------------------------------------------------------ peças de cenário reutilizáveis
def arvore_redonda(m, x, z, y, k=1.0, folha='3f7f2e', tronco='6b4a2b'):
    m.g('cil', x, y, z, 0.6 * k, 3.2 * k, 0.6 * k, tronco)
    m.g('esf', x, y + 2.4 * k, z, 4.6 * k, 4.2 * k, 4.6 * k, folha)
    m.g('esf', x + 1.2 * k, y + 3.6 * k, z + 0.4 * k, 3.0 * k, 2.8 * k, 3.0 * k, folha)

def pinheiro(m, x, z, y, k=1.0, neve=False, cor='2e5a2a'):
    m.g('cil', x, y, z, 0.6 * k, 2.0 * k, 0.6 * k, '5a3a22')
    for i, (r, h) in enumerate(((4.4, 4.0), (3.4, 3.6), (2.3, 3.0))):
        yy = y + (1.6 + i * 2.2) * k
        m.g('cone', x, yy, z, r * k, h * k, r * k, cor)
        if neve: m.g('cone', x, yy + h * k * 0.55, z, r * k * 0.5, h * k * 0.45, r * k * 0.5, 'f4f8fc')

def palmeira(m, x, z, y, k=1.0):
    m.add('palmeira', (x, y, z), m.rng.uniform(0, 360), (1, k, 1))

def rocha(m, x, z, y, k=1.0, cor='7a7570'):
    m.g('esf', x, y - 0.6 * k, z, 4.2 * k, 3.0 * k, 3.6 * k, cor, r=m.rng.uniform(0, 360))
    m.g('esf', x + 1.4 * k, y - 0.4 * k, z + 0.8 * k, 2.4 * k, 2.0 * k, 2.2 * k, cor)

def predio(m, x, z, y, larg, alt, fundo, cor, yaw=0.0, janelas='ffe9a8', brilho=False, tex=None):
    m.g('caixa', x, y - 8, z, larg, alt + 8, fundo, cor, r=yaw, flags=COLIDE, tex=tex)
    # faixas de janelas (de cada lado)
    f = BRILHA if brilho else 0
    c, s_ = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
    for k in range(1, int(alt / 3.4)):
        yy = y + k * 3.4 - 1.4
        for lado in (-1, 1):
            dx, dz = s_ * lado * (fundo / 2 + 0.06), c * lado * (fundo / 2 + 0.06)
            m.g('caixa', x + dx, yy, z + dz, larg * 0.86, 1.2, 0.1, janelas, r=yaw, flags=f)

def luzinhas(m, pts, cores=('ff3b3b', 'ffd23f', '3bff6a', '3b9bff', 'ff6bf2'), k=0.35):
    for i, (x, y, z) in enumerate(pts):
        m.g('esf', x, y, z, k, k, k, cores[i % len(cores)], flags=BRILHA)

def arco_gigante(m, x, z, y, larg, alt, yaw, cor, esp=2.0):
    c, s_ = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
    for lado in (-1, 1):
        m.g('caixa', x + c * lado * larg / 2, y, z - s_ * lado * larg / 2, esp, alt, esp, cor, r=yaw, flags=COLIDE)
    m.g('caixa', x, y + alt, z, larg + esp * 2, esp * 1.2, esp * 1.4, cor, r=yaw)

def pos_lado(P, i, lat):
    q = P.ponto(i, lat)
    return q[0], q[2]

def ao_longo(m, passo, lat, fn, folga=0.5, desde=0.0, ate=1.0):
    """Põe objetos de cada lado da pista, a 'lat' metros da berma."""
    P = m.pista
    for i in range(int(desde * P.N), int(ate * P.N), passo):
        for lado in (-1, 1):
            x, z = pos_lado(P, i, lado * (P.W[i] + lat))
            if not m.livre(x, z, 1.0, folga=-P.W[i] - 0.4 + lat - 1.5): continue
            m.ocupar(x, z, 1.5)
            fn(x, z, m.chao(x, z), i, lado)

def limites(m, margem=60):
    P = m.pista.P
    return (P[:, 0].min() - margem, P[:, 2].min() - margem, P[:, 0].max() + margem, P[:, 2].max() + margem)

def camadas_por(m, regras):
    """regras(ter, k) -> array [..., 4]; k = distância à berma."""
    def fn(ter):
        return regras(ter, ter.d - ter.w)
    return fn

def C4(*l): return np.stack(l, -1)

# ================================================================== 1. Neo Química Arena (estádio)
def arena():
    rng = random.Random(1)
    pts = [(0, 0, -52, 7), (40, 0, -52, 7.5), (62, 0, -36, 7), (66, 0, 0, 7), (62, 0, 36, 7), (40, 0, 52, 7.5), (0, 0, 54, 7.5), (-44, 0, 52, 7),
           (-84, 1, 70, 7), (-112, 4, 120, 7.5), (-160, 9, 150, 8), (-220, 13, 132, 8), (-262, 14, 80, 8.5), (-280, 12, 10, 9), (-262, 8, -62, 8.5),
           (-214, 5, -118, 8), (-160, 3, -112, 7.5), (-118, 2, -84, 7), (-50, 0, -56, 7)]
    P = Pista(pts)
    m = Mapa('ITM_Arena', 'arena', P, 1)
    m.extra = dict(ceu='dia', camadas=['relva', 'betao', 'calcada_cinza', 'terra'], muro='muro_pb', sol='fff4e0', solInt=2.5, solAlt=48, solRumo=-40,
                   ceuTopo='5a8fd6', ceuChao='e8eef4', nevoeiroCor='cfdeee', nevIni=260, nevFim=1000)
    def base(X, Z):
        fora = np.clip(np.maximum(np.abs(X) - 110, np.abs(Z) - 100) / 30, 0, 1)
        return fora * (2 + 2.5 * ruido2(X, Z, 300, 3) + np.clip((-X - 150) / 80, 0, 1) * 12)
    def cam(ter, k):
        dentro = (np.abs(ter.X) < 106) & (np.abs(ter.Z) < 98)
        return C4(np.where(dentro, 0, 0.3), np.where(dentro, 1, 0.3) * (k > 3), (k < 3) * 1.0, 0.15 + 0 * k)
    Terreno(m, base, camadas_fn=camadas_por(m, cam))
    # relvado e linhas
    m.add('campo', (0, 0.03, 0), 90, (68, 1, 105))
    # bancadas: 4 lados em degraus, alternando preto e branco, com vãos nos cantos do lado oeste (por onde a pista passa)
    def bancada(x, z, larg, fundo, yaw, n=6):
        c, s_ = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
        for k in range(n):
            d = k * fundo / n
            cor = '1a1a1d' if k % 2 == 0 else 'f2f2f2'
            m.g('caixa', x + s_ * d, 0, z + c * d, larg, 2.5 + k * 3.2, fundo / n + 0.3, cor, r=yaw, flags=COLIDE)
        m.g('caixa', x + s_ * fundo * 0.9, 22, z + c * fundo * 0.9, larg + 6, 1.2, fundo * 0.9, '2a2c33', r=yaw)   # cobertura
    bancada(0, 76, 150, 24, 0)            # norte (ao longo de x)
    bancada(0, -76, 150, 24, 180)         # sul
    bancada(80, 0, 120, 24, 90)           # este
    bancada(-84, 0, 64, 24, 270)          # oeste (curta: deixa os cantos abertos)
    for x, z in ((86, 70), (86, -70)):    # cantos de este fechados
        m.g('caixa', x, 0, z, 22, 18, 22, '1a1a1d', flags=COLIDE)
    # ecrã gigante, balizas, holofotes
    m.g('caixa', 0, 26, 98, 30, 12, 1.5, '101114')
    m.g('caixa', 0, 27, 97.2, 28, 10, 0.2, '3fa3ff', flags=BRILHA)
    for s in (-1, 1):
        m.g('caixa', 0, 0, s * 52.5, 7.3, 2.4, 0.2, 'ffffff')
        for x in (-3.6, 3.6): m.g('cil', x, 0, s * 52.5, 0.2, 2.4, 0.2, 'ffffff')
    for x, z in ((-100, 95), (100, 95), (-100, -95), (100, -95)):
        m.g('cil', x, 0, z, 1.2, 40, 1.2, '9a9da4', flags=METAL)
        m.g('caixa', x, 40, z, 8, 4, 1.5, 'ffffff', r=45 if x * z > 0 else -45, flags=BRILHA)
    # fachada de vidro com faixas de luz do lado de fora (oeste e sul)
    for k in range(6):
        m.g('caixa', 104 + 1, 2 + k * 3.6, 0, 1.2, 0.6, 140, 'f2f2f2', flags=BRILHA)
    # cidade à volta: prédios, árvores, parque de estacionamento
    def em_volta(x, z, y):
        if abs(x) < 115 and abs(z) < 105: return
        predio(m, x, z, y, rng.uniform(14, 26), rng.uniform(14, 48), rng.uniform(14, 24), rng.choice(['d8d4cc', 'bcb8b0', 'e8e0d0', '9aa0a8']), yaw=rng.choice([0, 90]))
    m.espalhar(40, 16, limites(m, 100), em_volta, folga=8)
    m.espalhar(60, 3, limites(m, 40), lambda x, z, y: arvore_redonda(m, x, z, y, rng.uniform(0.8, 1.2)) if not (abs(x) < 110 and abs(z) < 100) else None, folga=2)
    for i in range(24):
        x, z = -150 + (i % 6) * 6, -10 + (i // 6) * 9
        if m.livre(x, z, 3): m.add('carro', (x, m.chao(x, z), z), 90, (1, 1, 1), i % 5)
    m.corrida(rampas=((0.62, 9),), candeeiros=26)
    return m

# ================================================================== 2. Tóquio (noite, néon)
def toquio():
    rng = random.Random(2)
    pts = laco(rng, n=22, R=170, aspeto=1.25, amps=((2, 0.22), (3, 0.18), (4, 0.12), (6, 0.08)), y_amp=(14, 6), y_base=6, w=(5.5, 9.5))
    P = Pista(pts)
    m = Mapa('ITM_Toquio', 'toquio', P, 2)
    m.extra = dict(ceu='noite', camadas=['betao', 'calcada_cinza', 'betao', 'relva'], muro='muro_neon', estradaCor='9aa0b0',
                   sol='8aa0ff', solInt=0.6, solAlt=40, ambiente='3a3460', nevoeiroCor='2a1f4a', nevIni=120, nevFim=650,
                   ceuTopo='0c0a28', ceuChao='3a2350', ceuExposicao=0.6)
    def base(X, Z): return 2 + 1.5 * ruido2(X, Z, 200, 5)
    Terreno(m, base, sem_aterro=((0.3, 0.42),))
    neons = ['ff2bd6', '2bf0ff', 'ffd23f', '7a3cff', 'ff5a1f', '3bff8a']
    def edificio(x, z, y):
        alt = rng.uniform(25, 90)
        larg, fundo = rng.uniform(14, 24), rng.uniform(14, 24)
        predio(m, x, z, y, larg, alt, fundo, rng.choice(['23243a', '2c2e44', '1b1c2c', '3a3550']), yaw=rng.choice([0, 90, 45]),
               janelas=rng.choice(['ffe9a8', 'a8e8ff', 'ffd0f0']), brilho=True)
        for k in range(rng.randint(1, 3)):     # letreiros de néon
            m.g('caixa', x + rng.uniform(-larg / 3, larg / 3), y + rng.uniform(6, alt * 0.8), z - fundo / 2 - 0.4, rng.uniform(3, 7), rng.uniform(5, 12), 0.5,
                rng.choice(neons), flags=BRILHA)
        if rng.random() < 0.3: m.g('caixa', x, y + alt, z, larg * 0.3, 6, 0.6, rng.choice(neons), flags=BRILHA)
    m.espalhar(90, 15, limites(m, 100), edificio, folga=6)
    # torre vermelha e branca, monte de neve ao fundo, portais torii e cerejeiras
    tx, tz = 0, 0
    for k, (r, h, c) in enumerate(((22, 40, 'e8372c'), (16, 40, 'ffffff'), (11, 36, 'e8372c'), (7, 30, 'ffffff'), (3, 24, 'e8372c'))):
        m.g('pir', tx, k * 34, tz, r, h, r, c, flags=COLIDE if k == 0 else 0)
    m.g('esf', tx, 150, tz, 3, 3, 3, 'ff3030', flags=BRILHA)
    m.g('cone', 300, -40, 520, 520, 260, 520, '6b7a9a')
    m.g('cone', 300, 150, 520, 170, 72, 170, 'f2f6fb')
    for i in (0.08, 0.55, 0.8):
        k = int(i * P.N); q = P.ponto(k)
        arco_gigante(m, q[0], q[2], q[1] - 0.3, P.W[k] * 2 + 6, 9, P.yaw[k], 'd8261f')
        m.g('caixa', q[0], q[1] + 10.4, q[2], P.W[k] * 2 + 12, 1.2, 1.8, '202020', r=P.yaw[k])
    m.espalhar(40, 3, limites(m, 20), lambda x, z, y: arvore_redonda(m, x, z, y, rng.uniform(0.7, 1.0), folha=rng.choice(['ffb7d5', 'ff9cc6', 'ffd0e4'])), folga=2, longe=26)
    ao_longo(m, 18, 3.0, lambda x, z, y, i, l: (m.g('cil', x, y, z, 0.2, 5, 0.2, '303030'), m.g('esf', x, y + 5, z, 0.9, 1.4, 0.9, 'ff6040', flags=BRILHA)))
    m.add('g_luz', (0, 60, 0), 0, (220, 1.2, 1), 0xff70d0)
    m.corrida(rampas=((0.7, 9),))
    return m

# ================================================================== 3. Jurássico
def jurassico():
    rng = random.Random(3)
    pts = laco(rng, n=22, R=165, aspeto=1.1, amps=((2, 0.22), (3, 0.18), (4, 0.12), (6, 0.08)), y_amp=(16, 7), y_base=4, w=(5.5, 9.5))
    P = Pista(pts)
    m = Mapa('ITM_Jurassico', 'jurassico', P, 3)
    m.extra = dict(ceu='dia', camadas=['relva_escura', 'terra', 'terra', 'lama'], muro='madeira', estrada='terra', estradaCor='e0d0b8',
                   sol='fff0c8', solInt=2.3, solAlt=55, nevoeiroCor='b8d0a8', nevIni=150, nevFim=700, ceuTopo='7ab0d8', ceuChao='d8e8c8', agua=-1)
    def base(X, Z): return 4 + 9 * ruido2(X, Z, 220, 8) + 30 * np.exp(-((X - 260) ** 2 + (Z + 180) ** 2) / 9000)
    Terreno(m, base)
    # vulcão ao fundo a fumegar
    m.g('cone', 300, -10, -260, 240, 140, 240, '4a3a32')
    m.g('cone', 300, 112, -260, 50, 22, 50, 'ff6a1a', flags=BRILHA)
    for k in range(5): m.g('esf', 300 + rng.uniform(-14, 14), 140 + k * 16, -260 + rng.uniform(-14, 14), 30 + k * 6, 22, 30 + k * 6, '8a8a8a')
    # dinossauros (pescoçudos e um T-rex), ovos, fetos e palmeiras
    def pescocudo(x, z, y, yaw, k=1.0, cor='6f8a4a'):
        c, s_ = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
        for lx in (-2.5, 2.5):
            for lz in (-4, 4):
                m.g('cil', x + c * lx + s_ * lz, y, z - s_ * lx + c * lz, 2.2 * k, 6 * k, 2.2 * k, cor, flags=COLIDE)
        m.g('esf', x, y + 4.5 * k, z, 9 * k, 7 * k, 14 * k, cor, r=yaw)
        for j in range(8):
            d = (7 + j * 1.6) * k; h = (8 + j * 2.2) * k
            m.g('esf', x + s_ * d, y + h, z + c * d, 2.6 * k, 2.6 * k, 2.6 * k, cor)
        m.g('esf', x + s_ * 20 * k, y + 26 * k, z + c * 20 * k, 3.6 * k, 2.6 * k, 4.6 * k, cor, r=yaw)
        for j in range(6):
            d = -(7 + j * 2) * k
            m.g('esf', x + s_ * d, y + (5 - j * 0.6) * k, z + c * d, (2.4 - j * 0.3) * k, (2.4 - j * 0.3) * k, 3 * k, cor)
    def trex(x, z, y, yaw, k=1.0, cor='7a5a3a'):
        c, s_ = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
        for lx in (-1.6, 1.6): m.g('cil', x + c * lx, y, z - s_ * lx, 1.8 * k, 5 * k, 1.8 * k, cor)
        m.g('esf', x, y + 5 * k, z, 5 * k, 5 * k, 8 * k, cor, r=yaw)
        m.g('esf', x + s_ * 4.5 * k, y + 9 * k, z + c * 4.5 * k, 3.6 * k, 4 * k, 5.6 * k, cor, r=yaw)
        m.g('caixa', x + s_ * 7 * k, y + 10 * k, z + c * 7 * k, 3 * k, 2.4 * k, 4 * k, cor, r=yaw)
        for lx in (-1.2, 1.2): m.g('esf', x + s_ * 7.5 * k + c * lx * k, y + 11.6 * k, z + c * 7.5 * k - s_ * lx * k, 0.6 * k, 0.6 * k, 0.6 * k, 'ffd23f')
        for j in range(5):
            d = -(5 + j * 2) * k
            m.g('esf', x + s_ * d, y + (5.5 - j * 0.9) * k, z + c * d, (2.6 - j * 0.4) * k, (2.6 - j * 0.4) * k, 3 * k, cor)
    m.espalhar(5, 22, limites(m, 90), lambda x, z, y: pescocudo(x, z, y, rng.uniform(0, 360), rng.uniform(0.9, 1.3), rng.choice(['6f8a4a', '5f7a8a', '8a7a4a'])), folga=10)
    m.espalhar(4, 12, limites(m, 60), lambda x, z, y: trex(x, z, y, rng.uniform(0, 360), rng.uniform(1.0, 1.4)), folga=8)
    m.espalhar(120, 3, limites(m, 60), lambda x, z, y: palmeira(m, x, z, y, rng.uniform(0.9, 1.5)), folga=2)
    m.espalhar(160, 2, limites(m, 50), lambda x, z, y: m.g('cone', x, y, z, rng.uniform(2, 4), rng.uniform(1.5, 3), rng.uniform(2, 4), rng.choice(['3f8a2e', '2e7a3a', '4f9a3a'])), folga=1)
    m.espalhar(12, 3, limites(m, 30), lambda x, z, y: [m.g('esf', x + dx, y - 0.3, z + dz, 1.4, 1.9, 1.4, 'f2ead8') for dx, dz in ((0, 0), (1.4, 0.5), (0.6, -1.2))], folga=2, longe=20)
    m.espalhar(30, 5, limites(m, 60), lambda x, z, y: rocha(m, x, z, y, rng.uniform(0.8, 1.6), '6a6258'), folga=2)
    # portão grande de madeira na partida
    q = P.ponto(int(0.04 * P.N)); k = int(0.04 * P.N)
    arco_gigante(m, q[0], q[2], q[1] - 0.3, P.W[k] * 2 + 10, 14, P.yaw[k], '7a5230', esp=3)
    for lado in (-1, 1):
        x, z = pos_lado(P, k, lado * (P.W[k] + 5))
        m.g('esf', x, q[1] + 14, z, 1.6, 2.6, 1.6, 'ff8a1f', flags=BRILHA)
    ao_longo(m, 22, 3, lambda x, z, y, i, l: (m.g('cil', x, y, z, 0.5, 2.5, 0.5, '6b4a2b'), m.g('esf', x, y + 2.6, z, 0.9, 1.4, 0.9, 'ff9a2a', flags=BRILHA)))
    m.corrida(rampas=((0.33, 9), (0.71, 8)))
    return m

# ================================================================== 4. Mónaco (porto e cidade)
def monaco():
    rng = random.Random(4)
    pts = [(0, 4, -70, 7.5), (80, 4, -74, 7.5), (150, 5, -54, 7), (190, 8, 0, 7), (180, 13, 60, 6.5), (130, 18, 100, 6.5), (60, 20, 112, 6.5),
           (10, 21, 96, 6.5), (-20, 18, 60, 6.5), (-50, 15, 92, 6.5), (-100, 13, 128, 7), (-160, 10, 110, 7), (-200, 7, 50, 7.5),
           (-206, 4, -14, 8), (-176, 2, -64, 8), (-110, 2, -88, 8), (-50, 3, -82, 7.5)]
    P = Pista(pts)
    m = Mapa('ITM_Monaco', 'monaco', P, 4)
    m.extra = dict(ceu='dia', camadas=['relva', 'calcada_cinza', 'betao', 'areia'], muro='barreira', sol='fff2d8', solInt=2.6, solAlt=58, solRumo=-60,
                   ceuTopo='3a8fe8', ceuChao='dff0fa', nevoeiroCor='cfe4f2', nevIni=300, nevFim=1200, agua=0)
    def base(X, Z): return np.clip((Z + 110) / 3, -6, 2) + np.clip((Z - 20) * 0.4, 0, 60) + 3 * ruido2(X, Z, 150, 4)
    Terreno(m, base)
    m.add('mar', (0, -0.4, -260), 0, (900, 1, 300))
    def iate(x, z, yaw, k=1.0):
        m.g('esf', x, -1.2, z, 6 * k, 3 * k, 22 * k, 'f8f8f8', r=yaw)
        m.g('caixa', x, 0.8, z - 1, 4 * k, 2.2 * k, 9 * k, 'e8eef4', r=yaw)
        m.g('caixa', x, 3.0, z - 1.5, 3 * k, 1.6 * k, 5 * k, '20304a', r=yaw)
    for i in range(18): iate(rng.uniform(-200, 220), rng.uniform(-170, -120), rng.choice([0, 180, 10, -10]), rng.uniform(0.8, 1.4))
    cores = ['f2d9b0', 'f0c0a0', 'e8b8b8', 'f4e8c8', 'd8b890', 'f6dcc0']
    def edificio(x, z, y):
        larg, fundo, alt = rng.uniform(12, 22), rng.uniform(10, 18), rng.uniform(12, 36)
        predio(m, x, z, y, larg, alt, fundo, rng.choice(cores), yaw=rng.choice([0, 90]), janelas='5a7aa0')
        m.g('caixa', x, y + alt, z, larg + 1, 1.5, fundo + 1, 'c8643a')
    m.espalhar(70, 13, (-260, -60, 260, 260), edificio, folga=6)
    m.espalhar(60, 2, limites(m, 30), lambda x, z, y: palmeira(m, x, z, y, rng.uniform(0.9, 1.3)), folga=1.5, longe=14)
    # casino com cúpula
    q = (40, 0, 125); y = m.chao(40, 125)
    m.g('caixa', 40, y - 1, 125, 50, 18, 28, 'f4ead0', flags=COLIDE)
    m.g('esf', 40, y + 14, 125, 18, 18, 18, '5f8a7a')
    for x in (20, 60): m.g('cil', x, y + 16, 112, 4, 10, 4, 'f4ead0')
    # túnel (cobertura por cima de um troço)
    for i in range(int(0.47 * P.N), int(0.55 * P.N), 3):
        q = P.ponto(i); w = P.W[i]
        m.g('caixa', q[0], q[1] + 7, q[2], w * 2 + 6, 3, 6.5, 'd8d0c0', r=P.yaw[i])
        for lado in (-1, 1):
            x, z = pos_lado(P, i, lado * (w + 2.6))
            m.g('caixa', x, q[1] - 1, z, 1.2, 8, 6.5, 'd8d0c0', r=P.yaw[i])
        m.g('caixa', q[0], q[1] + 6.8, q[2], 2, 0.2, 1, 'fff4c0', r=P.yaw[i], flags=BRILHA)
    # bancadas e bandeiras ao longo da reta da meta
    for i in range(int(0.93 * P.N), P.N, 8):
        for lado in (-1, 1):
            x, z = pos_lado(P, i, lado * (P.W[i] + 6))
            if m.livre(x, z, 3, folga=-P.W[i] + 1):
                m.g('caixa', x, m.chao(x, z), z, 10, 5, 4, 'e8e8e8', r=P.yaw[i] + 90)
    ao_longo(m, 14, 2.5, lambda x, z, y, i, l: (m.g('cil', x, y, z, 0.2, 6, 0.2, '808080'), m.g('caixa', x, y + 4.6, z, 0.1, 1.4, 2.2, ['e63946', 'ffffff'][i % 2], r=P.yaw[i])))
    m.corrida(rampas=((0.2, 8),), candeeiros=20)
    return m


# ================================================================== 5. Galactic War (base espacial)
def galactico():
    rng = random.Random(5)
    pts = laco(rng, n=22, R=175, aspeto=1.15, amps=((2, 0.22), (3, 0.18), (4, 0.12), (6, 0.08)), y_amp=(18, 8), y_base=10, w=(5.5, 9.5))
    P = Pista(pts)
    m = Mapa('ITM_Galactico', 'galactico', P, 5)
    m.extra = dict(ceu='espaco', camadas=['rocha_vulcanica', 'metal_chao', 'metal_chao', 'gelo'], muro='muro_neon', estrada='metal_chao', estradaCor='b8c0d8',
                   sol='c8b8ff', solInt=1.4, solAlt=35, solRumo=60, ambiente='3a3060', nevoeiroCor='120a28', nevIni=200, nevFim=900,
                   ceuTopo='05040f', ceuChao='1a0f30', ceuExposicao=0.35)
    def base(X, Z): return -10 + 14 * ruido2(X, Z, 180, 11) - 25 * np.exp(-((X + 60) ** 2 + (Z - 20) ** 2) / 3000)
    Terreno(m, base, sem_aterro=((0.18, 0.3), (0.6, 0.68)))
    # planetas e luas no céu
    for x, y, z, r, c in ((-600, 260, 700, 260, '6a3cff'), (700, 180, -500, 160, 'ff8a3c'), (200, 400, 900, 90, '3cd2ff'), (-300, 330, -800, 70, 'e0e0f0')):
        m.g('esf', x, y, z, r, r, r, c, flags=BRILHA)
    m.g('cil', -600, 380, 700, 520, 6, 520, 'c8a0ff', flags=BRILHA)
    # estrelas
    for k in range(260):
        a, e = rng.uniform(0, 6.28), rng.uniform(0.15, 1.3)
        d = 1400
        m.g('esf', math.cos(a) * math.cos(e) * d, math.sin(e) * d * 0.7 + 80, math.sin(a) * math.cos(e) * d, 5, 5, 5, 'ffffff', flags=BRILHA)
    # naves estacionadas e a voar
    def nave(x, z, y, yaw, k=1.0, cor='c8ccd8', luz='3cf0ff'):
        m.g('esf', x, y, z, 5 * k, 3 * k, 18 * k, cor, r=yaw, flags=METAL)
        c, s_ = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
        for l in (-1, 1): m.g('caixa', x + c * l * 7 * k, y + 0.8 * k, z - s_ * l * 7 * k, 12 * k, 0.6 * k, 7 * k, cor, r=yaw, flags=METAL)
        m.g('esf', x + s_ * 4 * k, y + 1.8 * k, z + c * 4 * k, 2.6 * k, 1.6 * k, 4 * k, luz, r=yaw, flags=BRILHA)
        m.g('cil', x - s_ * 9 * k, y + 0.5 * k, z - c * 9 * k, 2.4 * k, 2 * k, 2.4 * k, 'ff6a2a', flags=BRILHA)
    m.espalhar(10, 14, limites(m, 60), lambda x, z, y: nave(x, z, y + 0.5, rng.uniform(0, 360), rng.uniform(0.8, 1.2)), folga=6)
    for k in range(12): nave(rng.uniform(-300, 300), rng.uniform(-300, 300), rng.uniform(60, 140), rng.uniform(0, 360), rng.uniform(1, 2), luz=rng.choice(['3cf0ff', 'ff3cd2']))
    # torres de comunicações, cúpulas, asteroides a flutuar e tubos de néon
    def torre(x, z, y):
        m.g('cil', x, y, z, 3, 26, 3, '8a8fa0', flags=METAL | COLIDE)
        m.g('esf', x, y + 26, z, 6, 6, 6, 'ff3cd2', flags=BRILHA)
        m.g('cil', x, y + 12, z, 9, 0.6, 9, '3cf0ff', flags=BRILHA)
    m.espalhar(8, 6, limites(m, 40), torre, folga=6)
    m.espalhar(10, 14, limites(m, 60), lambda x, z, y: (m.g('esf', x, y - 6, z, 24, 18, 24, '8a92a8', flags=METAL | COLIDE), m.g('cil', x, y, z, 26, 1.2, 26, '3cf0ff', flags=BRILHA)), folga=6)
    for k in range(40):
        x, z = rng.uniform(-260, 260), rng.uniform(-260, 260)
        rocha(m, x, z, rng.uniform(30, 90), rng.uniform(1.5, 4), '5a5660')
    m.espalhar(30, 5, limites(m, 60), lambda x, z, y: rocha(m, x, z, y, rng.uniform(1, 2.2), '4a4650'), folga=2)
    ao_longo(m, 9, 2.0, lambda x, z, y, i, l: m.g('cil', x, y, z, 0.5, 2.2, 0.5, ['3cf0ff', 'ff3cd2'][l > 0], flags=BRILHA))
    m.add('g_luz', (0, 40, 0), 0, (260, 1.0, 1), 0x9a6cff)
    m.corrida(rampas=((0.42, 9), (0.86, 8)), dirigivel=False)
    return m

# ================================================================== 6. Submerso (fundo do mar)
def submerso():
    rng = random.Random(6)
    pts = laco(rng, n=22, R=165, aspeto=1.2, amps=((2, 0.22), (3, 0.18), (4, 0.12), (6, 0.08)), y_amp=(12, 6), y_base=0, w=(5.5, 9.5))
    P = Pista(pts)
    m = Mapa('ITM_Submerso', 'submerso', P, 6)
    m.extra = dict(ceu='mar', camadas=['areia_fundo', 'areia', 'areia_fundo', 'rocha_vulcanica'], muro='barreira', muroCor='7fd0e0', estradaCor='9ab8c8',
                   sol='9fe0ff', solInt=1.6, solAlt=70, ambiente='2a5a7a', nevoeiroCor='12507a', nevIni=40, nevFim=330,
                   ceuTopo='1a7ab8', ceuChao='06263f', ceuExposicao=0.8)
    def base(X, Z): return -2 + 10 * ruido2(X, Z, 160, 21) + 18 * np.clip((np.hypot(X, Z) - 300) / 120, 0, 1)
    Terreno(m, base)
    cores_coral = ['ff6a8a', 'ff9a3c', 'c86aff', 'ffd23f', '3cd2c8', 'ff4a4a']
    def coral(x, z, y):
        c = rng.choice(cores_coral); k = rng.uniform(0.7, 1.6)
        for j in range(rng.randint(3, 6)):
            dx, dz = rng.uniform(-1.6, 1.6) * k, rng.uniform(-1.6, 1.6) * k
            h = rng.uniform(1.5, 4) * k
            m.g('cil', x + dx, y - 0.3, z + dz, 0.6 * k, h, 0.6 * k, c)
            m.g('esf', x + dx, y + h - 0.6, z + dz, 1.4 * k, 1.4 * k, 1.4 * k, c)
    def alga(x, z, y):
        h = rng.uniform(4, 12)
        for j in range(int(h / 1.5)):
            m.g('esf', x + math.sin(j * 0.9) * 0.4, y + j * 1.5, z, 0.8, 2.0, 0.5, rng.choice(['2e8a3a', '3a9a4a', '4aa84a']))
    m.espalhar(120, 3, limites(m, 60), coral, folga=1.5)
    m.espalhar(160, 1.5, limites(m, 60), alga, folga=1)
    m.espalhar(30, 5, limites(m, 60), lambda x, z, y: rocha(m, x, z, y, rng.uniform(1, 2.5), '5a6a70'), folga=2)
    # navio afundado, baú do tesouro, conchas
    x, z = 140, 120
    y = m.chao(x, z)
    m.g('esf', x, y - 4, z, 16, 12, 60, '6a4a2a', r=30, flags=COLIDE)
    m.g('caixa', x, y + 2, z, 12, 2, 46, '7a5a3a', r=30)
    m.g('cil', x, y + 2, z, 1.4, 22, 1.4, '5a3a1a')
    m.g('caixa', x + 2, y + 14, z, 0.2, 10, 8, 'd8d0c0', r=30)
    m.espalhar(6, 2, limites(m, 30), lambda x, z, y: (m.g('caixa', x, y, z, 2.4, 1.4, 1.6, '7a4a1a'), m.g('esf', x, y + 1.2, z, 2.2, 1.2, 1.4, 'ffd23f', flags=BRILHA)), folga=2, longe=20)
    # cardumes de peixes e bolhas a subir
    for k in range(30):
        cx, cy, cz = rng.uniform(-250, 250), rng.uniform(8, 40), rng.uniform(-250, 250)
        c = rng.choice(['ffd23f', 'ff7a3c', '3cd2ff', 'ffffff'])
        for j in range(8):
            m.g('esf', cx + rng.uniform(-6, 6), cy + rng.uniform(-3, 3), cz + rng.uniform(-6, 6), 1.2, 0.8, 2.2, c, r=rng.uniform(0, 60))
    m.espalhar(25, 2, limites(m, 40), lambda x, z, y: [m.g('esf', x + math.sin(j) * 0.3, y + 1 + j * 2.6, z, 0.6 + j * 0.05, 0.6 + j * 0.05, 0.6 + j * 0.05, 'd8f4ff', flags=BRILHA) for j in range(10)], folga=1.5)
    # medusas a brilhar
    for k in range(20):
        x, y, z = rng.uniform(-220, 220), rng.uniform(10, 30), rng.uniform(-220, 220)
        m.g('esf', x, y, z, 3, 2, 3, 'ff8ad8', flags=BRILHA)
        for j in range(4): m.g('cil', x + math.cos(j * 1.57) * 0.8, y - 3, z + math.sin(j * 1.57) * 0.8, 0.2, 3, 0.2, 'ffb0e8', flags=BRILHA)
    m.add('g_luz', (0, 60, 0), 0, (300, 1.0, 1), 0x7fd0ff)
    m.corrida(rampas=((0.5, 9),), dirigivel=False)
    return m

# ================================================================== 7. Natal na neve
def natal():
    rng = random.Random(7)
    pts = laco(rng, n=22, R=170, aspeto=1.15, amps=((2, 0.22), (3, 0.18), (4, 0.12), (6, 0.08)), y_amp=(11, 5), y_base=6, w=(5.5, 9.5))
    P = Pista(pts)
    m = Mapa('ITM_Natal', 'natal', P, 7)
    m.extra = dict(ceu='neve', camadas=['neve', 'gelo', 'neve', 'terra'], muro='muro_doce', estradaCor='c8ccd8',
                   sol='ffd8b0', solInt=1.8, solAlt=18, solRumo=-70, ambiente='8a90b8', nevoeiroCor='c8d0e8', nevIni=120, nevFim=700,
                   ceuTopo='5a6aa8', ceuChao='f0d8e0', ceuExposicao=1.0)
    def base(X, Z): return 4 + 12 * ruido2(X, Z, 230, 7) + 40 * np.clip((np.hypot(X, Z) - 260) / 140, 0, 1)
    Terreno(m, base, camadas_fn=camadas_por(m, lambda ter, k: C4(np.ones_like(k), (k < 6) * 0.6, (k < 2) * 1.0, 0 * k)))
    m.espalhar(260, 3, limites(m, 100), lambda x, z, y: pinheiro(m, x, z, y, rng.uniform(0.8, 1.5), neve=True), folga=1.5)
    # aldeia: casinhas com telhado de neve e luzes
    def casa(x, z, y):
        yaw = rng.choice([0, 90, 30, -30]); larg, fundo, alt = rng.uniform(8, 12), rng.uniform(7, 10), rng.uniform(5, 7)
        m.g('caixa', x, y - 3, z, larg, alt + 3, fundo, rng.choice(['b8463a', '7a4a2a', 'e8d8b8', '3a6a8a']), r=yaw, flags=COLIDE)
        m.g('pir', x, y + alt, z, larg * 1.25, 4, fundo * 1.25, 'f6f8fc', r=yaw)
        m.g('caixa', x, y + 1, z + fundo / 2 + 0.1, 2, 2.4, 0.2, 'ffe08a', r=yaw, flags=BRILHA)
        luzinhas(m, [(x + (j - 5) * larg / 10, y + alt + 0.2, z + fundo / 2 + 0.6) for j in range(11)])
    m.espalhar(28, 9, limites(m, 70), casa, folga=5)
    # árvore de Natal gigante com estrela, presentes, bonecos de neve, bastões de doce
    q = P.P.mean(0); y = m.chao(q[0], q[2])
    pinheiro(m, q[0], q[2], y, 4.2, neve=False, cor='1f5a2a')
    m.g('esf', q[0], y + 34, q[2], 4, 4, 4, 'ffd23f', flags=BRILHA)
    luzinhas(m, [(q[0] + math.cos(a) * (14 - a * 0.45), y + 6 + a * 1.2, q[2] + math.sin(a) * (14 - a * 0.45)) for a in np.arange(0, 22, 0.35)], k=0.9)
    m.add('g_luz', (q[0], y + 20, q[2]), 0, (90, 2.5, 1), 0xffd8a0)
    def presente(x, z, y):
        k = rng.uniform(1, 2.4)
        c = rng.choice(['e63946', '2f6bea', '3bb84a', 'ffd23f', 'c86aff'])
        m.g('caixa', x, y, z, 2 * k, 1.8 * k, 2 * k, c, r=rng.uniform(0, 90))
        m.g('caixa', x, y, z, 2.06 * k, 1.84 * k, 0.4 * k, 'ffffff', r=rng.uniform(0, 0))
    m.espalhar(40, 3, limites(m, 30), presente, folga=1.5, longe=24)
    def boneco(x, z, y):
        m.g('esf', x, y - 0.4, z, 3.2, 3, 3.2, 'ffffff'); m.g('esf', x, y + 2.2, z, 2.4, 2.2, 2.4, 'ffffff'); m.g('esf', x, y + 4, z, 1.7, 1.6, 1.7, 'ffffff')
        m.g('cone', x, y + 4.6, z + 0.8, 0.3, 1.0, 0.3, 'ff8a1f', r=0)
        m.g('cil', x, y + 5.4, z, 1.4, 1.2, 1.4, '202020'); m.g('cil', x, y + 5.3, z, 2.2, 0.15, 2.2, '202020')
    m.espalhar(14, 2.5, limites(m, 30), boneco, folga=2, longe=26)
    ao_longo(m, 16, 2.4, lambda x, z, y, i, l: [m.g('cil', x, y + j * 0.6, z, 0.5, 0.6, 0.5, ['e63946', 'ffffff'][j % 2]) for j in range(6)])
    m.corrida(rampas=((0.3, 8), (0.66, 9)), candeeiros=0)
    return m

# ================================================================== 8. Canyon
def canyon():
    rng = random.Random(8)
    pts = laco(rng, n=22, R=180, aspeto=1.3, amps=((2, 0.22), (3, 0.18), (4, 0.12), (6, 0.08)), y_amp=(14, 8), y_base=4, w=(5.5, 9.5))
    P = Pista(pts)
    m = Mapa('ITM_Canyon', 'canyon', P, 8)
    m.extra = dict(ceu='deserto', camadas=['rocha_vermelha', 'areia_deserto', 'terra', 'areia_deserto'], muro='madeira', estrada='terra', estradaCor='e8c8a0',
                   sol='ffe0b8', solInt=2.8, solAlt=45, solRumo=40, nevoeiroCor='f0c8a0', nevIni=250, nevFim=1100, ceuTopo='4a8ad8', ceuChao='f8d8a8')
    def base(X, Z):
        r = ruido2(X, Z, 200, 13)
        return -14 + 8 * r + 20 * np.clip(np.abs(r) * 3 - 0.5, 0, 1)
    Terreno(m, base, sem_aterro=((0.4, 0.47),))
    def mesa(x, z, y):
        larg = rng.uniform(16, 40); alt = rng.uniform(20, 60)
        for k in range(3):
            m.g('cil', x, y - 4 + k * alt / 3, z, larg * (1 - k * 0.12), alt / 3 + 1, larg * (1 - k * 0.12) * rng.uniform(0.8, 1.2),
                rng.choice(['b8603a', 'c8703a', 'a8502a']), flags=COLIDE)
        m.g('cil', x, y - 4 + alt, z, larg * 0.7, 1.2, larg * 0.7, 'd8905a')
    m.espalhar(30, 22, limites(m, 100), mesa, folga=6)
    def cato(x, z, y):
        k = rng.uniform(0.8, 1.5)
        m.g('cil', x, y, z, 0.9 * k, 5 * k, 0.9 * k, '3a7a3a')
        for l in (-1, 1):
            if rng.random() < 0.8:
                m.g('caixa', x + l * 0.8 * k, y + 2 * k, z, 1.2 * k, 0.6 * k, 0.6 * k, '3a7a3a')
                m.g('cil', x + l * 1.3 * k, y + 2 * k, z, 0.6 * k, 2 * k, 0.6 * k, '3a7a3a')
    m.espalhar(120, 2, limites(m, 60), cato, folga=1.5)
    m.espalhar(50, 5, limites(m, 60), lambda x, z, y: rocha(m, x, z, y, rng.uniform(1, 2.5), 'a85a3a'), folga=2)
    # arco de pedra natural por cima da pista
    k = int(0.7 * P.N); q = P.ponto(k)
    arco_gigante(m, q[0], q[2], q[1] - 2, P.W[k] * 2 + 14, 16, P.yaw[k], 'b8603a', esp=6)
    ao_longo(m, 30, 3, lambda x, z, y, i, l: (m.g('cil', x, y, z, 1.6, 1.4, 1.6, '7a4a2a'), m.g('cil', x, y + 1.4, z, 1.7, 0.1, 1.7, '3a3a3a')))
    m.corrida(rampas=((0.12, 9), (0.58, 9)))
    return m

# ================================================================== 9. Pântano
def pantano():
    rng = random.Random(9)
    pts = laco(rng, n=22, R=160, aspeto=1.1, amps=((2, 0.22), (3, 0.18), (4, 0.12), (6, 0.08)), y_amp=(1.2, 0.6), y_base=2.2, w=(5.5, 9.5))
    P = Pista(pts)
    m = Mapa('ITM_Pantano', 'pantano', P, 9)
    m.extra = dict(ceu='nublado', camadas=['relva_escura', 'lama', 'lama', 'relva'], muro='madeira', estrada='madeira', estradaCor='c8b8a0',
                   sol='d8e0b8', solInt=1.3, solAlt=30, ambiente='4a5a40', nevoeiroCor='6a7a5a', nevIni=50, nevFim=380,
                   ceuTopo='5a6a5a', ceuChao='9aa88a', ceuExposicao=0.7, agua=0)
    def base(X, Z): return -1.2 + 2.4 * ruido2(X, Z, 90, 17)
    Terreno(m, base, sem_aterro=((0.1, 0.22), (0.5, 0.6), (0.8, 0.88)), rampa=12)
    c = P.P.mean(0)
    m.add('mar', (c[0], 0.0, c[2]), 0, (900, 1, 900))
    def arvore_morta(x, z, y):
        k = rng.uniform(0.8, 1.6)
        m.g('cil', x, y - 1, z, 1.2 * k, 9 * k, 1.2 * k, '3a2e22')
        for j in range(3):
            a = rng.uniform(0, 360)
            m.g('caixa', x + math.cos(math.radians(a)) * 1.6 * k, y + (5 + j * 1.4) * k, z + math.sin(math.radians(a)) * 1.6 * k, 4 * k, 0.5 * k, 0.5 * k, '3a2e22', r=a)
        m.g('esf', x, y + 9 * k, z, 4 * k, 2 * k, 4 * k, '4a5a2a')
    m.espalhar(110, 3, limites(m, 60), arvore_morta, folga=1.5)
    m.espalhar(200, 1.5, limites(m, 60), lambda x, z, y: m.g('cil', x, 0.05, z, rng.uniform(1.2, 2.4), 0.1, rng.uniform(1.2, 2.4), '3a8a3a') if y < 0.2 else None, folga=0.5)
    m.espalhar(60, 1, limites(m, 40), lambda x, z, y: m.g('cil', x, y - 0.5, z, 0.25, rng.uniform(2, 4), 0.25, '6a7a3a'), folga=0.5)
    for k in range(120):
        x, z = rng.uniform(-260, 260), rng.uniform(-260, 260)
        m.g('esf', x, rng.uniform(1.5, 6), z, 0.35, 0.35, 0.35, 'e8ff6a', flags=BRILHA)
    # cabana de madeira sobre estacas e um barco velho
    x, z = c[0] + 40, c[2] - 20
    for dx in (-4, 4):
        for dz in (-3, 3): m.g('cil', x + dx, -2, z + dz, 0.6, 4, 0.6, '4a3a2a')
    m.g('caixa', x, 2, z, 10, 5, 8, '6a4a2a', tex='madeira', flags=COLIDE)
    m.g('pir', x, 7, z, 12, 3, 10, '4a3a2a')
    m.g('esf', c[0] - 50, -0.6, c[2] + 30, 3, 2, 9, '5a3a1a', r=20)
    m.add('g_luz', (c[0], 15, c[2]), 0, (200, 0.8, 1), 0xb0ff80)
    m.corrida(rampas=((0.36, 8),))
    return m

# ================================================================== 10. Ilha vulcânica
def vulcao():
    rng = random.Random(10)
    pts = laco(rng, n=22, R=175, aspeto=1.1, amps=((2, 0.22), (3, 0.18), (4, 0.12), (6, 0.08)), y_amp=(11, 5), y_base=19, w=(5.5, 9.5))
    P = Pista(pts)
    m = Mapa('ITM_Vulcao', 'vulcao', P, 10)
    m.extra = dict(ceu='tarde', camadas=['rocha_vulcanica', 'relva_escura', 'rocha_vulcanica', 'areia'], muro='barreira', muroCor='ffb080',
                   sol='ffb070', solInt=2.2, solAlt=25, solRumo=80, ambiente='6a4a4a', nevoeiroCor='d88060', nevIni=200, nevFim=900,
                   ceuTopo='c8603a', ceuChao='ffc890', ceuExposicao=1.1, agua=0)
    def base(X, Z):
        r = np.hypot(X, Z)
        ilha = np.clip(1 - (r - 230) / 90, 0, 1)
        return -8 + (14 + 8 * ruido2(X, Z, 150, 19)) * ilha + 90 * np.exp(-(r / 70) ** 2)
    def cam(ter, k):
        r = np.hypot(ter.X, ter.Z)
        praia = np.clip((r - 230) / 30, 0, 1)
        return C4(np.clip(1 - praia, 0, 1) * (ter.H > 30), (1 - praia) * (ter.H <= 30), (k < 2) * 1.0, praia + 0.05)
    Terreno(m, base, camadas_fn=camadas_por(m, cam), margem=200)
    m.add('mar', (0, 0, 0), 0, (1400, 1, 1400))
    # cratera com lava e fumo, rios de lava a descer
    m.g('cone', 0, 72, 0, 60, 30, 60, '2a2628')
    m.g('cil', 0, 98, 0, 30, 1.5, 30, 'ff5a10', flags=BRILHA)
    for k in range(6): m.g('esf', rng.uniform(-10, 10), 110 + k * 16, rng.uniform(-10, 10), 30 + k * 8, 20, 30 + k * 8, '6a6266')
    for a in (20, 140, 250):
        for j in range(14):
            r = 18 + j * 6
            x, z = math.cos(math.radians(a + j * 2)) * r, math.sin(math.radians(a + j * 2)) * r
            if not m.livre(x, z, 3, folga=0): continue
            m.g('caixa', x, m.chao(x, z) - 0.2, z, 5, 0.5, 7, 'ff6a1a', r=-a - j * 2 + 90, flags=BRILHA)
    m.add('g_luz', (0, 110, 0), 0, (260, 3, 1), 0xff7030)
    m.espalhar(120, 3, (-300, -300, 300, 300), lambda x, z, y: palmeira(m, x, z, y, rng.uniform(0.9, 1.4)) if 0.5 < y < 22 else None, folga=1.5)
    m.espalhar(60, 5, limites(m, 80), lambda x, z, y: rocha(m, x, z, y, rng.uniform(1, 2.6), '2e2a2c'), folga=2)
    # cabanas de praia e totens
    m.espalhar(10, 6, (-320, -320, 320, 320), lambda x, z, y: (m.g('caixa', x, y - 1, z, 6, 4, 6, 'c8a06a', flags=COLIDE), m.g('pir', x, y + 3, z, 8, 3, 8, 'd8c070')) if 0.3 < y < 6 else None, folga=3)
    ao_longo(m, 20, 2.5, lambda x, z, y, i, l: (m.g('cil', x, y, z, 0.4, 2.4, 0.4, '6b4a2b'), m.g('cone', x, y + 2.4, z, 0.9, 1.2, 0.9, 'ff8a2a', flags=BRILHA)))
    m.corrida(rampas=((0.25, 9), (0.75, 9)))
    return m

# ================================================================== 11. Aeroporto
def aeroporto():
    rng = random.Random(11)
    pts = [(0, 0, -60, 12), (120, 0, -60, 12), (240, 0, -60, 12), (300, 1, -30, 9), (310, 3, 30, 8), (270, 6, 80, 7.5), (200, 9, 100, 7.5), (140, 10, 70, 7),
           (90, 9, 110, 7), (20, 6, 130, 7.5), (-60, 4, 110, 7.5), (-110, 3, 60, 8), (-150, 2, 10, 8), (-130, 1, -50, 9), (-70, 0, -64, 11)]
    P = Pista(pts)
    m = Mapa('ITM_Aeroporto', 'aeroporto', P, 11)
    m.extra = dict(ceu='dia', camadas=['relva', 'betao', 'betao', 'terra'], muro='barreira', estradaCor='a0a4a8',
                   sol='fff8e8', solInt=2.6, solAlt=50, nevoeiroCor='d0e4f4', nevIni=300, nevFim=1300, ceuTopo='3a8ae0', ceuChao='e8f2fa')
    def base(X, Z): return np.where(Z < -20, 0, 1 + 4 * ruido2(X, Z, 200, 23) * np.clip((Z + 20) / 60, 0, 1))
    Terreno(m, base, sem_aterro=((0.5, 0.58),))
    # pista de aterragem (faixas brancas) e caminhos de rolagem
    m.g('caixa', 120, -0.25, -60, 560, 0.3, 60, '4a4c50')
    for x in range(-140, 400, 30): m.g('caixa', x, 0.03, -60, 14, 0.06, 1.2, 'ffffff')
    for x in (-150, 390):
        for dz in range(-24, 25, 4): m.g('caixa', x, 0.03, -60 + dz, 10, 0.06, 1.6, 'ffffff')
    # terminal de vidro, torre de controlo, hangares
    m.g('caixa', 120, -0.5, -150, 200, 16, 34, '5a7a9a', flags=COLIDE | METAL)
    for k in range(4): m.g('caixa', 120, 1 + k * 3.6, -132.8, 196, 0.5, 0.2, 'e8f4ff', flags=BRILHA)
    m.g('caixa', 120, 15.5, -150, 204, 1.5, 38, 'd8dce0')
    m.g('cil', 260, 0, -140, 8, 42, 8, 'd8dce0', flags=COLIDE)
    m.g('cil', 260, 42, -140, 18, 7, 18, '3a5a7a', flags=METAL)
    m.g('cil', 260, 49, -140, 20, 1, 20, 'd8dce0')
    for x in (-60, -10):
        m.g('caixa', x, -0.5, -140, 40, 14, 44, 'b8bcc0', flags=COLIDE)
        m.g('cilh', x, 10, -140, 40, 10, 44, 'a8acb0')
    # aviões estacionados
    def aviao(x, z, y, yaw, k=1.0, cor='ffffff', cauda='2f6bea'):
        m.g('cilh', x, y + 2, z, 5 * k, 5 * k, 38 * k, cor, r=yaw)
        m.g('esf', x + math.sin(math.radians(yaw)) * 19 * k, y + 2, z + math.cos(math.radians(yaw)) * 19 * k, 5 * k, 5 * k, 6 * k, cor, r=yaw)
        m.g('caixa', x, y + 3, z, 40 * k, 0.8 * k, 8 * k, cor, r=yaw)
        m.g('caixa', x - math.sin(math.radians(yaw)) * 16 * k, y + 5, z - math.cos(math.radians(yaw)) * 16 * k, 0.8 * k, 8 * k, 6 * k, cauda, r=yaw)
        m.g('caixa', x - math.sin(math.radians(yaw)) * 16 * k, y + 5.5, z - math.cos(math.radians(yaw)) * 16 * k, 14 * k, 0.6 * k, 4 * k, cor, r=yaw)
        for l in (-1, 1):
            c, s_ = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
            m.g('cilh', x + c * l * 9 * k, y + 1.2, z - s_ * l * 9 * k, 2.4 * k, 2.4 * k, 5 * k, 'b8bcc0', r=yaw)
        m.g('caixa', x, y - 1, z, 6 * k, 3, 34 * k, cor, r=yaw, flags=COLIDE)
    for i, x in enumerate((30, 80, 130, 180, 230)):
        aviao(x, -112, 0, 0, 0.9, cauda=rng.choice(['2f6bea', 'e63946', 'ffd23f', '2b2f8f']))
    aviao(-120, -10, 0, 70, 1.2, cauda='2b2f8f')
    m.espalhar(4, 24, (-250, 60, 380, 200), lambda x, z, y: aviao(x, z, y, rng.uniform(0, 360), 1.0), folga=6)
    m.espalhar(40, 1, limites(m, 10), lambda x, z, y: m.g('cone', x, y, z, 0.7, 1.2, 0.7, 'ff6a1a'), folga=0.4, longe=6)
    m.espalhar(40, 3, (-300, 20, 400, 300), lambda x, z, y: arvore_redonda(m, x, z, y, rng.uniform(0.8, 1.2)), folga=2)
    m.g('cil', 340, 0, -100, 0.4, 8, 0.4, 'b8bcc0'); m.g('cone', 340, 8, -100, 1.2, 4, 1.2, 'ff6a1a')
    ao_longo(m, 10, 1.5, lambda x, z, y, i, l: m.g('esf', x, y, z, 0.5, 0.5, 0.5, ['3c8aff', 'ffd23f'][l > 0], flags=BRILHA), desde=0.0, ate=0.25)
    m.corrida(rampas=((0.05, 14), (0.55, 8)), candeeiros=24)
    return m

# ================================================================== 12. Fábrica de brinquedos
def fabrica():
    rng = random.Random(12)
    pts = laco(rng, n=22, R=165, aspeto=1.25, amps=((2, 0.22), (3, 0.18), (4, 0.12), (6, 0.08)), y_amp=(10, 6), y_base=3, w=(5.5, 9.5))
    P = Pista(pts)
    m = Mapa('ITM_Fabrica', 'fabrica', P, 12)
    m.extra = dict(ceu='dia', camadas=['relva', 'betao', 'betao', 'areia'], muro='muro_doce', estradaCor='b0b0c8',
                   sol='fff4e0', solInt=2.6, solAlt=55, nevoeiroCor='e8e0ff', nevIni=300, nevFim=1100, ceuTopo='7aa8ff', ceuChao='ffe8f0')
    def base(X, Z): return 2 + 4 * ruido2(X, Z, 220, 29)
    Terreno(m, base)
    cores = ['e63946', '2f6bea', 'ffd23f', '3bb84a', 'ff9f1c', 'c86aff']
    # nave da fábrica por onde a pista passa (telhado em dentes de serra)
    i0, i1 = int(0.32 * P.N), int(0.42 * P.N)
    for i in range(i0, i1, 3):
        q = P.ponto(i); w = P.W[i]
        m.g('caixa', q[0], q[1] + 8, q[2], w * 2 + 10, 1.5, 6.5, 'e8e0d8', r=P.yaw[i])
        m.g('pir', q[0], q[1] + 9.5, q[2], w * 2 + 10, 3, 6.5, cores[(i // 3) % len(cores)], r=P.yaw[i])
        for lado in (-1, 1):
            x, z = pos_lado(P, i, lado * (w + 4))
            m.g('caixa', x, q[1] - 1, z, 3, 10, 6.5, 'f2ece4', r=P.yaw[i])
        if (i // 3) % 2 == 0: m.g('caixa', q[0], q[1] + 7.6, q[2], 2, 0.3, 1.2, 'fff8d8', r=P.yaw[i], flags=BRILHA)
    for k in range(3):
        q = P.ponto(int((0.33 + k * 0.03) * P.N), P.W[int((0.33 + k * 0.03) * P.N)] + 10)
        m.g('cil', q[0], q[1], q[2], 4, 26, 4, 'b84a3a'); m.g('cil', q[0], q[1] + 26, q[2], 4.6, 1, 4.6, 'ffffff')
        for j in range(4): m.g('esf', q[0] + j * 1.5, q[1] + 30 + j * 5, q[2], 4 + j * 1.5, 3 + j, 4 + j * 1.5, 'f4f4f8')
    # brinquedos gigantes
    def bloco(x, z, y):
        n = rng.randint(1, 3)
        for j in range(n):
            k = rng.uniform(3, 5)
            m.g('caixa', x + rng.uniform(-1, 1), y + j * k, z + rng.uniform(-1, 1), k, k, k, rng.choice(cores), r=rng.uniform(0, 90), flags=COLIDE)
    def urso(x, z, y):
        k = rng.uniform(1.6, 2.6); c = rng.choice(['b8783a', 'e8b878', 'f0a0c0'])
        m.g('esf', x, y - 0.4 * k, z, 4 * k, 4.4 * k, 3.6 * k, c, flags=COLIDE)
        m.g('esf', x, y + 3.6 * k, z, 3.2 * k, 3 * k, 3 * k, c)
        for l in (-1, 1):
            m.g('esf', x + l * 1.3 * k, y + 5.6 * k, z, 1.2 * k, 1.2 * k, 0.8 * k, c)
            m.g('esf', x + l * 2.2 * k, y + 1.5 * k, z + 0.6 * k, 1.4 * k, 2.4 * k, 1.4 * k, c)
            m.g('esf', x + l * 1.3 * k, y - 0.6 * k, z + 1.4 * k, 1.6 * k, 1.4 * k, 2 * k, c)
            m.g('esf', x + l * 0.6 * k, y + 4.2 * k, z + 1.4 * k, 0.4 * k, 0.4 * k, 0.3 * k, '202020')
        m.g('esf', x, y + 3.4 * k, z + 1.5 * k, 1.2 * k, 0.9 * k, 0.8 * k, 'f4e0c8')
    def soldado(x, z, y):
        k = rng.uniform(1.6, 2.4); c = rng.choice(['e63946', '2f6bea'])
        m.g('cil', x, y, z, 1.6 * k, 3 * k, 1.6 * k, '2b2f8f', flags=COLIDE)
        m.g('cil', x, y + 3 * k, z, 2 * k, 3 * k, 2 * k, c)
        m.g('esf', x, y + 6 * k, z, 1.8 * k, 1.8 * k, 1.8 * k, 'f2c8a8')
        m.g('cil', x, y + 6.8 * k, z, 1.8 * k, 2.6 * k, 1.8 * k, '1a1a1a')
    def pato(x, z, y):
        k = rng.uniform(2, 3.5)
        m.g('esf', x, y - 0.4 * k, z, 4 * k, 3 * k, 5 * k, 'ffd23f', flags=COLIDE)
        m.g('esf', x, y + 2 * k, z + 1.5 * k, 2.6 * k, 2.6 * k, 2.6 * k, 'ffd23f')
        m.g('esf', x, y + 2 * k, z + 3 * k, 1.4 * k, 0.7 * k, 1.4 * k, 'ff8a1f')
    def piao(x, z, y):
        k = rng.uniform(2, 3)
        m.g('cone', x, y + 3 * k, z, 4 * k, -3 * k, 4 * k, rng.choice(cores))
        m.g('cone', x, y + 3 * k, z, 4 * k, 1.5 * k, 4 * k, rng.choice(cores), flags=RODA_Y)
        m.g('cil', x, y + 4.5 * k, z, 0.5 * k, 1.5 * k, 0.5 * k, '6b4a2b')
    def lapis(x, z, y):
        k = rng.uniform(1.5, 2.5); c = rng.choice(cores)
        m.g('cil', x, y, z, 1.6 * k, 10 * k, 1.6 * k, c, flags=COLIDE)
        m.g('cone', x, y + 10 * k, z, 1.6 * k, 2.4 * k, 1.6 * k, 'f2d8a8')
        m.g('cone', x, y + 11.6 * k, z, 0.55 * k, 0.8 * k, 0.55 * k, c)
    for fn, n, r in ((bloco, 30, 5), (urso, 10, 8), (soldado, 14, 4), (pato, 8, 8), (piao, 8, 7), (lapis, 14, 3)):
        m.espalhar(n, r, limites(m, 60), fn, folga=4)
    # tapetes rolantes com caixas
    for k in range(4):
        x, z = rng.uniform(-150, 150), rng.uniform(-150, 150)
        if not m.livre(x, z, 16): continue
        y = m.chao(x, z); yaw = rng.uniform(0, 180)
        m.g('caixa', x, y, z, 3, 1.4, 30, '3a3a40', r=yaw)
        c, s_ = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
        for j in range(-12, 13, 4): m.g('caixa', x + s_ * j, y + 1.4, z + c * j, 1.6, 1.6, 1.6, rng.choice(cores), r=yaw)
    ao_longo(m, 14, 2.4, lambda x, z, y, i, l: (m.g('cil', x, y, z, 0.25, 4, 0.25, 'ffffff'), m.g('esf', x, y + 4, z, 1.6, 1.9, 1.6, rng.choice(cores))))
    m.corrida(rampas=((0.15, 9), (0.62, 9)))
    return m

# ================================================================== 13. Velho Oeste
def oeste():
    rng = random.Random(13)
    pts = laco(rng, n=22, R=175, aspeto=1.3, amps=((2, 0.22), (3, 0.18), (4, 0.12), (6, 0.08)), y_amp=(10, 6), y_base=3, w=(5.5, 9.5))
    P = Pista(pts)
    m = Mapa('ITM_Oeste', 'oeste', P, 13)
    m.extra = dict(ceu='deserto', camadas=['areia_deserto', 'terra', 'terra', 'rocha_vermelha'], muro='madeira', estrada='terra', estradaCor='f0d8b8',
                   sol='ffd8a0', solInt=2.7, solAlt=35, solRumo=-100, nevoeiroCor='f0d0a0', nevIni=250, nevFim=1100, ceuTopo='5a9ae0', ceuChao='f8d8a0')
    def base(X, Z): return 2 + 5 * ruido2(X, Z, 240, 31) + 40 * np.clip((np.hypot(X, Z) - 320) / 120, 0, 1)
    Terreno(m, base)
    # rua principal da vila ao longo da reta da partida
    for i in range(int(0.9 * P.N), P.N + int(0.08 * P.N), 7):
        for lado in (-1, 1):
            x, z = pos_lado(P, i % P.N, lado * (P.W[i % P.N] + 9))
            if not m.livre(x, z, 4, folga=-P.W[i % P.N] + 2): continue
            m.ocupar(x, z, 5)
            y = m.chao(x, z); yaw = P.yaw[i % P.N] + (90 if lado > 0 else -90)
            alt = rng.uniform(6, 10)
            m.g('caixa', x, y - 2, z, 9, alt + 2, 9, rng.choice(['a8784a', 'b88a5a', '8a6a4a', 'c8a070']), r=yaw, flags=COLIDE, tex='madeira')
            m.g('caixa', x, y + alt, z, 9.6, 2.5, 0.6, rng.choice(['c8a070', 'e8d0a0']), r=yaw)
            c, s_ = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
            m.g('caixa', x + s_ * 5, y + 3.2, z + c * 5, 9.4, 0.4, 2.6, '6a4a2a', r=yaw)
            for l in (-1, 1): m.g('cil', x + s_ * 6 + c * l * 4.2, y, z + c * 6 - s_ * l * 4.2, 0.3, 3.2, 0.3, '6a4a2a')
    # depósito de água, moinho, carroças, catos, barris
    q = P.ponto(int(0.5 * P.N), 30); y = m.chao(q[0], q[2])
    for dx in (-3, 3):
        for dz in (-3, 3): m.g('cil', q[0] + dx, y, q[2] + dz, 0.6, 10, 0.6, '6a4a2a')
    m.g('cil', q[0], y + 10, q[2], 9, 6, 9, '8a5a3a'); m.g('cone', q[0], y + 16, q[2], 10, 3, 10, '5a3a1a')
    q = P.ponto(int(0.25 * P.N), -35); y = m.chao(q[0], q[2])
    m.g('cil', q[0], y, q[2], 1, 16, 1, '8a8a8a')
    for a in range(0, 360, 45): m.g('caixa', q[0], y + 16, q[2] + 0.6, 0.6, 5, 0.2, 'd8d8d8', r=0, flags=RODA_Z)
    def cato(x, z, y):
        k = rng.uniform(0.8, 1.6)
        m.g('cil', x, y, z, 0.9 * k, 5 * k, 0.9 * k, '4a8a3a')
        for l in (-1, 1):
            if rng.random() < 0.7:
                m.g('caixa', x + l * 0.8 * k, y + 2 * k, z, 1.2 * k, 0.6 * k, 0.6 * k, '4a8a3a')
                m.g('cil', x + l * 1.3 * k, y + 2 * k, z, 0.6 * k, 2 * k, 0.6 * k, '4a8a3a')
    m.espalhar(140, 2, limites(m, 80), cato, folga=1.5)
    m.espalhar(30, 1, limites(m, 20), lambda x, z, y: m.g('cil', x, y, z, 1.2, 1.6, 1.2, '7a4a2a'), folga=1, longe=16)
    def carroca(x, z, y):
        yaw = rng.uniform(0, 360)
        m.g('caixa', x, y + 1, z, 3, 1.5, 6, '8a5a3a', r=yaw, flags=COLIDE)
        m.g('cilh', x, y + 2.4, z, 3.2, 3.2, 5, 'f0e8d8', r=yaw)
        c, s_ = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
        for l in (-1, 1):
            for f in (-2, 2): m.g('cilh', x + c * l * 1.7 + s_ * f, y, z - s_ * l * 1.7 + c * f, 2, 2, 0.3, '5a3a1a', r=yaw + 90)
    m.espalhar(6, 5, limites(m, 40), carroca, folga=3, longe=24)
    ao_longo(m, 12, 2.0, lambda x, z, y, i, l: m.g('cil', x, y, z, 0.3, 1.4, 0.3, '6a4a2a'))
    m.corrida(rampas=((0.4, 9), (0.8, 8)))
    return m

# ================================================================== 14. Egito antigo
def egito():
    rng = random.Random(14)
    pts = laco(rng, n=22, R=175, aspeto=1.2, amps=((2, 0.22), (3, 0.18), (4, 0.12), (6, 0.08)), y_amp=(12, 6), y_base=3, w=(5.5, 9.5))
    P = Pista(pts)
    m = Mapa('ITM_Egito', 'egito', P, 14)
    m.extra = dict(ceu='deserto', camadas=['areia_deserto', 'areia', 'pedra_areia', 'relva'], muro='pedra_areia', estrada='pedra_areia', estradaCor='f8e8d0',
                   sol='fff0d0', solInt=2.9, solAlt=60, solRumo=20, nevoeiroCor='f4dcb0', nevIni=300, nevFim=1300, ceuTopo='3a8ae8', ceuChao='fae8c0', agua=-1)
    def base(X, Z): return 2 + 6 * ruido2(X, Z, 200, 37) - 6 * np.exp(-((X - 300) / 40) ** 2)
    Terreno(m, base, margem=200)
    m.add('mar', (300, -1.0, 0), 0, (70, 1, 1200))
    # pirâmides
    for x, z, k in ((-280, 220, 140), (-120, 300, 110), (60, 330, 80)):
        y = m.chao(x, z)
        m.g('pir', x, y - 4, z, k, k * 0.64, k, 'd8b878', flags=COLIDE)
        m.g('pir', x, y - 4 + k * 0.58, z, k * 0.1, k * 0.06, k * 0.1, 'ffd23f', flags=METAL)
    # esfinge
    x, z = -40, 190; y = m.chao(x, z)
    m.g('caixa', x, y - 1, z, 12, 8, 36, 'd2b07a', flags=COLIDE)
    m.g('caixa', x, y + 6, z - 14, 10, 10, 8, 'd2b07a')
    m.g('pir', x, y + 15, z - 14, 10, 4, 8, '3a5a9a')
    for l in (-1, 1): m.g('caixa', x + l * 4, y - 1, z - 22, 3.5, 3, 12, 'd2b07a')
    # obeliscos, colunas, palmeiras junto ao rio, estátuas
    def obelisco(x, z, y):
        h = rng.uniform(14, 22)
        m.g('caixa', x, y - 1, z, 2.4, h, 2.4, 'd8b878', flags=COLIDE)
        m.g('pir', x, y + h - 1, z, 2.4, 2.4, 2.4, 'ffd23f', flags=METAL)
    ao_longo(m, 40, 4, lambda x, z, y, i, l: obelisco(x, z, y))
    def templo(x, z, y):
        yaw = rng.choice([0, 90])
        c, s_ = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
        for a in range(-2, 3):
            for b in (-1, 1):
                m.g('cil', x + c * a * 5 + s_ * b * 6, y - 1, z - s_ * a * 5 + c * b * 6, 2.6, 13, 2.6, 'e0c890', flags=COLIDE)
        m.g('caixa', x, y + 12, z, 24, 2, 16, 'd8b878', r=yaw)
    m.espalhar(4, 16, limites(m, 60), templo, folga=6)
    m.espalhar(90, 3, (220, -400, 380, 400), lambda x, z, y: palmeira(m, x, z, y, rng.uniform(0.9, 1.4)), folga=1.5)
    m.espalhar(40, 3, limites(m, 40), lambda x, z, y: palmeira(m, x, z, y, rng.uniform(0.9, 1.3)), folga=1.5, longe=20)
    m.espalhar(40, 4, limites(m, 60), lambda x, z, y: rocha(m, x, z, y, rng.uniform(0.8, 1.8), 'c8a06a'), folga=2)
    for k in range(8):
        x, z = 300 + rng.uniform(-20, 20), rng.uniform(-300, 300)
        m.g('esf', x, -1.2, z, 3, 2, 10, '8a5a2a', r=rng.uniform(-20, 20)); m.g('cil', x, -0.5, z, 0.3, 8, 0.3, '6a4a2a')
        m.g('caixa', x + 1.5, 2, z, 0.1, 5, 4, 'f4f0e0')
    ao_longo(m, 24, 2.5, lambda x, z, y, i, l: (m.g('cil', x, y, z, 0.5, 2.4, 0.5, 'c8a06a'), m.g('cil', x, y + 2.4, z, 1.0, 0.6, 1.0, 'ff8a1f', flags=BRILHA)))
    m.corrida(rampas=((0.3, 9), (0.7, 9)))
    return m

# ================================================================== 15. Feira medieval
def medieval():
    rng = random.Random(15)
    pts = laco(rng, n=22, R=165, aspeto=1.2, amps=((2, 0.22), (3, 0.18), (4, 0.12), (6, 0.08)), y_amp=(14, 6), y_base=5, w=(5.5, 9.5))
    P = Pista(pts)
    m = Mapa('ITM_Medieval', 'medieval', P, 15)
    m.extra = dict(ceu='dia', camadas=['relva', 'terra', 'pedra_castelo', 'areia'], muro='madeira', estrada='pedra_castelo', estradaCor='e8e4dc',
                   sol='fff0d8', solInt=2.5, solAlt=45, nevoeiroCor='d8e4ec', nevIni=250, nevFim=1000, ceuTopo='5a9ae8', ceuChao='eef4f8')
    def base(X, Z): return 3 + 10 * ruido2(X, Z, 230, 41) + 30 * np.exp(-((X - 20) ** 2 + (Z - 40) ** 2) / 8000)
    Terreno(m, base)
    # castelo no meio: muralhas, torres com telhados cónicos e torre de menagem
    c = P.P.mean(0); cx, cz = c[0] + 10, c[2] + 20; cy = m.chao(cx, cz)
    for a in range(0, 360, 60):
        x, z = cx + math.cos(math.radians(a)) * 36, cz + math.sin(math.radians(a)) * 36
        y = m.chao(x, z)
        m.g('cil', x, y - 2, z, 9, 20, 9, '9a9894', flags=COLIDE)
        m.g('cone', x, y + 18, z, 11, 9, 11, rng.choice(['2f4a9a', 'b8302a']))
        b = a + 60
        x2, z2 = cx + math.cos(math.radians(b)) * 36, cz + math.sin(math.radians(b)) * 36
        mx, mz = (x + x2) / 2, (z + z2) / 2
        m.g('caixa', mx, m.chao(mx, mz) - 2, mz, 36, 14, 4, '8c8c88', r=-(a + 30) + 90, tex='pedra_castelo', flags=COLIDE)
    m.g('caixa', cx, cy - 2, cz, 22, 34, 22, '8c8c88', tex='pedra_castelo', flags=COLIDE)
    m.g('pir', cx, cy + 32, cz, 24, 12, 24, 'b8302a')
    for l in range(4): m.g('caixa', cx + math.cos(l * 1.57) * 11.4, cy + 22, cz + math.sin(l * 1.57) * 11.4, 2.4, 5, 0.2, ['e63946', '2f6bea', 'ffd23f', '3bb84a'][l], r=-l * 90 + 90)
    # tendas da feira, bandeirolas, fardos de palha, bancas
    def tenda(x, z, y):
        k = rng.uniform(1, 1.6); c1, c2 = rng.choice([('e63946', 'ffffff'), ('2f6bea', 'ffd23f'), ('3bb84a', 'ffffff'), ('c86aff', 'ffd23f')])
        m.g('cil', x, y - 0.5, z, 8 * k, 4 * k, 8 * k, c2, flags=COLIDE)
        m.g('cone', x, y + 3.5 * k, z, 9 * k, 5 * k, 9 * k, c1)
        m.g('cil', x, y + 8.5 * k, z, 0.15, 2 * k, 0.15, '6b4a2b')
        m.g('caixa', x + 0.6, y + 9.8 * k, z, 1.2, 0.7, 0.05, c1)
    m.espalhar(26, 7, limites(m, 60), tenda, folga=4)
    m.espalhar(30, 2, limites(m, 40), lambda x, z, y: m.g('cilh', x, y, z, 1.8, 1.8, 2.4, 'e8c860', r=rng.uniform(0, 180)), folga=1.5, longe=22)
    def banca(x, z, y):
        yaw = rng.uniform(0, 360)
        m.g('caixa', x, y, z, 5, 1.2, 2.4, '8a5a3a', r=yaw, flags=COLIDE)
        m.g('caixa', x, y + 3, z, 5.4, 0.3, 3, rng.choice(['e63946', '2f6bea', '3bb84a']), r=yaw)
        for dx in (-2.4, 2.4): m.g('cil', x + math.cos(math.radians(yaw)) * dx, y, z - math.sin(math.radians(yaw)) * dx, 0.3, 3, 0.3, '6b4a2b')
        for j in range(4): m.g('esf', x + math.cos(math.radians(yaw)) * (j - 1.5), y + 1.4, z - math.sin(math.radians(yaw)) * (j - 1.5), 0.7, 0.7, 0.7, rng.choice(['e63946', 'ffd23f', '3bb84a', 'ff9f1c']))
    m.espalhar(18, 3, limites(m, 40), banca, folga=2, longe=28)
    m.espalhar(90, 3, limites(m, 100), lambda x, z, y: arvore_redonda(m, x, z, y, rng.uniform(0.9, 1.4)), folga=2)
    ao_longo(m, 12, 2.2, lambda x, z, y, i, l: (m.g('cil', x, y, z, 0.25, 5, 0.25, '6b4a2b'), m.g('caixa', x, y + 3.4, z + 0.0, 0.05, 1.6, 1.1, ['e63946', '2f6bea', 'ffd23f'][i % 3], r=P.yaw[i])))
    # portão do castelo por cima da pista (onde passa mais perto do castelo)
    d = np.hypot(P.P[:, 0] - cx, P.P[:, 2] - cz); k = int(np.argmin(d)); q = P.ponto(k)
    arco_gigante(m, q[0], q[2], q[1] - 1, P.W[k] * 2 + 8, 11, P.yaw[k], '8c8c88', esp=4)
    for lado in (-1, 1):
        x, z = pos_lado(P, k, lado * (P.W[k] + 7))
        m.g('cil', x, q[1] - 1, z, 7, 18, 7, '9a9894', flags=COLIDE)
        m.g('cone', x, q[1] + 17, z, 8.5, 7, 8.5, 'b8302a')
    m.corrida(rampas=((0.22, 9), (0.6, 8)))
    return m

# ================================================================== 16. Parque de diversões
def parque():
    rng = random.Random(16)
    pts = laco(rng, n=22, R=170, aspeto=1.2, amps=((2, 0.22), (3, 0.18), (4, 0.12), (6, 0.08)), y_amp=(9, 4), y_base=4, w=(5.5, 9.5))
    P = Pista(pts)
    m = Mapa('ITM_Parque', 'parque', P, 16)
    m.extra = dict(ceu='tarde', camadas=['relva', 'betao', 'calcada_cinza', 'areia'], muro='muro_doce', estradaCor='b8b8c8',
                   sol='ffc890', solInt=1.8, solAlt=15, solRumo=-90, ambiente='7a6a9a', nevoeiroCor='e0a8c0', nevIni=250, nevFim=1000,
                   ceuTopo='6a4ab8', ceuChao='ffb880', ceuExposicao=0.9)
    def base(X, Z): return 2 + 4 * ruido2(X, Z, 230, 43)
    Terreno(m, base)
    cores = ['e63946', '2f6bea', 'ffd23f', '3bb84a', 'ff9f1c', 'c86aff', 'ff6bd2']
    c = P.P.mean(0)
    # roda gigante
    rx, rz = c[0] - 40, c[2] + 10; ry = m.chao(rx, rz)
    R0 = 26
    for l in (-2, 2):
        m.g('caixa', rx - 8, ry, rz + l, 2, R0 + 6, 2, 'e8e8f0', r=20); m.g('caixa', rx + 8, ry, rz + l, 2, R0 + 6, 2, 'e8e8f0', r=-20)
    for k in range(48):
        a = 2 * math.pi * k / 48
        m.g('esf', rx + math.cos(a) * R0, ry + R0 + 6 + math.sin(a) * R0, rz, 1.2, 1.2, 1.2, cores[k % len(cores)], flags=BRILHA)
    for k in range(16):
        a = 2 * math.pi * k / 16
        x, y = rx + math.cos(a) * R0, ry + R0 + 6 + math.sin(a) * R0
        m.g('caixa', x, y - 3.4, rz, 3, 3, 3, cores[k % len(cores)])
        for j in range(1, 8):
            m.g('esf', rx + math.cos(a) * R0 * j / 8, ry + R0 + 6 + math.sin(a) * R0 * j / 8, rz, 0.5, 0.5, 0.5, 'e8e8f0')
    m.g('esf', rx, ry + R0 + 4.5, rz, 4, 4, 4, 'ffd23f', flags=BRILHA)
    m.ocupar(rx, rz, 30)
    # carrossel (a rodar)
    def carrossel(x, z, y):
        m.g('cil', x, y - 0.5, z, 16, 1.5, 16, 'e8d8b8', flags=COLIDE)
        m.g('cil', x, y + 1, z, 1.2, 7, 1.2, 'ffd23f', flags=METAL)
        m.g('cone', x, y + 8, z, 18, 4, 18, rng.choice(cores), flags=RODA_Y)
        for j in range(8):
            a = j * math.pi / 4
            m.g('esf', x + math.cos(a) * 5.5, y + 2.2, z + math.sin(a) * 5.5, 1, 1.4, 2.2, rng.choice(cores))
            m.g('cil', x + math.cos(a) * 5.5, y + 1, z + math.sin(a) * 5.5, 0.15, 7, 0.15, 'ffd23f')
        luzinhas(m, [(x + math.cos(a) * 9, y + 8, z + math.sin(a) * 9) for a in np.arange(0, 6.28, 0.4)])
    m.espalhar(2, 10, limites(m, 40), carrossel, folga=4)
    # montanha-russa: pilares e carris a passar por cima de parte da pista
    for k in range(60):
        a = 2 * math.pi * k / 60
        x, z = c[0] + math.cos(a) * 120 * 1.1, c[2] + math.sin(a) * 85
        y = m.chao(x, z); h = 18 + 10 * math.sin(3 * a) + 6 * math.sin(5 * a)
        m.g('caixa', x, y + h, z, 3, 0.6, 5.5, 'e63946', r=-math.degrees(a))
        if k % 2 == 0:
            if m.livre(x, z, 0.8, folga=0): m.g('cil', x, y, z, 0.6, h, 0.6, 'e8e8f0')
    # tenda de circo, balões, bancas de pipocas, luzes
    x, z = c[0] + 60, c[2] - 30
    if m.livre(x, z, 22):
        y = m.chao(x, z); m.ocupar(x, z, 22)
        m.g('cil', x, y - 0.5, z, 36, 8, 36, 'ffffff', flags=COLIDE)
        for k in range(12): m.g('cone', x, y + 7.5, z, 38 - k * 0.01, 14, 38 - k * 0.01, ['e63946', 'ffffff'][k % 2], r=k * 15)
        m.g('caixa', x + 0.4, y + 23, z, 0.8, 3, 0.05, 'ffd23f')
    m.espalhar(40, 1.5, limites(m, 30), lambda x, z, y: (m.g('cil', x, y, z, 0.06, 6, 0.06, 'ffffff'), m.g('esf', x, y + 6, z, 1.6, 2, 1.6, rng.choice(cores))), folga=1, longe=26)
    m.espalhar(14, 3, limites(m, 30), lambda x, z, y: (m.g('caixa', x, y, z, 3, 2.4, 2.4, 'ffffff', flags=COLIDE), m.g('pir', x, y + 2.4, z, 3.6, 1.6, 3, rng.choice(cores)), m.g('esf', x, y + 3, z, 1.6, 1.2, 1.6, 'fff0b0')), folga=2, longe=24)
    m.espalhar(50, 3, limites(m, 100), lambda x, z, y: arvore_redonda(m, x, z, y, rng.uniform(0.8, 1.2)), folga=2)
    ao_longo(m, 8, 2.0, lambda x, z, y, i, l: (m.g('cil', x, y, z, 0.2, 3.4, 0.2, '303040'), m.g('esf', x, y + 3.4, z, 0.7, 0.7, 0.7, cores[i % len(cores)], flags=BRILHA)))
    m.add('g_luz', (rx, ry + 30, rz), 0, (90, 2, 1), 0xffb0f0)
    m.corrida(rampas=((0.18, 9), (0.55, 9)))
    return m


TODOS = {'arena': arena, 'toquio': toquio, 'jurassico': jurassico, 'monaco': monaco, 'galactico': galactico, 'submerso': submerso,
         'natal': natal, 'canyon': canyon, 'pantano': pantano, 'vulcao': vulcao, 'aeroporto': aeroporto, 'fabrica': fabrica,
         'oeste': oeste, 'egito': egito, 'medieval': medieval, 'parque': parque}

if __name__ == '__main__':
    nomes = sys.argv[1:] or list(TODOS)
    for n in nomes:
        TODOS[n]().gravar()
