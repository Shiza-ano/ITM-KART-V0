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


def lugares_salto(d, L, n=3, evitar=()):
    """Sítios para os SALTOS (lombas): no meio de retas, um em cada terço do traçado (metros desde a partida)."""
    s = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(d, axis=0).T))])
    ang = np.degrees(np.unwrap(np.arctan2(np.gradient(d[:, 0]), np.gradient(d[:, 1]))))
    esc = []
    lim = np.linspace(L * 0.08, L * 0.92, n + 1)
    for b in range(n):
        melhor = None
        for sc in np.arange(lim[b], lim[b + 1], 10.0):
            if any(a < sc < b_ for a, b_ in evitar): continue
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


# v0.9p TROÇOS (remodelação das descidas, ao estilo das descidas do Angry Birds Go): cada mapa diz que ambientes
# atravessa e onde (fração da descida). A estrada muda de largura em cada um e o terreno muda de forma.
LARG = dict(gruta=9.0, tunel=10.0, fenda=8.5, ruela=8.5, ponte=10.0, vau=13.0, floresta=11.0, vale=15.0)
ESPACO = ('gruta', 'tunel', 'ponte', 'vau')           # troços com o seu próprio cenário (sem obstáculos nem faixas)


def ajustar_trocos(d, L, trocos):
    """Põe os VAUS e as PONTES numa reta (procura até 300 m para cada lado da posição pedida) e devolve os troços
    com f0/f1 (frações da descida) já certos."""
    s = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(d, axis=0).T))])
    ang = np.degrees(np.unwrap(np.arctan2(np.gradient(d[:, 0]), np.gradient(d[:, 1]))))
    res = []
    for t in trocos:
        t = dict(t)
        if t['tipo'] in ('vau', 'ponte'):
            Lz = (t['f1'] - t['f0']) * L; c0 = (t['f0'] + t['f1']) / 2 * L
            melhor = None
            for c in np.arange(max(Lz / 2 + 150, c0 - 300), min(L - Lz / 2 - 150, c0 + 300), 10.0):
                seg = (s > c - Lz / 2 - 30) & (s < c + Lz / 2 + 30)
                v = np.ptp(ang[seg]) + abs(c - c0) * 0.02
                if any(not (c + Lz / 2 + 60 < r['f0'] * L or c - Lz / 2 - 60 > r['f1'] * L) for r in res): continue
                if melhor is None or v < melhor[0]: melhor = (v, c)
            if melhor: t['f0'], t['f1'] = (melhor[1] - Lz / 2) / L, (melhor[1] + Lz / 2) / L
        res.append(t)
    return res


def tracado(ordens, regresso_lado=-1, folga=230.0, pontos3d=None, saltos=3, trocos=(), salto_alt=8.0, ondas=None):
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
    T = ajustar_trocos(d, L, trocos)
    tracado.trocos = T
    y = TOPO - (TOPO - FUNDO) * s / L if y0 is None else np.asarray(y0, float)
    # vaus: a estrada fica plana (a água tem de ficar à mesma altura dos dois lados); o resto desce um pouco mais
    dy = np.diff(y); meio = (s[1:] + s[:-1]) / 2
    plano = np.zeros(len(dy), bool)
    for t in T:
        if t['tipo'] == 'vau': plano |= (meio > t['f0'] * L) & (meio < t['f1'] * L)
    if plano.any() and dy[~plano].sum() != 0:
        dy = np.where(plano, 0.0, dy * dy.sum() / dy[~plano].sum())
        y = np.concatenate([[y[0]], y[0] + np.cumsum(dy)])
    evitar = [(t['f0'] * L - 90, t['f1'] * L + 50) for t in T]
    sitios = lugares_salto(d, L, saltos, evitar) if saltos else []
    alvo = np.arange(0, L, 9.0)
    xs = np.interp(alvo, s, d[:, 0]); zs = np.interp(alvo, s, d[:, 1]); ys = np.interp(alvo, s, y)
    for sc in sitios: ys = ys + lomba(alvo, sc, A=salto_alt)
    # v0.9q MONTANHA-RUSSA: ondas seguidas na estrada (sobe-e-desce) entre as frações f0 e f1 da descida
    if ondas:
        f0, f1, amp, comp_onda = ondas
        u = (alvo - f0 * L) / max(1.0, (f1 - f0) * L)
        env = np.clip(np.minimum(u, 1 - u) * 6, 0, 1) * ((u > 0) & (u < 1))
        ys = ys + env * amp * (1 - np.cos(2 * math.pi * (alvo - f0 * L) / comp_onda)) * 0.5
    def larg(m_):
        for t in T:
            if t['f0'] * L <= m_ <= t['f1'] * L: return t.get('w', LARG.get(t['tipo'], W))
        return W
    desc = [(float(a), float(b), float(c), larg(m_)) for a, b, c, m_ in zip(xs, ys, zs, alvo)]
    if L - alvo[-1] > 5: desc.append((float(d[-1, 0]), float(y[-1]), float(d[-1, 1]), W))
    tracado.sitios_salto = sitios
    tracado.ndesc = len(desc)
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
tracado.trocos = []
tracado.ndesc = 0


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
    def __init__(s, cena, tema, ordens, seed, extra, regresso_lado=-1, mar=None, parede=45.0, camadas_fn=None, pontos3d=None, atalhos=0,
                 trocos=(), canal=4.0, incl_max=0.0, saltos=3, salto_alt=8.0, ondas=None):   # v0.9q: curvas inclinadas, saltos, ondas · v0.9o: sem atalhos · v0.9p: troços (gruta, túnel, fenda, ruela, ponte, vau, floresta, vale) e canal
        s.rng = random.Random(seed)
        pts, s.Ldesc = tracado(ordens, regresso_lado, pontos3d=pontos3d, trocos=trocos, saltos=saltos, salto_alt=salto_alt, ondas=ondas)
        s.sitios_salto = list(tracado.sitios_salto)
        s.ndesc = tracado.ndesc
        s.trocos = [dict(t) for t in tracado.trocos]
        P = Pista(pts, passo=2.0, suave_y=8)
        s.P = P
        ult = pts[s.ndesc - 1]
        s.fim = int(np.argmin(np.hypot(P.P[:, 0] - ult[0], P.P[:, 2] - ult[2]) + (np.arange(P.N) > P.N * 0.9) * 1e6))
        validar(P, s.fim, cena)
        # v0.9q CURVAS INCLINADAS (como no Angry Birds Go): o lado de fora da curva sobe até incl_max graus
        if incl_max > 0:
            c = np.radians(P.curva) * 40.0          # 1 = curva de raio 40 m
            b = -np.clip(c * incl_max * 1.15, -incl_max, incl_max)
            b[s.fim - 10:] = 0.0
            for t in s.trocos:
                if t['tipo'] in ('vau', 'ponte'): b[max(0, int(t['f0'] * s.fim) - 15):int(t['f1'] * s.fim) + 15] = 0.0
            for sc in s.sitios_salto:
                k = int(round(sc / 2.0)); b[max(0, k - 50):k + 15] = 0.0
            kk = np.ones(31) / 31
            P.incl = np.convolve(np.pad(b, 15, mode='edge'), kk, mode='valid')
            print('  curvas inclinadas: máx %.0f°' % np.abs(P.incl).max())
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
        # troços: amostras de cada um + perfil do terreno (altura do talude junto à estrada e da parede ao longe)
        for t in s.trocos:
            t['i0'] = int(t['f0'] * s.fim); t['i1'] = min(s.fim - 5, int(t['f1'] * s.fim))
            print('  troço %-8s %4d..%4d (%.0f m)' % (t['tipo'], t['i0'], t['i1'], (t['i1'] - t['i0']) * 2.0))
        N = P.N
        can = np.full(N, float(canal)); par = np.full(N, float(parede))
        PERFIL = dict(gruta=(14.0, 70.0), tunel=(11.0, 60.0), fenda=(26.0, 95.0), ruela=(1.0, None), vau=(0.4, 0.5),
                      ponte=(0.0, 0.0), floresta=(canal * 1.3, None), vale=(1.0, 0.3))
        for t in s.trocos:
            c_, p_ = PERFIL[t['tipo']]
            c_ = t.get('canal', c_)
            p_ = t.get('parede', parede if p_ is None else (parede * p_ if p_ <= 1 else p_))
            can[t['i0']:t['i1']] = c_; par[t['i0']:t['i1']] = p_
        can[s.fim + 8:] = 0.0
        k = np.ones(21) / 21
        s.can = np.convolve(np.pad(can, 10, mode='edge'), k, mode='valid')
        s.par = np.convolve(np.pad(par, 10, mode='edge'), k, mode='valid')
        s.cortes = []                       # rios (vaus) e ravinas (pontes) escavados no terreno
        sem_aterro = []
        for t in s.trocos:
            if t['tipo'] == 'vau': s.cortes.append(s.corte(t, fundo=2.4, comp=t.get('rio', 26.0)))
            if t['tipo'] == 'ponte':
                s.cortes.append(s.corte(t, fundo=t.get('fundo', 32.0), comp=(t['i1'] - t['i0']) * 2.0 - 22))
                sem_aterro.append(((t['i0'] + 6) / N, (t['i1'] - 6) / N))
        s.sem_aterro = sem_aterro
        s.construir_terreno(camadas_fn)
        n0 = len(s.m.objs)
        s.cenario_trocos()
        s.n_trocos = (n0, len(s.m.objs))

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
            tc = np.clip((dmin - P.W[idx] - 1.0) / 9.0, 0, 1); tc = tc * tc * (3 - 2 * tc)
            H = num / den + s.par[idx] * t + s.can[idx] * tc        # v0.9p: canal com taludes junto à estrada
            H = H.reshape(X.shape)
            for f in s.cortes: H = f(X, Z, H)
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
        Terreno(s.m, base, margem=200, res=513, faixa=3.0, rampa=12.0, camadas_fn=camadas_fn or cam, sem_aterro=s.sem_aterro)


    # ---------------------------------------------------------------- v0.9p TROÇOS
    def em_troco(s, i, tipos=ESPACO, folga=12):
        for t in s.trocos:
            if t['tipo'] in tipos and t['i0'] - folga <= i <= t['i1'] + folga: return t
        return None

    def lateral_livre(s, ic, vmax):
        """Até onde se pode escavar para cada lado da amostra ic sem chegar perto de outro troço da estrada."""
        P = s.P; res = []
        for ld in (-1, 1):
            ult = P.W[ic] + 8
            for v in np.arange(P.W[ic] + 8, vmax, 5.0):
                q = P.P[ic] + P.D[ic] * ld * v
                dd, j = P.arvore.query([q[0], q[2]])
                if min(abs(j - ic), P.N - abs(j - ic)) > 50 and dd < P.W[j] + 30: break
                ult = v
            res.append(ult)
        return -res[0], res[1]

    def corte(s, t, fundo, comp):
        """Rio (vau) ou ravina (ponte) a atravessar a estrada a direito: devolve a função que escava o terreno."""
        P = s.P; ic = (t['i0'] + t['i1']) // 2
        vmin, vmax = s.lateral_livre(ic, 170.0)
        t['ic'], t['vmin'], t['vmax'], t['comp'] = ic, vmin, vmax, comp
        Pc, F, D = P.P[ic], P.F[ic], P.D[ic]
        yb = float(P.P[t['i0']:t['i1'], 1].min()) - fundo
        t['yb'] = yb
        print('    corte %s: lados %.0f..%.0f m, fundo %.1f, comprimento %.0f m' % (t['tipo'], vmin, vmax, yb, comp))
        def f(X, Z, H):
            u = (X - Pc[0]) * F[0] + (Z - Pc[2]) * F[2]
            v = (X - Pc[0]) * D[0] + (Z - Pc[2]) * D[2]
            k = np.clip(1 - (np.abs(u) - comp / 2) / 14.0, 0, 1) * np.clip(1 - (v - vmax) / 18.0, 0, 1) * np.clip(1 - (vmin - v) / 18.0, 0, 1)
            k = k * k * (3 - 2 * k)
            return H * (1 - k) + np.minimum(H, yb + 1.5 * ruido2(X, Z, 20, 2)) * k
        return f

    def rasto(s, i0, i1, passo=4, alto=1.1, fase=0.0):
        """Rasto de moedas na trajetória (em S suave), como nas descidas do Angry Birds Go."""
        P = s.P
        for i in range(i0, i1, passo):
            lat = 0.45 * P.W[i] * math.sin(fase + (i - i0) / 22.0)
            s.m.add('moeda', P.ponto(i, lat, alto), float(P.yaw[i]))

    def cenario_trocos(s):
        for t in s.trocos:
            getattr(s, '_t_' + t['tipo'])(t)

    def _boca(s, i, cor, tex, alto, w):
        """Boca de gruta/túnel: rochedos grandes à volta da entrada."""
        m, P, rng = s.m, s.P, s.rng
        p = P.P[i]
        for ld in (-1, 1):
            for k in range(3):
                q = s.lado(i, ld * (w + 6 + k * 7))
                m.g('esf', q[0], p[1] - 3, q[2], 14 + k * 3, alto + 10 - k * 2, 14, cor, rng.uniform(0, 360), 0, tex)
        m.g('esf', p[0], p[1] + alto - 1, p[2], 2 * w + 18, 12, 12, cor, float(P.yaw[i]), 0, tex)

    def _t_gruta(s, t):
        """GRUTA escura com cristais que brilham (estalactites, luzes coloridas lá dentro)."""
        m, P, rng = s.m, s.P, s.rng
        i0, i1 = t['i0'], t['i1']
        tex = t.get('rocha', 'rocha_vulcanica'); cr = t.get('cor', '5a524c')
        crist = t.get('cristais', ['b04aff', '4fd8ff'])
        teto = 7.2
        for i in range(i0, i1, 3):
            p = P.P[i]; yw = float(P.yaw[i]); w = float(P.W[i])
            m.g('caixa', p[0], p[1] + teto, p[2], 2 * w + 24, 4.5, 7.0, cr, yw, 0, tex)
            if (i - i0) % 9 == 0:
                for ld in (-1, 1):
                    q = s.lado(i, ld * (w + 10))
                    m.g('esf', q[0], p[1] - 2, q[2], 20, 20, 16, cr, rng.uniform(0, 360), 0, tex)
                m.g('esf', p[0], p[1] + teto + 2, p[2], 2 * w + 14, 9, 14, cr, yw, 0, tex)
            for _ in range(3):                                    # estalactites (por cima da estrada nunca abaixo de 5 m)
                lat = rng.uniform(-w - 6, w + 6)
                comp = rng.uniform(0.6, 2.1) if abs(lat) < w + 1.8 else rng.uniform(1.5, 4.0)
                q = P.ponto(i + rng.randrange(3), lat, teto)
                r_ = rng.uniform(0.4, 1.0)
                m.g('cone', q[0], q[1], q[2], r_, -comp, r_, cr, 0, 0, tex)
        for i in range(i0 + 2, i1 - 2, 2):                        # cristais nas paredes e no teto
            for ld in (-1, 1):
                if rng.random() < 0.3: continue
                cor = rng.choice(crist)
                q = s.lado(i, ld * (P.W[i] + rng.uniform(3.4, 6.5))); y = m.chao(q[0], q[2])
                for _ in range(rng.randrange(2, 5)):
                    h = rng.uniform(1.2, 4.5); r_ = rng.uniform(0.35, 0.95)
                    m.g('cone', q[0] + rng.uniform(-1, 1), y - 0.4, q[2] + rng.uniform(-1, 1), r_, h, r_, cor, rng.uniform(0, 360), BRILHA)
            if (i - i0) % 6 == 0:
                q = P.ponto(i, rng.uniform(-P.W[i] - 3, P.W[i] + 3), teto)
                m.g('cone', q[0], q[1], q[2], 0.6, -1.6, 0.6, rng.choice(crist), 0, BRILHA)
        for k, i in enumerate(range(i0 + 10, i1 - 5, 22)):           # luz colorida (poucas: as luzes custam)
            m.add('g_luz', P.ponto(i, 0, 5.4), 0, (24, 2.6, 1), hexi(crist[k % len(crist)]))
        s._boca(i0, cr, tex, teto, float(P.W[i0])); s._boca(i1, cr, tex, teto, float(P.W[i1]))
        s.rasto(i0 + 6, i1 - 6, 4, 1.1, 0.0)

    def _t_tunel(s, t):
        """TÚNEL de betão com faixas de luz no teto (como os túneis das cidades)."""
        m, P, rng = s.m, s.P, s.rng
        i0, i1 = t['i0'], t['i1']
        luz = t.get('luz', 'fff2c0'); tex = t.get('tex', 'betao'); cor = t.get('cor', '9a948a')
        teto = 7.6
        for i in range(i0, i1, 3):
            p = P.P[i]; yw = float(P.yaw[i]); w = float(P.W[i])
            m.g('caixa', p[0], p[1] + teto, p[2], 2 * w + 10, 1.8, 6.6, cor, yw, 0, tex)
            for ld in (-1, 1):
                q = s.lado(i, ld * (w + 3.4))
                m.g('caixa', q[0], p[1] - 1.5, q[2], 2.4, teto + 1.6, 7.6, cor, yw, COLIDE, tex)
                q = s.lado(i, ld * (w + 2.15))
                m.g('caixa', q[0], p[1] - 0.2, q[2], 0.2, 1.0, 6.6, t.get('faixa', 'ffd23f'), yw, BRILHA)   # faixa refletora
            if (i - i0) % 6 == 0:
                for lat in (-w * 0.45, w * 0.45):
                    q = P.ponto(i, lat, teto - 0.12)
                    m.g('caixa', q[0], q[1], q[2], 0.5, 0.12, 3.6, luz, yw, BRILHA)
        for i in range(i0 + 12, i1 - 5, 30):
            m.add('g_luz', P.ponto(i, 0, 6.0), 0, (22, 2.0, 1), hexi(luz))
        for i in (i0, i1):                                         # fachada por cima da boca
            p = P.P[i]; w = float(P.W[i])
            m.g('caixa', p[0], p[1] + teto, p[2], 2 * w + 34, 12, 3.0, cor, float(P.yaw[i]), 0, tex)
            m.g('caixa', p[0], p[1] + teto + 0.5, p[2], 2 * w + 2, 1.2, 3.3, t.get('faixa', 'ffd23f'), float(P.yaw[i]), BRILHA)
        s.rasto(i0 + 6, i1 - 6, 5, 1.1, 1.0)

    def _t_vau(s, t):
        """VAU: um rio atravessa por baixo da estrada (que passa num aterro), com pedras, caniços e uma cascata."""
        m, P, rng = s.m, s.P, s.rng
        ic, vmin, vmax, comp, yb = t['ic'], t['vmin'], t['vmax'], t['comp'], t['yb']
        p = P.P[ic]; yr = float(p[1])
        cx = (vmin + vmax) / 2; L_ = vmax - vmin + 30
        c = p + P.D[ic] * cx
        # v0.9p: a água fica ABAIXO da estrada (o tester preferiu sem água por cima do asfalto): a estrada passa num aterro
        m.add('mar', (c[0], yr - 0.9, c[2]), float(P.yaw[ic]), (L_, 1, comp + 6))
        for k in range(40):
            v = rng.uniform(vmin, vmax)
            if abs(v) < P.W[ic] + 4: continue
            q = p + P.F[ic] * rng.uniform(-comp / 2 - 6, comp / 2 + 6) + P.D[ic] * v
            m.g('esf', q[0], yb + rng.uniform(0, 1.5), q[2], rng.uniform(1.5, 4), rng.uniform(1.2, 3), rng.uniform(1.5, 4), t.get('pedra', '7a746c'), rng.uniform(0, 360), 0, 'granito')
        # cascata a montante (o lado com mais espaço): parede de rocha e água a cair
        ld = 1 if vmax > -vmin else -1
        v = (vmax if ld > 0 else vmin) - 6
        q = p + P.D[ic] * v
        hq = min(28.0, max(10.0, m.chao(q[0], q[2]) - yr + 10))
        m.g('caixa', q[0] + P.D[ic][0] * ld * 6, yr - 3, q[2] + P.D[ic][2] * ld * 6, 10, hq + 6, comp + 26, t.get('pedra', '7a746c'), float(P.yaw[ic]), 0, 'granito')
        m.g('caixa', q[0], yr - 0.5, q[2], 1.2, hq + 2, comp * 0.7, 'cfeeff', float(P.yaw[ic]), BRILHA, 'agua')
        for k in range(10):
            m.g('esf', q[0] + P.F[ic][0] * rng.uniform(-comp * 0.4, comp * 0.4) - P.D[ic][0] * ld * rng.uniform(0, 4), yr - 1.0,
                q[2] + P.F[ic][2] * rng.uniform(-comp * 0.4, comp * 0.4) - P.D[ic][2] * ld * rng.uniform(0, 4), 2.2, 1.6, 2.2, 'ffffff', 0, BRILHA)
        for k in range(30):                                        # caniços nas margens
            u = rng.choice((-1, 1)) * rng.uniform(comp / 2, comp / 2 + 8)
            q = p + P.F[ic] * u + P.D[ic] * rng.uniform(vmin, vmax)
            if abs(np.dot((q - p), P.D[ic])) < P.W[ic] + 3: continue
            m.g('cil', q[0], m.chao(q[0], q[2]) - 0.2, q[2], 0.15, rng.uniform(1.2, 2.4), 0.15, t.get('canico', '6a9a3a'))
        s.rasto(t['i0'], t['i1'], 3, 1.2, 0.5)

    def _t_ponte(s, t):
        """PONTE por cima de uma ravina (madeira, cordas, ferro ou pedra, conforme o mapa)."""
        m, P, rng = s.m, s.P, s.rng
        i0, i1 = t['i0'], t['i1']; est = t.get('estilo', 'madeira')
        cor = dict(madeira='8a5a34', corda='7a5030', ferro='4a4744', pedra='b8a890')[est]
        tex = dict(madeira='madeira', corda='tabuas', ferro=None, pedra='granito')[est]
        fl = METAL if est == 'ferro' else 0
        for i in range(i0, i1, 2):
            p = P.P[i]; yw = float(P.yaw[i]); w = float(P.W[i])
            for ld in (-1, 1):
                q = s.lado(i, ld * (w + 2.0))
                if est == 'pedra':
                    m.g('caixa', q[0], p[1] - 0.4, q[2], 1.0, 1.7, 4.2, cor, yw, COLIDE, tex)
                    continue
                if (i - i0) % 4 == 0:
                    alt = 6.5 if est == 'ferro' else (3.2 if est == 'corda' else 1.9)
                    m.g('caixa' if est != 'corda' else 'cil', q[0], p[1] - 0.4, q[2], 0.45, alt + 0.4, 0.45, cor, yw, fl, tex)
                m.g('caixa', q[0], p[1] + 1.25, q[2], 0.22, 0.22, 4.2, cor, yw, fl, tex)
                if est == 'ferro':
                    m.g('caixa', q[0], p[1] + 6.1, q[2], 0.5, 0.5, 4.2, cor, yw, fl)
                    m.g('caixa', q[0], p[1] + 3.6, q[2], 0.18, 0.18, 4.4, cor, yw + 50 * ld, fl)
                if est == 'corda':
                    sag = 2.9 - 1.6 * math.sin(math.pi * (i - i0) / max(1, i1 - i0))
                    m.g('caixa', q[0], p[1] + sag, q[2], 0.12, 0.12, 4.2, 'd8c090', yw)
            if est == 'ferro' and (i - i0) % 8 == 0:                 # vigas por cima da estrada
                m.g('caixa', p[0], p[1] + 6.4, p[2], 2 * w + 4.6, 0.6, 0.6, cor, yw, fl)
        # arco de pedra por baixo (pedra) ou cavaletes (madeira)
        if est in ('pedra', 'madeira'):
            for i in range(i0 + 8, i1 - 6, 14):
                p = P.P[i]
                m.g('caixa', p[0], t['yb'] - 2, p[2], 2 * P.W[i] + 2, p[1] - t['yb'] + 1.4, 3.0, cor, float(P.yaw[i]), 0, tex)
        if t.get('agua', True):
            ic = t['ic']; c = P.P[ic] + P.D[ic] * (t['vmin'] + t['vmax']) / 2
            m.add('mar', (c[0], t['yb'] + 2.0, c[2]), float(P.yaw[ic]), (t['vmax'] - t['vmin'] + 30, 1, t['comp'] * 0.6))
        s.rasto(i0 + 4, i1 - 4, 4, 1.1, 2.0)

    def _t_floresta(s, t):
        """FLORESTA de troncos altos encostados à estrada, com copas lá em cima e fetos no chão."""
        m, P, rng = s.m, s.P, s.rng
        i0, i1 = t['i0'], t['i1']
        tronco = t.get('tronco', '5a3a24'); copas = t.get('copas', ['2f6a2a', '3a7a30', '24562a'])
        for i in range(i0, i1, 2):
            if s.em_troco(i, ESPACO, 15): continue
            for ld in (-1, 1):
                for k in range(2):
                    if rng.random() < 0.35: continue
                    dist = P.W[i] + 3.5 + rng.random() ** 1.6 * 45
                    q = s.lado(i + rng.randrange(2), ld * dist)
                    h = rng.uniform(20, 34); r_ = rng.uniform(0.9, 1.8)
                    if s.g('cil', q[0], q[2], r_, h, r_, tronco, 0, COLIDE if dist < P.W[i] + 14 else 0, None, folga=2.6, dy=-0.5):
                        y = m.chao(q[0], q[2])
                        m.g('esf', q[0], y + h - 3, q[2], r_ * 8, rng.uniform(5, 8), r_ * 8, rng.choice(copas), rng.uniform(0, 360))
                if rng.random() < 0.5:
                    q = s.lado(i, ld * (P.W[i] + rng.uniform(2.4, 7)))
                    s.g('esf', q[0], q[2], 2.6, 1.1, 2.6, rng.choice(copas), 0, 0, None, folga=1.6, dy=-0.3)

    def _t_ruela(s, t):
        """RUELA estreita: estendais de roupa e arcos por cima da estrada, vasos de flores."""
        m, P, rng = s.m, s.P, s.rng
        i0, i1 = t['i0'], t['i1']
        cores = t.get('roupa', ['e63946', 'ffd23f', '2f6bea', 'f4f4f4', 'ff9f1c', '7cc44a'])
        for i in range(i0 + 4, i1 - 4, 9):
            p = P.P[i]; yw = float(P.yaw[i]); w = float(P.W[i])
            h = rng.uniform(6.0, 7.5)
            if t.get('arcos') and (i - i0) % 36 == 4:
                m.g('caixa', p[0], p[1] + 8.0, p[2], 2 * w + 10, 3.5, 4, t.get('cor_arco', 'e8dcc8'), yw, 0, t.get('tex_arco', 'fachada'))
                continue
            m.g('caixa', p[0], p[1] + h, p[2], 2 * w + 8, 0.06, 0.06, '303030', yw, 0)   # fio
            for k in range(rng.randrange(4, 8)):
                q = P.ponto(i, rng.uniform(-w, w), h - 0.6)
                m.g('caixa', q[0], q[1], q[2], rng.uniform(0.6, 1.3), rng.uniform(0.7, 1.1), 0.05, rng.choice(cores), yw)
        for i in range(i0, i1, 5):
            for ld in (-1, 1):
                if rng.random() < 0.5: continue
                q = s.lado(i, ld * (P.W[i] + 2.4))
                if s.g('cil', q[0], q[2], 0.5, 0.6, 0.5, 'b5562e', 0, 0, None, folga=1.6):
                    m.g('esf', q[0], s.ultimo_topo - 0.1, q[2], 0.9, 0.7, 0.9, rng.choice(['e63946', 'ff5fa2', 'ffd23f', 'ffffff']))

    def _t_fenda(s, t):
        """FENDA: desfiladeiro estreito com paredes altas e rochedos entalados lá em cima."""
        m, P, rng = s.m, s.P, s.rng
        i0, i1 = t['i0'], t['i1']
        cor = t.get('cor', 'c96a3e'); tex = t.get('rocha', 'rocha_vermelha')
        for i in range(i0 + 6, i1 - 6, 16):
            p = P.P[i]; w = float(P.W[i])
            m.g('esf', p[0], p[1] + rng.uniform(15, 22), p[2], 2 * w + 16, rng.uniform(5, 8), rng.uniform(6, 10), cor, float(P.yaw[i]), 0, tex)
        for i in range(i0, i1, 3):
            for ld in (-1, 1):
                if rng.random() < 0.5: continue
                q = s.lado(i, ld * (P.W[i] + rng.uniform(2.5, 4)))
                s.g('esf', q[0], q[2], rng.uniform(1.5, 3.2), rng.uniform(1, 2.4), rng.uniform(1.5, 3.2), cor, rng.uniform(0, 360), 0, tex, folga=1.6, dy=-0.4)

    def _t_vale(s, t):
        pass                                                       # vale aberto: só fica mais largo (o mapa põe o cenário)

    # ---------------------------------------------------------------- ajudas
    def lado(s, i, dist):
        # v0.9q: com a estrada inclinada, a altura muda de lado para lado (antes ficavam a voar ou enterradas)
        q = s.P.P[i] + s.P.D[i] * dist
        return q + np.array([0.0, min(abs(dist), s.P.W[i] + 2.0) * math.copysign(1, dist) * math.tan(math.radians(s.P.incl[i])), 0.0])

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
            if abs(P.curva[i]) > 0.5 or any(abs(i - j) < 40 for j in s.saltos) or s.em_troco(i, tuple(LARG), 4): continue
            for ld in (-1, 1):
                q = s.lado(i, ld * (P.W[i] + 1.4))
                if s.no_atalho(q[0], q[2], 6): continue
                y = s.m.chao(q[0], q[2])
                s.m.g('cil', q[0], y, q[2], 0.22, 0.6, 0.22, cores[0])
                s.m.g('cil', q[0], y + 0.6, q[2], 0.22, 0.35, 0.22, cores[1])
        n = 0
        for i in range(160, fim - 60, 170):
            if abs(P.curva[i]) > 0.3 or any(abs(i - j) < 50 for j in s.saltos) or s.em_troco(i, tuple(LARG), 20): continue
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
                    pos = s.lado(qq, lat)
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
                    pos = s.lado(q, col * w_ * 0.55 + rng.uniform(-1.5, 1.5))
                    m.objs.append(dict(t='tnt', p=[round(float(v), 3) for v in pos], r=round(float(P.yaw[q]), 2), s=[1, 4, 0], c=0))
                buraco = -buraco if buraco else rng.choice((-1, 1))
        def comboio(i_):
            m.objs.append(dict(t='comboio', p=[round(float(v), 3) for v in P.P[i_]], r=round(float(P.yaw[i_]), 2), s=[round(float(P.W[i_]), 2), 7.0, rng.random()], c=e['comboio']))
        k = 0; i = 70
        while i < fim - 60:
            if abs(P.curva[i]) > 0.6 or abs(P.incl[i]) > 2.5 or abs(P.incl[min(i + 30, P.N - 1)]) > 2.5 or any(-40 < i - j < 30 for j in s.saltos) or any(a[0] - 20 < i < a[2] + 10 for a in s.atalhos) or s.em_troco(i, folga=30) or s.em_troco(i + 30, folga=10): i += 5; continue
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
        a0, a1 = s.n_trocos
        fica = ('arco', 'mar', 'mar_verde', 'moeda', 'bola_gigante', 'poste', 'bomba', 'esmagador', 'tnt', 'comboio', 'chevron', 'g_luz')
        novos, tirados = [], 0
        for k, o in enumerate(s.m.objs):
            if a0 <= k < a1 or o['t'] in fica or o['t'].startswith('malha:arco'): novos.append(o); continue
            dd, i = s.P.arvore.query([o['p'][0], o['p'][2]])
            t = s.em_troco(i, ESPACO, 8)
            if t is not None and dd < s.P.W[i] + (45 if t['tipo'] in ('ponte', 'vau') else 28): tirados += 1; continue
            novos.append(o)
        s.m.objs = novos
        if tirados: print('  cenário tirado de dentro dos troços:', tirados)
        # tira o cenário que ficou no caminho dos atalhos (o voo passa por ali)
        if s.atalhos:
            fica = ('arco', 'atalho', 'atalho_pt', 'mar', 'mar_verde', 'moeda', 'bola_gigante', 'poste', 'bomba', 'esmagador', 'tnt', 'comboio', 'chevron')
            antes = len(s.m.objs)
            s.m.objs = [o for o in s.m.objs if o['t'] in fica or not s.no_atalho(o['p'][0], o['p'][2], 11)]
            print('  tirados do caminho dos atalhos:', antes - len(s.m.objs))
        s.m.gravar()
        print('  %s: %.0f m de descida, desnível %.0f m, %d objetos' % (s.m.nome, s.fim * 2, s.P.P[0, 1] - s.P.P[s.fim, 1], len(s.m.objs)))
