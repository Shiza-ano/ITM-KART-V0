# v0.9n: QUATRO MAPAS NOVOS DE PONTO A A PONTO B (3,5 km a descer, como a DESCIDA original, agora MONTES VERDES):
#   PORTO   — da Sé à Ribeira: ruas de casas coloridas em escada, a Torre dos Clérigos, as caves e o Douro com rabelos
#   RIO     — do Cristo Redentor a Copacabana: favela em ziguezague no morro, mata e a reta da praia
#   MÓNACO  — Grande Corniche: estrada de falésia com ganchos, moradias, túnel e o porto com iates e o casino
#   CANYON  — desfiladeiro de rocha vermelha: curvas largas, mesas de pedra, cactos, mina e ponte de tábuas
# Todos com a estrada de 24 m, os mesmos obstáculos (pedregulhos, pilares, meteoros, esmagadores) e poder único.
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
    ordens = [('r', 200), ('c', 90, 45), ('r', 160), ('c', -90, 45), ('r', 200), ('c', 90, 45), ('r', 140), ('c', -90, 45),
              ('r', 220), ('c', -120, 40), ('r', 120), ('c', 150, 38), ('r', 200), ('c', 60, 60), ('r', 260), ('c', -90, 50),
              ('r', 300), ('c', 30, 80), ('r', 200)]
    e, t = fim_e_tangente(ordens)
    mar = mascara_mar(e, t, 1, atras=330, frente=700, prof=600, recuo=55)
    ab = MapaAB('ITM_PortoAB', 'porto_ab', ajustar(ordens), 1801, dict(
        ceu='tarde', camadas=['relva', 'calcada_cinza', 'granito', 'areia'], muro='granito', estrada='calcada_cinza', estradaCor='e9e4dc',
        sol='ffd2a0', solInt=2.4, solAlt=32, solRumo=70, ceuTopo='4a86d8', ceuChao='ffd9b0', nevoeiroCor='f0caa8', nevIni=450, nevFim=1700),
        regresso_lado=-1, mar=mar, parede=40.0)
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
            yaw = float(P.yaw[i]) + (180 if ld > 0 else 0)          # a frente (+z da casa) virada para a estrada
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
    ab = MapaAB('ITM_RioAB', 'rio_ab', ajustar(ordens), 2207, dict(
        ceu='dia', camadas=['relva', 'terra', 'calcada_ondas', 'areia'], estrada='asfalto', muro='tijolo', muroCor='f0d8c0',
        sol='fff0d0', solInt=2.6, solAlt=58, solRumo=-40, ceuTopo='2f8fe8', ceuChao='e0f4ff', nevoeiroCor='cfe8f6', nevIni=500, nevFim=1900),
        regresso_lado=-1, mar=mar, parede=50.0)
    m, P, rng, fim = ab.m, ab.P, ab.rng, ab.fim
    _, centro, yaw_mar, tam = ab.mar_info
    m.add('mar', (centro[0], 0.0, centro[1]), yaw_mar, (tam[1], 1, tam[0]))
    # Cristo Redentor num pico perto da partida
    q = ab.lado(60, -95); m.add('cristo', (q[0], m.chao(q[0], q[2]) + 4, q[2]), float(P.yaw[60]) + 180)
    # FAVELA: casas pequenas de cores, aos montes, no primeiro terço (morro)
    for _ in range(2600):
        i_ = rng.randrange(0, int(fim * 0.42)); ld = rng.choice((-1, 1))
        dist = P.W[i_] + rng.uniform(5.5, 70)
        q = ab.lado(i_, ld * dist)
        sx, sy, sz = rng.uniform(4, 6.5), rng.choice([3, 3.2, 5.8, 6, 8.6]), rng.uniform(4, 6)
        d, k = P.arvore.query([q[0], q[2]])
        if d < P.W[k] + 4 + max(sx, sz) * 0.6: continue
        yaw = float(P.yaw[i_]) + rng.uniform(-8, 8)
        ymin, yc = ab.assento(q[0], q[2], sx, sz, yaw)
        m.add('casa', (q[0], ymin - 0.3, q[2]), yaw, (sx, sy + yc - ymin, sz), rng.randrange(12))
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
    for _ in range(160):
        i_ = rng.randrange(i0, fim); q = ab.lado(i_, P.W[i_] + rng.uniform(18, 50))
        y = m.chao(q[0], q[2])
        if y < 0.3: continue
        ab.g('cil', q[0], q[2], 0.08, 2.2, 0.08, 'eeeeee', folga=6)
        ab.g('cone', q[0], q[2], 2.8, 0.7, 2.8, rng.choice(cores), folga=6, dy=1.9)
    # Pão de Açúcar no mar
    tt = np.array(t) / np.linalg.norm(t); nr = np.array([tt[1], -tt[0]])
    for (a, b, r, h) in ((420, -150, 70, 160), (330, -60, 50, 80)):
        p = e + nr * a + tt * b
        m.g('esf', p[0], -h * 0.9, p[1], r * 1.25, h * 2.0, r, '7a7366')
        m.g('esf', p[0], h * 0.25, p[1], r * 0.9, h * 0.55, r * 0.75, '4e7a34')
    ab.estrada_viva(cores=('2e9e4a', 'ffd23f'), faixas=('2e9e4a', 'ffd23f', '2f6bea', 'f4f4f4'))
    ab.corrida(tipo_bola=2, estilos=dict(poste=6, bomba=4, esmag=3, comboio=6))   # pranchas, cocos, rochedos, pão de forma
    ab.gravar()


# ====================================================================== MÓNACO
def monaco():
    ordens = [('r', 150), ('c', -60, 120), ('r', 200), ('c', 150, 45), ('r', 300), ('c', -180, 42), ('r', 300), ('c', 180, 42),
              ('r', 200), ('c', -60, 120), ('r', 220), ('c', -30, 100), ('r', 180), ('c', 50, 120), ('r', 250)]
    e, t = fim_e_tangente(ordens)
    mar = mascara_mar(e, t, -1, atras=300, frente=700, prof=700, recuo=60)
    ab = MapaAB('ITM_MonacoAB', 'monaco_ab', ajustar(ordens), 3301, dict(
        ceu='dia', camadas=['relva', 'calcada_cinza', 'pedra_areia', 'areia'], estrada='asfalto', muro='barreira',
        sol='fff2d8', solInt=2.6, solAlt=52, solRumo=-60, ceuTopo='3a8fe8', ceuChao='dff0fa', nevoeiroCor='cfe4f2', nevIni=500, nevFim=1900),
        regresso_lado=0, mar=mar, parede=55.0)
    m, P, rng, fim = ab.m, ab.P, ab.rng, ab.fim
    _, centro, yaw_mar, tam = ab.mar_info
    m.add('mar', (centro[0], 0.0, centro[1]), yaw_mar, (tam[1], 1, tam[0]))
    tons = ['f6e7c8', 'f3d2b8', 'efe0d0', 'f7f0dc', 'f2c9a8', 'e8d8b8']
    # moradias com telhado vermelho na encosta (mais juntas à medida que se desce)
    for _ in range(520):
        i_ = rng.randrange(40, fim); ld = rng.choice((-1, 1))
        q = ab.lado(i_, ld * (P.W[i_] + rng.uniform(12, 55)))
        sx, sy, sz = rng.uniform(9, 16), rng.uniform(6, 13), rng.uniform(9, 14)
        yaw = float(P.yaw[i_]) + rng.uniform(-10, 10)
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
    # TÚNEL na reta de 180 m antes da última curva: lajes por cima da estrada e paredes dos lados
    d_ = tartaruga(ajustar(ordens)); L = comprimento(d_)
    i0 = int(fim * 0.80); i1 = int(fim * 0.86)
    for i_ in range(i0, i1, 3):
        p = P.P[i_]
        m.g('caixa', p[0], p[1] + 8.5, p[2], 2 * P.W[i_] + 8, 1.6, 6.4, '8a8478', float(P.yaw[i_]), 0, 'betao')
        for ld in (-1, 1):
            q = ab.lado(i_, ld * (P.W[i_] + 3.2))
            m.g('caixa', q[0], p[1] - 1, q[2], 2.2, 10.5, 6.4, 'a39d90', float(P.yaw[i_]), COLIDE, 'betao')
        if i_ % 9 == 0: m.g('caixa', p[0], p[1] + 8.3, p[2], 3, 0.2, 0.6, 'fff2c0', float(P.yaw[i_]), BRILHA)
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
    ab = MapaAB('ITM_CanyonAB', 'canyon_ab', ajustar(ordens), 4409, dict(
        ceu='tarde', camadas=['areia_deserto', 'terra', 'rocha_vermelha', 'pedra_areia'], estrada='terra', estradaCor='e8b088', muro='tabuas',
        sol='ffd8a8', solInt=2.6, solAlt=36, solRumo=-70, ceuTopo='5a8fd0', ceuChao='f0d8b0', nevoeiroCor='e8c8a0', nevIni=450, nevFim=1700),
        regresso_lado=-1, parede=75.0, camadas_fn=cam)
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
    DESCIDA = [(0, 330, 0), (0, 322, 90), (120, 308, 170), (300, 288, 185), (430, 268, 260), (440, 250, 390), (310, 232, 460),
               (70, 210, 450), (-180, 188, 470), (-360, 168, 530), (-385, 150, 660), (-255, 132, 730), (0, 112, 730), (250, 92, 750),
               (385, 76, 830), (385, 60, 960), (225, 46, 1030), (0, 32, 1040), (-200, 20, 1060), (-270, 12, 1160), (-210, 10, 1260)]
    def cam(ter):
        C = np.zeros(ter.X.shape + (4,))
        k = ter.d - ter.w
        C[..., 2] = 1
        C[(k < 14)] = (0.4, 0.6, 0, 0)
        C[(k < 3)] = (0, 1, 0, 0)
        C[(k > 40) & (ter.H > 200)] = (0.6, 0, 0.4, 0)
        return C
    ab = MapaAB('ITM_Descida', 'descida', None, 909, dict(
        ceu='dia', camadas=['relva', 'terra', 'pedra_areia', 'areia_deserto'], muro='tabuas', estrada='terra', estradaCor='e8b4a6',
        sol='fff2d6', solInt=2.3, solAlt=55, solRumo=-30, ceuTopo='3f9cf0', ceuChao='dff0ff', nevoeiroCor='cfe6f6', nevIni=500, nevFim=1800),
        regresso_lado=-1, parede=45.0, camadas_fn=cam, pontos3d=DESCIDA)
    m, P, rng, fim = ab.m, ab.P, ab.rng, ab.fim
    for i_ in range(0, fim, 3):
        if abs(P.curva[i_]) < 0.35: continue
        s_ = -1 if P.curva[i_] > 0 else 1
        q = ab.lado(i_, s_ * (P.W[i_] + 2.6)); ab.peca('vedacao', q[0], q[2], float(P.yaw[i_]) - 90, 1.0)
    for i_ in range(40, fim, 70):
        s_ = -1 if P.curva[i_] > 0 else 1
        for k in range(3):
            q = ab.lado(i_ + k * 3, s_ * (P.W[i_] + 5)); ab.peca('palha' if k % 2 == 0 else 'pneus', q[0], q[2], float(P.yaw[i_]), 1.0)
    for f in (0.18, 0.52, 0.86):
        i_ = int(fim * f); q = ab.lado(i_, -(P.W[i_] + 14)); ab.peca('torre', q[0], q[2], float(P.yaw[i_]), 1.2)
    for _ in range(900):
        i_ = rng.randrange(0, fim); s_ = rng.choice((-1, 1))
        q = ab.lado(i_, s_ * (P.W[i_] + rng.uniform(6, 45)))
        r = rng.random()
        if r < 0.55: ab.peca('arvore_toon' if rng.random() < 0.6 else 'arvore_toon2', q[0], q[2], rng.uniform(0, 360), rng.uniform(1.0, 1.8))
        elif r < 0.8: ab.peca(rng.choice(('rocha_a', 'rocha_b')), q[0], q[2], rng.uniform(0, 360), rng.uniform(1.5, 3.2))
        else: ab.peca('flores', q[0], q[2], rng.uniform(0, 360), rng.uniform(1, 1.6), False)
    for x in (-30, -20, -10): ab.peca('tenda', x, -40, 180, 1.2)
    p = P.P[fim]; ab.peca('tenda', p[0] - 30, p[2] + 10, 90, 1.2); ab.peca('tenda', p[0] - 30, p[2] + 22, 90, 1.2)
    ab.estrada_viva(cores=('e63946', 'f4f4f4'), faixas=('7cc44a', 'ffd23f', 'e63946', '2f6bea'))
    ab.corrida(tipo_bola=7, estilos=dict(poste=1, bomba=2, esmag=3, comboio=1))   # pneus, meteoros, rochedos, comboio do faroeste
    ab.gravar()


MAPAS = dict(montes=montes, porto=porto, rio=rio, monaco=monaco, canyon=canyon)
if __name__ == '__main__':
    for n in (sys.argv[1:] or list(MAPAS)): MAPAS[n]()
