# Mapas do lote 2: Escritório (pista de brinquedo), Cidade das Nuvens, Castelo Assombrado e Roma Antiga.
# Correr: python3 mapas_lote2.py [nome...]
import math, sys, random
import numpy as np
from mapas_base import Pista, Mapa, Terreno, laco, ruido2, BRILHA, COLIDE, METAL, RODA_Y, RODA_Z, LANCIL, PONTE, SEM_MURO_E, SEM_MURO_D, SEM_PILAR
from mapas_novos import arvore_redonda, pinheiro, rocha, predio, luzinhas, arco_gigante, pos_lado, ao_longo, limites, camadas_por, C4

def curvas_lancil(P, lim=1.0):
    for i in range(P.N):
        if abs(P.curva[i]) > lim: P.flags[i] |= LANCIL

# ================================================================== 21. Escritório (os karts são brinquedos)
def escritorio():
    rng = random.Random(21)
    DY = 24.0                                   # altura da pista por cima da secretária = DY + 1.3
    MESA = 22.0                                 # tampo da secretária grande (a pista vai 3 m acima, em suportes)
    pts = [(-150, 0.3, -112, 6), (-60, 0.3, -118, 6), (20, 0.3, -116, 6), (95, 0.3, -104, 6), (150, 2.5, -82, 6),
           (176, 9, -48, 6), (190, 17, -10, 6), (186, DY + 1.3, 30, 6), (165, DY + 1.3, 66, 6), (110, DY + 1.3, 80, 6),
           (50, DY + 1.3, 76, 6), (12, DY + 1.3, 52, 6), (-24, 19, 30, 6), (-70, 9, 32, 6), (-118, 2, 46, 6),
           (-170, 0.3, 40, 6), (-205, 0.3, 0, 6), (-210, 0.3, -60, 6), (-190, 0.3, -98, 6)]
    P = Pista(pts, suave_y=12)
    m = Mapa('ITM_Escritorio', 'escritorio', P, 21)
    m.extra = dict(interior=True, estrada='neve', estradaCor='ff7a12', muro='neve', muroCor='ff8c1a',
                   sol='fff4e0', solInt=0.35, solAlt=70, solRumo=-20, ambiente='8c8a96', nevoeiroCor='d8d4cc', nevIni=250, nevFim=900,
                   ceuTopo='d8d4cc', ceuChao='b8b4ac', ceuExposicao=1.0)
    # suportes de pista de brinquedo onde a pista vai no ar (rampas), nunca em cima da secretária
    for i in range(P.N):
        x, y, z = P.P[i]
        em_cima = (10 < x < 205) and (22 < z < 100) and y > MESA
        if y > 2.5 and not em_cima: P.flags[i] |= PONTE
        elif em_cima and i % 8 == 0:
            # suportes de plástico laranja da pista de brinquedo, assentes no tampo
            for lado in (-1, 1):
                q = P.ponto(i, lado * (P.W[i] - 0.6))
                m.g('caixa', q[0], MESA, q[2], 1.2, y - MESA - 0.5, 1.6, 'ff7a12', r=P.yaw[i])
    curvas_lancil(P, 1.4)
    # sala: alcatifa, paredes, teto com luzes
    X0, X1, Z0, Z1, H = -280, 280, -200, 200, 110
    m.g('caixa', 0, -1, 0, X1 - X0, 1, Z1 - Z0, '4f5f72', flags=COLIDE)
    for (x, z, sx, sz) in ((0, Z0, X1 - X0, 4), (0, Z1, X1 - X0, 4), (X0, 0, 4, Z1 - Z0), (X1, 0, 4, Z1 - Z0)):
        m.g('caixa', x, -1, z, sx, H + 1, sz, 'e6e1d6', flags=COLIDE)
        m.g('caixa', x, 0, z, sx + 1, 3, sz + 1, '6a5a4a')                        # rodapé
    m.g('caixa', 0, H, 0, X1 - X0 + 8, 3, Z1 - Z0 + 8, 'f4f2ee')                     # teto
    for x in range(-210, 211, 70):
        for z in range(-140, 141, 70):
            m.g('caixa', x, H - 0.6, z, 26, 0.6, 12, 'fffbe8', flags=BRILHA)
    for x in (-160, 0, 160):
        for z in (-100, 100):
            m.add('g_luz', (x, H - 12, z), 0, (150, 1.4, 1), 0xfff2d8)
    # janelas (céu azul lá fora) e quadro branco, relógio e porta
    for x in (-180, -60, 60, 180):
        m.g('caixa', x, 30, Z1 - 2.6, 80, 50, 0.6, 'bfe6ff', flags=BRILHA)
        m.g('caixa', x, 54.5, Z1 - 3, 82, 2, 1.2, 'f4f4f4')
        m.g('caixa', x, 29, Z1 - 3, 82, 2, 1.2, 'f4f4f4')
    m.g('caixa', X0 + 2.6, 20, 40, 0.6, 46, 110, 'ffffff')                             # quadro branco
    for k, c in enumerate(('2f6bea', 'e63946', '3bb84a')):
        m.g('caixa', X0 + 3, 30 + k * 8, 10 + k * 25, 0.4, 2, 40, c)
    m.g('cilh', X1 - 2.5, 62, 0, 18, 18, 1.2, 'ffffff')                                  # relógio
    m.g('cilh', X1 - 3.2, 62, 0, 2, 2, 0.4, '202020')
    m.g('caixa', X1 - 3.2, 66, 0, 0.4, 8, 0.8, '202020')
    m.g('caixa', 120, -1, Z0 + 2.6, 50, 80, 1.2, '8a6a4a')                              # porta
    # secretária grande (a pista corre por cima)
    def secretaria(x0, x1, z0, z1, y):
        m.g('caixa', (x0 + x1) / 2, y - 3, (z0 + z1) / 2, x1 - x0, 3, z1 - z0, 'b88a5a', flags=COLIDE, tex='madeira')
        for (x, z) in ((x0 + 5, z0 + 5), (x1 - 5, z0 + 5), (x0 + 5, z1 - 5), (x1 - 5, z1 - 5)):
            m.g('caixa', x, 0, z, 5, y - 3, 5, '3a3a40', flags=COLIDE)
    secretaria(10, 205, 22, 100, MESA)
    secretaria(-250, -120, 110, 185, MESA)
    # coisas em cima da secretária grande (longe da pista: o meio do tampo fica livre)
    def monitor(x, z, y, yaw):
        m.g('caixa', x, y, z, 10, 1, 7, '2a2a30', r=yaw)
        m.g('caixa', x, y + 1, z, 2, 9, 2, '2a2a30', r=yaw)
        m.g('caixa', x, y + 8, z, 40, 24, 2.4, '18181c', r=yaw)
        m.g('caixa', x, y + 9.2, z + 1.3, 37, 21.5, 0.3, '3a78d8', r=yaw, flags=BRILHA)
    monitor(100, 92, MESA, 0)
    m.g('caixa', 100, MESA, 50, 36, 1.4, 11, '2a2a30')                                      # teclado
    for k in range(12): m.g('caixa', 86 + k * 2.6, MESA + 1.4, 50, 2, 0.6, 9, 'e8e8ec')
    m.g('esf', 128, MESA, 50, 4, 2.2, 6, 'e8e8ec')                                          # rato
    def caneca(x, z, y, cor):
        m.g('cil', x, y, z, 6, 7, 6, cor, flags=COLIDE)
        m.g('cil', x, y + 6.95, z, 5, 0.1, 5, '4a2a14')
        m.g('cilh', x + 3.6, y + 3.5, z, 1, 4, 3, cor, r=90)
    caneca(60, 52, MESA, 'ffffff'); caneca(150, 52, MESA, 'e63946')
    for k in range(5):                                                                    # copo dos lápis
        m.g('cil', 40, MESA, 92, 5, 7, 5, '2f6bea')
    for k, c in enumerate(('ffd23f', 'e63946', '3bb84a', 'ff9f1c')):
        m.g('cil', 39 + k * 0.8, MESA + 6, 91 + (k % 2), 0.7, 9, 0.7, c)
    for k in range(5):                                                                    # pilha de papéis
        m.g('caixa', 72, MESA + k * 0.5, 50, 21, 0.5, 28, 'fafafa', r=rng.uniform(-6, 6))
    for k, c in enumerate(('ffe45c', 'ff8ac8', '7ae0ff', 'a8ff7a')):                      # post-its
        m.g('caixa', 140 + k * 6, MESA, 48 + (k % 2) * 6, 5, 0.3, 5, c, r=rng.uniform(-15, 15))
    m.g('cil', 192, MESA, 92, 9, 7, 9, 'c8643a'); m.g('esf', 192, MESA + 7, 92, 14, 14, 14, '3f8f3a')   # planta
    m.g('caixa', 25, MESA, 30, 16, 6, 9, '9a9aa4', flags=COLIDE)                          # agrafador
    # secretária pequena: portátil, livros, candeeiro
    y2 = MESA
    m.g('caixa', -185, y2, 145, 30, 1.2, 20, 'b8bcc4')
    m.g('caixa', -185, y2 + 1.2, 155, 30, 18, 1, 'b8bcc4', r=0)
    m.g('caixa', -185, y2 + 2, 155.6, 27, 15, 0.2, '3a78d8', flags=BRILHA)
    for k, c in enumerate(('7a2a2a', '2a4a7a', 'e0b040', '3a6a3a')):
        m.g('caixa', -230, y2 + k * 4, 130, 16, 4, 24, c, r=k * 5)
    m.g('cil', -140, y2, 170, 8, 1, 8, '2a2a30'); m.g('cil', -140, y2 + 1, 170, 1.2, 20, 1.2, '2a2a30')
    m.g('cone', -140, y2 + 19, 170, 10, 6, 10, 'ffd23f'); m.add('g_luz', (-140, y2 + 16, 170), 0, (40, 1.5, 1), 0xfff0c0)
    # no chão: cadeira, caixote do lixo, caixas de cartão, livros gigantes, lápis caídos, bolinhas de papel
    def cadeira(x, z):
        m.g('cil', x, 0, z, 14, 1, 14, '2a2a30')
        m.g('cil', x, 1, z, 2.4, 13, 2.4, '6a6a70')
        m.g('cil', x, 14, z, 22, 3, 22, '2f3a6a', flags=COLIDE)
        m.g('caixa', x, 17, z - 10, 20, 22, 3, '2f3a6a')
    cadeira(-185, 92); cadeira(95, 115)
    m.g('cil', -60, 0, 150, 18, 24, 18, '7a8088', flags=COLIDE); m.g('cil', -60, 23.9, 150, 16, 0.2, 16, '30343a')
    for k in range(3):
        m.g('esf', -60 + rng.uniform(-4, 4), 24, 150 + rng.uniform(-4, 4), 5, 4, 5, 'fafafa')
    for (x, z) in ((240, -150), (240, -110), (215, -150)):
        m.g('caixa', x, 0, z, 30, 22, 30, 'c8a070', r=rng.uniform(-8, 8), flags=COLIDE)
        m.g('caixa', x, 22, z, 30, 0.4, 4, 'b89060')
    for k, c in enumerate(('c83a3a', '3a5ac8', '3ac86a', 'e0b040', '8a3ac8')):
        m.g('caixa', 230, k * 7, 100, 50, 7, 70, c, r=k * 4, flags=COLIDE)
    for (x, z, yaw, c) in ((-100, -40, 30, 'ffd23f'), (40, -40, -60, 'e63946'), (-130, -160, 80, '3bb84a')):
        m.g('cilh', x, 0, z, 3, 3, 60, c, r=yaw, flags=COLIDE)
    m.espalhar(10, 3, (-260, -180, 260, 180), lambda x, z, y: m.g('esf', x, 0, z, 6, 5, 6, 'f4f4f4'), folga=3)
    # aviões de papel pendurados
    for k in range(6):
        x, z = rng.uniform(-220, 220), rng.uniform(-160, 160)
        m.g('pir', x, 60 + rng.uniform(0, 25), z, 4, 1.4, 12, 'ffffff', r=rng.uniform(0, 360))
    m.corrida(candeeiros=0, arco=True, dirigivel=False)
    return m

# ================================================================== 22. Cidade das Nuvens (se cais da pista, cais no vazio)
def nuvens():
    rng = random.Random(22)
    pts = laco(rng, n=20, R=175, aspeto=1.2, amps=((2, 0.2), (3, 0.16), (5, 0.08)), y_amp=(12, 6), y_base=80, w=(6.5, 9))
    P = Pista(pts)
    m = Mapa('ITM_Nuvens', 'nuvens', P, 22)
    m.extra = dict(vazio=True, estrada='metal_chao', estradaCor='e8e0d8', sol='ffd6a8', solInt=2.2, solAlt=18, solRumo=-60,
                   ambiente='a88c8c', nevoeiroCor='f6c49a', nevIni=280, nevFim=1300, ceuTopo='f08a5a', ceuChao='ffd8a8', ceuExposicao=1.25,
                   muro='barreira', muroCor='fff4ec')
    # v0.7.1: muros dos dois lados como nos outros mapas (antes não havia e os bots/jogadores caíam para o vazio)
    P.flags[:] |= SEM_PILAR
    curvas_lancil(P)
    N = P.N
    # tabuleiro por baixo da estrada (branco com friso dourado) e luzes de presença nas bermas
    for i in range(0, N, 3):
        q = P.ponto(i); w = P.W[i]
        m.g('caixa', q[0], q[1] - 2.6, q[2], 2 * w + 1.2, 2.2, 6.6, 'eae4dc', r=P.yaw[i])
        m.g('caixa', q[0], q[1] - 0.9, q[2], 2 * w + 1.4, 0.5, 6.6, 'd8a848', r=P.yaw[i], flags=METAL)
        if i % 9 == 0:
            for lado in (-1, 1):
                x, z = pos_lado(P, i, lado * (w + 0.4))
                m.g('esf', x, q[1] - 0.6, z, 0.5, 0.5, 0.5, 'ffb060', flags=BRILHA)
        # nuvens fofas encostadas por fora dos muros (a barreira parece feita de nuvens)
        for lado in (-1, 1):
            x, z = pos_lado(P, i, lado * (w + 2.4))
            m.g('esf', x, q[1] - 1.4, z, 4.2, 3.0, 5.0, 'fff8f2', r=P.yaw[i])
    # ilhas voadoras debaixo de alguns troços
    def ilha(cx, cy, cz, r):
        m.g('esf', cx, cy - r * 0.7 - 0.6, cz, r * 2, r * 0.7, r * 2, 'b89a78')
        m.g('cone', cx, cy - r * 0.4, cz, r * 1.4, -r * 1.6, r * 1.4, '8a7058', r=rng.uniform(0, 90))
        m.g('cil', cx, cy - 1.0, cz, r * 1.9, 0.4, r * 1.9, '7ab84a')
        for k in range(rng.randint(3, 6)):
            a = rng.uniform(0, 6.28); d = rng.uniform(0.3, 0.8) * r
            x, z = cx + math.cos(a) * d, cz + math.sin(a) * d
            if m.livre(x, z, 2, folga=1): arvore_redonda(m, x, z, cy - 0.2, rng.uniform(0.7, 1.1), folha='5aa848')
    for f in (0.1, 0.32, 0.55, 0.78):
        i = int(f * N); q = P.ponto(i)
        ilha(q[0], q[1] - 0.6, q[2], rng.uniform(18, 26))
    # ventiladores gigantes por baixo de outros troços (as pás rodam)
    for f in (0.2, 0.45, 0.67, 0.9):
        i = int(f * N); q = P.ponto(i); y = q[1] - 5
        m.g('cil', q[0], y - 2, q[2], 46, 4, 46, '3a3f4a', flags=METAL)
        m.g('cil', q[0], y - 2.2, q[2], 40, 0.4, 40, '6ad0ff', flags=BRILHA)
        for k in range(4):
            m.g('caixa', q[0], y + 1.8, q[2], 5, 0.5, 38, 'c8ccd4', r=k * 45, flags=RODA_Y | METAL)
        m.g('cil', q[0], y + 1.5, q[2], 6, 2, 6, 'd8a848', flags=METAL)
        m.g('cone', q[0], y - 2, q[2], 10, -24, 10, '3a3f4a')
    # cidade flutuante no meio (cúpulas, torres e um pilar que desce para as nuvens)
    c = P.P.mean(0); cx, cz = c[0], c[2]; cy = P.P[:, 1].min() - 25
    m.g('cil', cx, cy, cz, 130, 8, 130, 'eae4dc')
    m.g('cil', cx, cy + 7.8, cz, 132, 1, 132, 'd8a848', flags=METAL)
    m.g('cone', cx, cy, cz, 40, -90, 40, 'c8c0b4')
    m.g('esf', cx, cy + 8, cz, 50, 34, 50, 'f4ece0')
    for k in range(10):
        a = k * 0.628; x, z = cx + math.cos(a) * 46, cz + math.sin(a) * 46
        h = rng.uniform(14, 40)
        m.g('cil', x, cy + 8, z, 8, h, 8, 'f4ece0')
        m.g('esf', x, cy + 8 + h, z, 10, 6, 10, 'e8a060')
        m.g('cil', x, cy + 8 + h * 0.6, z, 8.4, 1, 8.4, 'ffd080', flags=BRILHA)
    m.g('cil', cx, cy + 40, cz, 6, 30, 6, 'f4ece0'); m.g('esf', cx, cy + 70, cz, 12, 12, 12, 'ffd080', flags=BRILHA)
    m.add('g_luz', (cx, cy + 50, cz), 0, (160, 2.0, 1), 0xffc890)
    # mar de nuvens lá em baixo e nuvens soltas à altura da pista
    for k in range(70):
        x, z = rng.uniform(-700, 700), rng.uniform(-700, 700)
        s = rng.uniform(40, 120)
        m.g('esf', x, rng.uniform(-10, 20), z, s, s * 0.35, s * 0.8, rng.choice(['fff2e6', 'ffe8d8', 'fde0c8']))
    for k in range(30):
        x, z = rng.uniform(-500, 500), rng.uniform(-500, 500)
        if not m.livre(x, z, 30, folga=10): continue
        s = rng.uniform(15, 35)
        m.g('esf', x, rng.uniform(50, 130), z, s, s * 0.4, s * 0.7, 'fff6ee')
    # naves de nuvem (a pairar, longe da pista)
    for k in range(6):
        x, z = rng.uniform(-350, 350), rng.uniform(-350, 350)
        if not m.livre(x, z, 12, folga=15): continue
        y = rng.uniform(95, 140)
        m.g('esf', x, y, z, 6, 3, 14, 'eae4dc', r=rng.uniform(0, 360))
        m.g('esf', x, y + 1.6, z, 3, 2, 4, '6ad0ff', flags=BRILHA)
    m.corrida(chevrons=False, candeeiros=0, dirigivel=True, alt_dirigivel=40)
    return m

# ================================================================== 23. Castelo Assombrado
def castelo():
    rng = random.Random(23)
    pts = laco(rng, n=20, R=180, aspeto=1.1, amps=((2, 0.18), (3, 0.15), (5, 0.09)), y_amp=(9, 5), y_base=4, w=(6.5, 9))
    P = Pista(pts)
    m = Mapa('ITM_Castelo', 'castelo', P, 23)
    m.extra = dict(ceu='noite', camadas=['relva_escura', 'terra', 'pedra_castelo', 'lama'], muro='pedra_castelo', muroCor='b0a8c0',
                   estrada='pedra_castelo', estradaCor='8a8494',
                   sol='9aa8ff', solInt=0.7, solAlt=35, solRumo=120, ambiente='2c2640', nevoeiroCor='241c38', nevIni=40, nevFim=330,
                   ceuTopo='120a24', ceuChao='2a1a40', ceuExposicao=0.5)
    c = P.P.mean(0); cx, cz = c[0], c[2]
    def base(X, Z):
        d = np.hypot(X - cx, Z - cz)
        return 3 + 4 * ruido2(X, Z, 160, 23) + np.clip(1 - d / 90, 0, 1) * 22
    Terreno(m, base)
    # castelo no morro do meio: muralha com ameias, 4 torres com telhado em bico, torre de menagem
    y0 = m.chao(cx, cz)
    pedra, escura, telhado = '6a6474', '4a4454', '2a1a3a'
    L = 60
    for (dx, dz, sx, sz) in ((0, -L / 2, L, 4), (0, L / 2, L, 4), (-L / 2, 0, 4, L), (L / 2, 0, 4, L)):
        m.g('caixa', cx + dx, y0 - 4, cz + dz, sx, 18, sz, pedra, flags=COLIDE, tex='pedra_castelo')
        n = int(max(sx, sz) / 4)
        for k in range(n):
            if k % 2: continue
            t = -max(sx, sz) / 2 + 2 + k * 4
            m.g('caixa', cx + dx + (t if sx > sz else 0), y0 + 14, cz + dz + (t if sz > sx else 0), 2.2, 2, 4.4, pedra)
    for (dx, dz) in ((-1, -1), (1, -1), (-1, 1), (1, 1)):
        x, z = cx + dx * L / 2, cz + dz * L / 2
        m.g('cil', x, y0 - 4, z, 12, 26, 12, pedra, flags=COLIDE)
        m.g('cone', x, y0 + 22, z, 15, 14, 15, telhado)
        m.g('caixa', x, y0 + 12, z + 6.1, 1.6, 3, 0.3, 'ffcf5a', flags=BRILHA)
    m.g('caixa', cx, y0 - 4, cz, 24, 42, 24, escura, flags=COLIDE, tex='pedra_castelo')
    m.g('pir', cx, y0 + 38, cz, 28, 16, 28, telhado)
    for k in range(4):
        m.g('caixa', cx - 6 + k * 4, y0 + 24, cz + 12.2, 1.6, 4, 0.3, 'b04aff' if k % 2 else 'ffcf5a', flags=BRILHA)
    m.add('g_luz', (cx, y0 + 30, cz + 20), 0, (90, 2.5, 1), 0xb04aff)
    # lua cheia
    m.g('esf', cx + 300, 260, cz + 520, 90, 90, 90, 'fff4d0', flags=BRILHA)
    # portão sobre a pista (uma das retas)
    i = int(0.25 * P.N); q = P.ponto(i)
    arco_gigante(m, q[0], q[2], q[1] - 1, P.W[i] * 2 + 8, 12, P.yaw[i], '5a5464', esp=4)
    for lado in (-1, 1):
        x, z = pos_lado(P, i, lado * (P.W[i] + 6))
        m.g('cil', x, q[1] - 1, z, 7, 18, 7, '5a5464', flags=COLIDE); m.g('cone', x, q[1] + 17, z, 9, 8, 9, telhado)
    # cemitério: lápides, cruzes, vedação
    def lapide(x, z, y):
        k = rng.uniform(0.8, 1.3); yaw = rng.uniform(-15, 15)
        if rng.random() < 0.6:
            m.g('caixa', x, y - 0.3, z, 2.2 * k, 3 * k, 0.6 * k, '7a7484', r=yaw, flags=COLIDE)
            m.g('cilh', x, y + 2.7 * k, z, 2.2 * k, 2.2 * k, 0.6 * k, '7a7484', r=yaw)
        else:
            m.g('caixa', x, y - 0.3, z, 0.6 * k, 4 * k, 0.6 * k, '5a5464', r=yaw, flags=COLIDE)
            m.g('caixa', x, y + 2.4 * k, z, 2.4 * k, 0.6 * k, 0.6 * k, '5a5464', r=yaw)
    m.espalhar(90, 2, limites(m, 40), lapide, folga=2, longe=40)
    # árvores mortas, abóboras com cara, fantasmas, lanternas
    def morta(x, z, y):
        k = rng.uniform(1, 1.6)
        m.g('cil', x, y - 0.5, z, 1.2 * k, 9 * k, 1.2 * k, '2a2028', flags=COLIDE)
        for j in range(4):
            a = rng.uniform(0, 360)
            m.g('caixa', x, y + (4 + j * 1.4) * k, z, 0.5 * k, 0.5 * k, (4 + rng.uniform(0, 3)) * k, '2a2028', r=a)
    m.espalhar(60, 3, limites(m, 80), morta, folga=2)
    def abobora(x, z, y):
        k = rng.uniform(1.2, 2.2)
        m.g('esf', x, y - 0.3, z, 3 * k, 2.4 * k, 3 * k, 'ff8a1a', flags=COLIDE)
        m.g('cil', x, y + 1.9 * k, z, 0.4 * k, 0.8 * k, 0.4 * k, '3a6a2a')
        yaw = rng.uniform(0, 360); ca, sa = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
        for dx in (-0.6, 0.6):
            m.g('pir', x + ca * dx * k + sa * 1.45 * k, y + 1.0 * k, z - sa * dx * k + ca * 1.45 * k, 0.6 * k, 0.6 * k, 0.3 * k, 'ffe060', r=yaw, flags=BRILHA)
        m.g('caixa', x + sa * 1.48 * k, y + 0.4 * k, z + ca * 1.48 * k, 1.4 * k, 0.35 * k, 0.2 * k, 'ffe060', r=yaw, flags=BRILHA)
    m.espalhar(36, 2.5, limites(m, 30), abobora, folga=1.5, longe=20)
    def fantasma(x, z, y):
        h = y + rng.uniform(4, 9)
        m.g('esf', x, h, z, 3, 3.4, 3, 'e8f0ff', flags=BRILHA)
        m.g('cone', x, h - 2.6, z, 3, 3, 3, 'd0dcf8')
        for dx in (-0.6, 0.6): m.g('esf', x + dx, h + 1.9, z + 1.3, 0.6, 0.8, 0.3, '101018')
    m.espalhar(16, 3, limites(m, 40), fantasma, folga=4, longe=30)
    ao_longo(m, 16, 2.2, lambda x, z, y, i, l: (m.g('cil', x, y, z, 0.3, 4, 0.3, '2a2028'),
                                                  m.g('caixa', x, y + 4, z, 0.9, 1.2, 0.9, ['b04aff', '6aff8a'][i // 16 % 2], flags=BRILHA)))
    for k in range(10):
        q = P.ponto(int(k / 10 * P.N), P.W[int(k / 10 * P.N)] + 8)
        m.add('g_luz', (q[0], q[1] + 6, q[2]), 0, (40, 1.6, 1), [0xb04aff, 0x6aff8a][k % 2])
    m.corrida(candeeiros=0, dirigivel=False)
    return m

# ================================================================== 24. Roma Antiga
def roma():
    rng = random.Random(24)
    pts = laco(rng, n=22, R=185, aspeto=1.25, amps=((2, 0.2), (3, 0.14), (4, 0.1), (6, 0.06)), y_amp=(8, 5), y_base=3, w=(7, 9.5))
    P = Pista(pts)
    m = Mapa('ITM_Roma', 'roma', P, 24)
    m.extra = dict(ceu='dia', camadas=['relva_campo', 'terra', 'pedra_areia', 'areia_deserto'], muro='pedra_areia', muroCor='f0e0c0',
                   estrada='pedra_areia', estradaCor='e0d0b0',
                   sol='fff0d0', solInt=2.6, solAlt=52, solRumo=-35, nevoeiroCor='f0e4d0', nevIni=300, nevFim=1100,
                   ceuTopo='6aa8ff', ceuChao='f8ecd8')
    def base(X, Z): return 2 + 5 * ruido2(X, Z, 240, 24)
    Terreno(m, base)
    marmore, travertino, terracota = 'f2ece0', 'e0cfa8', 'c86a3a'
    c = P.P.mean(0)
    # Coliseu (anel elíptico de arcos em 3 andares, mais baixo de um lado - em ruína)
    ccx, ccz = c[0] - 20, c[2] + 10
    if True:
        y0 = m.chao(ccx, ccz)
        A, B, n = 52, 40, 48
        for k in range(n):
            a = 2 * math.pi * k / n
            x, z = ccx + A * math.cos(a), ccz + B * math.sin(a)
            yaw = math.degrees(math.atan2(-B * math.cos(a), A * math.sin(a))) if True else 0
            andares = 3 if not (0.5 < a < 1.8) else 2
            for t in range(andares):
                yy = y0 - 1 + t * 9
                m.g('caixa', x, yy, z, 2.2, 7, 3, travertino, r=yaw + 90, flags=COLIDE if t == 0 else 0)
                m.g('caixa', x, yy + 7, z, 7.2, 2, 3.2, travertino, r=yaw + 90)
            m.g('caixa', x, y0 - 1 + andares * 9, z, 7.2, 1, 3.4, 'd0bf98', r=yaw + 90)
        m.g('cil', ccx, y0 - 0.8, ccz, A * 1.6, 1.2, B * 1.6, 'e8d8b0')
    # aqueduto que cruza a pista (os pilares no meio da pista são tirados no Unity; os arcos ficam por cima)
    i = int(0.6 * P.N); q = P.ponto(i)
    yaw = P.yaw[i] + 90; ca, sa = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
    for k in range(-14, 15):
        x, z = q[0] + sa * k * 12, q[2] + ca * k * 12
        y = m.chao(x, z)
        top = q[1] + 14
        if m.livre(x, z, 3, folga=1): m.g('caixa', x, y - 1, z, 3.2, top - y + 1, 3.2, travertino, r=yaw, flags=COLIDE)
        m.g('caixa', x + sa * 6, top, z + ca * 6, 3.4, 2, 12, travertino, r=yaw)
        m.g('caixa', x + sa * 6, top + 2, z + ca * 6, 3.8, 1.6, 12.4, 'd0bf98', r=yaw)
    # arco do triunfo sobre a pista
    i = int(0.08 * P.N); q = P.ponto(i)
    arco_gigante(m, q[0], q[2], q[1] - 1, P.W[i] * 2 + 8, 14, P.yaw[i], marmore, esp=5)
    m.g('caixa', q[0], q[1] + 19, q[2], P.W[i] * 2 + 20, 5, 7, marmore, r=P.yaw[i])
    m.g('caixa', q[0], q[1] + 24, q[2], 6, 4, 3, 'd8b040', r=P.yaw[i], flags=METAL)
    # templo com colunas
    def templo(x, z, y, yaw):
        m.g('caixa', x, y - 1, z, 26, 3, 40, marmore, r=yaw, flags=COLIDE)
        ca, sa = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
        for i in range(6):
            for j in (-1, 1):
                lx, lz = -10 + i * 4, j * 17
                m.g('cil', x + ca * lx + sa * lz, y + 2, z - sa * lx + ca * lz, 2.2, 14, 2.2, marmore)
        for lz in (-9, -1, 7):
            for j in (-1, 1):
                lx = j * 10
                m.g('cil', x + ca * lx + sa * lz, y + 2, z - sa * lx + ca * lz, 2.2, 14, 2.2, marmore)
        m.g('caixa', x, y + 16, z, 26, 2.4, 40, marmore, r=yaw)
        m.g('pir', x, y + 18.4, z, 26, 6, 40, terracota, r=yaw)
    for k in range(3):
        x, z = c[0] + rng.uniform(-260, 260), c[2] + rng.uniform(-220, 220)
        if m.livre(x, z, 26, folga=6): m.ocupar(x, z, 26); templo(x, z, m.chao(x, z), rng.choice([0, 90]))
    # obeliscos, estátuas, ciprestes, pinheiros-mansos, casas com telha, bancas do mercado
    def obelisco(x, z, y):
        m.g('caixa', x, y - 0.5, z, 4, 2, 4, marmore, flags=COLIDE)
        m.g('caixa', x, y + 1.5, z, 2.4, 22, 2.4, 'e8d0a0')
        m.g('pir', x, y + 23.5, z, 2.4, 2.6, 2.4, 'd8b040', flags=METAL)
    m.espalhar(4, 3, limites(m, 30), obelisco, folga=4, longe=30)
    def estatua(x, z, y):
        m.g('caixa', x, y - 0.5, z, 3, 3, 3, marmore, flags=COLIDE)
        m.g('cil', x, y + 2.5, z, 1.4, 4, 1.4, 'f4f0e8')
        m.g('esf', x, y + 7, z, 1.3, 1.5, 1.3, 'f4f0e8')
        m.g('caixa', x + 0.9, y + 5.6, z, 0.4, 2.6, 0.4, 'f4f0e8', r=rng.uniform(0, 40))
    ao_longo(m, 24, 4, lambda x, z, y, i, l: estatua(x, z, y))
    m.espalhar(70, 2, limites(m, 80), lambda x, z, y: (m.g('cil', x, y, z, 0.6, 2, 0.6, '5a3a22'), m.g('cone', x, y + 1, z, 2.6, 11, 2.6, '2a4a2a')), folga=1.5)
    m.espalhar(30, 5, limites(m, 80), lambda x, z, y: (m.g('cil', x, y, z, 1, 9, 1, '6a4a2a'), m.g('esf', x, y + 9, z, 10, 3, 10, '3a6a2a')), folga=2)
    def casa(x, z, y):
        larg, fundo, alt = rng.uniform(8, 14), rng.uniform(8, 12), rng.uniform(5, 9)
        yaw = rng.choice([0, 90])
        m.g('caixa', x, y - 2, z, larg, alt + 2, fundo, rng.choice(['f0e0c0', 'e8c8a0', 'f4ead8', 'e0b890']), r=yaw, flags=COLIDE)
        m.g('pir', x, y + alt, z, larg + 1, 2.6, fundo + 1, terracota, r=yaw)
    m.espalhar(50, 9, limites(m, 90), casa, folga=5)
    def banca(x, z, y):
        yaw = rng.uniform(0, 360); cor = rng.choice(['c83a3a', 'e0a020', '3a6ac8'])
        m.g('caixa', x, y, z, 4, 1.2, 2.4, '8a5a2a', r=yaw, flags=COLIDE)
        for dx in (-1.8, 1.8): m.g('cil', x + dx, y, z, 0.2, 3, 0.2, '6a4a2a')
        m.g('caixa', x, y + 3, z, 4.6, 0.3, 3, cor, r=yaw)
        for k in range(3): m.g('esf', x - 1 + k, y + 1.3, z, 0.8, 0.8, 0.8, rng.choice(['e63946', 'ffd23f', '7ab84a']))
    m.espalhar(14, 3, limites(m, 30), banca, folga=2, longe=18)
    m.corrida(candeeiros=0)
    return m

TODOS = {'escritorio': escritorio, 'nuvens': nuvens, 'castelo': castelo, 'roma': roma}

if __name__ == '__main__':
    nomes = sys.argv[1:] or list(TODOS)
    for n in nomes:
        TODOS[n]().gravar()
