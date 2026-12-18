# REMAKE: os 16 MAPAS NOVOS (feitos de raiz).
#  3 voltas: Caves de Gaia, Neo-Porto 2077, Clube de Literatura, Bolsa Cripto, Hospital do Doutor,
#            São Paulo (Avenida Paulista, 25 de Março, Liberdade) e Lisboa (Ponte 25 de Abril)
#  A-B:      Templo da Aura, Monte Evereste, Minhocão -> Consolação, Fuga das Aulas, Reentrada, Autodestruição, Rio de Lava
# Correr: python3 Ferramentas/remake/mapas_novos_remake.py [nome...]   (só cria/refaz os mapas novos; os antigos não se tocam)
import math, sys, os, random
import numpy as np
AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(AQUI, '..')); sys.path.insert(0, os.path.join(AQUI, '..', 'estilo_novo'))
from mapas_base import Pista, Mapa, Terreno, laco, ruido2, BRILHA, COLIDE, METAL, RODA_Y, RODA_Z, LANCIL, SEM_MURO_E, SEM_MURO_D
from mapas_novos import arvore_redonda, pinheiro, palmeira, rocha, predio, luzinhas, ao_longo, limites, camadas_por, C4
from ab_comum import MapaAB, tartaruga
from mapas_ab import ajustar
from kit_remake import predio as predio2

TUNEL, SEM_PILAR, INTERIOR, INTERIOR2 = 16, 32, 64, 128
PINK = ['ffb7d5', 'ff9ec8', 'ffc8e0', 'f7a8c8']


# ------------------------------------------------------------------ peças comuns
def tunel(m, i0, i1, cor='9a948a', tex='betao', luz='fff2c0', faixa='ffd23f', teto=7.6, passo=3, flag=TUNEL, laterais=True):
    """túnel/sala coberta por cima da estrada entre as amostras i0 e i1"""
    P = m.pista
    for i in range(i0, i1, passo):
        j = i % P.N
        p = P.P[j]; yw = float(P.yaw[j]); w = float(P.W[j])
        P.flags[j] |= flag
        m.g('caixa', p[0], p[1] + teto, p[2], 2 * w + 10, 1.8, passo * 2.2, cor, yw, 0, tex)
        if laterais:
            for ld in (-1, 1):
                q = P.ponto(j, ld * (w + 3.4))
                m.g('caixa', q[0], p[1] - 1.5, q[2], 2.4, teto + 1.6, passo * 2.5, cor, yw, COLIDE, tex)
        if (i - i0) % (passo * 3) == 0:
            for lat in (-w * 0.45, w * 0.45):
                q = P.ponto(j, lat, teto - 0.12)
                m.g('caixa', q[0], q[1], q[2], 0.6, 0.12, 3.6, luz, yw, BRILHA)
    for i in range(i0 + 10, i1 - 4, 26):
        m.add('g_luz', P.ponto(i % P.N, 0, 6.0), 0, (22, 2.0, 1), int(luz, 16))
    for i in (i0, i1):
        j = i % P.N; p = P.P[j]; w = float(P.W[j])
        m.g('caixa', p[0], p[1] + teto, p[2], 2 * w + 30, 10, 3.0, cor, float(P.yaw[j]), 0, tex)
        m.g('caixa', p[0], p[1] + teto + 0.5, p[2], 2 * w + 2, 1.2, 3.3, faixa, float(P.yaw[j]), BRILHA)


def arvore_sakura(m, x, z, y, k=1.0):
    m.g('cil', x, y, z, 0.7 * k, 3.4 * k, 0.7 * k, '5a3a2a')
    for j in range(4):
        m.g('esf', x + m.rng.uniform(-1.6, 1.6) * k, y + 3.2 * k + m.rng.uniform(0, 1.6) * k, z + m.rng.uniform(-1.6, 1.6) * k,
            3.6 * k, 2.8 * k, 3.6 * k, m.rng.choice(PINK))


def lanterna_suzuran(m, x, z, y, yaw=0.0):
    """candeeiro da Liberdade (SP): poste vermelho com três lanternas brancas em forma de sino"""
    m.g('cil', x, y, z, 0.35, 6, 0.35, 'c8102e')
    c, s_ = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
    m.g('caixa', x, y + 5.6, z, 2.8, 0.25, 0.25, 'c8102e', yaw)
    for d in (-1.2, 0, 1.2):
        m.g('esf', x + c * d, y + 4.8 if d else y + 6.2, z - s_ * d, 0.9, 1.1, 0.9, 'fff6e0', 0, BRILHA)


def torii(m, x, z, y, yaw, larg=10.0, alt=9.0, cor='d8321a'):
    c, s_ = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
    for ld in (-1, 1):
        m.g('cil', x + c * ld * larg / 2, y, z - s_ * ld * larg / 2, 1.0, alt, 1.0, cor, 0, COLIDE)
    m.g('caixa', x, y + alt, z, larg + 4, 1.0, 1.2, '1a1a1a', yaw)
    m.g('caixa', x, y + alt - 1.6, z, larg + 1.6, 0.7, 0.8, cor, yaw)


def ponte_suspensa(m, a, b, yd, torres_alt=60.0, larg=14.0, cor='c0392b'):
    """ponte suspensa vermelha (como a 25 de Abril): duas torres, tabuleiro, cabos principais em escada e pendurais"""
    a, b = np.array(a, float), np.array(b, float)
    L = float(np.linalg.norm(b - a)); d = (b - a) / L; yaw = math.degrees(math.atan2(d[0], d[1]))
    nrm = np.array([d[1], -d[0]])
    mid = (a + b) / 2
    m.g('caixa', mid[0], yd - 2.5, mid[1], larg, 2.5, L, cor, yaw)               # treliça do tabuleiro
    m.g('caixa', mid[0], yd - 4.5, mid[1], larg * 0.9, 1.6, L, '8a2a20', yaw)
    for t in (0.25, 0.75):
        p = a + (b - a) * t
        for s in (-1, 1):
            q = p + nrm * s * (larg / 2 + 1)
            m.g('caixa', q[0], yd - 40, q[1], 3, torres_alt + 40, 3.5, cor, yaw, COLIDE)
        m.g('caixa', p[0], yd + torres_alt * 0.55, p[1], larg + 5, 2.2, 3, cor, yaw)
        m.g('caixa', p[0], yd + torres_alt - 2, p[1], larg + 5, 2.2, 3, cor, yaw)
    for s in (-1, 1):   # cabos principais (catenária) e pendurais
        n = 60
        for k in range(n):
            t = (k + 0.5) / n
            if t < 0.25: h = (t / 0.25) ** 2 * (torres_alt - 4) * 0.55 + 4 + (1 - (t / 0.25)) * 0
            yv = yd + 4 + (torres_alt - 6) * ((2 * t - 0.5) ** 2 / 0.25 if 0.25 <= t <= 0.75 else 1 - min(1, abs(t - (0 if t < 0.25 else 1)) / 0.25) * 0.7)
            p = a + (b - a) * t + nrm * s * (larg / 2 + 1)
            m.g('caixa', p[0], yv, p[1], 0.6, 0.6, L / n * 1.05, 'a8322a', yaw)
            if k % 2 == 0 and yv - yd > 1.5: m.g('caixa', p[0], yd, p[1], 0.15, yv - yd, 0.15, '8a2a20', yaw)


def cristo_rei(m, x, z, y, k=1.0):
    """Cristo Rei (Almada): pórtico alto e a estátua de braços abertos"""
    for s in (-1, 1): m.g('caixa', x + s * 5 * k, y, z, 3 * k, 60 * k, 8 * k, 'e8e2d4', 0, COLIDE)
    m.g('caixa', x, y + 58 * k, z, 14 * k, 6 * k, 9 * k, 'e8e2d4')
    m.g('caixa', x, y + 64 * k, z, 4 * k, 18 * k, 3 * k, 'f0ece2'); m.g('caixa', x, y + 78 * k, z, 20 * k, 2 * k, 2.4 * k, 'f0ece2')
    m.g('esf', x, y + 82 * k, z, 3 * k, 3.4 * k, 3 * k, 'f0ece2')


def esp(m, n, raio, area, fn, folga=4.0, perto=None, fora=None, tentativas=40):
    """espalhar com distâncias à berma: perto = no máximo a tantos metros; fora = pelo menos a tantos metros"""
    P = m.pista; feitos = 0
    for _ in range(n * tentativas):
        if feitos >= n: break
        x = m.rng.uniform(area[0], area[2]); z = m.rng.uniform(area[1], area[3])
        d, i = P.dist_pista(x, z); d = float(d); i = int(i)
        if perto is not None and d > P.W[i] + perto: continue
        if fora is not None and d < P.W[i] + fora: continue
        if not m.livre(x, z, raio, folga): continue
        m.ocupar(x, z, raio); fn(x, z, m.chao(x, z)); feitos += 1
    return feitos


def bairro(m, construir, passo=7, lat=(14, 34), anel=(40, 160), n_anel=120, raio=8):
    """enche a volta da pista: edifícios junto à estrada (dos dois lados) e mais um anel de edifícios mais longe"""
    P = m.pista
    for i in range(0, P.N, passo):
        for l in (-1, 1):
            d = m.rng.uniform(*lat)
            q = P.ponto(i, l * (P.W[i] + d))
            if not m.livre(q[0], q[2], raio, 2): continue
            m.ocupar(q[0], q[2], raio)
            construir(q[0], q[2], m.chao(q[0], q[2]), float(P.yaw[i]) + (90 if l < 0 else -90))
    esp(m, n_anel, raio, limites(m, anel[1] * 0.5), lambda x, z, y: construir(x, z, y, m.rng.choice((0, 90, 180, 270))), folga=3, fora=anel[0])


def chao_plano(alt=0.0):
    return lambda X, Z: alt + 0 * X


def guardar(m, pista, extra, base, camadas_fn=None, sem_aterro=()):
    m.extra = extra
    Terreno(m, base, camadas_fn=camadas_fn, sem_aterro=sem_aterro)
    return m


# ================================================================== 1. CAVES DE GAIA (3 voltas)
def caves_gaia():
    rng = random.Random(101)
    pts = laco(rng, n=18, R=150, aspeto=1.35, amps=((2, 0.16), (3, 0.1), (5, 0.06)), y_amp=(6, 3), y_base=9, w=(6.0, 8.0))
    P = Pista(pts); m = Mapa('ITM_CavesGaia', 'caves', P, 101)
    ex = dict(ceu='tarde', camadas=['relva', 'rk_calcada', 'rk_betao', 'rk_terra'], estrada='rk_estrada_calcada', muro='madeira',
              estradaInterior='madeira', sol='ffd0a0', solInt=1.6, solAlt=22, solRumo=-60, ceuHdri='kloofendal', agua=0.0)
    # o Douro a sul (z negativo) e as caves encostadas à encosta a norte
    def base(X, Z): return 2 + 4 * ruido2(X, Z, 160, 3) + 26 * np.clip((Z - 60) / 120, 0, 1) - 8 * np.clip((-Z - 150) / 30, 0, 1)
    guardar(m, P, ex, base)
    zmin = P.P[:, 2].min()
    m.add('mar', (0.0, 0.0, zmin - 110), 0, (900, 1, 140))
    # caves: três troços cobertos com abóbadas e corredores de pipas
    n = P.N
    for f0, f1 in ((0.08, 0.2), (0.42, 0.52), (0.72, 0.8)):
        i0, i1 = int(n * f0), int(n * f1)
        tunel(m, i0, i1, cor='c8b8a0', tex='granito', luz='ffd8a0', faixa='a8402a', flag=TUNEL | INTERIOR)
        for i in range(i0 + 2, i1 - 2, 3):
            for ld in (-1, 1):
                q = P.ponto(i, ld * (P.W[i] + 1.4))
                m.g('cilh', q[0], q[1] - 0.3, q[2], 2.2, 2.2, 3.0, '7a4a24', P.yaw[i] + 90)
                m.g('cilh', q[0], q[1] - 0.3, q[2], 2.32, 2.32, 0.25, '3a3a3a', P.yaw[i] + 90)
                m.g('cilh', q[0], q[1] + 1.9, q[2], 2.0, 2.0, 2.8, '6b3e1e', P.yaw[i] + 90)
    # cais: armazéns das caves com letreiros, rabelos no rio, teleférico, casario do Porto do outro lado
    marcas = ['f4f0e6', 'e8d8b8', 'f0e0c0', 'e8e0d0']
    for k in range(16):
        x = -230 + k * 30 + rng.uniform(-5, 5); z = P.P[:, 2].max() + 40 + rng.uniform(0, 20)
        if m.livre(x, z, 12, 3):
            m.ocupar(x, z, 12); y = m.chao(x, z)
            m.g('caixa', x, y - 2, z, 24, 12, 16, rng.choice(marcas), 0, COLIDE, 'fachada')
            m.g('pir', x, y + 10, z, 25, 5, 17, 'b5482e')
            m.g('caixa', x, y + 7.5, z - 8.1, 14, 2.2, 0.2, rng.choice(['1a1a1a', '8a1a1a', '1a3a6a']))
            m.g('caixa', x, y + 7.5, z - 8.25, 12, 1.2, 0.1, 'f4e4b0', 0, BRILHA)
    for k in range(12):
        x = rng.uniform(-250, 250); z = zmin - 70 + rng.uniform(-30, 30)
        yaw = rng.choice((90, -90)) + rng.uniform(-6, 6)
        m.g('caixa', x, -0.6, z, 4, 1.6, 14, '6b3e20', yaw)
        for j in range(4): m.g('cilh', x + math.sin(math.radians(yaw)) * (j - 1.5) * 2.2, 1.0, z + math.cos(math.radians(yaw)) * (j - 1.5) * 2.2, 1.4, 1.4, 2.2, '8a5a2a', yaw + 90)
        m.g('cil', x, 1, z, 0.3, 9, 0.3, '4a2a14'); m.g('caixa', x, 5.5, z, 6, 5, 0.12, rng.choice(['f4ecd8', 'e8d0a0']), yaw + 90)
    for k in range(40):   # a Ribeira do Porto na outra margem
        x = rng.uniform(-300, 300); z = zmin - 170 - rng.uniform(0, 50)
        h = rng.uniform(10, 22)
        m.g('caixa', x, -1, z, rng.uniform(6, 9), h, 8, rng.choice(['d9a441', '3b6fb6', 'e5c7a8', 'c9553c', 'f2e1b0', 'e8b4b8']))
        m.g('pir', x, h - 1, z, 9, 3, 9, 'b5482e')
    for k in range(10):   # teleférico de Gaia
        x = -200 + k * 45
        m.g('caixa', x, 34 + math.sin(k) * 3, P.P[:, 2].max() + 10, 3, 2.6, 2.6, 'e63946'); m.g('caixa', x, 37 + math.sin(k) * 3, P.P[:, 2].max() + 10, 0.2, 2.4, 0.2, '303030')
    m.g('caixa', 0, 39, P.P[:, 2].max() + 10, 460, 0.2, 0.2, '303030')
    # pipa gigante deitada (o atalho das ideias: aqui como marco) e pipas empilhadas no cais
    q = P.P[int(n * 0.3)]
    m.g('cilh', q[0] + 40, q[1] + 6, q[2], 14, 14, 22, '7a4a24'); m.g('cilh', q[0] + 40, q[1] + 6, q[2], 14.6, 14.6, 1.2, '3a3a3a')
    def pilha(x, z, y):
        for k in range(3): m.g('cilh', x + k * 2.3, y + 1.1, z, 2.2, 2.2, 3, '7a4a24', 0)
        m.g('cilh', x + 1.15, y + 3.1, z, 2.2, 2.2, 3, '6b3e1e', 0)
    esp(m, 30, 4, limites(m, 60), pilha, folga=2, perto=26)
    ao_longo(m, 14, 3.0, lambda x, z, y, i, l: m.add('candeeiro', (x, y, z), P.yaw[i] + (90 if l < 0 else -90)))
    # armazéns das caves junto à estrada (portões de madeira, letreiros) e vinhas em socalcos como no Douro
    def armazem(x, z, y, i, l):
        if (i // 16) % 2 == (0 if l > 0 else 1): return
        yaw = P.yaw[i] + (90 if l < 0 else -90)
        m.g('caixa', x, y - 1.5, z, 16, 9, 12, rng.choice(marcas), P.yaw[i], COLIDE, 'fachada')
        m.g('pir', x, y + 7.5, z, 17, 3.5, 13, 'b5482e', P.yaw[i])
        q = P.ponto(i, l * (P.W[i] + 6.05))
        m.g('caixa', q[0], y, q[2], 0.25, 4.2, 4, '6b3e20', P.yaw[i]); m.g('caixa', q[0], y + 5.4, q[2], 0.3, 1.2, 9, rng.choice(['1a1a1a', '8a1a1a', '1a3a6a']), P.yaw[i])
    ao_longo(m, 8, 12.0, armazem)
    def vinha(x, z, y):
        yaw = rng.uniform(0, 180)
        c_, s_ = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
        for r in range(6):
            d = (r - 2.5) * 2.6
            m.g('caixa', x + c_ * d, y + 0.6, z - s_ * d, 0.9, 1.2, 16, rng.choice(['4f8a2a', '5a9a32', '467a26']), yaw)
            m.g('caixa', x + c_ * d, y, z - s_ * d, 0.25, 0.6, 16, '6b4a2b', yaw)
    m.espalhar(60, 11, limites(m, 40), vinha, folga=2)
    m.corrida(rampas=((0.6, 8),))
    return m


# ================================================================== 2. NEO-PORTO 2077 (3 voltas, figura 8 com a ponte de dois tabuleiros)
def neo_porto():
    pts = []
    n = 26
    for k in range(n):
        t = 2 * math.pi * k / n
        x = 210 * math.sin(t); z = 130 * math.sin(t) * math.cos(t) * 1.6
        y = 9 + 7.5 * math.cos(t)
        pts.append((x, y, z, 7.5 + 1.0 * math.sin(3 * t)))
    P = Pista(pts); m = Mapa('ITM_NeoPorto', 'neoporto', P, 102)
    for i in range(P.N):   # cruzamento ao centro: sem pilares a cair na estrada de baixo
        if abs(P.P[i, 0]) < 30 and abs(P.P[i, 2]) < 30: P.flags[i] |= SEM_PILAR | SEM_MURO_E | SEM_MURO_D
    ex = dict(ceu='noite', camadas=['rk_betao', 'rk_asfalto', 'rk_ladrilho', 'rk_calcada'], estrada='rk_estrada_asfalto', muro='muro_neon',
              sol='8a7aff', solInt=0.5, solAlt=30, solRumo=30, ambiente='2a2050', nevoeiroCor='2a1a40', nevIni=60, nevFim=520,
              ceuTopo='0a0820', ceuChao='3a1050', ceuExposicao=0.5, agua=-1.0)
    guardar(m, P, ex, lambda X, Z: -2 + 0 * X)
    m.add('mar', (0, -0.6, 0), 0, (800, 1, 90))
    # a ponte de ferro com néon por cima do cruzamento (dois tabuleiros = as duas passagens)
    for k in range(30):
        t = -0.5 + (k + 0.5) / 30; xx = t * 70; yy = 26 * (1 - (2 * t) ** 2)
        for lat in (-4, 4): m.g('caixa', xx, yy - 3, lat, 1.4, 2.4, 2.5, '2a2f3a', 90)
        if k % 3 == 0: m.g('caixa', xx, yy - 0.4, 4.8, 0.4, 0.4, 2.4, 'ff2fd0', 90, BRILHA)
    m.g('caixa', 0, 28, 0, 80, 0.6, 1.0, '2fe0ff', 90, BRILHA)
    neons = ['ff2fd0', '2fe0ff', 'ffe02f', '8a2fff', 'ff5a2f']
    def torre(x, z, y):
        larg, fundo, alt = rng.uniform(10, 18), rng.uniform(10, 18), rng.uniform(30, 110)
        yaw = rng.choice((0, 90)) + rng.uniform(-4, 4)
        predio(m, x, z, y, larg, alt, fundo, rng.choice(['1a1c2a', '242638', '2a1a30']), yaw, rng.choice(neons), brilho=True)
        m.g('caixa', x, y + alt * rng.uniform(0.3, 0.8), z, larg + 0.4, rng.uniform(3, 6), 0.3, rng.choice(neons), yaw, BRILHA)   # holograma
        if rng.random() < 0.4: m.g('cil', x, y + alt, z, 0.4, rng.uniform(8, 20), 0.4, 'ff2f2f', 0, BRILHA)
    rng = m.rng
    m.espalhar(150, 12, limites(m, 120), torre, folga=4)
    for k in range(30):   # carros voadores parados no ar (luzes)
        x, z = rng.uniform(-260, 260), rng.uniform(-200, 200)
        m.g('caixa', x, rng.uniform(25, 60), z, 2.2, 1.0, 4.4, '1a1a24', rng.uniform(0, 360))
        m.g('caixa', x, rng.uniform(25, 60), z, 0.5, 0.3, 0.2, rng.choice(neons), 0, BRILHA)
    ao_longo(m, 9, 1.0, lambda x, z, y, i, l: m.g('caixa', x, y, z, 0.3, 1.1, 5, neons[i % 5], P.yaw[i], BRILHA))
    for f in np.linspace(0.05, 0.95, 16): m.add('g_luz', P.ponto(int(P.N * f), 0, 7), 0, (40, 1.8, 1), int(neons[int(f * 16) % 5], 16))
    m.corrida(rampas=((0.32, 8), (0.82, 8)))
    return m


# ================================================================== 3. CLUBE DE LITERATURA (3 voltas, escola japonesa)
def clube_literatura():
    rng = random.Random(103)
    pts = laco(rng, n=16, R=140, aspeto=1.4, amps=((2, 0.14), (3, 0.1), (4, 0.06)), y_amp=(4, 2), y_base=3, w=(6.0, 7.5))
    P = Pista(pts); m = Mapa('ITM_ClubeLiteratura', 'escola_jp', P, 103)
    ex = dict(ceu='dia', camadas=['relva', 'rk_terra', 'rk_ladrilho', 'rk_areia'], estrada='rk_estrada_asfalto', muro='muro_pb',
              estradaInterior='piso_escola', sol='fff0d8', solInt=1.7, solAlt=40, solRumo=-40, ceuHdri='kloofendal')
    guardar(m, P, ex, lambda X, Z: 2 + 2 * ruido2(X, Z, 200, 5))
    n = P.N
    # corredor do edifício principal (interior com cacifos) e a biblioteca
    i0, i1 = int(n * 0.12), int(n * 0.26)
    tunel(m, i0, i1, cor='f4f0e8', tex='fachada_escola', luz='f8fbff', faixa='2f6bea', flag=TUNEL | INTERIOR)
    for i in range(i0 + 2, i1 - 2, 4):
        for ld in (-1, 1):
            q = P.ponto(i, ld * (P.W[i] + 1.2))
            m.g('caixa:cacifos', q[0], q[1] - 0.3, q[2], 0.7, 3.2, 6, 'ffffff', P.yaw[i])
    i0, i1 = int(n * 0.55), int(n * 0.63)
    tunel(m, i0, i1, cor='a87a4a', tex='madeira', luz='ffe0a8', faixa='7a4a2a', flag=TUNEL | INTERIOR2)
    for i in range(i0 + 2, i1 - 2, 3):   # estantes de livros
        for ld in (-1, 1):
            q = P.ponto(i, ld * (P.W[i] + 1.3))
            m.g('caixa', q[0], q[1] - 0.3, q[2], 0.9, 5, 6, '6b3e20', P.yaw[i])
            for s in range(5):
                m.g('caixa', q[0], q[1] + 0.3 + s, q[2], 0.95, 0.75, 5.6, rng.choice(['c8102e', '2f6bea', '3bb84a', 'ffd23f', '8a2fff', 'f4f4f4']), P.yaw[i])
    # edifício da escola (3 andares, comprido), torre do relógio, ginásio, campo de atletismo
    c = P.P[:, [0, 2]].mean(0)
    x, z = c[0], P.P[:, 2].max() + 50
    m.g('caixa', x, m.chao(x, z) - 2, z, 140, 18, 22, 'f4f0e8', 0, COLIDE, 'fachada_escola')
    for andar in range(3):
        for k in range(22): m.g('caixa', x - 63 + k * 6, m.chao(x, z) + 2 + andar * 5, z - 11.05, 4, 2.6, 0.1, 'bcd8f0')
    m.g('caixa', x, m.chao(x, z) + 14, z, 12, 14, 12, 'f4f0e8'); m.g('cil', x, m.chao(x, z) + 24, z - 6.05, 7, 7, 0.3, 'ffffff')
    m.g('caixa', x, m.chao(x, z) + 27.5, z - 6.2, 0.4, 3, 0.1, '1a1a1a'); m.g('pir', x, m.chao(x, z) + 28, z, 13, 5, 13, '3a4a6a')
    m.g('caixa', x + 80, m.chao(x + 80, z) - 2, z - 10, 40, 14, 30, 'c8ccd4', 0, COLIDE)
    m.g('cilh', x + 80, m.chao(x + 80, z) + 12, z - 10, 30, 10, 40, '6a7a9a', 90)
    def casa_jp(x, z, y, yaw):
        larg, fundo = rng.uniform(8, 12), rng.uniform(8, 11)
        h = rng.choice((5.5, 8.5))
        m.g('caixa', x, y - 1, z, larg, h + 1, fundo, rng.choice(['f4efe4', 'e8e0d0', 'd8d0c4', 'f0e8dc']), yaw, COLIDE)
        m.g('pir', x, y + h, z, larg * 1.25, 3.2, fundo * 1.25, rng.choice(['3a4a5a', '4a4a52', '2a3a4a', '6a3a2a']), yaw)
        cs, sn = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
        m.g('caixa', x + sn * (fundo / 2 + 0.05), y + 1.6, z + cs * (fundo / 2 + 0.05), larg * 0.7, 1.6, 0.1, 'fff0c8', yaw, BRILHA)   # shoji
        if rng.random() < 0.35:   # máquina de venda à porta
            m.g('caixa', x + sn * (fundo / 2 + 0.8) + cs * 3, y, z + cs * (fundo / 2 + 0.8) - sn * 3, 1.0, 1.9, 0.8, rng.choice(['e63946', '2f6bea', 'f4f4f4']), yaw)
            m.g('caixa', x + sn * (fundo / 2 + 1.21) + cs * 3, y + 0.9, z + cs * (fundo / 2 + 1.21) - sn * 3, 0.8, 0.9, 0.05, 'cfefff', yaw, BRILHA)
    bairro(m, casa_jp, passo=6, lat=(12, 28), n_anel=140, raio=7)
    ao_longo(m, 10, 1.6, lambda x, z, y, i, l: (m.g('cil', x, y, z, 0.3, 8, 0.3, '8a7a6a'), m.g('caixa', x, y + 7.2, z, 2.2, 0.15, 0.15, '6a5a4a', P.yaw[i] + 90)))
    m.espalhar(70, 3, limites(m, 60), lambda x_, z_, y_: arvore_sakura(m, x_, z_, y_, rng.uniform(0.9, 1.3)), folga=2)
    def petalas(x, z, y):
        for k in range(6): m.g('caixa', x + rng.uniform(-3, 3), y + 0.03, z + rng.uniform(-3, 3), 0.25, 0.02, 0.2, rng.choice(PINK), rng.uniform(0, 90))
    m.espalhar(80, 2, limites(m, 40), petalas, folga=0.5)
    def mesa_clube(x, z, y):   # mesas do clube no pátio, com livros e chávenas
        m.g('caixa', x, y + 0.75, z, 3, 0.1, 1.6, 'e8e0d0'); m.g('caixa', x - 0.6, y + 0.85, z, 0.5, 0.1, 0.35, 'c8102e'); m.g('cil', x + 0.6, y + 0.8, z, 0.2, 0.2, 0.2, 'ffffff')
        for dx in (-1.3, 1.3): m.g('caixa', x + dx, y, z, 0.12, 0.75, 1.4, '9aa0aa')
    m.espalhar(10, 2.5, limites(m, 40), mesa_clube, folga=2)
    m.corrida(rampas=((0.4, 8),))
    return m


# ================================================================== 4. BOLSA CRIPTO (3 voltas)
def bolsa_cripto():
    rng = random.Random(104)
    pts = laco(rng, n=20, R=160, aspeto=1.2, amps=((2, 0.2), (3, 0.14), (5, 0.08)), y_amp=(12, 6), y_base=8, w=(6.5, 8.5))
    P = Pista(pts); m = Mapa('ITM_BolsaCripto', 'cripto', P, 104)
    ex = dict(ceu='noite', camadas=['rk_ladrilho', 'rk_betao', 'rk_asfalto', 'rk_ladrilho'], estrada='rk_estrada_pit', muro='muro_neon',
              estradaInterior='piso_estadio', sol='b0c8ff', solInt=0.7, solAlt=40, solRumo=20, ambiente='202848', nevoeiroCor='101830', nevIni=80, nevFim=600,
              ceuTopo='060a1a', ceuChao='0a2a30', ceuExposicao=0.6)
    guardar(m, P, ex, lambda X, Z: 0 * X)
    n = P.N
    # o salão da bolsa: ecrãs gigantes com gráficos (verde a subir / vermelho a descer)
    i0, i1 = int(n * 0.3), int(n * 0.44)
    tunel(m, i0, i1, cor='1a2030', tex='metal_chao', luz='9ad8ff', faixa='2fff7a', flag=TUNEL | INTERIOR)
    for i in range(i0, i1, 5):
        for ld in (-1, 1):
            q = P.ponto(i, ld * (P.W[i] + 2.2), 2.0)
            m.g('caixa', q[0], q[1], q[2], 0.2, 4.4, 8, '0a0a10', P.yaw[i])
            verde = (i // 5 + (ld > 0)) % 2 == 0
            for k in range(6):   # barras do gráfico
                h = 0.6 + (k if verde else 5 - k) * 0.55 + rng.uniform(-0.2, 0.2)
                d = (k - 2.5) * 1.2
                q2 = P.P[i] + P.D[i] * ld * (P.W[i] + 2.05) + P.F[i] * d
                m.g('caixa', q2[0], q[1] + 0.3, q2[2], 0.1, h, 0.8, '2fff7a' if verde else 'ff3a4a', P.yaw[i], BRILHA)
    # arranha-céus de vidro com faixas LED e as moedas gigantes no topo
    def arranha(x, z, y):
        larg = rng.uniform(14, 24); alt = rng.uniform(40, 120)
        predio(m, x, z, y, larg, alt, larg, rng.choice(['1a2a3a', '20303e', '182230']), rng.uniform(0, 90), rng.choice(['9ad8ff', 'c8f0ff']), brilho=True)
        if rng.random() < 0.3:
            m.g('cil', x, y + alt + 6, z, 10, 1.2, 10, 'ffb21a', 0, BRILHA | RODA_Y); m.g('caixa', x, y + alt + 6, z, 1.2, 6, 0.4, 'ffb21a', 0, RODA_Y)
    m.espalhar(70, 14, limites(m, 100), arranha, folga=5)
    # touro e urso dourados (genéricos) na praça e a fita de cotações em LED à volta da pista
    q = P.P[int(n * 0.05)] + P.D[int(n * 0.05)] * (P.W[int(n * 0.05)] + 14)
    for dx, cor in ((0, 'f3c84a'), (12, 'c89a3a')):
        x, z = q[0] + dx, q[2]; y = m.chao(x, z)
        m.g('caixa', x, y, z, 2.4, 1.4, 1.2, '3a3a3a'); m.g('caixa', x, y + 1.4, z, 2.0, 2.0, 5, cor); m.g('esf', x, y + 2.6, z + 2.6, 1.8, 1.8, 1.8, cor)
        for s in (-1, 1): m.g('cone', x + s * 0.8, y + 3.2, z + 2.8, 0.25, 1.2, 0.25, cor)
    ao_longo(m, 7, 1.0, lambda x, z, y, i, l: m.g('caixa', x, y + 0.2, z, 0.2, 0.7, 4.5, '2fff7a' if (i // 7) % 3 else 'ff3a4a', P.yaw[i], BRILHA))
    m.corrida(rampas=((0.15, 9), (0.6, 9), (0.86, 8)))
    return m


# ================================================================== 5. HOSPITAL DO DOUTOR (3 voltas)
def hospital():
    rng = random.Random(105)
    pts = laco(rng, n=16, R=135, aspeto=1.3, amps=((2, 0.16), (3, 0.12), (4, 0.08)), y_amp=(5, 3), y_base=3, w=(6.0, 7.5))
    P = Pista(pts); m = Mapa('ITM_Hospital', 'hospital', P, 105)
    ex = dict(ceu='dia', camadas=['relva', 'rk_betao', 'rk_ladrilho', 'rk_asfalto'], estrada='rk_estrada_asfalto', muro='barreira',
              estradaInterior='azulejo_balneario', sol='fffaf0', solInt=1.7, solAlt=45, solRumo=-20, ceuHdri='kloofendal')
    guardar(m, P, ex, lambda X, Z: 2 + 2 * ruido2(X, Z, 180, 9))
    n = P.N
    # corredores do hospital (macas e cadeiras de rodas encostadas) e a sala de raio-X (paredes azuis com esqueletos)
    i0, i1 = int(n * 0.2), int(n * 0.36)
    tunel(m, i0, i1, cor='f4f8fc', tex='azulejo_balneario', luz='f8fbff', faixa='2fbf7a', flag=TUNEL | INTERIOR)
    for i in range(i0 + 2, i1 - 2, 5):
        ld = 1 if (i // 5) % 2 else -1
        q = P.ponto(i, ld * (P.W[i] + 1.1))
        m.g('caixa', q[0], q[1] + 0.5, q[2], 0.9, 0.12, 2.2, 'f4f4f4', P.yaw[i]); m.g('caixa', q[0], q[1] + 0.62, q[2], 0.85, 0.08, 2.1, '9ad0e8', P.yaw[i])
    i0, i1 = int(n * 0.66), int(n * 0.72)
    tunel(m, i0, i1, cor='0a1a3a', tex='metal_chao', luz='6ab8ff', faixa='6ab8ff', flag=TUNEL | INTERIOR)
    for i in range(i0 + 1, i1 - 1, 3):
        for ld in (-1, 1):
            q = P.ponto(i, ld * (P.W[i] + 2.1), 2.5)
            m.g('caixa', q[0], q[1], q[2], 0.1, 3.6, 2.4, '1a4a8a', P.yaw[i], BRILHA)
            m.g('caixa', q[0], q[1] + 2.4, q[2], 0.12, 0.6, 0.5, 'e8f4ff', P.yaw[i], BRILHA)   # crânio
            m.g('caixa', q[0], q[1] + 1.2, q[2], 0.12, 1.6, 0.18, 'e8f4ff', P.yaw[i], BRILHA)  # coluna
            for k in range(3): m.g('caixa', q[0], q[1] + 1.6 - k * 0.3, q[2], 0.12, 0.08, 0.7, 'e8f4ff', P.yaw[i], BRILHA)
    # edifício principal com a cruz verde, heliporto no telhado, ambulâncias
    c = P.P[:, [0, 2]].mean(0); x, z = c[0] + 10, c[1]
    if m.livre(x, z, 26, 4):
        y = m.chao(x, z)
        m.g('caixa', x, y - 2, z, 50, 30, 30, 'f4f8fc', 0, COLIDE, 'fachada')
        m.g('caixa', x, y + 22, z - 15.1, 4, 12, 0.3, '2fbf5a', 0, BRILHA); m.g('caixa', x, y + 22, z - 15.1, 12, 4, 0.3, '2fbf5a', 0, BRILHA)
        m.g('cil', x, y + 28, z, 20, 0.4, 20, '3a3f46'); m.g('caixa', x, y + 28.4, z, 1.2, 0.05, 8, 'ffffff'); m.g('caixa', x - 2.6, y + 28.4, z, 1.2, 0.05, 8, 'ffffff')
        m.g('caixa', x + 2.6, y + 28.4, z, 1.2, 0.05, 8, 'ffffff'); m.g('caixa', x, y + 28.4, z, 5, 0.05, 1.2, 'ffffff')
    def ambulancia(x, z, y):
        yaw = rng.uniform(0, 360)
        m.g('caixa', x, y + 0.5, z, 2.4, 2.8, 6, 'f8f8f8', yaw, COLIDE); m.g('caixa', x, y + 1.8, z, 2.45, 0.4, 6.05, 'e63946', yaw)
        m.g('caixa', x, y + 3.35, z, 1.6, 0.3, 0.5, '2f6bea', yaw, BRILHA)
    m.espalhar(8, 4, limites(m, 60), ambulancia, folga=3)
    def bloco(x, z, y, yaw):
        if rng.random() < 0.55:
            predio(m, x, z, y, rng.uniform(16, 26), rng.uniform(10, 24), rng.uniform(12, 18), rng.choice(['f4f8fc', 'e8ecf0', 'dfe6ee']), yaw, 'bcd8f0')
            m.g('caixa', x, y + 1, z, 3, 3, 0.3, '2fbf5a', yaw, BRILHA)
        else:   # parque de estacionamento
            for k in range(6):
                m.g('caixa', x + (k - 2.5) * 3, y + 0.02, z, 0.15, 0.03, 5, 'f4f4f4', yaw)
                if rng.random() < 0.7: m.add('carro', (x + (k - 2.5) * 3 + 1.5, y, z), yaw + rng.choice((0, 180)), (1, 1, 1), rng.randrange(0, 8))
    bairro(m, bloco, passo=7, lat=(13, 30), n_anel=90, raio=9)
    m.espalhar(50, 3, limites(m, 60), lambda x_, z_, y_: arvore_redonda(m, x_, z_, y_, rng.uniform(0.8, 1.2)), folga=2)
    m.corrida(rampas=((0.5, 8),))
    return m


# ================================================================== 6. SÃO PAULO · AVENIDA PAULISTA (3 voltas, noite com garoa)
def masp(m, x, z, y, yaw):
    """MASP: caixa de vidro suspensa por dois pórticos vermelhos (o vão livre fica por baixo)"""
    c, s_ = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
    for ld in (-1, 1):
        px, pz = x + s_ * ld * 36, z + c * ld * 36
        for lat in (-11, 11): m.g('caixa', px + c * lat, y, pz - s_ * lat, 2.5, 14, 4, 'd8241a', yaw, COLIDE)
        m.g('caixa', px, y + 14, pz, 26, 3, 4, 'd8241a', yaw)
    m.g('caixa', x, y + 8.5, z, 20, 7, 76, '2a3038', yaw + 90)
    m.g('caixa', x, y + 9, z, 20.2, 0.4, 76.2, '9ab8c8', yaw + 90)


def paulista():
    pts = []
    for k in range(16):   # avenida comprida (retas longas) e regresso por uma rua paralela
        t = 2 * math.pi * k / 16
        x = 260 * math.cos(t); z = 70 * math.sin(t) + 18 * math.sin(3 * t)
        pts.append((x, 6 + 3 * math.sin(2 * t), z, 7.5))
    P = Pista(pts); m = Mapa('ITM_Paulista', 'saopaulo', P, 106)
    rng = m.rng
    ex = dict(ceu='noite', camadas=['rk_calcada', 'rk_asfalto', 'rk_betao', 'relva'], estrada='rk_estrada_asfalto', muro='barreira',
              sol='a0b0e0', solInt=0.6, solAlt=35, solRumo=10, ambiente='303a58', nevoeiroCor='3a4058', nevIni=60, nevFim=600,
              ceuTopo='141a30', ceuChao='4a3a48', ceuExposicao=0.6)
    guardar(m, P, ex, lambda X, Z: 4 + 0 * X)
    # o MASP por cima da avenida (o vão livre é um túnel)
    i = int(P.N * 0.0) + 30
    masp(m, P.P[i, 0], P.P[i, 2], P.P[i, 1], P.yaw[i] + 90)
    # prédios altos dos dois lados (Conjunto Nacional, bancos) com letreiros no topo
    def pred(x, z, y):
        larg = rng.uniform(16, 28); alt = rng.uniform(40, 120)
        predio(m, x, z, y, larg, alt, rng.uniform(14, 24), rng.choice(['8a8e96', '6a6e78', 'b8b4aa', '4a5060']), 0, rng.choice(['ffe9a8', 'cfe8ff']), brilho=True)
        if rng.random() < 0.35: m.g('caixa', x, y + alt + 1, z, larg * 0.8, 3, 0.4, rng.choice(['2fe0ff', 'ff3a3a', 'ffd23f']), 0, BRILHA)
    esp(m, 120, 14, limites(m, 120), pred, folga=6, fora=10)
    for k in range(3):   # antenas de TV vermelhas e brancas
        x, z = rng.uniform(-200, 200), rng.choice((-1, 1)) * rng.uniform(140, 200)
        for j in range(8): m.g('cil', x, 20 + j * 12, z, 3 - j * 0.3, 12, 3 - j * 0.3, 'e63946' if j % 2 else 'f4f4f4')
        m.g('esf', x, 118, z, 1, 1, 1, 'ff3a3a', 0, BRILHA)
    # Parque Trianon (árvores densas) e ciclovia vermelha
    m.espalhar(60, 3, (-120, -50, 120, 50), lambda x_, z_, y_: arvore_redonda(m, x_, z_, y_, rng.uniform(1.0, 1.5), '2a6a2a'), folga=1)
    ao_longo(m, 4, 1.2, lambda x, z, y, i, l: m.g('caixa', x, y + 0.03, z, 1.6, 0.03, 8.5, 'c8302a', P.yaw[i]) if l > 0 else None)
    ao_longo(m, 12, 3.0, lambda x, z, y, i, l: m.add('candeeiro', (x, y, z), P.yaw[i] + (90 if l < 0 else -90)))
    def motoboy(x, z, y):
        yaw = rng.uniform(0, 360)
        m.g('caixa', x, y + 0.5, z, 0.5, 0.6, 1.8, '1a1a1a', yaw); m.g('caixa', x, y + 1.1, z, 0.6, 0.6, 0.6, rng.choice(['e63946', 'ffd23f', '2f6bea']), yaw)
        m.g('esf', x, y + 1.8, z, 0.5, 0.5, 0.5, 'f4f4f4')
    esp(m, 30, 1.5, limites(m, 30), motoboy, folga=1, perto=10)
    m.corrida(rampas=((0.55, 9),))
    return m


# ================================================================== 7. SÃO PAULO · 25 DE MARÇO (3 voltas, mercado)
def vinte_cinco():
    rng = random.Random(107)
    pts = laco(rng, n=18, R=130, aspeto=1.5, amps=((2, 0.18), (3, 0.12), (6, 0.06)), y_amp=(7, 3), y_base=5, w=(6.0, 7.5))
    P = Pista(pts); m = Mapa('ITM_25Marco', 'saopaulo', P, 107)
    ex = dict(ceu='dia', camadas=['rk_calcada', 'rk_asfalto', 'rk_betao', 'rk_ladrilho'], estrada='rk_estrada_asfalto', muro='barreira',
              sol='fff0d0', solInt=1.8, solAlt=48, solRumo=-30, ceuHdri='kloofendal')
    guardar(m, P, ex, lambda X, Z: 3 + 3 * ruido2(X, Z, 140, 11))
    cores = ['e63946', 'ffd23f', '2f6bea', '3bb84a', 'ff7ab8', 'ff9f1c', '8a2fff', 'f4f4f4']
    def banca(x, z, y, i, l):   # bancas com toldos às cores e mercadoria pendurada
        yaw = P.yaw[i]
        m.g('caixa', x, y, z, 2.2, 1.0, 3.4, '9a7a5a', yaw); m.g('caixa', x, y + 2.6, z, 2.8, 0.15, 3.8, rng.choice(cores), yaw)
        for k in range(4): m.g('caixa', x, y + 1.1, z + (k - 1.5) * 0.8, 0.6, 0.6, 0.6, rng.choice(cores), yaw)
        for k in range(3): m.g('cil', x + rng.uniform(-0.8, 0.8), y + 1.6, z + rng.uniform(-1.4, 1.4), 0.2, 0.8, 0.2, rng.choice(cores))
    ao_longo(m, 5, 2.2, banca)
    def multidao(x, z, y):
        for k in range(6):
            m.g('caixa', x + rng.uniform(-2, 2), y, z + rng.uniform(-2, 2), 0.5, rng.uniform(1.5, 1.85), 0.4, rng.choice(cores))
    esp(m, 60, 2.5, limites(m, 40), multidao, folga=1, perto=14)
    def loja(x, z, y):
        larg, alt = rng.uniform(8, 14), rng.uniform(12, 28)
        predio(m, x, z, y, larg, alt, 12, rng.choice(['c8b8a0', 'd8c8b0', 'a8a098', 'e0d0c0']), rng.choice((0, 90)), 'cfe0f0')
        m.g('caixa', x, y + 3.5, z, larg + 0.4, 1.6, 12.4, rng.choice(cores))   # letreiro da loja
    esp(m, 90, 9, limites(m, 100), loja, folga=3, fora=12)
    # o Mercadão (Mercado Municipal): vitrais, torre do relógio e cúpulas
    c = P.P[:, [0, 2]].mean(0); x, z = c[0], c[1]
    if m.livre(x, z, 30, 4):
        y = m.chao(x, z)
        m.g('caixa', x, y - 2, z, 60, 16, 36, 'd8c09a', 0, COLIDE, 'fachada')
        for k in range(8): m.g('cil', x - 26 + k * 7.4, y + 6, z - 18.1, 5, 5, 0.2, rng.choice(['e63946', '2f6bea', 'ffd23f', '3bb84a']), 0, BRILHA)
        m.g('caixa', x, y + 14, z - 12, 8, 16, 8, 'd8c09a'); m.g('cil', x, y + 24, z - 16.1, 4, 4, 0.2, 'f4f4f4'); m.g('pir', x, y + 30, z - 12, 9, 6, 9, '6a8a6a')
        for dx in (-24, 24): m.g('esf', x + dx, y + 13, z, 10, 8, 10, '6a8a6a')
    m.corrida(rampas=((0.35, 8),))
    return m


# ================================================================== 8. SÃO PAULO · LIBERDADE (3 voltas, pôr do sol)
def liberdade():
    rng = random.Random(108)
    pts = laco(rng, n=18, R=140, aspeto=1.25, amps=((2, 0.2), (3, 0.12), (5, 0.07)), y_amp=(9, 4), y_base=7, w=(6.0, 7.5))
    P = Pista(pts); m = Mapa('ITM_Liberdade', 'saopaulo', P, 108)
    ex = dict(ceu='tarde', camadas=['rk_calcada', 'rk_asfalto', 'rk_betao', 'relva'], estrada='rk_estrada_asfalto', muro='barreira',
              sol='ffa060', solInt=1.5, solAlt=10, solRumo=-75, ambiente='8a6058', nevoeiroCor='f0a080', nevIni=120, nevFim=800,
              ceuTopo='5a4a8a', ceuChao='ffb070', ceuExposicao=1.0)
    guardar(m, P, ex, lambda X, Z: 4 + 5 * ruido2(X, Z, 150, 12), sem_aterro=((0.48, 0.56),))
    ao_longo(m, 6, 2.0, lambda x, z, y, i, l: lanterna_suzuran(m, x, z, y, P.yaw[i]))
    # viaduto com toriis (como o Viaduto Cidade de Osaka) e o grande torii da praça
    for f in (0.5, 0.52, 0.54):
        i = int(P.N * f); torii(m, P.P[i, 0], P.P[i, 2], P.P[i, 1], P.yaw[i] + 90, 2 * P.W[i] + 6, 10)
    i = int(P.N * 0.02); torii(m, P.P[i, 0], P.P[i, 2], P.P[i, 1], P.yaw[i] + 90, 2 * P.W[i] + 8, 12)
    cores = ['f4e8d8', 'e8d8c0', 'c8b8a8', 'f0d8c8']
    def loja(x, z, y):
        larg, alt = rng.uniform(7, 12), rng.uniform(8, 18); yaw = rng.choice((0, 90))
        predio(m, x, z, y, larg, alt, 10, rng.choice(cores), yaw, 'ffe0b0', brilho=True)
        m.g('caixa', x, y + 3, z, larg + 0.6, 0.4, 11, 'c8102e', yaw)   # toldo vermelho
        m.g('caixa', x, y + 4.4, z, 1.2, 3.2, 10.6, rng.choice(['ffd23f', 'f4f4f4', 'c8102e']), yaw, BRILHA)   # letreiro vertical
        m.g('esf', x + larg / 2 + 0.6, y + 2.6, z, 0.9, 1.2, 0.9, 'e63946', 0, BRILHA)   # lanterna de papel
    esp(m, 100, 8, limites(m, 100), loja, folga=3, fora=8)
    m.espalhar(30, 3, limites(m, 60), lambda x_, z_, y_: arvore_sakura(m, x_, z_, y_), folga=2)
    m.corrida(rampas=((0.3, 8), (0.75, 8)))
    return m


# ================================================================== 9. LISBOA · PONTE 25 DE ABRIL (3 voltas, cruza o tabuleiro e passa por baixo)
def ponte25():
    pts = []
    n = 24
    for k in range(n):
        t = 2 * math.pi * k / n
        x = 240 * math.sin(t); z = 150 * math.sin(t) * math.cos(t) * 1.5
        y = 16 + 12 * math.cos(t)   # t=0: lá em cima (tabuleiro) · t=pi: cá em baixo (passa por baixo)
        pts.append((x, y, z, 7.5))
    P = Pista(pts); m = Mapa('ITM_Ponte25', 'lisboa', P, 109)
    rng = m.rng
    for i in range(P.N):
        if abs(P.P[i, 0]) < 34 and abs(P.P[i, 2]) < 34: P.flags[i] |= SEM_PILAR
    ex = dict(ceu='dia', camadas=['relva', 'rk_calcada', 'rk_betao', 'rk_areia'], estrada='rk_estrada_asfalto', muro='barreira',
              sol='fff0d8', solInt=1.8, solAlt=40, solRumo=-50, ceuHdri='kloofendal', agua=-0.6)
    bx, bz = 240 / math.hypot(240, 225), 225 / math.hypot(240, 225)   # rumo do tabuleiro de cima (no cruzamento)
    def base(X, Z):
        rio = np.abs(X * bx + Z * bz)   # distância ao eixo do Tejo (perpendicular à ponte)
        return 4 + 14 * np.clip((rio - 70) / 120, 0, 1) - 7 * np.clip(1 - rio / 55, 0, 1) + 3 * ruido2(X, Z, 200, 13)
    guardar(m, P, ex, base)
    m.add('mar', (0, -0.6, 0), math.degrees(math.atan2(bx, bz)), (1400, 1, 110))   # o Tejo
    # a ponte suspensa por cima do cruzamento (o tabuleiro de cima é a pista)
    i = int(np.argmax(P.P[:, 1])); yaw = math.radians(P.yaw[i])
    d = np.array([math.sin(yaw), math.cos(yaw)])
    a = P.P[i, [0, 2]] - d * 380; b = P.P[i, [0, 2]] + d * 380
    ponte_suspensa(m, a, b, P.P[i, 1] - 0.4, 78, 16)
    # Cristo Rei na margem sul e o casario de Lisboa (cores pastel, telhados vermelhos) na margem norte
    cristo_rei(m, P.P[i, 0] + 220, P.P[i, 2] - 260, m.chao(P.P[i, 0] + 220, P.P[i, 2] - 260), 0.9)
    def casa(x, z, y):
        larg, alt = rng.uniform(7, 11), rng.uniform(8, 16)
        predio2(m, x, z, y, larg, alt, 9, rng.choice(['f2d8b0', 'f0e6d0', 'e8b4a0', 'f4d090', 'c8d8e8', 'f4f0e6']), rng.choice((0, 90, 180)),
                'ffe9c0', telhado='pir', varandas=True)
    esp(m, 160, 7, limites(m, 120), casa, folga=2, fora=10)
    # Torre de Belém e Padrão dos Descobrimentos junto ao rio
    x, z = P.P[i, 0] - 260, P.P[i, 2] + 120
    m.g('caixa', x, -2, z, 16, 14, 16, 'e8e0cc', 0, COLIDE); m.g('caixa', x, 10, z, 10, 20, 10, 'e8e0cc')
    for k in range(6): m.g('caixa', x - 4 + (k % 3) * 4, 30, z - 5 + (k // 3) * 10, 1.5, 2, 1.5, 'e8e0cc')
    m.g('pir', x + 60, -1, z + 10, 18, 40, 10, 'e8e4d8')
    m.espalhar(40, 3, limites(m, 80), lambda x_, z_, y_: m.add('palmeira', (x_, y_, z_), rng.uniform(0, 360), (1, 1.1, 1)), folga=2)
    m.corrida(rampas=((0.5, 8),))
    return m


# ================================================================== A-B: comum
def descida_ab(cena, tema, ordens, seed, extra, trocos, estrada_viva, estilos, decor, mar=None):
    ab = MapaAB(cena, tema, ajustar(ordens), seed, extra, regresso_lado=0, trocos=trocos, canal=3.5, incl_max=24.0, mar=mar)
    decor(ab)
    ab.estrada_viva(**estrada_viva)
    ab.corrida(tipo_bola=7, estilos=estilos)
    ab.gravar()
    return ab


def templo_aura():
    ordens = [('r', 140), ('c', 70, 90), ('r', 200), ('c', -110, 60), ('r', 180), ('c', 120, 55), ('r', 220), ('c', -90, 80),
              ('r', 200), ('c', 60, 110), ('r', 240), ('c', -140, 50), ('r', 200)]
    trocos = [dict(tipo='ponte', f0=0.12, f1=0.18, estilo='pedra', fundo=60.0, agua=False),
              dict(tipo='gruta', f0=0.36, f1=0.44, cristais=['ffd23f', 'fff0a0'], rocha='pedra_areia'),
              dict(tipo='ponte', f0=0.6, f1=0.66, estilo='pedra', fundo=60.0, agua=False),
              dict(tipo='vale', f0=0.8, f1=0.9)]
    extra = dict(ceu='tarde', camadas=['neve', 'rk_calcada', 'pedra_areia', 'neve'], estrada='rk_estrada_betao', muro='barreira', estradaCor='fff0d0',
                 sol='ffd890', solInt=2.0, solAlt=15, solRumo=-60, ceuTopo='7a9ad8', ceuChao='ffd8a0', ceuExposicao=1.3, ambiente='a89068',
                 nevoeiroCor='ffe8c0', nevIni=150, nevFim=1200)
    def decor(ab):
        m, P, rng, fim = ab.m, ab.P, ab.rng, ab.fim
        p0 = P.P[0]
        # o templo no céu: plataforma dourada, pilares e telhados em pagode
        m.g('cil', p0[0], p0[1] - 30, p0[2] - 40, 90, 30, 90, 'e8dcc0')
        for k in range(12):
            a = k * 30
            m.g('cil', p0[0] + math.cos(math.radians(a)) * 38, p0[1], p0[2] - 40 + math.sin(math.radians(a)) * 38, 2.4, 22, 2.4, 'f3c84a', 0, COLIDE)
        for k in range(3): m.g('pir', p0[0], p0[1] + 22 + k * 9, p0[2] - 40, 90 - k * 24, 6, 90 - k * 24, 'c8102e' if k % 2 == 0 else 'f3c84a')
        # nuvens douradas e ilhas a flutuar
        for _ in range(420):
            i_ = rng.randrange(0, fim); ld = rng.choice((-1, 1))
            q = ab.lado(i_, ld * (P.W[i_] + rng.uniform(10, 45)))
            m.g('esf', q[0], m.chao(q[0], q[2]) - rng.uniform(2, 6), q[2], rng.uniform(20, 50), rng.uniform(8, 16), rng.uniform(20, 50), rng.choice(['fff6e0', 'ffe8c0', 'fff0d8']))
        for _ in range(30):
            i_ = rng.randrange(0, fim); ld = rng.choice((-1, 1))
            q = ab.lado(i_, ld * (P.W[i_] + rng.uniform(18, 50)))
            y = m.chao(q[0], q[2]) + rng.uniform(14, 34)
            m.g('cil', q[0], y, q[2], 18, 4, 18, '6aa04a'); m.g('cone', q[0], y, q[2], 16, -18, 16, '8a7a5a')
            m.g('pir', q[0], y + 4, q[2], 10, 8, 10, 'c8102e')
        # portões dourados ao longo da descida (escadaria de aura)
        for f in np.linspace(0.04, 0.96, 18):
            i_ = int(fim * f); torii(m, P.P[i_, 0], P.P[i_, 2], P.P[i_, 1], P.yaw[i_] + 90, 2 * P.W[i_] + 6, 11, 'f3c84a')
        for f in np.linspace(0.05, 0.95, 12): m.add('g_luz', P.ponto(int(fim * f), 0, 9), 0, (50, 1.8, 1), 0xffd060)
    return descida_ab('ITM_TemploAura', 'aura_ab', ordens, 3401, extra, trocos, dict(cores=('f3c84a', 'fff6e0'), faixas=('f3c84a', 'c8102e', 'fff6e0', 'ffd23f')),
                      dict(poste=4, bomba=2, esmag=3, comboio=-1), decor)


def evereste():
    ordens = [('r', 120), ('c', -80, 70), ('r', 160), ('c', 130, 45), ('r', 200), ('c', -130, 45), ('r', 220), ('c', 100, 60),
              ('r', 180), ('c', -60, 120), ('r', 260), ('c', 80, 90), ('r', 220)]
    trocos = [dict(tipo='fenda', f0=0.2, f1=0.26, rocha='gelo'),
              dict(tipo='ponte', f0=0.33, f1=0.36, estilo='madeira', fundo=50.0, agua=False),
              dict(tipo='gruta', f0=0.5, f1=0.58, cristais=['bfe8ff', 'ffffff'], rocha='gelo'),
              dict(tipo='ponte', f0=0.68, f1=0.71, estilo='madeira', fundo=40.0, agua=False),
              dict(tipo='vale', f0=0.86, f1=0.96)]
    extra = dict(ceu='neve', camadas=['neve', 'gelo', 'rk_rocha', 'neve'], estrada='rk_estrada_betao', estradaCor='dfe6ef', muro='barreira',
                 sol='fff4e8', solInt=2.2, solAlt=28, solRumo=-40, ceuTopo='2a5ab8', ceuChao='e8f0fa', ceuExposicao=1.2, ambiente='9aa8c8',
                 nevoeiroCor='e0e8f4', nevIni=120, nevFim=900)
    def decor(ab):
        m, P, rng, fim = ab.m, ab.P, ab.rng, ab.fim
        # bandeiras de oração tibetanas no cume (fios de cinco cores)
        cores = ['2f6bea', 'f4f4f4', 'e63946', '3bb84a', 'ffd23f']
        for k in range(10):
            i_ = 2 + k * 3
            a = ab.lado(i_, -P.W[i_] - 4); b = ab.lado(i_, P.W[i_] + 4)
            for j in range(16):
                t = j / 15.0
                m.g('caixa', a[0] + (b[0] - a[0]) * t, P.P[i_, 1] + 7 - math.sin(t * math.pi) * 1.4, a[2] + (b[2] - a[2]) * t, 0.9, 1.0, 0.05, cores[j % 5], P.yaw[i_])
        # seracs de gelo azul na cascata do Khumbu
        for _ in range(800):
            i_ = rng.randrange(int(fim * 0.12), int(fim * 0.8)); ld = rng.choice((-1, 1))
            q = ab.lado(i_, ld * (P.W[i_] + rng.uniform(5, 35)))
            ab.g('caixa', q[0], q[2], rng.uniform(3, 9), rng.uniform(4, 14), rng.uniform(3, 9), rng.choice(['cfe8ff', 'a8d0f0', 'e8f6ff']), rng.uniform(0, 90), COLIDE, folga=2)
        # escadas de alumínio sobre as fendas (como no Evereste a sério) — ao lado da estrada, como decoração
        for _ in range(30):
            i_ = rng.randrange(int(fim * 0.2), int(fim * 0.8)); ld = rng.choice((-1, 1))
            q = ab.lado(i_, ld * (P.W[i_] + rng.uniform(10, 30)))
            y = m.chao(q[0], q[2]) + 0.3
            for s in (-0.5, 0.5): m.g('caixa', q[0] + s, y, q[2], 0.1, 0.1, 7, 'd8dde6', P.yaw[i_] + 90)
            for k in range(8): m.g('caixa', q[0], y, q[2] + (k - 3.5) * 0.8, 1.0, 0.08, 0.08, 'd8dde6', P.yaw[i_] + 90)
        # acampamento base na meta: tendas amarelas e laranja
        pe = P.P[fim]
        for k in range(40):
            x, z = pe[0] + rng.uniform(-120, 120), pe[2] + rng.uniform(-120, 120)
            if ab.g('pir', x, z, 4.2, 2.6, 3.4, rng.choice(['ffc61a', 'ff7a1a', 'e63946', '2f6bea']), rng.uniform(0, 360), 0, folga=2): pass
        for _ in range(260):
            i_ = rng.randrange(0, fim); ld = rng.choice((-1, 1))
            q = ab.lado(i_, ld * (P.W[i_] + rng.uniform(14, 50)))
            ab.g('cone', q[0], q[2], rng.uniform(10, 30), rng.uniform(15, 50), rng.uniform(10, 30), rng.choice(['e8f0fa', 'd8e4f0', '8a8a92']), 0, 0, folga=4)
    return descida_ab('ITM_Evereste', 'evereste_ab', ordens, 3402, extra, trocos, dict(cores=('e63946', 'f4f4f4'), faixas=('2f6bea', 'f4f4f4', 'e63946', 'ffd23f')),
                      dict(poste=1, bomba=2, esmag=3, comboio=-1), decor)


def minhocao():
    ordens = [('r', 300), ('c', 30, 150), ('r', 280), ('c', -40, 140), ('r', 260), ('c', 90, 60), ('r', 200), ('c', -100, 55),
              ('r', 240), ('c', 70, 80), ('r', 300)]
    trocos = [dict(tipo='ponte', f0=0.04, f1=0.3, estilo='ferro', fundo=14.0, agua=False),   # o elevado (Minhocão)
              dict(tipo='tunel', f0=0.52, f1=0.58, luz='fff8e8', faixa='ffd23f'),
              dict(tipo='ruela', f0=0.7, f1=0.8, arcos=False, roupa=['e63946', 'ffd23f', '2f6bea', 'f4f4f4'], cor_arco='b8b0a4')]
    extra = dict(ceu='noite', camadas=['rk_betao', 'rk_asfalto', 'rk_calcada', 'relva'], estrada='rk_estrada_asfalto', muro='barreira',
                 sol='a0b0e0', solInt=0.7, solAlt=30, solRumo=20, ambiente='3a4060', nevoeiroCor='3a4058', nevIni=80, nevFim=700,
                 ceuTopo='141a30', ceuChao='5a4048', ceuExposicao=0.6)
    def decor(ab):
        m, P, rng, fim = ab.m, ab.P, ab.rng, ab.fim
        for _ in range(1100):   # prédios de São Paulo de um lado e do outro, com grafitis nas empenas
            i_ = rng.randrange(0, fim); ld = rng.choice((-1, 1))
            q = ab.lado(i_, ld * (P.W[i_] + rng.uniform(6, 34)))
            sx, sy, sz = rng.uniform(12, 22), rng.uniform(18, 70), rng.uniform(12, 22)
            yaw = float(P.yaw[i_]) + (90 if ld > 0 else -90)
            tex = 'grafite' if rng.random() < 0.18 else 'fachada'
            ab.g('caixa', q[0], q[2], sx, sy, sz, rng.choice(['8a8e96', '6a6e78', 'b8b4aa', '9a8a78', 'c8c0b0']), yaw, COLIDE, tex, folga=3, dy=-0.5, assentar=True)
        # Edifício Copan (ondas brancas) e o Theatro Municipal perto da meta
        pe = P.P[fim]; yaw = float(P.yaw[fim])
        x, z = pe[0] + 70, pe[2] + 40
        for k in range(30):
            m.g('caixa', x + math.sin(k * 0.35) * 8, m.chao(x, z) + k * 3, z, 60, 0.8, 2.4, 'f4f0e8', 20)
            m.g('caixa', x + math.sin(k * 0.35) * 8, m.chao(x, z) + k * 3 + 1.4, z - 0.5, 58, 1.6, 1.4, '3a4050', 20)
        x, z = pe[0] - 80, pe[2] + 20
        m.g('caixa', x, m.chao(x, z) - 1, z, 40, 18, 30, 'd8c8a0', 0, COLIDE, 'fachada'); m.g('esf', x, m.chao(x, z) + 18, z, 14, 10, 14, '4a8a6a')
        for f in np.linspace(0.04, 0.3, 14):   # candeeiros do elevado
            i_ = int(fim * f); m.add('g_luz', P.ponto(i_, 0, 7), 0, (36, 1.6, 1), 0xffd8a0)
    return descida_ab('ITM_Minhocao', 'saopaulo_ab', ordens, 3403, extra, trocos, dict(cores=('e63946', 'f4f4f4'), faixas=('ffd23f', 'f4f4f4', '2f6bea', 'e63946')),
                      dict(poste=3, bomba=3, esmag=4, comboio=3), decor)


def fuga_aulas():
    ordens = [('r', 120), ('c', 90, 40), ('r', 160), ('c', -90, 40), ('r', 200), ('c', 120, 50), ('r', 240), ('c', -100, 60),
              ('r', 220), ('c', 60, 100), ('r', 260), ('c', -45, 120), ('r', 240)]
    trocos = [dict(tipo='tunel', f0=0.02, f1=0.12, luz='f8fbff', faixa='2f6bea', tex='fachada_escola', cor='f4f0e8'),   # salas e corredor
              dict(tipo='ruela', f0=0.2, f1=0.3, arcos=True, roupa=['2f6bea', 'f4f4f4', 'ffd23f'], cor_arco='f4f0e8', tex_arco='fachada_escola'),
              dict(tipo='tunel', f0=0.42, f1=0.5, luz='ffe8c0', faixa='e63946', tex='madeira', cor='a87a4a'),   # pavilhão
              dict(tipo='vale', f0=0.85, f1=0.96)]
    extra = dict(ceu='dia', camadas=['relva', 'rk_asfalto', 'rk_calcada', 'rk_betao'], estrada='rk_estrada_asfalto', muro='muro_pb',
                 sol='fff0d8', solInt=1.8, solAlt=42, solRumo=-30, ceuHdri='kloofendal')
    def decor(ab):
        m, P, rng, fim = ab.m, ab.P, ab.rng, ab.fim
        for _ in range(800):   # blocos da escola (fachadas brancas com janelas azuis) e árvores do recreio
            i_ = rng.randrange(0, fim); ld = rng.choice((-1, 1))
            q = ab.lado(i_, ld * (P.W[i_] + rng.uniform(6, 32)))
            if rng.random() < 0.5:
                ab.g('caixa', q[0], q[2], rng.uniform(16, 30), rng.uniform(8, 16), rng.uniform(12, 20), 'f4f0e8', float(P.yaw[i_]), COLIDE, 'fachada_escola', folga=3, dy=-0.5, assentar=True)
            else:
                y = m.chao(q[0], q[2])
                if ab.g('cil', q[0], q[2], 0.6, 3.2, 0.6, '6b4a2b', folga=2): m.g('esf', q[0], y + 2.4, q[2], 4.6, 4.2, 4.6, '3f7f2e')
        # cartazes, mochilas e a paragem do autocarro escolar à saída (meta)
        pe = P.P[fim]
        m.g('caixa', pe[0] + 18, m.chao(pe[0] + 18, pe[2]) + 0.6, pe[2], 2.6, 3.0, 11, 'ffc61a', float(P.yaw[fim]), COLIDE)
        for _ in range(60):
            i_ = rng.randrange(0, fim); q = ab.lado(i_, rng.choice((-1, 1)) * (P.W[i_] + 2.5))
            ab.g('caixa', q[0], q[2], 0.6, 0.8, 0.4, rng.choice(['e63946', '2f6bea', '3bb84a', 'ffd23f', 'ff7ab8']), rng.uniform(0, 360), 0, folga=1)
    return descida_ab('ITM_FugaAulas', 'colgaia_ab', ordens, 3404, extra, trocos, dict(cores=('2f6bea', 'f4f4f4'), faixas=('2f6bea', 'f4f4f4', 'ffd23f', 'e63946')),
                      dict(poste=3, bomba=3, esmag=0, comboio=-1), decor)


def reentrada():
    ordens = [('r', 160), ('c', 60, 120), ('r', 280), ('c', -80, 90), ('r', 300), ('c', 120, 60), ('r', 220), ('c', -120, 60),
              ('r', 260), ('c', 50, 140), ('r', 300)]
    trocos = [dict(tipo='tunel', f0=0.02, f1=0.1, luz='9ad8ff', faixa='2fe0ff', tex='metal_chao', cor='5a6478'),   # hangar da nave
              dict(tipo='vale', f0=0.14, f1=0.4),
              dict(tipo='gruta', f0=0.62, f1=0.72, cristais=['2fe0ff', 'b04aff'], rocha='rocha_vulcanica')]
    extra = dict(ceu='espaco', camadas=['rocha_vulcanica', 'rk_rocha', 'rk_terra', 'gelo'], estrada='rk_estrada_pit', muro='muro_neon',
                 sol='ffb080', solInt=2.0, solAlt=20, solRumo=40, ceuTopo='1a0a3a', ceuChao='ff7a3a', ceuExposicao=1.0, ambiente='5a3a6a',
                 nevoeiroCor='ff9a6a', nevIni=150, nevFim=1100)
    def decor(ab):
        m, P, rng, fim = ab.m, ab.P, ab.rng, ab.fim
        # chamas da reentrada na atmosfera ao longo do primeiro terço (rastos de fogo ao lado da estrada)
        for f in np.linspace(0.12, 0.4, 70):
            i_ = int(fim * f)
            for ld in (-1, 1):
                q = ab.lado(i_, ld * (P.W[i_] + 6))
                m.g('cone', q[0], P.P[i_, 1] + 2, q[2], 2.4, rng.uniform(8, 16), 2.4, rng.choice(['ff7a1a', 'ffd23f', 'ff3a1a']), 0, BRILHA)
        for _ in range(900):   # cristais e rochas do planeta
            i_ = rng.randrange(int(fim * 0.4), fim); ld = rng.choice((-1, 1))
            q = ab.lado(i_, ld * (P.W[i_] + rng.uniform(5, 40)))
            if rng.random() < 0.4: ab.g('cone', q[0], q[2], rng.uniform(2, 5), rng.uniform(6, 18), rng.uniform(2, 5), rng.choice(['2fe0ff', 'b04aff', '6a3aff']), rng.uniform(0, 90), BRILHA, folga=2)
            else: ab.g('esf', q[0], q[2], rng.uniform(4, 12), rng.uniform(3, 8), rng.uniform(4, 12), rng.choice(['5a4a6a', '3a3040', '7a5a5a']), 0, COLIDE, folga=2)
        pe = P.P[fim]   # a nave aterrada na meta
        m.g('caixa', pe[0] + 40, m.chao(pe[0] + 40, pe[2]), pe[2], 18, 8, 50, 'c8ccd4', float(P.yaw[fim]), COLIDE); m.g('pir', pe[0] + 40, m.chao(pe[0] + 40, pe[2]) + 8, pe[2], 16, 6, 46, '9aa0aa', float(P.yaw[fim]))
    return descida_ab('ITM_Reentrada', 'galactico_ab', ordens, 3405, extra, trocos, dict(cores=('2fe0ff', 'f4f4f4'), faixas=('2fe0ff', 'b04aff', 'f4f4f4', 'ff7a1a')),
                      dict(poste=1, bomba=10, esmag=4, comboio=3), decor)


def autodestruicao():
    ordens = [('r', 140), ('c', -90, 45), ('r', 200), ('c', 90, 45), ('r', 220), ('c', -120, 55), ('r', 240), ('c', 120, 55),
              ('r', 220), ('c', -60, 100), ('r', 280), ('c', 40, 140), ('r', 240)]
    trocos = [dict(tipo='tunel', f0=0.02, f1=0.14, luz='ff3a3a', faixa='ffd23f', tex='metal_chao', cor='4a5060'),
              dict(tipo='tunel', f0=0.32, f1=0.42, luz='ff3a3a', faixa='ffd23f', tex='metal_chao', cor='4a5060'),
              dict(tipo='fenda', f0=0.6, f1=0.68, rocha='rocha_vulcanica'),
              dict(tipo='vale', f0=0.86, f1=0.96)]
    extra = dict(ceu='noite', camadas=['metal_chao', 'rk_betao', 'rk_asfalto', 'rocha_vulcanica'], estrada='rk_estrada_betao', muro='barreira',
                 sol='ff8060', solInt=1.2, solAlt=25, solRumo=30, ambiente='5a2a2a', nevoeiroCor='5a2020', nevIni=80, nevFim=700,
                 ceuTopo='200a0a', ceuChao='ff4a1a', ceuExposicao=0.8)
    def decor(ab):
        m, P, rng, fim = ab.m, ab.P, ab.rng, ab.fim
        # alarmes vermelhos a piscar e incêndios pela base
        for f in np.linspace(0.02, 0.98, 40):
            i_ = int(fim * f); m.add('g_luz', P.ponto(i_, 0, 7), 0, (30, 2.2, 1), 0xff2a1a)
        for _ in range(600):
            i_ = rng.randrange(0, fim); ld = rng.choice((-1, 1))
            q = ab.lado(i_, ld * (P.W[i_] + rng.uniform(5, 32)))
            if rng.random() < 0.5:
                ab.g('caixa', q[0], q[2], rng.uniform(10, 22), rng.uniform(8, 26), rng.uniform(10, 22), rng.choice(['4a5060', '3a4050', '5a6478']), rng.uniform(0, 90), COLIDE, 'metal_chao', folga=3)
            else:
                y = m.chao(q[0], q[2])
                for k in range(3): m.g('cone', q[0] + rng.uniform(-2, 2), y, q[2] + rng.uniform(-2, 2), 3, rng.uniform(4, 10), 3, rng.choice(['ff7a1a', 'ffd23f', 'ff3a1a']), 0, BRILHA)
        pe = P.P[fim]   # plataforma de lançamento com o foguetão de fuga
        x, z = pe[0] + 50, pe[2]; y = m.chao(x, z)
        m.g('cil', x, y, z, 30, 2, 30, '3a3f46'); m.g('cil', x, y + 2, z, 8, 40, 8, 'e8e8e8'); m.g('cone', x, y + 42, z, 8, 10, 8, 'e63946')
    return descida_ab('ITM_Autodestruicao', 'mecha_ab', ordens, 3406, extra, trocos, dict(cores=('ff3a3a', 'ffd23f'), faixas=('ff3a3a', 'ffd23f', '1a1a1a', 'f4f4f4')),
                      dict(poste=6, bomba=7, esmag=10, comboio=-1), decor)


def rio_lava():
    ordens = [('r', 120), ('c', 120, 50), ('r', 180), ('c', -130, 45), ('r', 200), ('c', 90, 70), ('r', 260), ('c', -90, 70),
              ('r', 220), ('c', 60, 110), ('r', 260), ('c', -50, 130), ('r', 260)]
    trocos = [dict(tipo='fenda', f0=0.1, f1=0.18, rocha='rocha_vulcanica'),
              dict(tipo='ponte', f0=0.3, f1=0.34, estilo='pedra', fundo=30.0, agua=False),
              dict(tipo='gruta', f0=0.48, f1=0.56, cristais=['ff5a14', 'ffd23f'], rocha='rocha_vulcanica'),
              dict(tipo='ponte', f0=0.68, f1=0.72, estilo='pedra', fundo=30.0, agua=False),
              dict(tipo='floresta', f0=0.84, f1=0.94, copas=['2f6a2a', '3a7a30', '24562a'])]
    extra = dict(ceu='tarde', camadas=['rocha_vulcanica', 'lava', 'rk_rocha', 'relva_escura'], estrada='rk_estrada_fissurado', muro='barreira',
                 sol='ff9a60', solInt=1.8, solAlt=18, solRumo=-40, ambiente='6a3a2a', nevoeiroCor='a04a2a', nevIni=120, nevFim=900,
                 ceuTopo='3a1a1a', ceuChao='ff8a3a', ceuExposicao=0.9)
    def decor(ab):
        m, P, rng, fim = ab.m, ab.P, ab.rng, ab.fim
        p0 = P.P[0]   # a cratera no topo, a deitar lava
        m.g('cil', p0[0], p0[1] - 6, p0[2] - 50, 70, 2, 70, 'ff5a14', 0, BRILHA); m.add('g_luz', (p0[0], p0[1] + 20, p0[2] - 50), 0, (120, 3.0, 1), 0xff6a20)
        for _ in range(160):   # rios de lava que cortam o caminho ao lado da estrada
            i_ = rng.randrange(0, int(fim * 0.8)); ld = rng.choice((-1, 1))
            q = ab.lado(i_, ld * (P.W[i_] + rng.uniform(8, 40)))
            y = m.chao(q[0], q[2])
            m.g('caixa', q[0], y - 0.3, q[2], rng.uniform(3, 6), 0.6, rng.uniform(12, 30), 'ff5a14', float(P.yaw[i_]) + rng.uniform(40, 140), BRILHA)
        for _ in range(650):
            i_ = rng.randrange(0, fim); ld = rng.choice((-1, 1))
            q = ab.lado(i_, ld * (P.W[i_] + rng.uniform(5, 38)))
            ab.g('esf', q[0], q[2], rng.uniform(4, 12), rng.uniform(3, 8), rng.uniform(4, 12), rng.choice(['3a2a28', '2a1e1c', '4a3a34']), 0, COLIDE, folga=2)
        pe = P.P[fim]   # acampamento Dino na meta (tendas azuis e bandeiras)
        for k in range(16):
            x, z = pe[0] + rng.uniform(-80, 80), pe[2] + rng.uniform(-80, 80)
            if ab.g('pir', x, z, 7, 4.5, 7, '2f6bea', 0, 0, folga=2): m.g('cil', x, m.chao(x, z), z, 0.15, 8, 0.15, '4a3a2a')
    return descida_ab('ITM_RioLava', 'batalha_ab', ordens, 3407, extra, trocos, dict(cores=('ff5a14', 'ffd23f'), faixas=('ff5a14', 'ffd23f', '2f6bea', '3a2a28')),
                      dict(poste=8, bomba=12, esmag=1, comboio=-1), decor)


MAPAS = dict(caves=caves_gaia, neoporto=neo_porto, clube=clube_literatura, cripto=bolsa_cripto, hospital=hospital,
             paulista=paulista, marco=vinte_cinco, liberdade=liberdade, ponte25=ponte25,
             templo=templo_aura, evereste=evereste, minhocao=minhocao, fuga=fuga_aulas, reentrada=reentrada, autodestruicao=autodestruicao, riolava=rio_lava)

if __name__ == '__main__':
    for n in (sys.argv[1:] or list(MAPAS)):
        m = MAPAS[n]()
        if hasattr(m, 'gravar') and isinstance(m, Mapa):
            if hasattr(m.pista, 'auto_cruzamentos'):
                maus = m.pista.auto_cruzamentos()
                if maus: print('  AVISO', n, 'cruzamentos a menos de 6 m:', len(maus))
            m.gravar()
