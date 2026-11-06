# Peças do mapa de teste VALE DO TESTE (estilo novo, v0.8): árvores fofas, rochas, vedações de madeira, torre vermelha,
# fardos de palha, barris, caixotes, pneus, arco da partida, tenda e flores. Origem de cada peça: centro da base (m).
# Uso: python3 Ferramentas/estilo_novo/props_vale.py [pré-visualização.png]
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from blender_comum import *

limpar()
rng = random.Random(3)
M = {n: mat(n, hexc(c)) for n, c in [('madeira', 'b8763c'), ('madeira_esc', '7a4a26'), ('madeira_clara', 'd9a564'), ('vermelho', 'd0402e'),
     ('rocha', 'b9a48a'), ('rocha_esc', '8c7a66'), ('folha', '5fae3a'), ('folha_esc', '3f8a2e'), ('tronco', '8a5a34'), ('palha', 'e8c25a'),
     ('metal', 'b8bec8'), ('corda', 'c9a46a'), ('flor_r', 'ff5a6a'), ('flor_a', 'ffd23f'), ('pano', 'f4f0e6'), ('preto', '1b1c22'), ('azul', '3a7be0')]}

todas = {}
def peca(nome, objs, dx=0):
    todas[nome] = (objs, dx)
    exportar(objs, nome)

def D(o, m, ang=40): dar(o, M[m]); suave(o, ang); return o

def tabua(a, b, larg, esp, m='madeira'):
    """tábua de a até b (pontos Blender), com cantos boleados"""
    a, b = Vector(a), Vector(b); d = b - a
    o = cubo((a + b) / 2, (larg, d.length, esp)); o.rotation_mode = 'QUATERNION'
    o.rotation_quaternion = Vector((0, 1, 0)).rotation_difference(d.normalized())
    ativo(o); bpy.ops.object.transform_apply(rotation=True, location=False, scale=False)
    bevel(o, min(larg, esp) * 0.25, 2); return D(o, m)

# ---------------------------------------------------------------- árvores fofas (copa em metaballs)
def arvore(nome, alt, raio, n, cor='folha', seed=1):
    r_ = random.Random(seed); os_ = []
    t = cil((0, 0, (alt + raio * 0.6) * 0.5), 0.32, alt + raio * 0.6, v=16, r2=0.18); os_.append(D(t, 'tronco'))
    for k in range(3):
        a = k * 2.1
        os_.append(D(cil((math.cos(a) * 0.35, math.sin(a) * 0.35, 0.25), 0.18, 0.6, rot=(math.cos(a) * 40, math.sin(a) * -40, 0), v=10, r2=0.05), 'tronco'))
    mb = bpy.data.metaballs.new(nome); mb.resolution = 0.18; mb.threshold = 0.6
    ob = bpy.data.objects.new(nome, mb); bpy.context.collection.objects.link(ob)
    for k in range(n):
        th = r_.uniform(0, 2 * math.pi); ph = r_.uniform(0, 1.3); rr = raio * r_.uniform(0.6, 1.0)
        e = mb.elements.new(); e.co = (math.cos(th) * math.sin(ph) * rr, math.sin(th) * math.sin(ph) * rr, alt + raio * 0.75 + math.cos(ph) * rr * 0.6)
        e.radius = raio * r_.uniform(0.6, 0.78)
    ativo(ob); bpy.ops.object.convert(target='MESH'); c = bpy.context.object
    os_.append(D(c, cor, 70))
    return os_
peca('arvore_toon', arvore('a1', 3.0, 2.2, 13, 'folha', 1))
peca('arvore_toon2', arvore('a2', 2.2, 1.6, 10, 'folha_esc', 5))

# ---------------------------------------------------------------- rochas (pedregulhos gordos)
def rocha(nome, sx, sy, sz, seed):
    r_ = random.Random(seed)
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=3, radius=1)
    o = bpy.context.object
    for v in o.data.vertices:
        v.co *= 1 + r_.uniform(-0.12, 0.12)
    o.scale = (sx, sy, sz); ativo(o); bpy.ops.object.transform_apply(scale=True)
    o.location.z = sz * 0.6
    subsurf(o, 1); D(o, 'rocha', 35)
    os_ = [o]
    for k in range(2):
        p = esfera((r_.uniform(-sx, sx) * 0.9, r_.uniform(-sy, sy) * 0.9, sz * 0.15), (sx * 0.35, sy * 0.3, sz * 0.25), 12, 8)
        os_.append(D(p, 'rocha_esc', 30))
    return os_
peca('rocha_a', rocha('r1', 1.6, 1.3, 1.1, 2))
peca('rocha_b', rocha('r2', 2.6, 1.8, 1.9, 9))

# ---------------------------------------------------------------- vedação de madeira (4 m), um pouco torta
os_ = []
for x in (-2, 2):
    p = cil((x, 0, 0.6), 0.11, 1.2, v=10); os_.append(D(p, 'madeira_esc'))
    os_.append(D(cil((x, 0, 1.24), 0.11, 0.1, v=10, r2=0.03), 'madeira_esc'))
os_.append(tabua((-2.15, 0.12, 0.92), (2.15, 0.12, 0.98), 0.07, 0.2))
os_.append(tabua((-2.15, 0.12, 0.45), (2.15, 0.12, 0.42), 0.07, 0.2, 'madeira_clara'))
for x in (-2, 2):
    os_.append(D(toro((x, 0, 0.95), 0.13, 0.025, seg=16, mseg=6), 'corda'))
peca('vedacao', os_)

# ---------------------------------------------------------------- torre de vigia vermelha (como na imagem)
os_ = []
H = 7.0
base, topo = 1.6, 1.15
for sx in (-1, 1):
    for sy in (-1, 1):
        os_.append(tabua((sx * base, sy * base, 0), (sx * topo, sy * topo, H), 0.3, 0.3, 'vermelho'))
for lado in range(4):
    a0, a1 = [(-1, -1), (1, -1), (1, 1), (-1, 1)][lado], [(-1, -1), (1, -1), (1, 1), (-1, 1)][(lado + 1) % 4]
    for (z0, z1) in ((0.6, 3.6), (3.6, 6.6)):
        f0 = base + (topo - base) * z0 / H; f1 = base + (topo - base) * z1 / H
        os_.append(tabua((a0[0] * f0, a0[1] * f0, z0), (a1[0] * f1, a1[1] * f1, z1), 0.16, 0.12, 'madeira'))
        os_.append(tabua((a1[0] * f0, a1[1] * f0, z0), (a0[0] * f1, a0[1] * f1, z1), 0.16, 0.12, 'madeira'))
pl = cubo((0, 0, H), (3.2, 3.2, 0.25)); bevel(pl, 0.06, 2); os_.append(D(pl, 'madeira_clara'))
for k in range(4):
    a = k * math.pi / 2
    c, s = math.cos(a), math.sin(a)
    os_.append(tabua((c * 1.55 - s * 1.55, s * 1.55 + c * 1.55, H + 1.0), (c * 1.55 + s * 1.55, s * 1.55 - c * 1.55, H + 1.0), 0.12, 0.12, 'vermelho'))
    os_.append(D(cil((c * 1.5 - s * 1.5, s * 1.5 + c * 1.5, H + 1.6), 0.09, 3.2, v=8), 'vermelho'))
bpy.ops.mesh.primitive_cone_add(vertices=4, radius1=2.9, radius2=0.1, depth=1.6, location=(0, 0, H + 3.9), rotation=(0, 0, math.radians(45)))
tel = bpy.context.object; bevel(tel, 0.08, 2); os_.append(D(tel, 'vermelho', 20))
for k in range(9):
    os_.append(tabua((-0.35, -1.6 - 0.02, 0.6 + k * 0.72), (0.35, -1.6 - 0.02, 0.6 + k * 0.72), 0.08, 0.08, 'madeira_esc'))
for x in (-0.38, 0.38): os_.append(tabua((x, -1.62, 0), (x, -1.62, H + 0.2), 0.09, 0.09, 'madeira_esc'))
peca('torre', os_)

# ---------------------------------------------------------------- fardo de palha, barril, caixote, pneus
f = cil((0, 0, 0.72), 0.72, 1.5, rot=(0, 90, 0), v=32); bevel(f, 0.18, 3, 30)
fard = [D(f, 'palha', 35)] + [D(toro((x, 0, 0.72), 0.735, 0.035, rot=(0, 90, 0), seg=32, mseg=6), 'corda') for x in (-0.4, 0.4)]
peca('palha', fard)
b = esfera((0, 0, 0.55), (0.5, 0.5, 0.75), 24, 16); corte = cubo((0, 0, 0.55), (1.2, 1.2, 1.1)); boole(b, corte, 'INTERSECT')
bevel(b, 0.03, 2, 50)
barr = [D(b, 'madeira', 30)] + [D(toro((0, 0, z), rr, 0.03, seg=24, mseg=6), 'metal') for z, rr in ((0.15, 0.42), (0.95, 0.42), (0.55, 0.505))]
barr.append(D(cil((0, 0, 1.1), 0.36, 0.03, v=24), 'madeira_esc'))
peca('barril', barr)
cx = cubo((0, 0, 0.5), (1, 1, 1)); bevel(cx, 0.04, 2); cax = [D(cx, 'madeira_clara')]
for a in range(4):
    r = math.radians(a * 90); c, s = math.cos(r), math.sin(r)
    cax.append(tabua((c * 0.52 - s * 0.45, s * 0.52 + c * 0.45, 0.05), (c * 0.52 + s * 0.45, s * 0.52 - c * 0.45, 0.95), 0.12, 0.05, 'madeira_esc'))
peca('caixote', cax)
pn = []
for k in range(3):
    pn.append(D(toro((0, 0, 0.22 + k * 0.38), 0.55, 0.2, seg=32, mseg=12), 'preto', 60))
    pn.append(D(toro((0, 0, 0.22 + k * 0.38), 0.55, 0.205, seg=32, mseg=4), 'vermelho' if k % 2 == 0 else 'pano', 10))
for o in pn[1::2]: o.scale = (1, 1, 0.25)
peca('pneus', pn)

# ---------------------------------------------------------------- arco da partida (18 m) com faixa de pano
arc = []
for x in (-9.5, 9.5):
    arc.append(D(cil((x, 0, 3.5), 0.45, 7.0, v=16, r2=0.38), 'madeira'))
    arc.append(D(cil((x, 0, 0.4), 0.7, 0.8, v=16), 'rocha_esc'))
arc.append(tabua((-10.2, 0, 7.2), (10.2, 0, 7.2), 0.5, 0.5, 'madeira_esc'))
pano = cubo((0, 0, 6.1), (16, 0.12, 1.6)); bevel(pano, 0.04, 2); arc.append(D(pano, 'pano'))
for k in range(16):
    q = cubo((-7.5 + k, 0, 6.1 + (0.4 if k % 2 else -0.4)), (1.0, 0.16, 0.8)); arc.append(D(q, 'preto'))
for k in range(10):
    x = -9 + k * 2
    bpy.ops.mesh.primitive_cone_add(vertices=3, radius1=0.5, depth=0.9, location=(x, 0, 6.6 - 0.45), rotation=(math.radians(180), 0, 0))
    arc.append(D(bpy.context.object, 'vermelho' if k % 2 else 'azul', 10))
peca('arco_partida', arc)

# ---------------------------------------------------------------- tenda às riscas e flores
te = []
for x in (-1.5, 1.5):
    for y in (-1.2, 1.2): te.append(D(cil((x, y, 1.2), 0.07, 2.4, v=8), 'madeira_esc'))
bal = cubo((0, -1.0, 0.5), (3.2, 0.7, 1.0)); bevel(bal, 0.06, 2); te.append(D(bal, 'madeira'))
for k in range(6):
    t = cubo((-1.4 + k * 0.56, 0, 2.6), (0.56, 2.9, 0.14), rot=(0, 0, 0)); bevel(t, 0.03, 1)
    te.append(D(t, 'vermelho' if k % 2 == 0 else 'pano'))
peca('tenda', te)
fl = []
for k in range(7):
    a = k * 0.9; r = 0.35 + (k % 3) * 0.2
    x, y = math.cos(a) * r, math.sin(a) * r
    fl.append(D(cil((x, y, 0.2), 0.02, 0.4, v=6), 'folha_esc'))
    fl.append(D(esfera((x, y, 0.43), (0.11, 0.11, 0.07), 10, 6), 'flor_r' if k % 2 else 'flor_a'))
fl.append(D(esfera((0, 0, 0.05), (0.7, 0.7, 0.18), 16, 8), 'folha'))
peca('flores', fl)

if len(sys.argv) > 1:
    x = -22
    for nome, (objs, _) in todas.items():
        larg = {'arco_partida': 22, 'torre': 6, 'rocha_b': 6}.get(nome, 4)
        x += larg / 2
        for o in objs: o.location.x += x
        x += larg / 2 + 1
    render(sys.argv[1], alvo=(-10, 0, 3), cam=(-10, -30, 9), lente=32, res=(1000, 600), fundo=(0.6, 0.8, 1.0))
