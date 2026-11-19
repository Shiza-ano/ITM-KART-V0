# v0.9u CANYON MELHORADO (3 voltas e A-B): volta a ser faroeste a sério —
#   · as mesas deixam de ser cilindros lisos: camadas de rocha em socalcos (estratos de cores diferentes, desalinhados),
#     sulcos de erosão, rocha-chapéu por cima com arbustos, cone de detritos e pedregulhos na base
#   · chaminés de fada (hoodoos), arcos naturais de pedra, moinhos de rancho com a roda a girar
#   · arbustos secos, bolas de feno (tumbleweeds), caveiras de boi, rodas de carroça e vedações de madeira
# (as boxes, torres de faixas e outdoors do Racing Kit saíram do Canyon — ver kenney/decor_corrida.py)
# Usa as ajudas do rio_brasil.py (marca br=1, pode correr-se outra vez). Uso: python3 Ferramentas/canyon_ambiente.py
import math, os, random, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from rio_brasil import Mapa, rodar, COLIDE, BRILHA, METAL

RODA_Z = 1 << 28
BASE = '288e612a'   # commit com as mesas lisas originais
ESTRATOS = [0xb4502c, 0xc8643a, 0xa84426, 0xd27848, 0x9a3e22, 0xc05a34]


def mesa(m, o, rng):
    x, y, z = o['p']; sx, sy, sz = o['s']; yw = o['r']
    m.g('cone', x, y - 1, z, sx * 1.45, sy * 0.22, sz * 1.45, 0xb05a36, yw, 0, 'rocha_vermelha')        # cone de detritos
    n = rng.randint(4, 6); yy = y; h_rest = sy * 0.94
    for k in range(n):
        h = h_rest / (n - k) * rng.uniform(0.75, 1.25) if k < n - 1 else h_rest
        h = min(h, h_rest); e = 1.0 - 0.05 * k - rng.uniform(0, 0.04)
        ox, oz = rng.uniform(-0.035, 0.035) * sx, rng.uniform(-0.035, 0.035) * sz
        m.g('cil', x + ox, yy, z + oz, sx * e, h, sz * e, ESTRATOS[(k + int(x)) % len(ESTRATOS)], yw, COLIDE if k == 0 else 0, 'rocha_vermelha')
        m.g('cil', x + ox, yy + h - 0.6, z + oz, sx * e + 0.8, 0.6, sz * e + 0.8, 0x8a3a20, yw)            # degrau (rebordo)
        yy += h; h_rest -= h
        if h_rest <= 0.5: break
    m.g('cil', x, yy, z, sx * 0.86, 2.2, sz * 0.86, 0x7a341c, yw, 0, 'rocha_vermelha')                     # rocha-chapéu
    for k in range(rng.randint(8, 12)):                                                                   # sulcos de erosão
        a = rng.uniform(0, 2 * math.pi); r = 0.5 * (sx + sz) / 2 * 0.93
        hx, hz = math.cos(a) * r * sx / ((sx + sz) / 2), math.sin(a) * r * sz / ((sx + sz) / 2)
        m.g('caixa', x + hx, y, z + hz, 1.4, sy * rng.uniform(0.18, 0.3), 1.4, 0x7e3218, math.degrees(-a))
    for k in range(rng.randint(3, 6)):                                                                    # arbustos no topo
        a = rng.uniform(0, 2 * math.pi); r = rng.uniform(0, 0.35) * sx
        m.g('esf', x + math.cos(a) * r, yy + 2.0, z + math.sin(a) * r, 3, 1.6, 3, 0x6e7a3e)
    for k in range(rng.randint(5, 9)):                                                                    # pedregulhos na base
        a = rng.uniform(0, 2 * math.pi); r = 0.5 * sx * rng.uniform(1.05, 1.5); e = rng.uniform(1.5, 4.5)
        px, pz = x + math.cos(a) * r, z + math.sin(a) * r
        if m.dist_pista(px, pz)[0] > e + 2: m.g('esf', px, m.chao(px, pz) - e * 0.3, pz, e * 1.2, e, e, 0xa04a2a, rng.uniform(0, 360), 0, 'rocha_vermelha')


def hoodoo(m, x, z, rng):
    y = m.chao(x, z); h = rng.uniform(7, 16); r = rng.uniform(1.6, 3.0); yy = y - 0.5
    for k in range(3):
        hk = h / 3 * rng.uniform(0.8, 1.2)
        m.g('cil', x, yy, z, r * 2 * (1 - 0.18 * k), hk, r * 2 * (1 - 0.18 * k), ESTRATOS[(k + 1) % 6], 0, COLIDE if k == 0 else 0, 'rocha_vermelha')
        m.g('esf', x, yy + hk - 0.6, z, r * 2.2 * (1 - 0.18 * k), 1.2, r * 2.2 * (1 - 0.18 * k), 0x9a3e22)
        yy += hk
    m.g('esf', x, yy - 0.4, z, r * 2.6, r * 1.4, r * 2.4, 0x7a341c, rng.uniform(0, 360), 0, 'rocha_vermelha')   # chapéu
    m.ocupar(x, z, r + 2)


def arco(m, x, z, yw, rng):
    y = m.chao(x, z); vao = rng.uniform(12, 18); h = rng.uniform(12, 18)
    for sd in (-1, 1):
        px, pz = rodar(sd * vao / 2, 0, yw)
        m.g('cil', x + px, y - 1, z + pz, 6, h + 1, 5, 0xb4502c, yw, COLIDE, 'rocha_vermelha')
        m.g('cone', x + px, y - 1, z + pz, 9, 3, 8, 0xa84426, yw)
    m.g('esf', x, y + h - 2.0, z, vao + 9, 7, 5.5, 0xc05a34, yw, 0, 'rocha_vermelha')
    m.g('esf', x, y + h + 2.2, z, vao * 0.6, 3, 4.5, 0x9a3e22, yw)
    m.ocupar(x, z, vao / 2 + 4)


def moinho(m, x, z, yw):
    y = m.chao(x, z)
    for (dx, dz) in ((-1.2, -1.2), (1.2, -1.2), (-1.2, 1.2), (1.2, 1.2)):
        m.g('cil', x + dx, y, z + dz, 0.22, 9.5, 0.22, 0x6a5038, 0, 0, 'madeira')
    m.g('caixa', x, y + 4.5, z, 2.8, 0.15, 2.8, 0x6a5038)
    fx, fz = rodar(0, 0.9, yw)
    m.g('cilh', x + fx, y + 9.2, z + fz, 4.8, 4.8, 0.15, 0xc8c8c0, yw, METAL | RODA_Z)                 # roda a girar
    bx, bz = rodar(0, -1.2, yw)
    m.g('caixa', x + bx, y + 9.2, z + bz, 0.1, 1.4, 2.2, 0xc8c8c0, yw, METAL)                              # cauda
    m.g('cil', x + 3, y, z + 2, 3.2, 1.0, 3.2, 0x7a6a50, 0, COLIDE, 'tabuas')                             # bebedouro
    m.ocupar(x, z, 4)


def caveira(m, x, z, rng):
    y = m.chao(x, z); yw = rng.uniform(0, 360)
    m.g('esf', x, y, z, 0.7, 0.45, 0.9, 0xf2ead8, yw)
    for sd in (-1, 1):
        hx, hz = rodar(sd * 0.45, -0.1, yw)
        m.g('cone', x + hx, y + 0.25, z + hz, 0.18, 0.6, 0.18, 0xe8dcc0, yw)


def ambiente(nome, n_hoodoo, n_arco, n_moinho, n_mato):
    rng = random.Random(1851)
    m = Mapa(nome)
    # as mesas originais vêm sempre do commit BASE (antes deste script as trocar), para se poder correr outra vez
    import subprocess, json as _j
    orig = _j.loads(subprocess.run(['git', '-C', os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'), 'show',
                                    BASE + ':Assets/ITM_Jogo/Editor/Mapas/' + nome + '.json'], capture_output=True, check=True).stdout)
    mesas = [o for o in orig['objs'] if o['t'] == 'g_cil:rocha_vermelha' and o['s'][1] > 30]
    m.d['objs'] = [o for o in m.d['objs'] if not (o['t'] == 'g_cil:rocha_vermelha' and o['s'][1] > 30)]
    tops = {(round(o['p'][0]), round(o['p'][2])) for o in mesas}
    def tampa(o):   # a tampa lisa (cilindro baixo) que estava em cima de cada mesa
        return o['t'] == 'g_cil' and o['s'][1] <= 2.5 and max(o['s']) > 12 and (round(o['p'][0]), round(o['p'][2])) in tops
    m.d['objs'] = [o for o in m.d['objs'] if not tampa(o)]
    for o in mesas: mesa(m, o, rng)
    for o in mesas: m.ocupar(o['p'][0], o['p'][2], 0.75 * max(o['s'][0], o['s'][2]))
    t = m.t
    def sitio(r, dmin, dmax=1e9):
        for _ in range(400):
            x = t['x0'] + rng.uniform(0.05, 0.95) * t['tam']; z = t['z0'] + rng.uniform(0.05, 0.95) * t['tam']
            dp, i = m.dist_pista(x, z)
            if dmin < dp < dmax and m.livre(x, z, r, 1.0): return x, z, i
        return None
    feitos = dict(hoodoo=0, arco=0, moinho=0)
    for _ in range(n_hoodoo):
        s = sitio(3.5, 9, 120)
        if s: hoodoo(m, s[0], s[1], rng); feitos['hoodoo'] += 1
    for _ in range(n_arco):
        s = sitio(14, 14, 90)
        if s: arco(m, s[0], s[1], m.yaw(s[2]), rng); feitos['arco'] += 1
    for _ in range(n_moinho):
        s = sitio(5, 14, 80)
        if s: moinho(m, s[0], s[1], rng.uniform(0, 360)); feitos['moinho'] += 1
    for k in range(n_mato):
        s = sitio(1.2, 4, 70)
        if not s: continue
        x, z, _ = s; y = m.chao(x, z); r = rng.random()
        if r < 0.5: m.g('esf', x, y - 0.2, z, rng.uniform(1.2, 2.4), rng.uniform(0.6, 1.1), rng.uniform(1.2, 2.4), rng.choice([0x7a8a4a, 0x8a8a52, 0x6e7a3e]))
        elif r < 0.75: m.g('esf', x, y, z, 1.1, 1.0, 1.1, 0x9a7a4a)                                       # bola de feno
        elif r < 0.85: caveira(m, x, z, rng)
        elif r < 0.93:
            m.g('cilh', x, y, z, 1.6, 1.6, 0.14, 0x6a4a2a, rng.uniform(0, 360), 0, 'madeira')               # roda de carroça
        else:
            yw = rng.uniform(0, 360)
            for kk in range(3):
                px, pz = rodar(kk * 2.4 - 2.4, 0, yw)
                m.g('cil', x + px, y, z + pz, 0.18, 1.3, 0.18, 0x6a4a2a, 0, 0, 'madeira')
            m.g('caixa', x, y + 0.9, z, 5.2, 0.14, 0.08, 0x7a5a36, yw, 0, 'tabuas')
            m.g('caixa', x, y + 0.45, z, 5.2, 0.14, 0.08, 0x7a5a36, yw, 0, 'tabuas')
    print('  %d mesas refeitas' % len(mesas), feitos)
    m.gravar()


if __name__ == '__main__':
    ambiente('ITM_Canyon', 22, 2, 2, 140)
    ambiente('ITM_CanyonAB', 40, 4, 3, 260)
