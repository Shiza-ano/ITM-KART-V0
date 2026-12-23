"""Os 6 karts novos (23/12/2026): mecha, senna, motaneve, limpaneves, maca, sombras. Mesma oficina dos LENDA 5.6."""
from lendas56 import *
from lendas56 import F, TINTA

def blindagem(s, cont, x0, x1, m, q=1, chanfro=3.2, encolhe=.86, vivo=None, b=.5, meio=None):
    """placa de armadura: contorno (y,z) com espessura em X e a face de fora chanfrada (aspeto de peça de robô)"""
    n = len(cont); cy = sum(p[0] for p in cont) / n; cz = sum(p[1] for p in cont) / n
    an = [(x0, 1), (x1 - chanfro, 1), (x1, encolhe)] if meio is None else [(x0, 1), (meio[0], meio[1]), (x1 - chanfro, 1), (x1, encolhe)]
    VV = [(q * x, cy + (y - cy) * k, cz + (z - cz) * k) for (x, k) in an for (y, z) in cont]; F_ = [tuple(range(n)), tuple(range((len(an) - 1) * n, len(an) * n))]
    for a in range(len(an) - 1): F_ += [(a * n + j, a * n + (j + 1) % n, (a + 1) * n + (j + 1) % n, (a + 1) * n + j) for j in range(n)]
    o = s.malha(VV, F_, m, 24, 'blind', add=False)
    if b: bevel(o, b, 2, 20); aplicar(o)
    s.p(o, None, 24)
    if vivo:
        P = [(q * (x1 + .1), cy + (y - cy) * encolhe * .97, cz + (z - cz) * encolhe * .97) for (y, z) in cont]; cu = bpy.data.curves.new('v', 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = .55; cu.bevel_resolution = 1; sp = cu.splines.new('POLY'); sp.points.add(n - 1); sp.use_cyclic_u = True
        for a, c in zip(sp.points, P): a.co = (*c, 1)
        ob = bpy.data.objects.new('v', cu); bpy.context.collection.objects.link(ob); ativo(ob); bpy.ops.object.convert(target='MESH'); s.p(bpy.context.object, vivo, 60)
    return o
def pistao(s, a, b, r=2.4, m='PRETO', h='METAL'):
    a, b = V(a), V(b); s.tubo([a, a.lerp(b, .55)], r, m, res=1, lados=6); s.tubo([a.lerp(b, .5), b], r * .55, h, res=1, lados=6); s.esf(a, r * 1.35, h, 14, 8); s.esf(b, r * 1.1, m, 14, 8)
    d = (b - a).normalized().to_track_quat('Z', 'Y').to_euler(); s.toro(a.lerp(b, .55), r * 1.0, r * .32, 'DET', [math.degrees(q) for q in d], 18, 6)
def parafusos(s, pts, r, m, rot): [s.p(cil(p, r, 1.0, rot=rot, v=6), m) for p in pts]
def tubeira(s, loc, rot, r, c, dentro='NEON', m='ESC'):
    s.torno([(r * .55, -c * .5), (r * .8, -c * .42), (r * .72, -c * .2), (r * .95, 0), (r * 1.12, c * .5), (r * 1.06, c * .56), (r * .92, c * .5), (r * .72, c * .05), (0, 0)], m, loc, rot, 32, 30)
    s.torno([(r * 1.0, c * .16), (r * 1.09, c * .2), (r * 1.06, c * .28)], 'DET', loc, rot, 32); s.torno([(r * .7, c * .07), (r * .42, c * .12), (0, c * .2)], dentro, loc, rot, 24)
    for k in range(8): a = k * math.tau / 8; R = Matrix.Rotation(rd(rot[2]), 3, 'Z') @ Matrix.Rotation(rd(rot[1]), 3, 'Y') @ Matrix.Rotation(rd(rot[0]), 3, 'X'); s.tubo([V(loc) + R @ V((r * .86 * math.cos(a), r * .86 * math.sin(a), -c * .28)), V(loc) + R @ V((r * 1.02 * math.cos(a), r * 1.02 * math.sin(a), c * .12))], .6, 'METAL', res=1, lados=4)

TINTA['mecha'] = dict(corpo='22345e', det='ff7a1a', escuro='171c2b', jante='c9d2de', neon='35e6ff')
@kart
def k_mecha(s):
    """robô de guerra dobrado em kart: ombros = guarda-lamas, punhos = para-choques, joelhos sobre as rodas de trás, reator no capô, propulsores nas costas"""
    s.M['BRA'] = s.cor('blind_clara', 'e4e9f0', .25, .28); s.M['ACO2'] = s.cor('aco_escuro', '4b5568', .8, .35); s.M['NEON2'] = s.cor('neon2', 'ff8a2a', 0, .2, 4)
    # tronco: casco facetado baixo
    c = s.corpo = s.loft([(-98, 24, 13, 38, 7), (-84, 31, 9, 44, 7), (-52, 33, 7, 44, 7), (-20, 33, 7, 38, 7), (14, 32, 7, 38, 7), (40, 28, 7, 39, 6.5), (64, 22, 9, 33, 6), (80, 16, 12, 27, 6)], nu=40, nv=60, ang=24, pinta=lambda x, y, z: 'ESC' if z < 13 or (abs(x) < 7 and y < -60) else None)
    s.cockpit(borda='DET', larg=40, comp=72, rr=7); s.chassis(52, 160)
    # ---- capô em peito de robô: 2 placas claras, reator ao centro
    zc = s.topo(0, 34).z
    for q in (1, -1):
        o = s.placa([(3, -13), (22, -13), (27, -4), (24, 13), (14, 24), (7, 24), (10, 6)] if q > 0 else [(-3, -13), (-10, 6), (-7, 24), (-14, 24), (-24, 13), (-27, -4), (-22, -13)], 5, 'BRA', (0, 34, zc + 1.5), (-5, q * 7, 0), 1.1, 24)
        for k in range(4): s.caixa((q * (17 - k * .6), 27 + k * 5, zc + 3.6 - k * .5), (9 - k, 2.2, 1.6), .5, 'ESC', rot=(18, q * 7, 0), seg=1)
        parafusos(s, [(q * 21, 23.5, zc + 2.2), (q * 15, 53, zc + .6)], 1.3, 'METAL', (0, q * 7, 0))
    s.torno([(12.5, -2), (12.5, 2), (11, 4.4), (9, 4.6), (8.2, 2.4), (0, 2.2)], 'ACO2', (0, 38, zc + .8), (-5, 0, 0), 32, 30); s.torno([(8.2, 2.6), (6.8, 4.2), (4, 5.6), (0, 6.2)], 'NEON', (0, 38, zc + .8), (-5, 0, 0), 28)
    s.toro((0, 38, zc + 4.9), 10, .8, 'DET', (-5, 0, 0), 36, 6)
    for k in range(6): a = k * math.tau / 6 + .5; s.caixa((8.4 * math.cos(a), 38 + 8.4 * math.sin(a), zc + 5), (3.6, 2.2, 2.4), .5, 'DET' if k % 2 else 'METAL', rot=(0, 0, math.degrees(a)), seg=1)
    # ---- cabeça: capacete, viseira, crista em V, queixo
    H = V((0, 82, 38))
    s.tubo([(0, 66, 28), (0, 74, 32), H - V((0, 6, 4))], 6, 'ACO2', res=4, lados=7); [s.toro((0, 68 + k * 3.2, 29.5 + k * 1.5), 6.4, 1, 'ESC', (62, 0, 0), 24, 6) for k in range(3)]
    for q in (1, -1):   # crânio facetado, testa saliente e faces
        blindagem(s, [(68, 36), (69, 48), (77, 55.5), (89, 55), (97, 49.5), (95, 44), (92, 37), (92, 30), (84, 27.5), (74, 28)], -.2, 12.5, 'BRA', q, 6, .7, b=.5)
        blindagem(s, [(82, 47), (86, 53), (98, 50.6), (101, 46), (97, 44.4)], -.1, 11.6, 'CORPO', q, 5, .8, b=.35)                       # sobrolho
        blindagem(s, [(84, 28), (82, 39), (93, 38.6), (99.4, 33), (95, 26.6)], 5.6, 11.8, 'BRA', q, 2.4, .8, b=.4)                      # queixada
        blindagem(s, [(70, 40), (72, 52), (80, 52), (78, 40)], 11, 13.6, 'CORPO', q, 1.2, .85, b=.3)
    blindagem(s, [(66, 52), (72, 60), (90, 57.4), (94, 53), (84, 53)], -1.7, 1.7, 'DET', 1, .8, .9, b=.3)                                # crista
    s.caixa((0, 94.4, 41.6), (21, 7, 6.4), .8, 'LACA', rot=(-6, 0, 0))
    for q in (1, -1): o = s.placa([(q * 1.2, -1.5), (q * 9.6, -.6), (q * 10.2, 2.3), (q * 1.4, .5)][::q], 2, 'NEON', (0, 98.4, 41.9), (84, 0, 0), .3, 24)
    s.placa([(-6, 0), (6, 0), (4, -8), (0, -10.5), (-4, -8)], 5, 'DET', (0, 97, 35.6), (76, 0, 0), .8, 24); [s.caixa((x, 99.6, 31.6), (1.3, 1, 4.4), .3, 'ESC', rot=(-14, 0, 0), seg=1) for x in (-2.4, 0, 2.4)]
    s.placa([(-2.4, 0), (2.4, 0), (1.5, 18), (0, 21), (-1.5, 18)], 3.2, 'DET', (0, 97.5, 49), (112, 0, 0), .6, 24); s.esf((0, 100.4, 48.4), (2.4, 1.6, 2.4), 'NEON2', 14, 8)
    for q in (1, -1):
        s.placa([(0, -2.4), (10, 1), (29, 19), (31, 24), (22, 18), (7, 7.4), (0, 4)] if q > 0 else [(0, -2.4), (0, 4), (-7, 7.4), (-22, 18), (-31, 24), (-29, 19), (-10, 1)], 2, 'DET', (0, 99.4, 49.6), (74, 0, 0), .5, 24)
        s.placa([(q * a, b_) for a, b_ in ((8, 5), (17, 13), (13, 13.4), (5, 6.4))][::q], 1.3, 'BRA', (0, 97.6, 52), (74, 0, 0), .4, 24)
        s.torno([(5.4, 0), (5.4, 2.6), (4, 4), (2.2, 4.2), (1.8, 2.6), (0, 2.6)], 'ACO2', (q * 12, 82, 40), (0, 90 * q, 0), 24, 30); s.torno([(3.2, 4.3), (2.8, 4.9), (2.4, 4.3)], 'NEON', (q * 12, 82, 40), (0, 90 * q, 0), 20)
        s.tubo([(q * 15, 80, 42), (q * 16, 72, 52), (q * 15.5, 66, 62)], .9, 'METAL', raios=[1, .8, .3], res=3)
    # ---- ombros (guarda-lamas da frente), braços e punhos
    y0, z0, R0 = RF[0], RF[1], RF[2]; y1, z1, R1 = RT[0], RT[1], RT[2]
    omb = [(y0 - 25, z0 + 3), (y0 - 22, z0 + 14), (y0 - 14, z0 + 27), (y0 + 2, z0 + 32), (y0 + 16, z0 + 26), (y0 + 24, z0 + 12), (y0 + 25, z0 + 3), (y0 + 18.4, z0 + 3), (y0 + 16, z0 + 10), (y0 + 9.5, z0 + 16.2), (y0, z0 + 18.4), (y0 - 9.5, z0 + 16.2), (y0 - 16, z0 + 10), (y0 - 18.4, z0 + 3)]
    joe = [(y1 - 30, z1 + 1), (y1 - 31, z1 + 14), (y1 - 22, z1 + 30), (y1 - 4, z1 + 37), (y1 + 14, z1 + 35), (y1 + 27, z1 + 24), (y1 + 30, z1 + 8), (y1 + 28, z1 + 1), (y1 + 20.6, z1 + 1), (y1 + 18.6, z1 + 9.6), (y1 + 11.4, z1 + 17.4), (y1, z1 + 20.8), (y1 - 11.4, z1 + 17.4), (y1 - 18.6, z1 + 9.6), (y1 - 20.6, z1 + 1)]
    def leque(cont, x0, x1, m, q, n):   # os arcos são côncavos: faz-se em gomos (contorno de fora/dentro)
        k = len(cont); fora = cont[:n]; den = cont[n:][::-1]; import itertools
        ta = [i / (len(fora) - 1) for i in range(len(fora))]; D = []
        for t in ta: f = t * (len(den) - 1); i = min(int(f), len(den) - 2); u = f - i; D.append((den[i][0] * (1 - u) + den[i + 1][0] * u, den[i][1] * (1 - u) + den[i + 1][1] * u))
        for i in range(len(fora) - 1): blindagem(s, [fora[i], fora[i + 1], D[i + 1], D[i]], x0, x1, m if not callable(m) else m(i), q, 2.2, .82, b=.45)
    for q in (1, -1):
        leque(omb, 28, 52, lambda i: ('CORPO', 'BRA', 'CORPO', 'CORPO', 'BRA', 'CORPO')[i], q, 7)
        s.toro((q * 51.3, y0, z0), 19.4, .7, 'NEON', (0, 90, 0), 48, 6) if False else None
        s.tubo([(q * 52.4, y0 + 19.2 * math.cos(rd(a)), z0 + 19.2 * math.sin(rd(a))) for a in range(14, 167, 9)], .65, 'NEON', res=2, lados=4)
        # placa do ombro por cima, com número e riscas de aviso
        o = s.placa([(-17, -11), (13, -12), (19, 0), (13, 12), (-15, 11), (-20, 2)], 3.2, 'BRA', (q * 40, y0 + 1, z0 + 34), (4, 0, 90), 1, 24)
        for k in range(4): s.placa([(-2, -5), (1, -5), (4, 5), (1, 5)], .8, 'DET' if k % 2 == 0 else 'LACA', (q * 40, y0 + 11 - k * 3.1, z0 + 36.0 - k * -.2), (4, 0, 90), .15)
        s.placa([(-15, 0), (4, 0), (14, 9), (9, 15), (-6, 10)], 2.4, 'DET', (q * 31, y0 - 6, z0 + 35), (90, 0, 90), .6, 24)
        # braço: articulação, antebraço blindado, punho fechado
        s.cil((q * 27, 74, 21), 6, 9, 'ACO2', rot=(0, 90, 0), v=24, b=1); s.torno([(4, 0), (3.4, 1), (0, 1.2)], 'DET', (q * 31.6, 74, 21), (0, 90 * q, 0), 18)
        s.tubo([(q * 24, 52, 24), (q * 26, 64, 23), (q * 27, 74, 21)], 4.6, 'ACO2', res=3, lados=7); pistao(s, (q * 20, 50, 32), (q * 24, 82, 27), 1.9)
        blindagem(s, [(77, 12), (77, 27), (84, 31), (98, 27), (101, 22), (101, 12), (95, 8), (82, 8)], 19, 38, 'CORPO', q, 3, .8); blindagem(s, [(80, 24), (84, 33), (97, 29.5), (99, 24)], 21, 39.6, 'BRA', q, 2, .85)
        s.caixa((q * 38.4, 89, 17), (1.4, 13, 2.4), .6, 'NEON'); [s.caixa((q * 38.2, 84 + k * 4.4, 11.8), (1.6, 2.4, 2.6), .4, 'ESC', seg=1) for k in range(4)]
        s.cil((q * 28, 102.4, 17.5), 7.6, 4, 'ACO2', rot=(90, 0, 0), v=20, b=.8); s.caixa((q * 28, 107.5, 17.4), (18, 9, 15), 2, 'ESC')
        for k in range(4): s.caixa((q * (28 + (k - 1.5) * 4.5), 112.6, 19.8), (4.1, 6.4, 6.6), 1.2, 'BRA', rot=(-8, 0, 0)); s.caixa((q * (28 + (k - 1.5) * 4.5), 111.6, 13.2), (4.0, 6.6, 6), 1.2, 'ACO2', rot=(12, 0, 0)); s.caixa((q * (28 + (k - 1.5) * 4.5), 115.2, 21.4), (2.8, 1.4, 2.4), .4, 'DET')
        s.caixa((q * 18.6, 109.6, 14.6), (5, 10, 5.4), 1.6, 'BRA', rot=(0, 0, q * -14))
        # ---- pernas dobradas: joelhos, canela e pé-propulsor
        leque(joe, 29, 54, lambda i: ('CORPO', 'CORPO', 'BRA', 'BRA', 'CORPO', 'CORPO', 'CORPO')[i], q, 8)
        s.tubo([(q * 54.4, y1 + 22 * math.cos(rd(a)), z1 + 22 * math.sin(rd(a))) for a in range(12, 169, 9)], .7, 'NEON', res=2, lados=4)
        blindagem(s, [(y1 + 8, z1 + 33), (y1 + 14, z1 + 45), (y1 + 27, z1 + 38), (y1 + 36, z1 + 22), (y1 + 33, z1 + 12), (y1 + 27, z1 + 20)], 31, 51, 'DET', q, 3, .72, b=.6)                      # joelheira
        for k in range(3): s.caixa((q * 50.6, y1 + 22.6 + k * 2.6, z1 + 33 - k * 5.2), (1.6, 8, 2), .5, 'LACA', rot=(-24, 0, 0), seg=1)
        s.torno([(3.4, 0), (3.4, 1.2), (2.2, 1.8), (0, 1.8)], 'ACO2', (q * 50.4, y1 + 26, z1 + 14.5), (0, 90 * q, 0), 6, 20)
        parafusos(s, [(q * 53.4, y1 - 16, z1 + 24.6), (q * 53.4, y1 + 2, z1 + 28.4), (q * 53.2, y1 + 17, z1 + 24.4)], 1.5, 'METAL', (0, 90, 0)); parafusos(s, [(q * 51.6, y0 - 9, z0 + 24), (q * 51.6, y0 + 10, z0 + 23.4)], 1.3, 'METAL', (0, 90, 0))
        s.caixa((q * 40, y1 - 2, z1 + 36.6), (15, 20, 2.4), .8, 'BRA', rot=(4, 0, 0)); [s.caixa((q * 40, y1 + 4 - k * 5, z1 + 38.2), (10, 2.2, 1.4), .4, 'ESC', rot=(4, 0, 0), seg=1) for k in range(3)]
        s.cil((q * 41, y1 + 20, z1 + 33), 5, 16, 'ACO2', rot=(0, 90, 0), v=22, b=.8); pistao(s, (q * 27, -30, 22), (q * 31, -52, 50), 2.2)
        o = s.placa([(-20, -11), (12, -11), (17, 0), (12, 11), (-20, 11), (-25, 0)], 3, 'BRA', (q * 41, y1 - 12, z1 + 37.5), (-14, 0, 90), 1, 24) if False else None
        blindagem(s, [(y1 - 26, z1 + 22), (y1 - 22, z1 + 36), (y1 - 38, z1 + 30), (y1 - 46, z1 + 18), (y1 - 44, z1 + 4), (y1 - 32, z1 + 2)], 30, 52, 'CORPO', q, 3, .8); tubeira(s, (q * 41, y1 - 45, z1 + 12), (96, 0, 0), 9.5, 15); s.chama((q * 41, y1 - 51, z1 + 11.4), 6.4, 24, (96, 0, 0))
        blindagem(s, [(y1 - 27, z1 + 25), (y1 - 24, z1 + 41), (y1 - 40, z1 + 45), (y1 - 52, z1 + 40), (y1 - 40, z1 + 34)], 37, 45, 'DET', q, 2, .8)          # espora
        s.caixa((q * 52.6, y1 - 34, z1 + 20), (1.6, 10, 2.4), .6, 'NEON2')
        # ---- lado: saia blindada, tubos e pistões entre o ombro e a perna
        blindagem(s, [(30, 8), (33, 17), (22, 26), (-26, 26), (-34, 17), (-32, 8), (-24, 5.4), (22, 5.4)], 30, 47, 'CORPO', q, 4, .82, vivo=None); blindagem(s, [(20, 12), (17, 23), (-6, 23), (-2, 12)], 34, 49, 'BRA', q, 2, .85); s.caixa((q * 47.4, -16, 17), (1.6, 18, 2.6), .7, 'NEON')
        [s.caixa((q * 48.8, 10 - k * 4, 17.5), (1.2, 2, 6.4), .4, 'ESC', rot=(20, 0, 0), seg=1) for k in range(4)]; s.tubo([(q * 33, 34, 30), (q * 40, 20, 30), (q * 40, -18, 31), (q * 34, -34, 38)], 2.1, 'LACA', res=8, lados=6); [s.toro((q * 40.4, 14 - k * 9, 30.3), 2.4, .7, 'DET', (90, 0, 0), 16, 5) for k in range(4)]
        s.tubo([(q * 32, 32, 33.5), (q * 37, 18, 34), (q * 37, -16, 35), (q * 32, -30, 41)], 1.1, 'COBRE', res=8)
    # ---- mochila de propulsores e asas dobradas
    s.loft([(-104, 13, 42, 60, 6), (-98, 19, 37, 68, 6), (-80, 20, 36, 70, 6), (-68, 17, 38, 64, 6)], 'CORPO', nu=32, nv=16, ang=24); s.caixa((0, -86, 70), (17, 22, 5), 1.6, 'BRA'); s.caixa((0, -104.6, 52), (12, 3, 13), 1, 'ESC'); [s.caixa((0, -106, 47.6 + k * 4.2), (9.4, 1.4, 1.8), .5, 'NEON2') for k in range(3)]
    s.torno([(6.4, 0), (6.4, 2), (4.6, 3), (0, 3)], 'NEON', (0, -86, 72), (0, 0, 0), 24); s.toro((0, -86, 73.4), 6.6, 1, 'DET', (0, 0, 0), 28, 6)
    for q in (1, -1):
        tubeira(s, (q * 11.5, -106, 62), (112, 0, q * 8), 8.4, 16); s.chama((q * 11.9, -113, 59.4), 5.6, 28, (112, 0, q * 8))
        s.cil((q * 22, -84, 62), 5, 8, 'ACO2', rot=(0, 90, 0), v=22, b=.8)
        # asa em 3 lâminas (binders) para cima e para trás
        for k, (comp, a, m, x) in enumerate(((72, 40, 'CORPO', 26), (60, 22, 'BRA', 27), (44, 4, 'DET', 28))):
            ca, sa = math.cos(rd(a)), math.sin(rd(a)); P = [(0, -4.5), (0, 5), (-comp * .7, 8.5), (-comp, 3.5), (-comp * .9, -1.5), (-comp * .4, -6)]; P = [(-84 + u * ca - v * 0 + v * sa * 1, 62 - u * sa + v * ca) for u, v in P]
            A = 14 + k * 17; R = Matrix.Translation((q * 23, 0, 62)) @ Matrix.Rotation(rd(q * A), 4, 'Y') @ Matrix.Translation((-q * 23, 0, -62)); novas = [blindagem(s, P, x - 1.7, x + 1.9, m, q, 1.2, .9, b=.35)]
            e0, e1 = [(-84 - comp * t * ca + 2 * sa, 62 + comp * t * sa + 2.2 * ca) for t in (.25, .82)]; novas.append(s.tubo([(q * (x + 2.1), *e0), (q * (x + 2.1), *e1)], .6, 'NEON', res=1, lados=4)); novas.append(s.tubo([(q * (x - 1.9), *e0), (q * (x - 1.9), *e1)], .6, 'NEON', res=1, lados=4))
            for o in novas: o.matrix_world = R @ o.matrix_world
            bpy.context.view_layer.update()
    # arco de proteção técnico, antena e farolins
    s.tubo([(-19, -62, 44), (-20, -62, 66), (-13, -63, 75), (13, -63, 75), (20, -62, 66), (19, -62, 44)], 2.4, 'ACO2', res=3, lados=6); [s.caixa((x, -63, 75.4), (5, 4.6, 3), .9, 'DET') for x in (-8, 8)]
    for q in (1, -1): s.caixa((q * 13, -99, 33), (16, 3, 5), 1, 'ESC'); s.caixa((q * 13, -100.6, 33), (13, 1.6, 2.6), .7, 'FAROLIN')
    s.difusor(-98, 50, 8); s.banco('LACA', 'DET', cinto='NEON'); s.volante(m='ACO2', d='NEON'); s.rodas('turbina', 'BRA', 'NEON')

def riscas(s, o, nu, f):
    """pinta as tiras ao comprido do loft (por ângulo, por isso saem direitas): f(graus, y) -> material"""
    me = o.data; ind = {}
    for k, p in enumerate(me.polygons):
        if len(p.vertices) != 4: continue
        a = ((k % nu) + .5) / nu * 360; a = a - 360 if a > 180 else a; n = f(a, p.center.y)
        if n is None: continue
        i = me.materials.find(s.M[n].name)
        if i < 0: me.materials.append(s.M[n]); i = len(me.materials) - 1
        p.material_index = i
def ndir(a, b): return [math.degrees(t) for t in (V(b) - V(a)).normalized().to_track_quat('Z', 'Y').to_euler()]
def cruz(s, loc, r, m, rot, e=1.4): t = r * .34; s.placa([(-t, -r), (t, -r), (t, -t), (r, -t), (r, t), (t, t), (t, r), (-t, r), (-t, t), (-r, t), (-r, -t), (-t, -t)], e, m, loc, rot, .3)

TINTA['senna'] = dict(corpo='ffd21a', det='0f8a3c', escuro='123a8c', jante='d9b24a', neon='3ae06a')
@kart
def k_senna(s):
    """homenagem aos F1 do fim dos anos 80: baixo, largo, nariz afiado, amarelo com faixas verde e azul, pneus gordos e motor à vista"""
    az = s.M['AZ'] = s.cor('azul_s', '1546b8', .15, .22); ve = s.M['VE'] = s.cor('verde_s', '0f8a3c', .15, .22)
    def lados(a, y):   # verde por cima e azul por baixo, dos dois lados; ponta do nariz verde
        b = a if abs(a) <= 90 else math.copysign(180 - abs(a), a)
        return 'VE' if y > 98 else 'AZ' if y > 91 else 'VE' if 8 < b < 24 else 'AZ' if -16 < b < 0 else 'CARB' if b < -40 else None
    c = s.corpo = s.loft([(-106, 9, 15, 25, 2.6), (-90, 15, 11, 33, 2.8), (-66, 23, 8, 41, 3), (-34, 26, 7, 40, 3.2), (4, 25, 7, 35, 3.2), (32, 20, 8, 31, 3), (66, 14, 10, 24, 2.8), (98, 9.5, 12, 19, 2.6), (118, 6, 13, 17, 2.4)], nu=48, nv=86); riscas(s, c, 48, lados)
    s.cockpit(larg=36, comp=66, y=-22, borda='LACA', rr=11); s.caixa((0, -10, 4.8), (78, 150, 2), .8, 'CARB')
    for q in (1, -1):
        p = s.loft([(-80, 8, 8, 17, 3.4), (-56, 14, 6.4, 26, 4), (-14, 16.5, 6.4, 28, 4.2), (22, 15, 6.6, 26, 4.2), (31, 13, 7.4, 23, 4)], nu=40, nv=34, add=False); riscas(s, p, 40, lados); p.location.x = q * 34; bpy.context.view_layer.update()
        s.corta(p, s.caixa((q * 34, 32, 16), (22, 16, 12), 3)); s.p(p, None, 50)
        for k in range(6): s.caixa((q * 34, 24.6, 11.4 + k * 2), (21, .9, .8), .3, 'METAL', seg=1)
        for k in range(6): s.caixa((q * 36, -30 - k * 5, s.topo(q * 36, -30 - k * 5, p).z + .4), (17, 2.6, 1.2), .5, 'CARB', rot=(-24, 0, 0), seg=1)
        s.torno([(9, 0), (9, .7), (8, .9), (0, .9)], 'BRANCO', (q * 50.2, -6, 17.5), (0, 90 * q, 0), 32); s.tubo([(q * 51.4, -8, 20.4), (q * 51.4, -5.6 if q > 0 else -6.4, 22.4), (q * 51.4, -6, 12.8)], 1, 'AZ', res=1, lados=4)
        s.placa([(-20, 0), (16, 0), (20, 7), (-12, 10)], 1.2, 'CARB', (q * 23, 40, 7), (90, 0, 90 + q * 10), .3)
        for (y, z, R, W, x) in (RF, RT):
            cx, cb = s.lado(q, y, 22), s.lado(q, y, 14)
            for dy in (15, -12): s.tubo([(cx.x, y + dy, 23), (q * (x - 9), y, z + 7)], 1.2, 'METAL', res=2, lados=5); s.tubo([(cb.x, y + dy, 13), (q * (x - 9), y, z - 5)], 1.2, 'METAL', res=2, lados=5)
            s.cil((q * (x - 11), y, z), 7.4, 5, 'CARB', rot=(0, 90, 0), b=.6); s.tubo([(cx.x, y - 4, 25), (q * (x - 10), y - 2, z + 1)], 2, 'VE', res=1, lados=6)
        # motor à vista com coletores
        for k in range(4): s.tubo([(q * 9, -66 - k * 6, 38), (q * 17, -67 - k * 6, 35), (q * 20, -72 - k * 6, 24), (q * 16, -98, 20)], 1.7, 'COBRE', res=6, lados=6)
        s.escape([(q * 16, -92, 20), (q * 15, -106, 21), (q * 15, -112, 22)], 3.8, 'METAL'); s.chama((q * 15, -117, 22.4), 3.4, 14)
        for k in range(4): s.torno([(1.5, 0), (1.6, 5), (3, 8.4), (2.5, 8), (1.2, 4)], 'METAL', (q * 4.4, -66 - k * 7, 39), (0, q * 8, 0), 18)
        s.retrovisores(14, 40, 25, 'CORPO') if q > 0 else None
    # tomada de ar em arco atrás da cabeça
    ab = s.loft([(-96, 3, 32, 38, 2.4), (-76, 6.5, 34, 50, 2.6), (-62, 9, 38, 66, 2.8), (-54, 9.6, 42, 70, 3)], nu=40, nv=24, add=False); riscas(s, ab, 40, lambda a, y: 'VE' if (18 < abs(a) < 38 or 142 < abs(a) < 162) and a > 0 else 'AZ' if (0 < a < 12 or a > 168) else None); s.corta(ab, s.caixa((0, -53, 61), (12.5, 14, 11), 3.4)); s.p(ab, None, 50)
    # asas largas e baixas
    s.asa(114, 11, 100, 20, 'CORPO', 'VE', 5, None, 'AZ', 14); s.asa(101, 18.5, 80, 7, 'VE', 'VE', 22, None, None, 1)
    s.asa(-108, 58, 88, 22, 'CORPO', 'VE', 12, (-98, 24), 'AZ', 26); s.asa(-106, 44, 82, 11, 'VE', 'VE', 10, None, None, 2); s.asa(-106, 32, 60, 9, 'CARB', 'CARB', 10, None, None, 1)
    s.caixa((0, -111, 19), (7, 3, 6), 1, 'FAROLIN'); s.difusor(-104, 62, 6)
    s.friso([(0, 14), (0, 112)], .9, 'VE'); [s.friso([(q * 4, 14), (q * 3, 80)], .5, 'AZ') for q in (1, -1)]
    s.estrela((0, 74, s.topo(0, 74).z + .5), 6, 'BRANCO', (-12, 0, 0), 1); s.banco('LACA', 'VE', larg=15, cinto='AZ'); s.volante(m='LACA', d='VE', y=4, z=42)
    for (y, z, R, W, x) in (RF, RT): pass
    s.rodas('malha', 'OURO', 'VE')

TINTA['motaneve'] = dict(corpo='1d7ff2', det='ff5a1f', escuro='0d1f3d', jante='d8dde5', neon='9ff3ff')
@kart
def k_motaneve(s):
    """mota de neve de competição: esquis em lâmina, lagarta larga, capô em bico, vidro defletor, gelo a saltar"""
    ge = s.M['GELO'] = s.cor('gelo', 'c9f3ff', .1, .12); s.M['NEVE'] = s.cor('neve', 'f6fbff', 0, .75); a0 = len(s.pecas)
    # lagarta única larga: duas correias com sapatas
    for q in (1, -1):
        cam = [(-104, 24), (-98, 11), (-84, 3.4), (-20, 3.4), (-8, 9), (-4, 20), (-12, 30), (-30, 33), (-86, 34), (-100, 31)]
        s.loft([(-103, 3, 18, 27, 4, q * 22), (-94, 13, 6, 32, 4, q * 22), (-20, 13, 5, 31, 4, q * 22), (-8, 4, 14, 25, 4, q * 22)], 'PRETO', nu=24, nv=20)
        P = cam + [cam[0]]; D = [0]
        for u, v in zip(P, P[1:]): D.append(D[-1] + math.dist(u, v))
        for k in range(34):
            d = D[-1] * k / 34; i = max(j for j in range(len(P) - 1) if D[j] <= d + 1e-6); t = (d - D[i]) / (D[i + 1] - D[i]); y = P[i][0] + (P[i + 1][0] - P[i][0]) * t; z = P[i][1] + (P[i + 1][1] - P[i][1]) * t
            an = math.degrees(math.atan2(P[i + 1][1] - P[i][1], P[i + 1][0] - P[i][0])); s.caixa((q * 22, y, z), (31, 3.4, 3.6), .7, 'PNEU', rot=(an, 0, 0), seg=1)
        for k, y in enumerate((-92, -72, -52, -32)): s.torno([(9.4, 0), (9.4, 2), (7, 3), (3, 2.4), (2.4, 4), (0, 4)], 'JANTE' if k % 2 else 'METAL', (q * 37, y, 15), (0, 90 * q, 0), 24)
        s.caixa((q * 38, -60, 15), (2.4, 78, 4), 1, 'DET')
        # esqui
        E = V((q * 41, 0, 0)); VV = []; FF = []; ys = np.linspace(8, 112, 22)
        for y in ys:
            t = (y - 8) / 104; z = 2.4 + (max(0, t - .62) / .38) ** 2 * 26; w = 9.6 * (1 - max(0, t - .7) * 1.6)
            VV += [(q * 41 - w, y, z), (q * 41 - w * .5, y, z + 2.6), (q * 41 + w * .5, y, z + 2.6), (q * 41 + w, y, z), (q * 41, y, z - 1.4)]
        for i in range(len(ys) - 1): FF += [(i * 5 + j, i * 5 + (j + 1) % 5, (i + 1) * 5 + (j + 1) % 5, (i + 1) * 5 + j) for j in range(5)]
        FF += [tuple(range(5)), tuple(range(len(VV) - 5, len(VV)))]; s.malha(VV, FF, 'DET', 40)
        s.tubo([(q * 41, 92, 13), (q * 41, 104, 30), (q * 41, 92, 26), (q * 41, 78, 9)], 1.4, 'LACA', res=6); s.caixa((q * 41, 54, 6), (7, 20, 6), 1.6, 'LACA'); s.tubo([(q * 41, 54, 8), (q * 39, 52, 26)], 3, 'METAL', res=1, lados=7)
    for o in s.pecas[a0:]: o['tag'] = 'lagartas'
    mold = lambda x, y, z: 'LACA' if z < 15 else ('BRANCO' if 20 < z - abs(x) * .12 < 24 and y > -10 else None)
    c = s.corpo = s.loft([(-102, 20, 36, 48, 3.4), (-84, 31, 32, 50, 3.6), (-52, 35, 24, 46, 3.6), (-16, 36, 9, 38, 3.4), (24, 35, 9, 40, 3.1), (54, 29, 11, 40, 2.9), (80, 19, 15, 33, 2.6), (100, 8, 19, 26, 2.4)], nu=48, nv=76, pinta=mold)
    s.cockpit(borda='DET', larg=40)
    for q in (1, -1):
        for zz, m in ((25, 'METAL'), (15, 'METAL')): s.tubo([(q * 24, 64, zz + 4), (q * 38, 54, zz)], 1.6, m, res=2, lados=6)
        s.tubo([(q * 27, 44, 34), (q * 38, 52, 22)], 3.2, 'DET', res=1, lados=7); [s.toro((q * (28.6 + k * 1.5), 45 + k * 1.1, 32.3 - k * 1.7), 3.9, .8, 'METAL', (0, q * 52, 20 * q), 16, 5) for k in range(6)]
        y = s.frente(q * 12, 27).y; s.placa([(q * -8, -2.6), (q * 5, .2), (q * 8, 5), (q * -7, 1.8)][::q], 7, 'LACA', (q * 12.6, y - 1, 27.4), (84, 0, q * -36), .8, 24); s.placa([(q * -6.6, -1.5), (q * 4.4, .8), (q * 6.4, 3.8), (q * -5.8, 1.1)][::q], 8.6, 'NEON', (q * 12.6, y - 1, 27.4), (84, 0, q * -36), .4, 24)
        s.farol(q * 5, s.frente(q * 5, 21.6).y - .4, 21.6, 2.4, 'LUZ', 'LACA', rot=(-88, 0, 0), fundo=3)
        blindagem(s, [(56, 22), (40, 34), (-4, 34), (-22, 26), (-8, 18), (36, 16)], 33, 40, 'CORPO', q, 3, .8, vivo='DET'); s.friso([(q, 46, 30), (q, 10, 31), (q, -30, 36)], .8, 'NEON', 'lado')
        for k in range(4): s.caixa((q * 39.6, 22 - k * 6, 26), (1.6, 3, 7), .5, 'LACA', rot=(22, 0, 0), seg=1)
        for k in range(3): s.placa([(0, 0), (12, 2), (3, 6)], 1.4, 'LACA', (q * 17, 40 + k * 9, s.topo(q * 17, 40 + k * 9).z - .6), (90, 0, 90), .3)
        s.escape([(q * 34, 10, 14), (q * 43, 0, 15), (q * 44, -24, 20), (q * 40, -50, 40), (q * 34, -98, 47)], 3, 'METAL'); s.chama((q * 32.8, -106, 48.4), 3.4, 15)
        s.tubo([(q * 14, 26, 41), (q * 24, 21, 48), (q * 31, 16, 47)], 1.8, 'LACA', res=4); s.caixa((q * 31, 16, 47), (9, 5, 5), 2, 'DET')
        # cristais de gelo espetados
        for (y, z, r, h, a) in ((-70, 48, 3.4, 20, -30), (-80, 48, 2.6, 14, -44), (-60, 46, 2.4, 12, -18)): s.torno([(r, 0), (r * .9, h * .6), (0, h)], 'GELO', (q * 28, y, z), (a * -1, q * 22, 0), 6, 10)
    # vidro defletor
    n = 14; VV = [((14 + 9 * t) * math.sin(rd(-62 + 124 * i / n)) * 1.15, 40 - 12 * t + 9 * math.cos(rd(-62 + 124 * i / n)) - 6, 39 + 22 * t) for t in np.linspace(0, 1, 6) for i in range(n + 1)]; FF = [(j * (n + 1) + i, j * (n + 1) + i + 1, (j + 1) * (n + 1) + i + 1, (j + 1) * (n + 1) + i) for j in range(5) for i in range(n)]
    o = s.malha(VV, FF, 'GELO', 70, add=False); md = o.modifiers.new('s', 'SOLIDIFY'); md.thickness = 1; aplicar(o); s.p(o, None, 70); s.tubo([VV[i] for i in range(75, 90, 2)], .9, 'DET', res=2)
    s.friso([(0, 46), (0, 94)], 1.1, 'DET'); s.estrela((0, 66, s.topo(0, 66).z + .6), 8, 'BRANCO', (-22, 0, 0), 1.2, 6); s.estrela((0, 66, s.topo(0, 66).z + 1), 4.4, 'NEON', (-22, 0, 30), 1.4, 6)
    s.asa(-100, 66, 74, 16, 'CORPO', 'DET', 12, (-92, 48), 'BRANCO', 14); s.caixa((0, -103, 42), (34, 3, 4), 1.2, 'FAROLIN')
    for (x, y, z, r) in ((-12, -101, 50, 5), (6, -98, 51, 6), (15, -100, 49.6, 4.2), (-2, 92, 30, 3)): s.esf((x, y, z), (r * 1.5, r, r * .55), 'NEVE', 16, 8)
    s.banco('LACA', 'DET', cinto='NEON'); s.volante(d='DET')

TINTA['limpaneves'] = dict(corpo='ff9a1f', det='20232b', escuro='20232b', jante='ffd84a', neon='ffd84a')
@kart
def k_limpaneves(s):
    """limpa-neves: lâmina enorme em curva cheia de neve, cabina aberta, pirilampos, correntes nos pneus e espalhador de sal atrás"""
    s.M['NEVE'] = s.cor('neve', 'f4faff', 0, .8); s.M['SAL'] = s.cor('sal', 'cfe4f2', 0, .7); s.M['AM'] = s.cor('ambar', 'ffb01f', 0, .2, 4)
    c = s.corpo = s.loft([(-104, 38, 12, 34, 6), (-92, 43, 9, 40, 6), (-58, 44, 8, 42, 6), (-22, 43, 8, 38, 6), (14, 42, 8, 40, 6), (50, 40, 9, 44, 5.4), (76, 36, 11, 41, 5), (86, 30, 14, 36, 4.6)],
                         bojos=((RF[0], 6, 10, 24), (RT[0], 7, 10, 28)), nu=52, nv=76, ang=34, pinta=lambda x, y, z: 'DET' if z < 14 else None); riscas(s, c, 52, lambda a, y: 'BRANCO' if -8 < (a if abs(a) <= 90 else math.copysign(180 - abs(a), a)) < 7 else None)
    s.arcos(vivo='DET'); s.cockpit(borda='LACA'); s.chassis(60)
    # lâmina: folha curva, mais alta à direita, com reforços e cutelo
    n = 26; m = 12; VV = []; FF = []
    for j in range(m + 1):
        t = j / m; pr = 10 * math.sin(math.pi * t) ** 1.0
        for i in range(n + 1):
            u = i / n * 2 - 1; alt = 40 + 7 * abs(u) ** 2; VV.append((u * 59, 116 - 13 * abs(u) ** 1.5 - pr * .9 + (9 if j == m else 6 * t ** 3), 3 + alt * t))
    for j in range(m): FF += [(j * (n + 1) + i, j * (n + 1) + i + 1, (j + 1) * (n + 1) + i + 1, (j + 1) * (n + 1) + i) for i in range(n)]
    o = s.malha(VV, FF, 'CORPO', 60, add=False); md = o.modifiers.new('s', 'SOLIDIFY'); md.thickness = 2.6; md.offset = 0; aplicar(o); s.pinta(o, lambda x, y, z: ('LACA' if int((x + z * .9 + 200) // 9) % 2 else 'MOST') if z < 11 else None); s.p(o, None, 60)
    s.tubo([VV[m * (n + 1) + i] for i in range(0, n + 1, 2)], 1.7, 'LACA', res=2); s.tubo([V(VV[i]) - V((0, 0, .6)) for i in range(0, n + 1, 2)], 1.9, 'METAL', res=2)
    for q in (1, -1):
        s.tubo([VV[j * (n + 1) + (n if q > 0 else 0)] for j in range(0, m + 1, 2)], 1.6, 'LACA', res=2)
        for x in (12, 34): s.placa([(-12, -14), (4, -16), (0, 0), (2, 17), (-8, 16)], 2.4, 'DET', (q * x, 98 - x * .12, 24), (90, 0, 90), .5)
        pistao(s, (q * 20, 78, 20), (q * 24, 100, 13), 3); pistao(s, (q * 16, 82, 34), (q * 20, 100, 36), 2.4); s.tubo([(q * 59, 104, 46), (q * 60, 103, 66)], 1, 'LACA', res=1); s.esf((q * 60, 103, 67.6), 2.6, 'DET' if False else 'FAROLIN', 12, 8)
        s.farol(q * 27, 87, 32, 6.4, 'LUZ', 'LACA', rot=(-88, 0, 0)); s.farol(q * 13, 88, 32, 4, 'LUZ', 'LACA', rot=(-88, 0, 0))
        s.farol(q * 27, 74, s.topo(q * 27, 74).z + 6, 5.4, 'LUZ', 'LACA', rot=(-90, 0, 0)); s.caixa((q * 27, 72, s.topo(q * 27, 72).z + 1), (4, 5, 4), 1, 'LACA')
        s.escape([(q * 40, -46, 40), (q * 42, -52, 52), (q * 42, -54, 80), (q * 43, -60, 88)], 3.6, 'METAL'); s.torno([(5, 0), (5, 22)], 'DET', (q * 42, -54, 54), (0, 0, 0), 18); s.chama((q * 43.4, -63, 91), 3.6, 14, (50, 0, 0))
        s.caixa((q * 46, -6, 13), (9, 62, 9), 2.6, 'DET'); s.caixa((q * 50.6, -6, 14), (1.4, 54, 3), .5, 'AM'); [s.caixa((q * 46, 14 - k * 13, 18.2), (7, 8, 1.4), .4, 'METAL', seg=1) for k in range(4)]
        s.caixa((q * 26, -105, 26), (16, 2.6, 5), 1, 'FAROLIN'); pass
        for k in range(5): s.caixa((q * 20, 50 + k * 5, s.topo(q * 20, 50 + k * 5).z + .3), (13, 2.4, 1.3), .5, 'LACA', rot=(-18, 0, 0), seg=1)
    # neve apanhada pela lâmina e salpicos
    R_ = random.Random(5)
    for k in range(22): u = R_.uniform(-1, 1); r = R_.uniform(5, 10) * (1.1 - .4 * abs(u)); s.esf((u * 50, 112 - 9 * abs(u) + R_.uniform(-2, 4), 5 + r * .5 + R_.uniform(0, 13) * (1 - abs(u) * .5)), (r, r * .8, r * .72), 'NEVE', 14, 9)
    for (x, y, z, r) in ((-30, -88, 44, 6), (34, 60, 47, 5)): s.esf((x, y, z), (r * 1.5, r, r * .5), 'NEVE', 14, 8)
    # barra de pirilampos no arco
    s.tubo([(-31, -56, 40), (-32, -57, 72), (-26, -58, 80), (26, -58, 80), (32, -57, 72), (31, -56, 40)], 2.6, 'LACA', res=3, lados=7); s.caixa((0, -58, 84), (46, 8, 3), 1.2, 'DET')
    for x in (-17, 17): s.torno([(5.4, 0), (5.4, 2), (4.8, 2.2), (4.6, 8), (2.6, 10.6), (0, 11)], 'AM', (x, -58, 85.4), (0, 0, 0), 24); s.torno([(5.8, -1), (5.8, 1.4), (5.2, 1.6)], 'METAL', (x, -58, 85.4), (0, 0, 0), 24)
    [s.farol(x, -53, 83, 3.4, 'LUZ', 'LACA', rot=(-92, 0, 0), fundo=3) for x in (-6, 6)]
    # funil do sal e prato espalhador
    s.loft([(-108, 22, 60, 66, 7), (-104, 26, 42, 68, 7), (-76, 26, 42, 68, 7), (-72, 22, 60, 66, 7)], 'DET', nu=28, nv=14, ang=24); s.esf((0, -90, 66), (22, 13, 8), 'SAL', 26, 10); s.tubo([(-25, -106, 68), (25, -106, 68), (25, -74, 68), (-25, -74, 68), (-25, -106, 68)], 1.5, 'CORPO', res=1)
    for k in range(5): s.placa([(-3, -5), (0, -5), (5, 5), (2, 5)], .8, 'MOST', ((k - 2) * 9, -106.6, 54), (90, 0, 180), .15)
    s.torno([(12, 0), (12, 1.6), (4, 2.6), (0, 2.6)], 'METAL', (0, -112, 17), (0, 0, 0), 28); s.cil((0, -108, 28), 3.4, 22, 'METAL'); [s.caixa((8 * math.cos(k * 1.047), -112 + 8 * math.sin(k * 1.047), 20), (7, 1, 3), .3, 'DET', rot=(0, 0, k * 60), seg=1) for k in range(6)]
    s.banco('BANCO', 'CORPO', cinto='AM'); s.volante(d='CORPO'); s.rodas('cinco', 'JANTE', 'DET')
    for (y, z, R, W, x) in (RF, RT):
        for q in (1, -1):
            for k in range(10):
                a = k * math.tau / 10; o = s.tubo([(q * (x - W * .46), y + math.cos(a) * (R + .7), z + math.sin(a) * (R + .7)), (q * x, y + math.cos(a + .16) * (R + 1.2), z + math.sin(a + .16) * (R + 1.2)), (q * (x + W * .46), y + math.cos(a) * (R + .7), z + math.sin(a) * (R + .7))], .85, 'METAL', res=2, lados=4); o['tag'] = 'rodas'

TINTA['maca'] = dict(corpo='f3f7f8', det='18b59a', escuro='0f4f52', jante='d8dde5', neon='4affb0')
@kart
def k_maca(s):
    """maca de urgência a 140 à hora: colchão, lençol a voar, soro, monitor cardíaco, garrafas de oxigénio a jato e sirenes"""
    s.M['LENC'] = s.cor('lencol', 'bfeee6', 0, .7); s.M['SORO'] = s.cor('soro', '7dff9a', 0, .15, 1.2); s.M['ECRA'] = s.cor('ecra', '06281f', 0, .2); s.M['OXI'] = s.cor('oxi', '1f9ad6', .3, .3)
    c = s.corpo = s.loft([(-104, 32, 22, 40, 5), (-94, 38, 17, 44, 5), (-54, 39, 15, 44, 5), (-20, 38, 14, 38, 5), (16, 38, 14, 38, 5), (60, 37, 15, 38, 5), (90, 34, 18, 37, 5), (100, 28, 22, 34, 5)], nu=44, nv=60, ang=40, pinta=lambda x, y, z: 'DET' if z < 24 else None)
    s.cockpit(borda='DET'); s.chassis(44, 180)
    # estrutura cromada em tesoura e grades
    for q in (1, -1):
        s.tubo([(q * 40, 98, 20), (q * 41, 60, 19), (q * 41, -60, 19), (q * 38, -100, 22)], 2.6, 'METAL', res=6, lados=7); s.tubo([(q * 30, 80, 8), (q * 30, -86, 8)], 2.2, 'METAL', res=1, lados=6)
        for a, b in (((58, 9), (10, 20)), ((10, 9), (58, 20)), ((-24, 9), (-70, 20)), ((-70, 9), (-24, 20))): s.tubo([(q * 33, *a), (q * 33, *b)], 1.6, 'METAL', res=1, lados=6)
        for (y, z, R, W, x) in (RF, RT):
            s.tubo([(q * (x - 13), y, z), (q * (x - 12), y, z + R + 5), (q * x, y, z + R + 6), (q * (x + W * .62), y, z + R + 3), (q * (x + W * .62), y, z)], 2.2, 'METAL', res=5, lados=7); s.placa([(R * 1.16 * math.cos(rd(a)), R * 1.16 * math.sin(rd(a))) for a in range(20, 161, 10)] + [(R * 1.02 * math.cos(rd(a)), R * 1.02 * math.sin(rd(a))) for a in range(160, 19, -10)], W * .9, 'DET', (q * x, y, z), (90, 0, 90), .5)
        # grade lateral
        s.tubo([(q * 41, 44, 38), (q * 42, 42, 54), (q * 42, 36, 57), (q * 42, -8, 57), (q * 42, -14, 54), (q * 41, -16, 38)], 1.7, 'METAL', res=4, lados=6); [s.tubo([(q * 41, y, 38), (q * 42, y, 57)], 1.1, 'METAL', res=1) for y in (30, 18, 6, -4)]
        s.caixa((q * 43.2, 14, 47), (1.8, 18, 11), 1, 'DET'); cruz(s, (q * 44.4, 14, 47), 4.4, 'BRANCO', (90, 0, 90), .8)
        # oxigénio a jato
        s.torno([(0, 0), (6, 1.4), (8.6, 5), (8.8, 9), (8.8, 40), (7.6, 45), (4, 48), (3.4, 54), (0, 54)], 'OXI', (q * 22, -58, 52), (90, 0, 0), 28); s.toro((q * 22, -70, 52), 9, 1, 'METAL', (90, 0, 0), 28, 6); s.toro((q * 22, -92, 52), 9, 1, 'METAL', (90, 0, 0), 28, 6); tubeira(s, (q * 22, -112, 52), (90, 0, 0), 5.6, 10, 'NEON', 'METAL'); s.chama((q * 22, -117, 52), 4.6, 22); s.cil((q * 22, -104, 59), 2.4, 3, 'VERM', v=8)
        s.caixa((q * 22, -84, 43), (12, 34, 4), 1.2, 'METAL')
        # seringas-escape
        s.torno([(5, 0), (5, 24), (3.4, 26), (1.6, 29), (1.4, 33), (.5, 33.4), (.4, 46), (0, 46)], 'VIDRO', (q * 48, 30, 13), (90, 0, 0), 22) if False else None
        s.torno([(5, 0), (5, 26), (3.6, 28.4), (1.6, 30), (1.5, 34), (.6, 34.4), (.4, 48), (0, 48)], 'SORO', (q * 47, 0, 26), (-90, 0, 0), 22); [s.toro((q * 47, 3 + k * 5, 26), 5.1, .35, 'LACA', (90, 0, 0), 22, 4) for k in range(5)]; s.cil((q * 47, -6, 26), 1.4, 14, 'METAL', rot=(90, 0, 0)); s.cil((q * 47, -13, 26), 5.6, 1.6, 'BRANCO', rot=(90, 0, 0)); s.toro((q * 47, 0, 26), 6, .9, 'BRANCO', (90, 0, 0), 22, 5)
        s.tubo([(q * 38, 10, 26), (q * 44, 10, 26)], 2, 'METAL', res=1); s.tubo([(q * 38, -4, 24), (q * 44, -3, 26)], 2, 'METAL', res=1)
        p = s.frente(q * 22, 29); s.farol(q * 23, p.y, 28.6, 5.4, 'LUZ', 'METAL', rot=(-88, 0, 0)); s.caixa((q * 24, -104.6, 33), (13, 2.6, 5), 1, 'FAROLIN')
    # colchão e lençol à frente
    s.caixa((0, 58, 41), (66, 66, 8), 3.4, 'DET', seg=4); n = 18; m = 16; VV = []; FF = []
    for j in range(m + 1):
        for i in range(n + 1):
            u = i / n * 2 - 1; v = j / m; x = u * 44; y = 26 + v * 60; z = 46.2 + .7 * math.sin(v * 13 + u * 5) + .5 * math.sin(u * 11); fo = max(0, abs(u) - .78) / .22; z -= fo ** 1.3 * (13 + 3 * math.sin(v * 17)); x = math.copysign(min(abs(x), 35) + fo * (1.6 + 1.4 * math.sin(v * 21)), x); VV.append((x, y, z))
    for j in range(m): FF += [(j * (n + 1) + i, j * (n + 1) + i + 1, (j + 1) * (n + 1) + i + 1, (j + 1) * (n + 1) + i) for i in range(n)]
    o = s.malha(VV, FF, 'LENC', 70, add=False); md = o.modifiers.new('s', 'SOLIDIFY'); md.thickness = 1.2; aplicar(o); s.pinta(o, lambda x, y, z: 'BRANCO' if y < 37 else None); s.p(o, None, 70)
    # monitor cardíaco no capô
    s.caixa((0, 74, 58), (40, 15, 25), 3, 'CORPO', rot=(-14, 0, 0), seg=4); s.caixa((0, 66.6, 57.4), (33, 2, 18), 1.6, 'ECRA', rot=(-14, 0, 0)); s.caixa((0, 81.6, 60.6), (33, 2, 18), 1.6, 'ECRA', rot=(-14, 0, 0))
    ecg = [(-15, 0), (-9, 0), (-7, 2), (-5, 0), (-3, -2.4), (-1, 7), (1.4, -5.6), (3, 0), (7, 0), (8.6, 2.4), (10, 0), (15, 0)]
    for y, zz, f in ((65.2, 57, 1), (83, 61, -1)): s.tubo([(f * a, y - (b * .24 if f > 0 else b * .24), zz + b) for a, b in ecg], .75, 'NEON', res=1, lados=4)
    s.cil((-13, 74, 71), 2, 2.4, 'VERM', v=12); s.cil((-7, 74, 71), 2, 2.4, 'MOST', v=12); s.cil((12, 74.4, 71.4), 3.2, 3, 'DET', v=20)
    # sirenes, soro e almofada
    for x, mt in ((-23, 'OLHO'), (23, 'NEON')): s.torno([(5, 0), (5, 2), (4.4, 2.2), (4.2, 7), (2.4, 9.4), (0, 9.8)], mt, (x * 1.25, 90, 45), (0, 0, 0), 22); s.torno([(5.6, -1), (5.6, 1.4), (4.8, 1.6)], 'METAL', (x * 1.25, 90, 45), (0, 0, 0), 22)
    s.tubo([(34, -62, 40), (34, -63, 104), (30, -63, 110), (22, -63, 110)], 1.5, 'METAL', res=4, lados=6); s.tubo([(34, -63, 104), (39, -63, 110), (46, -63, 110)], 1.5, 'METAL', res=4, lados=6)
    for x, mt in ((22, 'SORO'), (46, 'LENC')): s.caixa((x, -63, 96), (11, 5, 19), 2.4, mt, seg=4); s.caixa((x, -65.8, 98), (6, .8, 6), .3, 'BRANCO', seg=1); s.cil((x, -63, 84.6), 1.6, 5, 'METAL'); s.tubo([(x, -63, 108), (x, -63, 104)], .7, 'METAL', res=1)
    s.tubo([(22, -63, 83), (20, -58, 66), (26, -50, 56), (24, -44, 50)], .9, 'SORO', res=8, lados=4); s.caixa((0, -60, 63), (30, 9, 17), 4, 'BRANCO', rot=(-12, 0, 0), seg=5); s.tubo([(-24, -58, 44), (-25, -62, 74), (-16, -64, 80), (16, -64, 80), (25, -62, 74), (24, -58, 44)], 2, 'METAL', res=4, lados=6)
    cruz(s, (0, -106, 32), 6, 'DET', (90, 0, 180), 1.6); cruz(s, (0, 101.4, 29), 5, 'DET', (90, 0, 0), 1.6); s.splitter(106, 70, 9, 'DET', 14); s.banco('DET', 'CORPO', cinto='LACA'); s.volante(d='DET'); s.rodas('cinco', 'JANTE', 'DET')

TINTA['sombras'] = dict(corpo='1a1226', det='8a3cff', escuro='08060d', jante='2a2036', neon='b45cff')
def mao(s, pulso, frente, q, e=1., m='LACA', unha='NEON'):
    """mão de sombra: palma e 5 dedos com garra, a agarrar o chão"""
    P = V(pulso); f = V(frente).normalized(); l = V((q, 0, 0)); l = (l - f * l.dot(f)).normalized(); c = P + f * 9 * e
    s.p(esfera(tuple(c), (9 * e, 10 * e, 5 * e), 20, 12, (math.degrees(math.asin(f.z)), 0, -math.degrees(math.atan2(f.x, f.y)))), m, 60)
    for k in range(4):
        b = c + l * (k - 1.5) * 4.8 * e + f * 6 * e; j = b + f * 9 * e + V((0, 0, 5.5 * e)); g = j + f * 8 * e - V((0, 0, 4 * e)); p = V((g.x + f.x * 5 * e, g.y + f.y * 5 * e, max(1.4, g.z - 9 * e)))
        s.tubo([b, j, g], 2.5 * e, m, raios=[1.1, 1, .8], res=5, lados=7); s.esf(j, 2.9 * e, m, 12, 8); s.tubo([g, g.lerp(p, .5) + f * 1.6 * e, p], 1.9 * e, unha, raios=[1, .8, .1], res=4, lados=6)
    b = c - l * 7.5 * e; j = b - l * 6 * e + f * 5 * e; p = V((j.x + f.x * 7 * e, j.y + f.y * 7 * e, max(1.4, j.z - 9 * e))); s.tubo([b, j, j.lerp(p, .6)], 2.6 * e, m, raios=[1.1, 1, .8], res=4, lados=7); s.tubo([j.lerp(p, .55), p], 1.8 * e, unha, raios=[1, .1], res=2, lados=6)
@kart
def k_sombras(s):
    """Trono de sombras: um trono gótico assente em fumo, arrastado por quatro mãos negras enormes"""
    s.M['FUMO'] = s.cor('fumo', '3a2458', 0, .8); s.M['FUMO2'] = s.cor('fumo2', '5c3a8c', 0, .8); s.M['PEDRA'] = s.cor('pedra', '2b2338', .15, .5)
    c = s.corpo = s.loft([(-102, 27, 12, 36, 4), (-88, 38, 8, 42, 4), (-54, 41, 7, 42, 4), (-18, 38, 7, 37, 4), (18, 37, 7, 37, 4), (50, 33, 8, 36, 3.6), (76, 23, 11, 30, 3), (92, 10, 15, 24, 2.6)], bojos=((RT[0], 5, 9, 27),), nu=48, nv=66, ang=34, pinta=lambda x, y, z: 'PEDRA' if z > 35 or z < 12 else None)
    s.arcos(vivo='NEON'); s.cockpit(borda='NEON'); s.chassis()
    # encosto gótico: arco ogival com pináculos, rosácea e olho
    og = [(-25, 0), (25, 0), (27, 34), (22, 52), (12, 67), (0, 80), (-12, 67), (-22, 52), (-27, 34)]
    s.placa(og, 6, 'CORPO', (0, -66, 38), (84, 0, 0), 1.4, 24); s.placa([(x * .78, 5 + y * .82) for x, y in og], 3, 'VEL' if False else s.cor('veludo_roxo', '3d1466', 0, .7), (0, -62.4, 39), (84, 0, 0), .8, 24)
    pp = [V((x * 1.0, -62.2 + (y * .1), 38 + y)) for x, y in og[1:]] + [V((-25, -62.2, 38))]; s.tubo(pp, 1.6, 'DET', res=1, lados=6)
    for (x, z0, h, r) in ((26, 70, 40, 3.6), (15, 98, 32, 3), (0, 112, 38, 3.6), (33, 48, 30, 3)):
        for q in ((1, -1) if x else (1,)):
            y = -66 - (z0 - 38) * -.02; s.torno([(r * 1.4, 0), (r * 1.4, 2), (r, 3), (r * .9, h * .4), (r * 1.3, h * .44), (r * .8, h * .5), (0, h)], 'PEDRA', (q * x, y, z0), (0, q * x * .35, 0), 8, 15); s.esf((q * x, y - 0, z0 + h * .44), r * .9, 'NEON', 12, 8)
    s.torno([(9, 0), (9, 2.4), (7, 3.2), (6.6, 1.6), (0, 1.6)], 'DET', (0, -58.6, 96), (-90, 0, 0), 30); s.esf((0, -57, 96), (6, 2.6, 6), 'NEON', 24, 14); s.esf((0, -55, 96), (1.3, 1.4, 5), 'LACA', 12, 10)
    [s.tubo([(9 * math.cos(k * math.tau / 8), -58, 96 + 9 * math.sin(k * math.tau / 8)), (14 * math.cos(k * math.tau / 8), -58.6, 96 + 14 * math.sin(k * math.tau / 8))], 1, 'DET', raios=[1, .2], res=1) for k in range(8)]
    for q in (1, -1):
        # braços do trono com caveira simples e cortina de fumo
        s.tubo([(q * 26, -58, 56), (q * 30, -34, 53), (q * 31, -14, 48)], 3.4, 'PEDRA', res=5, lados=8); s.esf((q * 31, -10, 49), (5, 6, 5.4), 'PEDRA', 18, 12); [s.esf((q * 31 + u * 2, -4.8, 50), (1.3, 1, 1.5), 'NEON', 10, 8) for u in (1, -1)]; s.tubo([(q * 31, -12, 46), (q * 32, -14, 38)], 3, 'PEDRA', res=1)
        # braços enormes à frente a puxar, e dois mais pequenos dos lados a empurrar
        s.tubo([(q * 20, 34, 32), (q * 34, 52, 44), (q * 36, 74, 34), (q * 32, 88, 17)], 6, 'CORPO', raios=[1.3, 1.1, .8, .62], res=10, lados=9); mao(s, (q * 32, 86, 17), (-q * .05, 1, -.28), q, 1.12, 'CORPO')
        s.tubo([(q * 34, 30, 46), (q * 37, 58, 50), (q * 37, 76, 38)], .7, 'NEON', res=8, lados=4); s.tubo([(q * 27, 50, 46), (q * 31, 68, 43), (q * 31, 82, 28)], .6, 'NEON', res=8, lados=4)
        s.tubo([(q * 30, -8, 24), (q * 45, 2, 32), (q * 50, 14, 22), (q * 49, 22, 12)], 3.8, 'CORPO', raios=[1.3, 1.1, .85, .7], res=9, lados=8); mao(s, (q * 49, 20, 12), (0, 1, -.35), q, .62, 'CORPO')
        # fumo: volutas a arrastar para trás
        for (x, y, z, L, h, r, m) in ((40, 34, 16, 60, 10, 7, 'FUMO'), (44, -10, 14, 64, 15, 7.5, 'FUMO2'), (34, -78, 26, 48, 20, 8, 'FUMO'), (22, -84, 18, 52, 9, 8, 'FUMO2'), (12, -80, 40, 54, 34, 6, 'FUMO')):
            s.tubo([(q * x, y, z), (q * (x + 5), y - L * .3, z + h * .2), (q * (x + 1), y - L * .62, z + h * .75), (q * (x + 7), y - L * .85, z + h * .8), (q * (x + 4), y - L, z + h * 1.35)], r, m, raios=[.55, 1, .8, .5, .06], res=9, lados=9)
        for (x, y, z, r) in ((38, 20, 12, 7), (45, -26, 13, 8), (36, -96, 20, 10), (24, -104, 15, 9)): s.esf((q * x, y, z), (r, r * 1.3, r * .8), 'FUMO' if r < 9 else 'FUMO2', 16, 10)
        s.tubo([(q * 13, -100, 24), (q * 15, -112, 27), (q * 12, -126, 34)], 4.6, 'NEON', raios=[1, .8, .1], res=6, lados=8); s.caixa((q * 25, -97.6, 33), (13, 3, 3), 1.2, 'NEON')
        p = s.frente(q * 9, 22); s.placa([(q * 2, -2), (q * 12, .6), (q * 13, 4), (q * 3, 1.6)][::q], 2, 'NEON', (0, 88, 23), (84, 0, 0), .4, 24)
        s.friso([(q, 40, 28), (q, 8, 25), (q, -36, 30)], .9, 'NEON', 'lado'); s.friso([(q * 8, 24), (q * 12, 56), (q * 7, 82)], .7, 'NEON')
        # correntes do trono às mãos
        for k in range(7): t = k / 6; s.toro((q * (18 + 12 * t), 50 + 36 * t, 41 - 7 * math.sin(math.pi * t) - 16 * t * t), 2.5, .75, 'METAL', (90 if k % 2 else 0, 0, 20 * q), 14, 6)
    s.torno([(3, 0), (2.4, 9), (1.4, 18), (0, 26)], 'PEDRA', (0, 84, 24), (-68, 0, 0), 8, 15); s.banco(s.cor('veludo_roxo2', '4a1a7a', 0, .7), 'DET', cinto='METAL'); s.volante(m='PEDRA', d='NEON')
    a0 = len(s.pecas); s.pneu(*RF, 'osso', 'PEDRA', 'NEON'); s.pneu(*RT, 'osso', 'PEDRA', 'NEON')
    for o in s.pecas[a0:]: o['tag'] = 'rodas'
