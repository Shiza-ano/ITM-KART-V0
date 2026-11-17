# v0.9n: QUATRO MAPAS NOVOS DE PONTO A A PONTO B (3,5 km a descer, como a DESCIDA original, agora MONTES VERDES):
#   PORTO   — da Sé à Ribeira: ruas de casas coloridas em escada, a Torre dos Clérigos, as caves e o Douro com rabelos
#   RIO     — do Cristo Redentor a Copacabana: favela em ziguezague no morro, mata e a reta da praia
#   MÓNACO  — Grande Corniche: estrada de falésia com ganchos, moradias, túnel e o porto com iates e o casino
#   CANYON  — desfiladeiro de rocha vermelha: curvas largas, mesas de pedra, cactos, mina e ponte de tábuas
# v0.9p REMODELAÇÃO (inspirada nas descidas do Angry Birds Go): cada descida atravessa AMBIENTES diferentes de
# 8 em 8 segundos (gruta com cristais, túnel, fenda, ruela, ponte, vau com cascata, floresta, vale aberto), a estrada
# muda de largura (16 a 30 m) e corre num canal com taludes, e cada mapa tem a sua HORA DO DIA:
#   PORTO pôr do sol · RIO noite · MÓNACO amanhecer · CANYON meio-dia · AÇORES manhã de nevoeiro
# Uso: python3 Ferramentas/estilo_novo/mapas_ab.py [porto|rio|monaco|canyon]
import math, sys, os
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ab_comum import MapaAB, tartaruga, comprimento, COMPRIMENTO, W
from mapas_base import COLIDE, BRILHA, METAL


def ajustar(ordens, alvo=COMPRIMENTO):
    """Estica as retas para a descida ter sempre o mesmo comprimento."""
    L = comprimento(tartaruga(ordens))
    retas = sum(o[1] for o in ordens if o[0] == 'r')
    f = (alvo - (L - retas)) / retas
    return [('r', o[1] * f) if o[0] == 'r' else o for o in ordens]


def mascara_mar(e, tan, lado, atras=350.0, frente=700.0, prof=700.0, recuo=60.0):
    """Mar num retângulo ao lado da reta final (lado +1 = direita da estrada): de 'atras' metros antes da meta até
    'frente' metros depois, de 'recuo' até 'recuo + prof' metros da estrada. Devolve uma função que recebe os limites
    do terreno (x0, z0, x1, z1), encolhe o retângulo para caber lá dentro e devolve (máscara, centro, rumo, tamanho)."""
    e = np.array(e, float); t = np.array(tan, float) / np.linalg.norm(tan)
    nrm = np.array([t[1], -t[0]]) * lado          # direita de (tx, tz) é (tz, -tx)
    def fazer(lim):
        fr, pr = frente, prof
        for _ in range(60):
            cantos = [e + t * u + nrm * v for u in (-atras, fr) for v in (recuo, recuo + pr)]
            if all(lim[0] < c[0] < lim[2] and lim[1] < c[1] < lim[3] for c in cantos): break
            fr *= 0.93; pr *= 0.93
        def f(X, Z):
            dx, dz = X - e[0], Z - e[1]
            u = dx * t[0] + dz * t[1]
            v = dx * nrm[0] + dz * nrm[1]
            return np.clip((v - recuo) / 50.0, 0, 1) * np.clip((u + atras) / 60.0, 0, 1) * np.clip((fr - u) / 60.0, 0, 1) * (v < recuo + pr)
        centro = e + nrm * (recuo + pr * 0.5) + t * (fr - atras) * 0.5
        return f, centro, math.degrees(math.atan2(t[0], t[1])), (atras + fr + 60, pr + 60)
    return fazer


def fim_e_tangente(ordens):
    d = tartaruga(ajustar(ordens))
    t = d[-1] - d[-6]
    return d[-1], t


# ====================================================================== PORTO
def porto():
    # v0.9q: a ESPIRAL das caves (1,25 voltas a descer por cima de si própria: o andar de cima vai em ponte)
    ordens = [('r', 200), ('c', 90, 45), ('r', 160), ('c', -450, 46), ('r', 200), ('c', 90, 45), ('r', 140), ('c', -90, 45),
              ('r', 220), ('c', -120, 40), ('r', 120), ('c', 150, 38), ('r', 200), ('c', 60, 60), ('r', 260), ('c', -90, 50),
              ('r', 300), ('c', 30, 80), ('r', 200)]
    e, t = fim_e_tangente(ordens)
    mar = mascara_mar(e, t, 1, atras=330, frente=700, prof=600, recuo=55)
    trocos = [dict(tipo='ruela', f0=0.04, f1=0.16, arcos=True, roupa=['2f6bea', 'f4f4f4', 'ffd23f', 'e63946', '7cc44a']),
              dict(tipo='tunel', f0=0.35, f1=0.42, luz='ffcf80', faixa='ffd23f'),                 # o Túnel da Ribeira
              dict(tipo='ponte', f0=0.55, f1=0.58, estilo='ferro', fundo=34.0),                    # ponte de ferro (estilo D. Luís)
              dict(tipo='vale', f0=0.82, f1=0.97)]                                                   # a marginal do Douro, larga
    ab = MapaAB('ITM_PortoAB', 'porto_ab', ajustar(ordens), 1801, dict(       # PÔR DO SOL na Ribeira
        ceu='tarde', camadas=['relva', 'calcada_cinza', 'granito', 'areia'], muro='granito', estrada='calcada_cinza', estradaCor='e9e4dc',
        sol='ff9a55', solInt=1.9, solAlt=9, solRumo=80, ceuTopo='7a6ab0', ceuChao='ffb070', ceuExposicao=1.1, ambiente='a87e70',
        nevoeiroCor='f2a878', nevIni=260, nevFim=1300),
        regresso_lado=-1, mar=mar, parede=40.0, trocos=trocos, canal=1.5, incl_max=14.0)
    m, P, rng, fim = ab.m, ab.P, ab.rng, ab.fim
    _, centro, yaw_mar, tam = ab.mar_info
    m.add('mar', (centro[0], 0.0, centro[1]), yaw_mar, (tam[1], 1, tam[0]))
    # casas da Ribeira dos dois lados, encostadas umas às outras (com intervalos para as ruelas)
    i = 30
    while i < fim - 10:
        for ld in (-1, 1):
            if rng.random() < 0.18: continue
            larg = rng.uniform(6, 9); alt = rng.choice([9, 11, 13, 15, 17]); prof = rng.uniform(8, 11)
            q = ab.lado(i, ld * (P.W[i] + 6.5 + prof / 2))
            yaw = float(P.yaw[i]) + (90 if ld > 0 else -90)         # v0.9o: a FACHADA (+z da casa) virada para a estrada (antes olhava ao longo dela)
            d, k = P.arvore.query([q[0], q[2]])
            if d < P.W[k] + 4 + prof / 2: continue
            ymin, yc = ab.assento(q[0], q[2], larg, prof, yaw)
            m.add('casa_porto', (q[0], ymin - 0.4, q[2]), yaw, (larg, alt + yc - ymin, prof), rng.randrange(8))
        i += 4 + int(rng.uniform(0, 2))
    # candeeiros
    for i_, ld, q, yaw in ab.ao_longo(40, 2.8):
        if abs(P.curva[i_]) < 0.8: ab.obj('candeeiro', q[0], q[2], yaw + 180, folga=1.5)
    # a Sé lá em cima, a Torre dos Clérigos a meio, caves de Gaia em baixo, rabelos no rio
    for f, t_, dist in ((0.06, 'se', -60), (0.33, 'torre_clerigos', 55), (0.62, 'torre_clerigos', -70)):
        i_ = int(fim * f); q = ab.lado(i_, dist)
        if f > 0.5: t_ = 'mosteiro'
        ab.obj(t_, q[0], q[2], float(P.yaw[i_]), (1, 1, 1), folga=20)
    for k in range(5):
        i_ = int(fim * (0.84 + k * 0.03)); q = ab.lado(i_, -(P.W[i_] + 20))
        ab.obj('cave', q[0], q[2], float(P.yaw[i_]), (22, 9, 14), k % 3, folga=10)
    tt = np.array(t) / np.linalg.norm(t); nr = np.array([tt[1], -tt[0]])
    for k in range(7):
        p = e + nr * rng.uniform(120, 380) - tt * rng.uniform(0, 900)
        m.add('rabelo', (p[0], 0.2, p[1]), math.degrees(math.atan2(tt[0], tt[1])) + rng.uniform(-20, 20), (1, 1, 1), k)
    # a ponte de ferro (só cenário) por cima do Douro, perto da meta
    pc = e + nr * 330 - tt * 250; yaw_p = math.degrees(math.atan2(nr[0], nr[1]))
    for a in range(13):
        ang = math.pi * a / 12
        x = math.cos(ang) * 170; yv = math.sin(ang) * 60
        p = pc + nr * x
        m.g('caixa', p[0], yv, p[1], 6, 4, 8, '4a4744', yaw_p + 90, METAL)
    for s_ in (-1, 1):
        p = pc + nr * (s_ * 185)
        m.g('caixa', p[0], -2, p[1], 16, 64, 16, 'b8a890', yaw_p, 0, 'granito')
    m.g('caixa', pc[0], 62, pc[1], 380, 2.5, 9, '4a4744', yaw_p + 90, METAL)
    # árvores e bancos nos largos
    for _ in range(260):
        i_ = rng.randrange(0, fim); ld = rng.choice((-1, 1)); q = ab.lado(i_, ld * (P.W[i_] + rng.uniform(28, 80)))
        ab.obj('arvore', q[0], q[2], rng.uniform(0, 360), (1, rng.uniform(1.1, 1.6), 1), folga=12)
    ab.estrada_viva(cores=('2f6bea', 'f4f4f4'), faixas=('2f6bea', 'f4f4f4', 'ffd23f', 'e63946'))
    ab.corrida(tipo_bola=0, estilos=dict(poste=3, bomba=3, esmag=4, comboio=3))   # cones de obras, vasos, pipas, elétrico
    ab.gravar()


# ====================================================================== RIO
def rio():
    ordens = [('r', 150), ('c', 90, 40), ('r', 200), ('c', -180, 38), ('r', 200), ('c', 180, 38), ('r', 220), ('c', -90, 50),
              ('c', 50, 80), ('c', -60, 80), ('c', 60, 80), ('c', -50, 80), ('r', 250), ('c', 90, 60), ('r', 200), ('c', -40, 100), ('r', 300)]
    e, t = fim_e_tangente(ordens)
    mar = mascara_mar(e, t, 1, atras=520, frente=700, prof=700, recuo=70)
    trocos = [dict(tipo='ruela', f0=0.07, f1=0.19, roupa=['e63946', 'ffd23f', '2e9e4a', '2f6bea', 'ff5fa2', 'ff9f1c']),   # becos da favela
              dict(tipo='tunel', f0=0.29, f1=0.36, luz='ffe0a0', faixa='2e9e4a'),                   # o Túnel Rebouças
              dict(tipo='vau', f0=0.535, f1=0.555, rio=24.0),                                       # ribeiro da Tijuca
              dict(tipo='floresta', f0=0.44, f1=0.525, copas=['1f5a24', '2a6a2a', '18481e']),       # Floresta da Tijuca
              dict(tipo='floresta', f0=0.57, f1=0.66, copas=['1f5a24', '2a6a2a', '18481e']),
              dict(tipo='vale', f0=0.84, f1=0.97, canal=0.0, parede=0.0)]                            # Copacabana (a direito até à praia)
    def cam_rio(ter):
        C = np.zeros(ter.X.shape + (4,))
        k = ter.d - ter.w
        C[..., 0] = 1
        C[(k < 14)] = (0.4, 0.6, 0, 0)
        C[(k < 3)] = (0, 1, 0, 0)
        C[(k > 4) & (ter.H < 24.0)] = (0, 0, 0, 1)               # v0.9p: PRAIA de areia cá em baixo, entre a marginal e o mar
        C[(k > 4) & (ter.H >= 24.0) & (ter.H < 28.0)] = (0.3, 0, 0.3, 0.4)   # transição
        return C
    ab = MapaAB('ITM_RioAB', 'rio_ab', ajustar(ordens), 2207, dict(           # NOITE de Carnaval
        ceu='noite', camadas=['relva', 'terra', 'calcada_ondas', 'areia'], estrada='asfalto', muro='tijolo', muroCor='f0d8c0',
        sol='9ab0ff', solInt=0.5, solAlt=38, solRumo=-40, ceuTopo='0c1440', ceuChao='3a2a60', ceuExposicao=0.22, ambiente='303a6a',
        nevoeiroCor='161c3c', nevIni=160, nevFim=1100),
        regresso_lado=-1, mar=mar, parede=50.0, trocos=trocos, canal=4.0, camadas_fn=cam_rio, incl_max=20.0)
    m, P, rng, fim = ab.m, ab.P, ab.rng, ab.fim
    _, centro, yaw_mar, tam = ab.mar_info
    m.add('mar', (centro[0], 0.0, centro[1]), yaw_mar, (tam[1], 1, tam[0]))
    # Cristo Redentor num pico perto da partida
    q = ab.lado(60, -95); m.add('cristo', (q[0], m.chao(q[0], q[2]) + 4, q[2]), float(P.yaw[60]) + 180)
    m.add('g_luz', (q[0], m.chao(q[0], q[2]) + 20, q[2] ), 0, (70, 3.0, 1), 0xbfd8ff)          # o Cristo iluminado à noite
    # FAVELA: casas pequenas de cores, aos montes, no primeiro terço (morro)
    for _ in range(2600):
        i_ = rng.randrange(0, int(fim * 0.42)); ld = rng.choice((-1, 1))
        dist = P.W[i_] + rng.uniform(5.5, 70)
        q = ab.lado(i_, ld * dist)
        sx, sy, sz = rng.uniform(4, 6.5), rng.choice([3, 3.2, 5.8, 6, 8.6]), rng.uniform(4, 6)
        d, k = P.arvore.query([q[0], q[2]])
        if d < P.W[k] + 4 + max(sx, sz) * 0.6: continue
        yaw = float(P.yaw[i_]) + (90 if ld > 0 else -90) + rng.uniform(-8, 8)   # v0.9o: virada para a estrada
        ymin, yc = ab.assento(q[0], q[2], sx, sz, yaw)
        m.add('casa', (q[0], ymin - 0.3, q[2]), yaw, (sx, sy + yc - ymin, sz), rng.randrange(12))
        # v0.9p à noite: janelas acesas na fachada virada para a estrada
        for _j in range(rng.choice((0, 1, 1, 2))):
            fr = -ld * P.D[i_]; ao = P.F[i_] * rng.uniform(-sx / 3, sx / 3)
            wq = q + fr * (sz / 2 + 0.08) + ao
            m.g('caixa', wq[0], ymin + rng.uniform(1.0, max(1.2, sy - 1.6)), wq[2], 0.9, 1.0, 0.12, rng.choice(['ffd27a', 'ffb347', 'fff0c0', 'aee8ff']), yaw, BRILHA)
    # mata atlântica a meio: árvores e palmeiras
    for _ in range(700):
        i_ = rng.randrange(int(fim * 0.4), int(fim * 0.8)); ld = rng.choice((-1, 1))
        q = ab.lado(i_, ld * (P.W[i_] + rng.uniform(6, 60)))
        if rng.random() < 0.7: ab.obj('arvore', q[0], q[2], rng.uniform(0, 360), (1, rng.uniform(1.2, 1.9), 1), folga=5)
        else: ab.obj('palmeira', q[0], q[2], rng.uniform(0, 360), (1, rng.uniform(1.0, 1.4), 1), folga=4)
    # COPACABANA: palmeiras dos dois lados, calçadão ondulado e guarda-sóis do lado do mar
    i0 = int(fim * 0.82)
    for i_ in range(i0, fim + 30, 7):
        for ld in (-1, 1):
            q = ab.lado(i_, ld * (P.W[i_] + 4.5)); ab.obj('palmeira', q[0], q[2], rng.uniform(0, 360), (1, rng.uniform(1.0, 1.3), 1), folga=3)
    cores = ['e63946', 'ffd23f', '2f6bea', 'ff9f1c', '2e9e4a', 'ff5fa2']
    for _ in range(320):
        i_ = rng.randrange(i0, fim); q = ab.lado(i_, P.W[i_] + rng.uniform(14, 70))
        y = m.chao(q[0], q[2])
        if y < 0.3: continue
        ab.g('cil', q[0], q[2], 0.08, 2.2, 0.08, 'eeeeee', folga=6)
        ab.g('cone', q[0], q[2], 2.8, 0.7, 2.8, rng.choice(cores), folga=6, dy=1.9)
    # v0.9p a PRAINHA: toalhas, cadeiras de praia, postos de nadador-salvador e redes de vólei na areia
    for _ in range(260):
        i_ = rng.randrange(i0, fim); q = ab.lado(i_, P.W[i_] + rng.uniform(14, 75))
        y = m.chao(q[0], q[2])
        if not (0.3 < y < 24.0): continue
        if rng.random() < 0.7: ab.g('caixa', q[0], q[2], 0.9, 0.05, 1.9, rng.choice(cores), rng.uniform(0, 360), folga=6, dy=0.02)
        else: ab.g('caixa', q[0], q[2], 0.7, 0.5, 1.4, rng.choice(['f4f4f4', 'ffd23f', '2f6bea']), float(P.yaw[i_]) + rng.uniform(-30, 30), folga=6)
    for k in range(4):
        i_ = int(i0 + (fim - i0) * (0.15 + k * 0.22)); q = ab.lado(i_, P.W[i_] + 30)
        if ab.g('caixa', q[0], q[2], 3.2, 2.6, 3.2, 'f4f4f4', float(P.yaw[i_]), COLIDE, folga=8, dy=1.6):
            m.g('caixa', q[0], ab.ultimo_topo, q[2], 3.6, 0.4, 3.6, 'e63946', float(P.yaw[i_]))
            for (a_, b_) in ((-1.3, -1.3), (1.3, -1.3), (-1.3, 1.3), (1.3, 1.3)):
                qq = q + P.F[i_] * a_ + P.D[i_] * b_
                m.g('cil', qq[0], m.chao(qq[0], qq[2]), qq[2], 0.2, 1.7, 0.2, 'f4f4f4')
        q = ab.lado(i_ + 20, P.W[i_] + 48)
        for s_ in (-1, 1):
            qq = q + P.F[i_] * s_ * 4.5
            ab.g('cil', qq[0], qq[2], 0.15, 2.5, 0.15, 'f4f4f4', folga=6)
        ab.g('caixa', q[0], q[2], 0.05, 0.9, 9, 'f4f4f4', float(P.yaw[i_]), folga=6, dy=1.6)
    # Pão de Açúcar no mar
    tt = np.array(t) / np.linalg.norm(t); nr = np.array([tt[1], -tt[0]])
    for (a, b, r, h) in ((420, -150, 70, 160), (330, -60, 50, 80)):
        p = e + nr * a + tt * b
        m.g('esf', p[0], -h * 0.9, p[1], r * 1.25, h * 2.0, r, '7a7366')
        m.g('esf', p[0], h * 0.25, p[1], r * 0.9, h * 0.55, r * 0.75, '4e7a34')
    # v0.9q SAMBÓDROMO: arcos de Carnaval por cima da estrada (cores a mudar), com luzes, na reta antes de Copacabana
    cores_c = ['ff2f7a', 'ffd23f', '2fd8ff', '7cff3b', 'b04aff', 'ff8a1a']
    i0, i1 = int(fim * 0.72), int(fim * 0.82)
    for n_, i_ in enumerate(range(i0, i1, 14)):
        if ab.em_troco(i_, tipos=('tunel', 'vau', 'ponte'), folga=8): continue
        c_ = cores_c[n_ % len(cores_c)]; w_ = P.W[i_]; a_ = float(P.yaw[i_])
        for sd in (-1, 1):
            q = P.ponto(i_, sd * (w_ + 1.6)); m.g('cil', q[0], q[1] - 0.5, q[2], 0.9, 10.5, 0.9, c_, 0, COLIDE)
            m.g('esf', q[0], q[1] + 10, q[2], 1.6, 1.6, 1.6, c_, 0, BRILHA)
        q = P.ponto(i_, 0, 9.6); m.g('caixa', q[0], q[1], q[2], 2 * w_ + 4.5, 1.0, 1.2, c_, a_)
        q = P.ponto(i_, 0, 9.4); m.g('caixa', q[0], q[1], q[2], 2 * w_ + 3, 0.25, 1.3, 'fff2c0', a_, BRILHA)
        if n_ % 2 == 0: m.add('g_luz', P.ponto(i_, 0, 8), 0, (26, 1.4, 1), int(c_, 16))
    ab.estrada_viva(cores=('2e9e4a', 'ffd23f'), faixas=('2e9e4a', 'ffd23f', '2f6bea', 'f4f4f4'))
    ab.corrida(tipo_bola=2, estilos=dict(poste=6, bomba=4, esmag=3, comboio=6))   # pranchas, cocos, rochedos, pão de forma
    ab.gravar()


# ====================================================================== MÓNACO
def monaco():
    ordens = [('r', 150), ('c', -60, 120), ('r', 200), ('c', 150, 45), ('r', 300), ('c', -180, 42), ('r', 300), ('c', 180, 42),
              ('r', 200), ('c', -60, 120), ('r', 220), ('c', -30, 100), ('r', 180), ('c', 50, 120), ('r', 250)]
    e, t = fim_e_tangente(ordens)
    mar = mascara_mar(e, t, -1, atras=300, frente=700, prof=700, recuo=60)
    trocos = [dict(tipo='vale', f0=0.03, f1=0.12),                                                   # Grande Corniche, larga lá em cima
              dict(tipo='ponte', f0=0.22, f1=0.25, estilo='pedra', fundo=40.0, agua=False),          # viaduto de pedra
              dict(tipo='ruela', f0=0.40, f1=0.50, arcos=True, roupa=['e63946', 'f4f4f4'], cor_arco='f3d2b8'),   # Mónaco-Ville
              dict(tipo='tunel', f0=0.78, f1=0.85, luz='fff8e8', faixa='e63946')]                    # o túnel do Grande Prémio
    ab = MapaAB('ITM_MonacoAB', 'monaco_ab', ajustar(ordens), 3301, dict(     # AMANHECER cor-de-rosa
        ceu='dia', camadas=['relva', 'calcada_cinza', 'pedra_areia', 'areia'], estrada='asfalto', muro='barreira',
        sol='ffb0c8', solInt=1.8, solAlt=7, solRumo=110, ceuTopo='9a86d0', ceuChao='ffc0d0', ceuExposicao=1.2, ambiente='9a88b8',
        nevoeiroCor='f0c0d4', nevIni=300, nevFim=1500),
        regresso_lado=0, mar=mar, parede=55.0, trocos=trocos, canal=3.0, incl_max=30.0)
    m, P, rng, fim = ab.m, ab.P, ab.rng, ab.fim
    _, centro, yaw_mar, tam = ab.mar_info
    m.add('mar', (centro[0], 0.0, centro[1]), yaw_mar, (tam[1], 1, tam[0]))
    tons = ['f6e7c8', 'f3d2b8', 'efe0d0', 'f7f0dc', 'f2c9a8', 'e8d8b8']
    # moradias com telhado vermelho na encosta (mais juntas à medida que se desce)
    for _ in range(520):
        i_ = rng.randrange(40, fim); ld = rng.choice((-1, 1))
        q = ab.lado(i_, ld * (P.W[i_] + rng.uniform(12, 55)))
        sx, sy, sz = rng.uniform(9, 16), rng.uniform(6, 13), rng.uniform(9, 14)
        yaw = float(P.yaw[i_]) + (90 if ld > 0 else -90) + rng.uniform(-10, 10)   # v0.9o: fachada virada para a estrada
        if ab.g('caixa', q[0], q[2], sx, sy, sz, rng.choice(tons), yaw, COLIDE, 'fachada', folga=5, dy=-0.5, assentar=True):
            m.g('pir', q[0], ab.ultimo_topo, q[2], sx + 1, 2.4, sz + 1, 'c4532e', yaw)
    # ciprestes (cones verde-escuros) e palmeiras em baixo
    for _ in range(600):
        i_ = rng.randrange(0, fim); ld = rng.choice((-1, 1))
        q = ab.lado(i_, ld * (P.W[i_] + rng.uniform(5, 40)))
        if i_ > fim * 0.75 and rng.random() < 0.6: ab.obj('palmeira', q[0], q[2], rng.uniform(0, 360), (1, rng.uniform(1.0, 1.4), 1), folga=3.5)
        else:
            h = rng.uniform(7, 12)
            if ab.g('cil', q[0], q[2], 0.4, 1.2, 0.4, '6b4a2a', folga=3): m.g('cone', q[0], m.chao(q[0], q[2]) + 1.0, q[2], 2.2, h, 2.2, '2f5a2a')
    # o porto: iates no mar e o casino ao lado da meta
    tt = np.array(t) / np.linalg.norm(t); nr = -np.array([tt[1], -tt[0]])
    for k in range(26):
        p = e + nr * rng.uniform(80, 330) - tt * rng.uniform(-150, 700)
        yaw = math.degrees(math.atan2(tt[0], tt[1])) + rng.choice((0, 180)) + rng.uniform(-6, 6)
        L_ = rng.uniform(10, 26)
        m.g('caixa', p[0], -0.6, p[1], L_ * 0.3, 2.2, L_, 'f8f8f8', yaw)
        m.g('caixa', p[0], 1.6, p[1], L_ * 0.22, 1.6, L_ * 0.45, '1a2a44' if k % 3 else 'f0f0f0', yaw)
    pc = e - nr * 60 - tt * 40
    ymin, yc = ab.assento(pc[0], pc[1], 46, 30, math.degrees(math.atan2(tt[0], tt[1])))
    m.g('caixa', pc[0], ymin - 0.5, pc[1], 46, 18 + yc - ymin, 30, 'f4ead2', math.degrees(math.atan2(tt[0], tt[1])), COLIDE, 'fachada')
    m.g('esf', pc[0], m.chao(pc[0], pc[1]) + 17, pc[1], 14, 12, 14, '6f8f86')
    for s_ in (-1, 1):
        q = pc + tt * s_ * 20
        m.g('cil', q[0], m.chao(q[0], q[1]) + 17, q[1], 4, 10, 4, 'f4ead2')
        m.g('cone', q[0], m.chao(q[0], q[1]) + 27, q[1], 5, 5, 5, '6f8f86')
    ab.estrada_viva(cores=('e63946', 'f4f4f4'), faixas=('e63946', 'f4f4f4', '1a2a44', 'ffd23f'))
    ab.corrida(tipo_bola=7, estilos=dict(poste=5, bomba=6, esmag=5, comboio=4))   # barris, champanhe, âncoras, desportivo
    ab.gravar()


# ====================================================================== CANYON
def canyon():
    # v0.9o: dois ganchos a descer a parede do canyon (com atalho por cima)
    ordens = [('c', 40, 200), ('r', 250), ('c', -80, 150), ('r', 200), ('c', 100, 120), ('r', 150), ('c', -60, 200), ('r', 300),
              ('c', 90, 100), ('r', 80), ('c', -172, 60), ('r', 200), ('c', 172, 60), ('r', 80), ('c', -90, 100), ('r', 200), ('c', -60, 150), ('r', 250)]
    def cam(ter):
        C = np.zeros(ter.X.shape + (4,))
        k = ter.d - ter.w
        C[..., 2] = 1                                     # rocha vermelha
        C[(k < 16)] = (0.3, 0.7, 0, 0)
        C[(k < 3)] = (0, 1, 0, 0)
        C[(k > 40) & (ter.H > 250)] = (0.2, 0, 0.3, 0.5)  # topo das mesas: pedra de areia
        return C
    trocos = [dict(tipo='fenda', f0=0.09, f1=0.19),                                                  # fenda estreita (tipo Antelope)
              dict(tipo='gruta', f0=0.31, f1=0.39, rocha='rocha_vermelha', cor='6a3e2c', cristais=['b04aff', '4fd8ff', 'ff4fd8']),   # mina de cristais
              dict(tipo='ponte', f0=0.52, f1=0.555, estilo='corda', fundo=48.0, agua=False),         # ponte de cordas sobre o abismo
              dict(tipo='vau', f0=0.70, f1=0.72, rio=22.0, pedra='c9a27a', canico='7aa040'),         # oásis
              dict(tipo='vale', f0=0.85, f1=0.96)]
    ab = MapaAB('ITM_CanyonAB', 'canyon_ab', ajustar(ordens), 4409, dict(     # MEIO-DIA de calor
        ceu='dia', camadas=['areia_deserto', 'terra', 'rocha_vermelha', 'pedra_areia'], estrada='terra', estradaCor='e8b088', muro='tabuas',
        sol='fff6e0', solInt=3.0, solAlt=76, solRumo=-20, ceuTopo='3f9cff', ceuChao='f6dcb0', ambiente='c8a888',
        nevoeiroCor='f2dab0', nevIni=300, nevFim=1600),
        regresso_lado=-1, parede=75.0, camadas_fn=cam, trocos=trocos, canal=7.0, saltos=5, salto_alt=13.0, incl_max=10.0)
    m, P, rng, fim = ab.m, ab.P, ab.rng, ab.fim
    # vedações de tábuas no exterior das curvas, cactos, rochas, torres de vigia e acampamentos de mineiros
    for i_ in range(0, fim, 3):
        if abs(P.curva[i_]) < 0.35: continue
        s_ = -1 if P.curva[i_] > 0 else 1
        q = ab.lado(i_, s_ * (P.W[i_] + 2.6))
        ab.peca('vedacao', q[0], q[2], float(P.yaw[i_]) - 90, 1.0)
    for _ in range(700):
        i_ = rng.randrange(0, fim); ld = rng.choice((-1, 1))
        q = ab.lado(i_, ld * (P.W[i_] + rng.uniform(5, 40)))
        r = rng.random()
        if r < 0.5:
            h = rng.uniform(2.5, 5.5)
            if ab.g('cil', q[0], q[2], 0.7, h, 0.7, '3f8f3a', folga=3):
                y = m.chao(q[0], q[2])
                yaw = rng.uniform(0, 360)
                for s_ in (-1, 1):
                    a = math.radians(yaw); dx, dz = math.cos(a) * s_ * 0.9, math.sin(a) * s_ * 0.9
                    m.g('cil', q[0] + dx, y + h * rng.uniform(0.35, 0.6), q[2] + dz, 0.5, h * 0.45, 0.5, '3f8f3a')
        elif r < 0.85: ab.peca(rng.choice(('rocha_a', 'rocha_b')), q[0], q[2], rng.uniform(0, 360), rng.uniform(1.8, 3.6))
        else: ab.peca('palha', q[0], q[2], rng.uniform(0, 360), 1.0)
    for f in (0.15, 0.45, 0.75):
        i_ = int(fim * f); q = ab.lado(i_, -(P.W[i_] + 14)); ab.peca('torre', q[0], q[2], float(P.yaw[i_]), 1.2)
        for k in range(3):
            q = ab.lado(i_ + 8 + k * 6, P.W[i_] + 16); ab.peca('tenda', q[0], q[2], float(P.yaw[i_]) + 90, 1.1)
    # mesas de pedra vermelha e um arco natural ao longe (cilindros com textura)
    for _ in range(26):
        i_ = rng.randrange(0, fim); ld = rng.choice((-1, 1))
        q = ab.lado(i_, ld * (P.W[i_] + rng.uniform(140, 320)))
        r_ = rng.uniform(30, 70); h = rng.uniform(60, 130)
        ab.g('cil', q[0], q[2], r_, h, r_ * rng.uniform(0.8, 1.2), 'c96a3e', rng.uniform(0, 180), 0, 'rocha_vermelha', folga=60, dy=-10)
    i_ = int(fim * 0.6); q = ab.lado(i_, 170)
    for s_ in (-1, 1):
        qq = q + P.F[i_] * (s_ * 45)
        ab.g('cil', qq[0], qq[2], 22, 110, 22, 'c96a3e', 0, 0, 'rocha_vermelha', folga=40, dy=-10)
    m.g('caixa', q[0], m.chao(q[0], q[2]) + 92, q[2], 24, 22, 120, 'c96a3e', float(P.yaw[i_]), 0, 'rocha_vermelha')
    # acampamento na partida e na meta
    for k, x in enumerate((-30, -20, -10)): ab.peca('tenda', x, -40, 180, 1.2)
    ab.estrada_viva(cores=('8a5a34', 'f0d8b0'), faixas=('e8742a', 'ffd23f', '8a5a34', 'f4f4f4'))
    ab.corrida(tipo_bola=7, estilos=dict(poste=4, bomba=5, esmag=3, comboio=5))   # cactos, pedras, rochedos, vagoneta
    ab.gravar()


# ====================================================================== MONTES VERDES (a DESCIDA original, v0.9o com saltos e atalhos)
def montes():
    """v0.9o AÇORES · SETE CIDADES (era MONTES VERDES): a mesma descida, agora na cratera das Sete Cidades (São Miguel):
    relva verde-viva, a LAGOA AZUL e a LAGOA VERDE dos dois lados da reta final, sebes de hortênsias azuis e lilás a
    ladear a estrada, muros de pedra preta (basalto) a dividir os pastos, vacas, criptomérias, a igreja branca com
    cantaria preta e o miradouro da Vista do Rei na partida."""
    DESCIDA = [(0, 330, 0), (0, 322, 90), (120, 308, 170), (300, 288, 185), (430, 268, 260), (440, 250, 390), (310, 232, 460),
               (70, 210, 450), (-180, 188, 470), (-360, 168, 530), (-385, 150, 660), (-255, 132, 730), (0, 112, 730), (250, 92, 750),
               (385, 76, 830), (385, 60, 960), (225, 46, 1030), (0, 32, 1040), (-200, 20, 1060), (-270, 12, 1160), (-210, 10, 1260)]
    e = np.array([-210.0, 1260.0]); tan = np.array([60.0, 100.0])
    lagoa_azul = mascara_mar(e, tan, 1, atras=420, frente=520, prof=420, recuo=42)
    lagoa_verde = mascara_mar(e, tan, -1, atras=420, frente=520, prof=420, recuo=42)
    info_verde = {}
    def lagoas(lim):
        fa, ca, ya, ta = lagoa_azul(lim)
        fv, cv, yv, tv = lagoa_verde(lim)
        info_verde['v'] = (cv, yv, tv)
        return (lambda X, Z: np.maximum(fa(X, Z), fv(X, Z))), ca, ya, ta
    def cam(ter):
        C = np.zeros(ter.X.shape + (4,))
        k = ter.d - ter.w
        C[..., 0] = 1                                   # relva verde-viva em quase tudo
        C[(k < 2.5)] = (0.3, 0, 0.7, 0)                 # berma de basalto
        C[(k > 60) & (ter.H > 220)] = (0.55, 0, 0.45, 0)
        C[ter.H < 1.5] = (0, 0, 0, 1)                   # margem das lagoas
        return C
    trocos = [dict(tipo='floresta', f0=0.09, f1=0.21, tronco='6a4630', copas=['1f4f2a', '2a5f30', '1a4424']),   # criptomérias
              dict(tipo='vau', f0=0.29, f1=0.315, rio=24.0),                                        # ribeira
              dict(tipo='gruta', f0=0.41, f1=0.48, rocha='rocha_vulcanica', cor='3a3634', cristais=['3fffb0', '4fd8ff']),   # tubo de lava
              dict(tipo='ponte', f0=0.59, f1=0.62, estilo='madeira', fundo=30.0),
              dict(tipo='floresta', f0=0.69, f1=0.77, tronco='6a4630', copas=['2f6a2a', '4f7ff0', '8f7ff0']),   # hortênsias por baixo
              dict(tipo='vale', f0=0.88, f1=0.97)]                                                   # entre as lagoas
    ab = MapaAB('ITM_Descida', 'descida', None, 909, dict(                    # MANHÃ DE NEVOEIRO
        ceu='dia', camadas=['relva', 'terra', 'granito', 'areia'], muro='granito', estrada='asfalto',
        sol='ffeccc', solInt=1.5, solAlt=16, solRumo=-100, ceuTopo='9ab4cc', ceuChao='eef2f4', ambiente='98a6ae',
        nevoeiroCor='dde4e8', nevIni=40, nevFim=480),
        regresso_lado=-1, mar=lagoas, parede=45.0, camadas_fn=cam, pontos3d=DESCIDA, trocos=trocos, canal=5.0,
        ondas=(0.215, 0.4, 4.5, 64.0), incl_max=8.0)
    m, P, rng, fim = ab.m, ab.P, ab.rng, ab.fim
    # as duas lagoas (a Azul à direita, a Verde à esquerda da reta final)
    _, centro, yaw_l, tam = ab.mar_info
    m.add('mar', (centro[0], 0.0, centro[1]), yaw_l, (tam[1], 1, tam[0]))
    cv, yv, tv = info_verde['v']
    m.add('mar_verde', (cv[0], 0.0, cv[1]), yv, (tv[1], 1, tv[0]))
    # SEBES DE HORTÊNSIAS a ladear a estrada (azuis e lilás, como nas estradas de São Miguel)
    cores_h = ['4f7ff0', '6a8cff', '8f7ff0', 'b98cf0', '5fa0ff']
    for i_ in range(6, fim, 2):
        for ld in (-1, 1):
            if rng.random() < 0.22: continue
            q = ab.lado(i_, ld * (P.W[i_] + 3.2 + rng.uniform(0, 0.8)))
            r_ = rng.uniform(0.9, 1.4)
            ab.g('esf', q[0], q[2], r_ * 1.6, r_ * 1.15, r_ * 1.6, rng.choice(cores_h), rng.uniform(0, 360), 0, None, folga=1.2, dy=-0.25)
            if rng.random() < 0.5:   # folhagem por baixo
                ab.g('esf', q[0] + rng.uniform(-0.6, 0.6), q[2] + rng.uniform(-0.6, 0.6), r_ * 1.8, r_ * 0.8, r_ * 1.8, '3f8f3a', 0, 0, None, folga=1.2, dy=-0.2)
    # MUROS DE PEDRA PRETA a dividir os pastos (retângulos de basalto) + VACAS a pastar
    for _ in range(46):
        i_ = rng.randrange(20, fim - 20); ld = rng.choice((-1, 1))
        q = ab.lado(i_, ld * (P.W[i_] + rng.uniform(22, 70)))
        a_ = float(P.yaw[i_]) + rng.uniform(-15, 15); w_ = rng.uniform(24, 40); d_ = rng.uniform(18, 30)
        ra = math.radians(a_); ux, uz = math.sin(ra), math.cos(ra); vx, vz = uz, -ux
        ymin_, yc_ = ab.assento(q[0], q[2], w_, d_, a_)
        if yc_ - ymin_ > 2.5: continue                  # v0.9p: só em pastos planos (nas encostas os muros ficavam enormes)
        for (cx, cz, L, ang) in ((ux * d_ / 2, uz * d_ / 2, w_, a_ + 90), (-ux * d_ / 2, -uz * d_ / 2, w_, a_ + 90),
                                 (vx * w_ / 2, vz * w_ / 2, d_, a_), (-vx * w_ / 2, -vz * w_ / 2, d_, a_)):
            ab.g('caixa', q[0] + cx, q[2] + cz, 0.9, 1.1, L, '3a3a40', ang, COLIDE, 'granito', folga=4, dy=0.4, assentar=True)
        for _v in range(rng.randrange(1, 4)):   # vacas (brancas com manchas pretas, como as dos Açores)
            px, pz = q[0] + rng.uniform(-w_ / 3, w_ / 3) * vx + rng.uniform(-d_ / 3, d_ / 3) * ux, q[2] + rng.uniform(-w_ / 3, w_ / 3) * vz + rng.uniform(-d_ / 3, d_ / 3) * uz
            yv_ = rng.uniform(0, 360); rv = math.radians(yv_); fx, fz = math.sin(rv), math.cos(rv)
            if not ab.g('caixa', px, pz, 0.9, 0.9, 1.9, 'f2f2ee', yv_, 0, None, folga=4, dy=0.9): continue
            y0 = ab.ultimo_topo                     # topo do corpo (o corpo vai de y0-0.9 a y0)
            m.g('caixa', px + fx * 0.2, y0 - 0.7, pz + fz * 0.2, 0.94, 0.74, 0.7, '1c1c20', yv_)            # mancha preta
            m.g('caixa', px + fx * 1.15, y0 - 0.5, pz + fz * 1.15, 0.55, 0.55, 0.6, 'f2f2ee', yv_)           # cabeça
            m.g('caixa', px + fx * 1.47, y0 - 0.45, pz + fz * 1.47, 0.45, 0.3, 0.16, 'e8a0a0', yv_)          # focinho
            for (lx, lz) in ((0.3, 0.7), (-0.3, 0.7), (0.3, -0.7), (-0.3, -0.7)):
                m.g('caixa', px + fx * lz + fz * lx, y0 - 1.8, pz + fz * lz - fx * lx, 0.18, 0.95, 0.18, '2a2a2e', yv_)
    # CRIPTOMÉRIAS (cones verde-escuros) em manchas e árvores fofas
    for _ in range(520):
        i_ = rng.randrange(0, fim); ld = rng.choice((-1, 1))
        q = ab.lado(i_, ld * (P.W[i_] + rng.uniform(10, 75)))
        if rng.random() < 0.6:
            h = rng.uniform(9, 16)
            if ab.g('cil', q[0], q[2], 0.5, 1.4, 0.5, '4a3020', 0, COLIDE, None, folga=3):
                m.g('cone', q[0], m.chao(q[0], q[2]) + 1.0, q[2], h * 0.32, h, h * 0.32, rng.choice(['1f4f2a', '2a5f30', '1a4424']))
        else:
            ab.peca('arvore_toon' if rng.random() < 0.6 else 'arvore_toon2', q[0], q[2], rng.uniform(0, 360), rng.uniform(1.1, 1.7))
    for _ in range(120):
        i_ = rng.randrange(0, fim); ld = rng.choice((-1, 1))
        q = ab.lado(i_, ld * (P.W[i_] + rng.uniform(8, 50)))
        ab.peca(rng.choice(('rocha_a', 'rocha_b')), q[0], q[2], rng.uniform(0, 360), rng.uniform(1.2, 2.4))
    # vedações de madeira nas curvas (para se ver o traçado)
    for i_ in range(0, fim, 3):
        if abs(P.curva[i_]) < 0.35: continue
        s_ = -1 if P.curva[i_] > 0 else 1
        q = ab.lado(i_, s_ * (P.W[i_] + 5.2)); ab.peca('vedacao', q[0], q[2], float(P.yaw[i_]) - 90, 1.0)
    # IGREJA BRANCA com cantaria preta (Igreja de São Nicolau) perto da meta, do lado de fora da curva
    i_ = int(fim * 0.9); q = ab.lado(i_, P.W[i_] + 26); a_ = float(P.yaw[i_]) - 90
    if ab.g('caixa', q[0], q[2], 12, 9, 20, 'f7f7f2', a_, COLIDE, None, folga=6, dy=-0.3, assentar=True):
        y0 = ab.ultimo_topo
        m.g('pir', q[0], y0, q[2], 12.6, 4.5, 20.6, '3a3a40', a_)
        ra = math.radians(a_); tx, tz = math.sin(ra) * 11, math.cos(ra) * 11
        m.g('caixa', q[0] + tx, y0 - 9 + 8, q[2] + tz, 5, 16, 5, 'f7f7f2', a_)            # torre
        m.g('pir', q[0] + tx, y0 + 7, q[2] + tz, 5.4, 4, 5.4, '3a3a40', a_)
        for (ex, ez) in ((6.1, 10.1), (-6.1, 10.1), (6.1, -10.1), (-6.1, -10.1)):         # cunhais pretos
            m.g('caixa', q[0] + math.cos(ra) * ex + math.sin(ra) * ez, y0 - 4.5, q[2] - math.sin(ra) * ex + math.cos(ra) * ez, 0.5, 9, 0.5, '2a2a30', a_)
    # MIRADOURO DA VISTA DO REI na partida: plataforma de pedra com muro baixo e bancos
    q = ab.lado(30, -(P.W[30] + 16)); a_ = float(P.yaw[30])
    if ab.g('caixa', q[0], q[2], 16, 1.0, 12, '8a8a90', a_, COLIDE, 'granito', folga=6, dy=0.2, assentar=True):
        y0 = ab.ultimo_topo
        m.g('caixa', q[0], y0 + 0.6, q[2], 16, 1.2, 0.7, '3a3a40', a_, COLIDE, 'granito')
    ab.estrada_viva(cores=('e63946', 'f4f4f4'), faixas=('7cc44a', '4f7ff0', 'f4f4f4', '2f6bea'))
    ab.corrida(tipo_bola=7, estilos=dict(poste=1, bomba=2, esmag=3, comboio=1))   # pneus, meteoros, rochedos, comboio do faroeste
    ab.gravar()


def espectro():
    """v0.9q QUEDA DO ESPECTRO (descida do boss Espectro): do ALTAR no topo da falésia, a descer em ESPIRAL pela torre
    em ruínas, pelas ruelas da cidade destruída, pela mina de cristais roxos, saltos sobre a fenda de lava e curvas
    inclinadas, até à cratera do cristal gigante. Noite roxa, relâmpagos e brasas (ITMMundoEspectro) e o Espectro
    gigante a observar lá em baixo."""
    ordens = [('r', 160), ('c', -90, 60), ('r', 120), ('c', 540, 48), ('r', 200), ('c', -100, 50), ('r', 180), ('c', 120, 45),
              ('r', 260), ('c', -150, 44), ('r', 220), ('c', 160, 44), ('r', 240), ('c', -60, 90), ('r', 280), ('c', 40, 120), ('r', 260)]
    trocos = [dict(tipo='ruela', f0=0.22, f1=0.32, arcos=False, roupa=['3a2a4a', '5a1a2a', '2a2a32']),       # cidade em ruínas
              dict(tipo='gruta', f0=0.40, f1=0.48, rocha='rocha_vulcanica', cor='1e1428', cristais=['b040ff', 'd070ff', 'ff4fd8']),   # mina de cristais
              dict(tipo='ponte', f0=0.58, f1=0.61, estilo='pedra', fundo=46.0, agua=False),            # ponte partida sobre a fenda
              dict(tipo='fenda', f0=0.70, f1=0.78),                                                      # fenda de lava
              dict(tipo='vale', f0=0.88, f1=0.97)]                                                       # a cratera
    def cam(ter):
        C = np.zeros(ter.X.shape + (4,))
        k = ter.d - ter.w
        C[..., 2] = 1
        C[(k < 14)] = (0, 0.6, 0.4, 0)
        C[(k < 3)] = (0, 1, 0, 0)
        C[(k > 50)] = (0, 0, 0.5, 0.5)
        return C
    ab = MapaAB('ITM_EspectroAB', 'espectro_ab', ajustar(ordens), 6606, dict(
        ceu='noite', camadas=['rocha_vulcanica', 'terra', 'rocha_vulcanica', 'lama'], estrada='asfalto', estradaCor='4a4652', muro='pedra_castelo', muroCor='3a3044',
        sol='ff6a3a', solInt=0.9, solAlt=10, solRumo=160, ceuTopo='12041e', ceuChao='8a2412', ceuExposicao=0.5, ambiente='3a2046',
        nevoeiroCor='2a0d22', nevIni=90, nevFim=700),
        regresso_lado=-1, parede=60.0, camadas_fn=cam, trocos=trocos, canal=5.0, saltos=4, salto_alt=11.0, incl_max=22.0)
    m, P, rng, fim = ab.m, ab.P, ab.rng, ab.fim
    CRIS = ['b040ff', '8a2be2', 'd070ff', '5a1a9a']
    # cristais, prédios partidos, rochas e poças de lava ao longo da descida
    for _ in range(900):
        i_ = rng.randrange(20, fim); ld = rng.choice((-1, 1))
        q = ab.lado(i_, ld * (P.W[i_] + rng.uniform(5, 45)))
        r = rng.random()
        if r < 0.35:
            k = rng.uniform(0.6, 1.6)
            if ab.g('cone', q[0], q[2], 1.6 * k, rng.uniform(4, 13) * k, 1.6 * k, rng.choice(CRIS), rng.uniform(0, 90), BRILHA, folga=3, dy=-0.5):
                y = m.chao(q[0], q[2])
                for c_ in range(2): m.g('cone', q[0] + rng.uniform(-1.5, 1.5) * k, y - 0.5, q[2] + rng.uniform(-1.5, 1.5) * k, 1.0 * k, rng.uniform(2, 6) * k, 1.0 * k, rng.choice(CRIS), 0, BRILHA)
        elif r < 0.55:
            larg, alto = rng.uniform(7, 13), rng.uniform(12, 34)
            ab.g('caixa', q[0], q[2], larg, alto, larg, rng.choice(['2e2a34', '3a3640', '262230']), rng.uniform(0, 90), COLIDE, 'betao', folga=6, assentar=True)
        elif r < 0.75:
            ab.peca(rng.choice(('rocha_a', 'rocha_b')), q[0], q[2], rng.uniform(0, 360), rng.uniform(1.6, 3.4))
        else:
            if ab.g('cil', q[0], q[2], rng.uniform(4, 9), 0.3, rng.uniform(4, 9), 'ff5a14', 0, BRILHA, folga=4, dy=0.05):
                pass
    # obeliscos com runas à volta do ALTAR, na partida
    for k in range(8):
        a = k * math.pi * 2 / 8
        x, z = math.cos(a) * 28, -40 + math.sin(a) * 28
        ab.g('pir', x, z, 2.2, 14, 2.2, '15101c', math.degrees(a), 0, folga=3)
        ab.g('caixa', x, z, 0.4, 1.4, 2.3, 'c050ff', math.degrees(-a), BRILHA, folga=3, dy=6)
    m.add('g_luz', (0, P.P[0, 1] + 10, -40), 0, (50, 2.4, 1), 0xb050ff)
    # a CRATERA lá em baixo: lava e o cristal gigante do Espectro
    i_ = int(fim * 0.95); q = ab.lado(i_, -(P.W[i_] + 60))
    y = m.chao(q[0], q[2])
    m.g('cil', q[0], y - 0.5, q[2], 50, 0.6, 50, 'ff5a14', 0, BRILHA)
    m.g('cone', q[0], y - 2, q[2], 9, 46, 9, 'c060ff', 0, BRILHA)
    for k in range(6):
        a = k * 1.047
        m.g('cone', q[0] + math.cos(a) * 7, y - 2, q[2] + math.sin(a) * 7, 5, rng.uniform(16, 26), 5, rng.choice(CRIS), math.degrees(a), BRILHA)
    m.add('g_luz', (q[0], y + 12, q[2]), 0, (90, 3.0, 1), 0xb050ff)
    # luzes roxas e laranja pelo caminho
    for f in np.linspace(0.05, 0.95, 14):
        i_ = int(fim * f); m.add('g_luz', P.ponto(i_, 0, 8), 0, (45, 1.6, 1), 0xb050ff if int(f * 14) % 2 else 0xff6a20)
    ab.estrada_viva(cores=('5a1a9a', 'c060ff'), faixas=('b040ff', 'ff6a20', '3a3044', 'd070ff'))
    ab.corrida(tipo_bola=7, estilos=dict(poste=4, bomba=2, esmag=3, comboio=-1))
    ab.gravar()


MAPAS = dict(espectro=espectro, montes=montes, porto=porto, rio=rio, monaco=monaco, canyon=canyon)
if __name__ == '__main__':
    for n in (sys.argv[1:] or list(MAPAS)): MAPAS[n]()
