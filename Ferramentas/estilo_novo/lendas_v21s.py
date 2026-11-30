# V2.1s · 3 LENDA novos com carroçaria de carro a sério (pedido do Augusto, depois de gostar do Camaro no Ninja):
#   ESQUELETO T-REX  -> "FÓSSIL STO": supercarro à LAMBORGHINI HURACÁN STO com asa, verde e preto, e o crânio de T-Rex
#                       como figura de proa no capô (a cabeça de que o Augusto gostou), barbatana de vértebras e costelas
#   NAVE HOVER       -> "HOVER 88": à DELOREAN DMC-12 (cunha de inox, portas de asa de gaivota abertas, persianas atrás)
#                       em modo hover do filme: circuitos do tempo, "condensador de fluxo" e reator atrás
#   KART VULCÃO      -> "ERUPÇÃO R34": continua o vulcão (lava, rocha, cores) mas com carroçaria à NISSAN SKYLINE GT-R R34
# Medidas em cm, X direita, Y frente, Z cima. Rodas: frente y 58,6 · trás y -68,1 · x ±40,4 (LENDA 20 % maiores).
# Uso: python3 Ferramentas/estilo_novo/karts_garagem.py lendas21s [--prev pasta]
import math
from mathutils import Vector
import lendas_v09v as _L


def registar(g):
    globals().update({k: v for k, v in g.items() if not k.startswith('__')})


def _sq(w, z0, zt, r, n=4):
    return _L.secao_quadrada(w, z0, zt, r, n)


def _encurtar(frente=0.74, tras=0.82):
    """encolhe só as consolas (o que está à frente das rodas da frente e atrás das de trás), em coordenadas do mundo:
    os carros copiados de carros a sério ficavam compridos demais para as rodas do kart"""
    for o in list(bpy.context.scene.objects):
        if o.type != 'MESH': continue
        mw = o.matrix_world; inv = mw.inverted()
        for v in o.data.vertices:
            w = mw @ v.co
            if w.y > 58.6: w.y = 58.6 + (w.y - 58.6) * frente
            elif w.y < -68.1: w.y = -68.1 + (w.y + 68.1) * tras
            v.co = inv @ w
        o.data.update()


def _copia_tira(base, x, zmin, larg, m, P, corte=None):
    """risca/faixa: cópia da chapa cortada numa tira ao longo do carro (segue a forma da carroçaria)"""
    st = base.copy(); st.data = base.data.copy(); bpy.context.collection.objects.link(st)
    boole(st, cubo((x, 0, zmin + 20), (larg, 320, 40)), 'INTERSECT')
    if corte is not None: boole(st, corte(), 'DIFFERENCE')
    _L.solidificar(st, 0.5, off=1.0); P(st, m, 30)


# ================================================================== T-REX LENDA "FÓSSIL STO" (Huracán STO)
def _cranio(M, P, k, oy, oz, osso):
    """crânio de T-Rex (o mesmo desenho do LENDA anterior), à escala k, com o focinho a apontar para a frente"""
    def Y(y): return oy + (y - 70) * k
    def Z(z): return oz + (z - 22) * k
    est = [(70, 19, 22, 56), (84, 22, 22, 62), (100, 19, 22, 57), (114, 15, 22, 49), (126, 12, 22, 43), (134, 9, 24, 37)]
    cr = loft([(Y(y), [(x * k, Z(z)) for (x, z) in _sq(w, z0, zt, 7)]) for (y, w, z0, zt) in est], 'cranio')
    for s in (1, -1):
        boole(cr, esfera((s * 21 * k, Y(82), Z(45)), (7 * k, 8 * k, 9 * k), 16, 8), 'DIFFERENCE')
        boole(cr, esfera((s * 18 * k, Y(104), Z(38)), (6 * k, 12 * k, 7 * k), 16, 8), 'DIFFERENCE')
    P(cr, osso, 35)
    for s in (1, -1):
        P(esfera((s * 14 * k, Y(82), Z(45)), (6.4 * k, 6.4 * k, 7.4 * k), 16, 8), M['OLHO_AM'])
        P(tubo([(s * 8 * k, Y(74), Z(60)), (s * 17 * k, Y(82), Z(59)), (s * 20 * k, Y(90), Z(55))], 3.0 * k, 'crista'), osso)
        P(esfera((s * 5 * k, Y(134), Z(33)), (2.6 * k, 2 * k, 2 * k), 10, 6), M['PRETO'])
        for j in range(7):
            P(cil((s * (18 - j * 1.1) * k, Y(90 + j * 6.6), Z(20)), 1.6 * k, 7 * k, v=6, r2=0.15, rot=(180, 0, 0)), M['BRANCO'])
    mx = loft([(Y(y), [(x * k, Z(z)) for (x, z) in _sq(w, 9, 19, 4)]) for (y, w) in ((72, 19), (100, 17), (130, 11))], 'maxilar')
    mx.rotation_euler = (math.radians(9), 0, 0); aplicar(mx); P(mx, osso, 35)


def k_trex_sto(M, P):
    """FÓSSIL STO: cunha de supercarro com as consolas curtas (nariz a 21 cm, cabine a 40, traseira a 41), guarda-lamas
    largos, capô com respiros, faróis em Y, entradas de ar hexagonais à frente e dos lados (com COSTELAS de osso),
    tomada de ar no tejadilho (snorkel), barbatana de tubarão feita de VÉRTEBRAS, persianas de carbono atrás, asa GT
    enorme e escapes altos. Verde (cor DET) e carbono, osso (cor do kart) nos detalhes e o crânio de T-Rex no capô."""
    VERDE, OSSO, PRETO, CARB, MET, NEON = M['DET'], M['CORPO'], M['PRETO'], M['CARB'], M['METAL'], M['NEON']
    chassis_preto(M, P, 200)
    #        y    w   z0   zt   r
    est = [(110, 40, 9, 21, 3), (102, 46, 8, 24, 4), (88, 50, 8, 28, 5), (72, 52, 8, 31, 6), (56, 52, 8, 32.5, 6),
           (40, 49, 8, 34, 6), (22, 47, 8, 36, 6), (4, 47, 8, 38, 6), (-16, 50, 8, 40, 7), (-38, 53.5, 8, 41, 7),
           (-60, 54.5, 8, 41.5, 7), (-80, 54, 8.5, 41, 7), (-96, 51, 9.5, 39.5, 6), (-108, 46, 11, 37, 5)]
    est = [(y, w, z0, z0 + (zt - z0) * 1.14, r) for (y, w, z0, zt, r) in est]   # um pouco mais alto (lia-se como um barco)
    c = loft([(y, _sq(w, z0, zt, r)) for (y, w, z0, zt, r) in est], 'carrocaria')
    for s in (1, -1):
        boole(c, caixa((s * 49, 60, 25), (9, 44, 18), 5), 'UNION')
        boole(c, caixa((s * 51.5, -66, 31), (9, 52, 20), 6), 'UNION')
    arcos(c, 6.5, 52)
    corte = lambda: caixa((0, -16, 46), (44, 58, 32), 6)
    boole(c, corte(), 'DIFFERENCE')
    bevel(c, 0.8, 2, 40); P(c, OSSO, 35)   # V2.1s: carroçaria cor de OSSO (era verde: parecia mais carro que esqueleto)
    _copia_tira(c, 0, 28, 9, VERDE, P, corte=lambda: caixa((0, -16, 42), (46, 60, 32), 6))
    for x in (-5.4, 5.4): _copia_tira(c, x, 28, 1.0, NEON, P, corte=lambda: caixa((0, -16, 42), (46, 60, 32), 6))
    # frente: splitter, entradas hexagonais, canards, faróis em Y
    P(caixa((0, 111, 6.6), (84, 9, 1.4), 0.6, seg=2), CARB)
    for s in (1, -1):
        P(cil((s * 30, 108.6, 14), 9, 2.4, rot=(90, 0, 0), v=6), PRETO)
        for j in range(3): P(caixa((s * 30, 109.6, 10 + j * 4), (14, 0.6, 0.6), 0.2, seg=1), CARB)
        P(caixa((s * 47, 107, 12), (8, 5, 1), 0.4, rot=(0, 0, s * 20), seg=1), CARB)
        P(caixa((s * 30, 104.8, 22.6), (16, 1.0, 1.4), 0.4, rot=(0, -s * 12, s * 14), seg=1), M['LUZ'])
        P(caixa((s * 27, 105.1, 20.2), (8, 1.0, 1.2), 0.4, rot=(0, s * 30, s * 14), seg=1), M['LUZ'])
        P(caixa((s * 30, 104.1, 21.5), (17, 1.2, 4.6), 0.8, rot=(0, 0, s * 14), seg=2), PRETO)
    for s in (1, -1):
        P(caixa((s * 16, 86, 31.4), (14, 16, 1.2), 0.5, rot=(-10, 0, 0), seg=1), PRETO)
        for j in range(4): P(caixa((s * 16, 80.5 + j * 3.6, 32.0 - j * 0.6), (13, 0.7, 0.6), 0.2, rot=(-10, 0, 0), seg=1), CARB)
    _cranio(M, P, 0.62, 76, 28.5, OSSO)   # V2.1s: crânio maior
    # para-brisas, arco de carbono e as barras do "tejadilho"
    P(caixa((0, 17, 42.6), (66, 1.4, 10), 1.0, rot=(-62, 0, 0), seg=2), M['VIDRO'])
    P(caixa((0, 12.6, 46.4), (68, 2.6, 1.8), 0.8, rot=(-62, 0, 0), seg=2), PRETO)
    P(tubo([(-24, -42, 43), (-22, -46, 55), (22, -46, 55), (24, -42, 43)], 2.2, 'targa'), CARB)
    for s in (1, -1): P(tubo([(s * 30, 12.6, 46.4), (s * 25, -10, 54), (s * 22, -46, 55)], 1.5, 'tejadilho'), CARB)
    # lados
    for s in (1, -1):
        P(caixa((s * 50.6, -36, 26), (2, 26, 16), 2, rot=(0, 0, s * -4), seg=2), PRETO)
        for j in range(4):
            yy = -27 - j * 6
            P(tubo([(s * 51.8, yy, 33), (s * 53.2, yy - 1, 26.5), (s * 52.2, yy - 2, 19)], 0.9, 'costela'), OSSO)
        P(caixa((s * 47.6, -2, 9.4), (5, 90, 3.6), 1.2, seg=2), CARB)
        P(caixa((s * 50.2, -2, 9.4), (0.6, 84, 0.8), 0.2, seg=1), NEON)
        P(caixa((s * 48.4, 22, 41.6), (6, 4, 3.2), 1.2, seg=2), VERDE); P(caixa((s * 51.4, 22.6, 41.6), (0.6, 2.6, 2.4), 0.3, seg=1), PRETO)
        P(cil((s * 47.6, 2, 23), 6, 0.6, rot=(0, 90, 0), v=24), M['BRANCO'])
        P(cil((s * 47.9, 2, 23), 4.2, 0.6, rot=(0, 90, 0), v=24), PRETO)
    # snorkel e barbatana de vértebras
    P(caixa((0, -50, 49), (18, 20, 6), 2.4, rot=(-4, 0, 0), seg=2), VERDE)
    P(caixa((0, -40.4, 49.4), (14, 1.4, 4), 0.6, seg=1), PRETO)
    P(caixa((0, -78, 47.6), (1.6, 46, 6), 0.6, seg=1), VERDE)
    for j in range(6):
        yy = -62 - j * 7
        P(esfera((0, yy, 51.6 - j * 0.5), (3.2, 3.6, 3.0), 12, 8), OSSO)
        P(cil((0, yy, 56 - j * 0.5), 1.2, 6, v=6, r2=0.3), OSSO)
    for s in (1, -1):
        for j in range(5): P(caixa((s * 18, -66 - j * 7, 45.4 - j * 0.4), (20, 2.2, 1.0), 0.4, seg=1), CARB)
    # traseira
    P(caixa((0, -108.6, 30), (82, 1.6, 9), 1, seg=2), PRETO)
    for s in (1, -1):
        P(cil((s * 30, -109.6, 31.5), 4.6, 1.2, rot=(90, 0, 0), v=6), M['FAROLIN'])
        P(cil((s * 30, -110.0, 31.5), 2.4, 1.2, rot=(90, 0, 0), v=6), PRETO)
        P(cil((s * 7, -109.4, 35), 3.0, 6, rot=(90, 0, 0), v=20), MET)
        P(cil((s * 7, -112.6, 35), 2.2, 0.8, rot=(90, 0, 0), v=20), PRETO)
        chama(M, P, (s * 7, -113.4, 35), 9, 2.0)
    P(caixa((0, -107, 13), (70, 8, 8), 1.6, rot=(14, 0, 0), seg=2), CARB)
    for x in (-27, -13.5, 0, 13.5, 27): P(caixa((x, -109.5, 11), (1.2, 9, 9), 0.3, seg=1), CARB)
    # asa GT enorme
    for s in (1, -1):
        P(tubo([(s * 19, -94, 45), (s * 19, -100, 54), (s * 19, -104, 63)], 1.6, 'cisne'), CARB)
        P(caixa((s * 46, -104, 61), (1.8, 24, 15), 0.6, seg=2), VERDE)
        P(caixa((s * 46.9, -104, 61), (0.5, 20, 1.0), 0.2, seg=1), NEON)
    P(caixa((0, -104, 64.4), (92, 16, 2.2), 0.9, rot=(-8, 0, 0), seg=2), CARB)
    P(caixa((0, -112, 66.2), (90, 1.2, 2.4), 0.4, seg=1), OSSO)
    # V2.1s ESQUELETO À VISTA: caixa torácica por fora (6 costelas grossas de cada lado, do tejadilho à saia), com
    # néon verde entre elas, garras à frente das rodas e a CAUDA de vértebras a sair por baixo da asa
    for s in (1, -1):
        for j in range(6):
            y0 = 30 - j * 13
            P(tubo([(s * 22, y0, 47 - abs(j - 2) * 0.6), (s * 44, y0 - 2, 44), (s * 56, y0 - 5, 30), (s * 53.5, y0 - 7, 13)], 2.0, 'costela'), OSSO)
            if j < 5: P(tubo([(s * 53.4, y0 - 7, 28), (s * 54.6, y0 - 12, 22)], 0.7, 'neon'), NEON)
        P(tubo([(s * 52, 10, 47), (s * 52, -58, 46)], 1.6, 'esterno'), OSSO)
        for j in range(3): P(cil((s * (34 + j * 6), 84 + j * 2, 10), 1.8, 9, v=6, r2=0.2, rot=(-60, 0, s * 20)), M['BRANCO'])   # garras
        P(caixa((s * 52, 60, 30), (0.8, 30, 1.0), 0.3, seg=1), NEON)
    for j in range(9):
        t = j / 8.0
        P(esfera((0, -112 - j * 7, 26 + t * 14 - t * t * 6), (4.6 - t * 3, 4.4 - t * 2.6, 4 - t * 2.4), 12, 8), OSSO)
        P(cil((0, -112 - j * 7, 31 + t * 14 - t * t * 6), 1.0, 5 - t * 2, v=6, r2=0.2), OSSO)
    banco(M, P, -34, 22, larg=30); volante(M, P, 2, 44)
    P(caixa((0, 8, 31), (22, 8, 8), 3, rot=(-20, 0, 0)), PRETO)
    neon_baixo(M, P, 30, 170); neon_baixo(M, P, 44, 120, 10)
    return 'gorda'


# ================================================================== NAVE HOVER LENDA "HOVER 88" (DeLorean DMC-12)
def k_nave_delorean(M, P):
    """HOVER 88: cunha de inox escovado com vincos retos (frente baixa e lisa, tejadilho plano), portas de asa de gaivota
    ABERTAS, grelha preta com 4 faróis quadrados, persianas pretas no vidro de trás, farolins com riscas, e o "modo
    hover" do filme: tubos e bobinas por cima do motor, reator atrás, discos azuis por baixo e linhas de energia."""
    INOX, AZUL, PRETO, MET, NEON = M['CORPO'], M['DET'], M['PRETO'], M['METAL'], M['NEON']
    chassis_preto(M, P, 196)
    def sec(w, z0, zc, zt):
        # secção de cunha: lados a direito com vinco a meio (zc) e topo plano
        return [(-w * 0.9, z0), (w * 0.9, z0), (w, z0 + 3), (w, zc), (w * 0.86, zt), (-w * 0.86, zt), (-w, zc), (-w, z0 + 3)]
    est = [(126, 44, 9, 15, 19), (112, 48, 8, 17, 23), (90, 49, 8, 19, 26), (66, 49.5, 8, 20, 27.5), (44, 49, 8, 21, 28.5),
           (24, 48.5, 8, 22, 30), (0, 48.5, 8, 22, 31), (-30, 49.5, 8, 23, 32), (-60, 50, 8, 23, 32), (-90, 49.5, 8.5, 23, 31.5),
           (-112, 48, 9.5, 22.5, 30.5), (-124, 46, 11, 22, 29)]
    c = loft([(y, sec(w, z0, zc, zt)) for (y, w, z0, zc, zt) in est], 'carrocaria')
    arcos(c, 6, 50)
    cab = lambda: caixa((0, -20, 36), (46, 62, 26), 4)
    boole(c, cab(), 'DIFFERENCE')
    bevel(c, 0.5, 1, 30); P(c, INOX, 25)
    # vinco preto a toda a volta (a borracha da DeLorean) e linha de energia azul por cima
    for s in (1, -1):
        P(caixa((s * 49.6, 0, 13.5), (1.2, 246, 5), 0.4, seg=1), PRETO)
        P(caixa((s * 49.4, 0, 22.2), (0.6, 230, 0.8), 0.2, seg=1), NEON)
    # frente: grelha preta com 4 faróis quadrados, piscas e o emblema
    P(caixa((0, 126.6, 15), (80, 1.4, 7), 0.6, seg=2), PRETO)
    for k_ in range(9): P(caixa((0, 127.4, 12.2 + k_ * 0.75), (30, 0.4, 0.3), 0.1, seg=1), MET)
    for s in (1, -1):
        for x in (24, 33): P(caixa((s * x, 127.2, 15.4), (7.6, 0.8, 5.2), 0.4, seg=1), M['LUZ'])
        P(caixa((s * 41, 127, 12), (5, 0.8, 2), 0.3, seg=1), M['FAROLIN'])
    P(caixa((0, 127.6, 15), (8, 0.5, 2), 0.2, seg=1), MET)
    # para-brisas inclinado e tejadilho com as PORTAS DE ASA DE GAIVOTA abertas para cima
    P(caixa((0, 17, 31.2), (62, 1.4, 11), 1.0, rot=(-50, 0, 0), seg=2), M['VIDRO'])
    P(caixa((0, 13.8, 35.0), (64, 2.4, 1.6), 0.6, rot=(-50, 0, 0), seg=2), PRETO)
    # V2.1s: sem tejadilho nem nada por cima do piloto; as PORTAS DE ASA DE GAIVOTA abrem para cima e para fora dos
    # lados (ficam ao lado da cabeça do piloto, nunca por dentro dele)
    for s in (1, -1):
        P(caixa((s * 53, -20, 50), (2.2, 40, 26), 0.8, rot=(0, s * 14, 0), seg=2), INOX)              # porta levantada
        P(caixa((s * 54.4, -14, 52), (0.8, 22, 12), 0.4, rot=(0, s * 14, 0), seg=1), M['VIDRO'])
        P(caixa((s * 49, -20, 36), (3, 40, 2), 0.6, seg=1), PRETO)                            # dobradiça na borda
        P(tubo([(s * 48, -34, 34), (s * 51, -34, 44)], 0.6, 'macaco'), MET)
        P(caixa((s * 50.2, 24, 24.5), (5, 4, 3), 1, seg=2), PRETO); P(caixa((s * 52.6, 24.4, 24.5), (0.6, 3, 2.2), 0.3, seg=1), MET)   # espelho
    P(caixa((0, 128, 9), (88, 2, 4), 0.8, seg=2), PRETO)                                       # para-choques de borracha
    P(caixa((0, -125.6, 10), (88, 2, 4), 0.8, seg=2), PRETO)
    # traseira: persianas pretas no vidro, farolins de riscas, matrícula "OUTATIME"
    for j in range(5): P(caixa((0, -56 - j * 6, 34.0 - j * 0.7), (54, 3.2, 0.8), 0.3, rot=(-8, 0, 0), seg=1), PRETO)
    P(caixa((0, -125, 22), (88, 1.4, 10), 0.6, seg=2), PRETO)
    for s in (1, -1):
        for j in range(3): P(caixa((s * 28, -125.8, 18.5 + j * 3.2), (26, 0.8, 1.8), 0.3, seg=1), M['FAROLIN'] if j != 1 else M['LUZ'])
    P(caixa((0, -126, 13), (24, 0.6, 6), 0.3, seg=1), M['BRANCO'])
    P(caixa((0, -126.4, 13), (20, 0.4, 2), 0.2, seg=1), PRETO)
    # "MODO HOVER": reator atrás, tubos e bobinas por cima do motor, condensador de fluxo no cockpit
    P(cil((0, -104, 40), 10, 12, v=24), MET); P(cil((0, -104, 46.5), 8, 1.2, v=24), NEON)
    for s in (1, -1):
        P(tubo([(s * 8, -96, 36), (s * 18, -90, 42), (s * 26, -108, 40), (s * 22, -122, 34)], 1.6, 'tubo'), MET)
        P(cil((s * 30, -86, 34), 3.6, 14, rot=(90, 0, 0), v=16), PRETO)
        for j in range(4): P(toro((s * 30, -80 - j * 4, 34), 3.8, 0.7, rot=(90, 0, 0), seg=16, mseg=4), M['COBRE'])
        P(cil((s * 22, -127, 18), 4.4, 3, rot=(90, 0, 0), v=20), MET); P(cil((s * 22, -128.8, 18), 3.4, 0.8, rot=(90, 0, 0), v=20), NEON)
    for a in (90, 210, 330):   # condensador de fluxo (Y luminoso) atrás do banco
        r = math.radians(a)
        P(caixa((math.cos(r) * 3.5, -90, 44 + math.sin(r) * 3.5), (1.2, 1.0, 7), 0.3, rot=(0, -a + 90, 0), seg=1), NEON)
    P(caixa((0, -89.6, 44), (16, 1.4, 16), 0.8, seg=2), PRETO)
    # discos de hover azuis por baixo (as rodas "deitam-se" no filme: aqui fica a luz por baixo de cada uma)
    for s in (1, -1):
        for y in (58.6, -68.1): P(cil((s * 40, y, 3), 14, 1.0, v=32), NEON)
    banco(M, P, -34, 18, larg=30); volante(M, P, 2, 40)
    neon_baixo(M, P, 30, 180)
    _encurtar()
    return 'gorda'


# ================================================================== VULCÃO LENDA "ERUPÇÃO R34" (Skyline GT-R R34)
def k_vulcao_r34(M, P):
    """ERUPÇÃO R34: carroçaria quadrada de coupé japonês dos anos 90 (frente com grelha larga e faróis rasgados,
    capô com respiros, linha de cintura reta, guarda-lamas alargados, farolins REDONDOS duplos e asa alta), em basalto
    (cor do kart) com as riscas do R34 em LAVA a brilhar, fendas de lava nos lados, um mini-vulcão no capô a fumegar,
    rochas no difusor e chamas nos escapes."""
    ROCHA, LAVA, PRETO, CARB, MET = M['CORPO'], M['DET'], M['PRETO'], M['CARB'], M['METAL']
    chassis_preto(M, P, 200)
    est = [(126, 44, 9, 24, 4), (116, 48, 8, 27, 5), (96, 50.5, 8, 29.5, 6), (74, 51, 8, 30.5, 6), (52, 50, 8, 31, 6),
           (30, 48.5, 8, 32, 6), (8, 48.5, 8, 33, 6), (-16, 49.5, 8, 34, 6), (-40, 51.5, 8, 35, 6), (-66, 52, 8, 35.5, 6),
           (-90, 51, 8.5, 35.5, 6), (-110, 49, 9.5, 35, 5), (-123, 46, 11, 33.5, 4)]
    c = loft([(y, _sq(w, z0, zt, r)) for (y, w, z0, zt, r) in est], 'carrocaria')
    for s in (1, -1):
        boole(c, caixa((s * 49, 58.6, 26), (8, 40, 20), 4), 'UNION')
        boole(c, caixa((s * 51, -68.1, 27), (8, 46, 22), 4.5), 'UNION')
    arcos(c, 6.5, 52)
    cab = lambda: caixa((0, -22, 40), (44, 62, 30), 6)
    boole(c, cab(), 'DIFFERENCE')
    bevel(c, 0.8, 2, 40); P(c, ROCHA, 35)
    # as riscas do R34 (duas faixas largas a toda a volta do capô e do tejadilho), aqui em LAVA, e as dos lados
    for x in (-9, 9): _copia_tira(c, x, 28, 6, LAVA, P, corte=lambda: caixa((0, -22, 40), (46, 64, 32), 6))
    for s in (1, -1):
        st = c.copy(); st.data = c.data.copy(); bpy.context.collection.objects.link(st)
        boole(st, cubo((s * 58, -2, 17), (40, 220, 4)), 'INTERSECT'); _L.solidificar(st, 0.4, off=1.0); P(st, LAVA, 30)
        # fendas de lava pelos lados (a rocha a rachar)
        P(tubo([(s * 52.2, 40, 25), (s * 52.6, 20, 22), (s * 52.4, 4, 27), (s * 53, -20, 23), (s * 53.6, -44, 28)], 0.8, 'fenda'), M['CHAMA'])
    # frente: grelha larga com o emblema, faróis rasgados (com "pestana" de rocha), entradas de ar, splitter
    P(caixa((0, 126.8, 20), (40, 1.4, 6), 0.8, seg=2), PRETO)
    for j in range(3): P(caixa((0, 127.6, 18 + j * 2), (36, 0.5, 0.5), 0.2, seg=1), MET)
    P(cil((0, 127.8, 20), 2.2, 0.6, rot=(90, 0, 0), v=16), LAVA)
    for s in (1, -1):
        P(caixa((s * 32, 124.6, 24), (20, 1.4, 4.4), 0.8, rot=(0, 0, s * -6), seg=2), PRETO)
        P(caixa((s * 32, 125.4, 24), (16, 0.8, 2.6), 0.4, rot=(0, 0, s * -6), seg=1), M['LUZ'])
        P(caixa((s * 32, 125.0, 26.9), (20, 2.0, 1.4), 0.5, rot=(0, 0, s * -10), seg=1), M['ESC'])
    P(caixa((0, 126.6, 12), (78, 1.6, 7), 1, seg=2), PRETO)
    for s in (1, -1): P(caixa((s * 28, 127.2, 12), (14, 0.6, 4), 0.3, seg=1), M['CHAMA'])     # brilho de lava nas entradas
    P(caixa((0, 129.6, 6.8), (86, 7, 1.4), 0.6, seg=2), CARB)
    # capô: respiros de carbono e um MINI-VULCÃO a fumegar ao centro (o vulcão do kart continua lá)
    for s in (1, -1):
        P(caixa((s * 18, 98, 30.4), (12, 14, 1.0), 0.4, seg=1), CARB)
        for j in range(4): P(caixa((s * 18, 93.5 + j * 3, 31.0), (11, 0.7, 0.5), 0.2, seg=1), PRETO)
    P(cil((0, 76, 34), 9, 9, v=9, r2=3.6), M['ESC'])
    P(cil((0, 76, 38.6), 3.4, 0.8, v=12), M['CHAMA2'])
    for j in range(3): P(esfera((j * 0.8, 76 - j, 42 + j * 3.6), (2.4 + j, 2.4 + j, 2 + j), 10, 8), M['CHAPA'])
    # para-brisas, pilares, tejadilho baixo e espelhos
    P(caixa((0, 14, 37.6), (64, 1.4, 11), 1.0, rot=(-40, 0, 0), seg=2), M['VIDRO'])
    P(caixa((0, 10.6, 41.8), (66, 2.6, 1.8), 0.8, rot=(-40, 0, 0), seg=2), PRETO)
    for s in (1, -1):
        P(caixa((s * 48.6, 16, 35), (6, 4, 3.2), 1.2, seg=2), ROCHA); P(caixa((s * 51.6, 16.6, 35), (0.6, 2.6, 2.4), 0.3, seg=1), MET)
        P(caixa((s * 47.4, -4, 9.4), (5, 96, 3.6), 1.2, seg=2), CARB)
        P(caixa((s * 50, -4, 9.4), (0.6, 90, 0.8), 0.2, seg=1), M['CHAMA'])
    # traseira: 4 farolins REDONDOS (a marca do Skyline), difusor com rochas, escapes com chamas
    P(caixa((0, -123.4, 29), (84, 1.6, 10), 1, seg=2), PRETO)
    for s in (1, -1):
        for x in (18, 32):
            P(cil((s * x, -124.4, 29), 4.6, 1.4, rot=(90, 0, 0), v=24), M['FAROLIN'])
            P(cil((s * x, -125.2, 29), 2.6, 1.0, rot=(90, 0, 0), v=24), M['CHAMA'])
        P(cil((s * 26, -124, 13), 3.4, 6, rot=(90, 0, 0), v=20), MET); P(cil((s * 26, -127.2, 13), 2.6, 0.8, rot=(90, 0, 0), v=20), PRETO)
        chama(M, P, (s * 26, -128, 13), 11, 2.6)
        for j in range(3): P(esfera((s * (6 + j * 7), -123, 9 + (j % 2) * 2), (4.6, 4, 3.4), 8, 6), M['ESC'])
    P(caixa((0, -121, 12), (60, 8, 7), 1.4, rot=(14, 0, 0), seg=2), CARB)
    # ASA alta do GT-R (duas colunas de basalto) com a placa de obsidiana e filete de lava
    for s in (1, -1):
        P(caixa((s * 24, -112, 41.5), (4, 7, 11), 1.2, seg=2), M['ESC'])
        P(caixa((s * 44, -114, 47), (1.6, 14, 8), 0.6, seg=2), ROCHA)
    P(caixa((0, -114, 47.4), (88, 13, 2.2), 0.9, rot=(-6, 0, 0), seg=2), M['LACA'])
    P(caixa((0, -120.6, 48.6), (86, 1.0, 1.2), 0.3, seg=1), M['CHAMA'])
    banco(M, P, -36, 18, larg=30); volante(M, P, 2, 42)
    P(caixa((0, 8, 29), (22, 8, 8), 3, rot=(-20, 0, 0)), PRETO)
    nitro(M, P, 46, -10, 26, 28); neon_baixo(M, P, 30, 180)
    _encurtar()
    return 'gorda'


LENDAS_V21S = dict(nave='k_nave_delorean', vulcao='k_vulcao_r34')   # V2.1s: o T-Rex voltou ao LENDA original (o Augusto preferiu)
