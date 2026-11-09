# Peças comuns dos mapas de PONTO A a PONTO B (v0.9n): traçado "tartaruga" (retas e curvas) a descer de 330 m até
# ~10 m, regresso escondido por trás (o construtor precisa de um traçado fechado), terreno em desfiladeiro,
# obstáculos ao estilo da DESCIDA original (Montes Verdes) e moedas. Cada mapa (mapas_ab.py) só põe o cenário.
import math, random, sys, os
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from mapas_base import Pista, Mapa, Terreno, ruido2, COLIDE, BRILHA, METAL, hexi
from scipy.spatial import cKDTree

COMPRIMENTO = 3480.0     # metros de descida (igual à DESCIDA original: 1744 amostras de 2 m)
TOPO, FUNDO = 330.0, 10.0
W = 12.0                 # meia-largura da estrada (24 m)
WR = 6.0                 # meia-largura do regresso


def tartaruga(ordens, passo=12.0):
    """ordens: ('r', metros) reta · ('c', graus, raio) curva (+ = para a direita, visto de cima com +z em frente).
    Devolve os pontos (x, z) de 'passo' em 'passo' metros, a começar em (0, 0) virado para +z."""
    x, z, h = 0.0, 0.0, 0.0       # h = rumo em graus (0 = +z, 90 = +x)
    pts = [(x, z)]
    for o in ordens:
        if o[0] == 'r':
            n = max(1, int(round(o[1] / passo)))
            for _ in range(n):
                x += math.sin(math.radians(h)) * o[1] / n; z += math.cos(math.radians(h)) * o[1] / n
                pts.append((x, z))
        else:
            ang, R = o[1], o[2]
            comp = abs(math.radians(ang)) * R
            n = max(2, int(round(comp / passo)))
            for _ in range(n):
                h0 = h; h += ang / n
                hm = math.radians((h0 + h) / 2)
                d = 2 * R * math.sin(abs(math.radians(ang / n)) / 2)
                x += math.sin(hm) * d; z += math.cos(hm) * d
                pts.append((x, z))
    return np.array(pts)


def comprimento(pts):
    return float(np.sum(np.hypot(*np.diff(pts, axis=0).T)))


def tracado(ordens, regresso_lado=-1, folga=230.0):
    """Pontos 4D (x, y, z, w) da descida + regresso. O regresso sai em frente da meta e contorna o traçado por fora
    (invólucro convexo afastado 'folga' metros) até chegar à partida por trás (-z)."""
    from scipy.spatial import ConvexHull
    d = tartaruga(ordens)
    L = comprimento(d)
    s = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(d, axis=0).T))])
    y = TOPO - (TOPO - FUNDO) * s / L
    alvo = np.arange(0, L, 18.0)
    xs = np.interp(alvo, s, d[:, 0]); zs = np.interp(alvo, s, d[:, 1]); ys = np.interp(alvo, s, y)
    desc = [(float(a), float(b), float(c), W) for a, b, c in zip(xs, ys, zs)]
    if L - alvo[-1] > 9: desc.append((float(d[-1, 0]), FUNDO, float(d[-1, 1]), W))
    # regresso
    tan = d[-1] - d[-4]; tan /= np.linalg.norm(tan)
    e1 = d[-1] + tan * 90
    nuvem = np.vstack([d, [[0, -150]], [e1]])
    h = ConvexHull(nuvem)
    c = nuvem[h.vertices].mean(0)
    O = []
    for v in nuvem[h.vertices]:
        u = v - c; O.append(v + u / np.linalg.norm(u) * folga)
    O = np.array(O)
    n = len(O)
    ie = int(np.argmin(np.hypot(*(O - e1).T)))
    ist = int(np.argmin(np.hypot(*(O - np.array([0, -150])).T)))
    def caminho(passo):
        l = [ie]; k = ie
        while k != ist: k = (k + passo) % n; l.append(k)
        return l
    a1, a2 = caminho(1), caminho(-1)
    comp = lambda l: sum(np.hypot(*(O[l[i + 1]] - O[l[i]])) for i in range(len(l) - 1))
    if regresso_lado == 0: via = a1 if comp(a1) < comp(a2) else a2
    else:
        # o lado pedido: o caminho cujo ponto médio fica desse lado em x
        mx1 = np.mean(O[a1][:, 0]); mx2 = np.mean(O[a2][:, 0])
        via = a1 if (mx1 - mx2) * regresso_lado > 0 else a2
    rpts = [e1] + [O[k] for k in via] + [np.array([0.0, -170.0]), np.array([0.0, -80.0])]
    # tira pontos demasiado juntos
    lim = [rpts[0]]
    for p in rpts[1:]:
        if np.hypot(*(p - lim[-1])) > 60: lim.append(p)
    rs = np.concatenate([[0], np.cumsum([np.hypot(*(lim[i + 1] - lim[i])) for i in range(len(lim) - 1)])])
    ry = FUNDO + (TOPO - FUNDO) * np.clip(rs / rs[-1] * 1.15, 0, 1)
    reg = [(float(p[0]), float(yy), float(p[1]), WR) for p, yy in zip(lim, ry)]
    return desc + reg, L


def validar(P, fim, nome):
    """Avisa se dois troços da descida ficam perto demais (o desfiladeiro precisa de espaço) ou se há cruzamentos."""
    Q = P.P[:fim, [0, 2]]
    arv = cKDTree(Q)
    pior = 1e9
    for i, j in arv.query_pairs(70.0):
        if abs(i - j) > 90: pior = min(pior, float(np.hypot(*(Q[i] - Q[j]))))
    # descida contra o regresso
    R = P.P[fim + 20:P.N - 20, [0, 2]]
    dr = cKDTree(R).query(Q)[0].min() if len(R) else 1e9
    raio = 1 / max(1e-6, np.max(np.abs(np.radians(P.curva[:fim]))))
    print('%s: descida %.0f m · troços mais perto %.0f m · regresso a %.0f m · raio mínimo %.0f m' % (
        nome, fim * 2.0, pior if pior < 1e8 else -1, dr, raio))
    return pior, dr


class MapaAB:
    def __init__(s, cena, tema, ordens, seed, extra, regresso_lado=-1, mar=None, parede=45.0, camadas_fn=None):
        s.rng = random.Random(seed)
        pts, s.Ldesc = tracado(ordens, regresso_lado)
        s.ndesc = sum(1 for p in pts if p[3] == W)
        P = Pista(pts, passo=2.0, suave_y=8)
        s.P = P
        ult = pts[s.ndesc - 1]
        s.fim = int(np.argmin(np.hypot(P.P[:, 0] - ult[0], P.P[:, 2] - ult[2]) + (np.arange(P.N) > P.N * 0.9) * 1e6))
        validar(P, s.fim, cena)
        m = Mapa(cena, tema, P, seed)
        m.fim = s.fim
        m.extra = extra
        s.m = m
        # mar: a função recebe os limites do terreno (o mesmo quadrado que o Terreno vai usar) e devolve a máscara
        s.mar = None; s.mar_info = None
        if mar is not None:
            mn = P.P[:, [0, 2]].min(0) - 200; mx = P.P[:, [0, 2]].max(0) + 200
            tam = float(max(mx - mn)); cc = (mn + mx) / 2
            lim = (cc[0] - tam / 2 + 30, cc[1] - tam / 2 + 30, cc[0] + tam / 2 - 30, cc[1] + tam / 2 - 30)
            s.mar_info = mar(lim); s.mar = s.mar_info[0]
        s.parede = parede
        s.construir_terreno(camadas_fn)

    # terreno: desfiladeiro a acompanhar a estrada (como na DESCIDA) + mar onde a função disser
    def construir_terreno(s, camadas_fn):
        P, N = s.P, s.P.N
        arv = cKDTree(P.P[:, [0, 2]])
        parede = s.parede
        mar = s.mar
        def base(X, Z):
            xs, zs = X.ravel(), Z.ravel(); num = np.zeros(xs.shape); den = np.zeros(xs.shape)
            for i in range(0, N, 3):
                d = np.hypot(xs - P.P[i, 0], zs - P.P[i, 2]); w_ = np.exp(-(d / 45.0) ** 2) + 1e-12
                num += w_ * P.P[i, 1]; den += w_
            dmin, idx = arv.query(np.stack([xs, zs], 1))
            t = np.clip((dmin - P.W[idx] - 6) / 70.0, 0, 1); t = t * t * (3 - 2 * t)
            H = num / den + parede * t
            H = H.reshape(X.shape)
            H = H + 3.0 * ruido2(X, Z, 60, 3) + np.clip(H - 300, 0, None) * 0.3
            if mar is not None:
                k = mar(X, Z)                       # 0..1 (1 = mar alto)
                dm = dmin.reshape(X.shape) - P.W[idx].reshape(X.shape)
                k = k * np.clip((dm - 14) / 40.0, 0, 1)
                H = H * (1 - k) + (-7.0) * k
            return H
        def cam(ter):
            C = np.zeros(ter.X.shape + (4,))
            k = ter.d - ter.w
            C[..., 2] = 1
            C[(k < 14)] = (0.4, 0.6, 0, 0)
            C[(k < 3)] = (0, 1, 0, 0)
            C[(k > 40) & (ter.H > 200)] = (0.6, 0, 0.4, 0)
            C[ter.H < 1.5] = (0, 0, 0, 1)            # areia/praia junto à água
            return C
        Terreno(s.m, base, margem=200, res=513, faixa=3.0, rampa=12.0, camadas_fn=camadas_fn or cam)

    # ---------------------------------------------------------------- ajudas
    def lado(s, i, dist):
        return s.P.P[i] + s.P.D[i] * dist

    def peca(s, nome, x, z, yaw=0.0, esc=1.0, colide=True, folga=2.5, y=None):
        d, i = s.P.arvore.query([x, z])
        if d < s.P.W[i] + folga: return False
        s.m.add('malha:' + nome, (x, s.m.chao(x, z) - 0.05 if y is None else y, z), yaw, (esc, esc, esc), (COLIDE if colide else 0))
        return True

    def obj(s, t, x, z, yaw=0.0, esc=(1, 1, 1), c=0, folga=2.5, y=None, dy=0.0):
        d, i = s.P.arvore.query([x, z])
        if d < s.P.W[i] + folga: return False
        s.m.add(t, (x, (s.m.chao(x, z) if y is None else y) + dy, z), yaw, esc, c)
        return True

    def assento(s, x, z, sx, sz, yaw):
        """(altura mais baixa do chão debaixo da peça, altura no centro): para nada ficar a flutuar nas encostas."""
        a = math.radians(yaw); ca, sa = math.cos(a), math.sin(a)
        hs = [s.m.chao(x, z)]
        for u in (-0.5, 0.5):
            for v in (-0.5, 0.5):
                lx, lz = u * sx, v * sz
                hs.append(s.m.chao(x + lx * ca + lz * sa, z - lx * sa + lz * ca))
        return min(hs), hs[0]

    def g(s, forma, x, z, sx, sy, sz, cor, yaw=0.0, flags=0, tex=None, folga=2.0, y=None, dy=0.0, assentar=False):
        d, i = s.P.arvore.query([x, z])
        r = math.hypot(sx, sz) * 0.5
        if d < s.P.W[i] + folga + r * 0.7: return False
        if assentar and y is None:
            ymin, yc = s.assento(x, z, sx, sz, yaw)
            sy += yc - ymin; yy = ymin + dy
        else: yy = (s.m.chao(x, z) if y is None else y) + dy
        s.m.g(forma, x, yy, z, sx, sy, sz, cor, yaw, flags, tex)
        s.ultimo_topo = yy + sy
        return True

    def limites(s):
        t = s.m.ter
        return t.x0 + 30, t.z0 + 30, t.x0 + t.tam - 30, t.z0 + t.tam - 30

    def ao_longo(s, passo, dist, i0=0, i1=None, lados=(-1, 1), jitter=0.0):
        """Gera (i, lado, ponto, yaw_para_a_estrada) ao longo da descida."""
        i1 = s.fim if i1 is None else i1
        for i in range(i0, i1, passo):
            for ld in lados:
                dd = dist + (s.rng.uniform(-jitter, jitter) if jitter else 0)
                q = s.lado(i, ld * (s.P.W[i] + dd))
                yield i, ld, q, float(s.P.yaw[i]) + (90 if ld > 0 else -90)

    # ---------------------------------------------------------------- corrida e obstáculos (iguais à DESCIDA)
    def corrida(s, tipo_bola=7, arco_partida=True):
        P, m, fim = s.P, s.m, s.fim
        FD = fim / P.N
        m.add('arco', P.ponto(fim), float(P.yaw[fim]))                       # meta
        if arco_partida:
            m.add('malha:arco_partida', (P.P[4, 0], P.P[4, 1], P.P[4, 2]), float(P.yaw[4]), (2.4, 2.4, 2.4), 0)
        m.corrida(rampas=(), moedas=tuple(FD * f for f in np.linspace(0.03, 0.97, 16)), caixas=(), arco=True, dirigivel=False, chevrons=True)
        # vedações nas curvas fortes não: cada mapa põe as suas (muro do tema)
        rng = s.rng
        tipos = ['bolas', 'postes', 'meteoros', 'esmag', 'combo', 'bolas', 'postes', 'meteoros', 'combo']
        def bola(i_, fase, vel):
            w_ = float(P.W[i_]); diam = 5.2
            m.objs.append(dict(t='bola_gigante', p=[round(float(v), 3) for v in P.P[i_]], r=round(float(P.yaw[i_]), 2),
                               s=[diam, round(w_ - diam * 0.5 - 0.3, 2), round(vel, 2)], c=tipo_bola | ((int(fase * 255) & 255) << 8)))
        def postes(i_, n=10):
            for fila in range(n // 2):
                q = i_ + 1 + fila * 5
                w_ = float(P.W[q]); passagem = rng.uniform(-w_ * 0.6, w_ * 0.6)
                for lat in np.linspace(-w_ * 0.85, w_ * 0.85, 5) + rng.uniform(-1.2, 1.2):
                    if abs(lat - passagem) < 2.6: continue
                    qq = q + rng.choice((0, 1, 2))
                    pos = P.P[qq] + P.D[qq] * lat
                    m.objs.append(dict(t='poste', p=[round(float(v), 3) for v in pos], r=round(float(P.yaw[qq]), 2), s=[1.6, 0, 0], c=1))
        def bomba(i_, fase):
            m.objs.append(dict(t='bomba', p=[round(float(v), 3) for v in P.P[i_]], r=round(float(P.yaw[i_]), 2), s=[round(float(P.W[i_]), 2), 4.0, round(fase, 2)], c=2))
        def esmag(i_, fase):
            m.objs.append(dict(t='esmagador', p=[round(float(v), 3) for v in P.P[i_]], r=round(float(P.yaw[i_]), 2), s=[round(float(P.W[i_]), 2), 4.0, round(fase, 2)], c=0))
        k = 0; i = 70
        while i < fim - 60:
            if abs(P.curva[i]) > 0.6: i += 5; continue
            t = tipos[k % len(tipos)]
            if t == 'bolas':
                for j, (fase, vel) in enumerate(((0.0, 3.0), (0.5, 3.6), (0.25, 4.2))): bola(i + j * 9, fase, vel)
            elif t == 'postes': postes(i, 10)
            elif t == 'meteoros':
                for j in range(3): bomba(i + j * 8, j * 0.33)
            elif t == 'esmag':
                esmag(i, 0.0); esmag(i + 10, 0.5)
            else:
                postes(i, 6); bola(i + 12, 0.3, 3.4); bomba(i + 28, 0.6)
            k += 1
            i += 45
        print('  obstáculos:', k)

    def gravar(s):
        s.m.gravar()
        print('  %s: %.0f m de descida, desnível %.0f m, %d objetos' % (s.m.nome, s.fim * 2, s.P.P[0, 1] - s.P.P[s.fim, 1], len(s.m.objs)))
