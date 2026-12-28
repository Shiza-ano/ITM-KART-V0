"""python3 ver57.py saida.jpg kart... : vê os LENDA tal como vão para o jogo (lê os .bytes): frente, trás e volante"""
import sys, os; sys.path.insert(0, '/home/claude/itm-kart-v0/Ferramentas/remake/lendas_56'); sys.path.insert(0, '/home/claude/itm-kart-v0/Ferramentas/remake/kit56')
from nucleo import *; from exporta_k import PASTA, struct
import cv2; from concurrent.futures import ProcessPoolExecutor
def le(n):
    b = open(os.path.join(PASTA, n + '.bytes'), 'rb').read(); nv, ns = struct.unpack('<ii', b[4:12]); a = np.frombuffer(b, dtype=[('f', '<f4', 8), ('c', 'u1', 4)], count=nv, offset=12); o = 12 + 36 * nv; T = []
    for _ in range(ns): l = struct.unpack('<i', b[o:o + 4])[0]; nm = b[o + 4:o + 4 + l].decode(); o += 4 + l; q = struct.unpack('<i', b[o:o + 4])[0]; T.append((nm, np.frombuffer(b, '<i4', q, o + 4).reshape(-1, 3))); o += 4 + 4 * q
    return a, T
ICONE = False
def folha(out, ks):
    limpar(); sc = bpy.context.scene
    m = bpy.data.materials.new('v'); m.use_nodes = True; nt = m.node_tree; bs = nt.nodes['Principled BSDF']; at = nt.nodes.new('ShaderNodeVertexColor'); at.layer_name = 'Col'; nt.links.new(at.outputs[0], bs.inputs['Base Color']); uv = nt.nodes.new('ShaderNodeUVMap'); sp = nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(uv.outputs[0], sp.inputs[0]); iv = nt.nodes.new('ShaderNodeMath'); iv.operation = 'SUBTRACT'; iv.inputs[0].default_value = 1; nt.links.new(sp.outputs[0], iv.inputs[1]); nt.links.new(iv.outputs[0], bs.inputs['Roughness'])
    g = nt.nodes.new('ShaderNodeMath'); g.operation = 'GREATER_THAN'; g.inputs[1].default_value = 1.5; nt.links.new(sp.outputs[1], g.inputs[0]); nt.links.new(g.outputs[0], bs.inputs['Emission Strength']); nt.links.new(at.outputs[0], bs.inputs['Emission Color'])
    vd = bpy.data.materials.new('g'); vd.use_nodes = True; q = vd.node_tree.nodes['Principled BSDF']; q.inputs['Base Color'].default_value = (.4, .75, .9, 1); q.inputs['Alpha'].default_value = .3
    def poe(n, p=(0, 0, 0), sx=1):
        if not os.path.exists(os.path.join(PASTA, n + '.bytes')): return []
        a, T = le(n); R = []
        for nm, t in T:
            v = a['f'][:, [0, 2, 1]] * [sx, 1, 1] + [p[0], p[2], p[1]]; me = bpy.data.meshes.new(n); me.from_pydata(v.tolist(), [], (t[:, ::-1] if sx > 0 else t).tolist()); ca = me.color_attributes.new('Col', 'FLOAT_COLOR', 'POINT'); c = a['c'][:, :3] / 255.; ca.data.foreach_set('color', np.c_[np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4), np.ones(len(c))].astype('f4').ravel()); u = me.uv_layers.new(); li = np.empty(len(me.loops), 'i4'); me.loops.foreach_get('vertex_index', li); u.data.foreach_set('uv', a['f'][li, 6:].ravel().astype('f4')); me.materials.append(vd if nm.startswith('vidro') else m); me.polygons.foreach_set('use_smooth', [True] * len(me.polygons)); me.normals_split_custom_set_from_vertices((a['f'][:, [3, 5, 4]] * [sx, 1, 1]).tolist()); o = bpy.data.objects.new(n, me); sc.collection.objects.link(o); R.append(o)
        return R
    bpy.ops.mesh.primitive_plane_add(size=6000); dar(bpy.context.object, mat('chao', hexc('5c6ea8'), 0, .55)); w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.4, .46, .6, 1)
    for l, t, e in (((300, 260, 330), 160, 190), ((-320, 120, 200), 220, 90), ((-160, -330, 300), 160, 160)): bpy.ops.object.light_add(type='AREA', location=l); q = bpy.context.object; q.data.size = t; q.data.energy = e * 1e4; q.rotation_euler = (V((0, 0, 20)) - V(l)).to_track_quat('-Z', 'Y').to_euler()
    sc.render.engine = 'CYCLES'; sc.cycles.samples = 8; sc.cycles.use_denoising = True; sc.view_settings.view_transform = 'Standard'; sc.render.resolution_x, sc.render.resolution_y = 640, 420; sc.render.image_settings.file_format = 'JPEG'; bpy.ops.object.camera_add(); c = bpy.context.object; sc.camera = c; c.data.lens = 70; c.data.clip_end = 9000; L = []
    for k in ks:
        O = poe(f'kg_{k}_5')
        for e, (y, z, R, W, x) in (('f', RF), ('t', RT)):
            for q in (1, -1): O += poe(f'roda_l5_{k}_{e}', (q * x, z, y), q)
        if ICONE:
            from PIL import Image
            sc.render.film_transparent = True; sc.render.resolution_x, sc.render.resolution_y = 768, 576; sc.render.image_settings.file_format = 'PNG'; sc.render.image_settings.color_mode = 'RGBA'; [setattr(o, 'hide_render', True) for o in bpy.data.objects if o.type == 'MESH' and o not in O]; sc.cycles.samples = 24
            bpy.context.view_layer.update(); P = [o.matrix_world @ V(b) for o in O for b in o.bound_box]; mi = V([min(p[i] for p in P) for i in range(3)]); ma = V([max(p[i] for p in P) for i in range(3)]); al = (mi + ma) / 2; d = V((-.72, .9, .42)).normalized(); c.location = al + d * 700; c.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler(); sc.render.filepath = '/tmp/_ic.png'; bpy.ops.render.render(write_still=True)
            I = Image.open('/tmp/_ic.png'); I = I.crop(I.getbbox()); e = min(360 / I.width, 258 / I.height); I = I.resize((int(I.width * e), int(I.height * e)), Image.LANCZOS); Q = Image.new('RGBA', (384, 288)); Q.paste(I, ((384 - I.width) // 2, (288 - I.height) // 2)); Q.save(PASTA + '/../ITM_UI/Karts/' + k + '.png'); return
        ims = []
        for d, alvo, dist in (((.72, .9, .42), (0, 0, 32), 560), ((-.78, -.86, .46), (0, 0, 34), 560), ((.95, .12, .42), (0, 5, 40), 190)):
            d = V(d).normalized(); c.location = V(alvo) + d * dist; c.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler(); sc.render.filepath = out + '_t.jpg'; bpy.ops.render.render(write_still=True); ims.append(cv2.imread(sc.render.filepath))
        cv2.putText(ims[0], k, (12, 40), 0, 1.1, (60, 220, 255), 3); L.append(np.hstack(ims)); [bpy.data.objects.remove(o, do_unlink=True) for o in O]
    cv2.imwrite(out, np.vstack(L))
    return
def icones(ks):
    """ícones da loja/garagem (384x288, fundo transparente)"""
    global ICONE; ICONE = True
    for k in ks: folha('/tmp/_ic.jpg', [k])
if __name__ == '__main__': icones(sys.argv[2:]) if sys.argv[1] == '--icones' else folha(sys.argv[1], sys.argv[2:])
