"""Fotografa o LENDA atual e o novo no mesmo estúdio (Cycles). Uso: cena_k.py <novo|velho> kart..."""
import sys, os, math
sys.path.insert(0, '/home/claude/karts')
from nucleo import *
OUT = '/home/claude/karts/img'; os.makedirs(OUT, exist_ok=True)
def estudio(kart, pre, tinta):
    for m in bpy.data.materials:
        n = m.name.split('.')[0]
        if not m.use_nodes: continue
        b = m.node_tree.nodes.get('Principled BSDF')
        if n in tinta: b.inputs['Base Color'].default_value = (*hexc(tinta[n]), 1); 
        if n == 'neon' and 'neon' in tinta: b.inputs['Emission Color'].default_value = (*hexc(tinta[n]), 1)
        if n == 'corpo': b.inputs['Coat Weight'].default_value = .7; b.inputs['Coat Roughness'].default_value = .08
        if b.inputs['Emission Strength'].default_value > 1: b.inputs['Emission Strength'].default_value = 1.1
    pts = [o.matrix_world @ V(v) for o in bpy.data.objects if o.type == 'MESH' for v in o.bound_box]
    lo = V([min(p[i] for p in pts) for i in range(3)]); hi = V([max(p[i] for p in pts) for i in range(3)]); cen = (lo + hi) / 2; tam = (hi - lo).length
    sc = bpy.context.scene
    bpy.ops.mesh.primitive_plane_add(size=6000, location=(0, 0, lo.z - .2)); ch = bpy.context.object; dar(ch, mat('chao', hexc('5c6ea8'), 0, .55))
    w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.20, .26, .42, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .9
    def area(l, t, e, c):
        bpy.ops.object.light_add(type='AREA', location=l); a = bpy.context.object; a.data.size = t; a.data.energy = e * 1e4; a.data.color = c; a.rotation_euler = (V((0, 0, 20)) - V(l)).to_track_quat('-Z', 'Y').to_euler()
    area((300, 260, 330), 160, 190, (1, .95, .88)); area((-320, 120, 200), 220, 60, (.8, .88, 1)); area((-160, -330, 300), 160, 170, (.78, .88, 1)); area((250, -260, 200), 140, 70, (1, .85, .7))
    sc.render.engine = 'CYCLES'; sc.cycles.samples = 20; sc.cycles.use_denoising = True; sc.cycles.max_bounces = 4; sc.view_settings.view_transform = 'Standard'
    sc.render.resolution_x, sc.render.resolution_y = 640, 460; sc.render.image_settings.file_format = 'JPEG'; sc.render.image_settings.quality = 92
    bpy.ops.object.camera_add(); c = bpy.context.object; sc.camera = c; c.data.lens = 70; c.data.clip_end = 9000
    tris = 0
    for (n, d) in (('f', (.72, .78, .42)), ('t', (-.7, -.8, .5))):
        d = V(d).normalized(); c.location = cen + d * tam * 1.95; c.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler()
        sc.render.filepath = f'{OUT}/{kart}_{pre}_{n}.jpg'; bpy.ops.render.render(write_still=True)
if __name__ == '__main__':
    qual = sys.argv[1]
    for k in sys.argv[2:]:
        tinta = dict(zip(('corpo', 'det', 'escuro', 'jante', 'neon'), KG.PINTURAS.get(k, KG.PINTURAS['itm'])))
        try:
            if qual == 'velho':
                pecas, tipo = KG.construir(k, 5)
                sys.path.insert(0, '/home/claude/itm-kart-v0/Ferramentas/remake/lendas_b'); from base import rodas_originais; rodas_originais(tipo)
            else:
                import lendas56c as L; kk = L.fazer(k); tinta.update(L.TINTA.get(k, {}))
                print('TRI', k, sum(len(p.vertices) - 2 for o in kk.pecas for p in o.data.polygons), flush=True)
            estudio(k, qual, tinta); print('OK', k, qual, flush=True)
        except Exception as e:
            import traceback; traceback.print_exc(); print('FALHOU', k, e, flush=True)
