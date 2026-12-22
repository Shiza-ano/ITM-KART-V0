from lendas56b import *
def barrica(s, loc, r, L, rot, m='MAD', aro='OURO'):
    """pipa de vinho: aduelas bojudas, aros e tampos"""
    s.torno([(0, -L / 2 + 1), (r * .8, -L / 2 + 1), (r * .82, -L / 2), (r * .95, -L / 4), (r, 0), (r * .95, L / 4), (r * .82, L / 2), (r * .8, L / 2 - 1), (0, L / 2 - 1)], m, loc, rot, 20, 12)
    for k in (-.38, -.2, .2, .38): rr = r * (1.03 - .75 * k * k * 1.0); s.torno([(rr, k * L - 1), (rr + .5, k * L), (rr, k * L + 1)], aro, loc, rot, 24)

@kart
def k_rabelo(s):
    """barco rabelo do Douro: casco de tábuas sobrepostas, vela quadrada enfunada, pipas de Porto, espadela"""
    S = [(-108, 6, 34, 60, 2), (-98, 20, 22, 47, 2.2), (-74, 34, 12, 37, 2.5), (-30, 40, 8, 31, 2.7), (20, 39, 8, 31, 2.7), (62, 32, 11, 36, 2.5), (92, 19, 20, 48, 2.2), (108, 6, 36, 66, 2)]
    A = np.array(S, float); nv = 60; ys = np.linspace(-108, 108, nv + 1); w, z0, z1 = (pchip(A[:, 0], A[:, k], ys) for k in (1, 2, 3)); VV = []; FF = []; T = 6; perfil = []
    for t in range(T): perfil += [(t / T, 0), ((t + 1) / T, -.9)]                # tábuas trincadas: cada uma sai por cima da outra
    n = len(perfil) * 2
    for i in range(nv + 1):
        def pt(u, sai, q): a = u * math.pi / 2; x = (w[i] * math.sin(a) ** .8 + sai * 1.2 + 1.2) if u > 0 else 0; return (q * max(0, x), ys[i], z0[i] + (z1[i] - z0[i]) * (1 - math.cos(a)) ** .95)
        VV += [pt(u, sa, 1) for u, sa in perfil[::-1]] + [pt(u, sa, -1) for u, sa in perfil]
    for i in range(nv):
        for j in range(n - 1): FF.append((i * n + j, i * n + j + 1, (i + 1) * n + j + 1, (i + 1) * n + j))
    c = s.malha(VV, FF, 'MAD', 30, add=False); s.pinta(c, lambda x, y, z: None)
    for p in c.data.polygons:
        pass
    c.data.materials.append(s.M['MADE']); 
    for k, p in enumerate(c.data.polygons):
        j = k % (n - 1)
        if (j // 2) % 3 == 1 and j % 2 == 0: p.material_index = 1
    s.p(c, None, 30); md = c.modifiers.new('s', 'SOLIDIFY'); md.thickness = 2.4; md.offset = 0; aplicar(c); s.corpo = c
    for q in (1, -1): s.tubo([(q * (w[i] + 1.4), ys[i], z1[i] + .6) for i in range(0, nv + 1, 5)], 2.4, 'CORPO', res=4); s.tubo([(q * (w[i] + 3), ys[i], z1[i] - 6) for i in range(3, nv - 2, 5)], .9, 'OURO', res=3)
    s.chassis(36, 150)
    for k in range(19): y = -80 + k * 9; i = int((y + 108) / 216 * nv); s.caixa((0, y, max(z0[i] + 7, 14)), (max(8, w[i] * 1.72), 8.4, 2), .4, 'MADE' if k % 2 else 'MAD', seg=1)
    s.tubo([(0, 107, 40), (0, 112, 62), (0, 108, 78), (0, 100, 80)], 4, 'MADE', raios=[1, 1, .8, .5]); s.tubo([(0, -107, 38), (0, -111, 58), (0, -108, 68)], 4, 'MADE', raios=[1, 1, .6])
    # mastro, verga e vela enfunada com riscas
    s.tubo([(0, 24, 14), (0, 23, 60), (0, 22, 122)], 2.6, 'MADE', raios=[1.2, 1, .7], res=2); s.esf((0, 22, 124), 3, 'OURO', 14, 10); s.tubo([(-40, 25, 112), (0, 25, 115), (40, 25, 112)], 1.8, 'MAD', raios=[.6, 1.1, .6]); s.tubo([(-35, 24, 66), (0, 24, 67), (35, 24, 66)], 1.5, 'MAD', raios=[.6, 1, .6])
    nx = 25; nz = 14; VV = []; FF = []
    for i in range(nz + 1):
        v = i / nz
        for j in range(nx): u = j / (nx - 1) * 2 - 1; VV.append((u * (37 - 3 * v), 26 + 17 * math.sin(math.pi * v) ** .8 * (1 - u * u * .75), 112 - 45 * v + 2.5 * (1 - u * u) * (1 - v)))
    for i in range(nz):
        for j in range(nx - 1): FF.append((i * nx + j, i * nx + j + 1, (i + 1) * nx + j + 1, (i + 1) * nx + j))
    o = s.malha(VV, FF, 'BRANCO', 70, add=False); s.pinta(o, lambda x, y, z: 'VERM' if int((x + 37) / 10.6) % 2 == 0 else None); md = o.modifiers.new('s', 'SOLIDIFY'); md.thickness = .8; aplicar(o); s.p(o, None, 70)
    for q in (1, -1):
        s.tubo([(q * 38, 25, 111), (q * 41, -20, 60), (q * 38, -48, 34)], .6, 'CORDA', res=8, lados=4); s.tubo([(0, 22, 120), (q * 4, 70, 78), (0, 106, 72)], .6, 'CORDA', res=8, lados=4)
        for y in (-66, 60, 78):
            if y != -66: barrica(s, (q * 9.6 if y == 60 else 0, y, 33 if y == 60 else 37), 9, 20, (90, 0, 0))
        barrica(s, (q * 17, -76, 32), 11.5, 26, (90, 0, 0)); s.farol(q * 17, 97, 41, 4.6, aro='OURO', rot=(-90, 0, -q * 22))
        for (y, z, R, W, x) in (RF, RT):
            for dy in (8, -8): s.tubo([(q * 22, y + dy, 18), (q * (x - 8), y, z)], 1.9, 'FERR', res=2)
        s.toro((q * 43.6, 22, 22), 6.5, 2.2, 'BRANCO', (0, 90, 0), 28, 10)
        for a in range(4): s.toro((q * 43.6, 22 + 6.5 * math.cos(a * math.pi / 2), 22 + 6.5 * math.sin(a * math.pi / 2)), 1.6, 1.1, 'VERM', (math.degrees(a * math.pi / 2), 0, 0), 12, 6)
        s.escape([(q * 13, -80, 12), (q * 14, -98, 13), (q * 14, -108, 15)], 4, 'COBRE')
    barrica(s, (0, -78, 50), 11, 26, (90, 0, 0))
    s.tubo([(6, -60, 74), (8, -100, 58), (9, -128, 40)], 1.9, 'MADE', res=4); s.placa([(-4, 0), (4, 0), (6, 18), (3, 30), (-3, 30), (-6, 18)], 1.8, 'MADE', (9, -124, 43), (-130, 0, 0), .6)
    s.torno([(0, 0), (4, 0), (4.4, 1), (3.8, 2), (3.8, 8), (4.6, 9), (1.4, 12), (0, 12)], 'OURO', (0, 100, 82), (0, 0, 0), 12); s.torno([(3.95, 2.4), (4.1, 7.6)], 'LUZ', (0, 100, 82), (0, 0, 0), 12)
    s.banco('MADE', 'CORDA', cinto='CORDA'); s.volante(m='MADE', d='OURO')
    for k in range(8): a = k * math.tau / 8; u = Matrix.Rotation(rd(62), 3, 'X') @ V((math.cos(a), math.sin(a), 0)); s.tubo([V((0, 5, 43)) + u * 9, V((0, 5, 43)) + u * 14], 1, 'MADE', res=1, lados=4)
    s.rodas('madeira', 'MADE', 'OURO')

@kart
def k_eletrico(s):
    """elétrico do Porto descapotável: caixa amarela e creme com janelas, farol de latão, trólei, estribos"""
    s.M['CREME'] = s.cor('creme', 'fff1c9', 0, .4); s.M['AMAR'] = s.cor('amar_el', 'f2b200', .05, .35)
    def pin(x, y, z): return ('CREME' if z > 37 else ('VERM' if 34.6 < z < 37 else None)) if -103.9 < y < 104.9 else 'CREME'
    c = s.corpo = s.loft([(-104, 28, 14, 58, 3), (-98, 38, 12, 61, 3.6), (-84, 44, 11, 62, 4.6), (0, 45, 11, 61, 5), (84, 44, 11, 62, 4.6), (98, 38, 12, 61, 3.6), (105, 28, 14, 58, 3)], 'AMAR', nu=64, nv=72, pinta=pin)
    s.arcos(vivo='OURO'); s.corta(c, s.caixa((0, -18, 78), (72, 108, 122), 10, seg=4), 'MADE'); s.chassis()
    pts = [(36.5 * math.copysign(abs(math.cos(rd(a))) ** .3, math.cos(rd(a))), -18 + 54.5 * math.copysign(abs(math.sin(rd(a))) ** .3, math.sin(rd(a))), 61.6) for a in range(0, 361, 12)]; s.tubo(pts, 1.8, 'MADE', res=2)
    for q in (1, -1):
        for k in range(5):
            y = 26 - k * 19; p = s.lado(q, y, 49); s.caixa((p.x, y, 49), (2.4, 15, 15), 1.1, 'MADE'); s.caixa((p.x + q * .6, y, 49), (2.2, 12, 12), .8, 'VIDRO')
        for y in (62, 80, -78): p = s.lado(q, y, 49); s.caixa((p.x, y, 49), (2.4, 11, 14), 1, 'MADE'); s.caixa((p.x + q * .6, y, 49), (2.2, 8.4, 11.4), .7, 'VIDRO')
        s.caixa((q * 48, -5, 8), (10, 74, 2.4), .8, 'MADE'); s.tubo([(q * 51, 30, 9), (q * 51, -40, 9)], .8, 'OURO', res=1)
        p = s.lado(q, -5, 24)
        for k, L_ in enumerate(('T', 'I', 'M')): pass
        s.torno([(8, 0), (8, .8), (0, 1)], 'CREME', (p.x, -5, 24), (0, 90 * q, 0), 28); s.toro((p.x + q * .8, -5, 24), 7.4, .6, 'OURO', (0, 90, 0), 28, 6); s.estrela((p.x + q * 1.3, -5, 24), 4.6, 'VERM', (90, 0, 90), 1)
        for y in (108, -107):
            r = 1 if y > 0 else -1; yy = s.frente(q * 17, 50, q=r).y; s.caixa((q * 17, yy - r * .3, 49), (17, 2.4, 14), 1.2, 'MADE', rot=(0, 0, -q * r * 14)); s.caixa((q * 17, yy + r * .5, 49), (14, 2.2, 11), .8, 'VIDRO', rot=(0, 0, -q * r * 14))
            s.tubo([(q * 26, y - r * 4, 22), (q * 26, y + r * 3, 14)], 1.4, 'PRETO', res=2)
        s.farol(q * 22, s.frente(q * 22, 27).y + 1, 27, 4.4, aro='OURO'); s.farol(q * 22, s.frente(q * 22, 27, q=-1).y - 1, 27, 3.6, 'FAROLIN', 'OURO', rot=(90, 0, 0))
        for y in (38, -74): s.tubo([(q * 34, y, 61), (q * 34, y, 84)], 1.3, 'OURO', res=1)
    s.farol(0, s.frente(0, 27).y + 3, 28, 8, aro='OURO', fundo=8)
    # cata-pedras em grelha
    for k in range(9): x = (k - 4) * 8; s.tubo([(x, 104 - abs(x) * .16, 16), (x * 1.06, 114 - abs(x) * .2, 5)], 1.1, 'VERM', res=1, lados=4)
    s.tubo([(-36, 107, 4.6), (0, 115, 4.6), (36, 107, 4.6)], 1.7, 'VERM', res=6); s.tubo([(-34, 98, 16), (0, 105, 16), (34, 98, 16)], 1.5, 'VERM', res=6)
    # tejadilho só atrás + trólei + letreiro
    t = s.loft([(-104, 26, 84, 89, 3), (-94, 38, 84, 92, 3.4), (-70, 40, 84, 93, 4), (-58, 39, 84, 92, 4)], 'CREME', nu=36, nv=18); s.tubo([(-38, -58, 85), (0, -57, 87), (38, -58, 85)], 1.5, 'OURO')
    for q in (1, -1): s.tubo([(q * 34, -98, 61), (q * 33, -98, 84)], 1.3, 'OURO', res=1)
    s.torno([(7, 0), (7, 2), (3, 3), (3, 6), (0, 6)], 'PRETO', (0, -78, 92), (0, 0, 0), 20); s.tubo([(0, -78, 97), (0, -104, 114), (0, -128, 130)], 1.4, 'METAL', raios=[1.3, 1, .7], res=2); s.toro((0, -129, 131), 2.4, 1, 'COBRE', (0, 90, 0), 16, 6); s.esf((0, -129, 134), 2, 'NEON', 12, 8)
    s.caixa((0, -57, 88), (34, 2.6, 8), .8, 'PRETO'); 
    for x, w_ in ((-11, 3), (-4, 3), (3, 3), (10, 3)): s.caixa((x, -55.4, 88), (w_ + 1.6, .8, 4.6), .3, 'OURO')
    s.torno([(0, 0), (1.6, 0), (4.4, -4), (5, -5), (0, -5)], 'OURO', (24, -58, 83), (0, 0, 0), 20)
    s.banco('MADE', 'OURO', z=24); s.torno([(4, 0), (3, 2), (2.4, 14), (3.4, 20), (5, 21), (5, 23), (0, 23)], 'OURO', (25, 18, 24), (0, 0, 0), 20); s.volante(m='MADE', d='OURO', z=50); s.rodas('ouro', 'VERM', 'OURO')

@kart
def k_vulcao(s):
    """vulcão andante: rocha basáltica rachada com lava a correr, cratera a ferver atrás, dentes de obsidiana"""
    LAVA = s.M['LAVA'] = s.cor('lava', 'ff5a10', 0, .4, 3); s.M['LAVA2'] = s.cor('lava2', 'ffc23a', 0, .4, 3); s.M['ROCHA'] = s.cor('rocha', '34302f', 0, .9); s.M['ROCHA2'] = s.cor('rocha2', '4d4542', 0, .9)
    from mathutils import noise
    c = s.loft([(-106, 32, 12, 38, 3), (-92, 44, 8, 52, 3), (-66, 47, 7, 54, 3), (-30, 45, 6, 38, 3), (14, 43, 6, 34, 3), (56, 42, 7, 34, 2.8), (88, 35, 8, 27, 2.6), (106, 22, 10, 20, 2.4)], 'ROCHA', nu=104, nv=136, bojos=((RF[0], 6, 8, 25), (RT[0], 5, 6, 30)), add=False)
    for v in c.data.vertices:                                                  # placas de rocha: Voronoi (a racha é onde as duas células estão à mesma distância)
        p = v.co; d, pts = noise.voronoi(V((p.x * .036, p.y * .03, p.z * .04))); r = d[1] - d[0]; h = min(1, r * 3.2); k = noise.noise(p * .16) * 1.2
        v.co = p + v.normal * (h * 2.6 - 1.6 + k * h)
    c.data.update()
    for p in c.data.polygons:
        q = p.center; d, _ = noise.voronoi(V((q.x * .036, q.y * .03, q.z * .04))); r = d[1] - d[0]; p.material_index = 0; p.use_smooth = False
    ls = {}
    c.data.materials.append(s.M['LAVA']); c.data.materials.append(s.M['ROCHA2']); c.data.materials.append(s.M['LAVA2'])
    for p in c.data.polygons:
        q = p.center; d, pt = noise.voronoi(V((q.x * .036, q.y * .03, q.z * .04))); r = d[1] - d[0]
        p.material_index = 0 if len(p.vertices) > 4 else 1 if r < .062 else ( 2 if (pt[0].x * 13.7) % 1 > .55 else 0)
    s.corpo = s.p(c, None, 24); s.arcos(vivo=None); s.cockpit(borda='LAVA', larg=40); s.chassis()
    # cratera
    n = 40; VV = []; FF = []; R = random.Random(3); jit = [R.uniform(.88, 1.12) for _ in range(n)]
    per = [(33, 44), (27, 54), (21, 66), (16.5, 78), (15, 82), (12.5, 80), (11, 74)]
    for (r, z) in per:
        for j in range(n): a = j * math.tau / n; k = 1 + .09 * math.sin(a * 5 + z * .1) + (jit[j] - 1) * .5; VV.append((r * k * math.cos(a), -84 + r * k * math.sin(a) * .8, z + (3 * math.sin(a * 3) + 2 * math.sin(a * 7) if z > 70 else 0)))
    for i in range(len(per) - 1):
        for j in range(n): FF.append((i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j))
    o = s.malha(VV, FF, 'ROCHA', 20, add=False); s.pinta(o, lambda x, y, z: 'ROCHA2' if math.sin(math.atan2(y + 84, x) * 5 + z * .2) > .5 else None); s.p(o, None, 20)
    s.torno([(12, 0), (6, 1.4), (0, 2)], 'LAVA2', (0, -84, 77), (0, 0, 0), 24)
    for a0, L in ((70, 1), (110, .8), (200, .9), (270, 1), (340, .9)):       # rios de lava
        P = []
        for i in range(7): t = i / 6; r = 14.8 + 19 * t ** 1.25 + 1.2; a = rd(a0 + 9 * math.sin(t * 5)); P.append((r * math.cos(a), -84 + r * math.sin(a) * .8, 83 - 36 * t * L))
        s.tubo(P, 2.6, 'LAVA', raios=[1.2, .8, 1, .9, 1.1, 1, 1.5]); s.tubo([V(p) + V((0, 0, 1.4)) for p in P[:5]], 1.3, 'LAVA2', raios=[1.2, .8, .9, .7, .2])
    for k in range(9): a = k * 2.4; s.esf((9 * math.cos(a) * (k / 9 + .4), -84 + 8 * math.sin(a), 82 + k * 4), R.uniform(1.6, 3.6), 'LAVA2' if k % 2 else 'LAVA', 10, 7)
    s.chama((0, -84, 78), 8, 26, (0, 0, 0))
    def cristal(p, h, r, rot, m='LACA'): s.torno([(r, -2), (r * .9, h * .6), (0, h)], m, p, rot, 5, 10)
    for q in (1, -1):
        for k, (y, z, h) in enumerate(((84, 22, 13), (92, 19, 12), (99, 15, 10))): p = s.lado(q, y, z); cristal((p.x - q * 2, y, z), h, 4, (-60 + k * 14, q * (46 - k * 18), 0))
        for k in range(3): y = 40 - k * 6; cristal((q * (36 - k), -44 - k * 9, 44 + k * 3), 18 - k * 2, 4.4, (24, q * 26, 0), 'LACA')
        p = s.frente(q * 17, 23); s.placa([(-9, 5), (8, 0), (6, -3.4), (-5, -3)] if q < 0 else [(9, 5), (-8, 0), (-6, -3.4), (5, -3)], 4, 'LAVA2', (q * 18, p.y - .4, 23), (80, 0, -q * 14), 1)
        s.escape([(q * 20, -88, 14), (q * 20, -104, 15), (q * 20, -111, 17)], 4.6, 'ROCHA2'); s.chama((q * 20, -115, 17.6), 4, 18)
        s.tubo([(q * 48, -46, 7), (q * 50, 0, 6), (q * 48, 38, 7)], 3, 'ROCHA2', res=6); s.tubo([(q * 51.6, -44, 8), (q * 53, 0, 7), (q * 51.6, 36, 8)], .9, 'LAVA', res=6)
    for k in range(9): x = (k - 4) * 5.2; s.torno([(1.9, 0), (0, 7)], 'BRANCO' if False else 'LACA', (x, s.frente(x, 13).y - .5, 15), (180, 0, 0), 6)
    s.tubo([(x, s.frente(x, 15).y, 15.6) for x in range(-20, 21, 5)], 1.6, 'LAVA', res=2)
    s.banco('LACA', 'LAVA', cinto='LAVA'); s.volante(d='LAVA'); s.rodas('cinco', 'LACA', 'LAVA')

@kart
def k_fusca(s):
    """carocha de Carnaval: curvas de carocha a sério, plumas em leque, lantejoulas, máscara dourada na frente"""
    c = s.corpo = s.loft([(-102, 16, 16, 28, 2.3), (-92, 28, 11, 40, 2.4), (-70, 35, 8, 50, 2.5), (-44, 37, 7, 50, 2.7), (-10, 37, 7, 42, 2.8), (24, 36, 7, 40, 2.7), (54, 33, 8, 39, 2.4), (82, 25, 11, 33, 2.2), (100, 12, 15, 25, 2.1)], nu=56, nv=70)
    s.cockpit(borda='OURO', larg=42); s.chassis()
    CORES = ('VERM', 'LARANJA', 'MOST', 'PIMENTO', 'NEON', 'AZUL', 'ROSA')
    for q in (1, -1):
        for (y, z, R, W, x) in (RF, RT):
            g = s.loft([(y - 28, 4, z - 6, z + 7, 2.3, q * (x - 4)), (y - 16, W * .55, z - 8, z + R + 5, 2.4, q * (x - 1)), (y + 1, W * .6, z - 8, z + R + 8.5, 2.5, q * x), (y + 17, W * .54, z - 8, z + R + 3, 2.4, q * (x - 1)), (y + 27, 4, z - 5, z + 6, 2.3, q * (x - 4))], 'DET', nu=36, nv=32, add=False)
            s.corta(g, cil((q * (x + 3), y, z), R + 2.4, W * 1.12, rot=(0, 90, 0), v=44), 'PRETO'); s.corta(g, s.caixa((q * x, y, z - 13), (60, 90, 22), 1), 'PRETO'); s.p(g, None, 50)
            s.tubo([(q * (x + W * .54), y + 17.2 * math.cos(rd(a)) * R / 14, z + 17.4 * math.sin(rd(a)) * R / 14) for a in range(0, 181, 20)], 1, 'OURO', res=2, lados=4)
        s.caixa((q * 41, -4, 9), (13, 74, 3), 1.4, 'CORPO'); 
        for k in range(12): s.esf((q * 48.2, -38 + k * 6.2, 9.6), 1.3, ('OURO', 'BRANCO')[k % 2], 10, 6)
        s.farol(q * 31, 84, 26, 7.4, aro='METAL', fundo=9, rot=(-86, 0, 0)); s.torno([(2.6, 0), (2.2, 6), (0, 8)], 'FAROLIN', (q * 34, -93, 27), (100, 0, 0), 16)
        s.friso([(q, 78, 28), (q, 30, 30), (q, -40, 34), (q, -86, 30)], .9, 'METAL', 'lado')
        s.tubo([(q * 34, 98, 13), (q * 20, 103, 13), (0, 105, 13)], 1.8, 'METAL', res=6); s.tubo([(q * 12, 104, 13), (q * 12, 88, 15)], 1.5, 'METAL', res=1); s.tubo([(q * 12, -104, 13), (q * 12, -88, 15)], 1.5, 'METAL', res=1); s.tubo([(q * 34, -100, 13), (q * 20, -105, 13), (0, -106, 13)], 1.8, 'METAL', res=6)
        s.escape([(q * 11, -86, 11), (q * 11, -102, 12), (q * 11, -110, 13)], 3, 'METAL')
        for k in range(26):                                                    # lantejoulas em arco
            t = k / 25; y = 26 - 62 * t; z = 21 + 7 * math.sin(t * math.pi * 3); p = s.lado(q, y, z); s.esf((p.x, y, z), 1.25, CORES[k % 7], 8, 6)
    # leque de plumas
    for cam, (nn, comp, yb, cor0) in enumerate(((13, 62, -84, 0), (10, 44, -79, 3))):
        for k in range(nn):
            a = rd(-74 + 148 * k / (nn - 1)); dx, dz = math.sin(a), math.cos(a); VV = []; FF = []; m = 12
            for i in range(m + 1):
                t = i / m; cx = dx * comp * t * .82; cz = 46 + dz * comp * t; cy = yb - 17 * t ** 2.2; lg = (5.6 * math.sin(math.pi * min(1, t * .9 + .08)) ** .7 + .4) * (1 + .1 * math.sin(i * 3)); 
                for j in (-1, 0, 1): VV.append((cx + dz * lg * j, cy + abs(j) * 1.2, cz - dx * lg * j))
            for i in range(m): FF += [(i * 3, i * 3 + 1, i * 3 + 4, i * 3 + 3), (i * 3 + 1, i * 3 + 2, i * 3 + 5, i * 3 + 4)]
            o = s.malha(VV, FF, CORES[(k + cor0) % 7], 70, add=False); md = o.modifiers.new('s', 'SOLIDIFY'); md.thickness = 1; aplicar(o); s.p(o, None, 70)
            s.tubo([V(VV[1]) + V((0, .8, 0)), V(VV[m * 3 // 2 // 3 * 3 + 1]) + V((0, .8, 0)), V(VV[-2]) + V((0, .8, 0))], .5, 'OURO', res=3, lados=4); s.esf(V(VV[-5]) + V((0, 1.2, 0)), (1.9, 1, 1.9), 'OURO', 10, 6)
    s.torno([(13, 0), (12, 3), (6, 5), (0, 5.4)], 'OURO', (0, -80, 48), (-90, 0, 0), 30); s.estrela((0, -74, 48), 7, 'GEMA', (90, 0, 0), 1.6, 8)
    # máscara veneziana na frente
    y = 90; P = [(0, 5), (7, 8), (16, 11), (25, 17), (22, 6), (17, -3), (9, -5), (3, -1), (0, -3)]; P = P + [(-x, z) for x, z in P[::-1][1:-1]]
    p = s.topo(0, 74); o = s.placa(P, 2.4, 'OURO', (0, 79, p.z - 1), (24, 0, 0), .8); 
    for q in (1, -1): s.esf((q * 9.5, 78, p.z + 1.6), (4.4, 2.4, 2.4), 'LACA', 16, 10, (24, 0, q * 0)); s.esf((q * 21, 77.5, p.z + 9), 1.7, 'GEMA', 10, 8)
    for k in range(5): a = rd(-40 + k * 20); s.tubo([(0, 78, p.z + 4), (math.sin(a) * 9, 74, p.z + 18), (math.sin(a) * 15, 68, p.z + 24)], 1.7, CORES[k], raios=[.6, 1.6, .2])
    s.banco('ROSA', 'OURO', cinto='OURO'); s.volante(d='OURO', m='BRANCO'); s.rodas('branca', 'CORPO', 'OURO')
TINTA['fusca'] = dict(corpo='c430c0', det='2f9fe0')

@kart
def k_kombi(s):
    """pão de forma de praia: duas cores com V na frente, para-brisas dividido, pranchas, toldo, girassol e colunas"""
    s.M['CREME'] = s.cor('creme', 'fff3d6', 0, .35); s.M['TURQ'] = s.cor('turq', '16b0a0', .05, .3)
    def pin(x, y, z):
        if y > 84 and z > 20 + abs(x) * .95 and z < 60: return None
        return 'TURQ' if z < 38 else None
    c = s.corpo = s.loft([(-104, 34, 13, 58, 3.6), (-98, 42, 10, 63, 4), (-80, 45, 9, 65, 4.4), (0, 45.5, 9, 64, 4.6), (78, 45, 9, 64, 4.2), (96, 41, 10, 58, 3.8), (106, 34, 13, 46, 3.4)], 'CREME', nu=68, nv=80, pinta=pin)
    s.arcos(vivo='CREME'); s.corta(c, s.caixa((0, -16, 80), (74, 112, 122), 12, seg=4), 'BANCO'); s.chassis()
    s.tubo([(37.5 * math.copysign(abs(math.cos(rd(a))) ** .3, math.cos(rd(a))), -16 + 56.5 * math.copysign(abs(math.sin(rd(a))) ** .3, math.sin(rd(a))), 63.6) for a in range(0, 361, 12)], 1.8, 'METAL', res=2)
    for q in (1, -1):
        s.friso([(q, 92, 38), (q, 0, 38), (q, -96, 38)], .9, 'METAL', 'lado')
        for k in range(4): y = 44 - k * 30; p = s.lado(q, y, 51); s.caixa((p.x, y, 51), (2.6, 25, 17), 3, 'METAL'); s.caixa((p.x + q * .5, y, 51), (2.4, 22, 14), 2.6, 'VIDRO')
        p = s.frente(q * 17, 48); s.caixa((q * 17.5, p.y - .5, 48), (30, 3, 17), 3, 'METAL', rot=(-32, 0, -q * 7)); s.caixa((q * 17.5, p.y + .2, 48.4), (27, 3, 14), 2.6, 'VIDRO', rot=(-32, 0, -q * 7))
        s.farol(q * 25, s.frente(q * 25, 25).y + 1, 25, 6.6, aro='METAL'); s.torno([(2.4, 0), (2, 1.6), (0, 2)], 'BICO', (q * 25, s.frente(q * 25, 36).y, 36), (-90, 0, 0), 16)
        for zz in (28, 34): s.torno([(3.4, 0), (3, 1.6), (0, 2)], 'FAROLIN' if zz == 28 else 'BICO', (q * 34, -103, zz), (90, 0, 0), 18)
        # flores
        for (y, z, r, m) in ((8, 24, 8, 'ROSA'), (-18, 26, 6, 'MOST'), (28, 20, 5, 'BRANCO'), (-38, 21, 5, 'ROSA')):
            p = s.lado(q, y, z)
            for k in range(6): a = k * math.tau / 6; s.esf((p.x, y + math.cos(a) * r * .55, z + math.sin(a) * r * .55), (.9, r * .34, r * .34), m, 12, 8)
            s.esf((p.x + q * .4, y, z), (1, r * .3, r * .3), 'BICO', 12, 8)
        s.escape([(q * 18, -92, 12), (q * 18, -106, 13), (q * 18, -112, 14)], 3.6, 'METAL')
        s.caixa((q * 25, -92, 72), (18, 14, 16), 2, 'MADE'); s.torno([(6.4, 0), (5, -2), (2, -1), (0, 0)], 'PRETO', (q * 25, -84.6, 72), (-90, 0, 0), 24); s.toro((q * 25, -84.8, 72), 6.6, .7, 'NEON', (90, 0, 0), 24, 6)
        s.tubo([(q * 34, -66, 63), (q * 35, -70, 82), (q * 33, -72, 96)], 1.4, 'MADE', res=3); s.tubo([(q * 34, -98, 63), (q * 35, -102, 80), (q * 33, -104, 92)], 1.4, 'MADE', res=3)
    p = s.frente(0, 29); s.torno([(8, 0), (8, 1), (6.8, 1.4), (6.6, .8), (0, .8)], 'METAL', (0, p.y - .4, 30), (-90, 0, 0), 32); s.estrela((0, p.y + 1, 30), 5.4, 'METAL', (90, 0, 0), 1)
    for y in (111, -108): r = 1 if y > 0 else -1; s.tubo([(-42, y - r * 8, 13), (-24, y - r * .5, 13), (0, y, 13), (24, y - r * .5, 13), (42, y - r * 8, 13)], 2.8, 'CREME', res=6)
    # toldo às riscas
    VV = []; FF = []; m = 21
    for i in range(6):
        for j in range(m): u = j / (m - 1) * 2 - 1; t = i / 5; VV.append((u * 38, -64 - 46 * t, 98 - 6 * t + 3.4 * math.sin(math.pi * t) - (1.6 * abs(math.sin(u * 15)) + 3 if i in (0, 5) else 0)))
    for i in range(5):
        for j in range(m - 1): FF.append((i * m + j, i * m + j + 1, (i + 1) * m + j + 1, (i + 1) * m + j))
    o = s.malha(VV, FF, 'CREME', 60, add=False); s.pinta(o, lambda x, y, z: 'ROSA' if int((x + 38) / 7.6) % 2 else None); md = o.modifiers.new('s', 'SOLIDIFY'); md.thickness = 1.1; aplicar(o); s.p(o, None, 60)
    # pranchas de surf no toldo
    for (x, m1, m2, dz) in ((-11, 'MOST', 'VERM', 0), (11, 'NEON', 'BRANCO', 0)):
        P = [(8.6 * math.sin(math.pi * t) ** .62 * (1 - .22 * t), 88 * (t - .45)) for t in [k / 14 for k in range(15)]]; P = P + [(-a, b) for a, b in P[::-1][1:-1]]
        s.placa(P, 2.6, m1, (x, -84, 104), (0, 0, 0), 1.1); s.placa([(-1, -34), (1, -34), (1, 42), (-1, 42)], 2.9, m2, (x, -84, 104), (0, 0, 0), .2)
        for d in (-3.4, 0, 3.4): s.placa([(0, 0), (5, 0), (1, 6)], .7, m2, (x + d, -118, 105), (90, 0, 90), .2)
    s.caixa((0, 72, s.topo(0, 72).z + 1), (54, 18, 1.4), .6, 'MADE'); 
    for k in range(4): s.tubo([(-24, 65 + k * 4.6, 67), (24, 65 + k * 4.6, 67)], .9, 'METAL', res=1, lados=4)
    s.caixa((-15, 72, 73), (17, 13, 11), 1.6, 'AZUL'); s.caixa((-15, 72, 79.4), (18, 14, 3), 1.2, 'BRANCO'); s.esf((14, 72, 74.5), 7.4, 'BRANCO', 24, 16)
    for k in range(3): s.toro((14, 72, 74.5), 7.45, .5, ('VERM', 'AZUL', 'MOST')[k], (0, 90, k * 60), 28, 6)
    s.banco('TURQ', 'CREME', z=24, cinto='CREME'); s.volante(m='CREME', d='TURQ', z=50, r=10); s.rodas('branca', 'CREME', 'TURQ')

@kart
def k_broca(s, gira=True):
    """tuneladora: broca em espiral com pastilhas, casco com esquadrias, lagartas, gaiola, pás e braço"""
    c = s.corpo = s.loft([(-98, 28, 12, 34, 6), (-88, 30, 9, 42, 6), (-50, 30, 8, 42, 6), (30, 30, 8, 39, 6), (62, 30, 9, 42, 4.6), (76, 27, 13, 44, 3.4)], 'LARANJA', nu=48, nv=44, ang=28, pinta=lambda x, y, z: ('PRETO' if int((x + z * 1.0 + y) / 6) % 2 else 'MOST') if (y < -92) else None)
    s.cockpit(borda='PRETO', larg=40); s.lagartas()
    if gira: s.broca()
    s.torno([(26, 0), (30, 2), (30, 8), (26, 10), (22, 10), (0, 9)], 'PRETO', (0, 74, 29), (-90, 0, 0), 40); s.torno([(30.2, 3), (31, 5), (30.2, 7)], 'NEON', (0, 74, 29), (-90, 0, 0), 40)
    for q in (1, -1):
        s.caixa((q * 41, 0, 35), (25, 176, 2.4), .9, 'LARANJA_ESC')
        for k in range(8): s.caixa((q * 53, -78 + k * 22, 35.2), (1.4, 11, 2.8), .3, 'MOST' if k % 2 else 'PRETO', seg=1)
        TG=len(s.pecas); s.tubo([(q * 24, 14, 38), (q * 25, 6, 66), (q * 22, -22, 84), (q * 23, -58, 82), (q * 26, -70, 40)], 2.6, 'DET', res=8); s.tubo([(q * 25, -58, 40), (q * 23, -34, 85)], 1.9, 'DET', res=2)
        s.farol(q * 13, -18, 91, 5.4, aro='PRETO', fundo=6); s.farol(q * 38, 82, 41, 5, aro='METAL')
        for k in range(2): s.torno([(3.2, 0), (3.2, 26), (4, 27), (4, 31), (3, 31), (3, 27), (0, 26)], 'METAL', (q * (18 + k * 9), -80, 40), (12, q * 6, 0), 20)
        s.torno([(5, 0), (5, 20), (3.6, 23), (1.6, 24), (1.6, 27), (0, 27)], 'DET', (q * 42, -36, 42), (90, 0, 0), 24); s.torno([(5.2, 6), (5.2, 9)], 'PRETO', (q * 42, -36, 42), (90, 0, 0), 24)
        s.tubo([(q * 24, 70, 14), (q * 28, 60, 18), (q * 29, 30, 16)], 2.6, 'METAL'); s.tubo([(q * 24, 70, 14), (q * 26, 64, 16)], 3.6, 'PRETO', res=2)
        s.placa([(-7, 0), (7, 0), (8, 14), (0, 20), (-8, 14)], 1.6, 'METAL', (q * 33, -96, 44), (70, 0, q * 10), .5); s.tubo([(q * 33, -96, 46), (q * 33, -92, 18)], 1.4, 'MAD', res=1)
    s.tubo([(-22, -22, 84), (0, -20, 87), (22, -22, 84)], 2.6, 'DET'); s.tubo([(-23, -58, 82), (0, -60, 85), (23, -58, 82)], 2.6, 'DET')
    s.torno([(4, 0), (4, 5), (2, 8), (0, 8.4)], 'BICO', (0, -58, 87), (0, 0, 0), 20); s.motor(-80, 44, c='DET', esc=.7)
    s.banco('ROSA', 'BRANCO', cinto='PRETO'); s.volante(d='DET')
def _broca(s, y0=84, z=29):
    """a broca (peça que roda no jogo)"""
    L = 44; R0 = 25; s.torno([(R0 * .86, 0), (R0 * .5, L * .5), (3, L * .96), (0, L)], 'METAL', (0, y0, z), (-90, 0, 0), 36); s.torno([(0, L - 7), (5.4, L - 7), (0, L + 5)], 'OURO', (0, y0, z), (-90, 0, 0), 12)
    for h in (0, math.pi):
        n = 72; VV = []; FF = []
        for i in range(n + 1):
            t = i / n; a = h + t * math.tau * 2.2; r0 = R0 * .86 * (1 - t) + 2.4 * t - .6; r1 = r0 + 6.2 * (1 - t) + 1.2; y = y0 + L * t * .97
            for (r, dy) in ((r0, 0), (r1, 1.2), (r1, 3.4), (r0, 5.4)): VV.append((r * math.cos(a), y + dy, z + r * math.sin(a)))
            if i % 9 == 4 and t < .85: s.p(cubo((r1 * math.cos(a), y + 2.4, z + r1 * math.sin(a)), (3, 4.6, 2.6), rot=(0, -math.degrees(a), 0)), 'OURO')
        for i in range(n):
            for j in range(4): FF.append((i * 4 + j, i * 4 + (j + 1) % 4, (i + 1) * 4 + (j + 1) % 4, (i + 1) * 4 + j))
        FF += [(0, 1, 2, 3), tuple(n * 4 + j for j in range(4))]; s.malha(VV, FF, 'DET' if False else 'OURO', 35)
K.broca = _broca
def _lagartas(s, x=41):
    for q in (1, -1):
        cam = [(82 + 14 * math.cos(rd(a)), 18 + 13.5 * math.sin(rd(a))) for a in range(-90, 91, 18)] + [(82 - k * 15, 31.5) for k in range(1, 12)] + [(-88 + 14 * math.cos(rd(a)), 18 + 13.5 * math.sin(rd(a))) for a in range(90, 271, 18)]
        L = [0]; pts = cam + cam[:1]
        for a, b in zip(pts, pts[1:]): L.append(L[-1] + math.dist(a, b))
        N = 52
        for k in range(N):
            d = k / N * L[-1]; i = max(j for j in range(len(cam)) if L[j] <= d); t = (d - L[i]) / (L[i + 1] - L[i]); a, b = pts[i], pts[i + 1]; y, z = a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t; an = math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))
            s.p(cubo((q * x, y, z), (21, 6.6, 2.6), rot=(an, 0, 0)), 'PNEU'); s.p(cubo((q * x, y, z), (17, 2, 5), rot=(an, 0, 0)), 'PRETO')
        for (y, z, r) in [(82, 18, 11.5), (-88, 18, 11.5)] + [(-58 + k * 28, 13.6, 9.6) for k in range(5)]:
            s.torno([(r * .6, -6), (r, -5.4), (r, 5.4), (r * .82, 6), (r * .7, 4), (r * .3, 4.4), (r * .26, 7), (0, 7.4)], 'LARANJA' if r < 11 else 'METAL', (q * (x + 2), y, z), (0, 90 * q, 0), 28); s.torno([(r * .24, 7), (r * .18, 8.6), (0, 9)], 'DET', (q * (x + 2), y, z), (0, 90 * q, 0), 14)
K.lagartas = _lagartas

@kart
def k_diligencia(s):
    """diligência do Xerife: caixa curva de tábuas com filetes, cofre do ouro, rodas de raios, chifres e revólveres-escape"""
    def tab(x, y, z): return 'MADE' if (int((y + 200) / 9) % 2 and z < 57) else None
    c = s.corpo = s.loft([(-98, 36, 20, 60, 5), (-90, 40, 14, 64, 5), (-50, 42, 11, 63, 5), (0, 42, 10, 55, 5), (30, 41, 12, 48, 5), (42, 38, 18, 45, 5)], 'MAD', nu=56, nv=60, pinta=tab, ang=40)
    s.corta(c, s.caixa((0, -20, 84), (66, 96, 136), 9, seg=4), 'MADE')
    s.tubo([s.topo(34 * math.copysign(abs(math.cos(rd(a))) ** .3, math.cos(rd(a))) * 1.0, -20 + 48.6 * math.copysign(abs(math.sin(rd(a))) ** .3, math.sin(rd(a)))) for a in range(0, 360, 12)] , 1.7, 'OURO', res=2)
    b = s.loft([(36, 26, 11, 34, 4), (60, 24, 12, 33, 4), (92, 20, 13, 28, 3.6), (100, 16, 14, 25, 3)], 'MADE', nu=40, nv=26); s.chassis(40, 176)
    for q in (1, -1):
        for (y, zz) in ((-72, 45), (-34, 44)): p = s.lado(q, y, zz); s.caixa((p.x, y, zz), (2.4, 25, 20), 3, 'OURO'); s.caixa((p.x + q * .5, y, zz), (2.4, 21.6, 16.6), 2.6, 'VEL'); [s.tubo([(p.x + q * 1.6, y + d, zz + 8), (p.x + q * 1.6, y + d * 1.4, zz - 8)], .8, 'VERM', res=1, lados=4) for d in (-7, -3.6, 0, 3.6, 7)]
        s.friso([(q, 34, 26), (q, -30, 28), (q, -94, 34)], 1.1, 'OURO', 'lado'); s.friso([(q, 34, 17), (q, -30, 14), (q, -94, 19)], 1.1, 'OURO', 'lado')
        p = s.lado(q, 6, 36); s.torno([(9, 0), (9, 1), (0, 1.3)], 'MADE', (p.x, 6, 36), (0, 90 * q, 0), 28); s.estrela((p.x + q * 1.6, 6, 36), 8, 'OURO', (90, 0, 90), 1.6, 6)
        for k in range(6): a = k * math.tau / 6; s.esf((p.x + q * 1.8, 6 + 8 * math.sin(a), 36 + 8 * math.cos(a)), 1.2, 'OURO', 10, 6)
        for (y, z, R, W, x) in (RF, RT):
            s.tubo([(q * 24, y + 24, z + 4), (q * 30, y, z + 15), (q * 24, y - 24, z + 4)], 2, 'FERR', res=8); s.tubo([(q * 24, y, z), (q * (x - 6), y, z)], 3, 'FERR', res=1); s.tubo([(q * 26, y, z + 14), (q * 27, y, z)], 1.6, 'FERR', res=1)
        # lampiões
        s.tubo([(q * 40, 34, 46), (q * 46, 36, 50)], 1.2, 'OURO', res=2); s.torno([(0, 0), (3, 0), (3.6, 2), (3.4, 9), (4.4, 10), (2, 14), (0, 14.4)], 'OURO', (q * 47, 37, 48), (0, 0, 0), 6); s.torno([(3.7, 2.4), (3.6, 8.6)], 'LUZ', (q * 47, 37, 48), (0, 0, 0), 6)
        # revólveres-escape
        s.torno([(3.2, 0), (3.2, 34), (4, 34.6), (4, 37), (2.4, 37), (2.4, 30), (0, 30)], 'METAL', (q * 24, -78, 14), (90, 0, 0), 20); s.torno([(6.4, 0), (7, 1), (7, 13), (6.4, 14), (0, 14)], 'OURO', (q * 24, -70, 14), (90, 0, 0), 12, 20); s.chama((q * 24, -115, 14), 3, 14)
        # chifres
        s.tubo([(q * 5, 101, 30), (q * 18, 102, 33), (q * 30, 101, 38), (q * 34, 104, 48), (q * 31, 110, 56)], 3.4, 'BRANCO', raios=[1.2, 1.15, .9, .6, .1], res=8); s.torno([(3.9, -2), (4.3, 0), (3.9, 2)], 'OURO', (q * 9, 101.4, 31), (0, 90, 0), 20)
        s.farol(q * 14, 99, 20, 5, aro='OURO'); s.tubo([(q * 40, 32, 57), (q * 41, 10, 66), (q * 40, -40, 70), (q * 39, -92, 72)], 1.2, 'OURO', res=8)
        for y in (10, -40, -92): s.tubo([(q * 40, y, 54), (q * 40.4, y, dict(zip((10, -40, -92), (66, 70, 72)))[y])], 1, 'OURO', res=1)
    s.torno([(6, 0), (6.4, 4), (0, 5)], 'OURO', (0, 100, 30), (-90, 0, 0), 24)
    # crânio de boi entre os chifres
    s.loft([(100, 3, 16, 24, 2.2), (104, 5.4, 18, 38, 2.3), (107, 4, 17, 36, 2.2), (108.6, 2, 18, 30, 2)], 'BRANCO', nu=24, nv=12); [s.esf((q * 3, 107, 31), (1.8, 1.6, 2.2), 'PRETO', 12, 8) for q in (1, -1)]
    # cofre + sacos de ouro
    s.caixa((0, -80, 73), (44, 26, 18), 1.6, 'MADE'); s.torno([(0, -22), (13, -22), (13, 22), (0, 22)], 'MAD', (0, -80, 82), (0, 90, 0), 28)
    for x in (-17, 0, 17): s.torno([(13.3, -2), (13.9, -1.6), (13.9, 1.6), (13.3, 2)], 'OURO', (x, -80, 82), (0, 90, 0), 28); s.caixa((x, -66.8, 73), (3.6, 1.4, 18), .4, 'OURO')
    s.caixa((0, -66, 79), (7, 2.4, 8), .8, 'OURO'); s.cil((0, -64.6, 79), 1.4, 1, 'PRETO', rot=(90, 0, 0), v=12)
    R = random.Random(1)
    for q in (1, -1):
        s.torno([(0, 0), (8, 0), (9.4, 5), (7, 11), (3, 14), (3.4, 17), (0, 16)], 'CART', (q * 31, -72, 64), (0, 0, 0), 18, 60); s.toro((q * 31, -72, 78), 3, .8, 'CORDA', seg=16, ms=6)
    for k in range(14): s.torno([(0, 0), (3, 0), (3, 1), (0, 1)], 'OURO', (R.uniform(-30, 30), R.uniform(-68, -62), 64 + R.uniform(0, 1.5)), (R.uniform(-50, 50), R.uniform(-50, 50), 0), 14)
    # chapéu de xerife no capô
    z = s.topo(0, 68, b).z; s.torno([(0, 0), (11, 0), (17, 1.6), (18, 3), (11, 2), (10, 5), (9, 12), (5, 14), (0, 12)], 'CARNE', (0, 66, z), (0, 0, 0), 32); s.torno([(10.6, 2.4), (10.7, 5), (10, 5.4)], 'LACA', (0, 66, z), (0, 0, 0), 32); s.estrela((0, 76.6, z + 5), 3.6, 'OURO', (80, 0, 0), 1)
    s.banco('MADE', 'OURO', z=22, cinto='CARNE'); s.volante(m='MADE', d='OURO', z=48); s.rodas('madeira', 'MADE', 'OURO')

@kart
def k_trex(s):
    """esqueleto de T-Rex: crânio a sério com fenestras e dentes, vértebras, costelas a envolver o piloto, cauda e bacia"""
    s.M['OSSO'] = s.cor('osso', 'efe3c4', 0, .55); s.M['OSSO2'] = s.cor('osso2', 'cdb98d', 0, .65); s.M['LIMA'] = s.cor('lima', '9dff3a', 0, .3, 3)
    s.chassis(34, 180); s.caixa((0, -26, 14), (40, 70, 12), 4, 'CARB'); s.tubo([(0, 80, 20), (0, 40, 14), (0, 10, 12)], 4, 'PRETO')
    # crânio
    cr = s.loft([(64, 13, 28, 52, 2.6), (74, 20, 26, 62, 2.6), (86, 20, 29, 63, 2.7), (98, 15, 31, 57, 2.8), (112, 13, 32, 52, 2.9), (126, 11, 33, 48, 2.7), (133, 6, 35, 44, 2.3)], 'OSSO', nu=44, nv=44, bojos=((84, 3, 2, 7),), add=False)
    for q in (1, -1):
        s.corta(cr, esfera((q * 22, 84, 51), (12, 6, 6.4)), 'PRETO'); s.corta(cr, esfera((q * 18, 99, 45), (12, 6, 5), rot=(0, 0, 0)), 'PRETO'); s.corta(cr, esfera((q * 22, 72, 44), (12, 4, 7.4)), 'PRETO'); s.corta(cr, esfera((q * 6, 131, 45), (3, 4, 2.6)), 'PRETO')
    s.corta(cr, s.caixa((0, 100, 28), (16, 80, 12), 4), 'OSSO2'); s.corpo = s.p(cr, None, 50)
    mx = s.loft([(66, 14, 22, 32, 2.6), (80, 15, 16, 24, 2.7), (100, 12.5, 14, 21, 2.8), (118, 10, 15, 22, 2.7), (128, 6, 17, 23, 2.4)], 'OSSO', nu=36, nv=30, add=False); s.corta(mx, s.caixa((0, 100, 24), (13, 80, 10), 4), 'OSSO2'); s.p(mx, None, 50)
    for q in (1, -1):
        s.esf((q * 16, 84.5, 51), (3, 3.4, 3.4), 'LIMA', 16, 10); s.caixa((q * 18.6, 83, 59), (6, 17, 3.6), 1.6, 'OSSO', rot=(-12, q * 18, -q * 10))
        s.tubo([(q * 17, 70, 30), (q * 18, 68, 38)], 3, 'OSSO2', res=2)
        for k in range(9):
            y = 92 + k * 4.5; w = 13.6 - k * .62; h = (7, 9, 11, 9, 8, 10, 8, 6, 5)[k]; s.torno([(1.9, -2), (1.7, 0), (1.1, h * .55), (0, h)], 'BRANCO', (q * w, y, 33.4), (172, 0, 0), 9)
            if k < 8: s.torno([(1.6, -2), (1.4, 0), (.9, h * .4), (0, h * .8)], 'BRANCO', (q * (w - 2.4), y + 2, 20.5), (-6, 0, 0), 8)
    # coluna: vértebras com apófises, do crânio à cauda (passa por baixo do piloto e sobe atrás)
    cam = [(64, 40), (50, 34), (36, 26), (22, 19), (-64, 30), (-74, 38), (-84, 44), (-94, 48), (-104, 52), (-113, 57), (-121, 63), (-127, 70)]
    for i, (y, z) in enumerate(cam):
        e = 1 if i < 8 else 1 - (i - 7) * .13; s.torno([(0, -4.6 * e), (4.6 * e, -4.4 * e), (3.4 * e, 0), (4.6 * e, 4.4 * e), (0, 4.6 * e)], 'OSSO', (0, y, z), (90 - (10 if y > 0 else 25), 0, 0), 14)
        s.placa([(-2.6 * e, 0), (2.6 * e, 0), (1.4 * e, 11 * e), (-2.4 * e, 12 * e)], 2 * e, 'OSSO', (0, y, z + 2), (90, 0, 90), .7)
        for q in (1, -1): s.tubo([(q * 3 * e, y, z), (q * 9 * e, y - 1, z + 2 * e)], 1.6 * e, 'OSSO2', raios=[1.2, .6], res=2, lados=4)
    # costelas a abraçar o lugar
    for k in range(6):
        y = 18 - k * 14; a = 1 - .05 * abs(k - 2.5)
        for q in (1, -1): s.tubo([(q * 6, y, 11), (q * 22, y, 9), (q * 34 * a, y - 1, 20), (q * 36 * a, y - 3, 36), (q * 29 * a, y - 5, 48 * a)], 2.7, 'OSSO', raios=[1.1, 1.2, 1.1, .9, .35], res=8); s.esf((q * 6, y, 11), 3.4, 'OSSO2', 12, 8)
    for q in (1, -1):
        s.tubo([(q * 40, 24, 13), (q * 43, -10, 12), (q * 40, -48, 14)], 2.4, 'OSSO', res=6); s.esf((q * 40, 25, 13), 3.6, 'OSSO', 14, 8); s.esf((q * 40, -49, 14), 3.6, 'OSSO', 14, 8); s.tubo([(q * 42, 22, 9.6), (q * 45, -10, 8.6), (q * 42, -46, 10)], .8, 'LIMA', res=6)
        # bacia e fémures = suspensão; bracinhos à frente
        s.placa([(-12, 0), (10, -2), (16, 8), (4, 18), (-12, 15), (-18, 6)], 3.4, 'OSSO', (q * 13, -70, 36), (90, q * 12, 90), 1.4)
        for (y, z, R, W, x) in (RF, RT):
            s.tubo([(q * 14, y - 2, z + 16), (q * 20, y, z + 8), (q * (x - 9), y, z)], 3.2, 'OSSO', raios=[1.3, .85, 1.3], res=5); s.esf((q * 14, y - 2, z + 16), 4.8, 'OSSO', 14, 10); s.esf((q * (x - 9), y, z), 4.6, 'OSSO', 14, 10)
            s.tubo([(q * 12, y - 9, z), (q * (x - 9), y, z - 2)], 1.6, 'METAL', res=1)
        s.tubo([(q * 15, 48, 30), (q * 24, 54, 34), (q * 25, 66, 38)], 1.9, 'OSSO', res=4); [s.torno([(1, 0), (.7, 3), (0, 6)], 'OSSO2', (q * 25 + d, 66, 38), (-70, 0, 0), 8) for d in (-1.6, 1.6)]
        s.escape([(q * 16, -84, 16), (q * 16, -100, 17), (q * 16, -108, 19)], 4, 'METAL'); s.torno([(3.4, .9), (0, 1.1)], 'LIMA', (q * 16, -112.4, 20), (76, 0, 0), 18)
    s.motor(-80, 24, c='LIMA', esc=.72); s.banco('CARB', 'LIMA', cinto='OSSO'); s.volante(d='LIMA', m='OSSO2'); s.rodas('osso', 'OSSO', 'LIMA')

@kart
def k_colegio(s):
    """o kart do Colégio: autocarro azul de curso com lápis-para-choques, mochila, quadro de ardósia, livros e réguas"""
    c = s.corpo = s.loft([(-104, 34, 14, 36, 3.4), (-96, 43, 10, 44, 3.6), (-66, 46, 8, 46, 3.6), (-28, 44, 7, 39, 3.8), (14, 43, 7, 37, 3.8), (52, 41, 8, 36, 3.4), (84, 35, 10, 32, 3), (102, 24, 13, 26, 2.7)], nu=60, nv=80, bojos=((RF[0], 5, 10, 25), (RT[0], 5, 10, 29)))
    s.arcos(vivo='DET'); s.cockpit(borda='DET'); s.chassis()
    def lapis(a, b, r, cor='MOST'):
        a, b = V(a), V(b); d = b - a; e = [math.degrees(t) for t in d.to_track_quat('Z', 'Y').to_euler()]; L = d.length
        s.torno([(r, 0), (r, L * .8)], cor, a, e, 6, 10); s.torno([(r, L * .8), (r * .32, L * .95)], 'PALHA', a, e, 6, 10); s.torno([(r * .32, L * .95), (0, L)], 'PRETO', a, e, 8); s.torno([(0, -r * 1.7), (r * .8, -r * 1.6), (r, -r * .8), (r, 0)], 'ROSA', a, e, 16); s.torno([(r * 1.06, -r * .9), (r * 1.1, 0), (r * 1.06, r * .8)], 'METAL', a, e, 16)
    lapis((-42, 107, 13), (46, 107, 13), 4.4); lapis((40, -110, 15), (-44, -110, 15), 4.4, 'VERM')
    for q in (1, -1):
        s.tubo([(q * 22, 98, 15), (q * 22, 106, 13)], 1.6, 'METAL', res=1); s.tubo([(q * 22, -100, 16), (q * 22, -109, 15)], 1.6, 'METAL', res=1)
        s.farol(q * 25, s.frente(q * 25, 26).y - .4, 26, 5.6, aro='DET', rot=(-86, 0, -q * 12)); s.farol(q * 30, -101, 35, 4.2, 'FAROLIN', 'DET', rot=(90, 0, 0), fundo=2)
        # régua como saia lateral, com traços
        s.caixa((q * 49, -4, 10), (2, 84, 9), .5, 'PALHA'); [s.caixa((q * 50.1, -44 + k * 4, 12.8 - (0 if k % 5 == 0 else .8)), (.5, .6, 3.6 if k % 5 == 0 else 2), .1, 'PRETO', seg=1) for k in range(21)]
        # canetas-escape
        s.torno([(3.6, 0), (3.6, 24), (4.6, 26), (4.6, 34), (3.6, 34), (3.4, 28), (0, 28)], ('AZUL', 'VERM')[q > 0], (q * 14, -84, 13), (92, 0, 0), 20); s.chama((q * 14, -119, 12), 3.2, 12)
        lapis((q * 21, -92, 42), (q * 23, -100, 92), 2.6, 'MOST'); s.tubo([(q * 22, -30, 38), (q * 23, -62, 60), (q * 20, -70, 40)], 1.9, 'DET', res=6)
        s.friso([(q, 38, 27), (q, 10, 24), (q, -44, 27)], 1.3, 'DET', 'lado')
    # emblema ITM no capô (letras em relevo)
    def letra(P, x, y):
        for (a, b) in P: 
            A = s.topo(x + a[0], y + a[1]) + V((0, 0, 1.2)); B = s.topo(x + b[0], y + b[1]) + V((0, 0, 1.2)); s.tubo([A, B], 1.9, 'BRANCO', res=1, lados=5)
    # visto de frente: X cresce para a esquerda de quem vê o kart pela frente, por isso escreve-se para quem conduz
    letra([((0, -6), (0, 6))], -15, 40); letra([((0, -6), (0, 6)), ((-5, 6), (5, 6))], -4, 40); letra([((-5, -6), (-5, 6)), ((-5, 6), (0, 0)), ((0, 0), (5, 6)), ((5, 6), (5, -6))], 11, 40)
    z = s.topo(0, 78).z; 
    for k, (m, r, w) in enumerate((('VERM', 8, 32), ('PIMENTO', -6, 29), ('MOST', 14, 26))):
        zz = z + 2.4 + k * 5; s.caixa((0, 78, zz), (w, 22, 4.6), .8, m, (0, 0, r)); s.caixa((.8, 78, zz), (w, 20.6, 3.2), .3, 'BRANCO', (0, 0, r), 1)
    s.esf((0, 78, z + 26), 9, 'AZUL', 28, 18); s.toro((0, 78, z + 26), 10.4, .8, 'OURO', (70, 20, 0), 32, 6); s.torno([(6, 0), (5, 1.6), (1.4, 2.4), (1.2, 7), (0, 7)], 'OURO', (0, 78, z + 15), (0, 0, 0), 20)
    for (a, b, sz) in ((60, 20, 4.6), (100, 44, 3.6), (30, -20, 4), (140, 0, 5), (-40, 30, 4.4), (200, 30, 4)): ca = V((math.cos(rd(a)) * math.cos(rd(b)), math.sin(rd(a)) * math.cos(rd(b)), math.sin(rd(b)))); s.esf(V((0, 78, z + 26)) + ca * 7.6, sz * .62, 'PIMENTO', 12, 8)
    # quadro de ardósia = aileron, com giz e contas
    s.caixa((0, -102, 80), (88, 3.4, 34), 1, 'MAD', rot=(12, 0, 0)); s.caixa((0, -101.6, 80), (81, 4.4, 27), .4, 'PIMENTO' if False else s.cor('ardosia', '1f4a38', 0, .8), rot=(12, 0, 0), seg=1); s.caixa((0, -97, 63.6), (70, 6, 1.6), .5, 'MAD', rot=(12, 0, 0))
    def giz(P, x, zc, y=-99.2, m='BRANCO', f=1): [s.tubo([(f * (x + a[0]), y + (zc + a[1] - 80) * -.21, zc + a[1]), (f * (x + b[0]), y + (zc + b[1] - 80) * -.21, zc + b[1])], .75, m, res=1, lados=4) for a, b in P]
    I_ = [((0, -8), (0, 8))]; T_ = [((0, -8), (0, 8)), ((-6, 8), (6, 8))]; M_ = [((-6, -8), (-6, 8)), ((-6, 8), (0, 0)), ((0, 0), (6, 8)), ((6, 8), (6, -8))]
    for y, f in ((-99.2, -1), (-104.2, 1)): giz(I_, -18, 80, y, f=f); giz(T_, -5, 80, y, f=f); giz(M_, 13, 80, y, f=f)
    for (x, m) in ((-18, 'BRANCO'), (-8, 'ROSA'), (6, 'MOST')): s.cil((x, -96, 65.4), 1, 7, m, rot=(0, 90, 0), v=10)
    # mochila atrás do banco
    s.caixa((0, -72, 56), (30, 18, 34), 7, 'VERM', seg=5); s.caixa((0, -82, 50), (22, 7, 18), 3.4, 'VERM', seg=4); s.tubo([(-9, -85.6, 56), (9, -85.6, 56)], .7, 'OURO', res=1); s.tubo([(-6, -74, 72), (0, -74, 78), (6, -74, 72)], 1.6, 'PRETO')
    s.retrovisores(20, 46, 26, 'DET'); s.banco('BANCO', 'DET', cinto='DET'); s.volante(d='DET'); s.rodas('cinco', 'DET', 'CORPO')
