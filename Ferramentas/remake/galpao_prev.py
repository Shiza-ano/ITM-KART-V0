"""21/12/2026 — maquete do GALPÃO em Blender (sem Unity), com a mesma planta do ITMGalpao.cs: vazio vs completo.
Os pilotos aparecem como as fotos de ação deles (no jogo são os modelos 3D) e os karts como silhuetas.
Uso: python3 Ferramentas/remake/galpao_prev.py <vazio|completo> <saida.png> [cam]
"""
import math, os, sys, random
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import prev_mapa_blender as pv
import bpy

RAIZ = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')
FOTOS = os.path.join(RAIZ, 'Assets', 'ITM_Jogo', 'Resources', 'ITM_UI', 'Fotos')
LOGO = os.path.join(RAIZ, 'Assets', 'ITM_Jogo', 'Resources', 'ITM_UI', 'logo_itm_kart.png')
I = np.eye(3); R = pv.rot_unity
modo, saida = sys.argv[1], sys.argv[2]; cam = sys.argv[3] if len(sys.argv) > 3 else 'a'
tudo = modo == 'completo'
bpy.ops.wm.read_factory_settings(use_empty=True)
L = pv.Lote(); M = pv.M
def cubo(m, p, e, ry=0): L.cubo(m, np.array(p, float), R(0, ry, 0), e)
def cil(m, p, e): L.cil(m, np.array(p, float), I, e)
def esf(m, p, e): L.esfera(m, np.array(p, float), I, e)
Lw, Pw, ALT = 22, 15, 9
cubo(M('Chao', (0.54, 0.54, 0.52)), (0, -0.25, 0), (44, 0.5, 30))
for k in range(44):
    c = M('ParA', (0.29, 0.33, 0.41)) if k % 2 == 0 else M('ParB', (0.24, 0.28, 0.35))
    cubo(c, (-Lw + 0.5 + k, ALT / 2, -Pw), (1, ALT, 0.3))
for k in range(30):
    c = M('ParA', (0.29, 0.33, 0.41)) if k % 2 == 0 else M('ParB', (0.24, 0.28, 0.35))
    cubo(c, (-Lw, ALT / 2, -Pw + 0.5 + k), (0.3, ALT, 1)); cubo(c, (Lw, ALT / 2, -Pw + 0.5 + k), (0.3, ALT, 1))
amar = M('Amarelo', (1, 0.76, 0.24))
cubo(amar, (0, 0.01, -9.5), (42, 0.02, 0.15)); cubo(amar, (14.5, 0.01, 0), (0.15, 0.02, 28))
# karts ao fundo
cores_k = [(0.15, 0.39, 0.92), (1, 0.54, 0.17), (0.85, 0.15, 0.2), (0.25, 0.75, 0.4), (0.69, 0.29, 1), (1, 0.76, 0.24)]
for k in range(15):
    x = -Lw + 2 + 2.67 * (k + 0.5)
    cubo(M('Baia', (0.16, 0.18, 0.21)), (x, 0.02, -12.6), (2.5, 0.04, 3.6))
    tem = tudo or k in (0, 3)
    if tem:
        c = cores_k[k % 6]
        cubo(M('K%d' % (k % 6), c), (x, 0.45, -12.6), (1.3, 0.5, 2.2))
        cubo(M('K%d' % (k % 6), c), (x, 0.8, -12.9), (0.9, 0.3, 0.9))
        for sx in (-0.7, 0.7):
            for sz in (-0.8, 0.8): L.cil(M('Pneu', (0.08, 0.08, 0.09)), np.array([x + sx, 0.3, -12.6 + sz]), R(0, 0, 90), (0.6, 0.15, 0.6))
    else:
        esf(M('Lona', (0.35, 0.38, 0.44)), (x, 0.45, -12.6), (1.5, 0.9, 2.3))
        L.cubo(M('Interrogacao', (1, 0.76, 0.24), emis=(1, 0.76, 0.24)), np.array([x, 1.3, -12.6]), R(0, 45, 0), (0.4, 0.4, 0.4))
# pilotos (fotos) na bancada
fotos = sorted(f for f in os.listdir(FOTOS) if f.endswith('.png'))[:34]
cubo(M('Degrau', (0.23, 0.26, 0.34)), (20.3, 0.35, 0), (1.6, 0.7, 28)); cubo(M('Degrau', (0.23, 0.26, 0.34)), (18.7, 0.7, 0), (1.6, 1.4, 28))
for i, fn in enumerate(fotos):
    fila, k = i // 17, i % 17
    x = 18.0 if fila == 0 else 20.3; y = 0.7 if fila == 0 else 1.4; z = -Pw + 2 + 1.53 * (k + 0.5)
    tem = tudo or i in (0, 5, 9)
    cil(M('Pedestal' + ('O' if tem else 'C'), (1, 0.76, 0.24) if tem else (0.16, 0.18, 0.21)), (x, y + 0.08, z), (0.9, 0.08, 0.9))
    nm = 'Foto_' + fn if tem else 'Silhueta'
    if nm not in pv.MATDEF: pv.MATDEF[nm] = ((1, 1, 1) if tem else (0.02, 0.02, 0.03), os.path.join(FOTOS, fn) if tem else None, {})
    L.cubo(nm, np.array([x, y + 1.0, z]), R(0, 90, 0), (1.05, 1.35, 0.02))
def deco(nome): return tudo
if not tudo:
    cil(M('Lamp', (1, 0.94, 0.75), emis=(1, 0.9, 0.6)), (0, 4.0, 0), (0.3, 0.2, 0.3))
    r = random.Random(3)
    for k in range(14):
        s = 0.6 + r.random() * 0.6; cubo(M('Cartao', (0.66, 0.48, 0.29)), (r.random() * 30 - 15, s / 2, r.random() * 18 - 8), (s, s, s), r.random() * 90)
    for (x, z) in ((-3, 4.5), (-9, -6.5), (5, -3), (5, 5), (-12, 9), (-12.5, 1.5), (-17, -9.5), (-21, 3.5)):
        for (a, b, w, d) in ((0, -0.9, 2.2, 0.06), (0, 0.9, 2.2, 0.06), (-1.1, 0, 0.06, 1.8), (1.1, 0, 0.06, 1.8)):
            cubo(M('Giz', (0.95, 0.95, 0.95)), (x + a, 0.02, z + b), (w, 0.02, d))
        L.cubo(M('Interrogacao', (1, 0.76, 0.24), emis=(1, 0.76, 0.24)), np.array([x, 1.2, z]), R(0, 45, 0), (0.35, 0.35, 0.35))
else:
    for x in range(-2, 3):
        for z in range(-1, 2):
            cil(M('Candeeiro', (0.16, 0.18, 0.21)), (x * 8, ALT - 1.6, z * 8), (1.2, 0.25, 1.2))
            cil(M('LuzC', (1, 0.96, 0.85), emis=(1, 0.95, 0.8)), (x * 8, ALT - 1.87, z * 8), (0.9, 0.02, 0.9))
    cubo(M('NeonFundo', (0.04, 0.08, 0.19)), (0, 6.2, -14.4), (14, 2.6, 0.15))
    pv.MATDEF['Logo'] = ((1, 1, 1), LOGO, {'emis': (1, 1, 1)}); L.cubo('Logo', np.array([0, 6.2, -14.3]), R(0, 0, 0), (9, 4.2, 0.02))
    cubo(M('NeonAz', (0.15, 0.39, 0.92), emis=(0.15, 0.39, 0.92)), (0, 4.85, -14.3), (14, 0.12, 0.1)); cubo(M('NeonLa', (1, 0.54, 0.17), emis=(1, 0.54, 0.17)), (0, 7.55, -14.3), (14, 0.12, 0.1))
    for i in range(8):
        for j in range(6): cubo(M('TapB', (0.95, 0.95, 0.95)) if (i + j) % 2 == 0 else M('TapP', (0.09, 0.09, 0.1)), (-6.5 + i, 0.015, -1.5 + j), (1, 0.02, 1))
    so = M('Sofa', (0.78, 0.13, 0.16)); cubo(so, (-3, 0.3, 4.5), (3.4, 0.6, 1.1)); cubo(so, (-3, 0.85, 4.95), (3.4, 0.9, 0.25))
    cubo(M('TV', (0.04, 0.04, 0.05)), (-3, 1.35, 1.85), (2.8, 1.6, 0.08)); cubo(M('Ecra', (0.15, 0.39, 0.92), emis=(0.15, 0.39, 0.92)), (-3, 1.35, 1.9), (2.6, 1.45, 0.02))
    cubo(M('Arcade', (0.15, 0.39, 0.92)), (-9, 0.9, -6.5), (1, 1.8, 0.9)); cubo(M('ArcEcra', (0.25, 1, 0.6), emis=(0.25, 1, 0.6)), (-9, 1.45, -6.05), (0.8, 0.6, 0.05))
    cubo(M('Jukebox', (0.48, 0.08, 0.14)), (-6.5, 0.8, -6.5), (1.1, 1.6, 0.7)); cubo(M('JukeL', (1, 0.54, 0.17), emis=(1, 0.54, 0.17)), (-6.5, 0.9, -6.12), (0.7, 0.5, 0.02))
    cubo(M('Pingue', (0.12, 0.43, 0.23)), (5, 0.76, -3), (2.7, 0.05, 1.5))
    cubo(M('Bilhar', (0.12, 0.48, 0.23)), (5, 0.75, 5), (1.6, 0.15, 2.8)); cubo(M('Madeira', (0.35, 0.23, 0.13)), (5, 0.6, 5), (1.8, 0.25, 3.0))
    pd = M('Podio', (0.91, 0.91, 0.93)); cubo(pd, (-12, 0.6, 9), (1.6, 1.2, 1.4)); cubo(pd, (-10.4, 0.4, 9), (1.6, 0.8, 1.4)); cubo(pd, (-13.6, 0.25, 9), (1.6, 0.5, 1.4))
    cubo(M('Mesa', (0.23, 0.26, 0.34)), (-12.5, 0.45, 1.5), (4.2, 0.9, 2.6)); cubo(M('Relva', (0.23, 0.6, 0.23)), (-12.5, 0.91, 1.5), (4, 0.02, 2.4))
    ver = M('Dino', (0.23, 0.66, 0.35))
    esf(ver, (-17, 2.2, -9.5), (2.6, 3, 2.4)); esf(ver, (-16.4, 4.4, -8.9), (1.8, 1.6, 2.2))
    cubo(M('Frigo', (0.91, 0.91, 0.93)), (-21, 1, 8), (0.8, 2, 1.2)); cubo(M('FrigoL', (0.6, 0.85, 1), emis=(0.6, 0.85, 1)), (-20.58, 1.1, 8), (0.02, 1.6, 1))
    cubo(M('Estante', (0.35, 0.23, 0.13)), (-21, 1.4, 3.5), (0.5, 2.8, 2.4))
    for i in range(8): esf(M('Ouro', (0.94, 0.73, 0.23)), (-20.7, 0.85 + (i // 4) * 0.8, 2.6 + (i % 4) * 0.6), (0.28, 0.32, 0.28))
    cubo(M('Bancada', (0.54, 0.35, 0.19)), (-21, 0.9, -2), (0.9, 0.1, 3.6)); cubo(M('Painel', (0.23, 0.25, 0.31)), (-21.5, 2.1, -2), (0.05, 1.8, 3.6))
    for i, c in enumerate([(0.15, 0.39, 0.92), (1, 0.54, 0.17), (1, 0.76, 0.24), (0.25, 0.75, 0.4), (0.69, 0.29, 1), (0.85, 0.15, 0.2)]):
        cubo(M('Poster%d' % i, c), (-21.8, 2.2 + (i % 2) * 0.4, -10 + i), (0.03, 1.2, 0.85))
    cubo(M('BandA', (0.15, 0.39, 0.92)), (8.6, 3.3, 12.5), (1.2, 0.8, 0.03)); cubo(M('BandV', (0.85, 0.19, 0.29)), (11.6, 3.3, 12.5), (1.2, 0.8, 0.03))
    for c in ((13, 13), (-20.5, 13.5), (13, -10)):
        cil(M('Vaso', (0.66, 0.35, 0.19)), (c[0], 0.3, c[1]), (0.6, 0.3, 0.6)); esf(M('Planta', (0.23, 0.6, 0.23)), (c[0], 1.1, c[1]), (1.1, 1.2, 1.1))
# piloto do jogador (foto) perto do portão
pv.MATDEF['Jogador'] = ((1, 1, 1), os.path.join(FOTOS, fotos[0]), {}); L.cubo('Jogador', np.array([0, 0.9, 10.5]), R(0, 0, 0), (1.2, 1.5, 0.02))

def mats(nm):
    cor, tex, kw = pv.MATDEF[nm]
    if tex and os.path.isabs(tex):
        m = bpy.data.materials.new(nm); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']
        t = m.node_tree.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(tex)
        m.node_tree.links.new(t.outputs['Color'], b.inputs['Base Color']); m.node_tree.links.new(t.outputs['Alpha'], b.inputs['Alpha'])
        if kw.get('emis'): m.node_tree.links.new(t.outputs['Color'], b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = 1.2
        return m
    return pv.material(nm, cor, tex, **kw)
L.criar(mats)
sc = bpy.context.scene
cams = {'a': ((6, 7.5, 13), (-4, 1.2, -6)), 'b': ((-14, 5, 12), (10, 1.5, -6)), 'c': ((10, 4, -2), (19, 1.2, 4))}
cp, al = cams.get(cam, cams['a'])
cb = pv.para_blender(np.array([cp], float))[0]; ab = pv.para_blender(np.array([al], float))[0]
cd = bpy.data.cameras.new('c'); cd.lens = 20; co = bpy.data.objects.new('c', cd); sc.collection.objects.link(co); co.location = cb
dv = ab - cb; co.rotation_euler = (math.atan2(math.hypot(dv[0], dv[1]), -dv[2]), 0, math.atan2(dv[1], dv[0]) - math.pi / 2); sc.camera = co
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs['Color'].default_value = (0.4, 0.42, 0.5, 1)
w.node_tree.nodes['Background'].inputs['Strength'].default_value = 0.8 if tudo else 0.25
sol = bpy.data.lights.new('s', 'SUN'); sol.energy = 2.0 if tudo else 0.6; so = bpy.data.objects.new('s', sol); sc.collection.objects.link(so); so.rotation_euler = (0.6, 0.2, 0.5)
if not tudo:
    pl = bpy.data.lights.new('p', 'POINT'); pl.energy = 900; pl.color = (1, 0.88, 0.6); po = bpy.data.objects.new('p', pl); sc.collection.objects.link(po)
    po.location = pv.para_blender(np.array([[0, 3.8, 0]], float))[0]
sc.render.engine = 'CYCLES'; sc.cycles.samples = 32; sc.cycles.use_denoising = True
sc.render.resolution_x, sc.render.resolution_y = 1280, 720; sc.view_settings.view_transform = 'Standard'; sc.render.filepath = saida
bpy.ops.render.render(write_still=True)
