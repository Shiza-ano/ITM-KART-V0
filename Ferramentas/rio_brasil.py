# v0.9u RIO MAIS BRASILEIRO: por cima dos JSON do Rio (3 voltas, ITM_Favela) e do Rio A-B (ITM_RioAB) põe
#   · bandeirinhas verde-amarelas (festa de rua da Copa) penduradas por cima da estrada
#   · pipas (papagaios) coloridas no céu por cima do morro
#   · bandeiras do Brasil nas lajes e murais grafitados (RIO, SAMBA, GOOOL) virados para a estrada
#   · botecos com mesas e cadeiras de plástico amarelas e guarda-sol, banca de açaí, ponto de moto-táxi com motas
#   · um campinho de terra com balizas no meio das casas (só no Rio de 3 voltas)
# Também faz as texturas dos murais e das placas. Pode correr-se outra vez: tira primeiro o que pôs (marca br=1)
# (as casas que tirou para o campinho, botecos e murais não voltam — para recomeçar do zero, repõe o JSON do git).
# Uso: python3 Ferramentas/rio_brasil.py
import json, math, os, random, uuid
import numpy as np
from PIL import Image, ImageDraw, ImageFont

AQUI = os.path.dirname(os.path.abspath(__file__))
PASTA = os.path.join(AQUI, '..', 'Assets', 'ITM_Jogo', 'Editor', 'Mapas')
TEX = os.path.join(AQUI, '..', 'Assets', 'ITM_Jogo', 'Favela', 'Texturas')
FONTE = os.path.join(AQUI, '..', 'Assets', 'ITM_Jogo', 'Resources', 'ITM_Fonte', 'LilitaOne-Regular.ttf')
BRILHA, COLIDE, METAL = 1 << 24, 1 << 25, 1 << 26
VERDE, AMARELO, AZUL, BRANCO = 0x009c3b, 0xffdf00, 0x002776, 0xffffff


# ------------------------------------------------------------------ texturas
def meta(png):
    m = png + '.meta'
    if os.path.exists(m): return
    base = open(os.path.join(TEX, 'grafite.png.meta')).read().split('\n')
    open(m, 'w').write('\n'.join('guid: ' + uuid.uuid4().hex if l.startswith('guid: ') else l for l in base))


def texto(d, xy, t, tam, cor, contorno=(20, 20, 20), anc='mm', esp=8):
    f = ImageFont.truetype(FONTE, tam)
    d.text(xy, t, font=f, fill=cor, anchor=anc, stroke_width=esp, stroke_fill=contorno)


def texturas():
    W, H = 1024, 512
    # RIO: fundo verde, losango amarelo, círculo azul com a palavra
    im = Image.new('RGB', (W, H), (0, 156, 59)); d = ImageDraw.Draw(im)
    d.polygon([(W // 2, 30), (W - 60, H // 2), (W // 2, H - 30), (60, H // 2)], fill=(255, 223, 0))
    d.ellipse((W // 2 - 190, H // 2 - 190, W // 2 + 190, H // 2 + 190), fill=(0, 39, 118))
    d.arc((W // 2 - 200, H // 2 - 60, W // 2 + 200, H // 2 + 260), 200, 340, fill=(255, 255, 255), width=26)
    texto(d, (W // 2, H // 2 - 10), 'RIO', 190, (255, 255, 255), (0, 20, 70), esp=10)
    for k in range(40):
        x, y = random.Random(k).randrange(W), random.Random(k + 99).randrange(H)
        d.ellipse((x - 3, y - 3, x + 3, y + 3), fill=(255, 255, 255))
    f = os.path.join(TEX, 'mural_rio.png'); im.save(f); meta(f)
    # SAMBA: fundo laranja-rosa às faixas, notas musicais
    im = Image.new('RGB', (W, H), (255, 120, 60)); d = ImageDraw.Draw(im)
    for k in range(9): d.polygon([(k * 140 - 200, H), (k * 140 - 60, H), (k * 140 + 260, 0), (k * 140 + 120, 0)], fill=(240, 60, 130) if k % 2 else (255, 190, 40))
    texto(d, (W // 2, H // 2), 'SAMBA!', 200, (255, 255, 255), (60, 10, 60), esp=12)
    for (x, y) in ((120, 110), (880, 120), (160, 400), (860, 400)):
        d.ellipse((x - 30, y, x + 20, y + 40), fill=(30, 20, 40)); d.rectangle((x + 10, y - 90, x + 20, y + 20), fill=(30, 20, 40))
        d.polygon([(x + 20, y - 90), (x + 70, y - 60), (x + 70, y - 40), (x + 20, y - 70)], fill=(30, 20, 40))
    f = os.path.join(TEX, 'mural_samba.png'); im.save(f); meta(f)
    # GOOOL: céu azul, bola, relva
    im = Image.new('RGB', (W, H), (60, 160, 240)); d = ImageDraw.Draw(im)
    d.rectangle((0, H - 120, W, H), fill=(40, 150, 60))
    for k in range(0, W, 80): d.rectangle((k, H - 120, k + 40, H), fill=(50, 170, 70))
    d.ellipse((W - 330, 60, W - 90, 300), fill=(250, 250, 250), outline=(20, 20, 20), width=8)
    for (cx, cy) in ((W - 210, 180), (W - 280, 120), (W - 140, 120), (W - 260, 250), (W - 160, 250)):
        d.regular_polygon((cx, cy, 30), 5, fill=(20, 20, 20))
    texto(d, (380, 200), 'GOOOOL!', 170, (255, 223, 0), (0, 60, 20), esp=12)
    f = os.path.join(TEX, 'mural_gol.png'); im.save(f); meta(f)
    # placas pequenas (512x256)
    for nome, t, fundo, cor in (('placa_boteco', 'BAR DO ZÉ', (200, 30, 40), (255, 223, 0)), ('placa_acai', 'AÇAÍ', (90, 20, 110), (255, 255, 255)),
                                ('placa_mototaxi', 'MOTO TÁXI', (255, 200, 0), (20, 20, 20))):
        im = Image.new('RGB', (512, 256), fundo); d = ImageDraw.Draw(im)
        d.rectangle((10, 10, 502, 246), outline=(255, 255, 255), width=10)
        texto(d, (256, 128), t, 100 if len(t) < 7 else 80, cor, (20, 10, 10) if cor != (20, 20, 20) else (255, 255, 255), esp=6)
        f = os.path.join(TEX, nome + '.png'); im.save(f); meta(f)


# ------------------------------------------------------------------ mapa
class Mapa:
    def __init__(s, nome):
        s.nome = nome; s.f = os.path.join(PASTA, nome + '.json')
        s.d = json.load(open(s.f))
        s.d['objs'] = [o for o in s.d['objs'] if not o.get('br')]
        A = np.array(s.d['amostras'], float).reshape(-1, 4); s.A = A; s.N = len(A)
        s.P = A[:, :3]; s.W = A[:, 3]
        t = s.d['terreno']; s.t = t
        n = t['res']
        s.H = np.frombuffer(open(os.path.join(PASTA, nome + '_altura.bytes'), 'rb').read(), '<u2').reshape(n, n).astype(float) / 65535 * (t['hmax'] - t['hmin']) + t['hmin']
        from scipy.spatial import cKDTree
        s.arv = cKDTree(s.P[:, [0, 2]])
        s.novos = []
        s.ocup = []
        for o in s.d['objs']:
            tt = o['t'].split(':')[0]
            if tt in ('g_caixa', 'g_cil', 'g_pir', 'g_esf', 'carro', 'g_kr') and o['s'][1] > 1.2:   # as casas podem dar lugar
                r = 0.5 * math.hypot(o['s'][0], o['s'][2]) * (o['s'][0] if tt == 'g_kr' else 1) ** 0
                if 0.8 < r < 60: s.ocup.append((o['p'][0], o['p'][2], r))
        s.ocup = np.array(s.ocup) if s.ocup else np.zeros((0, 3))

    def chao(s, x, z):
        t = s.t; n = t['res']
        fx = (x - t['x0']) / t['tam'] * (n - 1); fz = (z - t['z0']) / t['tam'] * (n - 1)
        ix = int(np.clip(np.floor(fx), 0, n - 2)); iz = int(np.clip(np.floor(fz), 0, n - 2))
        tx = float(np.clip(fx - ix, 0, 1)); tz = float(np.clip(fz - iz, 0, 1)); H = s.H
        return float((H[iz, ix] * (1 - tx) + H[iz, ix + 1] * tx) * (1 - tz) + (H[iz + 1, ix] * (1 - tx) + H[iz + 1, ix + 1] * tx) * tz)

    def frente(s, i):
        a, b = s.P[(i - 2) % s.N], s.P[(i + 2) % s.N]
        v = np.array([b[0] - a[0], b[2] - a[2]]); return v / (np.linalg.norm(v) + 1e-6)

    def yaw(s, i):
        f = s.frente(i); return math.degrees(math.atan2(f[0], f[1]))

    def lado(s, i, lat):
        f = s.frente(i); dr = np.array([f[1], -f[0]])
        return s.P[i, 0] + dr[0] * lat, s.P[i, 2] + dr[1] * lat

    def dist_pista(s, x, z):
        d, i = s.arv.query([x, z]); return d - s.W[i], int(i)

    def livre(s, x, z, r, folga=1.5):
        dp, _ = s.dist_pista(x, z)
        if dp < r + folga: return False
        if len(s.ocup) and np.any(np.hypot(s.ocup[:, 0] - x, s.ocup[:, 1] - z) < s.ocup[:, 2] + r): return False
        return True

    def abrir(s, x, z, r):
        """tira as casas (e candeeiros/palmeiras) que estão onde vai ficar uma peça nova"""
        antes = len(s.d['objs'])
        s.d['objs'] = [o for o in s.d['objs'] if not (o['t'] in ('casa', 'candeeiro', 'palmeira') and math.hypot(o['p'][0] - x, o['p'][2] - z) < r + 0.5 * math.hypot(o['s'][0], o['s'][2]))]
        return antes - len(s.d['objs'])

    def casas_perto(s, x, z, r):
        return sum(1 for o in s.d['objs'] if o['t'] == 'casa' and abs(o['p'][0] - x) < r and abs(o['p'][2] - z) < r)

    def ocupar(s, x, z, r):
        s.ocup = np.vstack([s.ocup, [x, z, r]]) if len(s.ocup) else np.array([[x, z, r]])

    def g(s, forma, x, y, z, sx, sy, sz, cor, r=0.0, flags=0, tex=None):
        t = 'g_' + forma + (':' + tex if tex else '')
        s.novos.append(dict(t=t, p=[round(x, 3), round(y, 3), round(z, 3)], r=round(r, 2), s=[round(sx, 3), round(sy, 3), round(sz, 3)], c=cor | flags, br=1))

    def painel(s, tex, x, y, z, larg, alt, yaw, cor=0x3a3a3e):
        s.novos.append(dict(t='painel:' + tex, p=[round(x, 3), round(y, 3), round(z, 3)], r=round(yaw, 2), s=[larg, alt, 0.08], c=cor, br=1))

    def gravar(s):
        s.d['objs'] += s.novos
        json.dump(s.d, open(s.f, 'w'), ensure_ascii=False)
        print(s.nome, '+%d peças brasileiras' % len(s.novos))


def rodar(dx, dz, yaw):
    r = math.radians(yaw); return dx * math.cos(r) + dz * math.sin(r), -dx * math.sin(r) + dz * math.cos(r)


# ------------------------------------------------------------------ peças
def bandeirinhas(m, i, rng):
    """duas estacas dos lados e uma corda por cima da estrada com triângulos verde, amarelo, azul e branco"""
    w = m.W[i] + 2.6; y = m.P[i, 1]; yw = m.yaw(i)
    for sd in (-1, 1):
        x, z = m.lado(i, sd * w)
        m.g('cil', x, min(y, m.chao(x, z)) - 0.2, z, 0.18, 7.4 + max(0, y - m.chao(x, z)), 0.18, 0x3a2a20, yw)
    alt = y + 6.8
    m.g('caixa', m.P[i, 0], alt, m.P[i, 2], 2 * w, 0.05, 0.05, 0x222222, yw + 90 - 90)
    n = int(2 * w / 1.15)
    cores = [VERDE, AMARELO, AZUL, BRANCO]
    for k in range(n):
        lat = -w + (k + 0.5) * 2 * w / n
        x, z = m.lado(i, lat)
        queda = 0.55 * (1 - (lat / w) ** 2)   # a corda faz barriga
        m.g('pir', x, alt - queda, z, 0.75, -0.85, 0.06, cores[(k + i) % 4], yw)


def pipa(m, x, y, z, cor, rng):
    yw = rng.uniform(0, 360)
    m.g('pir', x, y, z, 2.6, 2.0, 0.1, cor, yw)
    m.g('pir', x, y, z, 2.6, -3.2, 0.1, cor, yw)
    m.g('caixa', x, y - 0.3, z, 0.06, 0.06, 0.06, 0x222222, yw)
    for k in range(4):   # rabiola
        dx, dz = rodar(0, 0, yw)
        m.g('caixa', x + rng.uniform(-0.3, 0.3), y - 3.6 - k * 0.9, z + rng.uniform(-0.3, 0.3), 0.6, 0.2, 0.06, [0xff3060, 0xffffff, 0xffdf00, 0x30a0ff][k], yw + k * 20)


def bandeira_brasil(m, x, y, z, yw, e=1.0):
    m.g('cil', x, y, z, 0.1 * e, 4.2 * e, 0.1 * e, 0xd0d0d0, yw, METAL)
    dx, dz = rodar(1.0 * e, 0, yw)
    cx, cz, cy = x + dx, z + dz, y + 3.2 * e
    m.g('caixa', cx, cy, cz, 1.9 * e, 1.3 * e, 0.05, VERDE, yw)
    fx, fz = rodar(0, 0.035, yw)
    m.g('pir', cx + fx, cy + 0.65 * e, cz + fz, 1.5 * e, 0.55 * e, 0.04, AMARELO, yw)
    m.g('pir', cx + fx, cy + 0.65 * e, cz + fz, 1.5 * e, -0.55 * e, 0.04, AMARELO, yw)
    fx, fz = rodar(0, 0.07, yw)
    m.g('cilh', cx + fx, cy + 0.42 * e, cz + fz, 0.46 * e, 0.46 * e, 0.03, AZUL, yw)


def boteco(m, x, z, yw, rng, placa='placa_boteco', cor_parede=0xf2e6c8):
    y = m.chao(x, z)
    m.g('caixa', x, y, z, 5.2, 3.2, 3.6, cor_parede, yw, COLIDE, 'fachada')
    fx, fz = rodar(0, 1.85, yw)
    m.painel(placa, x + fx, y + 3.25, z + fz, 3.4, 1.0, yw, 0xffffff)
    tx, tz = rodar(0, 2.3, yw)
    m.g('caixa', x + tx, y + 2.6, z + tz, 5.4, 0.12, 1.4, 0xd02030, yw)   # toldo
    for k in range(3):
        dx, dz = rodar(-2.0 + k * 2.0, 4.2 + (k % 2) * 0.6, yw)
        mx, mz = x + dx, z + dz
        m.g('cil', mx, y, mz, 0.12, 0.72, 0.12, 0xffd400, yw)
        m.g('cil', mx, y + 0.72, mz, 0.85, 0.05, 0.85, 0xffd400, yw)
        for sd in (-1, 1):
            cx, cz = rodar(sd * 0.75, 0, yw)
            m.g('caixa', mx + cx, y, mz + cz, 0.45, 0.45, 0.45, 0xffd400, yw)
            m.g('caixa', mx + cx * 1.25, y + 0.45, mz + cz * 1.25, 0.08, 0.5, 0.45, 0xffd400, yw)
        if k == 1:
            m.g('cil', mx, y + 0.77, mz, 0.06, 1.6, 0.06, 0xdddddd, yw)
            m.g('cone', mx, y + 2.3, mz, 2.4, 0.6, 2.4, 0x009c3b if rng.random() < 0.5 else 0xff8a00, yw)
        m.g('cil', mx + 0.15, y + 0.77, mz, 0.09, 0.3, 0.09, 0xffc93c, yw)   # copo de cerveja/caipirinha
    m.ocupar(x, z, 6)


def mototaxi(m, x, z, yw, rng):
    y = m.chao(x, z)
    m.g('cil', x, y, z, 0.12, 3.0, 0.12, 0x555555, yw)
    m.painel('placa_mototaxi', x, y + 3.0, z, 1.8, 0.9, yw, 0xffffff)
    for k in range(3):
        dx, dz = rodar(-2.2 + k * 2.2, 1.4, yw)
        mx, mz = x + dx, z + dz; c = [0xd81e1e, 0x1f4fb5, 0x222222][k]
        for fr in (-0.6, 0.6):
            wx, wz = rodar(0, fr, yw + 90)
            m.g('cilh', mx + wx, y, mz + wz, 0.18, 0.62, 0.62, 0x1a1a1a, yw + 90)
        m.g('caixa', mx, y + 0.4, mz, 0.3, 0.35, 1.2, c, yw + 90)
        m.g('caixa', mx, y + 0.75, mz, 0.32, 0.12, 0.6, 0x111111, yw + 90)
        hx, hz = rodar(0, 0.55, yw + 90)
        m.g('caixa', mx + hx, y + 0.95, mz + hz, 0.7, 0.05, 0.05, 0x999999, yw + 90, METAL)
    m.ocupar(x, z, 4.5)


def campinho(m, x, z, yw):
    y = m.chao(x, z)
    m.g('caixa', x, y - 0.25, z, 30, 0.32, 18, 0xc89a62, yw, 0, 'terra')
    for sd in (-1, 1):   # balizas
        bx, bz = rodar(sd * 14.2, 0, yw)
        for k in (-1, 1):
            px, pz = rodar(0, k * 1.8, yw)
            m.g('cil', x + bx + px, y, z + bz + pz, 0.14, 2.1, 0.14, 0xffffff, yw)
        m.g('caixa', x + bx, y + 2.05, z + bz, 0.14, 0.14, 3.7, 0xffffff, yw)
    m.g('caixa', x, y + 0.05, z, 0.12, 0.02, 18, 0xffffff, yw)
    m.g('esf', x + 3, y + 0.07, z + 2, 0.5, 0.5, 0.5, 0xffffff, 0)
    m.ocupar(x, z, 17)


# ------------------------------------------------------------------ cada mapa
def rio(nome, campo=True, n_pipas=26, passo_band=40, mata=0):
    rng = random.Random(2026)
    m = Mapa(nome)
    # tira casas no sítio do campinho (procura um sítio plano a 12-60 m da pista, no meio das casas)
    if campo:
        melhor = None
        for _ in range(4000):
            i = rng.randrange(m.N)
            for lat in (24, 30, 38, -24, -30, -38):
                x, z = m.lado(i, lat)
                dp, _ = m.dist_pista(x, z)
                if dp < 16: continue
                hs = [m.chao(x + a, z + b) for a in (-15, 0, 15) for b in (-9, 0, 9)]
                inc = max(hs) - min(hs)
                if inc < 2.4 and m.livre(x, z, 16, 0):
                    nc = m.casas_perto(x, z, 30)
                    if nc >= 12 and (melhor is None or (inc - nc * 0.05) < melhor[0]): melhor = (inc - nc * 0.05, x, z, m.yaw(i))
        if melhor:
            _, cx, cz, cyw = melhor
            antes = len(m.d['objs'])
            def dentro(o):
                dx, dz = o['p'][0] - cx, o['p'][2] - cz
                lx, lz = rodar(dx, dz, -cyw)
                return abs(lx) < 17 and abs(lz) < 11
            m.d['objs'] = [o for o in m.d['objs'] if not (o['t'] in ('casa', 'candeeiro', 'palmeira') and dentro(o))]
            m.ocup = np.array([q for q in m.ocup if math.hypot(q[0] - cx, q[1] - cz) > 18]) if len(m.ocup) else m.ocup
            campinho(m, cx, cz, cyw)
            print('  campinho em (%.0f, %.0f), tirou %d casas' % (cx, cz, antes - len(m.d['objs'])))
    # bandeirinhas por cima da estrada
    passo = float(np.median(np.linalg.norm(np.diff(m.P[:, [0, 2]], axis=0), axis=1)))
    cada = max(1, int(passo_band / passo))
    for i in range(cada // 2, m.N, cada):
        if i < 6 or i > m.N - 6: continue
        bandeirinhas(m, i, rng)
    # pipas no céu por cima das casas
    casas = [o for o in m.d['objs'] if o['t'] == 'casa']
    for k in range(n_pipas):
        if not casas: break
        c = rng.choice(casas)
        pipa(m, c['p'][0] + rng.uniform(-10, 10), c['p'][1] + rng.uniform(16, 30), c['p'][2] + rng.uniform(-10, 10),
             rng.choice([0xff3060, 0xffdf00, 0x30a0ff, 0x00c060, 0xff8a00, 0xb040ff, 0xffffff]), rng)
    # bandeiras do Brasil nas lajes
    for c in rng.sample(casas, min(len(casas), 22)):
        bandeira_brasil(m, c['p'][0], c['p'][1] + c['s'][1] + 0.25, c['p'][2], rng.uniform(0, 360), 0.9)
    # murais, botecos, açaí e moto-táxi junto à estrada
    pontos = list(range(int(m.N * 0.05), int(m.N * 0.95), max(1, m.N // 14)))
    rng.shuffle(pontos)
    feitos = dict(mural=0, boteco=0, acai=0, moto=0)
    alvo = dict(mural=6, boteco=3, acai=2, moto=2)
    murais = ['mural_rio', 'mural_samba', 'mural_gol']
    for i in pontos * 3:
        tipo = min(alvo, key=lambda k: feitos[k] / alvo[k])
        if feitos[tipo] >= alvo[tipo]: continue
        sd = rng.choice((-1, 1))
        lat = sd * (m.W[i] + (6.0 if tipo == 'mural' else 9.5))
        x, z = m.lado(i, lat)
        f = m.frente(i); dr = np.array([f[1], -f[0]]) * sd
        yw = math.degrees(math.atan2(-dr[0], -dr[1]))   # virado para a estrada
        if not m.livre(x, z, 3.0 if tipo == 'mural' else 6.5, 1.0): continue
        m.abrir(x, z, 4.5 if tipo == 'mural' else 7.5)
        if tipo == 'mural':
            y = m.chao(x, z)
            m.g('caixa', x, y, z, 8.4, 4.6, 0.6, 0xe8e2d6, yw, COLIDE)
            fx, fz = rodar(0, 0.34, yw)
            m.painel(murais[feitos['mural'] % 3], x + fx, y + 0.3, z + fz, 8.0, 4.0, yw, 0xffffff)
            m.ocupar(x, z, 4.5)
        elif tipo == 'boteco': boteco(m, x, z, yw, rng)
        elif tipo == 'acai': boteco(m, x, z, yw, rng, 'placa_acai', 0xc8a0e0)
        else: mototaxi(m, x, z, yw, rng)
        feitos[tipo] += 1
    print('  ', feitos)
    # mata atlântica: árvores e palmeiras no verde vazio (longe da pista, das casas e da praia)
    if mata:
        t = m.t; casas = [o for o in m.d['objs'] if o['t'] == 'casa']
        from scipy.spatial import cKDTree
        ac = cKDTree([(o['p'][0], o['p'][2]) for o in casas]) if casas else None
        n = 0; palm = 0
        for _ in range(mata * 12):
            if n >= mata: break
            x = t['x0'] + rng.uniform(0.04, 0.96) * t['tam']; z = t['z0'] + rng.uniform(0.04, 0.96) * t['tam']
            y = m.chao(x, z)
            if y < 3.0: continue
            dp, _ = m.dist_pista(x, z)
            if dp < 9: continue
            if ac is not None and ac.query([x, z])[0] < 7: continue
            if len(m.ocup) and np.any(np.hypot(m.ocup[:, 0] - x, m.ocup[:, 1] - z) < m.ocup[:, 2] + 3): continue
            if palm < 24 and rng.random() < 0.12:
                m.novos.append(dict(t='palmeira', p=[round(x, 2), round(y, 2), round(z, 2)], r=round(rng.uniform(0, 360), 1), s=[1, rng.uniform(0.9, 1.3), 1], c=0, br=1)); palm += 1
            else:
                e = rng.uniform(0.8, 1.5)
                m.novos.append(dict(t='arvore', p=[round(x, 2), round(y - 0.2, 2), round(z, 2)], r=round(rng.uniform(0, 360), 1), s=[e, e, e], c=0, br=1))
            n += 1
        print('   mata: %d árvores (%d palmeiras)' % (n, palm))
    m.gravar()


if __name__ == '__main__':
    texturas()
    rio('ITM_Favela', campo=True, n_pipas=28, passo_band=38, mata=320)
    rio('ITM_RioAB', campo=False, n_pipas=40, passo_band=95)
