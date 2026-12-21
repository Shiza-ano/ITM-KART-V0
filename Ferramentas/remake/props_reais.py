# 21/12 (noite): modelos REAIS dos zips do Augusto (PROPS.3D.zip, Asset Store) -> Resources/ITM_Teste/kr_<nome>.bytes
# + texturas kr_t_<tex>.png (máx. 1024 px). No mapa: objeto "g_kr:<nome>" (frente = +Z do Unity, base em y = 0).
# Uso: python3 props_reais.py  (as fontes estão em /home/claude/rec, extraídas dos zips; ver REMAKE/RECURSOS.md)
import bpy, os, sys, glob, re, math
from mathutils import Vector, Matrix
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../estilo_novo'))
import blender_comum as bc
from PIL import Image
R = '/home/claude/rec/'
# nome: (ficheiro, altura final em m (0 = manter), rotação em Z (graus) para a frente ficar em +Y do Blender)
MODELOS = {
    'fv_casa_tijolo':  ('favela-brasileira/source/ClasseBaixa01/ClasseBaixa01.fbx', 6.0, 0),
    'fv_casa_laje':    ('favela-brasileira-2/source/ClasseBaixa02/ClasseBaixa02.fbx', 7.0, 0),
    'fv_casa_escada':  ('favela-house/source/house1/house1/house01a.fbx', 6.2, 0),
    'fv_birosca':      ('brazillian-market01/source/br_store1/br_store1/source/shop.fbx', 5.2, 180),
    # Canyon (faroeste): torre de vigia de madeira (18-unity.rar -> Wooden watch tower_2.unitypackage)
    'cy_torre_vigia':  ('pk_Wooden_watch_tower_2/out/Assets/Wooden watch tower/wooden watch tower2.fbx', 9.0, 0, 'Wood_Tower_Col.jpg'),
    # cidade (Minhocão, Lisboa, Porto): prédios do Residential Buildings Set (81-unity-3d.zip)
    'cd_predio_a':     ('pk_Residential_Buildings_Set/out/Assets/Residential Buildings Set/Residential Buildings 001.fbx', 0, 0, 'Materials/Wall_C.jpg'),
    'cd_predio_b':     ('pk_Residential_Buildings_Set/out/Assets/Residential Buildings Set/Residential Buildings 003.fbx', 0, 0, 'Materials/Wall_C.jpg'),
    'cd_predio_c':     ('pk_Residential_Buildings_Set/out/Assets/Residential Buildings Set/Residential Buildings 005.fbx', 0, 0, 'Materials/Wall_C.jpg'),
    'cd_predio_d':     ('pk_Residential_Buildings_Set/out/Assets/Residential Buildings Set/Residential Buildings 007.fbx', 0, 0, 'Materials/Wall_C.jpg'),
}
if len(sys.argv) > 1 and '--' in sys.argv:
    so = sys.argv[sys.argv.index('--') + 1].split(',')
    MODELOS = {k: v for k, v in MODELOS.items() if k in so}

def limpo(s): return re.sub(r'[^a-z0-9]+', '_', s.lower()).strip('_')[:40]

def achar_img(pasta, n):
    st = os.path.splitext(os.path.basename(n.replace('\\', '/')))[0].lower()
    for p in glob.glob(pasta + '/**/*', recursive=True):
        if p.lower().endswith(('.png', '.jpg', '.jpeg', '.tga')) and os.path.splitext(os.path.basename(p))[0].lower() == st: return p
    return None

def base_color_img(m):
    if not m or not m.use_nodes: return None
    b = m.node_tree.nodes.get('Principled BSDF')
    if b and b.inputs['Base Color'].is_linked:
        n = b.inputs['Base Color'].links[0].from_node
        while n and n.type != 'TEX_IMAGE' and n.inputs and any(i.is_linked for i in n.inputs):
            n = next(i for i in n.inputs if i.is_linked).links[0].from_node
        if n and n.type == 'TEX_IMAGE' and n.image: return n.image
    ims = [n for n in m.node_tree.nodes if n.type == 'TEX_IMAGE' and n.image and not re.search(r'(nm|norm|_n$|n\d?$|rough|gls|spec|ao)', os.path.splitext(n.image.name)[0].lower())]
    return ims[0].image if ims else None

info = {}
for nome, spec in MODELOS.items():
    fich, alt, rz = spec[:3]; forcar = spec[3] if len(spec) > 3 else None
    bpy.ops.wm.read_factory_settings(use_empty=True)
    f = R + fich; pasta = os.path.dirname(os.path.dirname(os.path.dirname(f))) if 'source' in f else os.path.dirname(f)
    if f.lower().endswith('.fbx'): bpy.ops.import_scene.fbx(filepath=f)
    else: bpy.ops.wm.obj_import(filepath=f)
    obs = [o for o in bpy.data.objects if o.type == 'MESH']
    for o in obs:
        o.data.transform(o.matrix_world); o.matrix_world = Matrix.Identity(4)
        for sl in o.material_slots:
            m = sl.material; im = base_color_img(m)
            if forcar:
                tp = os.path.join(os.path.dirname(f), forcar)
                im = bpy.data.images.load(tp, check_existing=True)
            if im is not None:
                src = bpy.path.abspath(im.filepath)
                if not os.path.exists(src): src = achar_img(pasta, im.filepath) or achar_img(R, im.filepath)
                tn = 't_' + limpo(os.path.splitext(os.path.basename(im.filepath.replace('\\', '/')))[0])
                dst = os.path.join(bc.PASTA, 'kr_' + tn + '.png')
                if src and not os.path.exists(dst):
                    I = Image.open(src).convert('RGB'); I.thumbnail((1024, 1024)); I.save(dst)
                nm = tn if src else 'c_cccccc'
            else:
                b = m.node_tree.nodes.get('Principled BSDF') if m and m.use_nodes else None
                c = b.inputs['Base Color'].default_value if b else ((m.diffuse_color) if m else (0.8, 0.8, 0.8, 1))
                nm = 'c_%02x%02x%02x' % tuple(int(max(0, min(1, c[k])) ** (1 / 2.2) * 255 + 0.5) for k in range(3))
            sl.material = bpy.data.materials.get(nm) or bpy.data.materials.new(nm)
    pts = [v.co for o in obs for v in o.data.vertices]
    mn = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts))); mx = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
    e = alt / (mx.z - mn.z) if alt else 1.0
    T = Matrix.Rotation(math.radians(rz), 4, 'Z') @ Matrix.Scale(e, 4) @ Matrix.Translation(-Vector(((mn.x + mx.x) / 2, (mn.y + mx.y) / 2, mn.z)))
    for o in obs:
        o.data.transform(T)
        for p in o.data.polygons: p.use_smooth = False
    pts = [v.co for o in obs for v in o.data.vertices]
    info[nome] = [round(max(p.x for p in pts) - min(p.x for p in pts), 2), round(max(p.y for p in pts) - min(p.y for p in pts), 2), round(max(p.z for p in pts) - min(p.z for p in pts), 2)]
    bc.exportar(obs, 'kr_' + nome, sujidade=True)
print('TAMANHOS', info)
