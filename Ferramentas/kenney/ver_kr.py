import bpy, struct, sys, math
from mathutils import Vector
a = sys.argv[sys.argv.index('--') + 1:]
nomes = a[0].split(','); out = a[1]
P = '/home/claude/itm-kart-v0/Assets/ITM_Jogo/Resources/ITM_Teste/'
bpy.ops.wm.read_factory_settings(use_empty=True)
def ler(f):
    d = open(f, 'rb').read(); nv, ns = struct.unpack_from('<ii', d, 4); o = 12; V = []
    for i in range(nv): V.append(struct.unpack_from('<8f4B', d, o)); o += 36
    S = []
    for _ in range(ns):
        L, = struct.unpack_from('<i', d, o); o += 4; nm = d[o:o + L].decode(); o += L; n, = struct.unpack_from('<i', d, o); o += 4
        S.append((nm, struct.unpack_from('<%di' % n, d, o))); o += 4 * n
    return V, S
for k, n in enumerate(nomes):
    V, S = ler(P + 'kr_' + n + '.bytes')
    for nm, idx in S:
        me = bpy.data.meshes.new(nm); me.from_pydata([(V[i][0], V[i][2], V[i][1]) for i in idx], [], [(j * 3 + 2, j * 3 + 1, j * 3) for j in range(len(idx) // 3)])
        o = bpy.data.objects.new(nm, me); bpy.context.collection.objects.link(o); o.location.x = k * 2.2
        m = bpy.data.materials.new(nm); c = (0.1, 0.1, 0.1) if nm.startswith('t_') else tuple((int(nm[2 + i * 2:4 + i * 2], 16) / 255) ** 2.2 for i in range(3))
        m.diffuse_color = (*c, 1); me.materials.append(m)
    # seta a apontar para +Z do Unity (= +Y Blender)
    bpy.ops.mesh.primitive_cone_add(radius1=0.1, depth=0.3, location=(k * 2.2, 0.9, 0.05), rotation=(-math.pi / 2, 0, 0))
sc = bpy.context.scene; sc.render.engine = 'BLENDER_WORKBENCH'; sc.display.shading.color_type = 'MATERIAL'; sc.display.shading.light = 'STUDIO'
sc.render.resolution_x, sc.render.resolution_y = 1600, 500
w = bpy.data.worlds.new('w'); sc.world = w; w.color = (0.7, 0.75, 0.8)
cam = bpy.data.objects.new('c', bpy.data.cameras.new('c')); bpy.context.collection.objects.link(cam); sc.camera = cam
cam.data.type = 'ORTHO'; cam.data.ortho_scale = 2.3 * len(nomes)
cx = (len(nomes) - 1) * 1.1
cam.location = (cx + 2, 5, 3); d = Vector((cx, 0, 0.4)) - cam.location; cam.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
sc.render.filepath = out; bpy.ops.render.render(write_still=True)
