import bpy, struct, json, sys, math
from mathutils import Vector
args = sys.argv[sys.argv.index('--') + 1:]
ids = [int(a) for a in args[0].split(',')]; out = args[1]
P = '/home/claude/itm-kart-v0/Assets/ITM_Jogo/Resources/ITM_Teste/'
info = json.load(open('/home/claude/kn/info.json'))
bpy.ops.wm.read_factory_settings(use_empty=True)
def ler(f):
    d = open(f, 'rb').read(); nv, ns = struct.unpack_from('<ii', d, 4); o = 12; V = []
    for i in range(nv): V.append(struct.unpack_from('<8f4B', d, o)); o += 36
    S = []
    for _ in range(ns):
        L, = struct.unpack_from('<i', d, o); o += 4; o += L; n, = struct.unpack_from('<i', d, o); o += 4
        S.append(struct.unpack_from('<%di' % n, d, o)); o += 4 * n
    return V, S
for k, cid in enumerate(ids):
    img = bpy.data.images.load('/home/claude/kn/skins/kn_pele_%d.png' % cid)
    m = bpy.data.materials.new('m%d' % cid); m.use_nodes = True
    t = m.node_tree.nodes.new('ShaderNodeTexImage'); t.image = img; t.interpolation = 'Closest'
    m.node_tree.links.new(t.outputs[0], m.node_tree.nodes['Principled BSDF'].inputs['Base Color'])
    m.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value = 0.8
    for p, pv in info['pivos'].items():
        V, S = ler(P + 'kn_' + p.lower() + '.bytes')
        idx = [i for s in S for i in s]
        verts = [(V[i][0], V[i][2], V[i][1]) for i in idx]
        me = bpy.data.meshes.new(p); me.from_pydata(verts, [], [(j * 3 + 2, j * 3 + 1, j * 3) for j in range(len(idx) // 3)])
        uvl = me.uv_layers.new()
        for li, lp in enumerate(me.loops): uvl.data[li].uv = (V[idx[lp.vertex_index]][6], V[idx[lp.vertex_index]][7])
        o = bpy.data.objects.new(p, me); bpy.context.collection.objects.link(o); me.materials.append(m)
        o.location = Vector(pv) + Vector(((k - (len(ids) - 1) / 2) * 1.1, 0, 0))
sc = bpy.context.scene; sc.render.engine = 'BLENDER_WORKBENCH'
sh = sc.display.shading; sh.light = 'STUDIO'; sh.color_type = 'TEXTURE'; sh.show_object_outline = True
sc.render.resolution_x, sc.render.resolution_y = 1400, 640
w = bpy.data.worlds.new('w'); sc.world = w; w.color = (0.55, 0.62, 0.75)
cam = bpy.data.objects.new('c', bpy.data.cameras.new('c')); bpy.context.collection.objects.link(cam); sc.camera = cam
cam.data.type = 'ORTHO'; cam.data.ortho_scale = max(2.2, 1.15 * len(ids))
cam.location = (float(args[2]) if len(args)>2 else 1.6, float(args[3]) if len(args)>3 else 6, 1.6); d = Vector((0, 0, 0.9)) - cam.location; cam.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
sc.render.filepath = out; bpy.ops.render.render(write_still=True)
