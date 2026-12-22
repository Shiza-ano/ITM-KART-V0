"""22/12: mobília do GALPÃO modelada a sério (Blender por código, com o núcleo dos LENDA 5.6). Exporta Resources/ITM_Teste/gal_<nome>.bytes (metros).
Eixos: X direita, Y = Z do Unity (a frente de cada peça é a que o ITMGalpao.cs já usava), Z cima. Uso: python3 moveis.py [nomes] [--fotos]"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'lendas_56')); sys.path.insert(0, '/home/claude/karts')
from nucleo import *
F = {}
def m(f): F[f.__name__] = f; return f
def C(s, h, metal=0., rug=.5, em=0.): n = 'cor_' + h; s.M[n] = s.cor(n, h, metal, rug, em); return n

@m
def sofa(s):
    v, e, t = C(s, 'b8242e'), C(s, '8a1820'), 'MADE'
    s.caixa((0, -2, 22), (330, 96, 20), 6, v); s.caixa((0, 40, 58), (326, 24, 66), 11, v, rot=(-8, 0, 0), seg=5)
    for i in (-1, 0, 1):
        s.caixa((i * 99, -8, 41), (97, 84, 20), 8, v, seg=5); s.caixa((i * 99, 27, 74), (95, 20, 48), 9, v, rot=(-12, 0, 0), seg=5)
        s.cil((i * 99, 15.6, 76), 2.4, 2, e, rot=(78, 0, 0), v=14)
    for q in (1, -1):
        s.caixa((q * 163, -4, 40), (28, 100, 50), 12, v, seg=5); s.torno([(0, 0), (13, 0), (14, 2), (13, 4), (0, 4)], e, (q * 163, -54, 52), (90, 0, 0), 24)
        for y in (-40, 38): s.torno([(3.6, 0), (5, 6), (4.4, 13)], t, (q * 150, y, 0), (0, 0, 0), 14)
    s.caixa((-104, 8, 62), (44, 14, 40), 7, C(s, 'ffc23d'), rot=(-22, 12, 8), seg=5); s.caixa((108, 6, 62), (42, 14, 40), 7, C(s, '2563eb'), rot=(-22, -10, -10), seg=5)
    # mesinha
    s.caixa((0, -118, 34), (120, 52, 5), 2, 'MAD'); s.caixa((0, -118, 14), (108, 42, 3), 1.2, 'MADE')
    for x in (52, -52):
        for y in (-138, -98): s.tubo([(x, y, 33), (x * 1.06, y + (y + 118) * .1, 0)], 2.2, 'METAL', res=1)
    s.caixa((-24, -112, 38), (26, 18, 3), 1, C(s, '2563eb'), rot=(0, 0, 14)); s.torno([(0, 0), (4, 0), (4.6, 10), (4, 10), (3.6, 1.4), (0, 1.4)], 'LOUCA', (30, -122, 36.5), (0, 0, 0), 20); s.toro((35.6, -122, 41.5), 2.6, .7, 'LOUCA', (90, 0, 0), 16, 6)
    for q in (1, -1): s.caixa((4 + q * 4.4, -126, 38.4), (7, 12, 3.6), 1.7, 'PRETO', rot=(0, 0, q * 16))   # comando
    s.caixa((4, -124, 38.6), (9, 6, 3), 1.2, 'PRETO')
    # móvel da TV, TV, consola, colunas
    s.caixa((0, -262, 26), (264, 52, 44), 3, 'MAD'); s.caixa((0, -235.4, 26), (250, 1.6, 36), .6, 'MADE')
    for x in (-84, 0, 84): s.caixa((x, -234.6, 26), (78, 2, 32), 1.2, 'MAD'); s.cil((x, -233, 36), 1.6, 3, 'OURO', rot=(90, 0, 0), v=12)
    s.caixa((0, -266, 132), (278, 6, 160), 2.4, 'PRETO'); s.caixa((0, -262.6, 133), (268, 1.4, 150), .5, 'VIDRO'); s.caixa((0, -266, 50), (90, 26, 4), 1.4, 'METAL'); s.caixa((0, -267, 56), (16, 6, 14), 1, 'METAL')
    s.caixa((62, -256, 54), (56, 36, 9), 2, 'LOUCA'); s.caixa((62, -237.6, 54), (50, 1, 2), .3, 'NEON')
    for q in (1, -1):
        s.caixa((q * 160, -262, 48), (34, 34, 96), 2.4, 'MADE')
        for z, r in ((68, 12), (36, 13.5)): s.torno([(r, 0), (r, 1.6), (r * .86, 1.8), (r * .5, -2), (0, -.6)], 'PRETO', (q * 160, -244.6, z), (-90, 0, 0), 28)

@m
def arcade(s):
    az, am = C(s, '2563eb'), C(s, 'ffc23d')
    P = [(-44, 0), (40, 0), (40, 78), (56, 92), (56, 100), (24, 106), (10, 150), (30, 176), (30, 200), (-44, 200)]
    for q in (1, -1): s.placa(P, 4, az, (q * 47, 0, 0), (90, 0, 90), 1); s.tubo([(q * 49.4, y, z) for y, z in P + P[:1]], 1.1, am, res=1, lados=4)
    s.caixa((0, -4, 38), (90, 78, 76), 1, 'PRETO'); s.caixa((0, -20, 140), (90, 46, 116), 1, 'PRETO')
    s.caixa((0, 38, 40), (84, 3, 70), 1, az); s.caixa((0, 40, 44), (30, 1.6, 34), .8, 'METAL')
    for x in (-7, 7): s.caixa((x, 41, 48), (9, 1.4, 13), .5, 'PRETO'); s.caixa((x, 41.8, 50), (1.4, .8, 6), .2, 'FAROLIN')
    s.caixa((0, 38, 97), (91, 40, 5), 1.4, 'PRETO', rot=(-10, 0, 0))
    for q in (1, -1):
        s.cil((q * 24 - 8, 40, 101), 4, 2, 'METAL', rot=(-10, 0, 0)); s.tubo([(q * 24 - 8, 40, 100), (q * 24 - 8, 41, 110)], 1.2, 'METAL', res=1); s.esf((q * 24 - 8, 41.2, 112), 3.4, 'FAROLIN' if q < 0 else 'NEON', 18, 12)
        for k in range(4): s.torno([(3.4, 0), (3.4, 1.4), (2.5, 1.6), (2.5, 2.6), (0, 2.9)], ('FAROLIN', am, 'NEON', C(s, '40c070'))[k], (q * 24 + 3 + (k % 2) * 8, 44 - (k // 2) * 8, 99 + (k // 2) * 1.4), (-10, 0, 0), 18)
    # ecrã com corrida desenhada
    def e(x, z, l, a, mt, d=0): s.caixa((x, 15.6 + (150 - z) * .33 * .95 + d, z), (l, .8, a), .2, mt, rot=(18, 0, 0), seg=1)
    s.caixa((0, 19.6, 130), (84, 4, 52), 1.4, 'PRETO', rot=(18, 0, 0)); e(0, 142, 74, 22, C(s, '3aa0ff', em=1), .8); e(0, 120, 74, 24, C(s, '2f9a3a', em=1), .8)
    for k in range(6): e(0, 130 - k * 3.6, 8 + k * 9, 3.7, C(s, '4a4a55', em=1), 1.6)
    for k in range(3): e(0, 129 - k * 7, 1.4 + k * .8, 3, 'BRANCO', 2.3)
    e(0, 114, 12, 6, 'FAROLIN', 2.8); e(0, 118, 5, 4, am, 2.8); s.cil((22, 18.4, 146), 6, .8, 'CHAMA2', rot=(108, 0, 0), v=20)
    s.caixa((0, 18, 188), (88, 26, 22), 2, am); 
    for x, P_ in ((-24, [((0, -7), (0, 7))]), (-8, [((0, -7), (0, 7)), ((-6, 7), (6, 7))]), (12, [((-6, -7), (-6, 7)), ((-6, 7), (0, 0)), ((0, 0), (6, 7)), ((6, 7), (6, -7))])):
        for a, b in P_: s.tubo([(-(x + a[0]), 32, 188 + a[1]), (-(x + b[0]), 32, 188 + b[1])], 1.8, 'FAROLIN', res=1, lados=4)

@m
def jukebox(s):
    n = 30; arco = [(-54, 0)] + [(54 * math.cos(a), 104 + 54 * math.sin(a)) for a in [math.pi - i * math.pi / n for i in range(n + 1)]] + [(54, 0)]
    s.placa(arco, 60, 'MADE', (0, 0, 0), (90, 0, 0), 4)
    for k, (r, mt) in enumerate(((49, 'CHAMA2'), (43, 'FAROLIN'), (37, 'NEON'))): s.tubo([(-r, 31, 34)] + [(r * math.cos(a), 31, 104 + r * math.sin(a)) for a in [math.pi - i * math.pi / 10 for i in range(11)]] + [(r, 31, 34)], 2.6, mt, res=3)
    s.placa([(x * .6, z * 1.0 if z > 104 else 96) for x, z in arco[1:-1]], 3, 'PRETO', (0, 31, 0), (90, 0, 0), 1)
    s.torno([(0, 0), (20, 0), (20, 1), (7, 1.2), (6, 1.4), (0, 1.4)], 'PRETO', (0, 32.6, 122), (-70, 0, 0), 36); s.cil((0, 34, 122), 6, 1.4, 'FAROLIN', rot=(-70, 0, 0)); s.tubo([(16, 34, 138), (10, 36, 130), (3, 36, 125)], 1, 'METAL')
    s.caixa((0, 34, 86), (72, 10, 16), 2, 'METAL', rot=(-24, 0, 0))
    for i in range(10): s.caixa((-31 + i * 6.9, 39.6, 87.6), (5, 1.4, 4.4), .5, 'LOUCA' if i % 2 else 'FAROLIN', rot=(-24, 0, 0), seg=1)
    s.caixa((0, 31, 44), (68, 3, 56), 2, 'PRETO')
    for i in range(9): s.tubo([(-30 + i * 7.5, 33.4, 18), (-30 + i * 7.5, 33.4, 70)], 1.1, 'OURO', res=1, lados=4)
    s.estrela((0, 35, 44), 13, 'OURO', (90, 0, 0), 2); s.caixa((0, 0, 5), (116, 68, 10), 3, 'OURO'); s.coroa((0, 14, 157), 9, 12)

@m
def pingue(s):
    vd = C(s, '1c6a44')
    for q in (1, -1):
        s.caixa((0, q * 68.5, 74), (152, 136, 4), 1, vd); s.caixa((0, q * 68.5, 76.2), (3, 134, .6), .1, 'BRANCO', seg=1); s.caixa((0, q * 135, 76.2), (150, 3, .6), .1, 'BRANCO', seg=1)
        for x in (1, -1): s.caixa((x * 74.5, q * 68.5, 76.2), (3, 134, .6), .1, 'BRANCO', seg=1); s.tubo([(x * 58, q * 20, 72), (x * 60, q * 26, 34), (x * 60, q * 30, 5)], 2.4, 'METAL'); s.tubo([(x * 58, q * 118, 72), (x * 60, q * 112, 34), (x * 60, q * 110, 5)], 2.4, 'METAL'); s.torno([(0, -2), (5, -2), (5, 2), (0, 2)], 'PRETO', (x * 60, q * 30, 5), (0, 90, 0), 20); s.torno([(0, -2), (5, -2), (5, 2), (0, 2)], 'PRETO', (x * 60, q * 110, 5), (0, 90, 0), 20)
        s.tubo([(-60, q * 70, 60), (60, q * 70, 60)], 2, 'METAL', res=1); s.tubo([(q * 80, 0, 72), (q * 80, 0, 92)], 1.4, 'METAL', res=1)
        s.torno([(0, 0), (8.6, 0), (9, .7), (8.6, 1.4), (0, 1.4)], 'FAROLIN' if q > 0 else 'PRETO', (q * 40, q * 88, 76.6), (0, 0, 0), 28); s.caixa((q * 40, q * 101, 77.4), (3, 10, 2.6), 1, 'MAD')
    for i in range(17): s.caixa((-80 + i * 10, 0, 84), (.7, .7, 14), .1, 'BRANCO', seg=1)
    for z in (78, 81, 84, 87): s.caixa((0, 0, z), (160, .6, .6), .1, 'BRANCO', seg=1)
    s.caixa((0, 0, 91), (162, 1.6, 2.4), .4, 'BRANCO', seg=1); s.esf((18, 40, 78.4), 2, 'BICO', 16, 10)

@m
def frigo(s):
    v = C(s, 'c8202a')
    s.caixa((0, -4, 104), (124, 78, 200), 5, v); s.caixa((0, 33, 96), (108, 6, 160), 3, 'PRETO'); s.caixa((0, 27, 96), (100, 10, 152), 2, C(s, 'eaf6ff', em=.6)); s.caixa((0, 36, 186), (112, 5, 26), 2, C(s, 'eaf6ff', em=1))
    for a, b in (((-30, 0), (30, 0)),): 
        for x, P_ in ((-22, [((0, -7), (0, 7))]), (-7, [((0, -7), (0, 7)), ((-6, 7), (6, 7))]), (12, [((-6, -7), (-6, 7)), ((-6, 7), (0, 0)), ((0, 0), (6, 7)), ((6, 7), (6, -7))])):
            for p, q in P_: s.tubo([(-(x + p[0]), 39, 186 + p[1]), (-(x + q[0]), 39, 186 + q[1])], 1.7, 'FAROLIN', res=1, lados=4)
    cores = [C(s, h) for h in ('d8202a', '2f9a3a', '2563eb', 'ffb020', '8a3cff')]
    for i in range(4):
        z = 28 + i * 36; s.caixa((0, 27, z), (98, 18, 2), .5, 'METAL')
        for j in range(8):
            x = -42 + j * 12; mt = cores[(i + j // 2) % 5]
            if i % 2 == 0: s.torno([(0, 0), (4.4, 0), (4.8, 1), (4.8, 15), (4, 16.6), (0, 16.6)], mt, (x, 32, z + 1), (0, 0, 0), 16); s.torno([(4.95, 5), (4.95, 9)], 'LOUCA', (x, 32, z + 1), (0, 0, 0), 16)
            else: s.torno([(0, 0), (4.4, 0), (4.6, 1), (4.6, 14), (1.8, 21), (1.8, 25), (0, 25)], mt, (x, 32, z + 1), (0, 0, 0), 16)
    for q in (1, -1): s.caixa((q * 53, 38, 96), (6, 4, 160), 1.4, 'METAL')
    for z in (18, 174): s.caixa((0, 38, z), (108, 4, 6), 1.4, 'METAL')
    s.tubo([(44, 40, 70), (44, 46, 78), (44, 46, 118), (44, 40, 126)], 2, 'METAL')
    for x in (50, -50): s.cil((x, 20, 2), 4, 6, 'PRETO', v=14)

@m
def cafe(s):
    s.caixa((0, 0, 44), (108, 62, 84), 2, 'MADE'); s.caixa((0, 0, 89), (116, 68, 5), 2, 'LOUCA')
    for q in (1, -1): s.caixa((q * 26, 31.6, 44), (48, 2, 72), 1, 'MAD'); s.tubo([(q * 6, 33, 40), (q * 6, 35.5, 44), (q * 6, 35.5, 56), (q * 6, 33, 60)], 1, 'OURO')
    s.caixa((-10, -6, 118), (66, 40, 46), 6, C(s, 'c8202a')); s.caixa((-10, 10, 96), (62, 24, 5), 1.4, 'INOX'); s.caixa((-10, -4, 143), (62, 38, 4), 1.4, 'INOX'); s.caixa((-10, 14.6, 128), (52, 2, 14), 1, 'INOX')
    for x in (-24, 4): s.torno([(5, 0), (5.4, 5), (4, 7), (0, 7)], 'INOX', (x, 18, 112), (0, 0, 0), 20); s.tubo([(x, 20, 113), (x, 32, 111)], 1.7, 'PRETO', res=1)
    for x, mt in ((-24, 'FAROLIN'), (-14, 'CHAMA2'), (-4, 'NEON')): s.cil((x, 16.4, 131), 2, 1.4, mt, rot=(90, 0, 0), v=14)
    s.torno([(5, 0), (5, .6), (0, 1)], 'LOUCA', (12, 15.4, 129), (-90, 0, 0), 20)
    def chavena(x, y, z): s.torno([(0, 0), (3, 0), (4, 6.6), (3.5, 6.6), (2.7, 1), (0, 1)], 'LOUCA', (x, y, z), (0, 0, 0), 18); s.torno([(0, 5.6), (3.7, 5.6)], 'CARNE', (x, y, z), (0, 0, 0), 18); s.torno([(0, 0), (6.4, .8), (6.4, 1.2), (0, .5)], 'LOUCA', (x, y, z - .6), (0, 0, 0), 20); s.toro((x + 4.6, y, z + 3.6), 1.7, .5, 'LOUCA', (90, 0, 0), 14, 6)
    chavena(-24, 18, 99); chavena(38, 14, 92); chavena(44, -8, 92)
    for i in range(6): chavena(-34 + (i % 3) * 16, -10 + (i // 3) * 14, 145.6)
    s.torno([(0, 0), (8, 0), (8, 18), (6.4, 21), (6.4, 24), (0, 25)], 'VIDRO', (40, -18, 91), (0, 0, 0), 20)

@m
def bancada(s):
    s.caixa((0, 0, 88), (364, 92, 8), 1.6, 'MAD'); s.caixa((0, 0, 24), (340, 80, 4), 1, 'MADE'); az = C(s, '2a4a8a')
    for x in (-166, 166):
        for y in (-36, 36): s.caixa((x, y, 42), (10, 10, 84), 1.4, 'METAL')
    s.caixa((-104, -2, 56), (100, 82, 54), 2, C(s, 'c8202a'))
    for k in range(4): s.caixa((-104, -44, 76 - k * 13), (92, 3, 11), 1, C(s, 'd83a42')); s.caixa((-104, -46.4, 78 - k * 13), (56, 2.4, 2.4), .8, 'METAL')
    s.caixa((0, 43, 160), (364, 5, 130), 1.4, C(s, '3a4458'))
    for i in range(16):
        for j in range(5): s.cil((-168 + i * 22.4, 40.2, 112 + j * 24), 1, .6, 'PRETO', rot=(90, 0, 0), v=6)
    def chave(x, z, L, r): s.placa([(-2.4, -L / 2), (2.4, -L / 2), (2.4, L / 2), (-2.4, L / 2)], 2, 'METAL', (x, 38.6, z), (90, 0, 0), .6); [s.torno([(r * .5, -1.3), (r, -1.3), (r, 1.3), (r * .5, 1.3), (r * .5, -1.3)], 'METAL', (x, 38.6, z + e * L / 2), (90, 0, 0), 16) for e in (1, -1)]
    for i in range(7): chave(-150 + i * 15, 176 - i * 1.6, 44 - i * 4, 6.4 - i * .5)
    for i in range(5): x = -20 + i * 13; s.torno([(0, 0), (3, 0), (3.4, 6), (2.6, 14), (0, 15)], ('KET', az, 'MOST')[i % 3], (x, 38, 196), (0, 0, 0), 10); s.cil((x, 38, 184), 1, 24, 'METAL', v=8)
    s.tubo([(64, 38, 150), (64, 38, 196)], 2.2, 'MAD', res=1); s.caixa((64, 38, 198), (26, 6, 9), 1.6, 'PRETO'); s.placa([(-34, 0), (34, 6), (34, 12), (-22, 20), (-34, 20)], 1.2, 'METAL', (124, 39, 170), (90, 0, 0), .2); s.toro((148, 38, 186), 9, 2.4, 'MAD', (90, 0, 0), 20, 8)
    s.toro((120, 36, 128), 17, 6, 'PNEU', (90, 0, 0), 30, 10); s.toro((60, 37, 124), 14, 1.6, C(s, 'ff8a1f'), (90, 0, 0), 30, 8)
    # torno de bancada, lata, motor em cima da mesa, candeeiro
    s.caixa((140, -30, 96), (18, 22, 8), 2, az); s.caixa((140, -28, 106), (12, 34, 12), 2.4, az); s.caixa((140, -48, 108), (16, 6, 12), 1, 'METAL'); s.tubo([(128, -56, 105), (152, -56, 105)], 1.2, 'METAL', res=1); s.tubo([(140, -46, 105), (140, -57, 105)], 2, 'METAL', res=1)
    s.motor(-4, 102, c='KET', esc=1)
    s.torno([(0, 0), (7, 0), (7, 17), (0, 17)], C(s, '2f9a3a'), (74, -12, 92), (0, 0, 0), 20); s.torno([(7.1, 5), (7.1, 12)], 'LOUCA', (74, -12, 92), (0, 0, 0), 20); s.caixa((88, 14, 97), (20, 14, 10), 1.4, 'MOST')
    s.torno([(0, 0), (9, 0), (9, 2), (2, 3), (0, 3)], 'PRETO', (-150, 10, 92), (0, 0, 0), 20); s.tubo([(-150, 10, 94), (-156, 14, 120), (-136, 2, 142)], 1.4, 'PRETO', res=2); s.torno([(3, 8), (4, 6), (12, -4), (11, -4), (3, 5)], 'KET', (-134, 0, 140), (24, 10, 0), 22); s.esf((-133, -1, 137), 4, 'LUZ', 14, 10)
    # caixa de ferramentas no chão + macaco
    s.caixa((60, -92, 16), (66, 32, 28), 2, C(s, 'c8202a')); s.caixa((60, -92, 32), (68, 34, 5), 1.6, C(s, 'c8202a')); s.tubo([(36, -92, 34), (40, -92, 46), (80, -92, 46), (84, -92, 34)], 1.8, 'PRETO')

@m
def trofeus(s):
    s.caixa((0, 34, 146), (252, 4, 288), 1, 'MADE')
    for x in (-124, -41, 41, 124): s.caixa((x, 14, 144), (5, 44, 288), 1, 'MAD')
    for z in (4, 46, 122, 198, 286): s.caixa((0, 14, z), (252, 46, 5), 1.2, 'MAD')
    s.caixa((0, 12, 293), (268, 56, 7), 2.4, 'MADE'); s.caixa((0, 12, 1), (262, 52, 6), 2, 'MADE')
    for x in (-83, 0, 83): s.caixa((x, -8, 25), (76, 3, 36), 1, 'MAD'); s.cil((x, -10.4, 27), 2.4, 3, 'OURO', rot=(90, 0, 0), v=14)
    for z in (119, 195, 283): s.caixa((0, 24, z), (240, 2, 1.6), .3, 'LUZ', seg=1)
    s.estrela((0, -17, 293), 11, 'OURO', (90, 0, 0), 2)

@m
def taca(s):
    s.caixa((0, 0, 3), (15, 15, 6), 1.2, 'MADE'); s.caixa((0, -7.8, 3), (9, .8, 3), .2, 'OURO', seg=1)
    s.torno([(0, 6), (5, 6), (5, 7), (2, 9), (1.5, 14), (2.6, 16), (6.6, 20), (8.6, 27), (9, 34), (9.6, 35), (8.6, 35), (7.6, 28), (0, 21)], 'OURO', (0, 0, 0), (0, 0, 0), 32, 40)
    for q in (1, -1): s.tubo([(q * 8.6, 0, 33), (q * 14, 0, 32), (q * 13.6, 0, 25), (q * 6.6, 0, 21)], .9, 'OURO', res=5)
    s.estrela((0, -9, 28), 3.6, 'FAROLIN', (80, 0, 0), .8)

@m
def bilhar(s):
    vd = C(s, '1a7a48')
    s.caixa((0, 0, 76), (164, 284, 6), 1, vd); 
    for q in (1, -1): s.caixa((q * 90, 0, 80), (20, 316, 12), 4, 'MADE'); s.caixa((0, q * 150, 80), (200, 20, 12), 4, 'MADE'); s.caixa((q * 79, 0, 81), (6, 268, 5), 1.8, vd); s.caixa((0, q * 139, 81), (150, 6, 5), 1.8, vd)
    s.caixa((0, 0, 64), (182, 302, 20), 4, 'MAD')
    for x in (1, -1):
        for y in (1, 0, -1): s.torno([(8, 0), (8.4, 2), (7, 3), (0, 3)], 'PRETO', (x * 81, y * 141, 84.2), (0, 0, 0), 20); s.toro((x * 81, y * 141, 86.6), 8.4, 1.2, 'OURO', seg=24, ms=6)
        for y in (1, -1): s.torno([(9, 0), (11, 4), (7, 8), (6, 16), (11, 34), (12, 44), (9, 52), (13, 58)], 'MADE', (x * 72, y * 128, 0), (0, 0, 0), 22, 45)
        for k in range(6): s.caixa((x * 92, -110 + k * 44, 86.2), (2.4, 2.4, .5), .1, 'LOUCA', rot=(0, 0, 45), seg=1)
    cor = ['MOST', C(s, '2563eb'), 'KET', C(s, '8a3cff'), 'BICO', C(s, '2f9a3a'), C(s, '7a1424'), 'PRETO']; n = 0
    for i in range(5):
        for j in range(i + 1): s.esf(((j - i / 2) * 6, -60 - i * 5.2, 82), 2.9, cor[n % 8], 16, 10); n += 1
    s.esf((6, 70, 82), 2.9, 'LOUCA', 16, 10); s.esf((-34, 22, 82), 2.9, cor[1], 16, 10)
    s.torno([(1.5, 0), (.7, 140), (0, 140)], 'MAD', (20, 222, 88), (92, 0, 4), 12); s.torno([(1.6, -1), (1.6, 34)], 'PRETO', (20, 222, 88), (92, 0, 4), 12)
    s.placa([(-15, -9), (15, -9), (0, 17)], 2, 'MAD', (-50, 104, 80), (0, 0, 20), .6)
    # candeeiro de bilhar
    s.tubo([(0, -80, 250), (0, 80, 250)], 2.4, 'OURO', res=1)
    for y in (-70, 0, 70): s.torno([(4, 0), (7, -5), (24, -20), (23, -20), (5, -4)], C(s, '1a7a48'), (0, y, 246), (0, 0, 0), 28); s.esf((0, y, 229), 7, 'LUZ', 18, 12); s.cil((0, y, 570), .6, 640, 'PRETO', v=6)

@m
def podio(s):
    az = C(s, '1c2f7a')
    for x, w, h, mt in ((0, 160, 120, 'OURO'), (-160, 160, 80, 'METAL'), (160, 160, 50, 'COBRE')):
        s.caixa((x, 0, h / 2 - 2), (w - 2, 140, h - 4), 2, az); s.caixa((x, 0, h - 3), (w, 146, 6), 2, mt); s.caixa((x, -72, h / 2), (62, 3, min(62, h - 14)), 3, mt)
        s.caixa((x, 0, 3), (w, 146, 6), 1.6, 'PRETO')
        P_ = {0: [((0, -14), (0, 14)), ((-5, 9), (0, 14))], -160: [((-7, 13), (7, 13)), ((7, 13), (7, 0)), ((7, 0), (-7, 0)), ((-7, 0), (-7, -13)), ((-7, -13), (7, -13))], 160: [((-6, 11), (6, 11)), ((6, 11), (6, -11)), ((-4, 0), (6, 0)), ((-6, -11), (6, -11))]}[x]
        for a, b in P_: s.tubo([(x + a[0], -74.6, h / 2 + a[1]), (x + b[0], -74.6, h / 2 + b[1])], 2.6, 'PRETO', res=1, lados=4)
    for i in range(25): s.esf((-236 + i * 19.7, -74, 8), 2.4, 'LUZ', 10, 6)
    for q in (1, -1): s.tubo([(q * 236, 60, 0), (q * 236, 60, 250)], 3, 'METAL', res=1); s.farol(q * 232, 54, 246, 12, aro='PRETO', rot=(130, 0, q * 30), fundo=16)
    s.tubo([(-236, 60, 250), (0, 60, 268), (236, 60, 250)], 3, 'METAL'); s.placa([(-90, -16), (90, -16), (96, 0), (90, 16), (-90, 16), (-96, 0)], 5, C(s, 'c8202a'), (0, 58, 262), (90, 0, 0), 2); s.coroa((0, 58, 278), 16, 20)

@m
def pista(s):
    s.caixa((0, 0, 44), (430, 270, 82), 3, 'MADE'); s.caixa((0, 0, 87), (440, 280, 8), 2.4, 'MAD'); s.caixa((0, 0, 91.4), (416, 256, 2), .6, C(s, '3f9a3a'))
    N = 72; 
    for r0, r1, z, mt in ((-26, 26, 92.8, C(s, '35363e')), (-29, -26, 93.2, 'BRANCO'), (26, 29, 93.2, 'BRANCO'), (-8, -6.6, 93.3, 'METAL'), (6.6, 8, 93.3, 'METAL')):
        VV = []; FF = []
        for i in range(N):
            a = i * math.tau / N; nx, ny = math.cos(a) / 160, math.sin(a) / 90; l = math.hypot(nx, ny); nx, ny = nx / l, ny / l
            for r in (r0, r1): VV.append((160 * math.cos(a) + nx * r, 90 * math.sin(a) + ny * r, z))
        for i in range(N): j = (i + 1) % N; FF.append((i * 2, i * 2 + 1, j * 2 + 1, j * 2))
        o = s.malha(VV, FF, mt, 60, add=False); md = o.modifiers.new('s', 'SOLIDIFY'); md.thickness = 1.2; aplicar(o); s.p(o, None, 40)
    for i in range(10): s.caixa((160 + (i % 2) * 5 - 2, -24 + (i // 1) * 5.2, 94), (4.6, 5, .5), .1, 'BRANCO' if i % 2 else 'PRETO', seg=1)
    R = random.Random(4)
    for k in range(14):
        a = R.uniform(0, 6.28); r = R.uniform(.05, .62); x, y = 160 * r * math.cos(a), 90 * r * math.sin(a); h = R.uniform(9, 17); s.cil((x, y, 92 + h * .2), 1, h * .4, 'MADE', v=8); s.torno([(h * .36, 0), (h * .22, h * .4), (h * .27, h * .4), (0, h)], C(s, '2a7a34'), (x, y, 92 + h * .3), (0, 0, 0), 12, 20)
    for q in (1, -1):
        for k in range(4): s.caixa((q * 40, 121 - k * 0, 94 + 0), (60, 10, 4), 1, 'KET') if k == 0 else None
    s.caixa((0, 118, 98), (90, 12, 12), 1.4, 'LOUCA'); s.caixa((0, 118, 106), (96, 16, 3), 1, 'KET')
    for q in (1, -1): s.tubo([(160 + q * 33, 0, 92), (160 + q * 33, 0, 120)], 1.4, 'METAL', res=1)
    s.caixa((160, 0, 121), (72, 4, 9), 1, C(s, '1c2f7a'))
    for q in (1, -1): s.caixa((q * 60, -131, 95), (20, 14, 6), 2, 'PRETO'); s.esf((q * 60, -131, 99), 3, 'FAROLIN' if q > 0 else 'NEON', 14, 8)

@m
def planta(s):
    s.torno([(0, 0), (22, 0), (30, 44), (33, 46), (33, 52), (28, 52), (26, 46), (0, 46)], C(s, 'c0603a'), (0, 0, 0), (0, 0, 0), 32); s.torno([(0, 47), (27, 47)], C(s, '3a2a1c'), (0, 0, 0), (0, 0, 0), 24)
    R = random.Random(5); vs = [C(s, h) for h in ('2f8a3a', '3fa04a', '26703a')]
    for k in range(17):
        a = k * 2.399; inc = .35 + .9 * (k / 17); L = R.uniform(70, 112) * (1.1 - .35 * k / 17); d = V((math.cos(a), math.sin(a), 0)); lat = V((-d.y, d.x, 0)); VV = []; FF = []; m_ = 10
        for i in range(m_ + 1):
            t = i / m_; c = V((0, 0, 47)) + d * (L * math.sin(inc) * t) + V((0, 0, L * math.cos(inc) * t - L * .42 * inc * t * t)); w = L * .15 * math.sin(math.pi * min(1, t * .96 + .04)) ** .8 + .4
            for j in (-1, 0, 1): VV.append(c + lat * w * j + V((0, 0, abs(j) * w * .35)))
        for i in range(m_): FF += [(i * 3 + j, i * 3 + j + 1, i * 3 + j + 4, i * 3 + j + 3) for j in (0, 1)]
        o = s.malha(VV, FF, vs[k % 3], 60, add=False); md = o.modifiers.new('s', 'SOLIDIFY'); md.thickness = 1; aplicar(o); s.p(o, None, 60)

@m
def pipocas(s):
    v = C(s, 'd8203a')
    s.caixa((0, 4, 50), (76, 56, 56), 2, v); s.caixa((0, 4, 80), (82, 62, 5), 1.6, 'OURO')
    for q in (1, -1):
        s.torno([(20, -3), (22, -2), (22, 2), (20, 3), (18, 2), (18, -2), (20, -3)], v, (q * 44, 10, 22), (0, 90, 0), 32); s.cil((q * 44, 10, 22), 4, 8, 'OURO', rot=(0, 90, 0), v=16)
        for k in range(8): a = k * math.tau / 8; s.tubo([(q * 44, 10, 22), (q * 44, 10 + 19 * math.cos(a), 22 + 19 * math.sin(a))], 1.1, 'OURO', res=1, lados=4)
        for y in (-24, 32): s.caixa((q * 37, y, 116), (3.4, 3.4, 70), .8, 'OURO')
        s.caixa((q * 20, -26, 14), (5, 5, 22), 1, 'PRETO')
        for k in range(4): s.caixa((q * (9.5 + k * 9.5) - 0, -25, 50), (5, 1.4, 52), .4, 'LOUCA')
    s.caixa((0, 4, 152), (84, 64, 6), 2, v); s.torno([(56, 0), (44, 14), (0, 22)], v, (0, 4, 154), (0, 0, 45), 4, 20); s.esf((0, 4, 178), 4, 'OURO', 16, 10)
    s.caixa((0, -29, 158), (70, 3, 15), 2, 'LOUCA'); 
    for i in range(7): s.esf((-27 + i * 9, -31.4, 158), 2.6, 'LUZ', 12, 8)
    s.torno([(0, 0), (12, 0), (14, 4), (14, 13), (12, 13), (12, 4), (0, 2)], 'INOX', (0, 6, 128), (0, 0, 0), 26); s.tubo([(0, 6, 141), (0, 6, 150)], 1.4, 'METAL', res=1); s.tubo([(-14, 6, 137), (-26, 6, 140)], 1.2, 'METAL', res=1)
    R = random.Random(2); pp = C(s, 'fff0b0')
    s.esf((0, 4, 80), (34, 26, 16), pp, 24, 12)
    for k in range(120):
        a = R.uniform(0, 6.28); r = math.sqrt(R.random()); s.esf((33 * r * math.cos(a), 4 + 25 * r * math.sin(a), 82 + 14 * math.sqrt(max(0, 1 - r * r)) + R.uniform(0, 3)), R.uniform(2.2, 3.4), pp if k % 3 else 'LOUCA', 7, 5)

@m
def cacifo(s):
    c = C(s, '2c62d6'); e = C(s, '1c46a4')
    s.caixa((0, 0, 100), (78, 50, 200), 2, e)
    for z, h in ((150, 92), (52, 92)):
        s.caixa((0, -25.6, z), (70, 3, h), 1.4, c)
        for k in range(4): s.caixa((0, -27.6, z + h * .36 - k * 5), (38, 1.6, 2), .4, 'PRETO', rot=(20, 0, 0), seg=1)
        s.caixa((24, -28, z - 6), (5, 3, 16), 1, 'METAL'); s.caixa((0, -27.6, z + 8), (22, 1.2, 9), .5, 'LOUCA')
        for w in (1, -1): s.cil((-34, -26.6, z + w * h * .36), 1.6, 9, 'METAL', v=10)
    s.caixa((0, -2, 3), (76, 46, 6), 1, 'PRETO')

@m
def dj(s):
    s.caixa((0, 4, 50), (246, 78, 98), 4, 'PRETO'); s.caixa((0, 0, 101), (256, 92, 6), 2.4, 'CARB')
    for i in range(15):
        h = 14 + 34 * abs(math.sin(i * 1.9 + 1)); s.caixa((-98 + i * 14, -36.6, 16 + h / 2), (9, 2, h), .6, ('NEON', 'OLHO', 'CHAMA2')[min(2, int(h / 18))], seg=1)
    for q in (1, -1):
        s.caixa((q * 72, -4, 106), (84, 66, 7), 2, 'METAL'); s.torno([(0, 0), (29, 0), (29.6, 1.4), (28, 2.4), (9, 2), (8.6, 2.6), (0, 2.8)], 'PRETO', (q * 72 - 6, -4, 109.6), (0, 0, 0), 40); s.torno([(0, 2.9), (8.6, 2.9)], 'KET' if q > 0 else 'NEON', (q * 72 - 6, -4, 109.8), (0, 0, 0), 24)
        s.tubo([(q * 72 + 34, 20, 112), (q * 72 + 34, -4, 115), (q * 72 + 16, -20, 113.4)], 1.1, 'METAL', res=4); s.cil((q * 72 + 34, 20, 112), 4.6, 6, 'METAL', v=18)
        # colunas de som
        s.caixa((q * 176, 0, 100), (86, 78, 200), 5, 'PRETO'); 
        for z, r in ((140, 27), (62, 33)): s.torno([(r + 3, 0), (r + 3, 2.4), (r, 3.4), (r * .9, 2), (r * .4, -5), (r * .34, -2), (0, 1)], 'CARB', (q * 176, -39.4, z), (90, 0, 0), 36); s.toro((q * 176, -42, z), r + 1.6, 1.1, 'NEON', (90, 0, 0), 36, 6)
        s.torno([(7, 0), (7, 1.6), (0, 2)], 'METAL', (q * 176, -39.4, 184), (90, 0, 0), 20)
    s.caixa((0, -4, 107), (52, 66, 9), 2, 'PRETO')
    for i in range(4): s.caixa((-15 + i * 10, -14, 112), (2, 30, 1), .2, 'METAL', seg=1); s.caixa((-15 + i * 10, -20 + i * 5, 113.4), (6, 4, 3), .8, 'LOUCA'); s.torno([(2.6, 0), (2.2, 4), (0, 4.4)], ('KET', 'MOST', 'NEON', 'PIMENTO')[i], (-15 + i * 10, 14, 111.6), (0, 0, 0), 14)
    s.tubo([(-46, 40, 104), (-46, 44, 150), (-46, 44, 158)], 1.6, 'METAL'); s.caixa((-46, 42, 150), (50, 3, 32), 1.4, 'METAL', rot=(12, 0, 0)); s.caixa((-46, 44, 150), (45, 2, 27), .8, 'NEON', rot=(12, 0, 0))

@m
def disco(s):
    r = 45; VV = 0
    s.esf((0, 0, 0), r * .97, 'METAL', 30, 18)
    for i in range(14):
        la = -math.pi / 2 + math.pi * (i + .5) / 14; n = max(4, int(30 * math.cos(la)))
        for j in range(n):
            a = j * math.tau / n; d = V((math.cos(la) * math.cos(a), math.cos(la) * math.sin(a), math.sin(la))); o = cubo(d * r, (math.tau * r * math.cos(la) / n * .88, math.pi * r / 14 * .88, 2)); o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = d.to_track_quat('Z', 'Y'); bpy.context.view_layer.update(); s.p(o, ('INOX', 'LOUCA', 'METAL', 'BOLHA')[(i * 3 + j * 7) % 4], 20)
    s.cil((0, 0, r + 3), 5, 8, 'METAL')

@m
def bandeira(s):
    s.torno([(0, 0), (22, 0), (22, 4), (6, 8), (3, 12), (0, 12)], 'PRETO', (0, 0, 0), (0, 0, 0), 28); s.cil((0, 0, 205), 2.6, 400, 'METAL', v=14); s.esf((0, 0, 408), 6, 'OURO', 18, 12)
    nx, nz = 18, 8; VV = []; FF = []
    for i in range(nx + 1):
        for j in range(nz + 1): t = i / nx; VV.append((3 + 140 * t, 9 * math.sin(t * 8 + j * .3) * t ** .6, 300 + j * 11.5 - 9 * t * t))
    for i in range(nx):
        for j in range(nz): FF.append((i * (nz + 1) + j, i * (nz + 1) + j + 1, (i + 1) * (nz + 1) + j + 1, (i + 1) * (nz + 1) + j))
    o = s.malha(VV, FF, 'CORPO', 70, add=False); md = o.modifiers.new('s', 'SOLIDIFY'); md.thickness = 1; aplicar(o); s.p(o, None, 70)
    for j in (0, nz): s.tubo([VV[i * (nz + 1) + j] for i in range(0, nx + 1, 2)], 1.1, 'OURO', res=2, lados=4)
    s.estrela((72, -8.4, 344), 24, 'LOUCA', (90, 0, 8), 2); s.estrela((72, 9.6, 344), 24, 'LOUCA', (90, 0, 8), 2)

@m
def candeeiro(s):
    s.torno([(5, 14), (8, 10), (12, 4), (54, -18), (56, -22), (53, -22), (12, 0), (0, 2)], C(s, '2c5a4a'), (0, 0, 0), (0, 0, 0), 40); s.torno([(52, -20), (12, -2)], 'LOUCA', (0, 0, 0), (0, 0, 0), 40); s.esf((0, 0, -10), (13, 13, 15), 'LUZ', 22, 14); s.cil((0, 0, 100), 1.2, 176, 'PRETO', v=8); s.cil((0, 0, 17), 5, 8, 'METAL', v=18)
    for k in range(6): a = k * math.tau / 6; s.tubo([(50 * math.cos(a), 50 * math.sin(a), -21), (20 * math.cos(a), 20 * math.sin(a), -34), (0, 0, -36)], .8, 'METAL', res=3, lados=4)
    s.toro((0, 0, -30), 28, .8, 'METAL', seg=28, ms=6)

@m
def caixote(s):
    s.caixa((0, 0, 50), (92, 92, 92), 1, 'MADE')
    for ax in range(3):
        for q in (1, -1):
            for k in range(5):
                a = -38 + k * 19; p = [0, 0, 50]; p[ax] += q * 47; t = [98, 98, 98]; t[ax] = 3; u = (ax + 1) % 3; t[u] = 17.6; p[u] += a; s.caixa(p, t, .8, 'MAD', seg=1)
            p = [0, 0, 50]
    for q in (1, -1):
        for w in (1, -1): s.caixa((q * 46, w * 46, 50), (13.4, 13.4, 102.4), 1.6, 'MADE'); s.caixa((q * 46, 0, 50 + w * 46), (12.4, 99, 12.4), 1.4, 'MADE'); s.caixa((0, q * 46, 50 + w * 46), (100, 12, 12), 1.4, 'MADE')

@m
def asna(s):
    """asna do teto em treliça, 30 m (Y), base em z=0"""
    for z in (0, 90): s.caixa((0, 0, z), (22, 3000, 16), 2, 'ESC')
    for k in range(20): y = -1500 + k * 150; s.tubo([(0, y, 2), (0, y + 75, 88)], 5, 'METAL', res=1, lados=4); s.tubo([(0, y + 75, 88), (0, y + 150, 2)], 5, 'METAL', res=1, lados=4)

@m
def lona(s):
    """kart tapado com lona (com o feitio do kart por baixo)"""
    n, mm = 40, 56; VV = []; FF = []
    def h(x, y): 
        a = 34 * math.exp(-((y - 62) / 46) ** 4); b = 78 * math.exp(-((y + 34) / 26) ** 4 - (x / 26) ** 4); c = 52 * math.exp(-((y + 50) / 60) ** 4); return max(a, b, c, 26 * math.exp(-(y / 112) ** 8))
    for i in range(mm + 1):
        y = -118 + 236 * i / mm
        for j in range(n + 1):
            u = j / n * 2 - 1; x = 66 * u; e = max(abs(u), abs(y) / 118); f = 1 if e < .8 else max(0, 1 - ((e - .8) / .2) ** 1.6); z = h(x, y) * f + 1.6 * math.sin(x * .35 + y * .12) * math.sin(y * .21 - x * .08) * f + (1 - f) * 1.6 * (1 + math.sin(y * .3 + x * .3))
            VV.append((x + (1 - f) * 5 * math.sin(y * .25), y + (1 - f) * 5 * math.sin(x * .3), max(.4, z)))
    for i in range(mm):
        for j in range(n): FF.append((i * (n + 1) + j, i * (n + 1) + j + 1, (i + 1) * (n + 1) + j + 1, (i + 1) * (n + 1) + j))
    s.malha(VV, FF, C(s, '6a7288'), 70); s.tubo([(66, 20, 12), (40, 20, 32), (0, 20, 34), (-40, 20, 32), (-66, 20, 12)], 1.4, 'CORDA', res=5); s.tubo([(66, -70, 14), (40, -70, 50), (0, -70, 56), (-40, -70, 50), (-66, -70, 14)], 1.4, 'CORDA', res=5)

if __name__ == '__main__':
    fotos = '--fotos' in sys.argv; L = [a for a in sys.argv[1:] if not a.startswith('--')] or list(F)
    for k in L:
        s = K(k); F[k](s); exportar(s.pecas, 'gal_' + k, .01)
        if fotos:
            sys.path.insert(0, '/home/claude/karts'); import cena_k; cena_k.OUT = '/home/claude/galpao/img'; os.makedirs(cena_k.OUT, exist_ok=True); 
            for o in s.pecas: pass
            cena_k.estudio(k, 'g', dict(corpo='2563eb', det='ffc93c', escuro='2a2e36', jante='d8dde5', neon='40e0ff'))
