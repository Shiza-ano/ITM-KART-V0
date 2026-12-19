"""REMAKE (19/12/2026): TANQUE LENDA novo ("versão B", escolhida pelo Augusto). O LENDA antigo (k_tanque_v9) passou a nível 4.
Lagartas com elos, roda motriz dentada, roda guia e roletes; casco com frente e traseira inclinadas, blindagem reativa,
torre hexagonal biselada com mantelete, canhão com aros e freio de boca de ouro, escotilha aberta com a coroa, antena com
bandeira. As peças pequenas são coladas ao casco por raios (nada a voar).
Ligado em karts_garagem.py (LENDA5['tanque'])."""
import math
import bpy
from mathutils import Vector
from blender_comum import *

caixa = coroa = estrela = None


def registar(g):
    global caixa, coroa, estrela
    caixa, coroa, estrela = g['caixa'], g['coroa'], g['estrela']


def k_tanque_lenda_b(M, P):
    pecas = []
    # ------------------------------------------------------------------ novo
    
    pele, esc, ouro = M['CORPO'], M['ESC'], M['OURO']
    
    # --- lagartas a sério: cinta com elos, rodas de estrada, roda motriz dentada, roda guia, roletes de retorno
    for s in (1, -1):
        x = s * 41
        cinta = caixa((x, -4, 16), (19, 200, 30), 13, seg=8); P(cinta, M['PNEU'], 30)
        for k in range(28):                                    # elos (por cima e por baixo, só na parte reta da cinta)
            y = -84 + k * 5.8
            P(caixa((x, y, 31.4), (20, 3.6, 1.6), 0.5, seg=1), M['METAL'])
        for k in range(6):                                     # rodas de estrada com tampão dourado
            y = -66 + k * 26
            r = cil((s * 51.2, y, 13), 9.5, 4, rot=(0, 90, 0), v=32); bevel(r, 1.2, 2, 40); P(r, M['PRETO'])
            P(cil((s * 53.4, y, 13), 6.8, 1.2, rot=(0, 90, 0), v=24), M['METAL'])
            P(cil((s * 54.2, y, 13), 2.4, 1.2, rot=(0, 90, 0), v=16), ouro)
        for k in range(3): P(cil((s * 51, -50 + k * 50, 27), 3.4, 3, rot=(0, 90, 0), v=16), M['METAL'])   # roletes
        for (y, nome) in ((88, 'motriz'), (-92, 'guia')):
            r = cil((s * 51.4, y, 18), 11.5, 4.4, rot=(0, 90, 0), v=40); bevel(r, 1, 2); P(r, esc)
            P(cil((s * 54, y, 18), 4.2, 1.5, rot=(0, 90, 0), v=20), ouro)
            if nome == 'motriz':
                for d in range(12):
                    a = d * math.tau / 12
                    P(cubo((s * 51.4, y + math.cos(a) * 12.4, 18 + math.sin(a) * 12.4), (4.6, 2.6, 2.6), rot=(math.degrees(a), 0, 0)), esc)
        # saias com parafusos e risca dourada
        saia = caixa((s * 52.5, -4, 25), (3, 168, 13), 1.2, seg=2); P(saia, pele)
        P(caixa((s * 54.1, -4, 30), (0.6, 168, 1.6), 0.3, seg=1), ouro)
        for k in range(8): P(cil((s * 54.2, -74 + k * 20, 22), 1.1, 0.8, rot=(0, 90, 0), v=10), M['METAL'])
    
    # --- casco: frente inclinada (glacis), traseira inclinada, convés do motor com grelha
    c = caixa((0, -4, 30), (66, 192, 22), 3, seg=3); aplicar(c)
    boole(c, cubo((0, 108, 46), (100, 60, 40), rot=(-30, 0, 0)), 'DIFFERENCE')
    boole(c, cubo((0, -112, 46), (100, 40, 40), rot=(24, 0, 0)), 'DIFFERENCE')
    P(c, pele, 35)
    # peças coladas à superfície do casco (raios contra o casco), para nada ficar a voar
    mi = c.matrix_world.inverted()
    def raio(o, d):
        ok, p, n, i = c.ray_cast(mi @ Vector(o), (mi.to_3x3() @ Vector(d)).normalized())
        return (c.matrix_world @ p) if ok else None
    def topo(x, y): h = raio((x, y, 200), (0, 0, -1)); return h.z if h else 41
    def frente(x, z): h = raio((x, 300, z), (0, -1, 0)); return h.y if h else 92
    def tras(x, z): h = raio((x, -300, z), (0, 1, 0)); return h.y if h else -100
    for k in range(7): P(caixa((0, -58 - k * 5, 41.4), (40, 2.2, 1), 0.4, seg=1), esc)          # grelha do motor
    for k in range(2):                                                                     # blindagem reativa na frente
        for j in range(4):
            xx, yy = -21 + j * 14, 78 - k * 10; P(caixa((xx, yy, topo(xx, yy) + 1.2), (12, 8, 3), 0.8, seg=1, rot=(-30, 0, 0)), pele)
    yb = frente(0, 24) + 1.6; P(caixa((0, yb, 24), (56, 4, 10), 1, seg=2), esc)              # para-choques
    for s in (1, -1):
        P(toro((s * 20, yb + 2.6, 22), 3, 1, rot=(90, 0, 0), seg=16, mseg=6), M['METAL'])        # ganchos de reboque
        yf = frente(s * 24, 33)
        g = cil((s * 24, yf + 1, 33), 4.4, 4, rot=(-90, 0, 0), v=24); P(g, M['LUZ'])          # faróis com grade
        for k in range(3): P(cubo((s * 24, yf + 3.3, 30.5 + k * 2.6), (10, 0.6, 0.6)), M['PRETO'])
        P(cil((s * 26, tras(s * 26, 30) - 0.6, 30), 3.2, 3, rot=(90, 0, 0), v=16), M['FAROLIN'])
        ye = tras(s * 14, 27)
        e = cil((s * 14, ye - 2, 27), 3.6, 10, rot=(90, 0, 0), v=20); P(e, M['METAL'])          # escapes
        P(cil((s * 14, ye - 7.5, 27), 2.4, 1.2, rot=(90, 0, 0), v=16), M['PRETO'])
        for k in range(2): P(caixa((s * 29, -30 + k * 24, 44.5), (10, 20, 6), 1, seg=2), esc)   # caixas de arrumação
    # camuflado
    for (x, y, r) in ((16, 40, 8), (-22, 14, 10), (20, -46, 9), (-16, -84, 7), (4, 64, 6), (-6, -20, 5)):
        P(esfera((x, y, 41.2), (r, r * 1.4, 0.6), 16, 6), M['CAMO'])
    estrela(M, P, (0, 48, 41.6), 8, ouro)
    
    # --- torre: hexagonal biselada, mantelete, canhão com freio de boca e aros de ouro
    t = cil((0, -12, 49), 27, 14, v=6, rot=(0, 0, 30)); t.scale = (1, 1.15, 1); aplicar(t); bevel(t, 2.4, 3, 30); P(t, pele, 30)
    P(cil((0, -12, 41.5), 25, 2, v=40), esc)                                              # anel da torre
    P(caixa((0, 22, 49), (22, 12, 12), 3, seg=3), pele)                                   # mantelete
    can = cil((0, 70, 50), 3.6, 90, rot=(-90, 0, 0), v=24); P(can, esc)
    for y in (36, 62, 88): P(toro((0, y, 50), 4.1, 0.9, rot=(90, 0, 0), seg=24, mseg=8), ouro)
    fb = caixa((0, 118, 50), (11, 10, 8), 1, seg=2); aplicar(fb)
    for s in (1, -1): boole(fb, cubo((s * 6, 118, 50), (4, 2.4, 5)), 'DIFFERENCE')
    P(fb, ouro, 30)
    P(cil((9, 40, 52), 1.3, 26, rot=(-90, 0, 0), v=12), M['PRETO'])                     # metralhadora coaxial
    # escotilha aberta com a COROA a flutuar por cima
    P(cil((-8, -20, 56.6), 8, 1.4, v=32), esc)
    tampa = cil((-8, -31, 62), 8, 1.4, v=32, rot=(-70, 0, 0)); P(tampa, pele)
    coroa(M, P, (-8, -20, 57.4), 7.5, 8, ouro)
    P(toro((-8, -20, 57.6), 8.2, 0.6, seg=40, mseg=6), M['NEON'])                         # aro de néon da escotilha
    for (x, y) in ((12, -4), (14, -26)): P(caixa((x, y, 57), (5, 5, 4), 0.8, seg=1), M['VIDRO'])   # periscópios
    for s in (1, -1):
        for k in range(3): P(cil((s * 24, -2 + k * 6, 55), 2, 8, rot=(-30, s * 50, 0), v=12), esc)   # lança-fumos
        for k in range(3): P(caixa((s * 27.6, -26 + k * 9, 48), (1.6, 7.5, 9), 0.4, seg=1), M['METAL'])   # elos de reserva
    # antena com bandeira a ondular
    P(cil((16, -36, 82), 0.6, 54, v=8), M['METAL'])
    me = bpy.data.meshes.new('band'); vs = []; fs = []
    for i in range(9):
        for j in range(2):
            vs.append((16 + math.sin(i * 0.8) * 1.6, -36 - i * 2.2, 100 + j * 9))
    for i in range(8): fs.append((i * 2, i * 2 + 2, i * 2 + 3, i * 2 + 1))
    me.from_pydata(vs, [], fs); b = bpy.data.objects.new('band', me); bpy.context.collection.objects.link(b)
    md = b.modifiers.new('s', 'SOLIDIFY'); md.thickness = 0.6; aplicar(b); P(b, M['DET'])
    # néon por baixo + nitro
    for s in (1, -1): zn = topo(s * 26, -72) + 4; P(cil((s * 26, -72, zn), 4, 18, rot=(90, 0, 0), v=20), M['METAL']); P(cil((s * 26, -81.5, zn), 4.2, 2, rot=(90, 0, 0), v=20), M['NEON'])
    return ''
