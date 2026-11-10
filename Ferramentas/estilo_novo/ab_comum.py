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


def caminho_suave(pontos3d):
    """Curva suave (Catmull-Rom) pelos pontos (x, y, z) dados, aberta, de ~3 em 3 m: devolve (xz, y)."""
    from mapas_base import catmull
    P4 = [(x, y, z, W) for (x, y, z) in pontos3d]
    Q = catmull(P4 + [P4[-1], P4[0]], n_por_seg=40)
    Q = Q[:(len(P4) - 1) * 40]
    return Q[:, [0, 2]], Q[:, 1]


def lugares_salto(d, L, n=3):
    """Sítios para os SALTOS (lombas): no meio de retas, um em cada terço do traçado (metros desde a partida)."""
    s = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(d, axis=0).T))])
    ang = np.degrees(np.unwrap(np.arctan2(np.gradient(d[:, 0]), np.gradient(d[:, 1]))))
    esc = []
    lim = np.linspace(L * 0.08, L * 0.92, n + 1)
    for b in range(n):
        melhor = None
        for sc in np.arange(lim[b], lim[b + 1], 10.0):
            seg = (s > sc - 90) & (s < sc + 70)
            if not seg.any(): continue
            v = np.ptp(ang[seg])
            if v < 10 and (melhor is None or v < melhor[0]) and all(abs(sc - e) > 400 for e in esc): melhor = (v, sc)
        if melhor: esc.append(melhor[1])
    return sorted(esc)


def lomba(s_, sc, A=8.0, Lj=90.0):
    """Altura extra de uma lomba que acaba num salto: sobe devagar até ao pico (sc) e cai a pique a seguir."""
    u = np.clip((s_ - (sc - Lj * 0.7)) / Lj, -1, 2)
    q = np.clip(1 - (u - 0.7) / 0.3, 0, 1)
    return np.where(u < 0, 0, np.where(u < 0.7, A * u / 0.7, np.where(u < 1.0, A * q ** 1.6, 0)))


def tracado(ordens, regresso_lado=-1, folga=230.0, pontos3d=None, saltos=3):
    """Pontos 4D (x, y, z, w) da descida + regresso. O regresso sai em frente da meta e contorna o traçado por fora
    (invólucro convexo afastado 'folga' metros) até chegar à partida por trás (-z).
    v0.9o: 'pontos3d' (em vez das ordens) para traçados dados ponto a ponto (Montes Verdes) e LOMBAS de salto."""
    from scipy.spatial import ConvexHull
    if pontos3d is not None:
        d, y0 = caminho_suave(pontos3d)
    else:
        d = tartaruga(ordens); y0 = None
    L = comprimento(d)
    s = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(d, axis=0).T))])
    y = TOPO - (TOPO - FUNDO) * s / L if y0 is None else y0
    sitios = lugares_salto(d, L, saltos) if saltos else []
    alvo = np.arange(0, L, 9.0)
    xs = np.interp(alvo, s, d[:, 0]); zs = np.interp(alvo, s, d[:, 1]); ys = np.interp(alvo, s, y)
    for sc in sitios: ys = ys + lomba(alvo, sc)
    desc = [(float(a), float(b), float(c), W) for a, b, c in zip(xs, ys, zs)]
    if L - alvo[-1] > 5: desc.append((float(d[-1, 0]), float(y[-1]), float(d[-1, 1]), W))
    tracado.sitios_salto = sitios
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
tracado.sitios_salto = []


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
    def __init__(s, cena, tema, ordens, seed, extra, regresso_lado=-1, mar=None, parede=45.0, camadas_fn=None, pontos3d=None, atalhos=0):   # v0.9o: sem atalhos (as rampas só com turbo não serviam para nada)
        s.rng = random.Random(seed)
        pts, s.Ldesc = tracado(ordens, regresso_lado, pontos3d=pontos3d)
        s.sitios_salto = list(tracado.sitios_salto)
        s.ndesc = sum(1 for p in pts if p[3] == W)
        P = Pista(pts, passo=2.0, suave_y=8)
        s.P = P
        ult = pts[s.ndesc - 1]
        s.fim = int(np.argmin(np.hypot(P.P[:, 0] - ult[0], P.P[:, 2] - ult[2]) + (np.arange(P.N) > P.N * 0.9) * 1e6))
        validar(P, s.fim, cena)
        s.saltos = [int(round(sc / 2.0)) for sc in s.sitios_salto]          # amostra do pico de cada lomba
        s.atalhos = s.procurar_atalhos(atalhos) if atalhos else []
        print('  saltos nas amostras', s.saltos, '· atalhos', [(a[0], a[2]) for a in s.atalhos])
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
            # atalhos: um vale a direito entre a rampa e a chegada (o voo nunca bate no terreno)
            for (i0, ld, i1, A, B, tipo) in s.atalhos:
                ab_ = B[[0, 2]] - A[[0, 2]]; LL = float(np.dot(ab_, ab_))
                tt = np.clip(((X - A[0]) * ab_[0] + (Z - A[2]) * ab_[1]) / LL, 0, 1)
                dd = np.hypot(X - (A[0] + ab_[0] * tt), Z - (A[2] + ab_[1] * tt))
                alt = A[1] + (B[1] - A[1]) * tt - (4.0 if tipo == 'voo' else 0.35)
                kk = np.clip(1 - (dd - 9) / 16, 0, 1)
                H = np.where(kk > 0, np.minimum(H, alt * kk + H * (1 - kk)), H)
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

    # ---------------------------------------------------------------- v0.9o ATALHOS (só com turbo) nos ganchos
    def procurar_atalhos(s, n):
        """Curvas grandes (ganchos e cotovelos de 80° ou mais): rampa no lado de dentro antes da curva, voo por cima
        do cotovelo e aterragem na estrada depois dela, mais abaixo. Só quem vai com turbo salta (ITMAtalho).
        Escolhe as curvas onde o atalho poupa mais caminho (pelo menos 45 %)."""
        P, fim = s.P, s.fim
        cum = np.concatenate([[0], np.cumsum(P.curva[:fim] * 2.0)])
        cand = []
        for i0 in range(100, fim - 150, 3):
            if any(abs(i0 - j) < 70 for j in s.saltos): continue
            for span in range(40, 170, 4):
                i1 = i0 + span
                if i1 >= fim - 30: break
                vira = cum[i1] - cum[i0]
                if abs(vira) < 80: continue
                ld = 1 if vira > 0 else -1
                A = P.P[i0] + P.D[i0] * ld * (P.W[i0] - 1.7)
                B = P.P[i1].copy()
                corda = float(np.hypot(*(B - A)[[0, 2]]))
                arco = span * 2.0
                if 45 < corda < 150 and corda < arco * 0.62 and A[1] > B[1] - 1 and not any(abs(i1 - j) < 50 for j in s.saltos):
                    cand.append((corda / arco, i0, ld, i1, A, B))
        cand.sort(key=lambda c: c[0])
        res = []
        for c in cand:
            if any(abs(c[1] - r[0]) < 300 for r in res): continue
            res.append(c[1:] + ('voo',))
            if len(res) >= n: break
        # curvas em U muito largas (Montes Verdes, Canyon): CAMINHO DE TERRA por dentro — salta com turbo para o caminho,
        # conduz por um vale escavado no monte e salta outra vez para a estrada (este salto não precisa de turbo)
        if len(res) < n:
            cam = []
            for i0 in range(100, fim - 200, 5):
                if any(abs(i0 - j) < 70 for j in s.saltos): continue
                for span in range(80, 200, 5):
                    i1 = i0 + span
                    if i1 >= fim - 30: break
                    vira = cum[i1] - cum[i0]
                    if abs(vira) < 100: continue
                    ld = 1 if vira > 0 else -1
                    A = P.P[i0] + P.D[i0] * ld * (P.W[i0] - 1.7)
                    B = P.P[i1].copy()
                    corda = float(np.hypot(*(B - A)[[0, 2]]))
                    if 110 < corda < 270 and corda < span * 2.0 * 0.8 and span * 2.0 - corda > 80 and A[1] > B[1] + 2 and not any(abs(i1 - j) < 50 for j in s.saltos):
                        cam.append((corda / (span * 2.0), i0, ld, i1, A, B))
            cam.sort(key=lambda c: c[0])
            for c in cam:
                if any(abs(c[1] - r[0]) < 300 or abs(c[3] - r[2]) < 200 for r in res): continue
                res.append(c[1:] + ('caminho',))
                if len(res) >= n: break
        return sorted(res, key=lambda r: r[0])

    def por_atalhos(s):
        for (i0, ld, i1, A, B, tipo) in s.atalhos:
            s.m.add('atalho', A, float(s.P.yaw[i0]), (1, 1, 1), 0)
            if tipo == 'voo':
                s.m.add('atalho_pt', s.P.P[i1], 0, (1, 1, 1), 1)                  # voo com turbo até à estrada
            else:
                M1 = A + (B - A) * 0.16; M2 = A + (B - A) * 0.86
                M1[1] = A[1] + (B[1] - A[1]) * 0.16 - 0.35; M2[1] = A[1] + (B[1] - A[1]) * 0.86 - 0.35
                s.m.add('atalho_pt', M1, 0, (1, 1, 1), 1)                          # voo com turbo para o caminho
                s.m.add('atalho_pt', M2, 0, (1, 1, 1), 0)                          # conduzir pelo caminho de terra
                s.m.add('atalho_pt', s.P.P[i1], 0, (1, 1, 1), 2)                   # salto livre de volta à estrada
            s.m.add('atalho_pt', s.P.P[min(i1 + 6, s.fim - 1)], 0, (1, 1, 1), 0)

    def no_atalho(s, x, z, folga=10.0):
        for (i0, ld, i1, A, B, tipo) in s.atalhos:
            ab_ = (B - A)[[0, 2]]; LL = float(np.dot(ab_, ab_))
            t = np.clip(((x - A[0]) * ab_[0] + (z - A[2]) * ab_[1]) / LL, 0, 1)
            if math.hypot(x - (A[0] + ab_[0] * t), z - (A[2] + ab_[1] * t)) < folga: return True
        return False

    # ---------------------------------------------------------------- v0.9o SALTOS (lombas) com pilares às riscas
    def por_saltos(s):
        P = s.P
        for i in s.saltos:
            for ld in (-1, 1):
                for k in range(-30, 4, 3):     # pilares vermelhos e brancos dos dois lados, na subida da lomba
                    q = s.lado(i + k, ld * (P.W[i + k] + 1.6))
                    y = float(P.P[i + k, 1])
                    for b in range(3):
                        s.m.g('cil', q[0], y + b * 0.6, q[2], 0.45, 0.6, 0.45, 'e63946' if b % 2 == 0 else 'f4f4f4')
            # faixa "SALTO!" por cima da estrada antes da lomba
            j = i - 34; p = P.P[j]
            for ld in (-1, 1):
                q = s.lado(j, ld * (P.W[j] + 2))
                s.m.g('cil', q[0], float(p[1]), q[2], 0.5, 8, 0.5, 'f4f4f4')
            s.m.g('caixa', p[0], float(p[1]) + 7.2, p[2], 2 * P.W[j] + 4, 1.6, 0.3, 'ff9f1c', float(P.yaw[j]), BRILHA)
            # moedas no ar a seguir ao salto
            for k in range(6):
                q = P.ponto(i + 3 + k * 3, 0, 3.0 + 2.0 * math.sin(k / 5 * math.pi))
                s.m.add('moeda', q, float(P.yaw[i]))

    # ---------------------------------------------------------------- v0.9o ESTRADA VIVA (cenário junto à estrada)
    def estrada_viva(s, cores=('e63946', 'f4f4f4'), faixa_cor='2f6bea', faixas=('ff9f1c', '2f6bea', 'e63946', '7cc44a')):
        """Postes de berma às riscas de 24 em 24 m nas retas, bandeirolas e faixas de patrocínio por cima da estrada:
        é o que se vê de perto a 130 km/h."""
        P, fim = s.P, s.fim
        for i in range(20, fim - 10, 12):
            if abs(P.curva[i]) > 0.5 or any(abs(i - j) < 40 for j in s.saltos): continue
            for ld in (-1, 1):
                q = s.lado(i, ld * (P.W[i] + 1.4))
                if s.no_atalho(q[0], q[2], 6): continue
                y = s.m.chao(q[0], q[2])
                s.m.g('cil', q[0], y, q[2], 0.22, 0.6, 0.22, cores[0])
                s.m.g('cil', q[0], y + 0.6, q[2], 0.22, 0.35, 0.22, cores[1])
        n = 0
        for i in range(160, fim - 60, 170):
            if abs(P.curva[i]) > 0.3 or any(abs(i - j) < 50 for j in s.saltos): continue
            p = P.P[i]; cor = faixas[n % len(faixas)]; n += 1
            for ld in (-1, 1):
                q = s.lado(i, ld * (P.W[i] + 2.2))
                s.m.g('cil', q[0], s.m.chao(q[0], q[2]), q[2], 0.45, float(p[1]) - s.m.chao(q[0], q[2]) + 8.5, 0.45, 'dcdcdc')
            s.m.g('caixa', p[0], float(p[1]) + 6.6, p[2], 2 * P.W[i] + 5, 1.9, 0.35, cor, float(P.yaw[i]), BRILHA)
            # bandeirolas penduradas por baixo da faixa
            for k in range(-5, 6):
                q = P.ponto(i, k * P.W[i] / 5.5, 5.6)
                s.m.g('caixa', q[0], q[1] - 0.7, q[2], 0.8, 0.7, 0.06, faixas[(k + n) % len(faixas)], float(P.yaw[i]))

    # ---------------------------------------------------------------- corrida e obstáculos (iguais à DESCIDA)
    def corrida(s, tipo_bola=7, arco_partida=True, estilos=None):
        # v0.9o: estilos dos obstáculos de cada mapa (poste, bomba, esmagador, comboio) + TNT + atravessamentos
        e = dict(poste=1, bomba=2, esmag=0, comboio=-1)
        e.update(estilos or {})
        P, m, fim = s.P, s.m, s.fim
        FD = fim / P.N
        m.add('arco', P.ponto(fim), float(P.yaw[fim]))                       # meta
        if arco_partida:
            m.add('malha:arco_partida', (P.P[4, 0], P.P[4, 1], P.P[4, 2]), float(P.yaw[4]), (2.4, 2.4, 2.4), 0)
        m.corrida(rampas=(), moedas=tuple(FD * f for f in np.linspace(0.03, 0.97, 16)), caixas=(), arco=True, dirigivel=False, chevrons=True)
        # vedações nas curvas fortes não: cada mapa põe as suas (muro do tema)
        rng = s.rng
        tipos = ['bolas', 'postes', 'tnt', 'meteoros', 'esmag', 'combo', 'comboio', 'bolas', 'tnt', 'postes', 'meteoros', 'combo']
        if e['comboio'] < 0: tipos = [t for t in tipos if t != 'comboio']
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
                    m.objs.append(dict(t='poste', p=[round(float(v), 3) for v in pos], r=round(float(P.yaw[qq]), 2), s=[1.6, 0, 0], c=e['poste']))
        def bomba(i_, fase):
            m.objs.append(dict(t='bomba', p=[round(float(v), 3) for v in P.P[i_]], r=round(float(P.yaw[i_]), 2), s=[round(float(P.W[i_]), 2), 4.0, round(fase, 2)], c=e['bomba']))
        def esmag(i_, fase):
            m.objs.append(dict(t='esmagador', p=[round(float(v), 3) for v in P.P[i_]], r=round(float(P.yaw[i_]), 2), s=[round(float(P.W[i_]), 2), 4.0, round(fase, 2)], c=e['esmag']))
        def tnt(i_):
            # caixotes de TNT desencontrados (deixam sempre uma passagem)
            w_ = float(P.W[i_]); buraco = rng.choice((-1, 0, 1))
            for fila in range(3):
                for col in (-1, 0, 1):
                    if col == buraco or (fila == 1 and col == -buraco): continue
                    q = i_ + fila * 7
                    pos = P.P[q] + P.D[q] * (col * w_ * 0.55 + rng.uniform(-1.5, 1.5))
                    m.objs.append(dict(t='tnt', p=[round(float(v), 3) for v in pos], r=round(float(P.yaw[q]), 2), s=[1, 4, 0], c=0))
                buraco = -buraco if buraco else rng.choice((-1, 1))
        def comboio(i_):
            m.objs.append(dict(t='comboio', p=[round(float(v), 3) for v in P.P[i_]], r=round(float(P.yaw[i_]), 2), s=[round(float(P.W[i_]), 2), 7.0, rng.random()], c=e['comboio']))
        k = 0; i = 70
        while i < fim - 60:
            if abs(P.curva[i]) > 0.6 or any(-40 < i - j < 30 for j in s.saltos) or any(a[0] - 20 < i < a[2] + 10 for a in s.atalhos): i += 5; continue
            t = tipos[k % len(tipos)]
            if t == 'bolas':
                for j, (fase, vel) in enumerate(((0.0, 3.0), (0.5, 3.6), (0.25, 4.2))): bola(i + j * 9, fase, vel)
            elif t == 'postes': postes(i, 10)
            elif t == 'meteoros':
                for j in range(3): bomba(i + j * 8, j * 0.33)
            elif t == 'esmag':
                esmag(i, 0.0); esmag(i + 10, 0.5)
            elif t == 'tnt': tnt(i)
            elif t == 'comboio': comboio(i + 6)
            else:
                postes(i, 6); bola(i + 12, 0.3, 3.4); bomba(i + 28, 0.6)
            k += 1
            i += 45
        print('  obstáculos:', k)
        s.por_saltos()
        s.por_atalhos()

    def gravar(s):
        # tira o cenário que ficou no caminho dos atalhos (o voo passa por ali)
        if s.atalhos:
            fica = ('arco', 'atalho', 'atalho_pt', 'mar', 'mar_verde', 'moeda', 'bola_gigante', 'poste', 'bomba', 'esmagador', 'tnt', 'comboio', 'chevron')
            antes = len(s.m.objs)
            s.m.objs = [o for o in s.m.objs if o['t'] in fica or not s.no_atalho(o['p'][0], o['p'][2], 11)]
            print('  tirados do caminho dos atalhos:', antes - len(s.m.objs))
        s.m.gravar()
        print('  %s: %.0f m de descida, desnível %.0f m, %d objetos' % (s.m.nome, s.fim * 2, s.P.P[0, 1] - s.P.P[s.fim, 1], len(s.m.objs)))
