# Gerador de mapas ITM Kart (pista com relevo + terreno + objetos) -> Assets/ITM_Jogo/Editor/Mapas/<nome>.json (+ .bytes)
# O construtor do Unity (ITMConstrutorMapa.cs) lê estes ficheiros: menu ITM > Jogo > 2. Criar mapas.
import json, math, os, random, uuid, re
import numpy as np
from scipy.spatial import cKDTree

RAIZ = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
PASTA = os.path.join(RAIZ, 'Assets/ITM_Jogo/Editor/Mapas')
LANCIL, PONTE, SEM_MURO_E, SEM_MURO_D, TUNEL, SEM_PILAR = 1, 2, 4, 8, 16, 32
BRILHA, COLIDE, METAL, RODA_Y, RODA_Z = 1 << 24, 1 << 25, 1 << 26, 1 << 27, 1 << 28

def hexi(h): return int(h.lstrip('#'), 16)

# ------------------------------------------------------------------ traçado
def catmull(pts, n_por_seg=40):
    """Catmull-Rom centrípeto fechado em 4D (x, y, z, w)."""
    P = np.array(pts, float); n = len(P); out = []
    for i in range(n):
        p0, p1, p2, p3 = P[(i - 1) % n], P[i], P[(i + 1) % n], P[(i + 2) % n]
        def tj(ti, a, b): return ti + max(1e-4, np.linalg.norm((b - a)[[0, 2]]) ** 0.5)
        t0 = 0; t1 = tj(t0, p0, p1); t2 = tj(t1, p1, p2); t3 = tj(t2, p2, p3)
        for t in np.linspace(t1, t2, n_por_seg, endpoint=False):
            a1 = (t1 - t) / (t1 - t0) * p0 + (t - t0) / (t1 - t0) * p1
            a2 = (t2 - t) / (t2 - t1) * p1 + (t - t1) / (t2 - t1) * p2
            a3 = (t3 - t) / (t3 - t2) * p2 + (t - t2) / (t3 - t2) * p3
            b1 = (t2 - t) / (t2 - t0) * a1 + (t - t0) / (t2 - t0) * a2
            b2 = (t3 - t) / (t3 - t1) * a2 + (t - t1) / (t3 - t1) * a3
            out.append((t2 - t) / (t2 - t1) * b1 + (t - t1) / (t2 - t1) * b2)
    return np.array(out)

def reamostrar(Q, passo=2.0):
    seg = np.linalg.norm(np.diff(np.vstack([Q, Q[:1]])[:, [0, 2]], axis=0), axis=1)
    s = np.concatenate([[0], np.cumsum(seg)]); L = s[-1]
    n = int(L / passo)
    alvo = np.linspace(0, L, n, endpoint=False)
    QQ = np.vstack([Q, Q[:1]])
    return np.stack([np.interp(alvo, s, QQ[:, k]) for k in range(4)], axis=1), L

def suavizar_circular(v, janela):
    if janela <= 1: return v
    k = np.ones(janela) / janela
    vv = np.concatenate([v[-janela:], v, v[:janela]])
    return np.convolve(vv, k, mode='same')[janela:-janela]

class Pista:
    def __init__(s, pts, passo=2.0, suave_y=25):
        Q = catmull(pts)
        A, s.L = reamostrar(Q, passo)
        A[:, 1] = suavizar_circular(suavizar_circular(A[:, 1], suave_y), suave_y)
        A[:, 3] = suavizar_circular(A[:, 3], 15)
        s.P = A[:, :3]; s.W = A[:, 3]; s.N = len(A)
        d = np.roll(s.P, -2, 0) - np.roll(s.P, 2, 0)
        d[:, 1] = 0
        s.F = d / np.linalg.norm(d, axis=1)[:, None]            # frente (horizontal)
        s.D = np.stack([s.F[:, 2], np.zeros(s.N), -s.F[:, 0]], 1)  # direita
        s.yaw = np.degrees(np.arctan2(s.F[:, 0], s.F[:, 2]))
        # curvatura (graus por metro)
        dy = (np.roll(s.yaw, -3) - np.roll(s.yaw, 3) + 180) % 360 - 180
        s.curva = dy / (6 * passo)
        s.flags = np.zeros(s.N, int)
        s.arvore = cKDTree(s.P[:, [0, 2]])
        s.incl = np.zeros(s.N)   # v0.9q: inclinação lateral da estrada (graus; + = lado direito mais alto) — curvas inclinadas

    def info(s):
        dist = np.linalg.norm(np.diff(np.vstack([s.P, s.P[:1]]), axis=0), axis=1)
        dyv = np.diff(np.concatenate([s.P[:, 1], s.P[:1, 1]]))
        raio_min = 1 / max(1e-6, np.max(np.abs(np.radians(s.curva))))
        return 'comprimento %.0f m · %d amostras · raio mínimo %.1f m · inclinação máx %.0f%% · altura %.1f..%.1f' % (
            dist.sum(), s.N, raio_min, 100 * np.max(np.abs(dyv / dist)), s.P[:, 1].min(), s.P[:, 1].max())

    def auto_cruzamentos(s):
        """Pares de amostras afastadas no traçado mas próximas no plano (cruzamentos)."""
        pares = s.arvore.query_pairs(r=float(np.max(s.W)) * 2 + 4)
        maus = []
        for i, j in pares:
            k = min(abs(i - j), s.N - abs(i - j))
            if k > 25 and abs(s.P[i, 1] - s.P[j, 1]) < 6: maus.append((i, j))
        return maus

    def dist_pista(s, x, z):
        d, i = s.arvore.query(np.stack([np.asarray(x).ravel(), np.asarray(z).ravel()], 1))
        return d.reshape(np.shape(x)), i.reshape(np.shape(x))

    def ponto(s, i, lat=0.0, alto=0.0):
        i %= s.N
        p = s.P[i] + s.D[i] * lat
        return [float(p[0]), float(p[1] + alto + lat * math.tan(math.radians(s.incl[i]))), float(p[2])]

# ------------------------------------------------------------------ mapa
class Mapa:
    def __init__(s, nome, tema, pista, seed=1):
        s.nome, s.tema, s.pista = nome, tema, pista
        s.objs = []
        s.extra = {}
        s.rng = random.Random(seed)
        s.ocupado = []          # (x, z, raio) para não pôr objetos uns em cima dos outros
        s.ter = None

    # ---- objetos
    def add(s, t, p, r=0.0, sz=(1, 1, 1), c=0):
        s.objs.append(dict(t=t, p=[round(float(v), 3) for v in p], r=round(float(r), 2), s=[round(float(v), 3) for v in sz], c=int(c)))

    def g(s, forma, x, y, z, sx, sy, sz, cor, r=0.0, flags=0, tex=None):
        c = (hexi(cor) if isinstance(cor, str) else cor) | flags
        s.add('g_' + forma + (':' + tex if tex else ''), (x, y, z), r, (sx, sy, sz), c)

    def chao(s, x, z):
        if s.ter is None: return 0.0
        return s.ter.altura(x, z)

    def livre(s, x, z, raio, folga=4.0):
        d, i = s.pista.dist_pista(x, z)
        if d < s.pista.W[i] + raio + folga: return False
        for (ox, oz, orr) in s.ocupado:
            if (ox - x) ** 2 + (oz - z) ** 2 < (orr + raio) ** 2: return False
        return True

    def ocupar(s, x, z, raio): s.ocupado.append((x, z, raio))

    def espalhar(s, n, raio, area, fn, folga=4.0, tentativas=40, longe=None):
        """Põe n objetos (fn(x, z, y)) em sítios livres dentro de area = (x0, z0, x1, z1)."""
        feitos = 0
        for _ in range(n * tentativas):
            if feitos >= n: break
            x = s.rng.uniform(area[0], area[2]); z = s.rng.uniform(area[1], area[3])
            if longe is not None:
                d, i = s.pista.dist_pista(x, z)
                if d > s.pista.W[i] + longe: continue
            if not s.livre(x, z, raio, folga): continue
            s.ocupar(x, z, raio)
            fn(x, z, s.chao(x, z))
            feitos += 1
        return feitos

    # ---- peças de corrida comuns
    def corrida(s, rampas=(), moedas=(0.06, 0.2, 0.36, 0.52, 0.68, 0.84), caixas=(0.13, 0.45, 0.76), chevrons=True,
                candeeiros=0, arco=True, dirigivel=True, alt_dirigivel=60):
        P = s.pista; N = P.N
        for f, lat in zip(moedas, (0, -2.5, 2.5, 0, -2.5, 2.5, 0, 2.5)):
            for k in range(6):
                i = int(N * f) + k * 2
                lw = max(-P.W[i % N] + 1.5, min(P.W[i % N] - 1.5, lat))
                s.add('moeda', P.ponto(i, lw, 1.1), P.yaw[i % N])
        for f in caixas:
            i = int(N * f)
            w = P.W[i]
            for lat in np.linspace(-w * 0.65, w * 0.65, 4):
                s.add('caixa', P.ponto(i, lat, 1.3), P.yaw[i])
        for f, larg in rampas:
            i = int(N * f)
            p = P.ponto(i, 0, -0.02)
            s.add('rampa', p, P.yaw[i], (larg, 1.1, 6.5))
        if arco: s.add('arco', P.ponto(0), P.yaw[0])
        if dirigivel:
            c = P.P.mean(0)
            s.add('dirigivel', (c[0], P.P[:, 1].max() + alt_dirigivel, c[2]))
        if chevrons:
            ultimo = -99
            for i in range(N):
                if abs(P.curva[i]) > 1.6 and i - ultimo > 6:
                    ultimo = i
                    lado = -1 if P.curva[i] > 0 else 1   # lado de fora da curva
                    d = P.W[i] + 3.2
                    q = P.ponto(i, lado * d)
                    q[1] = s.chao(q[0], q[2]) if s.ter else P.P[i, 1]
                    # painel virado para a pista; a seta aponta no sentido da curva
                    yaw = P.yaw[i] + (90 if lado > 0 else -90)
                    s.add('chevron', q, yaw, (1 if P.curva[i] > 0 else -1, 1, 1))
                    s.ocupar(q[0], q[2], 2.5)
            for i in range(N):
                if abs(P.curva[i]) > 1.0: P.flags[i] |= LANCIL
        if candeeiros:
            for i in range(0, N, candeeiros):
                lado = 1 if (i // candeeiros) % 2 == 0 else -1
                q = P.ponto(i, lado * (P.W[i] + 2.4))
                if not s.livre(q[0], q[2], 0.5, folga=-P.W[i] - 0.5): continue
                q[1] = s.chao(q[0], q[2]) if s.ter else P.P[i, 1]
                s.add('candeeiro', q, P.yaw[i] + (90 if lado < 0 else -90))
                s.ocupar(q[0], q[2], 1.5)

    # ---- saída
    def gravar(s):
        P = s.pista; N = P.N
        # grelha: o jogador e 4 bots atrás da linha (a partida é a amostra 0)
        lugares = [(-13, -2.6), (-7, -2.6), (-7, 2.6), (-13, 2.6), (-19, 0)]
        grelha = []
        for atras, lat in lugares:
            i = int(round(atras / 2.0)) % N
            q = P.ponto(i, lat)
            grelha += [round(q[0], 3), round(q[1], 3), round(q[2], 3), round(float(P.yaw[i]), 3)]
        am = []
        for i in range(N):
            am += [round(float(P.P[i, 0]), 3), round(float(P.P[i, 1]), 3), round(float(P.P[i, 2]), 3), round(float(P.W[i]), 3)]
        ia = list(range(3, N, 12))
        voltas = [int(N * f) for f in (0.25, 0.5, 0.75)]
        fim = getattr(s, 'fim', -1)
        if fim > 0: voltas = [int(fim * f) for f in (0.3, 0.6, 0.9)]     # ponto A -> B: os controlos ficam antes da meta
        d = dict(nome=s.nome, tema=s.tema, amostras=am, flags=[int(f) for f in P.flags], ia=ia, voltas=voltas, grelha=grelha, fim=int(fim),
                 objs=s.objs, extra=json.dumps(s.extra, ensure_ascii=False),
                 inclina=[round(float(v), 1) for v in P.incl] if np.any(P.incl != 0) else [],
                 terreno=s.ter.json() if s.ter else dict(x0=0, z0=0, tam=0, res=0, hmin=0, hmax=0))
        caminho = os.path.join(PASTA, s.nome + '.json')
        json.dump(d, open(caminho, 'w'), ensure_ascii=False)
        meta(caminho, 'TextScriptImporter')
        if s.ter: s.ter.gravar(s.nome)
        print(s.nome, '·', P.info(), '·', len(s.objs), 'objetos')
        return caminho

def meta(caminho, importer):
    m = caminho + '.meta'
    if os.path.exists(m): return
    open(m, 'w').write('fileFormatVersion: 2\nguid: %s\n%s:\n  externalObjects: {}\n  userData: \n  assetBundleName: \n  assetBundleVariant: \n' % (uuid.uuid4().hex, importer))

# ------------------------------------------------------------------ terreno
class Terreno:
    def __init__(s, mapa, base_fn, margem=120, res=257, faixa=4.0, rampa=28.0, folga_baixo=0.35, camadas_fn=None, sem_aterro=()):
        P = mapa.pista
        mn = P.P[:, [0, 2]].min(0) - margem; mx = P.P[:, [0, 2]].max(0) + margem
        tam = float(max(mx - mn)); c = (mn + mx) / 2
        s.x0, s.z0, s.tam, s.res = float(c[0] - tam / 2), float(c[1] - tam / 2), tam, res
        xs = s.x0 + np.arange(res) * tam / (res - 1); zs = s.z0 + np.arange(res) * tam / (res - 1)
        X, Z = np.meshgrid(xs, zs)                 # [z, x]
        s.X, s.Z = X, Z
        base = base_fn(X, Z)
        d, idx = P.dist_pista(X, Z)
        w = P.W[idx]
        alvo = P.P[idx, 1] - folga_baixo
        # perto de duas partes diferentes da pista (cruzamento): fica com a mais baixa
        pts = np.stack([X.ravel(), Z.ravel()], 1)
        perto = np.where(d.ravel() < w.ravel() + faixa)[0]
        viz = P.arvore.query_ball_point(pts[perto], r=float(P.W.max()) + faixa)
        alvo_r = alvo.ravel().copy()
        for k, l in zip(perto, viz):
            l = [j for j in l if np.hypot(*(pts[k] - P.P[j, [0, 2]])) < P.W[j] + faixa]
            if len(l) > 1:
                sep = max(min(abs(a - b), P.N - abs(a - b)) for a in l for b in l)
                if sep > 25: alvo_r[k] = min(P.P[j, 1] for j in l) - folga_baixo
        alvo = alvo_r.reshape(X.shape)
        # v0.9q curvas INCLINADAS: o chão acompanha a inclinação da estrada (o lado de fora da curva sobe)
        if np.any(P.incl != 0):
            lat = (X - P.P[idx, 0]) * P.D[idx, 0] + (Z - P.P[idx, 2]) * P.D[idx, 2]
            lat = np.clip(lat, -(w + faixa), w + faixa)
            alvo = alvo + lat * np.tan(np.radians(P.incl[idx]))
        # troços em ponte (sem aterro): o terreno fica como está por baixo
        if sem_aterro:
            livre = np.zeros(P.N, bool)
            for f0, f1 in sem_aterro:
                i0, i1 = int(f0 * P.N), int(f1 * P.N)
                livre[np.arange(i0, i1) % P.N] = True
            fora = livre[idx]
            alvo = np.where(fora, np.minimum(base, alvo), alvo)
        t = np.clip((d - w - faixa) / rampa, 0, 1)
        t = t * t * (3 - 2 * t)
        H = alvo * (1 - t) + base * t
        s.H = H
        s.d, s.w = d, w
        s.hmin = float(np.floor(H.min() - 2)); s.hmax = float(np.ceil(H.max() + 2))
        s.camadas = camadas_fn(s) if camadas_fn else s.camadas_padrao()
        mapa.ter = s
        # pontes: onde a estrada fica muito acima do terreno
        for i in range(P.N):
            if P.P[i, 1] - s.altura(P.P[i, 0], P.P[i, 2]) > 2.5: P.flags[i] |= PONTE

    def camadas_padrao(s):
        C = np.zeros(s.H.shape + (4,))
        k = s.d - s.w
        C[..., 2] = np.clip(1 - (k - 1.5) / 3, 0, 1)
        C[..., 1] = np.clip(1 - np.abs(k - 6) / 6, 0, 1) * 0.8
        C[..., 0] = np.clip((k - 4) / 10, 0, 1)
        return C

    def altura(s, x, z):
        fx = (x - s.x0) / s.tam * (s.res - 1); fz = (z - s.z0) / s.tam * (s.res - 1)
        ix = int(np.clip(np.floor(fx), 0, s.res - 2)); iz = int(np.clip(np.floor(fz), 0, s.res - 2))
        tx = float(np.clip(fx - ix, 0, 1)); tz = float(np.clip(fz - iz, 0, 1))
        H = s.H
        return float((H[iz, ix] * (1 - tx) + H[iz, ix + 1] * tx) * (1 - tz) + (H[iz + 1, ix] * (1 - tx) + H[iz + 1, ix + 1] * tx) * tz)

    def json(s):
        return dict(x0=round(s.x0, 3), z0=round(s.z0, 3), tam=round(s.tam, 3), res=s.res, hmin=s.hmin, hmax=s.hmax)

    def gravar(s, nome):
        h = np.clip((s.H - s.hmin) / (s.hmax - s.hmin), 0, 1)
        a = (h * 65535).round().astype('<u2')
        f = os.path.join(PASTA, nome + '_altura.bytes'); a.tofile(f); meta(f, 'DefaultImporter')
        C = s.camadas
        soma = C.sum(-1, keepdims=True); soma[soma < 1e-6] = 1
        C = np.clip(C / soma * 255, 0, 255).round().astype(np.uint8)
        f = os.path.join(PASTA, nome + '_camadas.bytes'); C.tofile(f); meta(f, 'DefaultImporter')

# ------------------------------------------------------------------ ajudas para os traçados
def laco(rng, n=14, R=150, aspeto=1.0, rot=0.0, amps=((2, 0.18), (3, 0.12), (5, 0.07)), y_amp=(10, 6), y_base=0.0,
         w=(6.5, 8.5), centro=(0, 0)):
    """Laço fechado em forma de estrela (nunca se cruza): raio variável + relevo + largura."""
    fases = [rng.uniform(0, 6.28) for _ in amps]
    fy = [rng.uniform(0, 6.28) for _ in range(3)]
    pts = []
    for k in range(n):
        th = 2 * math.pi * k / n
        r = R * (1 + sum(a * math.cos(m * th + f) for (m, a), f in zip(amps, fases)))
        x, z = r * math.cos(th) * aspeto, r * math.sin(th)
        c, s_ = math.cos(rot), math.sin(rot)
        x, z = x * c - z * s_ + centro[0], x * s_ + z * c + centro[1]
        y = y_base + y_amp[0] * math.sin(th + fy[0]) + y_amp[1] * math.sin(2 * th + fy[1])
        ww = w[0] + (w[1] - w[0]) * (0.5 + 0.5 * math.sin(3 * th + fy[2]))
        pts.append((x, y, z, ww))
    return pts

def ruido2(X, Z, escala, seed=0, oitavas=4):
    """Ruído suave (soma de senos com fases ao calhas) — rápido e sem dependências."""
    r = np.random.default_rng(seed)
    v = np.zeros_like(X)
    amp, f = 1.0, 1.0 / escala
    for _ in range(oitavas):
        for _ in range(3):
            a = r.uniform(0, 6.28); ph = r.uniform(0, 6.28)
            v += amp * np.sin((X * math.cos(a) + Z * math.sin(a)) * f * 6.28 + ph)
        amp *= 0.5; f *= 2.1
    return v / 3
