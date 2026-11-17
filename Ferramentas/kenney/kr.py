# props do Racing Kit do Kenney (CC0) -> .bytes do ITM (submalhas por cor: "c_rrggbb")
import bpy, sys, os, json, math
from mathutils import Matrix
sys.path.insert(0, '/home/claude/itm-kart-v0/Ferramentas/estilo_novo')
import blender_comum as bc
D = '/home/claude/ext/ken/kenney_racingkit2/Models/OBJ format/'
PREF = 'kr_'
if '--carros' in sys.argv: D = '/home/claude/ext/ken/carkit_v1.4/Models/OBJ format/'; PREF = 'kc_'
NOMES = sys.argv[sys.argv.index('--') + 1].split(',')
ESC = float(sys.argv[sys.argv.index('--') + 2])
info = {}
for n in NOMES:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.wm.obj_import(filepath=D + n + '.obj', forward_axis='NEGATIVE_Z', up_axis='Y')
    obs = [o for o in bpy.data.objects if o.type == 'MESH']
    for o in obs:
        for i, sl in enumerate(o.material_slots):
            m = sl.material
            if m is None: continue
            b = m.node_tree.nodes.get('Principled BSDF') if m.use_nodes else None
            img = [nd for nd in m.node_tree.nodes if nd.type == 'TEX_IMAGE' and nd.image] if m.use_nodes else []
            if img:
                nm = 't_' + os.path.splitext(os.path.basename(img[0].image.filepath))[0]
            else:
                c = b.inputs['Base Color'].default_value if b else m.diffuse_color
                hx = '%02x%02x%02x' % tuple(int(max(0, min(1, c[k])) * 255 + 0.5) for k in range(3))
                nm = ('p_' if m.name.lower().startswith('paint') else 'w_' if m.name.lower().startswith('window') else 'c_') + hx
            m2 = bpy.data.materials.get(nm) or bpy.data.materials.new(nm)
            sl.material = m2
        o.data.transform(o.matrix_world @ Matrix.Scale(1, 4)); o.matrix_world = Matrix.Identity(4)
        o.data.transform(Matrix.Scale(ESC, 4))
        for p in o.data.polygons: p.use_smooth = False
    xs = [v.co.x for o in obs for v in o.data.vertices]; ys = [v.co.y for o in obs for v in o.data.vertices]; zs = [v.co.z for o in obs for v in o.data.vertices]
    info[n] = [round(max(xs) - min(xs), 2), round(max(ys) - min(ys), 2), round(max(zs) - min(zs), 2)]
    bc.exportar(obs, PREF + n, sujidade=True)
json.dump(info, open('/home/claude/kn/kr/tam_%s.json' % PREF.strip('_'), 'w'), indent=0)
print(info)
