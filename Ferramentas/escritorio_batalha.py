# v0.9p ESCRITÓRIO · DINO vs MAGMA: o escritório passa a ser o CAMPO DE BATALHA de brinquedo entre as duas equipas.
#   Lado esquerdo (oeste) = território DINO: forte azul com bandeiras rosa, exército de dinossauros de plástico com óculos.
#   Lado direito (este, por baixo e por cima da secretária) = território MAGMA: vulcão-fortaleza com lava a brilhar e o
#   exército de bonecos de lava. No meio, a "terra de ninguém": crateras, sacos de areia, tanques, arame e explosões.
#   Em jogo, um DINO e um MAGMA gigantes (peluches de 60 m) frente a frente (ITMMundoEspectro, que também trata disto).
# Corre por cima do ITM_Escritorio.json (depois do mapas_lote2.py, obstaculos.py e vida_circuitos.py) e pode correr-se
# outra vez: tira primeiro o que pôs antes. Uso: python3 Ferramentas/escritorio_batalha.py
import json, math, os, random
import numpy as np
from scipy.spatial import cKDTree

PASTA = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../Assets/ITM_Jogo/Editor/Mapas')
F = os.path.join(PASTA, 'ITM_Escritorio.json')
BRILHA, COLIDE = 1 << 24, 1 << 25
rng = random.Random(4242)

d = json.load(open(F))
d['objs'] = [o for o in d['objs'] if not o.get('b')]
A = np.array(d['amostras'], float).reshape(-1, 4)
arv = cKDTree(A[:, [0, 2]])
MESA = 22.0
novos = []


def hexi(h): return int(h, 16)


def g(forma, x, y, z, sx, sy, sz, cor, r=0.0, flags=0):
    novos.append(dict(t='g_' + forma, p=[round(x, 3), round(y, 3), round(z, 3)], r=round(r, 2), s=[round(sx, 3), round(sy, 3), round(sz, 3)], c=hexi(cor) | flags, b=1))


def livre(x, z, raio, y=0.0):
    """longe da pista (que, por cima da secretária, vai a ~25 m: aí só conta se o objeto subir até lá)"""
    for i in arv.query_ball_point([x, z], raio + 12):
        if abs(A[i, 1] - y) < 8 or y < 1 and A[i, 1] < 6:
            if math.hypot(x - A[i, 0], z - A[i, 2]) < A[i, 3] + raio + 3: return False
    return True


def em_secretaria(x, z): return (10 < x < 205 and 22 < z < 100) or (-250 < x < -120 and 110 < z < 185)


# ------------------------------------------------------------------ peças
def dino(x, z, y, yaw, k=1.0):
    """dinossauro de plástico azul com óculos cor-de-rosa (equipa Dino)"""
    c = rng.choice(['2f6bea', '3a7af0', '2456c8'])
    a = math.radians(yaw); fx, fz = math.sin(a), math.cos(a)
    g('esf', x, y + 1.6 * k, z, 3.0 * k, 2.6 * k, 4.2 * k, c, yaw)
    g('esf', x + fx * 2.6 * k, y + 3.4 * k, z + fz * 2.6 * k, 2.2 * k, 2.0 * k, 2.6 * k, c, yaw)
    g('caixa', x + fx * 3.6 * k, y + 3.7 * k, z + fz * 3.6 * k, 2.2 * k, 0.5 * k, 0.3 * k, 'ff5aa0', yaw, BRILHA)   # óculos
    g('cone', x - fx * 3.2 * k, y + 1.2 * k, z - fz * 3.2 * k, 1.2 * k, 3.0 * k, 1.2 * k, c, yaw)
    for l in (-1, 1):
        g('cil', x + math.cos(a) * l * 0.9 * k, y, z - math.sin(a) * l * 0.9 * k, 0.8 * k, 1.2 * k, 0.8 * k, c)


def lavinha(x, z, y, yaw, k=1.0):
    """boneco de lava (equipa Magma): rocha castanha com fendas a brilhar"""
    g('esf', x, y + 1.4 * k, z, 2.6 * k, 2.8 * k, 2.4 * k, rng.choice(['5a2a18', '6a3220', '4a2414']), yaw)
    g('esf', x, y + 3.6 * k, z, 1.8 * k, 1.7 * k, 1.8 * k, '5a2a18', yaw)
    a = math.radians(yaw); fx, fz = math.sin(a), math.cos(a)
    g('caixa', x + fx * 0.9 * k, y + 3.7 * k, z + fz * 0.9 * k, 1.2 * k, 0.3 * k, 0.2 * k, 'ffb030', yaw, BRILHA)      # olhos
    g('caixa', x + fx * 1.2 * k, y + 1.6 * k, z + fz * 1.2 * k, 0.3 * k, 1.8 * k, 0.2 * k, 'ff6a1a', yaw + 20, BRILHA)  # fenda
    for l in (-1, 1):
        g('cil', x + math.cos(a) * l * 1.5 * k, y + 1.4 * k, z - math.sin(a) * l * 1.5 * k, 0.6 * k, 1.8 * k, 0.6 * k, '4a2414', 0)


def bandeira(x, z, y, cor, cor2, alto=14):
    g('cil', x, y, z, 0.5, alto, 0.5, 'd8d8dc')
    g('caixa', x + 2.6, y + alto - 3, z, 5, 3.2, 0.2, cor)
    g('caixa', x + 2.6, y + alto - 3, z + 0.12, 2, 1.2, 0.05, cor2, 0, BRILHA)


def forte(x, z, cor, ameias, lado):
    W = 34
    for (dx, dz) in ((-1, -1), (1, -1), (-1, 1), (1, 1)):
        g('cil', x + dx * W / 2, 0, z + dz * W / 2, 7, 18, 7, cor, 0, COLIDE)
        g('cone', x + dx * W / 2, 18, z + dz * W / 2, 8, 6, 8, ameias)
        bandeira(x + dx * W / 2, z + dz * W / 2, 24, ameias, 'ffffff', 10)
    for (dx, dz, sx, sz) in ((0, -1, W, 2), (0, 1, W, 2), (-1, 0, 2, W), (1, 0, 2, W)):
        g('caixa', x + dx * W / 2, 0, z + dz * W / 2, sx, 11, sz, cor, 0, COLIDE)
        n = 7
        for k in range(n):   # ameias
            t = (k + 0.5) / n - 0.5
            g('caixa', x + dx * W / 2 + (t * W if sz == 2 else 0), 11, z + dz * W / 2 + (t * W if sx == 2 else 0), 2.4, 2, 2.4, cor)
    g('caixa', x + lado * W / 2, 0, z, 2.4, 7, 9, '2a2a30')   # portão virado para a batalha
    g('cil', x, 0, z, 10, 26, 10, cor)
    bandeira(x, z, 26, ameias, 'ffffff', 16)


def tanque(x, z, yaw, cor):
    a = math.radians(yaw); fx, fz = math.sin(a), math.cos(a)
    g('caixa', x, 0, z, 6, 2.4, 9, cor, yaw, COLIDE)
    g('caixa', x, 2.4, z, 4, 1.8, 4.6, cor, yaw)
    g('cilh', x + fx * 4, 3.2, z + fz * 4, 0.7, 0.7, 6, '2a2a30', yaw)
    for l in (-1, 1): g('caixa', x + math.cos(a) * l * 3.2, 0, z - math.sin(a) * l * 3.2, 1.2, 1.6, 9.6, '1a1a1e', yaw)


def explosao(x, z, y=0.0, k=1.0):
    for c, s in (('ff6a1a', 1.0), ('ffd040', 0.62), ('fff2c0', 0.3)):
        g('esf', x, y + 2 * k, z, 6 * k * s, 5 * k * s, 6 * k * s, c, rng.uniform(0, 90), BRILHA)
    for _ in range(5): g('esf', x + rng.uniform(-4, 4) * k, y + rng.uniform(3, 7) * k, z + rng.uniform(-4, 4) * k, 1.6 * k, 1.6 * k, 1.6 * k, '5a5a60')


def sacos(x, z, yaw, n=6):
    a = math.radians(yaw)
    for k in range(n):
        t = (k - (n - 1) / 2) * 2.3
        for camada in range(2):
            g('esf', x + math.cos(a) * (t + camada * 1.1), camada * 1.1, z - math.sin(a) * (t + camada * 1.1), 2.4, 1.3, 1.5, 'b8a070', yaw)


# ------------------------------------------------------------------ TERRITÓRIO DINO (oeste)
DINO_FORTE = (-150, -30)
if livre(*DINO_FORTE, 26): forte(*DINO_FORTE, '2f6bea', 'ff5aa0', 1)
else: print('forte Dino no meio da pista: tirado')
feitos = 0
for _ in range(500):
    if feitos >= 45: break
    x, z = rng.uniform(-260, -40), rng.uniform(-185, 100)
    if em_secretaria(x, z) or not livre(x, z, 5): continue
    if math.hypot(x - DINO_FORTE[0], z - DINO_FORTE[1]) < 26: continue
    dino(x, z, 0, 90 + rng.uniform(-25, 25), rng.uniform(0.8, 1.3)); feitos += 1
for _ in range(16):
    x, z = rng.uniform(-110, -50), rng.uniform(-90, 20)
    if livre(x, z, 7): sacos(x, z, rng.uniform(-20, 20) + 90)
# ------------------------------------------------------------------ TERRITÓRIO MAGMA (este, no chão e em cima da secretária)
VX, VZ = 105, -40
if livre(VX, VZ, 24):
    g('cone', VX, 0, VZ, 44, 30, 44, '4a2414', 0, COLIDE)
    g('cone', VX, 0, VZ, 34, 31, 34, '5a2a18', 30)
    g('cil', VX, 29, VZ, 9, 1.2, 9, 'ff6a1a', 0, BRILHA)
    for k in range(5):
        a = k * 1.256
        g('caixa', VX + math.cos(a) * 9, 4, VZ + math.sin(a) * 9, 2, 24, 1.2, 'ff7a20', math.degrees(-a) + 90, BRILHA)   # rios de lava
    bandeira(VX, VZ, 30, 'ff6a1a', '2a1a10', 14)
    novos.append(dict(t='g_luz', p=[VX, 34, VZ], r=0, s=[90, 2.2, 1], c=0xff6a20, b=1))
else: print('vulcão Magma no meio da pista: tirado')
feitos = 0
for _ in range(500):
    if feitos >= 40: break
    x, z = rng.uniform(40, 265), rng.uniform(-185, 20)
    if not livre(x, z, 5) or math.hypot(x - VX, z - VZ) < 26: continue
    lavinha(x, z, 0, -90 + rng.uniform(-25, 25), rng.uniform(0.8, 1.3)); feitos += 1
for _ in range(14):   # na secretária: o posto de comando Magma, entre o monitor e o teclado
    x, z = rng.uniform(30, 190), rng.uniform(60, 96)
    if livre(x, z, 4, MESA): lavinha(x, z, MESA, 180 + rng.uniform(-30, 30), 0.7)
for _ in range(12):
    x, z = rng.uniform(50, 110), rng.uniform(-90, 20)
    if livre(x, z, 7): sacos(x, z, rng.uniform(-20, 20) - 90)
# ------------------------------------------------------------------ TERRA DE NINGUÉM (no meio)
for _ in range(16):
    x, z = rng.uniform(-40, 40), rng.uniform(-95, 15)
    if livre(x, z, 7): g('cil', x, 0.02, z, rng.uniform(8, 14), 0.3, rng.uniform(8, 14), '2a2420')                   # crateras
for _ in range(7):
    x, z = rng.uniform(-35, 35), rng.uniform(-90, 10)
    if livre(x, z, 7): explosao(x, z, 0, rng.uniform(0.7, 1.3))
for (x, z, yaw, c) in ((-48, -70, 90, '2456c8'), (-55, -10, 80, '2456c8'), (52, -60, -90, '8a3a1a'), (46, 0, -100, '8a3a1a')):
    if livre(x, z, 7): tanque(x, z, yaw, c)
for k in range(12):   # arame farpado (fiadas de estacas)
    z = -95 + k * 9
    if livre(0, z, 3): g('cil', 0, 0, z, 0.4, 3.2, 0.4, '6a6a70'); g('cil', 0, 2.6, z + 4.5, 0.15, 0.15, 9, '8a8a90', 0)
# aviões de brinquedo pendurados a lutar no ar (azul vs laranja) + faixas das equipas nas paredes
for k in range(8):
    x, z, y = rng.uniform(-160, 160), rng.uniform(-140, 140), rng.uniform(55, 85)
    c = '2f6bea' if k % 2 else 'ff6a1a'; yaw = rng.uniform(0, 360)
    g('caixa', x, y, z, 2.4, 2.4, 12, c, yaw); g('caixa', x, y + 0.8, z, 14, 0.4, 3, c, yaw); g('cil', x, y + 2.4, z, 0.1, 110 - y - 2.4, 0.1, 'e8e8ec')
for (x, c, c2) in ((-276, '2f6bea', 'ff5aa0'), (276, 'ff6a1a', '3a1a10')):
    for z in (-120, -40, 40):
        g('caixa', x, 40, z, 1, 60, 26, c)
        g('caixa', x + (2 if x < 0 else -2), 60, z, 0.4, 10, 16, c2, 0, BRILHA)
novos.append(dict(t='g_luz', p=[-170, 40, -40], r=0, s=[160, 1.6, 1], c=0x4a8aff, b=1))
novos.append(dict(t='g_luz', p=[150, 40, -60], r=0, s=[160, 1.6, 1], c=0xff7a30, b=1))

d['objs'] += novos
ex = json.loads(d['extra'])
ex.update(ambiente='7a7488', solInt=0.3, nevoeiroCor='c8bcc0')
d['extra'] = json.dumps(ex, ensure_ascii=False)
json.dump(d, open(F, 'w'), ensure_ascii=False)
print('Escritório · Dino vs Magma:', len(novos), 'peças novas')
