# 21/12 (noite): objetos soltos de um .blend dos zips do Augusto (Wood Box Pack FREE) -> kr_<nome>.bytes + kr_t_<tex>.png
# Uso: python3 props_blend.py   (o .blend vem de PROPS.3D.zip -> Wood+Box+Pack+FREE.blend)
import bpy, os, sys, re, math
from mathutils import Matrix, Vector
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../estilo_novo'))
import blender_comum as bc
from PIL import Image
BLEND = '/mnt/user-data/uploads/Assets/_Recursos/Extra~/woodbox.blend'
OBJ = {'wb_caixa': 'SM_WoodBox_1', 'wb_caixa_alta': 'SM_WoodBox_2', 'wb_caixa_longa': 'SM_WoodBox_9', 'wb_caixote': 'SM_WoodBox_5',
       'wb_palete': 'SM_WoodBox_6', 'wb_bobine': 'SM_Coil', 'wb_cartao': 'SM_CardboardBox_1', 'wb_cartao_peq': 'SM_CardboardBox_3'}
def limpo(s): return re.sub(r'[^a-z0-9]+', '_', s.lower()).strip('_')[:40]
for nome, on in OBJ.items():
    bpy.ops.wm.open_mainfile(filepath=BLEND)
    o = bpy.data.objects[on]
    for x in list(bpy.data.objects):
        if x != o: bpy.data.objects.remove(x)
    o.data = o.data.copy(); o.data.transform(o.matrix_world); o.matrix_world = Matrix.Identity(4)
    for sl in o.material_slots:
        m = sl.material; im = None
        if m and m.use_nodes:
            ims = [n.image for n in m.node_tree.nodes if n.type == 'TEX_IMAGE' and n.image and 'basecolor' in n.image.name.lower()]
            im = ims[0] if ims else None
        if im is None: continue
        tn = 't_' + limpo(os.path.splitext(im.name)[0])
        dst = os.path.join(bc.PASTA, 'kr_' + tn + '.png')
        if not os.path.exists(dst):
            tmp = '/tmp/' + tn + '.png'; im.filepath_raw = tmp; im.file_format = 'PNG'; im.save()
            I = Image.open(tmp).convert('RGB'); I.thumbnail((512, 512)); I.save(dst)
        sl.material = bpy.data.materials.get(tn) or bpy.data.materials.new(tn)
    vs = [v.co for v in o.data.vertices]
    mn = Vector((min(p.x for p in vs), min(p.y for p in vs), min(p.z for p in vs))); mx = Vector((max(p.x for p in vs), max(p.y for p in vs), max(p.z for p in vs)))
    o.data.transform(Matrix.Translation(-Vector(((mn.x + mx.x) / 2, (mn.y + mx.y) / 2, mn.z))))
    for p in o.data.polygons: p.use_smooth = False
    bc.exportar([o], 'kr_' + nome, sujidade=True)
