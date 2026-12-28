from nucleo import *
TINTA = {}
F = {}
def kart(f): F[f.__name__[2:]] = f; return f
def fazer(k): s = K(k); F[k](s); return s

@kart
def k_jdm(s):
    """coupé japonês largo: capô com entradas, faróis redondos quádruplos, aileron duplo, motor à vista"""
    risca = lambda x, y, z: 'DET' if 5.5 < abs(x) < 11.5 and (z > 14 if y > 0 else z > 24) else None
    c = s.corpo = s.loft([(-106, 40, 13, 34, 3.6), (-98, 45, 9, 41, 3.6), (-68, 47, 8, 42, 3.4), (-30, 45, 7, 38, 3.6), (10, 44, 7, 37, 3.6), (45, 45, 7, 34, 3.4), (80, 45, 7, 29, 3.4), (98, 42, 8, 24, 3.4), (106, 36, 10, 20, 3)],
                         bojos=((RF[0], 5, 7.5, 27), (RT[0], 6, 9, 31)), pinta=risca, nu=64, nv=84)
    s.arcos(vivo='PRETO'); s.cockpit(); s.chassis()
    s.corta(c, s.caixa((0, 108, 13), (56, 14, 8), 2.4)); s.corta(c, s.caixa((0, -110, 30), (66, 10, 9), 3))
    for k in range(3): s.cil((0, 101.5, 10.6 + k * 2.4), .5, 54, 'METAL', rot=(0, 90, 0), v=8)
    for q in (1, -1):
        for x in (24, 34): p = s.frente(q * x, 22.5); s.farol(q * x, p.y - 1, 22.5, 4 if x == 24 else 4.4, rot=(-80, 0, -q * (x - 20) * .9))
        for x in (17, 28): s.farol(q * x, -105.6, 30, 3.7, 'FAROLIN', 'PRETO', rot=(90, 0, 0), fundo=2)
        s.caixa((q * 13, 74, s.topo(q * 13, 74).z - .4), (8, 16, 2.4), 1, 'CARB', rot=(-7, 0, 0))
        for k in range(4): s.caixa((q * 13, 68.5 + k * 4, s.topo(q * 13, 68 + k * 4).z + .8), (7, 1.2, 1.4), .4, 'PRETO', rot=(-35, 0, 0))
        s.friso([(q, 34, 33), (q, 34, 12)], .45, 'PRETO', 'lado'); s.friso([(q, -28, 35), (q, -28, 12)], .45, 'PRETO', 'lado'); s.friso([(q, 34, 30), (q, 0, 31), (q, -28, 32)], .5, 'PRETO', 'lado')
        s.caixa((q * 47, -4, 7), (6, 82, 4), 1.4, 'CARB'); s.tubo([(q * 49.6, -44, 8.4), (q * 49.8, 36, 8.4)], .7, 'NEON', res=2)
        p = s.lado(q, 2, 22); s.torno([(8.5, 0), (8.5, .7), (0, .9)], 'BRANCO', (p.x, 2, 22), (0, 90 * q, 0), 32)
        for k in range(2): s.placa([(-1.6, -5), (1.6, -5), (1.6, 5), (-1.6, 5)], .5, 'PRETO', (p.x + q * 1, 5 - k * 6, 22), (90, 0, 90))
        s.escape([(q * 20, -88, 12), (q * 20, -102, 13), (q * 20, -110, 13.6)], 3.4, 'METAL')
        s.escape([(q * 26, -88, 12), (q * 27.5, -102, 13), (q * 28, -110, 13.6)], 3.0, 'METAL')
    s.friso([(-32, 40), (-28, 38), (0, 37), (28, 38), (32, 40)], .5, 'PRETO'); 
    for q in (1, -1): s.friso([(q * 32, 40), (q * 29, 80), (q * 26, 96)], .5, 'PRETO')
    s.corta(c, s.caixa((0, -84, 50), (40, 26, 34), 4)); s.motor(-84, 38, c='DET', esc=.85)
    s.splitter(105, 90, 5.4); s.difusor(-106, 62, 7)
    s.asa(-104, 72, 86, 17, 'CORPO', 'DET', 10, (-97, 40), 'PRETO', 14)
    s.tubo([(-19, -56, 38), (-18, -57, 60), (-12, -58, 67), (12, -58, 67), (18, -57, 60), (19, -56, 38)], 2, 'METAL')
    s.retrovisores(18, 46, 27); s.banco(); s.volante(); s.rodas('malha', 'OURO', 'PRETO')

@kart
def k_banana(s):
    """banana descascada: corpo com arestas de banana, três cascas abertas atrás, cabo e olhos com óculos"""
    def pele(x, y, z): return 'PAO2' if y < -52 else None
    s.M['PAO2'] = s.cor('polpa', 'fff0b8', 0, .6); s.M['MANCHA'] = s.cor('mancha', '9a6420', 0, .6); s.M['VERDE'] = s.cor('talo', '7f9a2e', 0, .6)
    n = 40; nv = 70; VV = []; FF = []
    S = [(-100, 8, 36), (-94, 20, 37), (-74, 29, 34), (-40, 33, 27), (0, 33, 23.5), (40, 29, 24), (72, 22, 29), (92, 13, 37), (102, 6.5, 44), (108, 5.5, 50)]
    A = np.array(S, float); ys = np.linspace(-100, 108, nv + 1); w = pchip(A[:, 0], A[:, 1], ys); zc = pchip(A[:, 0], A[:, 2], ys)
    for i, y in enumerate(ys):
        for j in range(n):
            a = j * math.tau / n + .1; k = 1 + .055 * math.cos(5 * (a - math.pi / 2)); r = w[i] * k; VV.append((r * math.cos(a), y, zc[i] + r * .8 * math.sin(a)))
    for i in range(nv):
        for j in range(n): FF.append((i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j))
    FF += [tuple(range(n)), tuple(range(nv * n, nv * n + n))]
    c = s.corpo = s.malha(VV, FF, 'CORPO', 60, add=False); s.pinta(c, pele); s.p(c, None, 60)
    s.cockpit(comp=66, y=-24, larg=36, borda='VERDE'); s.chassis(46, 176); R = random.Random(4)
    for k in range(46):
        a = rd(R.uniform(-15, 195)); y = R.uniform(-48, 92); h, nn = s.raio(c, (150 * math.cos(a), y, 27 + 150 * math.sin(a)), (-math.cos(a), 0, -math.sin(a)))
        if h is None or (abs(h.x) < 21 and -60 < y < 14): continue
        o = esfera((0, 0, 0), (R.uniform(.8, 2.1), R.uniform(1.2, 3.6), .35), 10, 6); o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = nn.to_track_quat('Z', 'Y'); o.location = h; bpy.context.view_layer.update(); s.p(o, 'MANCHA', 60)
    s.torno([(5.8, 0), (6.4, 3), (5.2, 9), (5.6, 14), (4.6, 16), (0, 15.4)], 'VERDE', (0, 106, 48.5), (-38, 0, 0), 14)
    # cascas abertas para trás (lóbulos que se enrolam)
    for ang, comp in ((90, 60), (155, 54), (25, 54), (205, 40), (-25, 40)):
        P = []; Q = []; m = 14; u = V((math.cos(rd(ang)), 0, math.sin(rd(ang)))); t = V((-u.z, 0, u.x)); b = V((0, -48, 28)) + u * 26
        for i in range(m + 1):
            k = i / m; cur = b + V((0, -1, 0)) * comp * .75 * math.sin(k * 1.7) + u * (comp * .62 * k ** 1.7) + V((0, 0, -7 * k ** 5)); lg = 14 * (1 - k ** 2.2) + 1.6
            for j in range(5): v = j / 2 - 1; P.append(cur + t * lg * v - u * (3.2 * v * v * (1 - k)))
        for i in range(m):
            for j in range(4): Q.append((i * 5 + j, i * 5 + j + 1, (i + 1) * 5 + j + 1, (i + 1) * 5 + j))
        o = s.malha(P, Q, 'CORPO', 60, add=False); md = o.modifiers.new('s', 'SOLIDIFY'); md.thickness = 2.4; subsurf(o, 1); aplicar(o); s.p(o, None, 60)
    # cara: olhos grandes com óculos de sol levantados
    for q in (1, -1):
        p = s.topo(q * 9.5, 74); s.esf((q * 9.5, 75, p.z + 1), (7, 6, 7.4), 'BRANCO'); s.esf((q * 9.8, 79.4, p.z + 1.6), (4, 2.6, 4.6), 'PRETO', 18, 12); s.esf((q * 9.8 + 1.4, 81.6, p.z + 3.6), 1.1, 'BRANCO', 8, 6)
        s.caixa((q * 9.7, 73, p.z + 9.5), (15, 3, 8.5), 2.4, 'LACA', rot=(-50, 0, 0)); s.tubo([(q * 16, 72, p.z + 9), (q * 21, 62, p.z + 1), (q * 21, 52, p.z - 2)], 1.1, 'LACA')
    s.tubo([(-4, 73, s.topo(0, 74).z + 9.6), (4, 73, s.topo(0, 74).z + 9.6)], 1.2, 'LACA', res=2)
    # 28/12: sorriso aberto COLADO à casca (antes era um tubo solto à frente da banana)
    s.M['BOCA'] = s.cor('boca', '4a1420', 0, .5); s.M['LINGUA'] = s.cor('lingua', 'e8556a', 0, .4)
    def na_casca(x, z, f): h, nn = s.raio(c, (x, 300, z), (0, -1, 0)); return h + nn * f
    def tira_boca(cima, baixo, larg, f, m, nu=20, nv=5):
        P = [na_casca(larg * (i / nu * 2 - 1), cima(i / nu * 2 - 1) + (baixo(i / nu * 2 - 1) - cima(i / nu * 2 - 1)) * j / nv, f) for i in range(nu + 1) for j in range(nv + 1)]
        o = s.malha(P, [(i * (nv + 1) + j, i * (nv + 1) + j + 1, (i + 1) * (nv + 1) + j + 1, (i + 1) * (nv + 1) + j) for i in range(nu) for j in range(nv)], None, 60, add=False); md = o.modifiers.new('s', 'SOLIDIFY'); md.thickness = .8; md.offset = 0; aplicar(o); s.p(o, m, 60)
    sup = lambda u: 31.5 + 4.5 * u * u; inf = lambda u: sup(u) - 7.2 * (1 - u * u) - .3
    tira_boca(sup, inf, 11, .3, 'BOCA'); tira_boca(lambda u: sup(u * .86) - .2, lambda u: sup(u * .86) - 2.3 * (1 - abs(u) ** 4) - .2, 9.4, .7, 'BRANCO'); tira_boca(lambda u: inf(u * .5) + 2.6 * (1 - u * u) + .3, lambda u: inf(u * .5) + .3, 5.4, .7, 'LINGUA')
    s.tubo([na_casca(11 * u, sup(u), .5) for u in np.linspace(-1, 1, 15)], .8, 'MANCHA', res=2); [s.esf(na_casca(q * 11.4, 36.3, .3), 1.5, 'MANCHA', 10, 8) for q in (1, -1)]
    # cacho de bananas pequenas = escapes; braços de suspensão
    for q in (1, -1):
        for (y, z, R, W, x) in (RF, RT):
            for dy in (9, -9): s.tubo([(q * 14, y + dy, z + 4), (q * (x - 8), y, z)], 1.5, 'METAL', res=2)
            s.tubo([(q * 20, y + 4, z + 15), (q * (x - 8), y, z + 4)], 2.4, 'OURO', res=2)
        for k in range(3): s.tubo([(q * (31 + k * 5), 8, 12 + k), (q * (33 + k * 5.4), -14, 8.6 + k * .5), (q * (34 + k * 5.4), -34, 14 + k * 2)], 4.4, 'CORPO', raios=[.35, 1, .5], res=6, lados=5); s.cil((q * (31 + k * 5), 9.6, 12.8 + k), 1.7, 4, 'MANCHA', rot=(110, 0, 0), v=8)
        s.escape([(q * 12, -78, 14), (q * 13, -96, 15), (q * 13, -106, 17)], 3.6, 'OURO')
    s.splitter(92, 60, 7, 'DET', 12); s.banco(cinto='MANCHA', vivo='CORPO'); s.volante(d='CORPO'); s.rodas('cinco', 'OURO', 'MANCHA')

@kart
def k_dragao(s):
    """dragão deitado: cabeça a sério com maxilar, escamas dorsais, asas de membrana, cauda com ponta"""
    barriga = lambda x, y, z: 'MEMB' if z < 15 else None
    c = s.corpo = s.loft([(-100, 14, 15, 32, 2.4), (-88, 34, 9, 42, 2.6), (-62, 43, 7, 45, 2.6), (-24, 39, 6, 37, 2.8), (14, 36, 6, 35, 2.7), (44, 38, 6, 36, 2.5), (66, 30, 8, 38, 2.3), (80, 20, 14, 42, 2.2), (92, 15, 22, 46, 2.1)],
                         bojos=((RF[0], 5, 11, 25), (RT[0], 5, 9, 29)), pinta=barriga, nu=56, nv=76)
    s.arcos(vivo='ESC'); s.cockpit(borda='OURO'); s.chassis()
    # cabeça: crânio, focinho, maxilar aberto
    cab = s.loft([(84, 13, 28, 54, 2.3), (94, 18, 29, 61, 2.4), (104, 17, 32, 59, 2.6), (116, 13, 35, 51, 2.8), (128, 11, 36, 48, 2.8), (135, 7, 37, 45, 2.4)], nu=36, nv=30, bojos=((100, 4, 1, 7), (129, 2.6, 1, 4)))
    s.loft([(88, 12, 21, 32, 2.4), (104, 13, 18, 27, 2.6), (120, 10, 19, 26, 2.6), (130, 6, 21, 27, 2.4)], 'CORPO', 28, 20)
    s.esf((0, 108, 30), (9, 20, 5), 'VEL', 20, 10); s.tubo([(0, 100, 29), (0, 120, 28.5), (0, 134, 27), (3, 142, 29)], 2, 'GEMA', raios=[1.6, 1.3, .8, .3])
    for q in (1, -1):
        p, _ = s.raio(cab, (q * 100, 109, 54), (-q, 0, 0)); p = p or V((q * 12, 109, 54))
        s.esf((p.x * .9, 109, 53), (4.2, 5, 4), 'OLHO_AM', rot=(0, 0, q * 20)); s.esf((p.x * .9 + q * 2.8, 111, 53), (1.6, 1.3, 3.4), 'PRETO', 10, 8); s.caixa((p.x * .92, 109, 57.6), (9, 13, 3.4), 1.5, 'ESC', rot=(-16, q * 24, -q * 12))
        s.tubo([(q * 9, 95, 58), (q * 15, 86, 68), (q * 16, 74, 76), (q * 13, 64, 87)], 3.4, 'OURO', raios=[1.3, 1.1, .75, .1]); s.tubo([(q * 15, 95, 48), (q * 23, 88, 51), (q * 29, 78, 56)], 2.4, 'OURO', raios=[1.2, .9, .1])
        s.esf((q * 5, 133.5, 45.5), (1.9, 2.4, 1.6), 'PRETO', 10, 8)
        for k in range(7):
            y = 98 + k * 5; h = 5.4 if k == 5 else 3.6; w = 14.2 - max(0, k - 1) * 1.05
            s.torno([(1.5, 0), (1.1, h * .5), (0, h)], 'BRANCO', (q * w * .8, y, 36), (180, 0, 0), 8); s.torno([(1.3, 0), (.9, 1.8), (0, 3.4)], 'BRANCO', (q * w * .74, y - 1, 26), (0, 0, 0), 8)
        # barbatana da face
        s.placa([(0, 0), (6, 13), (0, 10), (-2, 17), (-7, 10), (-10, 11), (-8, 0)], 1.2, 'MEMB', (q * 16, 90, 42), (70, 0, 90 + q * 30))
        # asa: braço, dedos e membrana côncava
        O = V((q * 25, -58, 44)); W1 = V((q * 41, -70, 84)); D = [V((q * 88, -78, 96)), V((q * 90, -100, 74)), V((q * 72, -112, 56)), V((q * 36, -100, 46))]
        s.tubo([O, V((q * 30, -62, 64)), W1], 3, 'ESC', raios=[1.2, 1, .9]); s.torno([(1.8, 0), (1.2, 4), (0, 9)], 'OURO', W1, (0, q * 12, 0), 10)
        for d in D[:3]: s.tubo([W1, (W1 + d) / 2 + V((0, 0, 4)), d], 1.7, 'ESC', raios=[1.2, .9, .3])
        VV = []; FF = []; m = 8; arestas = [W1] + []; dedos = D + [O]
        for a, b in zip(dedos, dedos[1:]):
            b0 = len(VV)
            for i in range(m + 1):
                k = i / m
                for j in range(m + 1):
                    u = j / m; e = a.lerp(b, u); pt = W1.lerp(e, k * (1 - .2 * math.sin(math.pi * u) * k)); pt = pt + V((0, 0, 4 * math.sin(math.pi * k) * (1 - math.sin(math.pi * u) * .8))) + V((0, 5 * math.sin(math.pi * u) * k, 0)); VV.append(pt)
            for i in range(m):
                for j in range(m): FF.append((b0 + i * (m + 1) + j, b0 + i * (m + 1) + j + 1, b0 + (i + 1) * (m + 1) + j + 1, b0 + (i + 1) * (m + 1) + j))
        o = s.malha(VV, FF, 'MEMB', 70, add=False); md = o.modifiers.new('s', 'SOLIDIFY'); md.thickness = .9; aplicar(o); s.p(o, None, 70)
        # escamas em fiadas nos flancos
        for f in range(3):
            for k in range(7):
                y = 36 - k * 9.4 - (f % 2) * 4.7; z = 29 - f * 5.4; p = s.lado(q, y, z)
                s.esf((p.x - q * .6, y, z), (1.5, 5.6, 4), 'ESC', 14, 8, rot=(24, q * -14, 0))
        s.escape([(q * 18, -86, 18), (q * 18, -100, 19), (q * 18, -108, 20)], 4, 'OURO'); s.chama((q * 18, -112, 20.6), 3.4, 15)
    # espinhos do dorso e cauda
    for (y, h) in ((78, 9), (66, 10), (54, 10), (42, 9), (30, 7)): p = s.topo(0, y); s.placa([(-6, -2), (5, -2), (-4, h)], 2.6, 'OURO', (0, y, p.z), (90, 0, 90), .9)
    cd = [(0, -92, 28), (0, -108, 31), (2, -122, 42), (0, -126, 58), (-6, -120, 70)]; s.tubo(cd, 9, 'CORPO', raios=[1.25, .95, .7, .5, .3], lados=9, res=10)
    s.placa([(-9, -3), (0, 15), (9, -3), (0, 2)], 3, 'OURO', (-9, -116, 76), (30, -40, 20), 1)
    for (y, z, h, r) in ((-100, 38, 8, 10), (-113, 43, 7, 40), (-124, 52, 6, 80)): s.placa([(-4, -2), (4, -2), (-3, h)], 2.2, 'OURO', (0, y, z), (90 + 0, r * 0 , 90), .7)
    s.banco('VEL', 'OURO'); s.volante(d='OURO'); s.rodas('cinco', 'OURO', 'GEMA')

@kart
def k_coroa(s):
    """o Kart da Coroa: roadster preto lacado com filetes de ouro, grelha com coroa, V8 dourado e coroa atrás do piloto"""
    s.M['CORPO'] = s.M['CORPO']
    c = s.corpo = s.loft([(-108, 34, 16, 33, 3), (-100, 43, 10, 41, 3), (-70, 46, 7, 45, 3), (-30, 42, 7, 38, 3.2), (12, 41, 7, 37, 3.2), (48, 41, 7, 36, 3), (82, 37, 8, 32, 2.9), (102, 28, 10, 27, 2.7), (112, 17, 13, 22, 2.4)],
                         bojos=((RF[0], 7, 12, 24), (RT[0], 8, 12, 29)), nu=64, nv=90)
    s.arcos(vivo='OURO'); s.cockpit(borda='OURO'); s.chassis()
    s.corta(c, s.caixa((0, 112, 17), (34, 22, 12), 5)); p = 103
    for k in range(9): s.tubo([((k - 4) * 3.6, 105, 11.6), ((k - 4) * 3.6, 107.5, 17), ((k - 4) * 3.6, 104, 23)], .8, 'OURO', res=3)
    s.tubo([(17 * math.copysign(abs(math.cos(rd(a))) ** .5, math.cos(rd(a))), 105 + 1.5 * math.sin(rd(a)) * 0, 17.2 + 6.6 * math.copysign(abs(math.sin(rd(a))) ** .5, math.sin(rd(a)))) for a in range(0, 361, 15)], 1.3, 'OURO', res=2)
    z = s.topo(0, 96).z; s.coroa((0, 95, z), 6.5, 9, rot=(-10, 0, 0))
    s.friso([(0, 22), (0, 88)], 1, 'OURO')
    for q in (1, -1): s.friso([(q * 14, 18), (q * 13, 60), (q * 9, 92)], .7, 'OURO'); s.friso([(q * 14, -103), (q * 16, -74), (q * 22, -60)], .7, 'OURO')
    for q in (1, -1):
        p = s.frente(q * 33, 27); s.farol(q * 33, p.y - .5, 27, 6.2, aro='OURO', rot=(-84, 0, -q * 8)); s.farol(q * 22.5, s.frente(q * 22.5, 20).y, 20, 3, 'LUZ', 'OURO')
        s.friso([(q, 38, 26), (q, 10, 24), (q, -34, 27)], 1, 'OURO', 'lado'); s.tubo([(q * 46, 40, 7), (q * 48, 0, 6.5), (q * 46, -46, 8)], 3, 'LACA', res=8); s.tubo([(q * 49, 38, 8.4), (q * 51, 0, 7.8), (q * 49, -44, 9.4)], .8, 'NEON', res=6)
        for k in range(3): r = 13 - k * 3; s.escape([(q * 20, 34 - k * 9, 26), (q * 44, 30 - k * 9, 25), (q * 49, 20 - k * 8, 19 - k), (q * (50 + k), -34 + k * 2, 15 + k * 4)], 2, 'OURO', 1.2)
        s.farol(q * 30, -106, 30, 4.4, 'FAROLIN', 'OURO', rot=(90, 0, q * 8), fundo=3); s.farol(q * 20, -107.6, 28, 3, 'FAROLIN', 'OURO', rot=(90, 0, 0), fundo=3)
        for k in range(4): s.caixa((q * 23, 52 + k * 7, s.topo(q * 23, 52 + k * 7).z + .3), (9, 2.2, 1.4), .6, 'OURO', rot=(-20, 0, 0))
        s.tubo([(q * 40, -62, 50), (q * 42, -84, 58), (q * 38, -108, 62), (q * 30, -118, 72)], 2, 'OURO', raios=[1.4, 1.2, .9, .2]); 
        s.escape([(q * 10, -92, 14), (q * 10, -106, 15), (q * 10, -114, 16)], 4, 'OURO')
    s.corta(c, s.caixa((0, -86, 52), (34, 28, 34), 5)); s.motor(-86, 42, 'OURO', 'LACA', .9)
    s.tubo([(-21, -58, 40), (-21, -60, 62), (-13, -61, 72), (13, -61, 72), (21, -60, 62), (21, -58, 40)], 2.2, 'OURO'); s.coroa((0, -62, 72), 11, 14)
    s.estrela((0, -110, 31), 5, 'OURO', (90, 0, 180)); s.splitter(110, 82, 6, 'OURO', 18); s.difusor(-108, 60, 7)
    s.retrovisores(20, 47, 27, 'OURO'); s.banco('VEL', 'OURO', alto=40, cinto='OURO'); s.volante(m='LACA', d='OURO'); s.rodas('ouro', 'OURO', 'GEMA')

@kart
def k_ninja(s):
    """coupé furtivo facetado, máscara com olhos néon, katanas atrás, faixa hachimaki, shurikens nas rodas"""
    c = s.corpo = s.loft([(-108, 38, 14, 35, 5), (-98, 45, 9, 42, 5), (-66, 47, 8, 43, 5), (-28, 44, 7, 38, 5.5), (14, 43, 7, 36, 5.5), (46, 45, 7, 33, 5), (84, 43, 7, 26, 5), (104, 34, 9, 19, 4.5), (110, 26, 10, 16, 4)],
                         bojos=((RF[0], 5, 8, 21), (RT[0], 6, 9, 24)), nu=56, nv=76, ang=28, pinta=lambda x, y, z: 'LACA' if (y > 70 and z < 21.5) or z < 11 else None)
    s.arcos(vivo='LACA'); s.cockpit(borda='LACA'); s.chassis()
    for q in (1, -1):
        s.corta(c, cubo((q * 21, 100, 21), (23, 30, 5.5), rot=(0, -q * 14, q * -10)), 'LACA')
        s.caixa((q * 21, 92.5, 21), (19, 4, 2.2), .8, 'NEON', rot=(0, -q * 14, q * -16)); s.caixa((q * 20, 93, 24.6), (24, 8, 2.4), .9, 'LACA', rot=(8, -q * 16, q * -14))
        for (a, y0, y1) in ((30, 40, 6), (24, 34, -2)): s.friso([(q, y0, a), (q, y1, a - 7)], .7, 'NEON', 'lado')
        s.friso([(q * 12, 26), (q * 14, 62), (q * 20, 90)], .6, 'LACA'); s.friso([(q * 30, 34), (q * 34, 66), (q * 30, 92)], .5, 'LACA')
        s.placa([(0, 0), (22, 0), (15, 9), (2, 6)], 2, 'LACA', (q * 46.5, -22, 21), (90, 0, 90 + q * 6), .6)
        s.caixa((q * 48, -4, 7), (6, 84, 4), 1.2, 'LACA'); s.tubo([(q * 50.6, -46, 8.6), (q * 50.8, 38, 8.6)], .7, 'NEON', res=2)
        s.caixa((q * 25, -106.5, 32), (30, 3, 3), 1, 'NEON'); s.escape([(q * 18, -90, 13), (q * 18, -104, 14), (q * 18, -111, 14.5)], 4, 'LACA')
        # katana na bainha: atravessada atrás do banco
        a = V((q * 30, -72, 40)); b = V((-q * 24, -66, 96)); d = (b - a).normalized(); e = [math.degrees(t) for t in d.to_track_quat('Z', 'Y').to_euler()]; a = a + V((0, q * 2.2, 0)); b = b + V((0, q * 2.2, 0))
        s.tubo([a, a.lerp(b, .5) + V((0, 0, 1.6)), b], 2, 'LACA', res=8); s.torno([(5, 0), (5, 1.2), (0, 1.3)], 'OURO', b, e, 20)
        s.torno([(1.7, 1), (1.9, 6), (1.6, 13), (2.1, 19), (0, 20)], 'CORPO', b, e, 12)
        for k in range(4): s.toro(b + d * (4 + k * 4), 1.9, .5, 'BRANCO', e, 14, 5)
        # faixa a voar
        VV = []; FF = []
        for i in range(17): t = i / 16; VV += [(q * (6 + 9 * t), -60 - 46 * t, 58 + 6 * math.sin(t * 7 + q) + t * 6 + w * (4 - t)) for w in (0, 1)]
        for i in range(16): FF.append((2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1))
        o = s.malha(VV, FF, 'VERM', 70, add=False); md = o.modifiers.new('s', 'SOLIDIFY'); md.thickness = .6; aplicar(o); s.p(o, None, 70)
    for (x, y, z, r, rt) in ((0, 66, s.topo(0, 66).z + .6, 8.5, (-6, 0, 20)),): 
        pts = []
        for k in range(4):
            a = k * math.pi / 2
            for (rr, da) in ((2.6, -.5), (r, 0), (3.6, .34)): pts.append((rr * math.cos(a + da), rr * math.sin(a + da)))
        s.placa(pts, 1.4, 'METAL', (x, y, z), rt, .5); s.toro((x, y, z + .5), 2, .6, 'LACA', rt, 18, 6)
    s.asa(-104, 62, 88, 15, 'LACA', 'CORPO', 12, (-96, 40), None, 15); s.tubo([(-40, -112, 66), (40, -112, 66)], .6, 'NEON', res=2)
    s.splitter(110, 80, 5, 'NEON', 18); s.difusor(-108, 64, 7); s.retrovisores(18, 45, 27, 'LACA'); s.banco('LACA', 'CORPO', cinto='VERM'); s.volante(d='NEON'); s.rodas('turbina', 'LACA', 'NEON')

@kart
def k_formula(s):
    """monolugar clássico anos 90: nariz alto, asas em camadas, pontões com radiadores, airbox"""
    verde = s.M['VERDE'] = s.cor('verde_f', '1f9a4a', .1, .35)
    c = s.corpo = s.loft([(-104, 8, 16, 26, 2.6), (-88, 13, 12, 36, 2.6), (-62, 20, 8, 46, 2.7), (-30, 25, 7, 40, 3), (0, 24, 7, 36, 3), (24, 19, 9, 36, 2.8), (60, 12.5, 13, 31, 2.6), (96, 8.5, 16, 26, 2.4), (116, 5.5, 17, 22.5, 2.2)], nu=40, nv=70, pinta=lambda x, y, z: 'DET' if abs(x) < 2.6 and z > 24 and y > 8 else ('VERDE' if 2.6 < abs(x) < 4.6 and z > 20 and y > 8 else None))
    s.cockpit(larg=33, comp=66, y=-22, borda='PRETO', rr=10); s.caixa((0, -8, 4.6), (62, 150, 2), .8, 'CARB')
    for q in (1, -1):
        p = s.loft([(-76, 7, 9, 20, 3, 0), (-52, 13, 7, 29, 3.4, 0), (-10, 14.5, 7, 31, 3.6, 0), (20, 12.5, 8, 29, 3.6, 0), (25, 11, 9, 27, 3.4, 0)], nu=32, nv=26, add=False); p.location.x = q * 32; bpy.context.view_layer.update()
        s.corta(p, s.caixa((q * 32, 26, 18), (18, 12, 14), 3)); s.p(p, None, 50)
        for k in range(5): s.caixa((q * 32, 19.8, 12.8 + k * 2.6), (18, .9, .9), .3, 'METAL', seg=1)
        for k in range(4): s.caixa((q * 32, -32 - k * 6, s.topo(q * 32, -32 - k * 6, p).z + .5), (15, 3.2, 1.2), .5, 'CARB', rot=(-22, 0, 0))
        s.torno([(8, 0), (8, .6), (0, .8)], 'BRANCO', (q * 46.6, -4, 19), (0, 90 * q, 0), 28); s.placa([(-1.4, -4.6), (1.4, -4.6), (1.4, 4.6), (-1.4, 4.6)], .5, 'PRETO', (q * 47.7, -4, 19), (90, 0, 90))
        for (y, z, R, W, x) in (RF, RT):
            cx = s.lado(q, y, 24); cb = s.lado(q, y, 17)
            for dy in (13, -11): s.tubo([(cx.x, y + dy, 25), (q * (x - 9), y, z + 6)], 1.1, 'CARB', res=2, lados=4); s.tubo([(cb.x, y + dy, 15), (q * (x - 9), y, z - 5)], 1.1, 'CARB', res=2, lados=4)
            s.cil((q * (x - 11), y, z), 7, 4, 'METAL', rot=(0, 90, 0))
        s.tubo([(q * 8, -58, 38), (q * 13, -60, 58), (q * 6, -62, 66)], 1.6, 'CARB', res=4)
        s.escape([(q * 10, -70, 24), (q * 15, -90, 21), (q * 15, -102, 22)], 3.4); s.placa([(0, 0), (13, 1), (15, 11), (3, 13)], 1, 'CARB', (q * 23, 26, 8), (90, 0, 90 + q * 14), .3)
    s.corta(c, s.caixa((0, -50, 56), (12, 10, 5), 1)); ab = s.loft([(-92, 3, 34, 40, 2.3), (-70, 8, 36, 62, 2.4), (-58, 9.5, 40, 70, 2.5), (-51, 9.5, 46, 71, 2.6)], nu=28, nv=20, add=False); s.corta(ab, s.caixa((0, -50, 62), (12, 12, 12), 3)); s.p(ab, None, 50); s.tubo([(0, -58, 72), (0, -61, 77)], 1.4, 'PRETO', res=2)
    # asas: 3 lâminas à frente e 3 atrás
    s.asa(112, 11, 100, 16, 'BRANCO', 'CORPO', 6, None, 'CORPO', 13); s.asa(103, 19, 86, 7, 'DET', 'CORPO', 24, None, None, 1)
    for q in (1, -1): s.tubo([(q * 4, 108, 18), (q * 5, 112, 12)], 1.5, 'CORPO', res=2)
    s.asa(-108, 66, 84, 18, 'BRANCO', 'CORPO', 14, (-96, 26), 'CORPO', 22); s.asa(-108, 34, 66, 10, 'CARB', 'CORPO', 12, None, None, 4)
    s.caixa((0, -107, 20), (5, 3, 6), 1, 'FAROLIN'); s.difusor(-104, 58, 6); s.retrovisores(8, 42, 25); s.banco(larg=15); s.volante(m='CARB', y=4, z=42); s.rodas('malha', 'OURO', 'DET')

@kart
def k_pesadelo(s):
    """carro da noite: capô longo, barbatanas de morcego, turbina atrás, olhos vermelhos, costelas de luz"""
    c = s.corpo = s.loft([(-104, 26, 12, 34, 3), (-92, 38, 8, 41, 3.2), (-64, 41, 7, 42, 3.4), (-26, 36, 7, 37, 3.4), (16, 32, 7, 36, 3.3), (56, 27, 8, 33, 3), (92, 23, 9, 29, 2.8), (112, 18, 11, 25, 2.6)], nu=52, nv=80)
    s.M['CORPO'].node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value = .28
    s.cockpit(borda='OLHO', larg=38); s.chassis()
    # guarda-lamas separados em gota com lâmina
    for q in (1, -1):
        for (y, z, R, W, x) in (RF, RT):
            g = s.loft([(y - 34, 3, z + 2, z + 14, 2.4, q * x), (y - 20, W * .56, z - 4, z + R + 7, 2.8, q * x), (y, W * .62, z - 6, z + R + 9, 3, q * x), (y + 18, W * .58, z - 5, z + R + 4, 2.8, q * x), (y + 32, 4, z - 1, z + 11, 2.4, q * x)], nu=36, nv=34, add=False)
            for d in (0,): s.corta(g, cil((q * (x + 3), y, z), R + 2.4, W * 1.1, rot=(0, 90, 0), v=44), 'PRETO'); 
            s.corta(g, s.caixa((q * x, y, z - 14), (60, 90, 22), 1), 'PRETO'); s.p(g, None, 50)
            s.placa([(-16, 0), (10, 0), (2, 6), (-24, 13)], 1.6, 'LACA', (q * x, y - 6, z + R + 7), (90, 0, 90), .5); s.tubo([(q * (x + W * .35), y + 20, z + R * .55), (q * (x + W * .55), y + 4, z + R + 5), (q * (x + W * .35), y - 20, z + R * .6)], .6, 'NEON', res=5, lados=4)
        p = s.frente(q * 9, 21); s.placa([(-7, -1.4), (6, -2.4), (7, 1), (-5, 3.4)] if q > 0 else [(7, -1.4), (-6, -2.4), (-7, 1), (5, 3.4)], 2, 'OLHO', (q * 10, p.y - .8, 21), (90, 0, 0), .5)
        # barbatanas de morcego atrás (membrana recortada)
        o = s.placa([(0, 0), (-26, 0), (-34, 4), (-40, 16), (-38, 26), (-46, 32), (-41, 42), (-50, 54), (-40, 56), (-24, 40), (-10, 22), (4, 8)], 2.2, 'CORPO', (q * 27, -66, 36), (90, 0, 90 + q * 7), .8); 
        s.tubo([(q * 27, -64, 40), (q * 25, -90, 74), (q * 21.5, -112, 92)], 1.7, 'LACA', raios=[1.4, 1, .2]); s.tubo([(q * 28.5, -66, 40), (q * 26.6, -90, 70), (q * 23, -110, 89)], .6, 'NEON', res=6, lados=4)
        for k in range(5): s.friso([(q, 40 - k * 11, 30), (q, 33 - k * 11, 14)], .9, 'NEON' if k % 2 == 0 else 'LACA', 'lado')
        s.tubo([(q * 36, 34, 9), (q * 40, 0, 8), (q * 38, -36, 9)], 3, 'LACA'); s.escape([(q * 30, 28, 24), (q * 39, 18, 22), (q * 41, 0, 17), (q * 41, -36, 18)], 2.4, 'METAL')
        s.friso([(q * 11, 22), (q * 10, 64), (q * 8, 104)], .7, 'NEON'); s.torno([(1.6, 0), (1.2, 6), (0, 13)], 'LACA', (q * 14, 112, 17), (-90, 0, -q * 10), 10)
    s.placa([(-10, 0), (6, 0), (-6, 12), (-16, 15)], 2, 'LACA', (0, 92, s.topo(0, 92).z - 1), (90, 0, 90), .6); s.corta(c, s.caixa((0, 114, 17), (20, 16, 5), 1.6), 'OLHO')
    # turbina
    s.torno([(12, -14), (14.5, -4), (15, 6), (13.6, 12), (12, 12.5), (11.5, 6), (10, 0), (0, 0)], 'METAL', (0, -100, 27), (90, 0, 0), 36); s.torno([(14.9, 6.4), (15.6, 8), (14.6, 10)], 'NEON', (0, -100, 27), (90, 0, 0), 36)
    for k in range(12): s.p(cubo((math.cos(k * math.tau / 12) * 6, -104, 27 + math.sin(k * math.tau / 12) * 6), (9, .8, 2.4), rot=(28, -math.degrees(k * math.tau / 12), 0)), 'LACA')
    s.torno([(0, 0), (4.5, 1), (3, 6), (0, 9)], 'OLHO', (0, -102, 27), (90, 0, 0), 20); s.chama((0, -112, 27), 7.6, 26); s.friso([(0, 22), (0, 88)], 1.2, 'LACA')
    s.splitter(110, 66, 6, 'NEON', 16); s.banco('LACA', 'OLHO', cinto='OLHO'); s.volante(d='OLHO'); s.rodas('turbina', 'LACA', 'OLHO')

@kart
def k_nave(s):
    """nave anos 80: cunha em aço escovado, portas de asa, tubos de energia, rodas viradas para baixo como propulsores"""
    ACO = s.M['ACO'] = s.cor('aco', 'c3cad2', .75, .32)
    c = s.corpo = s.loft([(-106, 41, 14, 40, 5), (-96, 45, 9, 44, 5), (-60, 46, 8, 44, 5), (-26, 45, 8, 38, 5.4), (14, 45, 8, 35, 5.4), (56, 44, 8, 29, 5), (96, 42, 9, 21, 5), (108, 40, 11, 18, 5)], 'ACO', nu=48, nv=60, ang=28, pinta=lambda x, y, z: 'CARB' if z < 14 else None)
    s.cockpit(borda='PRETO'); s.chassis(60)
    for (y, z, R, W, x) in (RF, RT):
        for q in (1, -1):
            s.corta(c, cil((q * (x + 6), y, z), R + 3, 40, rot=(0, 90, 0), v=6 if False else 40), 'PRETO')
            # propulsor: roda deitada com anéis de luz
            s.torno([(R * .7, -5), (R * .98, -4), (R * 1.06, 0), (R * .98, 4), (R * .7, 5), (R * .55, 3), (0, 3.4)], 'PRETO', (q * (x + 5), y, 11), (0, q * 16, 0), 36); s.torno([(R * 1.08, -1), (R * 1.12, 0), (R * 1.08, 1)], 'NEON', (q * (x + 5), y, 11), (0, q * 16, 0), 36)
            s.torno([(R * .66, 5.1), (R * .6, 6), (R * .5, 5.1)], 'NEON', (q * (x + 5), y, 11), (0, q * 16, 0), 32); s.torno([(R * .8, -5), (R * .5, -9), (0, -8.4)], 'NEON', (q * (x + 5), y, 11), (0, q * 16, 0), 28); s.torno([(R * .3, 3), (R * .25, 6.4), (0, 7)], 'METAL', (q * (x + 5), y, 11), (0, q * 16, 0), 20)
            s.tubo([(q * (x - 14), y, 16), (q * (x + 2), y, 13)], 3, 'METAL', res=2)
    for q in (1, -1):
        # porta de asa de gaivota aberta
        s.placa([(-26, 0), (22, 0), (16, 26), (4, 34), (-22, 30)], 2.2, 'ACO', (q * 45, -20, 38), (90, 0, 90), .7).rotation_euler = (rd(90), rd(0), rd(90)); s.pecas[-1].rotation_euler.rotate_axis('X', rd(-q * 18)); bpy.context.view_layer.update()
        s.placa([(-20, 15), (12, 15), (8, 27), (2, 30), (-17, 27)], 2.6, 'VIDRO', (q * 45, -20, 38), (90, 0, 90), .5).rotation_euler = (rd(90), 0, rd(90)); s.pecas[-1].rotation_euler.rotate_axis('X', rd(-q * 18)); bpy.context.view_layer.update()
        s.cil((q * 45, -44, 38), 1.4, 7, 'PRETO', rot=(90, 0, 0)); s.cil((q * 45, 0, 36), 1.4, 7, 'PRETO', rot=(90, 0, 0))
        for x in (25, 34): s.caixa((q * x, s.frente(q * x, 16).y + .2, 15.8), (8, 1.6, 4), .5, 'LUZ')
        for k in range(3): s.caixa((q * (18 + k * 8.4), -107, 31), (7.4, 1.6, 7), .6, ('FAROLIN', 'BICO', 'BRANCO')[k])
        s.friso([(q, 104, 17), (q, 40, 24), (q, -40, 28), (q, -102, 30)], .8, 'NEON', 'lado'); s.friso([(q, 104, 14.4), (q, -102, 14.4)], .7, 'PRETO', 'lado')
        for k in range(3): s.tubo([(q * (10 + k * 5), -58, 44 + k), (q * (13 + k * 6), -72, 53 - k * 3), (q * (15 + k * 7), -92, 46), (q * (16 + k * 6), -104, 38)], 1.7, ('COBRE', 'NEON', 'PRETO')[k], res=6)
        s.torno([(8, 0), (9, 4), (8.6, 14), (6, 17), (5, 16), (5, 6), (0, 5)], 'METAL', (q * 24, -100, 45), (72, 0, 0), 28); s.torno([(5.4, 14), (4, 15), (0, 13)], 'NEON', (q * 24, -100, 45), (72, 0, 0), 24)
        for k in range(5): s.caixa((q * 12, 40 + k * 5, s.topo(q * 12, 40 + k * 5).z + .2), (10, 2.4, 1), .4, 'PRETO', rot=(-12, 0, 0))
    s.tubo([(-40, 109, 13), (0, 112, 13), (40, 109, 13)], 2, 'PRETO'); s.caixa((0, 108.4, 15.8), (14, 1.4, 4), .5, 'PRETO')
    # reator central
    s.torno([(9, 0), (9.6, 3), (7, 5), (7, 15), (9, 17), (8, 20), (0, 21)], 'METAL', (0, -80, 43), (0, 0, 0), 30); s.torno([(7.3, 6), (7.6, 10), (7.3, 14)], 'NEON', (0, -80, 43), (0, 0, 0), 30)
    s.tubo([(-30, -60, 45), (-30, -62, 58), (30, -62, 58), (30, -60, 45)], 1.4, 'PRETO', res=4); s.friso([(-42, 34), (0, 36), (42, 34)], .5, 'PRETO')
    s.banco('BANCO', 'METAL', cinto='NEON'); s.volante(d='NEON')

@kart
def k_trono(s):
    """coche real: caixa em talha dourada, trono estofado a sério, volutas, coroa e capa de arminho"""
    c = s.corpo = s.loft([(-104, 34, 12, 36, 2.8), (-90, 42, 9, 44, 2.8), (-60, 43, 8, 45, 3), (-26, 40, 8, 36, 3), (14, 38, 8, 33, 2.9), (50, 34, 9, 32, 2.6), (84, 24, 12, 30, 2.4), (104, 12, 17, 26, 2.2)], nu=52, nv=72, bojos=((RT[0], 5, 10, 27),))
    s.arcos(vivo='OURO'); s.cockpit(borda='OURO', larg=42); s.chassis()
    def voluta(o, e, u, r, m='OURO', esp=1.7, voltas=1.6):
        """espiral barroca no plano (e,u) a partir de o"""
        P = []; n = 22
        for i in range(n): t = i / (n - 1); a = t * voltas * math.tau; k = r * (1 - t) ** .8 + .6; P.append(o + e * (math.cos(a) * k - r) + u * math.sin(a) * k)
        s.tubo(P, esp, m, raios=[1 - .45 * i / n for i in range(n)], res=2, lados=5); s.esf(P[-1], esp * 1.3, m, 10, 8)
    for q in (1, -1):
        g = s.loft([(RF[0] - 26, 2, 22, 27, 2.4, q * 40), (RF[0] - 12, 10, 24, 32, 2.6, q * 40), (RF[0] + 6, 11, 25, 34, 2.6, q * 40), (RF[0] + 24, 3, 18, 25, 2.4, q * 40)], nu=24, nv=18); s.tubo([(q * 51, RF[0] - 22, 23), (q * 52, RF[0], 31), (q * 49, RF[0] + 22, 20)], 1.2, 'OURO')
        s.tubo([(q * 30, RF[0], 26), (q * 40, RF[0], 30)], 2, 'OURO', res=2)
        for y in (30, 2, -26): voluta(V((q * 41.5, y, 22)), V((0, -1, 0)), V((0, 0, 1)), 7)
        s.friso([(q, 78, 26), (q, 30, 30), (q, -34, 32)], 1.1, 'OURO', 'lado'); s.friso([(q, 74, 14), (q, 20, 12), (q, -40, 13)], 1.1, 'OURO', 'lado')
        s.caixa((q * 45, -4, 9), (12, 66, 3), 1.2, 'OURO'); s.caixa((q * 45, -4, 10.8), (9, 62, 1.4), .6, 'VEL')
        voluta(V((q * 4, 116, 26)), V((0, 1, 0)), V((0, 0, 1)), 8, esp=2.4); voluta(V((q * 26, -106, 34)), V((0, -1, 0)), V((0, 0, 1)), 8, esp=2.2)
        # lanternas de coche
        s.tubo([(q * 26, 74, 28), (q * 32, 78, 34), (q * 32, 78, 38)], 1.3, 'OURO'); s.torno([(2, 0), (4, 1), (4.2, 8), (5, 9), (2.6, 13), (1, 14), (.6, 17), (0, 17)], 'OURO', (q * 32, 78, 38), (0, 0, 0), 8); s.torno([(4.25, 1.8), (4.5, 7.4)], 'LUZ', (q * 32, 78, 38), (0, 0, 0), 8)
        # braços do trono com leões estilizados (bolas e garras)
        s.tubo([(q * 21, -56, 48), (q * 22, -40, 46), (q * 22, -20, 45), (q * 21, -12, 40)], 2.8, 'OURO'); s.esf((q * 21.5, -12, 42), 3.8, 'OURO', 16, 10); s.caixa((q * 22, -34, 48), (6, 26, 4), 1.9, 'VEL'); s.tubo([(q * 21.6, -14, 41), (q * 21, -12, 32), (q * 20, -10, 28)], 2, 'OURO')
        s.tubo([(q * 22, -58, 26), (q * 23, -62, 60), (q * 21, -66, 88), (q * 13, -67, 98), (0, -67.5, 103)], 2.8, 'OURO', res=8); s.torno([(3.4, 0), (4, 4), (2.4, 8), (0, 11)], 'OURO', (q * 21.5, -65.6, 86), (8, 0, 0), 14)
        s.escape([(q * 14, -92, 13), (q * 14, -106, 14), (q * 14, -112, 15)], 4, 'OURO')
    # costas em capitoné
    b = s.loft([(-68, 20, 26, 96, 3.6), (-63, 21, 26, 97, 3.6), (-59.5, 19, 28, 94, 3.6)], 'VEL', nu=48, nv=8, add=False); s.p(b, None, 60)
    for i in range(6):
        for j in range(5):
            x = (j - 2) * 7 + (3.5 if i % 2 else 0)
            if abs(x) < 17: s.esf((x, -58.9, 38 + i * 10), (1.5, .8, 1.5), 'OURO', 10, 6)
            if abs(x) < 15: s.esf((x + 3.5 if abs(x + 3.5) < 16 else x, -59.6, 43 + i * 10), (3.8, 1.3, 5), 'VEL', 12, 8)
    s.coroa((0, -66, 101), 11, 14); s.caixa((0, -36, 24), (34, 30, 9), 3.6, 'VEL'); s.caixa((0, -22, 22), (36, 4, 8), 1.6, 'OURO')
    # capa de arminho
    n = 25; VV = []; FF = []
    for i in range(13):
        t = i / 12
        for j in range(n): u = j / (n - 1) * 2 - 1; VV.append((u * (20 + 19 * t), -71 - 42 * t ** 1.3 - 1.8 * math.cos(u * 13) * t, 90 - 54 * t ** .8 + 2.2 * math.sin(u * 13) * t))
    for i in range(12):
        for j in range(n - 1): FF.append((i * n + j, i * n + j + 1, (i + 1) * n + j + 1, (i + 1) * n + j))
    o = s.malha(VV, FF, 'VERM', 70, add=False); md = o.modifiers.new('s', 'SOLIDIFY'); md.thickness = 1.2; aplicar(o); s.p(o, None, 70)
    B = VV[-n:]; s.tubo(B[::2], 3.2, 'BRANCO', res=3)
    for k in range(2, n - 2, 4): s.torno([(.9, 0), (.6, 2), (0, 3)], 'PRETO', V(B[k]) + V((0, -3, 1.2)), (100, 0, 0), 8)
    s.volante(d='GEMA', m='OURO'); s.rodas('madeira', 'OURO', 'GEMA')

@kart
def k_tanque(s):
    """tanque baixo: casco soldado com esquadrias, lagartas com elos, torre em volta do piloto e canhão curto"""
    OL = 'CORPO'
    c = s.corpo = s.loft([(-104, 27, 16, 34, 7), (-96, 28, 10, 41, 7), (-60, 29, 8, 43, 7), (44, 29, 8, 41, 7), (74, 28, 9, 33, 7), (98, 26, 14, 21, 7)], nu=44, nv=50, ang=26, pinta=lambda x, y, z: 'CAMO' if math.sin(x * .13 + y * .07) + math.sin(y * .11 - x * .09 + 2) + math.sin((x + y) * .05) > .9 else None)
    s.cockpit(borda='PRETO', larg=38)
    for q in (1, -1):
        # lagarta: elos ao longo de um percurso (rodas motriz, guia e estrada)
        cam = []
        for a in range(-90, 91, 18): cam.append((88 + 13 * math.cos(rd(a)), 19 + 13 * math.sin(rd(a))))
        for k in range(1, 12): cam.append((88 - k * 15.3, 32 - 1.6 * math.sin(k / 12 * math.pi)))
        for a in range(90, 271, 18): cam.append((-94 + 13 * math.cos(rd(a)), 19 + 13 * math.sin(rd(a))))
        cam += [(-78, 2.4), (76, 2.4)]
        L = [0]; 
        for a, b in zip(cam, cam[1:] + cam[:1]): L.append(L[-1] + math.dist(a, b))
        N = 58; pts = cam + cam[:1]
        for k in range(N):
            d = k / N * L[-1]; i = max(j for j in range(len(cam)) if L[j] <= d); t = (d - L[i]) / (L[i + 1] - L[i]); a, b = pts[i], pts[i + 1]; y, z = a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t; an = math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))
            s.p(cubo((q * 41, y, z), (20, 6.2, 2.4), rot=(an, 0, 0)), 'PNEU'); s.p(cubo((q * 41, y, z), (15, 1.8, 4.2), rot=(an, 0, 0)), 'METAL' if k % 2 else 'PRETO')
        for (y, z, r) in [(88, 19, 11), (-94, 19, 11)] + [(-64 + k * 25.4, 14, 10) for k in range(6)]:
            s.torno([(r * .6, -6), (r, -5.4), (r, 5.4), (r * .82, 6), (r * .7, 4), (r * .3, 4.4), (r * .26, 7), (0, 7.4)], 'CORPO' if r == 10 else 'ESC', (q * 43, y, z), (0, 90 * q, 0), 28); s.torno([(r * .2, 7), (r * .16, 8.4), (0, 8.6)], 'OURO', (q * 43, y, z), (0, 90 * q, 0), 16)
            for k in range(6): s.cil((q * 47.4, y + math.cos(k * 1.047) * r * .52, z + math.sin(k * 1.047) * r * .52), .9, 1, 'METAL', rot=(0, 90, 0), v=8)
        s.caixa((q * 42, -4, 36.4), (24, 190, 2.2), .8, OL); s.placa([(-96, 0), (92, 0), (84, -8), (-88, -8)], 1.8, OL, (q * 53.4, -4, 36), (90, 0, 90), .6)
        for k in range(6): s.placa([(-13, -7), (13, -7), (13, 6), (-13, 6)], 1.4, 'ESC', (q * 54.8, -72 + k * 27, 29), (90, 0, 90), .5); s.cil((q * 55.6, -72 + k * 27, 32), 1, 1, 'OURO', rot=(0, 90, 0), v=10)
        s.farol(q * 20, s.frente(q * 20, 27).y + 2, 31, 4.6, aro='ESC'); s.toro((q * 18, s.frente(q * 18, 17).y + 2, 16), 3, 1, 'METAL', (90, 0, 0), 18, 8)
        s.escape([(q * 40, -70, 41), (q * 40, -90, 42), (q * 40, -104, 48)], 4, 'METAL'); s.caixa((q * 42, -30, 41.6), (16, 26, 8), 1.6, 'ESC'); s.caixa((q * 42, 22, 40.6), (15, 34, 6), 1.4, OL); s.tubo([(q * 36, 60, 39), (q * 36, 84, 39)], 1.4, 'MAD', res=2); s.caixa((q * 36, 86, 39), (6, 8, 2), .6, 'METAL')
    # torre em meia-lua (o piloto fica dentro)
    t = s.loft([(-66, 24, 40, 56, 5), (-58, 28, 40, 60, 5), (-30, 29, 40, 58, 5), (4, 26, 40, 54, 5), (18, 18, 41, 50, 5)], nu=40, nv=26, ang=26, add=False); s.corta(t, s.caixa((0, -26, 60), (37, 60, 60), 8), 'ESC'); s.p(t, None, 26); s.toro((0, -24, 41), 29, 1.6, 'ESC', seg=40)
    s.caixa((0, 17, 46), (20, 10, 9), 3, 'ESC'); s.torno([(5.4, 0), (5, 14), (3.6, 16), (3.4, 48), (4, 49), (4, 52), (6, 53), (6.4, 63), (5.4, 64), (3, 64), (3, 58), (0, 58)], OL, (0, 20, 46.5), (-88, 0, 0), 28); s.torno([(3.7, 30), (4.4, 31), (4.4, 34), (3.7, 35)], 'OURO', (0, 20, 46.5), (-88, 0, 0), 24)
    s.estrela((0, 62, s.topo(0, 62).z + .4), 9, 'OURO', (-14, 0, 0)); s.coroa((0, -64, 57), 7.5, 9)
    for q in (1, -1): s.torno([(6, 0), (6, 1), (0, 1.2)], 'BRANCO', (q * 28.4, -44, 50), (0, 90 * q, 0), 24); s.estrela((q * 29.8, -44, 50), 4.6, 'OURO', (90, 0, 90), 1)
    s.tubo([(24, -62, 56), (25, -66, 92), (26, -74, 112)], .7, 'METAL', res=6); s.placa([(0, 0), (-16, -4), (0, -9)], .8, 'DET', (25.6, -72, 110), (90, 0, 90), .2)
    for k in range(6): s.caixa((0, -74 - k * 4, s.topo(0, -74 - k * 4).z + .4), (40, 2, 1.4), .4, 'PRETO')
    s.banco('ESC', 'DET'); s.volante(d='OURO', z=46, y=2)
