# Uso: python3 Ferramentas/estilo_novo/preparar_glb.py -- <ficheiro.glb> <kart> <rodar graus: 0 ou 180 conforme a frente> <previsualizacao.png>
# prepara um GLB da IA para o jogo: tira a textura de cor, alivia, escala para ~210 cm, assenta no chão e exporta .bytes
import bpy, sys, os, math
sys.path.insert(0, '/home/claude/itm-kart-v0/Ferramentas/estilo_novo')
import blender_comum as bc
from mathutils import Vector, Matrix
a = sys.argv[sys.argv.index('--') + 1:]
f, nome, rodar, prev = a[0], a[1], float(a[2]), a[3]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=f)
o = [x for x in bpy.data.objects if x.type == 'MESH'][0]
bc.ativo(o); bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
o.parent = None; o.matrix_world = Matrix.Identity(4) @ o.matrix_world
o.data.transform(Matrix.Rotation(math.radians(rodar), 4, 'Z')); o.data.update()
# textura de cor (a ligada ao Base Color)
m = o.material_slots[0].material; bsdf = m.node_tree.nodes.get('Principled BSDF')
img = None
for l in m.node_tree.links:
    if l.to_node == bsdf and l.to_socket.name == 'Base Color': img = l.from_node.image
img = img or [n.image for n in m.node_tree.nodes if n.type == 'TEX_IMAGE'][0]
img.filepath_raw = '/home/claude/itm-kart-v0/Assets/ITM_Jogo/Resources/ITM_Teste/tex_%s.png' % nome
img.file_format = 'PNG'; img.save()
m.name = nome
# aliviar para ~60 mil triângulos
d = o.modifiers.new('dec', 'DECIMATE'); d.ratio = min(1.0, 60000 / len(o.data.polygons)); bc.aplicar(o)
# escala: comprimento (Y) = 210 cm; chão em z = 0
pts = [Vector(c) for c in o.bound_box]
comp = max(p.y for p in pts) - min(p.y for p in pts); k = 210 / comp
o.scale = (k, k, k); bpy.ops.object.transform_apply(scale=True)
pts = [Vector(c) for c in o.bound_box]
cx = (max(p.x for p in pts) + min(p.x for p in pts)) / 2; cy = (max(p.y for p in pts) + min(p.y for p in pts)) / 2; z0 = min(p.z for p in pts)
o.location = (-cx, -cy, -z0); bpy.ops.object.transform_apply(location=True)
pts = [Vector(c) for c in o.bound_box]
print('TAM', [round(max(p[i] for p in pts) - min(p[i] for p in pts), 1) for i in range(3)], 'tris', len(o.data.polygons))
bc.exportar([o], 'kg_ia_' + nome, sujidade=False)
# pré-visualização com a textura, de frente-esquerda (+Y é a frente)
sc = bpy.context.scene; sc.render.engine = 'BLENDER_WORKBENCH'; sh = sc.display.shading; sh.light = 'FLAT'; sh.color_type = 'TEXTURE'
sc.render.resolution_x, sc.render.resolution_y = 700, 460; w = bpy.data.worlds.new('w'); sc.world = w; w.color = (1, 1, 1)
bpy.ops.object.camera_add(location=(-300, 300, 180)); c = bpy.context.object; sc.camera = c; c.data.lens = 50
dd = Vector((0, 0, 30)) - c.location; c.rotation_euler = dd.to_track_quat('-Z', 'Y').to_euler()
sc.render.filepath = prev; bpy.ops.render.render(write_still=True)
