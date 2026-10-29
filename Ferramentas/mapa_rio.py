# RIO DE JANEIRO (v0.6): o mapa da Favela passa a ter dois lados —
#   a FAVELA no morro (fica como estava: casas, Cristo, cascata)
#   e COPACABANA na marginal: calçadão ondulado (preto e branco), praia com guarda-sóis, quiosques,
#   redes de vólei, postos de nadador-salvador, ciclovia, prédios da Avenida Atlântica, um hotel branco clássico,
#   barcos no mar e o Pão de Açúcar com o bondinho ao fundo.
# Parte SEMPRE do mapa da favela original (commit BASE) para se poder voltar a correr sem duplicar nada.
# Uso: python3 Ferramentas/mapa_rio.py
import json, math, os, random, subprocess, sys
import numpy as np
from scipy.spatial import cKDTree

RAIZ = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
PASTA = os.path.join(RAIZ, 'Assets/ITM_Jogo/Editor/Mapas')
BASE = 'aeeb060'
CAM = 'Assets/ITM_Jogo/Editor/Mapas/ITM_Favela'
BRILHA, COLIDE, METAL = 1 << 24, 1 << 25, 1 << 26
rng = random.Random(1565)

def git_bytes(p):
    return subprocess.run(['git', '-C', RAIZ, 'show', BASE + ':' + p], capture_output=True, check=True).stdout

d = json.loads(git_bytes(CAM + '.json').decode('utf-8'))
t = d['terreno']; n = t['res']
H = np.frombuffer(git_bytes(CAM + '_altura.bytes'), '<u2').reshape(n, n).astype(float) / 65535 * (t['hmax'] - t['hmin']) + t['hmin']
Cm = np.frombuffer(git_bytes(CAM + '_camadas.bytes'), 'u1').reshape(n, n, 4).astype(float)

A = np.array(d['amostras'], float).reshape(-1, 4)
PP, W = A[:, :3], A[:, 3]; N = len(A)
F = np.roll(PP, -2, 0) - np.roll(PP, 2, 0); F[:, 1] = 0; F /= np.linalg.norm(F, axis=1)[:, None]
Dd = np.stack([F[:, 2], np.zeros(N), -F[:, 0]], 1)
arv = cKDTree(PP[:, [0, 2]])
objs = d['objs']

def invade(x, z, yaw, sx, sz, y0, y1, folga=0.9):
    r = math.radians(yaw); ex = (math.cos(r), -math.sin(r)); ez = (math.sin(r), math.cos(r))
    nu = max(1, min(60, math.ceil(sx / 2))); nv = max(1, min(60, math.ceil(sz / 2)))
    for i in arv.query_ball_point([x, z], math.hypot(sx, sz) * 0.5 + W.max() + 2):
        if y1 < PP[i, 1] - 0.25 or y0 > PP[i, 1] + 4.5: continue
        for a in range(nu + 1):
            for b in range(nv + 1):
                qx = x + ex[0] * ((a / nu - 0.5) * sx) + ez[0] * ((b / nv - 0.5) * sz)
                qz = z + ex[1] * ((a / nu - 0.5) * sx) + ez[1] * ((b / nv - 0.5) * sz)
                dx, dz = qx - PP[i, 0], qz - PP[i, 2]
                if abs(dx * F[i, 0] + dz * F[i, 2]) < 1.6 and abs(dx * Dd[i, 0] + dz * Dd[i, 2]) < W[i] + folga: return True
    return False

def chao(x, z):
    fx = (x - t['x0']) / t['tam'] * (n - 1); fz = (z - t['z0']) / t['tam'] * (n - 1)
    ix = int(np.clip(np.floor(fx), 0, n - 2)); iz = int(np.clip(np.floor(fz), 0, n - 2))
    tx = float(np.clip(fx - ix, 0, 1)); tz = float(np.clip(fz - iz, 0, 1))
    return float((H[iz, ix] * (1 - tx) + H[iz, ix + 1] * tx) * (1 - tz) + (H[iz + 1, ix] * (1 - tx) + H[iz + 1, ix + 1] * tx) * tz)

def hexi(h): return int(h, 16)
def add(tipo, p, r=0.0, s=(1, 1, 1), c=0):
    objs.append(dict(t=tipo, p=[round(float(v), 3) for v in p], r=round(float(r), 2), s=[round(float(v), 3) for v in s], c=int(c)))
tirados = 0
def G(forma, x, y, z, sx, sy, sz, cor, r=0.0, flags=0, tex=None):
    global tirados
    if forma != 'luz' and invade(x, z, r, sx, sz, min(y, y + sy), max(y, y + sy)): tirados += 1; return False
    add('g_' + forma + (':' + tex if tex else ''), (x, y, z), r, (sx, sy, sz), hexi(cor) | flags)
    return True

# ------------------------------------------------------------------ a marginal (reta da partida, z ~ -135)
reta = [i for i in range(N) if PP[i, 2] < -118 and -186 < PP[i, 0] < 112]
xs_reta = PP[reta, 0]; zs_reta = PP[reta, 2]
ordem = np.argsort(xs_reta)
def z_estrada(x): return float(np.interp(x, xs_reta[ordem], zs_reta[ordem]))
X0, X1 = -184, 110

# terreno: calçadão (camada 2 = calcada_ondas) dos dois lados da avenida, areia (camada 3) até ao mar
xs = t['x0'] + np.arange(n) * t['tam'] / (n - 1); zs = t['z0'] + np.arange(n) * t['tam'] / (n - 1)
for ix, x in enumerate(xs):
    if not (X0 - 30 < x < X1 + 30): continue
    zr = z_estrada(min(max(x, X0), X1))
    for iz, z in enumerate(zs):
        dz = zr - z     # > 0: do lado do mar
        borda = 1.0 if X0 <= x <= X1 else max(0.0, 1 - min(abs(x - X0), abs(x - X1)) / 30)
        if borda <= 0: continue
        if 9.0 < dz < 21.0:                    # calçadão do lado da praia (largo)
            alvo = np.array([0, 0, 255, 0.0]); H[iz, ix] = H[iz, ix] * (1 - borda) + (PP[reta, 1].mean() - 0.3) * borda
        elif dz >= 21.0 and H[iz, ix] > -4.5:  # praia
            alvo = np.array([0, 0, 0, 255.0])
        elif -16.0 < dz < -9.0:                # passeio do lado dos prédios
            alvo = np.array([0, 0, 255, 0.0])
        else: continue
        Cm[iz, ix] = Cm[iz, ix] * (1 - borda) + alvo * borda

# ------------------------------------------------------------------ objetos de Copacabana
# tira as palmeiras antigas da marginal (vão ser postas outra vez, alinhadas)
objs[:] = [o for o in objs if not (o['t'] == 'palmeira' and o['p'][2] < -100)]

# CHÃO DE VERDADE por cima do terreno (v0.6.3): no Unity a praia aparecia de relva apesar das camadas do terreno
# estarem certas, por isso o calçadão (ondas pretas e brancas) e a areia passam a ser lajes com textura.
PASSO = 6.0
for x in np.arange(X0, X1, PASSO):
    xc = x + PASSO / 2
    zr = z_estrada(xc)
    # calçadão: de 9,4 m a 21 m da linha da estrada, do lado do mar
    for z0, z1 in ((9.4, 15.2), (15.2, 21.0)):
        zc = zr - (z0 + z1) / 2
        ys = [chao(xc + dx, zc + dz) for dx in (-PASSO / 2, PASSO / 2) for dz in (-2.9, 2.9)]
        G('caixa', xc, min(ys) - 0.3, zc, PASSO + 0.05, max(ys) + 0.04 - (min(ys) - 0.3), z1 - z0 + 0.05, 'ffffff', 0, 0, 'calcada_copacabana')
    # areia: de 21 m até à água (só onde o terreno está acima do mar)
    z = 21.0
    while z < 60.0:
        zc = zr - (z + 3.0)
        ys = [chao(xc + dx, zc + dz) for dx in (-PASSO / 2, PASSO / 2) for dz in (-3.0, 3.0)]
        if max(ys) < -0.95: break
        topo = max(ys) + 0.04
        G('caixa', xc, max(-1.6, min(ys) - 0.3), zc, PASSO + 0.05, topo - max(-1.6, min(ys) - 0.3), 6.05, 'ffffff', 0, 0, 'areia')
        z += 6.0
    # passeio do lado dos prédios (também calçadão)
    zc = zr + 12.5
    ys = [chao(xc + dx, zc + dz) for dx in (-PASSO / 2, PASSO / 2) for dz in (-3.0, 3.0)]
    G('caixa', xc, min(ys) - 0.3, zc, PASSO + 0.05, max(ys) + 0.04 - (min(ys) - 0.3), 6.0, 'ffffff', 0, 0, 'calcada_copacabana')

# palmeiras alinhadas no calçadão + ciclovia vermelha
for x in np.arange(X0 + 6, X1 - 4, 14):
    z = z_estrada(x) - 19.5
    add('palmeira', (x, chao(x, z), z), rng.uniform(0, 360), (1, rng.uniform(0.95, 1.25), 1))
for x in np.arange(X0, X1, 8):
    z = z_estrada(x) - 11.2
    G('caixa', x, chao(x, z) + 0.06, z, 2.6, 0.05, 8.3, 'c0392b', 90)

# quiosques (verdes e brancos) com mesas e guarda-sóis
for k, x in enumerate(np.arange(X0 + 20, X1 - 10, 46)):
    z = z_estrada(x) - 16
    y = chao(x, z)
    G('cil', x, y, z, 4.2, 3.0, 4.2, ['2e9e4a', 'f2f2f2'][k % 2], flags=COLIDE)
    G('cone', x, y + 3.0, z, 6.0, 1.6, 6.0, ['f2f2f2', '2e9e4a'][k % 2])
    G('caixa', x, y + 2.2, z + 2.15, 2.4, 0.5, 0.1, 'ffd23f', flags=BRILHA)
    for j in range(3):
        mx, mz = x + (j - 1) * 3.6, z - 4.2
        G('cil', mx, y, mz, 1.0, 0.75, 1.0, 'f2f2f2')
        G('cil', mx, y + 0.75, mz, 0.08, 1.6, 0.08, 'dddddd')
        G('cone', mx, y + 2.3, mz, 2.6, 0.6, 2.6, ['e63946', 'ffd23f', '2f6bea'][j])

# a praia: guarda-sóis, cadeiras e toalhas, redes de vólei, postos de nadador-salvador
cores = ['e63946', 'ffd23f', '2f6bea', 'ff9f1c', '2e9e4a', 'ff5fa2', 'f2f2f2']
for k in range(140):
    x = rng.uniform(X0, X1)
    z = z_estrada(x) - rng.uniform(25, 48)
    y = chao(x, z)
    if y < -1.0: continue
    c = rng.choice(cores)
    G('cil', x, y, z, 0.07, 2.2, 0.07, 'eeeeee')
    G('cone', x, y + 1.9, z, 2.8, 0.7, 2.8, c)
    if rng.random() < 0.7:
        G('caixa', x + 1.4, y, z - 0.6, 0.7, 0.35, 1.7, rng.choice(cores), rng.uniform(-30, 30))
    if rng.random() < 0.6:
        G('caixa', x - 1.2, y + 0.01, z - 1.2, 0.9, 0.03, 1.8, rng.choice(cores), rng.uniform(-40, 40))
for x in (-140, -60, 30, 90):
    z = z_estrada(x) - 34; y = chao(x, z)
    for s in (-1, 1): G('cil', x + s * 4.5, y, z, 0.15, 2.5, 0.15, 'f2f2f2')
    G('caixa', x, y + 1.6, z, 9, 0.9, 0.05, '222222')
    G('caixa', x, y + 0.02, z, 9, 0.02, 16, 'ffffff')
for k, x in enumerate((-160, -95, -25, 50)):
    z = z_estrada(x) - 30; y = chao(x, z)
    for sx_ in (-1, 1):
        for sz_ in (-1, 1): G('cil', x + sx_ * 1.4, y, z + sz_ * 1.4, 0.2, 3.2, 0.2, 'f2f2f2')
    G('caixa', x, y + 3.2, z, 4, 2.6, 4, 'ff7a1a', flags=COLIDE)
    G('caixa', x, y + 3.9, z - 2.05, 3, 1.0, 0.1, 'f2f2f2')
    G('pir', x, y + 5.8, z, 5, 1.4, 5, 'f2f2f2')
    G('caixa', x + 2.2, y + 6.6, z, 0.06, 1.4, 1.0, 'ff3030')
# mar: barcos, pranchas e boias
for k in range(14):
    x = rng.uniform(X0 - 40, X1 + 80); z = rng.uniform(-205, -250)
    G('caixa', x, -1.25, z, 2.2, 0.8, 6, rng.choice(['f2f2f2', '2f6bea', 'e63946']), rng.uniform(0, 180))
    if rng.random() < 0.5: G('cone', x, -0.45, z, 0.1, 6, 3.5, 'f2f2f2', rng.uniform(0, 180))
for x in np.arange(X0, X1, 30): G('esf', x + rng.uniform(-6, 6), -1.6, -190, 0.9, 0.9, 0.9, 'ff9f1c')

# prédios da Avenida Atlântica (do lado de terra), com toldos nas lojas do rés-do-chão
xb = X0 - 6
tons = ['f4f1e8', 'efe3c8', 'dfe6ea', 'f2d7c9', 'e8eef2', 'f6f0dc', 'd9e2d0']
while xb < X1 - 10:
    larg = rng.uniform(14, 22)
    x = xb + larg / 2
    z = z_estrada(min(max(x, X0), X1)) + 16 + 9
    alt = rng.choice([20, 26, 32, 38, 44])
    if -95 < x < -45:   # hotel branco clássico (largo, 7 andares, frontão)
        x = -70; larg = 44; alt = 26
        if G('caixa', x, chao(x, z) - 0.5, z, larg, alt, 16, 'fbfbf6', 0, COLIDE, 'fachada'):
            G('caixa', x, chao(x, z) + alt - 0.5, z, larg + 1.2, 1.2, 17, 'f4f1e8')
            G('pir', x, chao(x, z) + alt + 0.7, z - 8.6, 12, 3, 0.6, 'f4f1e8')
            for k in range(6): G('cil', x - 15 + k * 6, chao(x, z), z - 8.4, 0.9, 6, 0.9, 'fbfbf6')
        xb = -45; continue
    if G('caixa', x, chao(x, z) - 0.5, z, larg - 1, alt, 16, rng.choice(tons), 0, COLIDE, 'fachada'):
        G('caixa', x, chao(x, z) + 3.2, z - 8.9, larg - 2, 0.25, 2.2, rng.choice(['e63946', '2e9e4a', '2f6bea', 'ff9f1c']))
        G('caixa', x, chao(x, z) + alt - 0.5, z, larg - 0.6, 1.0, 16.4, 'cfcfcf')
    xb += larg

# Pão de Açúcar (com o Morro da Urca) no mar, a este, e o bondinho
# (só a metade de cima das "balas" fica fora de água: parecem cúpulas altas)
for (x, z, r, h, cor) in ((250, -265, 62, 150, '7a7366'), (186, -240, 48, 66, '6b6458')):
    add('g_esf', (x, -h * 0.9, z), 0, (r * 1.25, h * 2.0, r), hexi(cor))
    add('g_esf', (x - r * 0.3, h * 0.25, z + r * 0.15), 0, (r * 0.9, h * 0.55, r * 0.75), hexi('4e7a34'))
a = np.array((186, 64.0, -240)); b = np.array((250, 148.0, -265))
yaw_cabo = math.degrees(math.atan2(b[0] - a[0], b[2] - a[2]))
for k in range(12):
    t0, t1 = k / 12, (k + 1) / 12
    q0 = a + (b - a) * t0; q1 = a + (b - a) * t1
    mid = (q0 + q1) / 2; mid[1] -= 5 * math.sin(math.pi * (t0 + t1) / 2)
    add('g_cilh', (mid[0], mid[1], mid[2]), yaw_cabo, (0.18, 0.18, float(np.linalg.norm((q1 - q0)[[0, 2]])) + 0.3), hexi('333333'))
    if k == 5: add('g_caixa', (mid[0], mid[1] - 3.2, mid[2]), yaw_cabo, (2.4, 2.6, 3.6), hexi('e63946'))

# letreiro "RIO" na areia (letras gigantes coloridas, fotos de turista)
xl = 70; zl = z_estrada(xl) - 26; yl = chao(xl, zl)
for k, (dx, c) in enumerate(((-6, 'ffd23f'), (0, '2e9e4a'), (6, '2f6bea'))):
    G('caixa', xl + dx, yl, zl, 4.2, 5.5, 1.0, c, 0, COLIDE)

# ------------------------------------------------------------------ gravar
d['objs'] = objs
ex = json.loads(d.get('extra') or '{}')
ex.update(dict(camadas=['relva', 'terra', 'calcada_ondas', 'areia']))
d['extra'] = json.dumps(ex, ensure_ascii=False)
json.dump(d, open(os.path.join(PASTA, 'ITM_Favela.json'), 'w'), ensure_ascii=False)
h = np.clip((H - t['hmin']) / (t['hmax'] - t['hmin']), 0, 1)
(h * 65535).round().astype('<u2').tofile(os.path.join(PASTA, 'ITM_Favela_altura.bytes'))
soma = Cm.sum(-1, keepdims=True); soma[soma < 1e-6] = 1
np.clip(Cm / soma * 255, 0, 255).round().astype(np.uint8).tofile(os.path.join(PASTA, 'ITM_Favela_camadas.bytes'))
print('Rio de Janeiro:', len(objs), 'objetos ·', tirados, 'peças tiradas por invadirem a pista')
