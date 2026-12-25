"""python3 cena.py [--rapido] kart... -> /home/claude/k57/<kart>_f.jpg, _t.jpg"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from chapa import *
import importlib, glob
for f in sorted(glob.glob(os.path.dirname(os.path.abspath(__file__)) + '/l57_*.py')): importlib.import_module(os.path.basename(f)[:-3])
OUT = '/home/claude/k57/'
def estudio(k, tinta, rap):
    for m in bpy.data.materials:
        if not m.use_nodes: continue
        n = m.name; b = m.node_tree.nodes.get('Principled BSDF')
        if n in tinta: b.inputs['Base Color'].default_value = (*hexc(tinta[n]), 1)
        if n == 'neon': b.inputs['Emission Color'].default_value = (*hexc(tinta.get('neon', '40e0ff')), 1); b.inputs['Emission Strength'].default_value = 1.15
        if n in ('corpo', 'det', 'escuro', 'branco') and n not in tinta.get('mate', ''): b.inputs['Coat Weight'].default_value = 1; b.inputs['Coat Roughness'].default_value = .04; b.inputs['Roughness'].default_value = .32; b.inputs['Metallic'].default_value = float(tinta.get('metalico', .25)) if n == 'corpo' else .1
        if n in ('luz', 'led', 'farolin', 'chama', 'chama2'): b.inputs['Emission Strength'].default_value = {'led': 1.7, 'luz': 1.5}.get(n, 1.0)
        if n == 'vidro_claro': b.inputs['Transmission Weight'].default_value = .85
    sc = bpy.context.scene; bpy.context.view_layer.update()
    pts = [o.matrix_world @ V(v) for o in bpy.data.objects if o.type == 'MESH' for v in o.bound_box]; lo = V([min(p[i] for p in pts) for i in range(3)]); hi = V([max(p[i] for p in pts) for i in range(3)]); cen = (lo + hi) / 2; tam = max((hi - lo).length, 250)
    bpy.ops.mesh.primitive_plane_add(size=6000, location=(0, 0, min(lo.z, 0) - .2)); ch = mat('chao', hexc('4a5580'), .0, .28); dar(bpy.context.object, ch)
    w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; nt = w.node_tree; bg = nt.nodes['Background']; tc = nt.nodes.new('ShaderNodeTexCoord'); sp = nt.nodes.new('ShaderNodeSeparateXYZ'); cr = nt.nodes.new('ShaderNodeValToRGB'); nt.links.new(tc.outputs['Generated'], sp.inputs[0]); nt.links.new(sp.outputs[2], cr.inputs[0]); nt.links.new(cr.outputs[0], bg.inputs[0])
    e = cr.color_ramp.elements; e[0].position = 0; e[0].color = (.05, .07, .16, 1); e[1].position = .9; e[1].color = (.5, .6, .85, 1); q = e.new(.25); q.color = (.16, .21, .42, 1); bg.inputs[1].default_value = 1.5
    def area(l, tx, ty, en, c, alvo=(0, 0, 25)):
        bpy.ops.object.light_add(type='AREA', location=l); a = bpy.context.object; a.data.shape = 'RECTANGLE'; a.data.size = tx; a.data.size_y = ty; a.data.energy = en * 1e4; a.data.color = c; a.rotation_euler = (V(alvo) - V(l)).to_track_quat('-Z', 'Y').to_euler()
    area((0, 0, 330), 90, 420, 95, (1, .98, .95)); area((330, 200, 190), 60, 300, 110, (1, .93, .85)); area((-330, 60, 170), 60, 320, 70, (.75, .85, 1)); area((60, -340, 190), 260, 60, 90, (.85, .9, 1)); area((80, 360, 120), 260, 40, 45, (1, 1, 1))
    sc.render.engine = 'CYCLES'; sc.cycles.samples = 10 if rap else 12; sc.cycles.use_denoising = True; sc.cycles.max_bounces = 5; sc.view_settings.view_transform = 'Khronos PBR Neutral'; sc.view_settings.exposure = 0
    sc.render.resolution_x, sc.render.resolution_y = (720, 480) if rap else (1200, 800); sc.render.image_settings.file_format = 'JPEG'; sc.render.image_settings.quality = 93
    bpy.ops.object.camera_add(); c = bpy.context.object; sc.camera = c; c.data.lens = 62; c.data.clip_end = 9000
    for n, d in (('f', (.72, .92, .40)), ('t', (-.80, -.86, .46))):
        d = V(d).normalized(); c.location = cen - V((0, 0, 4)) + d * tam * 1.74; c.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler(); bpy.context.view_layer.update(); co, _ = c.camera_fit_coords(bpy.context.evaluated_depsgraph_get(), [t for p in pts for t in p]); c.location = co + (co - cen).normalized() * tam * .10; sc.render.filepath = f'{OUT}{k}_{n}.jpg'; bpy.ops.render.render(write_still=True)
if __name__ == '__main__':
    a = sys.argv[1:]; rap = '--rapido' in a; ks = [x for x in a if x[0] != '-']
    for k in ks or list(F):
        try:
            s = fazer(k); t = dict(zip(('corpo', 'det', 'escuro', 'jante', 'neon'), KG.PINTURAS.get(k, KG.PINTURAS['itm']))); t.update(TINTA[k]); print('TRI', k, sum(len(p.vertices) - 2 for o in s.pecas for p in o.data.polygons), len(s.pecas), flush=True); estudio(k, t, rap)
        except Exception as ex: import traceback; traceback.print_exc(); print('FALHOU', k, flush=True)
