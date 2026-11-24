# V2.1 · OS 12 KARTS NOVOS DO MODO HISTÓRIA (4 por bioma com os que já havia). Feitos por nós, com personalidade:
#   PORTO: Kart do Colégio (carteira escolar) · Barco Rabelo · Elétrico 28
#   ATLÂNTICO NORTE: Trenó a Jato · Kart Vulcão
#   BRASIL: Fusca de Carnaval · Kombi da Praia
#   FAROESTE: Diligência do Xerife · Esqueleto T-Rex
#   RIVIERA DO FUTURO: Fórmula Riviera · Nave Hover
#   REINO DO ESPECTRO: Carro Fúnebre
# Cada kart tem a função base k_<id>(M, P) — o kart TURBO (nível 4); os níveis 1-3 saem dela no karts_garagem.py
# (L1 em cartão e tábuas, L2 com remendos, L3 pintado) — e a LENDA k_<id>_lenda(M, P), maior e com extras próprios.
# Medidas em cm (X direita, Y frente, Z cima). Rodas: frente y 58,6 r 13,75 · trás y -68,1 r 16,3 · x ±40,4.
# Usa as ajudas do karts_garagem.py (registar(globals()) chamado lá no fim).
import math, random
from mathutils import Vector
import lendas_v09v as _L09


def registar(g):
    meus = set(globals())
    globals().update({k: v for k, v in g.items() if not k.startswith('__') and k not in meus})


NIVEL = 5   # o karts_garagem.py põe aqui o nível que está a construir (1-5)


def niveis(P, L):
    """devolve n e os "P a partir do nível X": P2(...) só põe a peça do nível 2 para cima, etc. (as outras são apagadas)"""
    n = 5 if L else NIVEL
    def so(minimo):
        def P2(o, m, ang=45):
            if o is None: return None
            if n < minimo:
                bpy.data.objects.remove(o, do_unlink=True); return None
            return P(o, m, ang)
        return P2
    return n, so(2), so(3), so(4)


def _cabine(M, P, y=-38, z=21, vy=8, vz=48):
    base_lenda(M, P, y, z, vy, vz)


def _secao_redonda(w, z0, zt, n=8):
    """secção oval (meia elipse por cima, fundo plano)"""
    pts = [(-w * 0.9, z0), (w * 0.9, z0)]
    for k in range(n + 1):
        a = k / n * math.pi
        pts.append((math.cos(a) * w, z0 + 3 + math.sin(a) * (zt - z0 - 3)))
    return pts[:2] + pts[2:]


# ================================================================== PORTO
def k_colegio(M, P, L=False):
    """KART DO COLÉGIO: uma carteira da escola transformada em kart — tampo de madeira como capô, pernas de tubo
    amarelo como santantónio, mochila atrás do banco, lápis como escapes e uma régua como asa."""
    n, P2, P3, P4 = niveis(P, L)
    pele, D = M['CORPO'], M['DET']
    _cabine(M, P)
    casco_baixo(M, P, pele, larg=56)
    # tampo da carteira (capô) e o buraco do tinteiro
    P(caixa((0, 66, 42), (58, 46, 3.2), 1.2, rot=(-6, 0, 0)), M['MAD'])
    P(cil((16, 72, 44), 3.2, 1.2, rot=(-6, 0, 0), v=20), M['PRETO'])
    for s in (1, -1): P(cil((s * 24, 66, 30), 1.6, 20, v=8), D)   # pernas do tampo
    for s in (1, -1):   # pernas da carteira em tubo (santantónio dos dois lados do banco)
        P(tubo([(s * 22, -24, 24), (s * 24, -30, 52), (s * 24, -46, 56), (s * 22, -52, 26)], 1.8, 'perna'), D)
    P(tubo([(-24, -38, 55), (24, -38, 55)], 1.8, 'barra'), D)
    # mochila atrás do banco (com bolso e alças)
    P(caixa((0, -74, 38), (36, 18, 34), 6), pele); P3(caixa((0, -84, 32), (26, 6, 16), 3), D)
    for s in (1, -1): P(tubo([(s * 11, -66, 54), (s * 12, -62, 40), (s * 11, -66, 24)], 1.4, 'alca'), M['PRETO'])
    # lápis-escape (amarelo, ponta de madeira e grafite)
    for s in (1, -1):
        P3(cil((s * 16, -102, 20), 3.4, 26, rot=(90, 0, 0), v=6), M['MOST'])
        P3(cil((s * 16, -117, 20), 3.4, 6, rot=(90, 0, 0), v=6, r2=0.6), M['MAD'])
        P3(cil((s * 16, -88, 20), 3.5, 3, rot=(90, 0, 0), v=12), M['ROSA'])   # borracha
    # régua como asa (com marcas)
    P2(caixa((0, -104, 58), (78, 12, 1.6), 0.4, rot=(-6, 0, 0)), M['MAD'])
    for k in range(-7, 8): P2(cubo((k * 5, -98.5, 59), (0.6, 2.4 if k % 2 else 4, 0.4), rot=(-6, 0, 0)), M['PRETO'])
    for s in (1, -1): P2(tubo([(s * 14, -92, 30), (s * 14, -100, 56)], 1.4, 'apoio'), M['PRETO'])
    farois(M, P3, 98, 18, 24, 5)
    P(caixa((0, 106, 10), (60, 8, 6), 2), D)
    if n == 1:   # SUCATA: lancheira atada ao capô e um cartaz "ESCOLA" de cartão como asa
        P(caixa((0, 66, 50), (22, 14, 12), 2), M['AZUL']); P(tubo([(-6, 66, 56), (0, 66, 60), (6, 66, 56)], 0.8, 'pega'), M['PRETO'])
        P(caixa((0, -96, 52), (50, 2, 22), 1, rot=(-10, 0, 8)), M['CART'])
        for s in (1, -1): P(tubo([(s * 16, -88, 28), (s * 16, -96, 46)], 1.2, 'pau'), M['MADE'])
    if n == 2:   # REMENDOS: pilha de livros no tampo
        for k, m in enumerate((M['VERM'], M['AZUL'], M['ALF'])): P(caixa((-14, 64, 45.5 + k * 3.4), (20 - k * 2, 14, 3.2), 0.6, rot=(0, 0, k * 9)), m)
    if n >= 3:   # PINTADO+: livros arrumados e um apara-lápis
        for k, m in enumerate((M['VERM'], M['AZUL'])): P(caixa((-16, 64, 45.5 + k * 3.4), (18, 13, 3.2), 0.6), m)
        P(cil((18, 60, 47), 3, 6, v=12), M['METAL'])
    if n >= 4:   # TURBO: braço STOP de autocarro escolar e ponteiras cromadas nos lápis
        P(cil((-40, 0, 40), 9, 1.6, rot=(0, 90, 0), v=8), M['VERM']); P(cil((-40.9, 0, 40), 7.4, 0.4, rot=(0, 90, 0), v=8), M['BRANCO'])
        P(tubo([(-34, 0, 30), (-40, 0, 32)], 1.2, 'braco'), M['METAL'])
        for s in (1, -1): P(toro((s * 16, -95, 20), 3.6, 0.7, rot=(90, 0, 0), seg=16, mseg=6), M['METAL'])   # para-choques amarelo (estilo autocarro escolar)
    if L:
        # LENDA: quadro de ardósia como asa enorme, globo no capô, sino da escola, compasso, néon por baixo
        P(caixa((0, -110, 74), (90, 4, 30), 1.6, rot=(-8, 0, 0)), M['PRETO'])
        P(caixa((0, -108.5, 74), (94, 2, 34), 1.0, rot=(-8, 0, 0)), M['MAD'])
        for k in range(4): P(cubo((-26 + k * 16, -111.2, 70 + (k % 2) * 6), (10, 0.4, 1.0), rot=(-8, 0, 0)), M['BRANCO'])   # "contas" a giz
        for s in (1, -1): P(tubo([(s * 30, -94, 30), (s * 34, -106, 60)], 1.8, 'apoioL'), D)
        P(cil((0, 54, 40), 1.4, 10, v=8), M['OURO']); P(esfera((0, 54, 50), (8, 8, 8), 32, 16), M['AZUL'])
        P(toro((0, 54, 50), 9, 0.8, rot=(0, 90, 0), seg=32, mseg=6), M['OURO'])
        for (x, y, z) in ((5, 57, 54), (-4, 51, 47), (2, 49, 52)): P(esfera((x, y, z), (2.6, 2.6, 2.6), 12, 8), M['ALF'])   # continentes
        P(cil((-24, 34, 36), 4.5, 6, v=24, r2=6.5), M['OURO']); P(esfera((-24, 34, 33.5), (1.4, 1.4, 1.4), 8, 6), M['METAL'])   # sino
        P(tubo([(22, 40, 34), (18, 32, 44)], 0.8, 'compasso'), M['METAL']); P(tubo([(14, 40, 34), (18, 32, 44)], 0.8, 'compasso2'), M['METAL'])
        estrela(M, P, (0, -71.5, 56), 6, M['OURO'], rot=(90, 0, 0))
        nitro(M, P, 44, -20, 26, 30); neon_baixo(M, P, 30, 170)
    return 'gorda'


def k_colegio_lenda(M, P): return k_colegio(M, P, True)


def k_rabelo(M, P, L=False):
    """BARCO RABELO: o barco do Douro que levava as pipas de vinho do Porto — casco de tábuas, proa e popa levantadas,
    a grande espadela (remo do leme) atrás e as pipas no convés."""
    n, P2, P3, P4 = niveis(P, L)
    pele, D = M['CORPO'], M['DET']
    _cabine(M, P, -30)
    est = [(122, 6, 12, 40), (104, 22, 9, 30), (70, 40, 8, 27), (20, 44, 8, 26), (-30, 44, 8, 26), (-80, 40, 8, 28), (-106, 26, 9, 33), (-120, 10, 12, 42)]
    c = loft([(y, _secao_redonda(w, z0, zt)) for (y, w, z0, zt) in est], 'casco')
    boole(c, caixa((0, -10, 42), (64, 170, 32), 8), 'DIFFERENCE')   # convés aberto
    bevel(c, 1.0, 2, 40); P(c, M['MADE'], 35)
    for k in range(4):   # tábuas do casco (riscas mais claras)
        z = 12 + k * 4.2
        for s in (1, -1): P3(tubo([(s * 20, 108, z + 6), (s * 41, 60, z), (s * 44, 0, z), (s * 42, -70, z), (s * 22, -110, z + 7)], 0.9, 'tabua'), M['MAD'])
    for s in (1, -1): P(tubo([(s * 4, 124, 40), (s * 25, 100, 29), (s * 43, 40, 26.5), (s * 44, -30, 26.5), (s * 40, -80, 28.5), (s * 22, -110, 34), (s * 6, -122, 43)], 1.6, 'borda'), pele)
    # proa com a voluta e a popa alta
    P2(tubo([(0, 118, 36), (0, 128, 46), (0, 124, 54), (0, 118, 52)], 2.4, 'proa'), pele)
    P(caixa((0, -112, 46), (30, 14, 6), 2), M['MAD'])
    # espadela: o remo comprido do leme, preso à popa
    P2(tubo([(0, -100, 52), (0, -128, 46), (0, -150, 30)], 1.8, 'espadela'), M['MAD'])
    P2(caixa((0, -152, 26), (2.4, 20, 12), 1, rot=(-20, 0, 0)), M['MAD'])
    if n == 1:   # SUCATA: um remo velho atado com corda em vez da espadela e uma só pipa
        P(tubo([(-20, -100, 40), (-30, -140, 24)], 1.4, 'remo'), M['MADE']); P(caixa((-31, -146, 22), (2, 14, 8), 0.8), M['MADE'])
    # pipas de vinho do Porto no convés (à frente do piloto)
    for (x, y) in (((-14, 46), (14, 46), (0, 70)) if n >= 3 else (((0, 56),) if n == 1 else ((-14, 46), (14, 46)))):
        P(cil((x, y, 30), 9, 18, rot=(0, 90, 0), v=24), M['MADE'])
        for dx in (-6, 6): P(toro((x + dx, y, 30), 9.3, 0.8, rot=(0, 90, 0), seg=24, mseg=6), M['PRETO'])
    farois(M, P3, 112, 26, 16, 4)
    escapes_tras(M, P4, -116, 20, 14, 3, M['METAL'])
    if n >= 4:   # TURBO: bandeira do Porto na popa e duas lanternas de ferro
        P(cil((0, -114, 62), 0.8, 26, v=8), M['MADE']); P(caixa((0, -120, 70), (1, 12, 8), 0.3), pele); P(caixa((0, -120, 70), (1.2, 4, 8), 0.3), M['BRANCO'])
        for s in (1, -1): P(cil((s * 26, 100, 34), 2.6, 6, v=8), M['PRETO'])
    if L:
        # LENDA: mastro com a vela quadrada às riscas (cores do Porto), lanternas, pipas com aros de ouro, néon
        P(cil((0, 20, 60), 2.2, 70, v=12), M['MADE'])
        P(tubo([(-34, 20, 92), (34, 20, 92)], 1.4, 'verga'), M['MADE'])
        for k in range(5):
            P(caixa((-26 + k * 13, 21, 74), (13, 1.2, 34), 0.3, rot=(4, 0, 0)), pele if k % 2 == 0 else M['BRANCO'])
        P(esfera((0, 20, 97), (3, 3, 3), 12, 8), M['OURO'])
        for s in (1, -1):
            P(cil((s * 30, -96, 52), 3, 7, v=8), M['OURO']); P(esfera((s * 30, -96, 52), (2.4, 2.4, 3.2), 12, 8), M['LUZ'])
        for (x, y) in ((-14, 46), (14, 46), (0, 70)):
            for dx in (-6, 6): P(toro((x + dx, y, 30), 9.5, 1.0, rot=(0, 90, 0), seg=24, mseg=6), M['OURO'])
        estrela(M, P, (0, 126, 50), 5, M['OURO'], rot=(90, 0, 0))
        neon_baixo(M, P, 34, 180)
    return 'gorda'


def k_rabelo_lenda(M, P): return k_rabelo(M, P, True)


def k_eletrico(M, P, L=False):
    """ELÉTRICO 28: o elétrico amarelo de Lisboa em ponto pequeno — caixa alta com janelas, tejadilho branco,
    pantógrafo no teto, para-choques vermelho, número 28 e a cabine aberta para o piloto."""
    n, P2, P3, P4 = niveis(P, L)
    pele, D = M['CORPO'], M['DET']
    _cabine(M, P, -30, 21, 18, 52)
    corpo = caixa((0, 0, 34), (80, 232, 44), 9, seg=4);
    boole(corpo, caixa((0, -18, 52), (60, 120, 50), 8), 'DIFFERENCE')   # cabine aberta
    arcos(corpo, 4.0, 46); P(corpo, pele, 35)
    P(caixa((0, 0, 13.5), (82, 236, 4), 1.5), M['ESC'])                 # faixa escura em baixo
    P(caixa((0, 86, 58), (78, 56, 4), 2), M['BRANCO']); P(caixa((0, -96, 58), (78, 44, 4), 2), M['BRANCO'])   # tejadilho
    for s in (1, -1):
        for y in (96, 76, -84, -104): P2(caixa((s * 40.2, y, 44), (1.2, 14, 13), 1), M['VIDRO'])   # janelas
        P3(caixa((s * 40.6, 0, 26), (0.8, 200, 1.4), 0.3), D)              # friso
    P(caixa((0, 117, 44), (60, 1.2, 16), 1.4), M['VIDRO']); P(caixa((0, -117, 44), (60, 1.2, 14), 1.4), M['VIDRO'])
    P(caixa((0, 121, 10), (84, 6, 7), 2), M['VERM']); P(caixa((0, -121, 10), (84, 6, 7), 2), M['VERM'])
    # número 28 (placa) e farol redondo
    P3(caixa((0, 118.4, 56.5), (22, 1.2, 7), 1), M['PRETO'])
    for (x, w) in ((-4, 4.4), (4, 4.4)): P3(cubo((x, 117.6, 56.5), (w, 0.6, 5)), M['LUZ'])
    farois(M, P2, 120, 30, 0, 6)
    # pantógrafo (no L1 é só uma vara com um gancho)
    P2(caixa((0, 40, 61), (20, 20, 3), 1), M['PRETO'])
    P2(tubo([(-8, 40, 62), (0, 30, 80), (8, 40, 62)], 1.0, 'panto'), M['METAL'])
    P2(tubo([(-12, 30, 81), (12, 30, 81)], 1.2, 'arco'), M['METAL'])
    if n == 1: P(tubo([(0, 40, 58), (0, 36, 84), (4, 32, 88)], 1.0, 'vara'), M['MADE']); P(caixa((0, 118.4, 56.5), (30, 1.4, 9), 1, rot=(0, 6, 0)), M['CART'])
    for s in (1, -1): P3(caixa((s * 30, -122, 22), (12, 2, 6), 1), M['FAROLIN'])
    if n >= 4:   # TURBO: sino de bronze na frente e limpa-trilhos (grelha) à frente das rodas
        P(cil((24, 112, 64), 3.4, 4, v=16, r2=4.6), M['OURO'])
        for k in range(7): P(tubo([(-30 + k * 10, 124, 4), (-30 + k * 10, 120, 14)], 0.8, 'trilho'), M['METAL'])
    if L:
        # LENDA: pantógrafo duplo com faíscas, letreiro de destino a brilhar, frisos de madeira, cromados, néon
        P(tubo([(-8, -60, 62), (0, -70, 80), (8, -60, 62)], 1.0, 'panto2'), M['METAL']); P(tubo([(-12, -70, 81), (12, -70, 81)], 1.2, 'arco2'), M['METAL'])
        for (y) in (30, -70):
            for k in range(5): P(esfera((random.uniform(-10, 10), y + random.uniform(-3, 3), 83 + random.uniform(0, 5)), (1.2, 1.2, 1.2), 8, 6), M['CHAMA2'])
        P(caixa((0, 118.6, 64.5), (46, 1.2, 6), 1), M['PRETO']); P(caixa((0, 118.0, 64.5), (42, 0.6, 4), 0.5), M['LUZ'])
        for s in (1, -1): P(caixa((s * 40.8, 0, 36), (0.8, 196, 2.4), 0.4), M['MAD'])
        P(caixa((0, 124.5, 10), (86, 2, 8), 1), M['METAL'])
        for s in (1, -1): P(cil((s * 34, 118, 64), 3, 6, v=12), M['OURO'])
        estrela(M, P, (0, -118.6, 46), 6, M['OURO'], rot=(90, 0, 0))
        nitro(M, P, 46, -40, 30, 26); neon_baixo(M, P, 34, 190)
    return 'gorda'


def k_eletrico_lenda(M, P): return k_eletrico(M, P, True)


# ================================================================== ATLÂNTICO NORTE
def k_treno(M, P, L=False):
    """TRENÓ A JATO: trenó da Lapónia de madeira vermelha com a frente enrolada, patins de metal compridos, o saco de
    prendas e um motor a jato atrás."""
    n, P2, P3, P4 = niveis(P, L)
    pele, D = M['CORPO'], M['DET']
    _cabine(M, P, -30)
    est = [(80, 30, 14, 30), (40, 40, 12, 32), (-20, 42, 12, 34), (-70, 40, 12, 40), (-96, 34, 14, 44)]
    c = loft([(y, _secao_redonda(w, z0, zt)) for (y, w, z0, zt) in est], 'treno')
    boole(c, caixa((0, -24, 46), (62, 90, 36), 8), 'DIFFERENCE')
    bevel(c, 1.0, 2, 40); P(c, pele, 35)
    # frente enrolada (voluta) e friso dourado
    P(tubo([(0, 80, 30), (0, 108, 36), (0, 120, 54), (0, 108, 66), (0, 98, 56), (0, 104, 48)], 5, 'voluta'), pele)
    for s in (1, -1): P(tubo([(s * 30, 82, 30), (s * 41, 30, 33), (s * 42, -40, 36), (s * 35, -96, 45)], 1.2, 'friso'), D)
    # patins compridos (curvam para cima à frente)
    for s in (1, -1):
        P(tubo([(s * 46, -110, 4), (s * 46, 70, 4), (s * 46, 108, 12), (s * 46, 118, 28), (s * 46, 108, 34)], 1.8, 'patim'), M['METAL'])
        for y in (-60, 0, 60): P(tubo([(s * 46, y, 5), (s * 36, y, 15)], 1.2, 'apoio'), M['METAL'])
    # saco das prendas (atrás) com laço
    P2(esfera((0, -96, 56), (20, 16, 18), 24, 12), M['CART']); P2(cil((0, -96, 74), 5, 6, v=12), M['VERM'])
    for (x, y, z, m) in ((-14, -82, 48, M['AZUL']), (14, -84, 46, M['ALF'])): P3(caixa((x, y, z), (12, 12, 12), 2), m)
    if n == 1:   # SUCATA: em vez do jato, uma ventoinha velha numa grade e uma caixa de cartão com prendas
        P(cil((0, -112, 36), 12, 4, rot=(90, 0, 0), v=24), M['FERR'])
        for k in range(3): P(caixa((0, -115, 36), (22, 1, 5), 1, rot=(0, k * 60, 0)), M['MAD'])
        P(caixa((0, -90, 50), (26, 18, 16), 2), M['CART'])
    else:   # jato atrás
        P(cil((0, -124, 30), 9, 24, rot=(90, 0, 0), v=28), M['METAL']); P(cil((0, -137, 30), 7, 2, rot=(90, 0, 0), v=28), M['PRETO'])
        chama(M, P4, (0, -140, 30), 14, 5)
    farois(M, P3, 96, 26, 18, 4)
    if n >= 4:   # TURBO: guizos dourados pendurados na voluta
        for k in range(5): P(esfera((-12 + k * 6, 106, 56 - abs(k - 2) * 2), (2.2, 2.2, 2.2), 12, 8), M['OURO'])
    if L:
        # LENDA: dois jatos, armação de rena no nariz, patins de ouro, flocos de neve, grinalda de luzes, néon azul-gelo
        for s in (1, -1):
            P(cil((s * 22, -120, 26), 6.5, 20, rot=(90, 0, 0), v=24), M['METAL']); chama(M, P, (s * 22, -132, 26), 10, 3.6)
            P(tubo([(s * 4, 112, 64), (s * 12, 116, 78), (s * 20, 114, 86)], 1.2, 'haste'), M['MADE']); P(tubo([(s * 12, 116, 78), (s * 16, 124, 84)], 1.0, 'haste2'), M['MADE'])
            P(tubo([(s * 46, -110, 4), (s * 46, 70, 4), (s * 46, 108, 12), (s * 46, 118, 28)], 2.0, 'patimOuro'), M['OURO'])
        for k in range(9):
            a = k / 8.0
            P(esfera((-36 + a * 72, 38 - abs(a - 0.5) * 6, 36), (1.6, 1.6, 1.6), 8, 6), M['LUZ'] if k % 2 else M['FAROLIN'])
        for (x, z) in ((-20, 26), (20, 28)): estrela(M, P, (x, 44, z), 6, M['BRANCO'], rot=(90, 0, 90))
        nitro(M, P, 46, -30, 26, 26); neon_baixo(M, P, 30, 170)
    return 'gorda'


def k_treno_lenda(M, P): return k_treno(M, P, True)


def k_vulcao(M, P, L=False):
    """KART VULCÃO: carroçaria de rocha vulcânica dos Açores com fendas de lava a brilhar e um pequeno vulcão a fumegar
    atrás do banco."""
    n, P2, P3, P4 = niveis(P, L)
    pele, D = M['CORPO'], M['DET']
    _cabine(M, P)
    casco_baixo(M, P, pele, larg=58)
    random.seed(11)
    for k in range(22):   # pedras de basalto coladas ao casco
        y = random.uniform(-90, 100); s = random.choice((1, -1)); x = s * random.uniform(20, 40)
        P(esfera((x, y, random.uniform(16, 28)), (random.uniform(5, 9),) * 2 + (random.uniform(4, 7),), 10, 6), M['ESC'])
    for s in (1, -1):   # fendas de lava pelos lados
        P3(tubo([(s * 36, 90, 22), (s * 40, 50, 18), (s * 38, 20, 24), (s * 41, -20, 20), (s * 37, -60, 25)], 1.2, 'fenda'), M['LARANJA'])
    # vulcão atrás do banco: cone de rocha com cratera de lava
    P(cil((0, -86, 40), 30 if n > 1 else 22, 34 if n > 1 else 22, v=20, r2=11), M['ESC'])
    P3(cil((0, -86, 57.4), 9, 1.2, v=20), M['CHAMA'])
    if n == 1: P(cil((0, -86, 52), 6, 8, v=12), M['FERR'])   # SUCATA: uma lata ferrugenta a fazer de cratera
    if n == 2: P(cil((0, -86, 57.4), 9, 1.2, v=20), M['LARANJA'])
    for k in range(5):
        a = k * 1.25; P3(tubo([(math.cos(a) * 10, -86 + math.sin(a) * 10, 56), (math.cos(a) * 22, -86 + math.sin(a) * 22, 38)], 1.6, 'lava'), M['LARANJA'])
    # nariz em ponta de rocha e faróis "olhos de lava"
    P(esfera((0, 104, 22), (24, 18, 12), 16, 8), M['ESC'])
    for s in (1, -1): P3(esfera((s * 16, 112, 24), (5, 2.6, 3.2), 16, 8), M['CHAMA2'])
    escapes_tras(M, P2, -112, 18, 16, 3.4, M['ESC'])
    if n >= 4:   # TURBO: coluna de fumo a sair da cratera e pedra-pomes nos para-choques
        for k in range(4): P(esfera((k * 2, -86 - k, 64 + k * 7), (5 + k * 1.6,) * 3, 12, 8), M['CHAPA'])
        P(caixa((0, 112, 10), (56, 8, 6), 3), M['ESC'])
    if L:
        # LENDA: cratera maior com repuxo de lava, colunas de basalto, rios de magma, chamas nos escapes, néon laranja
        P(cil((0, -88, 50), 34, 46, v=8, r2=13), M['ESC'])
        for k in range(10):
            P(esfera((random.uniform(-6, 6), -88 + random.uniform(-6, 6), 76 + k * 3), (2.4, 2.4, 2.4), 8, 6), M['CHAMA'] if k % 2 else M['CHAMA2'])
        for (x, y, h) in ((-30, 30, 22), (30, 30, 26), (-34, -20, 18), (34, -26, 24), (0, 86, 16)):
            P(cil((x, y, 24 + h / 2), 4.5, h, v=6), M['PRETO'])
        for s in (1, -1): P(tubo([(s * 14, -74, 54), (s * 30, -60, 32), (s * 40, -30, 22)], 2.2, 'rio'), M['CHAMA'])
        for s in (1, -1): chama(M, P, (s * 16, -120, 18), 10, 3)
        nitro(M, P, 46, -10, 26, 28); neon_baixo(M, P, 30, 170)
    return 'gorda'


def k_vulcao_lenda(M, P): return k_vulcao(M, P, True)


# ================================================================== BRASIL
def k_fusca(M, P, L=False):
    """FUSCA DE CARNAVAL: carocha redondinha cor-de-rosa com bolinhas, para-lamas redondos, motor atrás com grelhas e
    um penacho de plumas de carnaval."""
    n, P2, P3, P4 = niveis(P, L)
    pele, D = M['CORPO'], M['DET']
    _cabine(M, P, -32, 21, 10, 50)
    c = esfera((0, 0, 24), (44, 120, 26), 40, 20)
    boole(c, cubo((0, 0, -20), (200, 300, 60)), 'DIFFERENCE')
    boole(c, caixa((0, -20, 48), (56, 96, 40), 10), 'DIFFERENCE')
    arcos(c, 3.5, 40); P(c, pele, 40)
    for s in (1, -1):   # para-lamas redondos por cima das rodas
        P(esfera((s * 40, 58.6, 24), (12, 22, 14), 24, 12), pele); P(esfera((s * 40, -68.1, 26), (13, 24, 15), 24, 12), pele)
    random.seed(5)
    for k in range(26):   # bolinhas de carnaval
        y = random.uniform(-80, 100); s = random.choice((1, -1))
        P3(esfera((s * random.uniform(24, 40), y, random.uniform(28, 40)), (2.6, 2.6, 2.6), 10, 6), D)
    # grelhas do motor atrás e para-choques cromados
    for k in range(5): P2(caixa((0, -112 + k * 0.4, 30 - k * 3.2), (34, 1.2, 1.2), 0.4), M['PRETO'])
    for y in (118, -120): P2(tubo([(-36, y, 12), (0, y + (4 if y > 0 else -4), 12), (36, y, 12)], 1.8, 'pc'), M['METAL'])
    farois(M, P, 104, 30, 30, 6)
    # penacho de plumas atrás do banco
    for k in (range(7) if n >= 3 else (range(2, 5) if n == 2 else ())):
        a = (k - 3) * 14
        cor = (M['ROSA'], M['MOST'], M['AZUL'], M['ALF'])[k % 4]
        P(esfera((math.sin(math.radians(a)) * 20, -80, 60 + math.cos(math.radians(a)) * 14), (3.6, 2, 13), 12, 8, rot=(0, a, 0)), cor)
    if n == 1:   # SUCATA: um chapéu de palha no tejadilho e uma serpentina de papel
        P(cil((0, -60, 52), 12, 1.4, v=24), M['PALHA']); P(cil((0, -60, 56), 6.5, 7, v=24), M['PALHA'])
        P(tubo([(-30, 40, 34), (-20, 0, 46), (-28, -40, 38)], 0.8, 'serp'), M['ROSA'])
    if n >= 4:   # TURBO: pandeiro e tamborim no tejadilho de trás + máscara de carnaval no capô
        P(cil((0, -64, 52), 9, 3, v=24), M['BRANCO']); P(toro((0, -64, 52), 9.2, 1, seg=24, mseg=6), M['OURO'])
        for s in (1, -1): P(esfera((s * 7, 86, 41), (6, 3, 3.4), 16, 8, rot=(0, s * 12, 0)), M['ROSA'])
    if L:
        # LENDA: leque gigante de plumas (como os destaques do sambódromo), tambores de samba, serpentinas, ouro, néon rosa
        for k in range(13):
            a = (k - 6) * 13
            cor = (M['ROSA'], M['MOST'], M['AZUL'], M['ALF'], M['BRANCO'])[k % 5]
            P(esfera((math.sin(math.radians(a)) * 40, -96, 64 + math.cos(math.radians(a)) * 30), (5, 2.4, 24), 12, 8, rot=(0, a, 0)), cor)
        P(esfera((0, -94, 66), (8, 4, 8), 16, 8), M['OURO'])
        for s in (1, -1):
            P(cil((s * 22, 60, 38), 8, 12, v=24), M['BRANCO']); P(toro((s * 22, 60, 44), 8.2, 1, seg=24, mseg=6), M['OURO'])
        for k in range(6):
            P(tubo([(-30 + k * 12, 20, 36), (-26 + k * 12, -10, 48), (-30 + k * 12, -40, 40)], 0.7, 'serp'), (M['ROSA'], M['MOST'], M['AZUL'])[k % 3])
        estrela(M, P, (0, 118.5, 30), 7, M['OURO'], rot=(90, 0, 0))
        nitro(M, P, 44, -20, 28, 26); neon_baixo(M, P, 30, 170)
    return 'gorda'


def k_fusca_lenda(M, P): return k_fusca(M, P, True)


def k_kombi(M, P, L=False):
    """KOMBI DA PRAIA: a carrinha pão-de-forma de duas cores com a frente em V, janelas, pneu de reserva à frente e uma
    prancha de surf no tejadilho."""
    n, P2, P3, P4 = niveis(P, L)
    pele, D = M['CORPO'], M['DET']
    _cabine(M, P, -30, 21, 18, 52)
    c = caixa((0, 0, 33), (82, 222, 42), 14, seg=5)
    boole(c, caixa((0, -20, 58), (62, 110, 50), 10), 'DIFFERENCE')
    arcos(c, 4, 46); P(c, pele, 35)
    cima = caixa((0, 0, 48), (84, 224, 14), 7); boole(cima, caixa((0, -20, 58), (62, 110, 50), 10), 'DIFFERENCE'); P(cima, D)   # metade de cima branca
    for s in (1, -1):   # o V da frente
        P(tubo([(0, 112, 16), (s * 36, 111.5, 34)], 1.6, 'v'), D)
        for y in (78, -80): P(caixa((s * 42.2, y, 48), (1.2, 26, 10), 1.4), M['VIDRO'])
    P(caixa((0, 111.6, 48), (66, 1.2, 10), 2), M['VIDRO'])
    P3(cil((0, 113, 26), 12, 6, rot=(90, 0, 0), v=28), M['PNEU']); P3(cil((0, 116, 26), 7, 1, rot=(90, 0, 0), v=28), D)   # pneu de reserva
    estrela(M, P3, (0, 116.8, 26), 4, M['METAL'], rot=(90, 0, 0))
    farois(M, P2, 111, 28, 30, 5)
    for y in (114, -114): P(caixa((0, y, 10), (86, 5, 6), 2), M['METAL'])
    # tejadilho com grade e prancha de surf (no L1, uma geleira e um balde de praia)
    for s in (1, -1): P2(tubo([(s * 30, 84, 57), (s * 30, 40, 57)], 1, 'grade'), M['PRETO'])
    P2(esfera((0, 62, 58), (12, 46, 2.2), 24, 8), M['BRANCO']); P3(esfera((0, 62, 59.6), (3, 42, 0.6), 12, 6), M['ROSA'])
    if n == 1:
        P(caixa((0, 70, 62), (26, 18, 16), 3), M['AZUL']); P(cil((14, 40, 60), 6, 10, v=16, r2=7), M['VERM'])
    escapes_tras(M, P4, -114, 16, 20, 3, M['METAL'])
    if n >= 4:   # TURBO: barra de faróis no tejadilho e espelhos redondos com flores
        P(caixa((0, 86, 58), (52, 4, 4), 1), M['PRETO'])
        for x in (-18, -6, 6, 18): P(cil((x, 88, 58), 3.4, 2, rot=(90, 0, 0), v=16), M['LUZ'])
        for s in (1, -1): P(cil((s * 46, 98, 50), 4, 1.4, rot=(0, 90, 0), v=16), M['METAL']); P(esfera((s * 46.8, 98, 50), (0.8, 2.4, 2.4), 10, 6), M['ROSA'])
    if L:
        # LENDA: duas pranchas, chapéu de sol aberto, geleira, flores havaianas pintadas, coqueiro de plástico, néon
        P(esfera((0, -96, 60), (10, 18, 2), 24, 8, rot=(0, 0, 90)), M['MOST']); P(esfera((0, -96, 61.4), (2.6, 16, 0.6), 12, 6, rot=(0, 0, 90)), M['AZUL'])
        P(cil((-26, -40, 84), 1.0, 50, v=8), M['BRANCO'])
        for k in range(8):
            a = k * math.pi / 4
            P(cil((-26 + math.cos(a) * 12, -40 + math.sin(a) * 12, 106), 13, 1.2, v=3, rot=(0, 0, math.degrees(a))), M['ROSA'] if k % 2 else M['BRANCO'])
        P(caixa((-24, -92, 62), (20, 14, 14), 3), M['AZUL']); P(caixa((-24, -92, 69.6), (21, 15, 2), 1), M['BRANCO'])
        random.seed(3)
        for k in range(10):
            s = random.choice((1, -1)); y = random.uniform(-90, 90)
            for j in range(5):
                a = j * 1.256
                P(esfera((s * 42, y + math.cos(a) * 3.2, 38 + math.sin(a) * 3.2), (0.8, 2.2, 2.2), 8, 6), M['ROSA'] if k % 2 else M['MOST'])
        nitro(M, P, 46, -40, 30, 26); neon_baixo(M, P, 34, 190)
    return 'gorda'


def k_kombi_lenda(M, P): return k_kombi(M, P, True)


# ================================================================== FAROESTE
def k_diligencia(M, P, L=False):
    """DILIGÊNCIA DO XERIFE: a carruagem do Faroeste — caixa de madeira com o tejadilho curvo, estrela de xerife nas
    portas, lanternas, malas em cima e o banco do cocheiro à frente."""
    n, P2, P3, P4 = niveis(P, L)
    pele, D = M['CORPO'], M['DET']
    _cabine(M, P, -26, 22, 20, 54)
    cx = caixa((0, -20, 40), (70, 150, 52), 6, seg=3)
    boole(cx, caixa((0, -20, 60), (54, 96, 50), 6), 'DIFFERENCE')      # aberta para o piloto
    arcos(cx, 4, 46); P(cx, pele, 35)
    for s in (1, -1):
        for y in (-80, -50, 10, 40): P2(caixa((s * 35.6, y, 40), (1.2, 2, 50), 0.4), M['MADE'])   # ripas
        estrela(M, P3, (s * 36.4, -20, 42), 8, M['OURO'], rot=(90, 0, 90 * s))
        P4(cil((s * 40, 52, 56), 3.4, 10, v=8), M['PRETO']); P4(esfera((s * 40, 52, 56), (2.6, 2.6, 3.4), 12, 8), M['LUZ'])   # lanternas
    # tejadilho curvo atrás e malas
    P2(caixa((0, -68, 68), (74, 60, 7), 3.4), M['MADE']); P2(caixa((0, -68, 72.5), (64, 52, 3), 1.4), M['MADE'])   # tejadilho
    for s in (1, -1): P2(tubo([(s * 30, -96, 66), (s * 33, -96, 40)], 1.2, 'pilar'), M['MADE'])
    P3(caixa((-10, -66, 74), (24, 16, 10), 2), M['CARNE']); P3(caixa((12, -70, 72), (18, 14, 8), 2), M['PALHA'])
    if n == 1:   # SUCATA: lona remendada em arcos em vez do tejadilho e um fardo de palha
        for y in (-90, -66, -42): P(tubo([(-34, y, 64), (0, y, 80), (34, y, 64)], 1, 'arco'), M['MADE'])
        P(caixa((0, -66, 60), (20, 30, 14), 3), M['PALHA'])
    if n >= 4:   # TURBO: suporte com duas espingardas de madeira e ferraduras da sorte nos lados
        P(tubo([(-26, -96, 58), (26, -96, 70)], 1.2, 'espingarda'), M['MADE']); P(tubo([(-26, -98, 70), (26, -98, 58)], 1.2, 'espingarda2'), M['MADE'])
        for s in (1, -1): P(toro((s * 36.4, 30, 50), 5, 1, rot=(0, 90, 0), seg=20, mseg=6), M['METAL'])
    # banco do cocheiro / frente com estribo
    P(caixa((0, 72, 24), (66, 70, 16), 4), pele)
    P(caixa((0, 104, 16), (70, 12, 8), 2), M['MADE'])
    P(tubo([(-30, 108, 22), (0, 114, 26), (30, 108, 22)], 1.2, 'varal'), M['METAL'])
    farois(M, P3, 108, 28, 26, 4)
    escapes_tras(M, P2, -100, 18, 16, 3, M['METAL'])
    if L:
        # LENDA: banhada a ouro, cornos de touro na frente, escapes-revólver, cartaz de PROCURADO, laço enrolado, néon
        for s in (1, -1):
            P(tubo([(s * 10, 110, 30), (s * 26, 118, 34), (s * 38, 116, 46)], 2.4, 'corno'), M['BRANCO'])
            P(cil((s * 18, -104, 22), 3, 22, rot=(90, 0, 0), v=8), M['PRETO']); P(cil((s * 18, -108, 22), 5, 10, rot=(90, 0, 0), v=8), M['MADE'])   # tambor
            P(caixa((s * 35.8, -20, 64), (1.4, 152, 2), 0.4), M['OURO']); P(caixa((s * 35.8, -20, 15), (1.4, 152, 2), 0.4), M['OURO'])
        P(esfera((0, 112, 30), (10, 8, 8), 16, 8), M['BRANCO'])   # caveira de boi
        for s in (1, -1): P(esfera((s * 4, 117, 32), (1.8, 1, 1.8), 8, 6), M['PRETO'])
        P(caixa((0, -94.6, 50), (22, 1, 26), 0.5), M['CART'])
        P(toro((-30, 20, 60), 8, 1.4, seg=24, mseg=6), M['CORDA'])
        nitro(M, P, 44, -20, 28, 26); neon_baixo(M, P, 30, 170)
    return 'gorda'


def k_diligencia_lenda(M, P): return k_diligencia(M, P, True)


def k_trex(M, P, L=False):
    """ESQUELETO T-REX: kart de ossos — crânio de T-Rex como nariz (maxilar e dentes), costelas a fazer de carroçaria,
    coluna e cauda a sair para trás."""
    n, P2, P3, P4 = niveis(P, L)
    pele, D = M['CORPO'], M['DET']
    _cabine(M, P)
    chassis_preto(M, P, 200)
    osso = pele
    # coluna vertebral (do crânio à ponta da cauda)
    pts = [(0, 80, 30), (0, 30, 28), (0, -20, 22), (0, -80, 34), (0, -120, 38), (0, -150, 34)]
    for k in range(13):
        a = k / 12.0; i = min(int(a * (len(pts) - 1)), len(pts) - 2); f = a * (len(pts) - 1) - i
        p_ = Vector(pts[i]).lerp(Vector(pts[i + 1]), f)
        if -60 < p_.y < 10: continue   # sítio do piloto
        P(esfera(tuple(p_), (5, 4, 4), 12, 8), osso)
        P(cil((p_.x, p_.y, p_.z + 6), 1.6, 8, v=6), osso)
    # costelas (arcos dos dois lados)
    for y in ((54, 40, 26, -66, -80) if n >= 2 else (40, -72)):
        for s in (1, -1): P(tubo([(s * 4, y, 30), (s * 30, y, 30), (s * 40, y - 4, 18), (s * 34, y - 6, 9)], 1.8, 'costela'), osso)
    # crânio: caixa craniana, focinho, maxilar aberto, dentes, órbitas
    cr = esfera((0, 96, 34), (22, 30, 18), 24, 12); P(cr, osso, 40)
    P(esfera((0, 118, 30), (16, 18, 11), 20, 10), osso)
    P(caixa((0, 108, 15), (28, 40, 5), 3, rot=(14, 0, 0)), osso)        # maxilar de baixo
    for s in (1, -1):
        P(esfera((s * 12, 98, 42), (5.6, 5.6, 5.6), 16, 8), M['PRETO'])   # órbitas
        for k in range(5): P3(cil((s * 13, 108 + k * 4.4, 20), 1.4, 6, v=6, r2=0.2, rot=(180, 0, 0)), M['BRANCO'])
    # garras à frente e cauda
    for s in (1, -1): P(tubo([(s * 22, 76, 20), (s * 28, 90, 14), (s * 30, 96, 8)], 1.4, 'garra'), osso)
    P2(cil((0, -150, 34), 4, 18, rot=(90, 0, 0), v=8, r2=0.6), osso)
    escapes_tras(M, P3, -108, 16, 14, 3, M['METAL'])
    if n == 1:   # SUCATA: ossos de cartão atados com corda e uma pá de escavação
        P(tubo([(30, -20, 30), (36, -60, 46)], 1.4, 'pa'), M['MADE']); P(caixa((37, -64, 48), (8, 2, 10), 1, rot=(20, 0, 0)), M['FERR'])
    if n >= 4:   # TURBO: fémur gigante como asa atrás e placas nas costas
        P(cil((0, -116, 62), 3.4, 76, rot=(0, 90, 0), v=12), osso)
        for s in (1, -1): P(esfera((s * 40, -116, 62), (6, 5, 7), 12, 8), osso); P(tubo([(s * 14, -104, 36), (s * 14, -114, 60)], 1.4, 'apoio'), M['PRETO'])
        for k in range(4): P(cil((0, -84 - k * 12, 44), 1.6, 9, v=4, r2=0.3), D)
    if L:
        # LENDA: crânio maior com olhos verdes a brilhar, bocado de âmbar no peito, base de rocha fóssil, espinhos, néon
        P(esfera((0, 100, 36), (26, 34, 21), 24, 12), osso)
        for s in (1, -1): P(esfera((s * 13, 101, 44), (3.6, 3.6, 3.6), 12, 8), M['OLHO_AM'])
        P(esfera((0, 60, 30), (8, 6, 9), 16, 8), M['MOST'])
        for (x, y) in ((-34, 30), (34, -10), (-30, -90), (30, -96)): P(esfera((x, y, 14), (12, 14, 8), 10, 6), M['ESC'])
        for k in range(6): P(cil((0, -86 - k * 10, 46 - k * 1.5), 2.6, 12, v=4, r2=0.3), D)
        nitro(M, P, 44, -20, 24, 26); neon_baixo(M, P, 30, 170)
    return 'gorda'


def k_trex_lenda(M, P): return k_trex(M, P, True)


# ================================================================== RIVIERA DO FUTURO
def k_formula(M, P, L=False):
    """FÓRMULA RIVIERA: monolugar de Fórmula — bico fino e comprido, asa da frente larga, pontões laterais, entrada de ar
    por cima do piloto e asa de trás alta."""
    n, P2, P3, P4 = niveis(P, L)
    pele, D = M['CORPO'], M['DET']
    _cabine(M, P, -34, 20, 12, 46)
    chassis_preto(M, P, 190)
    est = [(128, 6, 10, 14), (90, 14, 9, 24), (40, 22, 8, 30), (-10, 24, 8, 32), (-70, 22, 8, 34), (-108, 12, 10, 28)]
    c = loft([(y, _secao_redonda(w, z0, zt)) for (y, w, z0, zt) in est], 'monocoque')
    boole(c, caixa((0, -22, 42), (34, 70, 30), 8), 'DIFFERENCE')
    bevel(c, 1.0, 2, 40); P(c, pele, 35)
    for s in (1, -1):   # pontões
        P(caixa((s * 32, -20, 20), (18, 80, 18), 7), pele); P2(caixa((s * 32, 20, 22), (14, 4, 12), 2), M['PRETO'])
    # asa da frente com placas
    P(caixa((0, 128, 8), (96, 18, 2.2), 1, rot=(-4, 0, 0)), D); P3(caixa((0, 122, 13), (90, 10, 1.8), 0.8, rot=(-10, 0, 0)), pele)
    for s in (1, -1): P4(caixa((s * 48, 126, 12), (2, 22, 12), 0.6), D)
    # entrada de ar e asa de trás (no L1 uma tábua em dois paus; no L2 uma asa baixa)
    P2(caixa((0, -62, 56), (16, 24, 16), 5), pele); P2(caixa((0, -50, 58), (12, 1.2, 10), 2), M['PRETO'])
    if n >= 3: asa_alta(M, P, -112, 66, 86, D, M['PRETO'], pele)
    elif n == 2: asa_alta(M, P, -108, 48, 70, D, M['PRETO'])
    else:
        P(caixa((0, -104, 44), (70, 14, 2), 0.6, rot=(-6, 0, 3)), M['MAD'])
        for s in (1, -1): P(tubo([(s * 14, -96, 26), (s * 14, -104, 43)], 1.2, 'pau'), M['MADE'])
    P3(cil((0, -112, 22), 4, 4, rot=(90, 0, 0), v=12), M['FAROLIN'])
    escapes_tras(M, P2, -116, 26, 0.01, 3, M['METAL'])
    if n >= 4:   # TURBO: número de corrida nos pontões, câmara on-board e espelhos
        for s in (1, -1): P(cil((s * 41.2, -20, 22), 7, 0.8, rot=(0, 90, 0), v=24), M['BRANCO']); P(caixa((s * 22, 10, 40), (6, 3, 3), 1), D)
        P(caixa((0, -50, 66), (4, 6, 4), 1), M['PRETO'])
    if L:
        # LENDA: halo de proteção, asa dupla (DRS), barbatana de tubarão, riscas LED, número, jantes de ouro, néon
        P(tubo([(-20, -26, 46), (-14, 0, 58), (0, 8, 62), (14, 0, 58), (20, -26, 46)], 2.2, 'halo'), M['CARB'])
        P(cil((0, 6, 50), 1.8, 14, v=8), M['CARB'])
        P(caixa((0, -112, 80), (86, 14, 2), 0.8, rot=(-14, 0, 0)), pele)
        P(caixa((0, -90, 58), (1.6, 46, 22), 0.6), D)
        for s in (1, -1): P(caixa((s * 22, 30, 31), (1.2, 120, 1.0), 0.3), M['NEON'])
        P(cil((0, 60, 31.5), 9, 1, v=32), M['BRANCO'])
        estrela(M, P, (0, 60, 32.2), 6, M['OURO'])
        nitro(M, P, 44, -40, 24, 24); neon_baixo(M, P, 30, 170)
    return 'gorda'


def k_formula_lenda(M, P): return k_formula(M, P, True)


def k_nave(M, P, L=False):
    """NAVE HOVER: nave de corrida da Galactic War — casco liso em disco alongado, cúpula, barbatanas, propulsores azuis
    atrás e linhas de energia."""
    n, P2, P3, P4 = niveis(P, L)
    pele, D = M['CORPO'], M['DET']
    _cabine(M, P)
    chassis_preto(M, P, 180)
    c = esfera((0, 4, 24), (52, 122, 16), 40, 20)
    boole(c, caixa((0, -24, 40), (52, 96, 40), 10), 'DIFFERENCE')
    arcos(c, 3.5, 44); P(c, pele, 40)
    for s in (1, -1):
        P(tubo([(s * 30, 100, 26), (s * 48, 30, 26), (s * 50, -30, 26), (s * 40, -100, 26)], 1.6, 'aro'), D)
        P3(caixa((s * 34, -96, 44), (2.4, 34, 30), 4, rot=(0, s * 10, 0)), pele)   # barbatanas
        P(cil((s * 22, -116, 26), 8, 20, rot=(90, 0, 0), v=24), M['METAL']); P(cil((s * 22, -127, 26), 6.5, 2, rot=(90, 0, 0), v=24), M['NEON'])
    P2(esfera((0, 60, 32), (22, 34, 12), 24, 12), M['VIDRO'])   # cúpula da frente
    for k in range(5): P(caixa((0, 90 - k * 10, 38 - k * 0.6), (30 - k * 4, 1.2, 1.0), 0.3), M['NEON'])
    farois(M, P3, 120, 22, 20, 4)
    if n == 1:   # SUCATA: tampa de panela a fazer de cúpula e uma antena de cabide
        P(cil((0, 60, 34), 18, 2, v=24), M['FERR']); P(cil((0, 60, 37), 3, 3, v=12), M['PRETO'])
        P(tubo([(14, -60, 40), (18, -70, 70), (24, -66, 74)], 0.8, 'cabide'), M['FERR'])
    if n >= 4:   # TURBO: antena de radar e luzes de posição nas barbatanas
        P(cil((-16, -40, 50), 0.8, 26, v=8), M['METAL']); P(esfera((-16, -40, 63), (2, 2, 2), 10, 6), M['FAROLIN'])
        for s in (1, -1): P(esfera((s * 37, -110, 58), (2, 2, 2), 10, 6), M['LUZ'])
    if L:
        # LENDA: anel de energia à volta, esferas de energia, barbatana dupla central, mais propulsores, néon
        P(toro((0, -20, 30), 58, 2.6, rot=(0, 0, 0), seg=64, mseg=10), M['NEON'])
        for s in (1, -1):
            P(esfera((s * 58, -20, 30), (5, 5, 5), 16, 8), M['LUZ'])
            P(caixa((s * 10, -100, 58), (2, 30, 34), 4, rot=(0, s * -8, 0)), D)
            P(cil((s * 38, -112, 20), 5, 16, rot=(90, 0, 0), v=20), M['METAL']); P(cil((s * 38, -121, 20), 4, 2, rot=(90, 0, 0), v=20), M['NEON'])
        P(esfera((0, 20, 50), (6, 6, 6), 16, 8), M['NEON'])
        nitro(M, P, 46, -10, 28, 26); neon_baixo(M, P, 34, 180)
    return 'gorda'


def k_nave_lenda(M, P): return k_nave(M, P, True)


# ================================================================== REINO DO ESPECTRO
def k_funebre(M, P, L=False):
    """CARRO FÚNEBRE: carro preto comprido e baixo, cromados, janelas com cortinas roxas, um caixão atrás e velas."""
    n, P2, P3, P4 = niveis(P, L)
    pele, D = M['CORPO'], M['DET']
    _cabine(M, P, -10, 21, 30, 52)
    est = [(128, 30, 10, 22), (100, 42, 8, 30), (40, 44, 8, 32), (-20, 44, 8, 34), (-100, 44, 8, 50), (-126, 38, 10, 48)]
    c = loft([(y, _L09.secao_quadrada(w, z0, zt, 6)) for (y, w, z0, zt) in est], 'funebre')
    boole(c, caixa((0, 2, 44), (60, 80, 34), 8), 'DIFFERENCE')
    arcos(c, 4, 46); bevel(c, 1.0, 2, 40); P(c, pele, 35)
    for s in (1, -1):
        P(caixa((s * 44.6, -74, 38), (1.2, 70, 16), 3), M['VIDRO'])
        P(caixa((s * 44.8, -74, 38), (0.6, 66, 12), 2), D)   # cortinas (cor de detalhe)
        P(tubo([(s * 42, -40, 46), (s * 46, -74, 52), (s * 44, -112, 46)], 1.8, 'barra'), M['METAL'])   # barras de carruagem
        P(caixa((s * 44.5, 0, 22), (0.8, 220, 1.6), 0.3), M['METAL'])
    # caixão atrás (por cima)
    cx = cil((0, -76, 56), 16, 60, rot=(90, 0, 0), v=6); cx.scale = (1, 1, 0.55); aplicar(cx); P2(cx, M['MADE'], 25)
    P3(caixa((0, -76, 62), (6, 40, 1), 0.3), M['OURO']); P3(caixa((0, -64, 62), (18, 6, 1), 0.3), M['OURO'])
    if n == 1: P(caixa((0, -76, 58), (28, 52, 12), 2, rot=(0, 0, 4)), M['CART'])   # SUCATA: uma caixa de cartão em vez do caixão
    if n >= 4:   # TURBO: coroa de flores na grelha e dois candeeiros de cemitério atrás
        P(toro((0, 131, 26), 9, 2.4, rot=(90, 0, 0), seg=24, mseg=8), M['ALF'])
        for k in range(6): a = k * 1.047; P(esfera((math.cos(a) * 9, 132.5, 26 + math.sin(a) * 9), (2, 1.4, 2), 8, 6), D)
        for s in (1, -1): P(cil((s * 36, -124, 50), 2.4, 8, v=6), M['PRETO']); P(esfera((s * 36, -124, 50), (1.8, 1.8, 2.6), 8, 6), M['LUZ'])
    # frente: grelha cromada e faróis
    for k in range(6): P2(caixa((-12.5 + k * 5, 128, 18), (1.2, 1.6, 12), 0.4), M['METAL'])
    farois(M, P3, 124, 24, 30, 5)
    for y in (132, -130): P(caixa((0, y, 10), (90, 4, 6), 2), M['METAL'])
    escapes_tras(M, P, -130, 14, 22, 3, M['METAL'])
    if L:
        # LENDA: chamas-fantasma roxas, caveira no capô, correntes, teias na grelha, caixão aberto a brilhar, velas, néon
        P(esfera((0, 112, 34), (6, 7, 6), 16, 8), M['BRANCO'])
        for s in (1, -1): P(esfera((s * 2.4, 117, 35), (1.6, 1, 1.8), 8, 6), M['NEON'])
        P(caixa((0, -76, 66), (20, 54, 1), 0.3), M['NEON'])
        for k in range(4):
            x = -30 + k * 20; P(cil((x, -112, 60), 1.6, 10, v=8), M['BRANCO']); P(esfera((x, -112, 66.5), (1.4, 1.4, 2.6), 8, 6), M['CHAMA2'])
        for s in (1, -1):
            for k in range(8): P(toro((s * 46, 40 - k * 6, 30 - abs(k - 3.5) * 1.6), 2.2, 0.6, rot=(0, 90 if k % 2 else 0, 0), seg=10, mseg=4), M['METAL'])
            for k in range(3): P(esfera((s * 46, -20 - k * 30, 50), (1.6, 6, 9), 10, 6), M['NEON'])
        P(tubo([(-14, 129, 12), (0, 130, 20), (14, 129, 12)], 0.4, 'teia'), M['BRANCO'])
        nitro(M, P, 46, -20, 30, 26); neon_baixo(M, P, 34, 200)
    return 'gorda'


def k_funebre_lenda(M, P): return k_funebre(M, P, True)


BASES = dict(colegio=k_colegio, rabelo=k_rabelo, eletrico=k_eletrico, treno=k_treno, vulcao=k_vulcao, fusca=k_fusca,
             kombi=k_kombi, diligencia=k_diligencia, trex=k_trex, formula=k_formula, nave=k_nave, funebre=k_funebre)
LENDAS21 = dict(colegio=k_colegio_lenda, rabelo=k_rabelo_lenda, eletrico=k_eletrico_lenda, treno=k_treno_lenda,
                vulcao=k_vulcao_lenda, fusca=k_fusca_lenda, kombi=k_kombi_lenda, diligencia=k_diligencia_lenda,
                trex=k_trex_lenda, formula=k_formula_lenda, nave=k_nave_lenda, funebre=k_funebre_lenda)
PINTURAS21 = dict(colegio=('2b2f8f', 'ffc93c', '12164a', 'ffc93c', '40e0ff'), rabelo=('8a4a24', 'f2e6c8', '3a2010', 'd8b070', 'ffb040'),
                  eletrico=('f2c21f', 'c8102e', '3a2a10', 'd8dde5', 'ffe080'), treno=('d81e2e', 'f4f6f8', '4a0a10', 'd8dde5', '8fe8ff'),
                  vulcao=('3a3a40', 'ff5a1a', '1a1a1e', '2b2e36', 'ff7a1a'), fusca=('ff4fd8', 'ffd21f', '6a1060', 'f0b93a', 'ff8af0'),
                  kombi=('2fb8a8', 'f4f0e0', '125a52', 'd8dde5', '60ffe0'), diligencia=('a8682e', 'e8c070', '4a2a10', 'd8a040', 'ffc070'),
                  trex=('e8dcc0', '5a7a3a', '3a3020', '8a7a5a', 'c8ff5a'), formula=('e02030', 'f4f6f8', '1a1a1e', 'd8dde5', 'ff4060'),
                  nave=('eef2f6', '3a8aff', '1a1c26', '2b2e36', '40c8ff'), funebre=('1a1a1e', '9a7aff', '0a0a0c', 'c9ced6', 'a080ff'))
