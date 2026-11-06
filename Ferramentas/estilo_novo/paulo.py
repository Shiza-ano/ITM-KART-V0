# PAULO no estilo novo (teste v0.8): formas suaves (cabeça grande, caracóis em "metaballs", t-shirt verde com a estampa,
# calças de ganga com bainha, ténis brancos com sola e atacadores, mãos com polegar), feito por partes nos MESMOS
# OSSOS da personagem atual (Tronco, Pernas, Canelas, Braços, Antebraços, Cabeça) para os emotes e o sentar funcionarem.
# Cada parte é exportada no espaço do seu osso (m). Uso: python3 Ferramentas/estilo_novo/paulo.py [pré-visualização.png]
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from blender_comum import *

limpar()
PELE = mat('pele', hexc('a86c45'), 0, 0.55)
CAB = mat('cabelo', hexc('1a130f'), 0, 0.7)
TS = mat('tshirt', hexc('12a191'), 0, 0.6)
GANGA = mat('ganga', hexc('2f4a86'), 0, 0.7)
BRANCO = mat('branco', hexc('f4f4f2'), 0, 0.5)
SOLA = mat('sola', hexc('2b2b30'), 0, 0.6)
OLHO = mat('olho', hexc('0b0b0e'), 0, 0.1)
BRILHO = mat('brilho', hexc('ffffff'), 0, 0.1, emis=1)
BOCA = mat('boca', hexc('5a1a1a'), 0, 0.6)
DENTE = mat('dente', hexc('f6f3ec'), 0, 0.4)
LINGUA = mat('lingua', hexc('d0605a'), 0, 0.6)
EST = mat('estampa', hexc('ffffff'), 0, 0.6)

def U(x, y, z): return (x, z, y)          # Unity (x, y cima, z frente) -> Blender
def S(x, y, z): return (x, z, y)

grupos = {}
def G(nome, o, m, ang=50):
    dar(o, m); suave(o, ang); grupos.setdefault(nome, []).append(o); return o

def capsula(nome, x, y0, y1, r, m, z=0.0, r1=None):
    """cápsula vertical de y0 a y1 (Unity), raio r (r1 em baixo, se der)"""
    r1 = r if r1 is None else r1
    h = abs(y1 - y0)
    o = cil(U(x, (y0 + y1) / 2, z), r, h, v=24, r2=r1)
    for (yy, rr) in ((y0, r), (y1, r1)):
        G(nome, esfera(U(x, yy, z), S(rr, rr, rr), 24, 12), o.data.materials[0] if o.data.materials else m)
    return G(nome, o, m)

# ================================================================== CABEÇA (osso a 1,02 m; o centro da cabeça fica a +0,33)
H = 0.33
cab = esfera(U(0, H, 0.01), S(0.36, 0.33, 0.33), 48, 24, nome='cabeca'); bevel(cab, 0.0, 1)
G('Cabeca', cab, PELE)
for s in (1, -1):
    G('Cabeca', esfera(U(s * 0.35, H - 0.02, 0.0), S(0.06, 0.09, 0.07), 24, 12), PELE)     # orelhas
    G('Cabeca', esfera(U(s * 0.356, H - 0.02, 0.012), S(0.03, 0.05, 0.035), 16, 8), mat('pele_esc', hexc('8a5536')))
# nariz pequeno
G('Cabeca', esfera(U(0, H - 0.02, 0.335), S(0.045, 0.035, 0.035), 24, 12), PELE)
# olhos: ovais pretos brilhantes encaixados na cara, com dois brilhos
for s in (1, -1):
    o = esfera(U(s * 0.12, H + 0.06, 0.28), S(0.062, 0.088, 0.04), 32, 16, rot=(0, s * 20, 0)); G('Cabeca', o, OLHO, 80)
    G('Cabeca', esfera(U(s * 0.12 - 0.02, H + 0.1, 0.315), S(0.02, 0.02, 0.012), 16, 8), BRILHO)
    G('Cabeca', esfera(U(s * 0.12 + 0.018, H + 0.035, 0.316), S(0.01, 0.01, 0.008), 12, 6), BRILHO)
    # sobrancelhas grossas e arredondadas
    sb = tubo([U(s * 0.06, H + 0.165, 0.305), U(s * 0.12, H + 0.185, 0.3), U(s * 0.18, H + 0.17, 0.28)], 0.018, 'sobr'); G('Cabeca', sb, CAB)
# boca aberta a sorrir com dentes e língua
bc = esfera(U(0, H - 0.075, 0.28), S(0.13, 0.08, 0.06), 32, 16); corte = cubo(U(0, H + 0.005, 0.29), S(0.3, 0.16, 0.2))
boole(bc, corte, 'DIFFERENCE'); G('Cabeca', bc, BOCA)
G('Cabeca', esfera(U(0, H - 0.135, 0.305), S(0.065, 0.025, 0.03), 24, 12), LINGUA)
dt = cubo(U(0, H - 0.088, 0.332), S(0.17, 0.03, 0.03)); bevel(dt, 0.01, 2); G('Cabeca', dt, DENTE)
# cabelo: caracóis (metaballs) por cima e atrás, a fazer um volume único e fofo
mb = bpy.data.metaballs.new('caracois'); mb.resolution = 0.025; mb.threshold = 0.6
ob = bpy.data.objects.new('caracois', mb); bpy.context.collection.objects.link(ob)
import random
rng = random.Random(7)
for k in range(230):
    th = rng.uniform(0, 2 * math.pi); ph = rng.uniform(0.0, 1.25 if math.sin(th) > 0.1 else 1.95)   # atrás desce até à nuca
    r = 0.335
    x = r * math.sin(ph) * math.cos(th) * 1.08; z = r * math.sin(ph) * math.sin(th); y = r * math.cos(ph)
    if z > 0.17 and y < 0.2: continue                       # deixa a testa livre
    e = mb.elements.new(); e.co = U(x, H + 0.05 + y, z - 0.02); e.radius = rng.uniform(0.07, 0.095)
for k in range(9):                                        # franja de caracóis por cima da testa
    x = -0.24 + k * 0.06
    e = mb.elements.new(); e.co = U(x, H + 0.25 - abs(x) * 0.25, 0.22 - abs(x) * 0.3); e.radius = 0.085
ativo(ob); bpy.ops.object.convert(target='MESH'); cab_ = bpy.context.object
G('Cabeca', cab_, CAB, 70)

# ================================================================== TRONCO (osso a 0,62 m)
tr = cubo(U(0, 0.18, 0), S(0.46, 0.42, 0.29), nome='tronco'); bevel(tr, 0.11, 5); aplicar(tr)
ombro = esfera(U(0, 0.36, -0.005), S(0.25, 0.08, 0.15), 32, 12); boole(tr, ombro, 'UNION')
G('Tronco', tr, TS, 45)
G('Tronco', toro(U(0, 0.395, 0.0), 0.075, 0.018, rot=(0, 0, 0), seg=32, mseg=8), TS)    # gola
G('Tronco', cil(U(0, 0.42, 0.0), 0.065, 0.1, v=24), PELE)                                # pescoço
bainha = toro(U(0, -0.02, 0), 0.2, 0.025, seg=48, mseg=8); bainha.scale = (1.12, 0.7, 1); G('Tronco', bainha, TS)
# estampa "Baiano" no peito (decalque)
bpy.ops.mesh.primitive_plane_add(size=1, location=U(0, 0.19, 0.152), rotation=(math.radians(90), 0, 0))
d = bpy.context.object; d.scale = (0.28, 0.28, 1); ativo(d); bpy.ops.object.transform_apply(scale=True, rotation=True, location=False)
d.data.uv_layers.new()
for poly in d.data.polygons:
    for li in poly.loop_indices:
        v = d.data.vertices[d.data.loops[li].vertex_index].co
        d.data.uv_layers.active.data[li].uv = (v.x / 0.28 + 0.5, (v.z - 0.0) / 0.28 + 0.5)
G('Tronco', d, EST)
# anca (calças) e cinto: ficam na raiz
an = cubo(U(0, 0.56, 0), S(0.42, 0.2, 0.28)); bevel(an, 0.08, 4); G('Raiz', an, GANGA, 45)

# ================================================================== PERNAS (osso a 0,56 m) e CANELAS (-0,2687)
for nome, cn, x in (('PernaE', 'CanelaE', -0.115), ('PernaD', 'CanelaD', 0.115)):
    capsula(nome, 0, -0.01, -0.25, 0.088, GANGA, r1=0.08)
    capsula(cn, 0, 0.0, -0.17, 0.08, GANGA, r1=0.074)
    G(cn, toro(U(0, -0.165, 0), 0.074, 0.016, seg=24, mseg=6), GANGA)                       # bainha dobrada
    # ténis: corpo arredondado, biqueira, sola grossa, atacadores e meia
    t = cubo(U(0, -0.2, 0.045), S(0.15, 0.12, 0.27)); bevel(t, 0.045, 4); G(cn, t, BRANCO, 40)
    G(cn, esfera(U(0, -0.215, 0.15), S(0.075, 0.05, 0.06), 24, 12), BRANCO)
    so = cubo(U(0, -0.258, 0.047), S(0.156, 0.04, 0.278)); bevel(so, 0.018, 3); G(cn, so, SOLA, 40)
    for k in range(3):
        G(cn, cubo(U(0, -0.152 + 0.0, 0.03 + k * 0.035), S(0.08, 0.008, 0.012)), SOLA)
    G(cn, cil(U(0, -0.165, 0), 0.07, 0.03, v=20), BRANCO)                                    # meia

# ================================================================== BRAÇOS (manga curta verde) e ANTEBRAÇOS (pele) com mãos
for nome, an_, s in (('BracoE', 'AntebracoE', -1), ('BracoD', 'AntebracoD', 1)):
    mg = esfera(U(0, -0.05, 0), S(0.095, 0.1, 0.095), 32, 16); G(nome, mg, TS)
    capsula(nome, 0, -0.08, -0.22, 0.058, PELE, r1=0.054)
    capsula(an_, 0, 0.0, -0.12, 0.054, PELE, r1=0.05)
    G(an_, esfera(U(0, -0.155, 0.01), S(0.072, 0.075, 0.068), 32, 16), PELE)                 # mão
    G(an_, esfera(U(-s * 0.055, -0.135, 0.04), S(0.025, 0.04, 0.025), 16, 8, rot=(0, 0, s * 30)), PELE)   # polegar

# ---------------------------------------------------------------- exportar cada osso no seu espaço
for nome, lst in grupos.items():
    exportar(lst, 'paulo_' + nome)

if len(sys.argv) > 1:
    def vazio(nome, pos, rotz=0.0, pai=None):
        e = bpy.data.objects.new(nome, None); bpy.context.collection.objects.link(e)
        e.location = U(*pos); e.rotation_euler = (0, math.radians(-rotz), 0); e.parent = pai; return e
    T = vazio('T', (0, 0.62, 0))
    E_ = {'Raiz': vazio('R', (0, 0, 0)), 'Tronco': T, 'Cabeca': vazio('C', (0, 0.4, 0), 0, T)}
    for sd, x in (('E', -0.115), ('D', 0.115)):
        p = vazio('P' + sd, (x, 0.56, 0)); E_['Perna' + sd] = p; E_['Canela' + sd] = vazio('Cn' + sd, (0, -0.2687, 0), 0, p)
        b = vazio('B' + sd, (-0.265 if sd == 'E' else 0.265, 0.33, 0), -12 if sd == 'E' else 12, T); E_['Braco' + sd] = b
        E_['Antebraco' + sd] = vazio('A' + sd, (0, -0.2225, 0), 0, b)
    for nome, lst in grupos.items():
        for o in lst: o.parent = E_[nome]
    render(sys.argv[1], alvo=(0, 0, 0.72), cam=(1.3, 3.6, 1.3), lente=58, res=(700, 800))
