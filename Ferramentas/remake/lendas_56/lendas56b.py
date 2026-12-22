from lendas56 import *

@kart
def k_abobora(s):
    """carruagem-abóbora: gomos fundos, cara recortada com luz por dentro, videiras, morcegos e rodas de videira"""
    s.M['TALO'] = s.cor('talo_ab', '5d7a2a', 0, .7); s.M['FOLHA'] = s.cor('folha_ab', '3f9a35', 0, .6); s.M['GOMO'] = s.cor('gomo', 'c85a10', 0, .5); s.M['LUZAB'] = s.cor('luz_ab', 'ffc030', 0, .4, 3)
    n = 96; nv = 48; VV = []; FF = []
    for i in range(nv + 1):
        t = -math.pi / 2 + math.pi * (.03 + .94 * i / nv); st = math.sin(t); ct = max(0, math.cos(t)) ** .62
        for j in range(n):
            a = j * math.tau / n; g = 1 - .13 * (1 - abs(math.sin(a * 6)) ** .55)
            r = ct * g; VV.append((39 * r * math.cos(a), 4 + 90 * r * math.copysign(abs(math.sin(a)) ** .55, math.sin(a)), 31 + 26 * math.copysign(abs(st) ** .8, st) - 6 * math.exp(-(r / .25) ** 2) * (1 if st > 0 else 0)))
    for i in range(nv):
        for j in range(n): FF.append((i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j))
    FF += [tuple(range(n)), tuple(range(nv * n, nv * n + n))]
    c = s.corpo = s.malha(VV, FF, 'CORPO', 60, add=False)
    s.pinta(c, lambda x, y, z: 'GOMO' if abs(math.sin(math.atan2((y - 4) / 92, x / 39) * 6)) < .2 else None); s.p(c, None, 60)
    # cara
    for q in (1, -1): s.corta(c, s._cunha([(q * 5, 32), (q * 24, 34), (q * 14, 47)], 94, 14), 'LUZAB')
    s.corta(c, s._cunha([(-4, 27), (4, 27), (0, 33)], 98, 12), 'LUZAB')
    boca = [(-24, 27), (-15, 21), (-11, 24), (-6, 18.5), (0, 21.5), (6, 18.5), (11, 24), (15, 21), (24, 27), (17, 13), (9, 10), (5, 13), (0, 9), (-5, 13), (-9, 10), (-17, 13)]
    s.corta(c, s._cunha([(x * 1.05, z - 1.5) for x, z in boca], 96, 14), 'LUZAB')
    s.cockpit(borda='TALO', larg=38, comp=66, y=-26); s.chassis(44)
    for q in (1, -1):
        for (y, z, R, W, x) in (RF, RT): s.tubo([(q * 20, y * .7, 20), (q * 30, y, 30), (q * (x - 8), y, z)], 2.8, 'TALO', raios=[1.2, 1, .8]); s.tubo([(q * 22, y * .8, 12), (q * (x - 8), y, z - 2)], 1.8, 'TALO', res=2)
        # videiras com gavinhas e folhas
        s.tubo([(q * 8, -76, 56), (q * 30, -56, 58), (q * 41, -20, 48), (q * 42, 24, 40), (q * 36, 60, 44), (q * 24, 74, 56)], 2, 'TALO', raios=[1.3, 1.1, 1, .9, .7, .3], res=8)
        for (x, y, z, r) in ((36, -44, 55, 0), (42, 2, 44, 60), (38, 52, 44, 130)):
            F_ = [(0, -8), (6, -10), (5, -3), (12, 0), (6, 4), (5, 10), (0, 7), (-5, 10), (-6, 4), (-12, 0), (-5, -3), (-6, -10)]; s.placa(F_, 1.2, 'FOLHA', (q * x, y, z + 2), (0, q * 48, r), .4)
            s.tubo([(q * x + q * (3 * math.cos(k * .9) + k * .5), y + 9 + 3 * math.sin(k * .9), z + k * .9) for k in range(12)], .6, 'TALO', res=2, lados=4)
        s.escape([(q * 16, -86, 14), (q * 17, -100, 15), (q * 17, -108, 17)], 4, 'LACA'); s.chama((q * 17, -112, 17.6), 3.4, 14, (84, 0, 0))
        # morcegos dos lados do piloto
        P = [(0, 5), (3, 8), (4, 4), (10, 9), (22, 6), (17, 1), (13, -3), (9, 0), (5, -5), (0, -2)]; P = P + [(-x, y) for x, y in P[::-1][1:-1]]
        s.placa(P, 1, 'LACA', (q * 34, -92, 66), (76, q * 14, q * 24), .3); s.tubo([(q * 17, -64, 44), (q * 34, -92, 65)], .8, 'LACA', res=3)
        s.farol(q * 27, s.frente(q * 27, 20).y + 3, 20, 4, 'LUZAB', 'TALO')
    s.torno([(9, 0), (6, 4), (4.6, 12), (5.4, 18), (0, 19)], 'TALO', (0, 52, s.topo(0, 52).z - 2), (-20, 12, 0), 10); s.coroa((0, -62, 58), 10, 12)
    s.tubo([(-16, -60, 50), (-15, -62, 58), (15, -62, 58), (16, -60, 50)], 2, 'TALO'); s.banco('LACA', 'NEON', cinto='CORPO'); s.volante(d='LUZAB'); s.rodas('cinco', 'TALO', 'CORPO')

def _cunha(s, pts, y, prof):
    """prisma ao longo de Y com contorno (x,z), para cortar a cara"""
    n = len(pts); VV = [(x, y - prof, z) for x, z in pts] + [(x, y + prof, z) for x, z in pts]
    return s.malha(VV, [tuple(range(n)), tuple(range(n, 2 * n))] + [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)], None, 30, 'cunha', add=False)
K._cunha = _cunha

@kart
def k_treno(s):
    """trenó de rena clássico: casco em concha com volutas, patins de ouro, rena à proa, saco e bengalas"""
    c = s.corpo = s.loft([(-96, 37, 22, 74, 3), (-86, 40, 15, 72, 3), (-58, 41, 11, 60, 3.2), (-20, 40, 10, 41, 3.4), (20, 39, 10, 37, 3.4), (54, 37, 12, 42, 3.2), (76, 33, 19, 54, 2.8), (88, 26, 32, 62, 2.4), (94, 16, 44, 64, 2.2)], nu=52, nv=70)
    s.corta(c, s.caixa((0, -6, 72), (64, 146, 100), 12, seg=5), 'VEL'); s.chassis(40, 120)
    for q in (1, -1):
        for w in (1,):
            P = []
            for y in (-92, -60, -20, 20, 54, 74, 86, 90): P.append((q * (39.5 if y < 60 else 39.5 - (y - 60) * .55), y, dict(zip((-92, -60, -20, 20, 54, 74, 86, 90), (73, 60, 41.5, 38, 43, 55, 62, 64)))[y]))
            s.tubo(P, 2.4, 'OURO', res=8)
        # patim com curva à frente e escoras torneadas
        s.tubo([(q * 40, -112, 9), (q * 40, -104, 2.6), (q * 40, -40, 2.2), (q * 40, 60, 2.2), (q * 40, 96, 5), (q * 40, 116, 18), (q * 40, 112, 36), (q * 40, 98, 38), (q * 40, 95, 29)], 2.8, 'OURO', raios=[.8, 1, 1.1, 1.1, 1.1, 1.05, .95, .8, .5], res=10)
        s.caixa((q * 40, -10, 1.2), (3, 170, 1.4), .5, 'METAL')
        for y in (-78, -34, 12, 58): s.tubo([(q * 40, y - 8, 3), (q * 37, y, 14), (q * 40, y + 8, 3)], 1.8, 'OURO', res=8); s.esf((q * 38, y, 14), 2.8, 'OURO', 12, 8)
        for k, y in enumerate((-70, -40, -10, 20, 50)):                       # azevinho e lâmpadas
            p = s.lado(q, y, 28); s.placa([(0, 0), (4, 3), (5, 7), (9, 8), (11, 12), (6, 11), (2, 9), (1, 5)], 1, 'PIMENTO', (p.x, y, 27), (90, 0, 90), .3); s.placa([(0, 0), (-4, 3), (-5, 7), (-9, 8), (-11, 12), (-6, 11), (-2, 9), (-1, 5)], 1, 'PIMENTO', (p.x, y, 27), (90, 0, 90), .3)
            for (dy, dz) in ((-1.6, 0), (1.6, 0), (0, 2.6)): s.esf((p.x + q * .8, y + dy, 27 + dz), 1.8, 'GEMA', 12, 8)
        for k in range(9): y = -84 + k * 18; p = s.lado(q, y, 16 if y > -80 else 24); s.esf((p.x + q, y, 17.5 - 1.6 * math.sin(k * 3.1)), 2, ('NEON', 'LUZ', 'OLHO_AM')[k % 3], 12, 8)
        # bengalas-foguete
        for i in range(12): a = i / 12; s.torno([(4.2, 0), (4.2, 3.4)], 'BRANCO' if i % 2 else 'VERM', (q * 31, -62 - i * 3.4, 34), (90, 0, 0), 20)
        s.torno([(4.2, 0), (6, 5), (5, 5.4), (0, 3)], 'METAL', (q * 31, -102.6, 34), (90, 0, 0), 24); s.chama((q * 31, -106, 34), 4, 16); s.esf((q * 31, -61, 34), 4.2, 'BRANCO', 20, 12)
    # rena à proa
    s.tubo([(0, 86, 52), (0, 100, 62), (0, 104, 76), (0, 108, 84)], 7, 'CARNE', raios=[1.3, 1, .85, .9], lados=9); s.esf((0, 112, 87), (7, 10, 7), 'CARNE', 24, 14, (-14, 0, 0)); s.esf((0, 121, 84), (5, 6.4, 4.8), 'CART', 20, 12); s.esf((0, 127.4, 86), 3.4, 'OLHO', 18, 12)
    for q in (1, -1):
        s.esf((q * 5.4, 114, 90), (1.8, 2.2, 2.6), 'PRETO', 12, 8); s.esf((q * 9, 105, 90), (5.4, 2, 2.8), 'CARNE', 14, 8, (0, -q * 20, 0))
        s.tubo([(q * 4, 107, 92), (q * 11, 101, 102), (q * 15, 99, 114), (q * 12, 101, 122)], 1.7, 'MADE', raios=[1.2, 1, .8, .4]); s.tubo([(q * 11, 101, 102), (q * 13, 109, 108), (q * 13, 112, 113)], 1.3, 'MADE', raios=[1, .8, .4]); s.tubo([(q * 14.6, 99, 111), (q * 21, 99, 116), (q * 23, 100, 121)], 1.2, 'MADE', raios=[1, .8, .4])
        s.tubo([(q * 7, 110, 85), (q * 14, 92, 74), (q * 20, 60, 56), (q * 12, 24, 52)], 1, 'VERM', res=8)
    s.toro((0, 101.5, 70), 8, 1.8, 'VERM', (70, 0, 0), 24, 8); s.torno([(0, -3), (3.4, -2), (2.6, 1), (1.6, 3), (0, 3.4)], 'OURO', (0, 109, 65), (0, 0, 0), 16)
    # saco dos presentes
    s.torno([(0, 0), (12, 1), (15.5, 10), (15, 24), (12, 38), (6.6, 47), (6, 49), (10, 54), (12, 59), (0, 56)], 'CART', (0, -63, 24), (0, 0, 0), 28, 60); s.toro((0, -63, 72), 6.6, 1.6, 'VERM', (0, 0, 0), 24, 8)
    for (x, y, z, t, m1, m2, r) in ((-22, -64, 36, 14, 'PIMENTO', 'VERM', 14), (22, -64, 36, 14, 'AZUL', 'OURO', -20), (21, -64, 49, 11, 'ROSA', 'BRANCO', 30)):
        s.caixa((x, y, z), (t, t, t), 1, m1, (0, 0, r)); s.caixa((x, y, z), (t * .2, t * 1.04, t * 1.04), .2, m2, (0, 0, r), 1); s.caixa((x, y, z), (t * 1.04, t * .2, t * 1.04), .2, m2, (0, 0, r), 1)
        for q in (1, -1): s.toro((x + q * 2.4, y, z + t * .5 + 2), 2.2, .7, m2, (90, 0, 0), 16, 6)
    s.banco('VEL', 'OURO', z=18); s.volante(d='OURO', m='MADE')

@kart
def k_taco(s):
    """taco: massa dobrada com bolhas e tostado, recheio a transbordar, sombreiro, malagueta-foguete"""
    R = random.Random(2)
    n = 22; nv = 60; VV = []; FF = []
    for i in range(nv + 1):
        v = i / nv * 2 - 1; y = v * 100; h = 47 * math.sqrt(max(0, 1 - (abs(v)) ** 2.4)) + 3
        for j in range(n + 1):
            u = j / n * 2 - 1; an = u * 1.42; x = 33 * math.sin(an) * (1 + .1 * abs(u)) * (.55 + .45 * (1 - v ** 6)); z = 8 + h * (1 - math.cos(an)) * .98 + (1 - abs(u)) * 1.0
            bl = 1.5 * math.sin(y * .19 + u * 5) * math.sin(u * 7 + y * .07); VV.append((x + math.copysign(bl, u), y, z + 1.6 * math.sin(y * .28) * abs(u) ** 3))
    for i in range(nv):
        for j in range(n): FF.append((i * (n + 1) + j, i * (n + 1) + j + 1, (i + 1) * (n + 1) + j + 1, (i + 1) * (n + 1) + j))
    c = s.malha(VV, FF, 'TORT', 60, add=False); md = c.modifiers.new('s', 'SOLIDIFY'); md.thickness = 3; md.offset = 1; aplicar(c)
    s.pinta(c, lambda x, y, z: 'TORT_ESC' if math.sin(x * .55 + y * .16) * math.sin(y * .23 - z * .31) > .72 else None); s.corpo = s.p(c, None, 60)
    ench = s.loft([(-92, 4, 24, 34, 2.4), (-74, 18, 18, 40, 2.4), (-30, 26, 14, 42, 2.4), (30, 26, 14, 42, 2.4), (74, 18, 18, 40, 2.4), (92, 4, 24, 34, 2.4)], 'CARNE', nu=30, nv=40, add=False); s.corta(ench, s.caixa((0, -26, 66), (40, 70, 92), 11), 'MADE'); s.p(ench, None, 60); s.chassis(40, 176)
    for k in range(120):                                                       # recheio
        y = R.uniform(-84, 86); lim = 25 * math.sqrt(1 - (y / 100) ** 2)
        if -64 < y < 12: q = R.choice((1, -1)); x = q * R.uniform(20, 26)
        else: x = R.uniform(-lim, lim)
        p = s.topo(x, y, ench); t = R.random()
        if t < .34:
            VV = [V((0, 0, 0))] + [V((math.cos(a) * 6.5 * R.uniform(.7, 1.2), math.sin(a) * 6.5 * R.uniform(.7, 1.2), 2.6 * math.sin(a * 3))) for a in [i * math.tau / 12 for i in range(12)]]; M_ = Matrix.Rotation(R.uniform(0, 6), 3, 'Z') @ Matrix.Rotation(R.uniform(-.7, .7), 3, 'X'); o = s.malha([p + V((0, 0, 1.6)) + M_ @ v for v in VV], [(0, i + 1, (i + 1) % 12 + 1) for i in range(12)], 'ALF', 60, add=False); md = o.modifiers.new('s', 'SOLIDIFY'); md.thickness = .7; aplicar(o); s.p(o, None, 60)
        elif t < .52: s.torno([(0, 0), (3.6, 0), (4, .6), (4, 1.6), (3.6, 2.2), (0, 2.2)], 'KET', p, (R.uniform(-40, 40), R.uniform(-40, 40), 0), 16)
        elif t < .8: s.p(cubo(p + V((0, 0, 1)), (1.4, R.uniform(6, 11), 1.4), rot=(R.uniform(-25, 25), 0, R.uniform(0, 180))), 'MOST')
        else: s.esf(p, (3.4, 3, 2.4), 'CARNE', 10, 7, (R.uniform(0, 90), 0, R.uniform(0, 90)))
    # borda do cockpit em abacate + sombreiro à frente
    s.tubo([(20.5 * math.copysign(abs(math.cos(rd(a))) ** .45, math.cos(rd(a))), -26 + 35.5 * math.copysign(abs(math.sin(rd(a))) ** .45, math.sin(rd(a))), 40) for a in range(0, 361, 15)], 1.6, 'PIMENTO', res=2)
    z = 44; s.torno([(0, 0), (10, 0), (16, .6), (21, 4), (22.4, 7), (21.4, 7.2), (15, 3), (9.6, 3), (8.6, 8), (7.4, 15), (4.6, 19), (0, 19.6)], 'PALHA', (0, 60, z), (-8, 0, 0), 36); s.torno([(9.7, 3), (10, 4), (9.4, 7), (8.8, 7)], 'VERM', (0, 60, z), (-8, 0, 0), 36)
    for k in range(18): a = k * math.tau / 18; s.esf(V((0, 60, z)) + Matrix.Rotation(rd(-8), 3, 'X') @ V((22.4 * math.cos(a), 22.4 * math.sin(a), 6.4)), 1.5, ('KET', 'PIMENTO', 'BRANCO')[k % 3], 10, 6)
    # bigode + faróis de pimento
    for q in (1, -1):
        s.tubo([(0, 97, 20), (q * 9, 97, 17), (q * 17, 92, 19), (q * 22, 88, 26)], 3, 'LACA', raios=[1.2, 1.25, .8, .15]); s.farol(q * 14, 86, 30, 5, aro='PIMENTO')
        for (y, zz, Ra, W, x) in (RF, RT):
            for dy in (8, -8): s.tubo([(q * 18, y + dy, 18), (q * (x - 8), y, zz)], 1.7, 'METAL', res=2)
        s.tubo([(q * 40, 6, 17), (q * 41, -14, 14), (q * 41, -34, 15), (q * 41, -47, 20)], 5, 'KET', raios=[.2, .8, 1.15, .9]); s.torno([(5.2, 0), (4.4, 3), (1.6, 4), (1.3, 9), (0, 9)], 'PIMENTO', (q * 41, -46, 19.6), (62, 0, 0), 14)
        s.tubo([(q * 30, -14, 16), (q * 40, -18, 14)], 1.6, 'METAL', res=2); s.escape([(q * 13, -84, 13), (q * 14, -100, 14), (q * 14, -108, 16)], 4, 'OURO'); s.chama((q * 14, -113, 16.6), 3.6, 16)
        s.tubo([(q * 14, -84, 30), (q * 15, -92, 50), (q * 15, -98, 62)], 1.7, 'PRETO')
    # asa = tortilha triangular (nacho) com guacamole
    s.placa([(-42, -7), (42, -7), (34, 9), (-34, 9)], 2.6, 'TORT', (0, -100, 63), (10, 0, 0), .9)
    for k in range(14): s.esf((R.uniform(-32, 32), -100 + R.uniform(-4, 5), 65), (R.uniform(2, 4.4), R.uniform(2, 3), 1.2), R.choice(('PIMENTO', 'KET', 'MOST')), 12, 6)
    for q in (1, -1): s.placa([(-13, -7), (9, -7), (-9, 13)], 2.4, 'TORT', (q * 42, -100, 63), (90, 0, 90), .8)
    s.banco('PALHA', 'KET', cinto='PIMENTO'); s.volante(d='KET'); s.rodas('cinco', 'OURO', 'KET')

@kart
def k_pizza(s):
    """fatia de pizza com crosta fofa atrás, queijo a escorrer, cogumelos, manjericão, caixa aberta como asa"""
    R = random.Random(5)
    n = 21; m = 56; VV = []; FF = []
    def meia(y): return 6 + (48 - 6) * ((104 - y) / 190) ** .85
    ys = [104 - 176 * i / m for i in range(m + 1)]
    for y in ys:
        for j in range(n): u = j / (n - 1) * 2 - 1; VV.append((u * meia(y), y, 30 + 7 * math.cos(u * 1.2) + 3 * ((y - 20) / 100) ** 2 + .9 * math.sin(u * 9 + y * .2) - 4 * abs(u) ** 6))
    for i in range(m):
        for j in range(n - 1): FF.append((i * n + j, i * n + j + 1, (i + 1) * n + j + 1, (i + 1) * n + j))
    c = s.malha(VV, FF, 'MOST', 60, add=False); md = c.modifiers.new('s', 'SOLIDIFY'); md.thickness = 5; md.offset = -1; aplicar(c); s.pinta(c, lambda x, y, z: ('TORT_ESC' if math.sin(x * .4 + y * .13) * math.sin(y * .21 - x * .2) > .8 else None)); s.corpo = s.p(c, None, 60)
    mb = s.loft([(-72, 42, 12, 32, 3.4), (-20, 32, 9, 31, 3.4), (40, 21, 9, 31, 3), (96, 6, 18, 32, 2.6), (103, 3, 24, 32, 2.4)], 'TORT', nu=36, nv=36, add=False); s.pinta(mb, lambda x, y, z: 'KET' if z > 27.5 else None); s.p(mb, None, 50)
    for o in (c, mb): s.corta(o, s.caixa((0, -26, 70), (38, 68, 106), 11), 'CARB')
    s.chassis(40, 170)
    s.tubo([(21 * math.copysign(abs(math.cos(rd(a))) ** .45, math.cos(rd(a))), -26 + 35 * math.copysign(abs(math.sin(rd(a))) ** .45, math.sin(rd(a))), 36.6) for a in range(0, 361, 15)], 2, 'MOST', res=2)
    for q in (1, -1):                                                         # queijo a escorrer
        for k in range(12):
            y = 90 - k * 14 + R.uniform(-3, 3); L = R.uniform(8, 19) * (1 if k > 2 else .6); x = q * (meia(y) + .4); s.tubo([(x - q * 4, y, 35), (x + q * .6, y, 31), (x + q * .4, y, 31 - L * .6), (x - q * .6, y, 31 - L)], 2.4, 'MOST', raios=[1.3, 1.25, .8, 1.15], lados=6, res=4); s.esf((x - q * .6, y, 31 - L), 3, 'MOST', 12, 8)
    s.tubo([(-52, -70, 32), (-34, -80, 37), (0, -84, 39), (34, -80, 37), (52, -70, 32)], 10, 'PAO', raios=[.8, 1.05, 1.12, 1.05, .8], res=12, lados=10)
    for k in range(12): x = R.uniform(-46, 46); s.esf((x, -80 + abs(x) * .16, 47 - abs(x) * .1), (R.uniform(3, 6), 4, 1.4), 'TORT_ESC', 12, 6)
    T = [(0, 84, 0), (-7, 62, 0), (10, 52, 0), (-10, 38, 0), (9, 26, 0), (-28, 2, 0), (28, -8, 0), (-32, -34, 0), (32, -40, 0), (-20, -66, 0), (18, -67, 0)]
    for (x, y, _) in T:
        p = s.topo(x, y, c); r = 6.6 if abs(y) < 60 else 5.6; s.torno([(0, .4), (r * .8, .6), (r * .92, 1.4), (r, 1.4), (r, -1), (0, -1)], 'SALS', p, (0, x * .5, 0), 28); 
        for k in range(4): a = R.uniform(0, 6.3); s.esf(p + V((math.cos(a) * r * .5, math.sin(a) * r * .5, .7)), (.9, .9, .3), 'BRANCO', 8, 5)
    for k in range(8):
        x, y = R.choice(((R.uniform(-9, 9), R.uniform(20, 78)), (R.choice((1, -1)) * R.uniform(24, 34), R.uniform(-60, 0)))); p = s.topo(x, y, c)
        if k % 2: s.placa([(0, -7), (3.6, -2), (3, 4), (0, 7), (-3, 4), (-3.6, -2)], .8, 'PIMENTO', p + V((0, 0, 1.6)), (R.uniform(-15, 15), 0, R.uniform(0, 180)), .3)
        else: s.placa([(-1.4, -4), (1.4, -4), (1.6, 0), (5, 1), (4, 4.6), (0, 6), (-4, 4.6), (-5, 1), (-1.6, 0)], 1.4, 'BRANCO', p + V((0, 0, 1.4)), (0, 0, R.uniform(0, 360)), .5)
    # caixa de pizza = aileron
    s.caixa((0, -92, 74), (70, 3, 56), .8, 'CART', rot=(14, 0, 0)); s.caixa((0, -90.2, 74), (60, 1.6, 46), .4, 'BRANCO', rot=(14, 0, 0), seg=1); s.placa([(0, -17), (15, 13), (0, 17), (-15, 13)], 1.4, 'KET', (0, -89, 73.6), (104, 0, 0), .4); s.placa([(0, -13), (11, 9), (0, 12), (-11, 9)], 1.6, 'MOST', (0, -88.4, 73.6), (104, 0, 0), .4)
    s.placa([(0, -17), (15, 13), (0, 17), (-15, 13)], 1.4, 'KET', (0, -95.4, 72), (104, 0, 0), .4)
    for q in (1, -1):
        s.tubo([(q * 26, -78, 34), (q * 28, -86, 50)], 2, 'METAL', res=2); s.caixa((q * 35, -88.6, 74), (2, 8, 54), .6, 'CART', rot=(14, 0, 0))
        for (y, zz, Ra, W, x) in (RF, RT): 
            for dy in (8, -8): s.tubo([(q * 12, y + dy, 18), (q * (x - 8), y, zz)], 1.8, 'METAL', res=2)
        s.escape([(q * 16, -80, 14), (q * 16, -96, 14), (q * 16, -106, 16)], 4.2, 'OURO'); s.chama((q * 16, -111, 16.6), 3.8, 16); s.farol(q * 13, 80, 24, 5, aro='OURO')
    s.torno([(17, -1), (17.6, 0), (17, 1), (3, .6), (3, -.6)], 'METAL', (0, 101, 22), (0, 90, 0), 40); s.tubo([(-5, 78, 24), (-5, 101, 22), (5, 101, 22), (5, 78, 24)], 1.6, 'MADE', res=2)
    s.banco('KET', 'BRANCO', cinto='PIMENTO'); s.volante(d='SALS', m='MADE'); s.rodas('cinco', 'OURO', 'SALS')

@kart
def k_chuveiro(s):
    """banheira vitoriana: esmalte com lábio enrolado, pés de garra, chuveiro telefone, espuma, pato gigante"""
    VV = []; FF = []; n = 56; per = [(0, 12), (.55, 11), (.8, 13), (.92, 20), (.97, 32), (1.0, 44), (1.07, 48), (1.12, 46.4), (1.12, 44)]; pin = [(1.0, 47.6), (.94, 45), (.9, 34), (.84, 23), (.7, 17), (0, 16)]
    def anel(k, z, esp=0):
        r = []
        for j in range(n):
            a = j * math.tau / n; ca, sa = math.cos(a), math.sin(a); r.append(((38 * k) * math.copysign(abs(ca) ** .72, ca), -6 + 84 * k ** (.6) * math.copysign(abs(sa) ** .78, sa) if k else -6, z + (12 * (max(0, -sa) ** 3) * (max(0, z - 12) / 36))))
        return r
    P = per[::-1] + []; prof = per[:7] + pin; 
    for (k, z) in per + pin: VV += anel(k, z)
    ordem = [0, 1, 2, 3, 4, 5, 8, 7, 6] + list(range(9, 15))
    for a, b in zip(ordem, ordem[1:]):
        for j in range(n): FF.append((a * n + j, a * n + (j + 1) % n, b * n + (j + 1) % n, b * n + j))
    c = s.corpo = s.malha(VV, FF, 'LOUCA', 60)
    A = anel(.93, 40); o = s.malha([(x, y, 39 + .8 * math.sin(x * .3) * math.sin(y * .2)) for x, y, z in A] + [(0, -6, 39)], [(j, (j + 1) % n, n) for j in range(n)], 'AGUA', 60)
    B = anel(1.1, 47.4); s.tubo(B[::2] + [B[0]], 1.3, 'OURO', res=3); s.chassis(40, 176)
    R = random.Random(8)
    for k in range(95):                                                         # espuma nas bordas
        a = R.uniform(0, math.tau); r = R.uniform(.76, .92); x, y = 38 * r * math.copysign(abs(math.cos(a)) ** .72, math.cos(a)), -6 + 80 * r * math.copysign(abs(math.sin(a)) ** .78, math.sin(a))
        if abs(x) < 19 and -62 < y < 14: continue
        s.esf((x, y, 41 + R.uniform(-1, 3)), R.uniform(2.4, 6.4), 'BRANCO' if R.random() < .75 else 'BOLHA', 14, 9)
    for q in (1, -1):
        for (y, z, Ra, W, x) in (RF, RT):                                       # pés de garra
            yy = y * .86; s.tubo([(q * 27, yy, 20), (q * 35, yy, 24), (q * 37, yy, 14), (q * 32, yy, 6)], 3.6, 'OURO', raios=[1.3, 1.2, .9, .9]); s.tubo([(q * 30, yy, 14), (q * (x - 8), y, z)], 2.2, 'OURO', res=2)
        s.escape([(q * 14, -80, 12), (q * 15, -98, 13), (q * 15, -108, 15)], 4, 'OURO'); 
        for k in range(3): s.esf((q * 15, -114 - k * 6, 16 + k * 3), 3.6 - k * .8, 'BOLHA', 14, 9)
        s.farol(q * 17, 80, 25, 5.4, aro='OURO'); s.torno([(5, 0), (5, 11), (3.4, 14), (3.4, 16), (4, 16), (4, 19), (0, 19)], ('ROSA', 'NEON')[q > 0], (q * 45, -16 if q > 0 else 2, 16), (0, 0, 0), 20)
        s.caixa((q * 45, -6, 14), (13, 40, 2.4), .8, 'OURO'); s.tubo([(q * 36, -6, 24), (q * 45, -6, 14)], 1.6, 'OURO', res=2)
        s.torno([(0, 0), (4.6, 0), (4.6, 2), (1.6, 3), (1.5, 6), (0, 6)], 'OURO', (q * 11, 80, 52), (0, 0, 0), 20); s.p(cil((q * 11, 80, 58.5), 1, 9, rot=(0, 90, 0), v=10), 'OURO'); s.p(cil((q * 11, 80, 58.5), 1, 9, rot=(90, 0, 0), v=10), 'OURO')
        s.p(cil((q * 11, 80, 60), 1.8, .6, v=14), 'KET' if q > 0 else 'AZUL')
        s.tubo([(q * 24, -84, 44), (q * 25, -88, 78), (q * 22, -86, 104), (q * 18, -78, 112)], 1.7, 'OURO', res=8)
    s.tubo([(-18, -78, 112), (0, -76, 114), (18, -78, 112)], 1.7, 'OURO'); s.toro((0, -44, 112), 34, 1.5, 'OURO', seg=48, ms=8); s.tubo([(0, -76, 114), (0, -62, 118), (0, -48, 112), (0, -46, 106)], 1.7, 'OURO', res=8); s.torno([(1.6, 6), (3, 3), (9.6, 0), (9.6, -1.4), (0, -1.4)], 'OURO', (0, -46, 101), (0, 0, 0), 32)
    for k in range(20): a = k * 2.4; r = 1.8 * math.sqrt(k); s.esf((r * math.cos(a), -46 + r * math.sin(a), 96 - (k * 5) % 17), (.55, .55, 2.6), 'AGUA', 8, 6)
    # cortina com riscas presa ao aro
    VV = []; FF = []; m = 60
    for j in range(m + 1):
        a = rd(200 + 140 * j / m); r = 34 + 1.6 * math.sin(j * 1.1)
        for z in (111, 96, 82, 70): VV.append((r * math.cos(a), -44 + r * math.sin(a), z + (2 * math.sin(j * .4) if z == 70 else 0)))
    for j in range(m):
        for i in range(3): FF.append((j * 4 + i, j * 4 + i + 1, j * 4 + i + 5, j * 4 + i + 4))
    o = s.malha(VV, FF, 'BRANCO', 70, add=False); s.pinta(o, lambda x, y, z: 'AZUL' if int(math.degrees(math.atan2(y + 44, x)) / 9.4) % 2 else None); md = o.modifiers.new('s', 'SOLIDIFY'); md.thickness = .7; aplicar(o); s.p(o, None, 70)
    # pato
    s.esf((0, 58, 49), (13, 17, 10), 'PATO', 30, 18); s.esf((0, 68, 65), (9, 9, 9), 'PATO', 28, 18); s.esf((0, 78, 63), (5.4, 6, 2), 'BICO', 18, 10); s.esf((0, 76, 61), (4, 4.6, 1.6), 'BICO', 16, 8); s.tubo([(0, 44, 52), (0, 38, 58), (0, 36, 63)], 6, 'PATO', raios=[1.2, .8, .2])
    for q in (1, -1): s.esf((q * 4.6, 75, 67.6), (2, 1.4, 2.6), 'PRETO', 12, 8); s.esf((q * 5, 76.2, 68.8), .7, 'BRANCO', 8, 6); s.esf((q * 12, 55, 50), (3.4, 11, 6), 'PATO', 18, 12, (14, 0, 0))
    s.coroa((0, 67, 73), 5.4, 7, gemas=False)
    s.banco('AZUL', 'BRANCO', z=24, cinto='BRANCO'); s.volante(d='PATO', m='OURO', z=50); s.rodas('branca', 'BRANCO', 'OURO')
