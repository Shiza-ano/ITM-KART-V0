# REMAKE: ferramentas para remodelar os mapas que já existem POR CIMA do JSON (não refaz o traçado nem o terreno).
# Tudo o que se põe leva "rk": 1 e é tirado antes de voltar a pôr (pode correr-se as vezes que for preciso).
import json, math, os, random
import numpy as np
from scipy.spatial import cKDTree

R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')
PASTA = os.path.join(R, 'Assets/ITM_Jogo/Editor/Mapas')
BRILHA, COLIDE, METAL, RODA_Y, RODA_Z = 1 << 24, 1 << 25, 1 << 26, 1 << 27, 1 << 28


def hexi(h): return int(h.lstrip('#'), 16) if isinstance(h, str) else int(h)


class Cena:
    def __init__(s, nome, seed=1):
        s.nome = nome
        s.caminho = os.path.join(PASTA, nome + '.json')
        s.d = json.load(open(s.caminho))
        s.d['objs'] = [o for o in s.d['objs'] if not o.get('rk')]
        s.extra = json.loads(s.d.get('extra') or '{}')
        a = np.array(s.d['amostras'], float).reshape(-1, 4)
        s.P, s.W, s.N = a[:, :3], a[:, 3], len(a)
        f = np.roll(s.P, -2, 0) - np.roll(s.P, 2, 0); f[:, 1] = 0
        s.F = f / np.maximum(1e-6, np.linalg.norm(f, axis=1))[:, None]
        s.D = np.stack([s.F[:, 2], np.zeros(s.N), -s.F[:, 0]], 1)
        s.yaw = np.degrees(np.arctan2(s.F[:, 0], s.F[:, 2]))
        s.fim = int(s.d.get('fim', -1))
        s.arv = cKDTree(s.P[:, [0, 2]])
        s.rng = random.Random(seed)
        s.ocupado = []
        T = s.d['terreno']; s.T = T
        s.H = None
        if T and T.get('res'):
            b = np.fromfile(os.path.join(PASTA, nome + '_altura.bytes'), '<u2').reshape(T['res'], T['res'])
            s.H = T['hmin'] + b / 65535.0 * (T['hmax'] - T['hmin'])
        # objetos grandes que já lá estão (para não pôr coisas em cima)
        for o in s.d['objs']:
            sx, sz = (o['s'][0], o['s'][2]) if len(o['s']) >= 3 else (1, 1)
            if o['t'].startswith('g_') and max(sx, sz) > 6: s.ocupado.append((o['p'][0], o['p'][2], max(sx, sz) * 0.5))

    # ---- consultas
    def chao(s, x, z):
        if s.H is None: return 0.0
        T = s.T; res = T['res']
        fx = (x - T['x0']) / T['tam'] * (res - 1); fz = (z - T['z0']) / T['tam'] * (res - 1)
        ix = int(np.clip(np.floor(fx), 0, res - 2)); iz = int(np.clip(np.floor(fz), 0, res - 2))
        tx = float(np.clip(fx - ix, 0, 1)); tz = float(np.clip(fz - iz, 0, 1)); H = s.H
        return float((H[iz, ix] * (1 - tx) + H[iz, ix + 1] * tx) * (1 - tz) + (H[iz + 1, ix] * (1 - tx) + H[iz + 1, ix + 1] * tx) * tz)

    def dentro(s, x, z, margem=10):
        T = s.T
        if not T or not T.get('res'): return True
        return T['x0'] + margem < x < T['x0'] + T['tam'] - margem and T['z0'] + margem < z < T['z0'] + T['tam'] - margem

    def dist(s, x, z):
        d, i = s.arv.query([x, z]); return float(d), int(i)

    def livre(s, x, z, raio, folga=4.0):
        d, i = s.dist(x, z)
        if d < s.W[i] + raio + folga: return False
        for ox, oz, orr in s.ocupado:
            if (ox - x) ** 2 + (oz - z) ** 2 < (orr + raio) ** 2: return False
        return s.dentro(x, z)

    def ocupar(s, x, z, raio): s.ocupado.append((x, z, raio))

    def lado(s, i, lat, alto=0.0):
        i %= s.N; p = s.P[i] + s.D[i] * lat
        return [float(p[0]), float(p[1] + alto), float(p[2])]

    def limites(s, margem=60):
        T = s.T
        if T and T.get('res'): return (T['x0'] + margem, T['z0'] + margem, T['x0'] + T['tam'] - margem, T['z0'] + T['tam'] - margem)
        mn = s.P[:, [0, 2]].min(0) - margem; mx = s.P[:, [0, 2]].max(0) + margem
        return (mn[0], mn[1], mx[0], mx[1])

    # ---- pôr coisas
    def add(s, t, p, r=0.0, sz=(1, 1, 1), c=0):
        s.d['objs'].append(dict(t=t, p=[round(float(v), 3) for v in p], r=round(float(r), 2), s=[round(float(v), 3) for v in sz], c=int(c), rk=1))

    def g(s, forma, x, y, z, sx, sy, sz, cor, r=0.0, flags=0, tex=None):
        s.add('g_' + forma + (':' + tex if tex else ''), (x, y, z), r, (sx, sy, sz), hexi(cor) | flags)

    def luz(s, x, y, z, alcance, intens, cor):
        s.add('g_luz', (x, y, z), 0, (alcance, intens, 1), hexi(cor))

    def espalhar(s, n, raio, area, fn, folga=4.0, tentativas=40, perto=None, longe=None):
        feitos = 0
        for _ in range(n * tentativas):
            if feitos >= n: break
            x = s.rng.uniform(area[0], area[2]); z = s.rng.uniform(area[1], area[3])
            d, i = s.dist(x, z)
            if perto is not None and d > s.W[i] + perto: continue
            if longe is not None and d < s.W[i] + longe: continue
            if not s.livre(x, z, raio, folga): continue
            s.ocupar(x, z, raio); fn(x, z, s.chao(x, z)); feitos += 1
        return feitos

    def ao_longo(s, passo, lat, fn, desde=0.0, ate=1.0, folga=0.5, so_retas=False):
        n = s.fim if s.fim > 0 else s.N
        for i in range(int(n * desde), int(n * ate), passo):
            if so_retas and abs(((s.yaw[(i + 4) % s.N] - s.yaw[(i - 4) % s.N] + 180) % 360) - 180) > 12: continue
            for l in ((-1, 1) if lat else (0,)):
                q = s.lado(i, l * (s.W[i] + abs(lat))) if lat else s.lado(i, 0)
                if lat and not s.livre(q[0], q[2], 0.6, folga): continue
                y = s.chao(q[0], q[2]) if lat else q[1]
                fn(q[0], q[2], y, i, l)

    def gravar(s, **extra):
        s.extra.update(extra)
        s.d['extra'] = json.dumps(s.extra, ensure_ascii=False)
        json.dump(s.d, open(s.caminho, 'w'), ensure_ascii=False)
        n = sum(1 for o in s.d['objs'] if o.get('rk'))
        print(s.nome, '·', n, 'peças novas ·', len(s.d['objs']), 'no total')


# ================================================================== peças de cenário (com referências reais)
def predio(c, x, z, y, larg, alt, fundo, cor, yaw=0.0, janela='ffe9a8', brilho=False, telhado=None, tex=None, varandas=False):
    c.g('caixa', x, y - 6, z, larg, alt + 6, fundo, cor, yaw, COLIDE, tex)
    cs, sn = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
    f = BRILHA if brilho else 0
    for k in range(1, max(2, int(alt / 3.3))):
        yy = y + k * 3.3 - 1.3
        for lado in (-1, 1):
            dx, dz = sn * lado * (fundo / 2 + 0.06), cs * lado * (fundo / 2 + 0.06)
            c.g('caixa', x + dx, yy, z + dz, larg * 0.84, 1.3, 0.12, janela, yaw, f)
            if varandas and k % 2 == 0:
                c.g('caixa', x + dx * 1.04, yy - 0.75, z + dz * 1.04, larg * 0.7, 0.18, 0.9, 'dcdcdc', yaw)
    if telhado == 'pir': c.g('pir', x, y + alt, z, larg * 1.08, alt * 0.18 + 2, fundo * 1.08, 'b5482e', yaw)
    elif telhado: c.g('caixa', x, y + alt, z, larg * 0.6, 2.2, fundo * 0.5, telhado, yaw)


def arvore(c, x, z, y, k=1.0, folha='3f7f2e', tronco='6b4a2b'):
    c.g('cil', x, y, z, 0.6 * k, 3.2 * k, 0.6 * k, tronco)
    c.g('esf', x, y + 2.4 * k, z, 4.6 * k, 4.2 * k, 4.6 * k, folha)
    c.g('esf', x + 1.2 * k, y + 3.6 * k, z + 0.4 * k, 3.0 * k, 2.8 * k, 3.0 * k, folha)


def pinheiro(c, x, z, y, k=1.0, neve=False, cor='2e5a2a'):
    c.g('cil', x, y, z, 0.6 * k, 2.0 * k, 0.6 * k, '5a3a22')
    for i, (r, h) in enumerate(((4.4, 4.0), (3.4, 3.6), (2.3, 3.0))):
        yy = y + (1.6 + i * 2.2) * k
        c.g('cone', x, yy, z, r * k, h * k, r * k, cor)
        if neve: c.g('cone', x, yy + h * k * 0.55, z, r * k * 0.5, h * k * 0.45, r * k * 0.5, 'f4f8fc')


def luzinhas(c, pts, cores=('ff3b3b', 'ffd23f', '3bff6a', '3b9bff', 'ff6bf2'), k=0.35):
    for i, (x, y, z) in enumerate(pts):
        c.g('esf', x, y, z, k, k, k, cores[i % len(cores)], flags=BRILHA)


def bandeirolas(c, a, b, y, cores=('e63946', 'ffd23f', '2f6bea', '3bb84a', 'ffffff'), n=14):
    """fio de bandeirinhas (festas populares) entre dois pontos (x, z)"""
    for k in range(n + 1):
        t = k / n
        x, z = a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t
        yy = y - math.sin(t * math.pi) * 1.2
        c.g('pir', x, yy - 0.7, z, 0.7, -0.9, 0.08, cores[k % len(cores)], math.degrees(math.atan2(b[0] - a[0], b[1] - a[1])) + 90)


def cabo(c, a, b, cor='303030', esp=0.12, n=None):
    """cabo entre dois pontos 3D (escadinha de pedaços horizontais: os g_* só rodam no eixo Y)"""
    a, b = np.array(a, float), np.array(b, float)
    L = np.linalg.norm(b - a); n = n or max(2, int(L / 1.2))
    yaw = math.degrees(math.atan2(b[0] - a[0], b[2] - a[2]))
    for k in range(n):
        t = (k + 0.5) / n; p = a + (b - a) * t; p[1] -= math.sin(t * math.pi) * L * 0.02
        c.g('caixa', p[0], p[1], p[2], esp, esp, L / n * 1.05, cor, yaw)


def sitio(c, x, z, raio, folga=6.0, passo=8.0, maxd=400.0):
    """procura, em espiral à volta de (x, z), um sítio livre para uma peça grande; devolve (x, z, chão) ou None"""
    a = 0.0; d = 0.0
    while d <= maxd:
        px, pz = x + math.cos(a) * d, z + math.sin(a) * d
        if c.livre(px, pz, raio, folga):
            c.ocupar(px, pz, raio); return px, pz, c.chao(px, pz)
        a += 0.7; d += passo * 0.18
    return None


def centro(c):
    n = c.fim if c.fim > 0 else c.N
    return c.P[:n, [0, 2]].mean(0)


def borda(c, ang, frac=0.82):
    """ponto na borda do terreno (ângulo em graus a partir do centro do traçado)"""
    cx, cz = centro(c); x0, z0, x1, z1 = c.limites(20)
    r = min(x1 - x0, z1 - z0) * 0.5 * frac
    return cx + math.cos(math.radians(ang)) * r, cz + math.sin(math.radians(ang)) * r
