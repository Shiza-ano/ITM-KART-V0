# v0.9o VIDA NOS CIRCUITOS: os circuitos mais vazios (Submerso, Galactic War, Escritório, Cidade das Nuvens, Canyon e
# Lapónia) ganham peças temáticas à beira da estrada, dos dois lados, como os mapas A-B — a estrada deixa de ser
# "nua". Só peças simples (formas g_*), fora da estrada (2,5 a 12 m da berma), longe das caixas, rampas, obstáculos
# e de outras peças grandes. Corre DEPOIS dos geradores (e do circuitos_1km.py). Pode correr várias vezes: tira as
# peças que pôs da última vez (marcadas com "vd") e volta a pô-las.
# Uso: python3 Ferramentas/vida_circuitos.py
import json, math, os, random
import numpy as np
from scipy.spatial import cKDTree

PASTA = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../Assets/ITM_Jogo/Editor/Mapas')
from mapas_base import BRILHA, COLIDE


def hexi(c): return int(c, 16)


class Vida:
    def __init__(s, nome, seed):
        s.f = os.path.join(PASTA, nome + '.json')
        s.d = json.load(open(s.f))
        s.d['objs'] = [o for o in s.d['objs'] if not o.get('vd')]
        A = np.array(s.d['amostras'], float).reshape(-1, 4)
        s.N = len(A); s.P = A[:, :3]; s.W = A[:, 3]
        F = np.roll(s.P, -2, 0) - np.roll(s.P, 2, 0); F[:, 1] = 0; F /= np.linalg.norm(F, axis=1)[:, None]
        s.F = F; s.D = np.stack([F[:, 2], np.zeros(s.N), -F[:, 0]], 1)
        s.yaw = np.degrees(np.arctan2(F[:, 0], F[:, 2]))
        s.arv = cKDTree(s.P[:, [0, 2]])
        jogo = ('caixa', 'rampa', 'arco', 'placa_turbo', 'bola_gigante', 'esmagador', 'bomba', 'comboio', 'poste', 'tnt', 'atalho', 'chevron')
        s.evitar = [np.array(o['p'])[[0, 2]] for o in s.d['objs'] if o['t'].split(':')[0] in jogo]
        grandes = [o for o in s.d['objs'] if max(o['s']) > 4 and o['t'] not in ('mar', 'g_luz')]
        s.ocup = cKDTree([np.array(o['p'])[[0, 2]] for o in grandes]) if grandes else None
        s.rng = random.Random(seed); s.n = 0

    def ponto(s, i, lat):
        i %= s.N
        return s.P[i] + s.D[i] * lat

    def livre(s, q, folga=3.0):
        d, i = s.arv.query([q[0], q[2]])
        if d < s.W[i] + 2.0: return False
        if any(np.hypot(*(e - q[[0, 2]])) < 10 for e in s.evitar): return False
        if s.ocup is not None and s.ocup.query([q[0], q[2]])[0] < folga: return False
        return True

    def g(s, forma, x, y, z, sx, sy, sz, cor, r=0.0, flags=0, tex=None):
        c = (hexi(cor) if isinstance(cor, str) else cor) | flags
        s.d['objs'].append(dict(t='g_' + forma + (':' + tex if tex else ''), p=[round(float(x), 3), round(float(y), 3), round(float(z), 3)],
                                r=round(float(r), 2), s=[round(float(sx), 3), round(float(sy), 3), round(float(sz), 3)], c=int(c), vd=1))
        s.n += 1

    def ao_longo(s, passo_m, dmin, dmax, prob=1.0):
        """(i, lado, ponto, yaw) a cada ~passo_m metros, dos dois lados, a dmin..dmax m da berma."""
        passo = float(np.mean(np.linalg.norm(np.roll(s.P, -1, 0) - s.P, axis=1)))
        k = max(1, int(round(passo_m / passo)))
        for i in range(0, s.N, k):
            for ld in (-1, 1):
                if s.rng.random() > prob: continue
                q = s.ponto(i, ld * (s.W[i] + s.rng.uniform(dmin, dmax)))
                if s.livre(q): yield i, ld, q, float(s.yaw[i])

    def gravar(s):
        json.dump(s.d, open(s.f, 'w'), ensure_ascii=False)
        print('%s: +%d peças à beira da estrada' % (os.path.basename(s.f), s.n))


def submerso():
    v = Vida('ITM_Submerso', 71)
    cor_coral = ['ff6f91', 'ff9671', 'ffc75f', 'f9f871', 'd65db1', '5ee6c8']
    for i, ld, q, y in v.ao_longo(7, 2.5, 10, 0.85):
        r = v.rng.random(); x, h, z = q
        if r < 0.35:   # coral: cones e bolas coloridas (brilham um pouco)
            c = v.rng.choice(cor_coral)
            for k in range(v.rng.randrange(2, 5)):
                hh = v.rng.uniform(1.2, 3.2)
                v.g('cone', x + v.rng.uniform(-1, 1), h, z + v.rng.uniform(-1, 1), 0.5, hh, 0.5, c, 0, BRILHA)
            v.g('esf', x, h - 0.2, z, 1.6, 1.0, 1.6, c)
        elif r < 0.6:  # algas altas a ondular (verdes)
            for k in range(3):
                hh = v.rng.uniform(3, 6)
                v.g('cil', x + v.rng.uniform(-0.8, 0.8), h, z + v.rng.uniform(-0.8, 0.8), 0.25, hh, 0.25, v.rng.choice(['2f8f4a', '3fae5a', '1f6f3a']))
        elif r < 0.75: # estrela-do-mar e anémona
            v.g('cil', x, h, z, 1.4, 0.15, 1.4, 'ff7a3a', v.rng.uniform(0, 360))
            v.g('esf', x + 1.5, h - 0.1, z, 0.9, 0.7, 0.9, 'e85ad0', 0, BRILHA)
        elif r < 0.88: # coluna de bolhas
            for k in range(6): v.g('esf', x, h + 0.8 + k * 1.1, z, 0.35 + k * 0.05, 0.35 + k * 0.05, 0.35 + k * 0.05, 'dff6ff', 0, BRILHA)
        else:          # cardume de peixes (bolinhas coloridas a meia altura)
            c = v.rng.choice(['ffd23f', '3bc9ff', 'ff6b6b'])
            for k in range(7): v.g('esf', x + v.rng.uniform(-2, 2), h + v.rng.uniform(2.5, 4.5), z + v.rng.uniform(-2, 2), 0.5, 0.3, 0.8, c, y)
    for i, ld, q, y in v.ao_longo(60, 4, 8):  # baús do tesouro
        v.g('caixa', q[0], q[1], q[2], 1.6, 1.0, 1.0, '7a4a22', y + 90, COLIDE, 'madeira')
        v.g('caixa', q[0], q[1] + 1.0, q[2], 1.65, 0.3, 1.05, 'ffd23f', y + 90, BRILHA)
    v.gravar()


def galactico():
    v = Vida('ITM_Galactico', 72)
    for i, ld, q, y in v.ao_longo(12, 1.5, 3.0):   # postes de néon (as "luzes da pista")
        x, h, z = q
        v.g('cil', x, h, z, 0.25, 3.2, 0.25, '3a3f4a')
        v.g('esf', x, h + 3.3, z, 0.6, 0.6, 0.6, '3bf0ff' if ld > 0 else 'ff3bd0', 0, BRILHA)
    for i, ld, q, y in v.ao_longo(9, 4, 12, 0.8):
        r = v.rng.random(); x, h, z = q
        if r < 0.3:    # contentores de carga
            v.g('caixa', x, h, z, 2.4, 2.0, 4.0, v.rng.choice(['c8d0dc', 'ff8a1f', '3b6bff']), y + v.rng.uniform(-20, 20), COLIDE)
        elif r < 0.5:  # antena parabólica
            v.g('cil', x, h, z, 0.3, 2.5, 0.3, '9aa0a8'); v.g('esf', x, h + 2.6, z, 2.2, 0.6, 2.2, 'e8ecf4', y)
        elif r < 0.75: # plantas alienígenas a brilhar
            for k in range(3): v.g('esf', x + v.rng.uniform(-1, 1), h + v.rng.uniform(0.3, 1.6), z + v.rng.uniform(-1, 1), 0.7, 0.7, 0.7, v.rng.choice(['7cff3b', 'b03bff', '3bffd0']), 0, BRILHA)
            v.g('cil', x, h, z, 0.15, 1.6, 0.15, '2a5a3a')
        else:          # rochas a flutuar
            v.g('esf', x, h + v.rng.uniform(3, 7), z, v.rng.uniform(1, 2.5), v.rng.uniform(0.8, 2), v.rng.uniform(1, 2.5), '6a6a78', v.rng.uniform(0, 360))
    v.gravar()


def escritorio():
    v = Vida('ITM_Escritorio', 73)
    for i, ld, q, y in v.ao_longo(6, 2.5, 9, 0.8):
        r = v.rng.random(); x, h, z = q
        if r < 0.25:   # pilha de papéis
            for k in range(v.rng.randrange(3, 8)): v.g('caixa', x, h + k * 0.32, z, 2.1, 0.3, 2.9, 'f8f8f4', y + v.rng.uniform(-12, 12))
        elif r < 0.45: # lápis gigantes deitados
            c = v.rng.choice(['ffd23f', '3b9bff', 'ff5a5a'])
            v.g('cilh', x, h + 0.4, z, 0.8, 0.8, 7, c, y + v.rng.uniform(-30, 30))
        elif r < 0.6:  # caneca de café
            v.g('cil', x, h, z, 2.2, 2.6, 2.2, v.rng.choice(['f4f4f4', 'e63946', '2f6bea']), 0, COLIDE)
            v.g('cil', x, h + 2.4, z, 1.9, 0.2, 1.9, '4a2a14')
        elif r < 0.8:  # post-its colados no chão
            v.g('caixa', x, h + 0.02, z, 1.8, 0.04, 1.8, v.rng.choice(['fff36a', 'ff9ad5', '8aff9a', '7ad7ff']), v.rng.uniform(0, 90), BRILHA)
        else:          # agrafador e borracha
            v.g('caixa', x, h, z, 1.4, 1.0, 4.0, '2a2a30', y, COLIDE)
            v.g('caixa', x + 2.5, h, z, 1.6, 0.8, 2.6, 'ff8ab0', y + 30)
    v.gravar()


def nuvens():
    v = Vida('ITM_Nuvens', 74)
    for i, ld, q, y in v.ao_longo(8, 3, 14, 0.85):
        r = v.rng.random(); x, h, z = q
        if r < 0.55:   # nuvens fofas a acompanhar a estrada (um pouco abaixo dela)
            for k in range(v.rng.randrange(3, 6)):
                rr = v.rng.uniform(2.5, 5)
                v.g('esf', x + v.rng.uniform(-3, 3), h - 3 + v.rng.uniform(-1, 1.5), z + v.rng.uniform(-3, 3), rr * 1.4, rr, rr * 1.4, 'ffffff')
        elif r < 0.85: # balões coloridos com fio
            c = v.rng.choice(['ff5a5a', 'ffd23f', '3bc9ff', 'b06bff', '7cff6a'])
            v.g('esf', x, h + 4, z, 1.6, 2.0, 1.6, c, 0, BRILHA); v.g('cil', x, h + 1.2, z, 0.05, 2.8, 0.05, 'f4f4f4')
        else:          # pássaros (gaivotas brancas) a voar
            v.g('caixa', x, h + v.rng.uniform(6, 10), z, 2.4, 0.15, 0.6, 'f8f8f8', y + v.rng.uniform(-40, 40))
    v.gravar()


def canyon():
    v = Vida('ITM_Canyon', 75)
    for i, ld, q, y in v.ao_longo(8, 2.5, 6, 0.85):
        r = v.rng.random(); x, h, z = q
        if r < 0.4:    # catos com braços
            hh = v.rng.uniform(2.5, 4.5)
            v.g('cil', x, h, z, 0.7, hh, 0.7, '3f8f4a', 0, COLIDE)
            for sd in (-1, 1):
                if v.rng.random() < 0.7:
                    v.g('cil', x + sd * 0.7, h + hh * 0.45, z, 0.5, 0.4, 0.5, '3f8f4a'); v.g('cil', x + sd * 0.95, h + hh * 0.45, z, 0.45, hh * 0.4, 0.45, '3f8f4a')
        elif r < 0.6:  # barris de madeira
            v.g('cil', x, h, z, 1.1, 1.4, 1.1, '8a5a2e', 0, COLIDE, 'madeira')
        elif r < 0.75: # bolas de feno (tumbleweed)
            v.g('esf', x, h, z, 1.2, 1.0, 1.2, 'b8925a')
        elif r < 0.9:  # rodas de carroça encostadas
            v.g('cilh', x, h + 0.9, z, 1.8, 1.8, 0.15, '6a4428', y)
        else:          # caveira de vaca numa pedra
            v.g('esf', x, h, z, 1.6, 0.9, 1.6, 'a06a4a'); v.g('esf', x, h + 0.8, z, 0.6, 0.45, 0.7, 'f4ecd8')
    v.gravar()


def lapónia():
    v = Vida('ITM_Natal', 76)
    for i, ld, q, y in v.ao_longo(9, 2.5, 8, 0.85):
        r = v.rng.random(); x, h, z = q
        if r < 0.45:   # abetos pequenos com neve
            v.g('cil', x, h, z, 0.3, 0.8, 0.3, '5a3a22'); v.g('cone', x, h + 0.6, z, 1.6, 2.6, 1.6, '2e5a2a'); v.g('cone', x, h + 2.2, z, 0.9, 0.9, 0.9, 'f4f6fa')
        elif r < 0.65: # lanternas (luz quente)
            v.g('cil', x, h, z, 0.15, 1.6, 0.15, '2a2a30'); v.g('caixa', x, h + 1.6, z, 0.5, 0.6, 0.5, 'ffd890', 0, BRILHA)
        elif r < 0.85: # montes de neve
            v.g('esf', x, h - 0.3, z, 2.6, 1.2, 2.0, 'f4f6fa', y)
        else:          # presentes
            for k in range(3): v.g('caixa', x + k * 0.9, h, z, 0.8, 0.8, 0.8, v.rng.choice(['e63946', '3b9bff', 'ffd23f', '3bc96a']), v.rng.uniform(0, 60))
    v.gravar()


if __name__ == '__main__':
    for fn in (submerso, galactico, escritorio, nuvens, canyon, lapónia): fn()
