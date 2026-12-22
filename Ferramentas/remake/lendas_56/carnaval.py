"""FUSCA LENDA novo (22/12), de raiz, tema CARNAVAL: carocha alta e redonda a sério, em carro alegórico: bateria de escola de samba
atrás (surdos e pandeiros), costeiro de plumas em arco, bola de espelhos, serpentinas e máscara de leão dourado no capô."""
from nucleo import *
def k_fusca(s):
    s.M['AMC'] = s.cor('am_carn', 'ffc21a', .05, .22); s.M['VDC'] = s.cor('vd_carn', '12a05a', .05, .25); s.M['AZC'] = s.cor('az_carn', '1a4fd0', .05, .25); s.M['RSC'] = s.cor('rs_carn', 'f0389a', .05, .3); s.M['BRC'] = s.cor('br_carn', 'fff6e4', 0, .3); s.M['PELE'] = s.cor('pele_tambor', 'f6ead0', 0, .6); s.M['LRC'] = s.cor('lr_carn', 'ff6a1a', .05, .3); s.M['ESP'] = s.cor('espelho', 'dfe8f4', 1, .08)
    CORES = ('AMC', 'VDC', 'AZC', 'RSC', 'LRC', 'BRC')
    # carocha: traseira redonda e alta, capô arredondado a cair à frente
    c = s.corpo = s.loft([(-100, 8, 18, 26, 2.2), (-95, 22, 12, 38, 2.2), (-82, 32, 9, 52, 2.25), (-62, 37, 7, 61, 2.4), (-40, 39, 7, 60, 2.7), (-8, 39, 7, 48, 3), (22, 38, 7, 46, 2.8), (46, 34, 8, 45, 2.3), (68, 29, 10, 40, 2.15), (86, 21, 13, 32, 2.1), (98, 9, 18, 25, 2.1)], 'VDC', nu=60, nv=80,
        pinta=lambda x, y, z: 'AMC' if abs(x) > 33 and 22 < z < 27 and -80 < y < 60 else ('BRC' if abs(abs(x) - 13) < 1.6 and y > 30 else None))
    s.cockpit(borda='OURO', larg=44); s.chassis()
    for q in (1, -1):
        for (y, z, R, W, x) in (RF, RT):       # guarda-lamas bojudos da carocha
            g = s.loft([(y - 31, 5, z - 7, z + 5, 2.2, q * (x - 5)), (y - 18, W * .62, z - 9, z + R + 5, 2.3, q * (x - 1)), (y, W * .70, z - 9, z + R + 10, 2.3, q * x), (y + 18, W * .60, z - 9, z + R + 4, 2.3, q * (x - 1)), (y + 30, 5, z - 6, z + 5, 2.2, q * (x - 5))], 'AMC', nu=36, nv=32, add=False)
            s.corta(g, cil((q * (x + 3), y, z), R + 2.4, W * 1.3, rot=(0, 90, 0), v=44), 'PRETO'); s.corta(g, s.caixa((q * x, y, z - 13), (64, 96, 22), 1), 'PRETO'); s.p(g, None, 50)
        s.farol(q * 35, 87, 29, 8.6, aro='METAL', fundo=10, rot=(-82, 0, 0)); s.torno([(3.4, 0), (3, 7), (0, 9)], 'FAROLIN', (q * 36, -95, 30), (100, 0, 0), 16)
        s.caixa((q * 43, -4, 9), (15, 76, 3), 1.4, 'VDC')
        for k in range(13): s.esf((q * 51, -38 + k * 5.8, 9.8), 1.5, 'LUZ' if k % 2 else 'OURO', 10, 6)
        s.friso([(q, 80, 26), (q, 30, 29), (q, -40, 31), (q, -86, 29)], 1.0, 'OURO', 'lado')
        for y0 in (102, -104): s.tubo([(q * 36, y0 - math.copysign(5, y0), 13), (q * 20, y0, 13), (0, y0 + math.copysign(1.5, y0), 13)], 2.1, 'METAL', res=6); s.tubo([(q * 13, y0, 13), (q * 13, y0 - math.copysign(16, y0), 15)], 1.6, 'METAL', res=1); s.tubo([(q * 13, y0, 9), (q * 13, y0, 19)], 1.8, 'METAL', res=1)
        s.escape([(q * 12, -86, 11), (q * 12, -102, 11), (q * 12, -112, 12)], 3.4, 'OURO')
        # pandeiro de lado (com platinelas)
        p = s.lado(q, -56, 34); s.torno([(11, -1.6), (11, 1.6), (10, 1.7), (10, -1.6)], 'LRC', (p.x + q * 1.4, -56, 34), (0, 90 * q, 0), 30); s.torno([(0, .6), (10.2, .6)], 'PELE', (p.x + q * 1.4, -56, 34), (0, 90 * q, 0), 30); s.estrela((p.x + q * 2.4, -56, 34), 6, 'RSC', (0, 90 * q, 0), .8, 5)
        for k in range(8): a = k * math.tau / 8; s.p(cil((p.x + q * 1.5, -56 + math.cos(a) * 11.4, 34 + math.sin(a) * 11.4), 1.7, .7, rot=(rd(0), 0, 0), v=12), 'OURO')
        # surdos da bateria atrás do banco
        s.torno([(9.5, 0), (10.4, 1), (10.4, 3), (9.7, 3.4), (9.7, 15), (10.4, 15.4), (10.4, 17.4), (9.5, 18.4), (0, 18.6)], 'AZC' if q > 0 else 'RSC', (q * 15, -70, 57), (-14, q * 10, 0), 28); s.torno([(0, 18.7), (9.4, 18.5)], 'PELE', (q * 15, -70, 57), (-14, q * 10, 0), 28)
        for k in range(8): a = k * math.tau / 8; R_ = Matrix.Rotation(rd(q * 10), 3, 'Y') @ Matrix.Rotation(rd(-14), 3, 'X'); A, B = (V((q * 15, -70, 57)) + R_ @ V((10.4 * math.cos(a), 10.4 * math.sin(a), h)) for h in (2, 16.6)); s.tubo([A, B], .55, 'OURO', res=1, lados=4)
    # costeiro: arco dourado preso ao banco, com três camadas de plumas largas
    s.tubo([(-15, -58, 52), (-17, -62, 74), (0, -64, 84), (17, -62, 74), (15, -58, 52)], 2.2, 'OURO', res=8)
    def pluma(a, comp, larg, y0, z0, m1, m2, curva=16):
        dx, dz = math.sin(a), math.cos(a); m = 12; VV = []; FF = []
        for i in range(m + 1):
            t = i / m; r0 = 8 + comp * t; cx = dx * r0; cz = z0 + dz * r0; cy = y0 - curva * t ** 2; lg = larg * (math.sin(math.pi * min(1, t * .86 + .10)) ** .6)
            for j in (-1, 0, 1): VV.append((cx + dz * lg * j, cy + abs(j) * 1.5, cz - dx * lg * j - abs(j) * .8))
        for i in range(m): FF += [(i * 3, i * 3 + 1, i * 3 + 4, i * 3 + 3), (i * 3 + 1, i * 3 + 2, i * 3 + 5, i * 3 + 4)]
        o = s.malha(VV, FF, m1, 70, add=False); s.pinta(o, lambda x, y, z: m2 if math.hypot(x, z - z0) > 8 + comp * .66 else None); md = o.modifiers.new('s', 'SOLIDIFY'); md.thickness = 1.3; aplicar(o); s.p(o, None, 70)
        s.tubo([V(VV[1]) + V((0, 1, 0)), V(VV[19]) + V((0, 1, 0)), V(VV[-2]) + V((0, 1, 0))], .7, 'OURO', res=4, lados=4)
    for k in range(11): pluma(rd(-80 + 16 * k), 62, 8.6, -66, 66, 'AZC', 'BRC')
    for k in range(10): pluma(rd(-72 + 16 * k), 44, 7.4, -63.4, 66, 'RSC', 'AMC', 10)
    for k in range(9): pluma(rd(-64 + 16 * k), 26, 6, -61.5, 66, 'VDC', 'AMC', 5)
    s.torno([(15, 0), (14, 3), (7, 6), (0, 6.6)], 'OURO', (0, -61, 66), (-90, 0, 0), 34); s.estrela((0, -53.8, 66), 9, 'GEMA', (90, 0, 0), 2, 8)
    # leão dourado no capô
    p = s.topo(0, 66); L = V((0, 74, p.z + 5)); s.esf(L, (11, 9, 10.5), 'OURO', 26, 18); s.esf(L + V((0, 7.6, -3)), (6, 4.6, 4.4), 'BRC', 18, 12); s.esf(L + V((0, 11.6, -.6)), (2.2, 1.6, 1.5), 'PRETO', 12, 8)
    for q in (1, -1): s.esf(L + V((q * 4.4, 7.4, 3)), (1.9, 1.3, 2.2), 'PRETO', 12, 8); s.esf(L + V((q * 4.0, 8.5, 3.9)), .7, 'BRC', 8, 6); s.esf(L + V((q * 8.4, -.4, 9)), (3.2, 2.2, 3.2), 'OURO', 14, 10)
    for k in range(20):
        a = k * math.tau / 20; d = V((math.sin(a), 0, math.cos(a))); s.tubo([L + d * 8 + V((0, -1, 0)), L + d * 14 + V((0, -4, 0)), L + d * 18.5 + V((0, -9, 0))], 2.7, CORES[k % 5], raios=[1, 1.05, .15], res=4)
    s.coroa(tuple(L + V((0, -1, 9.4))), 5.6, 7.5, pontas=5)
    # bola de espelhos no arco e serpentinas à volta do carro
    s.esf((0, -60, 96), 7.4, 'ESP', 14, 9); s.cil((0, -62, 88), 1.4, 6, 'OURO')
    for q in (1, -1):
        for j, m in enumerate(('RSC', 'AZC')):
            pts = []
            for k in range(26): t = k / 25; y = 44 - 118 * t; z = 34 + 6.2 * math.sin(t * math.pi * 5 + j * math.pi); p = s.lado(q, y, z); pts.append(p + V((q * .7, 0, 0)))
            s.tubo(pts, 1.15, m, res=2, lados=5)
    rng = random.Random(5)
    for k in range(60):                      # confetis colados ao capô e à traseira
        y = rng.choice((rng.uniform(20, 58), rng.uniform(-94, -84))); x = rng.uniform(-26, 26); p, n = s.raio(c, (x, y, 300), (0, 0, -1))
        if p and p.z > 24: o = cubo(tuple(p + n * .35), (2.6, 2.6, .7)); o.rotation_euler = n.to_track_quat('Z', 'Y').to_euler(); s.p(o, CORES[k % 6])
    s.banco('RSC', 'OURO', cinto='OURO', z=22); s.volante(d='OURO', m='BRC', z=48); s.retrovisores(20, 47, 34, 'AMC'); s.rodas('branca', 'RSC', 'OURO')
TINTA_FUSCA = dict(corpo='12a05a', det='ffc21a', jante='f0389a')
