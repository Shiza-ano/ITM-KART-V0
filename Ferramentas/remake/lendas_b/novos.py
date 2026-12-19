"""Versões NOVAS dos karts LENDA (para comparar com os originais). Não exporta nada para o jogo."""
import math, os, sys, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from base import *

V = Vector
RF = (58.6, 13.35, 13.75, 21.6, 40.4)     # y, z, raio, largura, x (frente) — as mesmas posições das rodas do jogo
RT = (-68.1, 15.9, 16.3, 27.5, 40.35)     # trás


def novo_kit():
    limpar(); M = materiais(); pecas = []
    def P(o, m, ang=40):
        if o is None: return None
        dar(o, m); suave(o, ang); pecas.append(o); return o
    return M, P


# ------------------------------------------------------------------ peças partilhadas (mais detalhe que as do jogo)
def roda(M, P, y, z, R, W, x, jante=6, bloco=True):
    for s in (1, -1):
        X = s * x
        p = cil((X, y, z), R, W, rot=(0, 90, 0), v=40); bevel(p, R * 0.22, 3); P(p, M['PNEU'])
        if bloco:
            for k in range(18):
                a = k * math.tau / 18
                P(cubo((X, y + math.cos(a) * R * 0.98, z + math.sin(a) * R * 0.98), (W * 0.8, R * 0.18, R * 0.12), rot=(math.degrees(a), 0, 0)), M['PNEU'])
        P(cil((X + s * W * 0.5, y, z), R * 0.7, 1.6, rot=(0, 90, 0), v=32), M['JANTE'])
        P(toro((X + s * W * 0.52, y, z), R * 0.7, 0.9, rot=(0, 90, 0), seg=32, mseg=6), M['METAL'])
        P(cil((X + s * W * 0.46, y, z), R * 0.5, 1.2, rot=(0, 90, 0), v=32), M['METAL'])       # disco de travão
        P(caixa((X + s * W * 0.48, y + R * 0.22, z + R * 0.3), (2.4, R * 0.3, R * 0.2), 0.6, seg=1), M['FAROLIN'])   # pinça
        for k in range(jante):
            a = k * math.tau / jante
            P(cubo((X + s * W * 0.56, y + math.cos(a) * R * 0.36, z + math.sin(a) * R * 0.36), (1.6, R * 0.12, R * 0.56), rot=(math.degrees(a), 0, 0)), M['JANTE'])
        P(cil((X + s * W * 0.6, y, z), R * 0.18, 2, rot=(0, 90, 0), v=16), M['OURO'])


def cock(o, y=-30, larg=46, comp=70):
    # abre o lugar do piloto na carroçaria (o piloto do jogo senta-se em y≈-36, z≈21)
    aplicar(o); boole(o, caixa((0, y, 60), (larg, comp, 70), 10, seg=3), 'DIFFERENCE'); return o


def rodas(M, P, bloco=True):
    roda(M, P, RF[0], RF[1], RF[2], RF[3], RF[4], bloco=bloco)
    roda(M, P, RT[0], RT[1], RT[2], RT[3], RT[4], bloco=bloco)


def chassis(M, P, comp=190, larg=56):
    for s in (1, -1): P(tubo([V((s * larg / 2, comp / 2 - 10, 8)), V((s * larg / 2, 0, 7)), V((s * larg / 2, -comp / 2 + 10, 9))], 2.2), M['ESC'])
    for y in (RF[0], RT[0]): P(cil((0, y, RF[1] if y > 0 else RT[1]), 1.8, RF[4] * 2 - 8, rot=(0, 90, 0), v=12), M['METAL'])
    P(caixa((0, -4, 5), (larg + 4, comp - 30, 3), 1.2, seg=2), M['CARB'])


def banco(M, P, y=-36, z=21.5, cor=None):
    cor = cor or M['BANCO']
    s = caixa((0, y, z + 12), (30, 12, 34), 5, seg=4, rot=(-12, 0, 0)); P(s, cor)
    P(caixa((0, y + 9, z + 1), (28, 22, 7), 3, seg=3), cor)
    for sx in (1, -1): P(caixa((sx * 13, y + 2, z + 10), (5, 18, 18), 2, seg=2), cor)       # abas laterais
    for sx in (1, -1): P(caixa((sx * 6, y + 5.6, z + 16), (3.6, 0.8, 26), 0.3, seg=1, rot=(-12, 0, 0)), M['DET'])   # cintos
    P(caixa((0, y - 3, z + 32), (16, 6, 9), 3, seg=2), cor)                                   # encosto da cabeça


def volante(M, P, y=17, z=55):
    P(toro((0, y, z), 9, 1.6, rot=(70, 0, 0), seg=32, mseg=8), M['PRETO'])
    for a in (90, 210, 330):
        r = math.radians(a); P(cubo((math.cos(r) * 4.5, y - math.sin(r) * 1.5, z + math.sin(r) * 4.2), (9, 1.2, 1.6), rot=(70, 0, a)), M['METAL'])
    P(cil((0, y, z), 3, 2, rot=(70, 0, 0), v=16), M['DET'])
    P(caixa((0, y + 6, z - 2), (12, 2, 6), 0.8, seg=1, rot=(-20, 0, 0)), M['VIDRO'])
    P(cil((0, y + 10, z - 10), 1.6, 26, rot=(-70, 0, 0), v=12), M['METAL'])


def motor(M, P, y=-82, z=30, cor=None):
    cor = cor or M['METAL']
    P(caixa((0, y, z), (30, 22, 16), 3, seg=2), M['ESC'])
    for k in range(4): P(cil((-9 + k * 6, y, z + 12), 2.2, 9, v=16, r2=2.8), M['OURO'])           # cornetas
    for s in (1, -1):
        t = tubo([V((s * 12, y, z - 2)), V((s * 18, y - 14, z - 4)), V((s * 16, y - 30, z + 2))], 2.8); P(t, cor)
        P(cil((s * 16, y - 31, z + 2.4), 3.6, 3, rot=(90, 0, 0), v=20), M['PRETO'])
        P(cil((s * 16, y - 36, z + 2.4), 2.8, 6, rot=(90, 0, 0), v=12, r2=0.4), M['CHAMA'])


def farois(M, P, y, z, dx, r=5):
    for s in (1, -1):
        P(toro((s * dx, y, z), r, 1.1, rot=(90, 0, 0), seg=24, mseg=6), M['METAL'])
        P(esfera((s * dx, y, z), (r * 0.9, r * 0.5, r * 0.9), 24, 12), M['LUZ'])


def farolins(M, P, y, z, dx):
    for s in (1, -1): P(caixa((s * dx, y, z), (10, 2, 4), 1, seg=1), M['FAROLIN'])


def neon(M, P, larg=50, comp=150):
    P(caixa((0, -4, 2.4), (larg, comp, 0.8), 0.3, seg=1), M['NEON'])


def asa(M, P, y=-104, z=62, larg=84, cor=None, apoio=None):
    cor = cor or M['ESC']
    w = caixa((0, y, z), (larg, 18, 2.4), 1, seg=2, rot=(-8, 0, 0)); P(w, cor)
    for s in (1, -1):
        P(caixa((s * larg / 2, y, z + 2), (2, 22, 14), 1, seg=1), cor)
        P(caixa((s * 16, y + 4, z - 14), (2.4, 6, 26), 0.8, seg=1), apoio or M['METAL'])
    P(caixa((0, y - 9, z + 1.5), (larg - 6, 0.6, 2), 0.2, seg=1), M['DET'])


def base_kart(M, P, seat=(-36, 21.5), vol=(17, 55), bloco=True, com_motor=True):
    chassis(M, P); rodas(M, P, bloco); banco(M, P, *seat); volante(M, P, *vol); neon(M, P)
    if com_motor: motor(M, P)


def letreiro(M, P, txt, loc, tam, m, rot=(90, 0, 0)):
    bpy.ops.object.text_add(location=loc, rotation=[math.radians(r) for r in rot])
    t = bpy.context.object; t.data.body = txt; t.data.size = tam; t.data.align_x = 'CENTER'; t.data.extrude = 0.6
    bpy.ops.object.convert(target='MESH'); P(bpy.context.object, m)


# ================================================================== os 23 karts
def k_colegio(M, P):
    base_kart(M, P)
    c = caixa((0, 0, 24), (70, 170, 22), 10, seg=5); P(cock(c), M['CORPO'], 35)                     # corpo azul redondo
    P(toro((0, 0, 35), 36, 1.2, seg=48, mseg=6), M['DET']).scale = (1, 2.4, 1)
    P(caixa((0, 46, 46), (48, 30, 2.4), 1, seg=2, rot=(8, 0, 0)), M['MAD'])                    # tampo da carteira
    for s in (1, -1): P(cil((s * 20, 46, 40), 1.2, 12, v=10), M['METAL'])
    P(caixa((-10, 52, 49), (14, 10, 4), 0.6, seg=1), M['VERM']); P(caixa((-10, 52, 53), (13, 9, 3), 0.6, seg=1), M['AZUL'])   # livros
    P(esfera((12, 50, 54), (6,) * 3, 24, 12), M['AZUL']); P(toro((12, 50, 54), 6.6, 0.5, rot=(90, 20, 0), seg=24, mseg=4), M['OURO'])
    P(cil((12, 50, 47), 1, 4, v=10), M['OURO'])
    q = caixa((0, -104, 76), (74, 3, 34), 1.4, seg=2); P(q, M['MADE'])                       # quadro negro como asa
    P(caixa((0, -105.8, 76), (66, 0.6, 27), 0.2, seg=1), M['CAMO'])
    letreiro(M, P, 'ITM', (0, -106.5, 72), 14, M['BRANCO'], rot=(90, 0, 0))
    for s in (1, -1): P(cil((s * 24, -100, 50), 1.6, 26, v=10), M['METAL'])
    for s in (1, -1):                                                                           # lápis como escapes
        P(cil((s * 26, -96, 34), 3.4, 30, rot=(90, 0, 0), v=6), M['MOST']); P(cil((s * 26, -113, 34), 3.4, 6, rot=(90, 0, 0), v=6, r2=0.6), M['PAO'])
    farois(M, P, 86, 26, 22)


def k_rabelo(M, P):
    base_kart(M, P, com_motor=False)
    for k in range(6):                                                                         # tábuas do casco
        z = 12 + k * 5; w = 58 + k * 4
        t = caixa((0, -2, z), (w, 190 - abs(k - 2) * 4, 4.4), 2, seg=2); P(t, M['MAD'] if k % 2 else M['MADE'], 30)
    proa = tubo([V((0, 92, 18)), V((0, 110, 34)), V((0, 112, 52)), V((0, 104, 58)), V((0, 100, 52))], 4.2, raios=[1, 1, 0.9, 0.7, 0.5]); P(proa, M['MADE'])
    P(cil((0, -10, 70), 2.4, 90, v=16), M['MADE'])                                              # mastro
    vela = caixa((0, -14, 78), (1.2, 46, 52), 0.4, seg=1); P(vela, M['DET'])
    for k in range(3): P(caixa((0.8, -14, 60 + k * 17), (0.4, 46, 5), 0.1, seg=1), M['MADE'])
    P(cil((0, -14, 104), 1.2, 50, rot=(90, 0, 0), v=10), M['MADE'])
    for k, y in enumerate((30, 50, 70)):                                                       # pipas de vinho do Porto
        p = cil((0, y, 42), 9, 16, rot=(0, 90, 0), v=24); bevel(p, 2, 2); P(p, M['MAD'])
        for dx in (-5, 5): P(toro((dx, y, 42), 9.3, 0.7, rot=(0, 90, 0), seg=24, mseg=4), M['METAL'])
    for s in (1, -1): P(cil((s * 46, -60, 30), 1.6, 70, rot=(0, -s * 70, 0), v=10), M['MADE'])   # remos
    P(toro((0, -100, 40), 8, 1.4, rot=(90, 0, 0), seg=24, mseg=6), M['CORDA'])
    farois(M, P, 100, 30, 10, 3)


def k_eletrico(M, P):
    base_kart(M, P, com_motor=False)
    c = caixa((0, 0, 40), (80, 200, 48), 4, seg=3); P(cock(c, comp=90), M['CORPO'], 35)
    P(cock(caixa((0, 0, 66), (84, 204, 4), 2, seg=2), comp=90), M['BRANCO'])                                 # tejadilho
    P(caixa((0, 0, 29), (81, 201, 3), 0.6, seg=1), M['DET'])                                    # risca vermelha
    for s in (1, -1):
        for k in range(5): P(caixa((s * 40.6, -70 + k * 34, 48), (0.6, 22, 16), 1, seg=1), M['VIDRO'])
    P(caixa((0, 100.6, 48), (60, 0.8, 18), 1, seg=1), M['VIDRO'])
    letreiro(M, P, '67', (0, 101.4, 33), 10, M['DET'], rot=(90, 0, 180))
    pant = [V((0, -10, 68)), V((0, 4, 86)), V((0, -10, 100))]                                    # pantógrafo
    P(tubo(pant, 0.9), M['PRETO']); P(caixa((0, -10, 100), (30, 3, 1.2), 0.4, seg=1), M['METAL'])
    for k in range(6): P(caixa((-25 + k * 10, 104, 10), (2, 12, 8), 0.4, seg=1, rot=(40, 0, 0)), M['METAL'])   # limpa-trilhos
    farois(M, P, 101, 22, 28, 4.6); farolins(M, P, -101, 22, 30)
    P(esfera((30, 101, 62), (3,) * 3, 12, 8), M['OURO'])                                        # sino


def k_trono(M, P):
    base_kart(M, P, seat=(-30, 24), com_motor=False)
    c = caixa((0, 6, 22), (66, 180, 18), 8, seg=4); P(cock(c), M['CORPO'], 35)
    enc = caixa((0, -50, 76), (46, 10, 86), 8, seg=4); P(enc, M['VEL'])                         # costas altas do trono
    P(toro((0, -50, 76), 26, 2.2, rot=(90, 0, 0), seg=48, mseg=8), M['OURO']).scale = (1, 1, 1.9)
    coroa(M, P, (0, -50, 124), 12, 12, M['OURO'])
    for s in (1, -1):
        P(caixa((s * 26, -24, 42), (8, 44, 6), 3, seg=2), M['VEL'])                             # braços
        P(esfera((s * 26, -2, 44), (5,) * 3, 16, 8), M['OURO'])
        P(cil((s * 24, -50, 40), 3, 80, v=16), M['OURO'])
        P(esfera((s * 24, -50, 82), (4.6,) * 3, 16, 8), M['GEMA'])
    for k in range(9): P(cil((-32 + k * 8, 96, 22), 1.6, 8, rot=(-90, 0, 0), v=8, r2=0.2), M['OURO'])   # dentes de ouro
    P(caixa((0, 0, 31.4), (68, 182, 1.2), 0.4, seg=1), M['OURO'])
    farois(M, P, 92, 24, 24)


def k_chuveiro(M, P):
    base_kart(M, P, com_motor=False)
    b = caixa((0, 0, 30), (74, 170, 32), 14, seg=6); aplicar(b)
    boole(b, caixa((0, 0, 40), (62, 156, 30), 10, seg=4), 'DIFFERENCE'); P(b, M['LOUCA'], 35)
    P(caixa((0, 0, 38), (62, 156, 2), 8, seg=4), M['AGUA'])
    for x in (-30, 30):
        for y in (-70, 70):
            P(esfera((x, y, 12), (5, 5, 8), 16, 8), M['OURO']); P(esfera((x, y, 6), (5, 6, 3), 16, 8), M['OURO'])   # pés de leão
    cano = tubo([V((-28, -70, 46)), V((-28, -70, 100)), V((-20, -40, 112)), V((-10, -20, 100))], 2, raios=[1, 1, 1, 1]); P(cano, M['INOX'])
    P(cil((-10, -20, 96), 9, 4, v=24, r2=11), M['INOX'])
    for k in range(10): P(cil((-10 + random.uniform(-8, 8), -20 + random.uniform(-8, 8), 82 - k * 3), 0.8, 3, v=6), M['AGUA'])
    P(esfera((20, 30, 44), (8, 9, 7), 16, 8), M['PATO']); P(esfera((20, 38, 52), (5,) * 3, 16, 8), M['PATO']); P(cil((20, 43, 52), 1.6, 4, rot=(90, 0, 0), v=8), M['BICO'])
    for k in range(8):
        for j in range(2):
            P(caixa((-37.8, -70 + k * 20, 12 + j * 10), (0.6, 10, 10), 0.2, seg=1), M['AZUL'] if (k + j) % 2 else M['BRANCO'])
            P(caixa((37.8, -70 + k * 20, 12 + j * 10), (0.6, 10, 10), 0.2, seg=1), M['AZUL'] if (k + j) % 2 == 0 else M['BRANCO'])
    farois(M, P, 86, 30, 22, 4)


def k_treno(M, P):
    chassis(M, P); banco(M, P); volante(M, P); neon(M, P); rodas(M, P)
    c = caixa((0, -10, 34), (68, 150, 30), 12, seg=5); P(cock(c), M['CORPO'], 35)
    frente = tubo([V((0, 60, 30)), V((0, 90, 46)), V((0, 98, 70)), V((0, 86, 80))], 18, raios=[1, 0.9, 0.6, 0.4]); P(frente, M['CORPO'])
    for s in (1, -1):                                                                           # patins enrolados
        P(tubo([V((s * 36, -90, 4)), V((s * 36, 60, 4)), V((s * 36, 96, 14)), V((s * 36, 100, 30)), V((s * 36, 88, 32))], 2.2), M['OURO'])
        for y in (-50, 0, 50): P(cil((s * 36, y, 12), 1.4, 14, v=8), M['OURO'])
        P(tubo([V((s * 8, 90, 76)), V((s * 18, 100, 92)), V((s * 30, 96, 104)), V((s * 24, 106, 110))], 1.8), M['MADE'])   # hastes de rena
    saco = esfera((0, -74, 58), (24, 20, 26), 24, 12); P(saco, M['VERM'])
    P(toro((0, -74, 80), 7, 2, seg=24, mseg=6), M['OURO'])
    for (x, y, z, c2) in ((-18, -54, 50, 'ALF'), (16, -58, 52, 'AZUL'), (0, -50, 62, 'MOST')):
        P(caixa((x, y, z), (12, 12, 12), 1, seg=1), M[c2]); P(caixa((x, y, z), (12.4, 2, 12.4), 0.2, seg=1), M['OURO'])
    for k in range(5): P(esfera((-24 + k * 12, 68, 48), (2.6,) * 3, 12, 8), M['OURO'])          # guizos
    P(toro((0, -10, 49), 34, 2.4, seg=48, mseg=8), M['BRANCO']).scale = (1, 2.2, 1)


def k_vulcao(M, P):
    base_kart(M, P)
    c = caixa((0, 0, 26), (78, 200, 22), 8, seg=4); P(cock(c), M['CORPO'], 35)
    cab = caixa((0, 10, 40), (60, 30, 14), 8, seg=4); P(cab, M['VIDRO'])
    for k in range(10):                                                                         # fendas de lava
        y = random.uniform(-90, 90); x = random.choice((-1, 1)) * 39.5
        P(tubo([V((x, y, 18)), V((x, y + 6, 26)), V((x, y + 2, 32))], 0.9), M['CHAMA'])
    vulc = cil((0, -80, 48), 20, 22, v=24, r2=8); P(vulc, M['ESC'])                             # cratera atrás
    P(cil((0, -80, 59), 8, 2, v=24), M['CHAMA'])
    for k in range(6): P(esfera((random.uniform(-10, 10), -80 + random.uniform(-10, 10), 66 + k * 5), (2.4,) * 3, 10, 6), M['CHAMA2'] if k % 2 else M['CHAMA'])
    for s in (1, -1): P(caixa((s * 30, 80, 38), (16, 20, 3), 1, seg=1), M['ESC'])
    asa(M, P, -100, 54, 80, M['ESC'])
    farois(M, P, 99, 26, 28, 4.6); farolins(M, P, -101, 28, 30)


def k_banana(M, P):
    base_kart(M, P)
    ban = tubo([V((0, -96, 40)), V((0, -50, 26)), V((0, 20, 24)), V((0, 80, 32)), V((0, 108, 52))], 22, raios=[0.5, 0.95, 1, 0.75, 0.25], res=16)
    P(ban, M['CORPO'], 30)
    P(cil((0, 112, 56), 2.6, 8, rot=(-60, 0, 0), v=10), M['MADE'])
    for s in (1, -1):
        casca = tubo([V((s * 8, -80, 44)), V((s * 26, -98, 52)), V((s * 34, -112, 40))], 6, raios=[1, 0.7, 0.3]); P(casca, M['CORPO'])
    for k in range(5): P(esfera((random.uniform(-14, 14), random.uniform(-40, 60), 40), (3, 4, 1), 10, 6), M['MADE'])   # pintas
    farois(M, P, 98, 34, 10, 3.6)


def k_taco(M, P):
    base_kart(M, P)
    t = cil((0, 0, 30), 30, 170, rot=(90, 0, 0), v=40); aplicar(t)
    boole(t, cubo((0, 0, 56), (100, 200, 52)), 'DIFFERENCE'); boole(t, cil((0, 0, 32), 27, 180, rot=(90, 0, 0), v=40), 'DIFFERENCE')
    P(cock(t), M['TORT'])
    carne = cil((0, 0, 30), 25, 164, rot=(90, 0, 0), v=32); aplicar(carne); boole(carne, cubo((0, 0, 60), (100, 200, 52)), 'DIFFERENCE'); P(cock(carne), M['CARNE'])
    P(cock(caixa((0, 0, 33), (48, 160, 3), 1.4, seg=2)), M['CARNE'])
    for k in range(22): P(caixa((random.uniform(-22, 22), random.choice((random.uniform(10, 78), random.uniform(-78, -66))), 36 + random.uniform(0, 4)), (8, 5, 2), 1, seg=1, rot=(0, 0, random.uniform(0, 90))), M['ALF'])
    for k in range(10): P(caixa((random.uniform(-18, 18), random.uniform(10, 70), 40), (5, 5, 5), 1, seg=1), M['VERM'])
    for k in range(8): P(esfera((random.uniform(-18, 18), random.uniform(10, 70), 40), (3, 3, 1.4), 10, 6), M['MOST'])
    som = cil((0, 40, 60), 26, 3, v=40); bevel(som, 1, 2); P(som, M['PALHA'])                 # sombrero
    P(cil((0, 40, 68), 11, 14, v=32, r2=7), M['PALHA']); P(toro((0, 40, 62), 11.6, 1.4, seg=32, mseg=6), M['VERM'])
    for s in (1, -1): P(cil((s * 20, 40, 48), 1.4, 24, v=10), M['METAL'])
    farois(M, P, 86, 30, 18, 4)


def k_fusca(M, P):
    base_kart(M, P)
    c = esfera((0, -4, 32), (42, 96, 30), 48, 24); aplicar(c); boole(c, cubo((0, 0, -10), (200, 300, 40)), 'DIFFERENCE'); P(cock(c), M['CORPO'], 35)
    P(esfera((0, 20, 50), (28, 20, 12), 32, 16), M['VIDRO'])
    for s in (1, -1):
        P(esfera((s * 26, 70, 26), (10, 18, 10), 24, 12), M['CORPO']); P(esfera((s * 26, -76, 28), (11, 20, 11), 24, 12), M['CORPO'])
    for k in range(14):                                                                         # penas do Carnaval
        a = math.radians(-70 + k * 10)
        P(tubo([V((0, -60, 60)), V((math.sin(a) * 24, -70, 80 + math.cos(a) * 18)), V((math.sin(a) * 40, -76, 90 + math.cos(a) * 30))], 2.4, raios=[0.4, 1.2, 0.3]),
          [M['VERM'], M['MOST'], M['ALF'], M['AZUL'], M['ROSA'], M['LARANJA']][k % 6])
    for k in range(30): P(caixa((random.uniform(-36, 36), random.uniform(-80, 80), random.uniform(40, 62)), (2, 2, 0.4), 0.1, seg=1, rot=(random.uniform(0, 90),) * 3),
                          [M['VERM'], M['MOST'], M['ALF'], M['AZUL'], M['ROSA']][k % 5])
    farois(M, P, 86, 30, 26, 5)


def k_kombi(M, P):
    base_kart(M, P, com_motor=False)
    c = caixa((0, 0, 40), (80, 196, 52), 14, seg=5); P(cock(c, comp=90), M['CORPO'], 35)
    P(cock(caixa((0, 0, 58), (81, 197, 28), 12, seg=5), comp=90), M['DET'])                                    # metade de cima creme
    P(caixa((0, 98.6, 58), (60, 2, 16), 4, seg=2), M['VIDRO'])
    for s in (1, -1):
        for k in range(4): P(caixa((s * 40.6, -60 + k * 34, 58), (0.6, 24, 14), 2, seg=2), M['VIDRO'])
    P(toro((0, 99.5, 38), 9, 1.6, rot=(90, 0, 0), seg=32, mseg=6), M['BRANCO'])
    for k in range(3): P(cubo((0, 99.5, 38), (1.4, 0.6, 17), rot=(0, k * 60 + 30, 0)), M['BRANCO'])   # símbolo da paz
    prancha = esfera((0, -10, 72), (14, 90, 2.4), 32, 12); P(prancha, M['LARANJA'])
    P(caixa((0, -10, 74.6), (3, 150, 0.6), 0.2, seg=1), M['BRANCO'])
    for (x, y) in ((-30, 30), (24, -40), (-20, -70), (30, 60)):
        for k in range(5):
            a = k * math.tau / 5
            P(esfera((x + math.cos(a) * 3, y + math.sin(a) * 3, 66.2), (2.6, 2.6, 0.6), 10, 6), M['ROSA'])
        P(esfera((x, y, 66.6), (1.6,) * 3, 10, 6), M['MOST'])
    farois(M, P, 99, 32, 26, 6); farolins(M, P, -99, 30, 30)


def k_broca(M, P):
    chassis(M, P); banco(M, P); volante(M, P); neon(M, P)
    for s in (1, -1):                                                                           # lagartas
        P(caixa((s * 42, -10, 15), (20, 180, 28), 12, seg=6), M['PNEU'])
        for k in range(5): P(cil((s * 52.5, -70 + k * 32, 13), 8.6, 3, rot=(0, 90, 0), v=24), M['JANTE'])
        for k in range(24): P(caixa((s * 42, -78 + k * 6.8, 29.4), (21, 3.6, 1.4), 0.4, seg=1), M['METAL'])
    c = caixa((0, -14, 32), (60, 150, 26), 8, seg=4); P(cock(c), M['CORPO'], 35)
    br = cil((0, 112, 30), 24, 46, rot=(-90, 0, 0), v=40, r2=1.5); P(br, M['METAL'])           # broca com espiral
    P(tubo([V((math.cos(t * 0.9) * (22 - t * 1.4), 92 + t * 3, 30 + math.sin(t * 0.9) * (22 - t * 1.4))) for t in range(15)], 1.8), M['OURO'])
    P(cil((0, 86, 30), 26, 8, rot=(-90, 0, 0), v=40), M['ESC'])
    gaiola = [V((-28, -60, 36)), V((-24, -40, 74)), V((24, -40, 74)), V((28, -60, 36))]; P(tubo(gaiola, 2), M['DET'])
    P(tubo([V((-24, -40, 74)), V((-26, 10, 40))], 1.8), M['DET']); P(tubo([V((24, -40, 74)), V((26, 10, 40))], 1.8), M['DET'])
    motor(M, P, -86, 40)
    for s in (1, -1): P(caixa((s * 22, 60, 46), (12, 10, 6), 1, seg=1, rot=(20, 0, 0)), M['LUZ'])


def k_diligencia(M, P):
    base_kart(M, P, com_motor=False)
    c = caixa((0, -10, 46), (74, 140, 56), 4, seg=3); P(cock(c, comp=60), M['CORPO'], 35)
    for s in (1, -1):
        P(caixa((s * 37.6, -10, 52), (0.8, 40, 28), 2, seg=1), M['VIDRO'])
        estrela(M, P, (s * 38.4, -60, 50), 8, M['OURO'], rot=(0, s * 90, 0)) if False else P(cil((s * 38, -60, 50), 7, 1, rot=(0, 90, 0), v=5), M['OURO'])
        P(caixa((s * 37.5, -10, 46), (1, 142, 2), 0.4, seg=1), M['DET'])
        P(cil((s * 40, 54, 62), 3, 8, v=6), M['LUZ']); P(cil((s * 40, 54, 67), 3.6, 2, v=6, r2=0.6), M['PRETO'])   # lanternas
    P(cock(caixa((0, -10, 75), (80, 146, 3), 1, seg=2), comp=60), M['MADE'])
    for k in range(4): P(cil((-30 + k * 20, -10, 77), 1, 146, rot=(90, 0, 0), v=8), M['METAL'])   # grade do tejadilho
    for (x, y, w) in ((-16, -40, 22), (14, -20, 18), (0, 10, 26)): P(caixa((x, y, 84), (w, 16, 14), 2, seg=2), M['MAD'])   # bagagem
    P(caixa((0, 62, 40), (60, 30, 6), 2, seg=2), M['MADE'])                                    # banco do cocheiro
    for s in (1, -1): P(tubo([V((s * 20, 80, 30)), V((s * 18, 104, 32)), V((s * 22, 120, 36))], 1.6), M['MADE'])   # varais
    farois(M, P, 76, 34, 30, 3)


def k_trex(M, P):
    base_kart(M, P)
    os_ = M['BRANCO']
    P(tubo([V((0, -110, 40)), V((0, -70, 52)), V((0, 0, 56)), V((0, 60, 50))], 3.2), os_)          # coluna
    for k in range(9):                                                                              # costelas
        y = -50 + k * 13; r = 30 - abs(k - 4) * 2
        P(tubo([V((-r, y, 18)), V((-r * 0.9, y, 44)), V((0, y, 56)), V((r * 0.9, y, 44)), V((r, y, 18))], 2), os_)
    cran = esfera((0, 86, 40), (24, 30, 20), 32, 16); P(cran, os_)
    mand = caixa((0, 92, 24), (34, 40, 8), 4, seg=3); P(mand, os_)
    for k in range(9):
        a = math.radians(-60 + k * 15)
        P(cil((math.sin(a) * 15, 92 + math.cos(a) * 18, 30), 1.6, 8, v=8, r2=0.2, rot=(180, 0, 0)), M['LOUCA'])
    for s in (1, -1): P(esfera((s * 12, 100, 48), (6, 6, 6), 16, 8), M['PRETO']); P(esfera((s * 12, 104, 48), (2, 2, 2), 10, 6), M['OLHO_AM'])
    P(tubo([V((0, -110, 40)), V((0, -140, 50)), V((0, -160, 64))], 3, raios=[1, 0.6, 0.2]), os_)   # cauda
    P(caixa((0, -4, 14), (60, 170, 6), 2, seg=2), M['ESC'])


def k_dragao(M, P):
    base_kart(M, P)
    c = caixa((0, 0, 26), (70, 180, 22), 10, seg=5); P(cock(c), M['CORPO'], 35)
    cab = esfera((0, 96, 36), (22, 26, 18), 32, 16); P(cab, M['CORPO'])
    P(caixa((0, 108, 26), (30, 24, 8), 4, seg=3), M['CORPO'])
    for k in range(8): P(cil((-12 + k * 3.4, 118, 22), 0.9, 5, v=6, r2=0.1), M['LOUCA'])
    for s in (1, -1):
        P(tubo([V((s * 10, 90, 50)), V((s * 16, 80, 68)), V((s * 14, 66, 80))], 2.8, raios=[1, 0.7, 0.2]), M['DET'])   # cornos
        P(esfera((s * 12, 108, 44), (4, 4, 4), 16, 8), M['OLHO_AM'])
        asa_ = bpy.data.meshes.new('asa'); vs = [(s * 32, -10, 40), (s * 66, -4, 62), (s * 72, -40, 56), (s * 54, -50, 44), (s * 32, -36, 40)]
        asa_.from_pydata(vs, [], [list(range(5))]); o = bpy.data.objects.new('asa', asa_); bpy.context.collection.objects.link(o)
        md = o.modifiers.new('s', 'SOLIDIFY'); md.thickness = 1.4; aplicar(o); P(o, M['MEMB'])
        P(tubo([V((s * 32, -10, 40)), V((s * 66, -4, 62)), V((s * 72, -40, 56))], 1.4), M['DET'])
    for k in range(9): P(cil((0, 60 - k * 18, 38 + (4 if k % 2 else 0)), 5, 10, v=4, r2=0.2), M['DET'])   # espinhos
    P(tubo([V((0, -88, 30)), V((0, -106, 34)), V((8, -118, 42))], 5, raios=[1, 0.6, 0.1]), M['CORPO'])
    P(cil((0, 128, 30), 3, 10, rot=(-90, 0, 0), v=10, r2=0.4), M['CHAMA'])


def k_jdm(M, P):
    base_kart(M, P)
    c = caixa((0, 0, 24), (80, 204, 20), 8, seg=4); aplicar(c)
    boole(c, cubo((0, 110, 36), (100, 40, 30), rot=(-25, 0, 0)), 'DIFFERENCE'); P(cock(c), M['CORPO'], 30)
    P(caixa((0, 14, 38), (56, 26, 12), 8, seg=4), M['VIDRO'])
    for s in (1, -1):
        P(caixa((s * 12, 0, 34.6), (6, 204, 0.6), 0.2, seg=1), M['BRANCO'])                     # riscas de corrida
        P(caixa((s * 40.5, 0, 22), (0.6, 120, 4), 0.2, seg=1), M['DET'])
        P(caixa((s * 38, 96, 18), (10, 4, 1.6), 0.4, seg=1, rot=(0, 0, s * 20)), M['CARB'])     # canards
        for k in range(3): P(caixa((s * 40.6, 40 + k * 5, 26), (0.6, 2, 8), 0.2, seg=1), M['PRETO'])   # entradas de ar
    asa(M, P, -100, 60, 90, M['CARB'], M['CARB'])
    farois(M, P, 100, 24, 28, 4); farolins(M, P, -102, 26, 30)
    P(caixa((0, 104, 12), (76, 8, 2), 0.6, seg=1), M['CARB'])


def k_formula(M, P):
    chassis(M, P); rodas(M, P, bloco=False); banco(M, P, -30, 16); volante(M, P, 10, 42); neon(M, P); motor(M, P, -80, 26)
    nar = tubo([V((0, -60, 26)), V((0, 20, 26)), V((0, 90, 18)), V((0, 120, 12))], 16, raios=[1, 0.85, 0.5, 0.2], res=12); P(nar, M['CORPO'])
    P(caixa((0, 118, 6), (96, 14, 2), 1, seg=2, rot=(-6, 0, 0)), M['CORPO'])                      # asa da frente
    for s in (1, -1): P(caixa((s * 48, 118, 9), (2, 16, 8), 0.6, seg=1), M['DET'])
    for s in (1, -1): P(caixa((s * 28, -20, 20), (20, 80, 16), 7, seg=3), M['CORPO'])               # pontões laterais
    P(toro((0, -18, 44), 14, 1.8, rot=(0, 90, 0), seg=32, mseg=8), M['CARB']).scale = (1, 1.3, 0.7)   # halo
    P(caixa((0, -50, 46), (12, 30, 20), 5, seg=3), M['CORPO'])                                      # caixa de ar
    asa(M, P, -104, 50, 90, M['CORPO'], M['CARB'])
    P(caixa((0, 0, 33.6), (6, 140, 0.6), 0.2, seg=1), M['DET'])


def k_nave(M, P):
    chassis(M, P); banco(M, P); volante(M, P); neon(M, P)
    for (y, z, R, W, x) in (RF, RT):                                                                # discos de hover em vez de rodas
        for s in (1, -1):
            P(cil((s * x, y, z * 0.6), R * 1.1, 6, v=40), M['METAL'])
            P(toro((s * x, y, z * 0.6 - 3), R * 0.9, 1.6, seg=40, mseg=8), M['NEON'])
            P(cil((s * x, y, z * 0.6 - 3.6), R * 0.7, 1, v=32), M['NEON'])
    c = caixa((0, 0, 28), (80, 200, 22), 3, seg=2); aplicar(c)
    boole(c, cubo((0, 110, 40), (100, 50, 30), rot=(-20, 0, 0)), 'DIFFERENCE'); P(cock(c), M['CORPO'], 25)
    P(caixa((0, 14, 42), (56, 28, 12), 3, seg=2), M['VIDRO'])
    for s in (1, -1):                                                                               # portas de asa de gaivota abertas
        P(caixa((s * 34, 4, 50), (24, 34, 1.6), 2, seg=2, rot=(0, s * 55, 0)), M['CORPO'])
    for k in range(6): P(caixa((0, -101, 18 + k * 2.6), (70, 0.6, 1), 0.2, seg=1), M['PRETO'])
    P(cil((0, -90, 50), 10, 6, rot=(90, 0, 0), v=24), M['METAL']); P(cil((0, -93, 50), 7, 1, rot=(90, 0, 0), v=24), M['NEON'])   # reator
    for k in range(3): P(tubo([V((-20 + k * 20, -86, 50)), V((-20 + k * 20, -70, 40))], 1.6), M['OURO'])
    farois(M, P, 100, 26, 28, 3.6)


def k_ninja(M, P):
    base_kart(M, P)
    c = caixa((0, 0, 24), (76, 200, 18), 6, seg=4); aplicar(c); boole(c, cubo((0, 112, 34), (100, 40, 30), rot=(-30, 0, 0)), 'DIFFERENCE'); P(cock(c), M['CORPO'], 30)
    P(caixa((0, 90, 30), (70, 8, 6), 2, seg=2), M['PRETO'])                                        # "máscara" com olhos
    for s in (1, -1): P(caixa((s * 16, 94.4, 31), (14, 0.6, 3), 0.4, seg=1, rot=(0, 0, -s * 10)), M['OLHO'])
    for s in (1, -1):                                                                              # duas katanas cruzadas
        P(caixa((s * 2, -60, 66), (2, 1, 70), 0.2, seg=1, rot=(0, s * 30, 0)), M['INOX'])
        P(caixa((-s * 14, -60, 38), (3, 3, 16), 0.6, seg=1, rot=(0, s * 30, 0)), M['PRETO'])
        P(cil((-s * 10, -60, 46), 4, 1.4, rot=(0, s * 30 + 90, 0), v=16), M['OURO'])
    sh = bpy.data.meshes.new('sh'); vs = []
    for k in range(8):
        a = k * math.pi / 4; r = 12 if k % 2 == 0 else 4
        vs.append((math.cos(a) * r, math.sin(a) * r, 0))
    sh.from_pydata(vs, [], [list(range(8))]); o = bpy.data.objects.new('sh', sh); bpy.context.collection.objects.link(o)
    md = o.modifiers.new('s', 'SOLIDIFY'); md.thickness = 1.2; aplicar(o)
    o.location = (0, -104, 44); o.rotation_euler = (math.radians(90), 0, 0); P(o, M['INOX'])
    asa(M, P, -100, 58, 84, M['PRETO'])
    farolins(M, P, -101, 26, 30)


def k_pizza(M, P):
    base_kart(M, P)
    me = bpy.data.meshes.new('fatia'); vs = [(0, 112, 26), (-44, -80, 26), (44, -80, 26)]
    me.from_pydata(vs, [], [[0, 1, 2]]); o = bpy.data.objects.new('fatia', me); bpy.context.collection.objects.link(o)
    md = o.modifiers.new('s', 'SOLIDIFY'); md.thickness = 8; aplicar(o); P(o, M['MOST'])
    P(tubo([V((-46, -82, 28)), V((0, -88, 30)), V((46, -82, 28))], 7), M['PAO'])                    # borda
    for k in range(9):
        y = random.uniform(-60, 80); w = (y + 80) / 192 * 0 + (112 - y) / 192 * 40
        P(cil((random.uniform(-w * 0.7, w * 0.7), y, 31), 6, 1.6, v=24), M['KET'])
    for k in range(6): P(tubo([V((random.choice((-1, 1)) * 30, random.uniform(-60, 0), 26)), V((random.choice((-1, 1)) * 32, random.uniform(-60, 0), 14))], 2, raios=[1, 0.4]), M['MOST'])
    caixa_ = caixa((0, -104, 72), (64, 4, 50), 1, seg=1, rot=(-10, 0, 0)); P(caixa_, M['CART'])
    letreiro(M, P, 'PIZZA', (0, -107, 72), 10, M['KET'], rot=(80, 0, 0))
    for s in (1, -1): P(cil((s * 26, -98, 44), 1.6, 26, v=10), M['METAL'])


def k_abobora(M, P):
    base_kart(M, P)
    for k in range(8):                                                                             # gomos
        a = k * math.tau / 8
        P(esfera((math.cos(a) * 18, math.sin(a) * 50 - 6, 40), (26, 46, 30), 32, 16), M['CORPO'])
    P(cil((0, -6, 74), 4, 14, v=12, rot=(10, 0, 0)), M['ALF'])
    P(tubo([V((0, -6, 78)), V((14, 6, 84)), V((24, 0, 76)), V((30, -14, 80))], 1.4), M['ALF'])
    for s in (1, -1):                                                                             # cara esculpida a brilhar
        tri = bpy.data.meshes.new('o'); tri.from_pydata([(s * 6, 52, 54), (s * 22, 50, 54), (s * 14, 51, 64)], [], [[0, 1, 2]])
        o = bpy.data.objects.new('o', tri); bpy.context.collection.objects.link(o); md = o.modifiers.new('s', 'SOLIDIFY'); md.thickness = 1; aplicar(o); P(o, M['OLHO_AM'])
    for k in range(7): P(caixa((-18 + k * 6, 52 + (k % 2) * -0.6, 40 - (3 if k % 2 else 0)), (5, 1, 5), 0.4, seg=1), M['OLHO_AM'])
    for k in range(3):                                                                            # morcegos
        x, y, z = -30 + k * 30, -40 + k * 10, 96 + k * 6
        P(esfera((x, y, z), (3,) * 3, 10, 6), M['PRETO'])
        for s in (1, -1): P(caixa((x + s * 6, y, z + 1), (9, 1, 4), 0.4, seg=1, rot=(0, s * 20, 0)), M['PRETO'])
    farois(M, P, 60, 30, 34, 3)


def k_pesadelo(M, P):
    base_kart(M, P)
    c = caixa((0, 0, 26), (74, 210, 20), 6, seg=4); aplicar(c); boole(c, cubo((0, 118, 36), (100, 40, 30), rot=(-25, 0, 0)), 'DIFFERENCE'); P(cock(c), M['CORPO'], 30)
    P(caixa((0, 14, 38), (50, 24, 10), 6, seg=4), M['VIDRO'])
    for s in (1, -1):                                                                              # barbatanas de morcego
        me = bpy.data.meshes.new('b'); vs = [(s * 30, -40, 34), (s * 44, -100, 34), (s * 56, -120, 96), (s * 40, -84, 70), (s * 34, -70, 60), (s * 30, -56, 50)]
        me.from_pydata(vs, [], [list(range(6))]); o = bpy.data.objects.new('b', me); bpy.context.collection.objects.link(o)
        md = o.modifiers.new('s', 'SOLIDIFY'); md.thickness = 1.8; aplicar(o); P(o, M['CORPO'])
        P(caixa((s * 38, 0, 20), (0.6, 200, 1.6), 0.2, seg=1), M['OLHO'])
        P(tubo([V((s * 20, 100, 30)), V((s * 26, 110, 44)), V((s * 20, 104, 56))], 2, raios=[1, 0.6, 0.1]), M['ESC'])
    for s in (1, -1): P(caixa((s * 18, 104.6, 28), (16, 0.6, 3), 0.4, seg=1, rot=(0, 0, -s * 12)), M['OLHO'])
    P(cil((0, -104, 30), 12, 8, rot=(90, 0, 0), v=32), M['ESC']); P(cil((0, -108.5, 30), 9, 1, rot=(90, 0, 0), v=32), M['OLHO'])   # turbina
    for k in range(8):
        a = k * math.tau / 8; P(cubo((math.cos(a) * 6, -108, 30 + math.sin(a) * 6), (1, 1, 6), rot=(0, math.degrees(a), 0)), M['ESC'])


def k_coroa(M, P):
    chassis(M, P); rodas(M, P, bloco=False); banco(M, P, -32, 18, M['VEL']); volante(M, P, 12, 46); neon(M, P); motor(M, P, -80, 28)
    nar = tubo([V((0, -60, 24)), V((0, 30, 24)), V((0, 100, 16)), V((0, 122, 10))], 15, raios=[1, 0.8, 0.45, 0.2]); P(nar, M['CORPO'])
    for s in (1, -1):
        P(caixa((s * 27, -20, 18), (18, 80, 14), 6, seg=3), M['CORPO'])
        P(tubo([V((s * 12, 120, 12)), V((s * 30, 40, 20)), V((s * 36, -60, 26))], 0.9), M['OURO'])   # filetes de ouro
    P(caixa((0, 120, 5), (90, 12, 2), 1, seg=2), M['OURO'])
    coroa(M, P, (0, -32, 62), 13, 14, M['OURO'], pontas=7)
    P(esfera((0, -32, 66), (10, 10, 6), 24, 12), M['VEL'])
    P(toro((0, -32, 59), 14, 1.6, seg=40, mseg=8), M['BRANCO'])                                     # arminho da coroa
    asa(M, P, -104, 54, 90, M['CORPO'], M['OURO'])
    for s in (1, -1): P(caixa((s * 46, -104, 62), (2, 20, 20), 1, seg=1), M['VEL'])
    estrela(M, P, (0, 70, 28), 6, M['OURO'])


from tanque_novo import k_tanque

NOVOS = {k: globals()['k_' + k] for k in KARTS if 'k_' + k in globals()}

if __name__ == '__main__':
    ks = sys.argv[1].split(',') if len(sys.argv) > 1 else KARTS
    for k in ks:
        random.seed(hash(k) % 1000)
        try:
            M, P = novo_kit(); NOVOS[k](M, P); fotos('novo', k); print('NOVO', k, flush=True)
        except Exception as e:
            import traceback; traceback.print_exc(); print('FALHOU', k, e, flush=True)
