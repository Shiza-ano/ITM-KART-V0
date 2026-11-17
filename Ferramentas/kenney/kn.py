# Kenney "characterMedium" (CC0) -> partes rígidas no formato do ITM (para as personagens de teste no estilo Kenney)
import bpy, bmesh, sys, os, json, math
from mathutils import Vector, Matrix
sys.path.insert(0, '/home/claude/itm-kart-v0/Ferramentas/estilo_novo')
import blender_comum as bc
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.fbx(filepath='/home/claude/ext/ken/animated-characters-2/Model/characterMedium.fbx')
arm = [o for o in bpy.data.objects if o.type == 'ARMATURE'][0]
me = [o for o in bpy.data.objects if o.type == 'MESH'][0]
# --- pose: braços para baixo (~74°), um pouco para a frente
bpy.context.view_layer.objects.active = arm
bpy.ops.object.mode_set(mode='POSE')
def rodar(nome, ang, eixo):
    pb = arm.pose.bones[nome]
    h = pb.head.copy()
    R = Matrix.Rotation(math.radians(ang), 4, eixo)
    pb.matrix = Matrix.Translation(h) @ R @ Matrix.Translation(-h) @ pb.matrix
    bpy.context.view_layer.update()
rodar('LeftArm', 74, 'Y'); rodar('RightArm', -74, 'Y')
rodar('LeftForeArm', 8, 'Y'); rodar('RightForeArm', -8, 'Y')
pivo = {}
for n in ['Hips', 'Spine', 'Neck', 'LeftArm', 'LeftForeArm', 'RightArm', 'RightForeArm', 'LeftUpLeg', 'LeftLeg', 'RightUpLeg', 'RightLeg']:
    pivo[n] = (arm.matrix_world @ arm.pose.bones[n].head).copy()
bpy.ops.object.mode_set(mode='OBJECT')
bpy.context.view_layer.objects.active = me
for md in me.modifiers:
    if md.type == 'ARMATURE': bpy.ops.object.modifier_apply(modifier=md.name)
me.parent = None
# --- transformação final: virar para +Y (frente), escala para 1,72 m e chão em 0
S = 1.72 / 3.70
T = Matrix.Rotation(math.pi, 4, 'Z') @ Matrix.Scale(S, 4)
me.data.transform(me.matrix_world); me.matrix_world = Matrix.Identity(4)
me.data.transform(T)
pivo = {k: T @ v for k, v in pivo.items()}
zmin = min(v.co.z for v in me.data.vertices)
me.data.transform(Matrix.Translation((0, 0, -zmin)))
pivo = {k: v + Vector((0, 0, -zmin)) for k, v in pivo.items()}
# --- partes (grupo dominante de cada vértice)
GR = {'Anca': ['Hips'], 'Tronco': ['Spine', 'Chest', 'UpperChest', 'LeftShoulder', 'RightShoulder'], 'Cabeca': ['Neck', 'Head'],
      'BracoE': ['LeftArm'], 'AntebracoE': ['LeftForeArm', 'LeftHand', 'LeftHandIndex1', 'LeftHandIndex2', 'LeftHandIndex3', 'LeftHandThumb1', 'LeftHandThumb2'],
      'BracoD': ['RightArm'], 'AntebracoD': ['RightForeArm', 'RightHand', 'RightHandIndex1', 'RightHandIndex2', 'RightHandIndex3', 'RightHandThumb1', 'RightHandThumb2'],
      'PernaE': ['LeftUpLeg'], 'CanelaE': ['LeftLeg', 'LeftFoot', 'LeftToes'], 'PernaD': ['RightUpLeg'], 'CanelaD': ['RightLeg', 'RightFoot', 'RightToes']}
PIV = {'Anca': 'Hips', 'Tronco': 'Spine', 'Cabeca': 'Neck', 'BracoE': 'LeftArm', 'AntebracoE': 'LeftForeArm', 'BracoD': 'RightArm', 'AntebracoD': 'RightForeArm',
       'PernaE': 'LeftUpLeg', 'CanelaE': 'LeftLeg', 'PernaD': 'RightUpLeg', 'CanelaD': 'RightLeg'}
g2p = {}
for p, gs in GR.items():
    for g in gs: g2p[g] = p
idx2g = {g.index: g.name for g in me.vertex_groups}
def dono(v):
    best = max(v.groups, key=lambda e: e.weight, default=None)
    return g2p.get(idx2g.get(best.group, ''), 'Tronco') if best else 'Tronco'
vparte = [dono(v) for v in me.data.vertices]
# cada face vai para a parte com mais vértices
partes_faces = {p: [] for p in GR}
for f in me.data.polygons:
    cont = {}
    for vi in f.vertices: cont[vparte[vi]] = cont.get(vparte[vi], 0) + 1
    partes_faces[max(cont, key=cont.get)].append(f.index)
# mapa de etiquetas UV (para pintar as peles por zona)
from PIL import Image, ImageDraw
lab = Image.new('L', (1024, 1024), 0); d = ImageDraw.Draw(lab)
COD = {p: (i + 1) * 20 for i, p in enumerate(GR)}
uv = me.data.uv_layers.active.data
for p, fs in partes_faces.items():
    for fi in fs:
        f = me.data.polygons[fi]
        pts = [(uv[li].uv[0] * 1024, (1 - uv[li].uv[1]) * 1024) for li in f.loop_indices]
        d.polygon(pts, fill=COD[p])
lab.save('/home/claude/kn/etiquetas.png')
# frente do tronco (para estampas): caixa UV das faces do Tronco viradas para a frente (+Y)
fr = []
for fi in partes_faces['Tronco']:
    f = me.data.polygons[fi]
    if f.normal.y > 0.7:
        fr += [(uv[li].uv[0], 1 - uv[li].uv[1]) for li in f.loop_indices]
caixa = [min(a for a, b in fr), min(b for a, b in fr), max(a for a, b in fr), max(b for a, b in fr)] if fr else None
# --- exportar cada parte com o pivô na origem
mt = bpy.data.materials.new('kn_pele')
info = {'pivos': {}, 'codigos': COD, 'frente_tronco': caixa}
for p, fs in partes_faces.items():
    bm = bmesh.new(); bm.from_mesh(me.data)
    keep = set(fs)
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.index not in keep], context='FACES')
    m2 = bpy.data.meshes.new(p); bm.to_mesh(m2); bm.free()
    o = bpy.data.objects.new('kn_' + p, m2); bpy.context.collection.objects.link(o)
    o.data.materials.clear(); o.data.materials.append(mt)
    for poly in o.data.polygons: poly.use_smooth = False
    pv = pivo[PIV[p]]
    o.data.transform(Matrix.Translation(-pv))
    info['pivos'][p] = [pv.x, pv.y, pv.z]
    bc.exportar([o], 'kn_' + p.lower(), sujidade=False)
json.dump(info, open('/home/claude/kn/info.json', 'w'), indent=1)
print('ok', {p: len(f) for p, f in partes_faces.items()})
